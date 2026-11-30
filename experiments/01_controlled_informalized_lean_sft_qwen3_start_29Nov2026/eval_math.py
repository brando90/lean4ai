"""Greedy benchmark-score evaluation for MATH-500 and GSM8K."""

from __future__ import annotations

import argparse
import json
import math
import re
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


def _frac_to_slash(text: str) -> str:
    pattern = re.compile(r"\\d?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
    current = text
    for _ in range(8):
        updated = pattern.sub(r"(\1)/(\2)", current)
        if updated == current:
            break
        current = updated
    return current


def normalize_answer(raw: str) -> str:
    text = raw.strip()
    text = text.replace("$", "")
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\!", "").replace("\\,", "").replace("\\;", "")
    text = _frac_to_slash(text)
    text = re.sub(r"\\text\s*\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\mathrm\s*\{([^{}]*)\}", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "")
    text = text.replace("\\%", "")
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


def answers_equivalent(prediction: str, gold: str) -> bool:
    pred_norm = normalize_answer(prediction)
    gold_norm = normalize_answer(gold)
    if pred_norm == gold_norm and pred_norm != "":
        return True
    if not pred_norm or not gold_norm or len(pred_norm) > 200 or len(gold_norm) > 200:
        return False
    try:
        import sympy
        from sympy.parsing.sympy_parser import (
            implicit_multiplication_application,
            parse_expr,
            standard_transformations,
        )
    except ImportError:
        return False
    transforms = standard_transformations + (implicit_multiplication_application,)
    try:
        pred_expr = parse_expr(pred_norm, transformations=transforms, evaluate=True)
        gold_expr = parse_expr(gold_norm, transformations=transforms, evaluate=True)
        return bool(sympy.simplify(pred_expr - gold_expr) == 0)
    except (SyntaxError, TypeError, ValueError, sympy.SympifyError):
        return False


def prediction_answer(text: str, benchmark: str) -> str | None:
    if benchmark == "GSM8K":
        hashed = extract_hash_answer(text)
        if hashed:
            return hashed
        return extract_boxed(text)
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


def load_done_ids(path: Path) -> set[str]:
    done: set[str] = set()
    if not path.exists():
        return done
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            done.add(str(json.loads(line)["id"]))
    return done


def score_file(path: Path) -> tuple[int, int]:
    correct = 0
    total = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            total += 1
            correct += int(bool(row["correct"]))
    return correct, total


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


def generate_greedy(model: Any, tokenizer: Any, prompts: list[str], max_new_tokens: int) -> list[str]:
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
    try:
        output = model.generate(**encoded, temperature=0.0, **gen_kwargs)
    except ValueError as exc:
        if "temperature" not in str(exc).lower():
            raise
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
) -> tuple[int, int]:
    rows = load_benchmark(benchmark)
    done = load_done_ids(output_path)
    pending = [row for row in rows if row["id"] not in done]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("a", encoding="utf-8") as handle:
        for start in range(0, len(pending), batch_size):
            batch = pending[start : start + batch_size]
            predictions = generate_greedy(
                model,
                tokenizer,
                [eval_prompt(row["problem"]) for row in batch],
                max_new_tokens,
            )
            for row, prediction in zip(batch, predictions):
                answer = prediction_answer(prediction, benchmark) or ""
                record = {
                    "correct": answers_equivalent(answer, row["gold"]) if answer else False,
                    "gold": row["gold"],
                    "id": row["id"],
                    "pred_answer": answer,
                    "pred_raw": prediction,
                }
                handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            handle.flush()
    return score_file(output_path)


def load_model(model_name: str, adapter: Path | None) -> tuple[Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(adapter or model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype)
    if adapter is not None:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter)
    if torch.cuda.is_available():
        model = model.to("cuda")
    model.generation_config.pad_token_id = tokenizer.pad_token_id
    model.eval()
    return model, tokenizer


def write_summary(path: Path, args: argparse.Namespace, scores: dict[str, tuple[int, int]]) -> None:
    benchmarks: dict[str, dict[str, object]] = {}
    for name, (correct, total) in scores.items():
        low, high = wilson_interval(correct, total)
        benchmarks[name] = {
            "accuracy": (correct / total) if total else float("nan"),
            "label": "benchmark score",
            "n_correct": correct,
            "n_total": total,
            "wilson95": [low, high],
        }
    payload = {
        "adapter": None if args.adapter is None else str(args.adapter),
        "arm": args.arm,
        "benchmarks": benchmarks,
        "decoding": {"do_sample": False, "max_new_tokens": args.max_new_tokens, "temperature": 0},
        "differential_testing": False,
        "label": "benchmark score",
        "lean_checked": False,
        "model": args.model,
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
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    marker = args.output_dir / "CELL_DONE"
    if marker.exists():
        return
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model, tokenizer = load_model(args.model, args.adapter)
    scores: dict[str, tuple[int, int]] = {}
    files = {"MATH-500": "preds_math500.jsonl", "GSM8K": "preds_gsm8k.jsonl"}
    for benchmark, filename in files.items():
        scores[benchmark] = run_benchmark(
            model,
            tokenizer,
            benchmark,
            args.output_dir / filename,
            args.batch_size,
            args.max_new_tokens,
        )
    write_summary(args.output_dir / "eval_summary.json", args, scores)
    marker.write_text("ok\n", encoding="utf-8")


if __name__ == "__main__":
    main()
