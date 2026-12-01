"""Greedy benchmark-score evaluation for MATH-500 and GSM8K."""

from __future__ import annotations

import argparse
import json
import math
import re
import signal
from pathlib import Path
from typing import Any

from formatting import PROMPT_HEAD, PROMPT_TAIL

Z95 = 1.959963984540054


def wilson_interval(n_correct: int, n_total: int, z: float = Z95) -> tuple[float, float]:
    if n_total <= 0:
        return (float("nan"), float("nan"))
    phat = n_correct / n_total
    z2 = z * z
    denom = 1.0 + z2 / n_total
    center = (phat + z2 / (2.0 * n_total)) / denom
    margin = z * math.sqrt(phat * (1.0 - phat) / n_total + z2 / (4.0 * n_total * n_total)) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def extract_boxed(text: str) -> str | None:
    key = r"\boxed{"
    last: str | None = None
    start = 0
    while True:
        index = text.find(key, start)
        if index < 0:
            break
        cursor = index + len(key)
        depth = 1
        while cursor < len(text) and depth:
            char = text[cursor]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
            cursor += 1
        if depth == 0:
            last = text[index + len(key) : cursor - 1]
        start = index + len(key)
    if last is None:
        return None
    return last.strip()


def extract_hash_answer(text: str) -> str | None:
    if "####" not in text:
        return None
    line = text.rsplit("####", 1)[1].strip().splitlines()[0].strip()
    return line or None


def _replace_braced(pattern: re.Pattern[str], repl: str, text: str) -> str:
    current = text
    for _ in range(8):
        updated = pattern.sub(repl, current)
        if updated == current:
            return current
        current = updated
    return current


def _frac_to_slash(text: str) -> str:
    pattern = re.compile(r"\\(?:d|t)?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
    return _replace_braced(pattern, r"(\1)/(\2)", text)


def _sqrt_to_call(text: str) -> str:
    pattern = re.compile(r"\\sqrt\s*\{([^{}]*)\}")
    return _replace_braced(pattern, r"sqrt(\1)", text)


def normalize_answer(raw: str) -> str:
    text = raw.strip()
    text = text.replace("$", "")
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\!", "").replace("\\,", "").replace("\\;", "").replace("\\ ", "")
    text = text.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    text = _frac_to_slash(text)
    text = _sqrt_to_call(text)
    text = re.sub(r"\\text\s*\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\mathrm\s*\{([^{}]*)\}", r"\1", text)
    text = text.replace("\\pi", "pi").replace("\\infty", "oo")
    text = text.replace("\\cdot", "*").replace("\\times", "*")
    text = text.replace("^\\circ", "").replace("\\circ", "")
    text = text.replace("\\%", "")
    text = re.sub(r"\\[A-Za-z]+", "", text)
    text = text.replace("\\", "")
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "")
    text = re.sub(r"\s+", "", text)
    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", text or ""):
        sign = ""
        if text.startswith(("+", "-")):
            sign = "-" if text[0] == "-" else ""
            text = text[1:]
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        text = "0" if text == "" else text
        if sign and text != "0":
            text = sign + text
    return text


class _SympyTimeout(Exception):
    pass


def _raise_sympy_timeout(signum: int, frame: object) -> None:
    del signum, frame
    raise _SympyTimeout()


def _sympy_equal(pred_norm: str, gold_norm: str) -> bool:
    import sympy
    from sympy.parsing.sympy_parser import (
        implicit_multiplication_application,
        parse_expr,
        standard_transformations,
    )

    transforms = standard_transformations + (implicit_multiplication_application,)
    pred_expr = parse_expr(pred_norm, transformations=transforms, evaluate=True)
    gold_expr = parse_expr(gold_norm, transformations=transforms, evaluate=True)
    difference = sympy.simplify(pred_expr - gold_expr)
    return bool(difference == 0)


def answers_equivalent(prediction: str, gold: str) -> bool:
    try:
        pred_norm = normalize_answer(prediction)
        gold_norm = normalize_answer(gold)
    except Exception:
        return False
    if pred_norm == gold_norm and pred_norm != "":
        return True
    if not pred_norm or not gold_norm or len(pred_norm) > 200 or len(gold_norm) > 200:
        return False
    if not hasattr(signal, "setitimer"):
        try:
            return _sympy_equal(pred_norm, gold_norm)
        except Exception:
            return False
    previous = signal.signal(signal.SIGALRM, _raise_sympy_timeout)
    signal.setitimer(signal.ITIMER_REAL, 1.0)
    try:
        return _sympy_equal(pred_norm, gold_norm)
    except Exception:
        return False
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0.0)
        signal.signal(signal.SIGALRM, previous)


_NEXT_ITEM = re.compile(r"(?:^|\n)\s*(?:Problem|Question)\s*:", re.IGNORECASE)
_LAST_NUMBER = re.compile(
    r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+)|\d+)(?:\.\d+)?"
    r"(?:\s*/\s*[+-]?(?:(?:\d{1,3}(?:,\d{3})+)|\d+)(?:\.\d+)?)?"
)
GSM8K_STOP_STRINGS = ("\nProblem:", "\nQuestion:")
GSM8K_UNRECOVERABLE = (
    "GSM8K generation has no #### line, boxed answer, or trailing number "
    "before the next Problem/Question marker. Regenerate this item; "
    "regrading cannot invent an answer that was cut off."
)


def clip_gsm8k_continuation(text: str) -> str:
    match = _NEXT_ITEM.search(text)
    if match is None:
        return text
    if match.start() == 0:
        return ""
    return text[: match.start()]


def extract_last_number(text: str) -> str | None:
    matches = list(_LAST_NUMBER.finditer(text))
    if not matches:
        return None
    return matches[-1].group(0)


def prediction_answer(text: str, benchmark: str) -> str | None:
    if benchmark == "GSM8K":
        clipped = clip_gsm8k_continuation(text)
        hashed = extract_hash_answer(clipped)
        if hashed:
            return hashed
        boxed = extract_boxed(clipped)
        if boxed:
            return boxed
        return extract_last_number(clipped)
    boxed = extract_boxed(text)
    if boxed:
        return boxed
    return extract_hash_answer(text)


def gold_answer(row: dict[str, Any], benchmark: str) -> str:
    if benchmark == "GSM8K":
        return extract_hash_answer(str(row.get("answer", ""))) or ""
    if row.get("answer") not in (None, ""):
        return str(row["answer"])
    return extract_boxed(str(row.get("solution", ""))) or ""


def load_saved_rows(path: Path) -> list[dict[str, Any]]:
    order: list[str] = []
    latest: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            item_id = str(row["id"])
            if item_id not in latest:
                order.append(item_id)
            latest[item_id] = row
    return [latest[item_id] for item_id in order]


def load_done_ids(path: Path) -> set[str]:
    return {str(row["id"]) for row in load_saved_rows(path)}


def benchmark_for_path(path: Path) -> str:
    name = path.name.lower()
    if "gsm8k" in name:
        return "GSM8K"
    if "math" in name:
        return "MATH-500"
    raise ValueError(f"cannot tell the benchmark from {path.name}")


def grade_saved_row(row: dict[str, Any], benchmark: str | None = None) -> dict[str, Any]:
    graded = dict(row)
    raw = row.get("pred_raw")
    try:
        stored = str(row.get("pred_answer") or "")
        answer = stored
        if benchmark is not None and isinstance(raw, str) and raw != "":
            extracted = prediction_answer(raw, benchmark)
            if extracted:
                answer = extracted
            elif benchmark == "GSM8K":
                answer = ""
        graded["pred_answer"] = answer
        graded["correct"] = bool(answer) and answers_equivalent(answer, str(row.get("gold") or ""))
        graded.pop("grade_error", None)
        if benchmark == "GSM8K" and not answer:
            graded["answer_unrecoverable"] = True
            graded["grade_note"] = GSM8K_UNRECOVERABLE
        else:
            graded.pop("answer_unrecoverable", None)
            graded.pop("grade_note", None)
    except Exception as exc:
        graded["correct"] = False
        graded["grade_error"] = f"{type(exc).__name__}: {exc}"
    return graded


def regrade_jsonl(path: Path) -> tuple[int, int, int, int]:
    benchmark = benchmark_for_path(path)
    rows = [grade_saved_row(row, benchmark) for row in load_saved_rows(path)]
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    temporary.replace(path)
    correct = sum(int(bool(row.get("correct"))) for row in rows)
    errors = sum(1 for row in rows if row.get("grade_error"))
    unrecoverable = sum(1 for row in rows if row.get("answer_unrecoverable"))
    return correct, len(rows), errors, unrecoverable


def eval_prompt(problem: str) -> str:
    return f"{PROMPT_HEAD}{problem.strip()}{PROMPT_TAIL}"


def load_benchmark(name: str) -> list[dict[str, str]]:
    from datasets import load_dataset

    if name == "MATH-500":
        dataset = load_dataset("HuggingFaceH4/MATH-500", split="test")
        rows = []
        for index, row in enumerate(dataset):
            item = dict(row)
            item_id = str(item.get("unique_id") or index)
            problem = str(item["problem"])
            gold = gold_answer(item, "MATH-500")
            rows.append({"id": item_id, "problem": problem, "gold": gold})
        return rows
    if name == "GSM8K":
        dataset = load_dataset("openai/gsm8k", "main", split="test")
        rows = []
        for index, row in enumerate(dataset):
            item = dict(row)
            rows.append(
                {
                    "id": str(index),
                    "problem": str(item["question"]),
                    "gold": gold_answer(item, "GSM8K"),
                }
            )
        return rows
    raise SystemExit(f"unknown benchmark {name}")


def generate_greedy(
    model: Any,
    tokenizer: Any,
    prompts: list[str],
    max_new_tokens: int,
    stop_strings: tuple[str, ...] | None = None,
) -> list[str]:
    import torch

    tokenizer.padding_side = "left"
    encoded = tokenizer(
        prompts,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=1024,
    )
    device = next(model.parameters()).device
    encoded = {key: value.to(device) for key, value in encoded.items()}
    prompt_width = int(encoded["input_ids"].shape[1])
    gen_kwargs: dict[str, Any] = {"max_new_tokens": max_new_tokens, "do_sample": False}
    if stop_strings:
        gen_kwargs["stop_strings"] = list(stop_strings)
        gen_kwargs["tokenizer"] = tokenizer
    try:
        output = model.generate(**encoded, temperature=0.0, **gen_kwargs)
    except ValueError as exc:
        if "temperature" not in str(exc).lower():
            raise
        output = model.generate(**encoded, **gen_kwargs)
    except TypeError:
        gen_kwargs.pop("stop_strings", None)
        gen_kwargs.pop("tokenizer", None)
        output = model.generate(**encoded, **gen_kwargs)
    texts: list[str] = []
    for row in output:
        new_tokens = row[prompt_width:]
        texts.append(tokenizer.decode(new_tokens, skip_special_tokens=True))
    return texts


def run_benchmark(
    model: Any,
    tokenizer: Any,
    benchmark: str,
    output_path: Path,
    batch_size: int,
    max_new_tokens: int,
) -> tuple[int, int, int, int]:
    rows = load_benchmark(benchmark)
    done = load_done_ids(output_path)
    pending = [row for row in rows if row["id"] not in done]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as handle:
        for start in range(0, len(pending), batch_size):
            batch = pending[start : start + batch_size]
            stops = GSM8K_STOP_STRINGS if benchmark == "GSM8K" else None
            predictions = generate_greedy(
                model,
                tokenizer,
                [eval_prompt(row["problem"]) for row in batch],
                max_new_tokens,
                stop_strings=stops,
            )
            for row, prediction in zip(batch, predictions):
                try:
                    answer = prediction_answer(prediction, benchmark) or ""
                except Exception:
                    answer = ""
                raw_record = {
                    "correct": None,
                    "gold": row["gold"],
                    "id": row["id"],
                    "pred_answer": answer,
                    "pred_raw": prediction,
                }
                handle.write(json.dumps(raw_record, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()
                graded = grade_saved_row(raw_record, benchmark)
                handle.write(json.dumps(graded, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()
    return regrade_jsonl(output_path)


def load_model(model_name: str, adapter: Path | None) -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(adapter or model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    try:
        model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype)
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype)
    if adapter is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter)
    if torch.cuda.is_available():
        model = model.to("cuda")
    model.generation_config.pad_token_id = tokenizer.pad_token_id
    model.eval()
    return model, tokenizer


def write_summary(path: Path, args: argparse.Namespace, scores: dict[str, tuple[int, int, int, int]]) -> None:
    benchmarks: dict[str, dict[str, object]] = {}
    for name, (correct, total, n_grade_errors, n_unrecoverable) in scores.items():
        low, high = wilson_interval(correct, total)
        benchmarks[name] = {
            "accuracy": (correct / total) if total else float("nan"),
            "label": "benchmark score",
            "n_answer_unrecoverable": n_unrecoverable,
            "n_correct": correct,
            "n_grade_errors": n_grade_errors,
            "n_total": total,
            "wilson95": [low, high],
        }
    payload = {
        "adapter": None if args.adapter is None else str(args.adapter),
        "arm": args.arm,
        "benchmarks": benchmarks,
        "decoding": {
            "do_sample": False,
            "gsm8k_stop_strings": list(GSM8K_STOP_STRINGS),
            "max_new_tokens": args.max_new_tokens,
            "temperature": 0,
        },
        "differential_testing": False,
        "label": "benchmark score",
        "lean_checked": False,
        "model": args.model,
        "n_answer_unrecoverable": sum(item[3] for item in scores.values()),
        "n_grade_errors": sum(item[2] for item in scores.values()),
        "seed": args.seed,
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", required=True, choices=["base", "lean_unfiltered", "nl_math_control"])
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    parser.add_argument("--adapter", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    parser.add_argument("--regrade-only", action="store_true")
    return parser.parse_args()


def prediction_paths(output_dir: Path) -> dict[str, Path]:
    return {
        "MATH-500": output_dir / "preds_math500.jsonl",
        "GSM8K": output_dir / "preds_gsm8k.jsonl",
    }


def regrade_saved(args: argparse.Namespace) -> dict[str, tuple[int, int, int, int]]:
    scores: dict[str, tuple[int, int, int, int]] = {}
    for benchmark, path in prediction_paths(args.output_dir).items():
        if not path.exists():
            raise SystemExit(f"missing predictions for {benchmark}: {path}")
        scores[benchmark] = regrade_jsonl(path)
    return scores


def needs_generation(args: argparse.Namespace) -> bool:
    for benchmark, path in prediction_paths(args.output_dir).items():
        expected = {row["id"] for row in load_benchmark(benchmark)}
        if not expected.issubset(load_done_ids(path)):
            return True
    return False


def main() -> None:
    args = parse_args()
    marker = args.output_dir / "CELL_DONE"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.regrade_only:
        write_summary(args.output_dir / "eval_summary.json", args, regrade_saved(args))
        marker.write_text("ok\n", encoding="utf-8")
        return
    if marker.exists():
        return
    files = prediction_paths(args.output_dir)
    if not needs_generation(args):
        scores = {name: regrade_jsonl(path) for name, path in files.items()}
        write_summary(args.output_dir / "eval_summary.json", args, scores)
        marker.write_text("ok\n", encoding="utf-8")
        return
    model, tokenizer = load_model(args.model, args.adapter)
    scores = {
        name: run_benchmark(model, tokenizer, name, path, args.batch_size, args.max_new_tokens)
        for name, path in files.items()
    }
    write_summary(args.output_dir / "eval_summary.json", args, scores)
    marker.write_text("ok\n", encoding="utf-8")


if __name__ == "__main__":
    main()
