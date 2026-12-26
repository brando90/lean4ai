"""Zero-format-confound 0-shot log-probability MMLU Math evaluator.

Evaluates cais/mmlu subsets (abstract_algebra, college_mathematics, high_school_mathematics)
by comparing next-token log-probabilities for options " A", " B", " C", " D" immediately after
"Answer:". Zero generation/boxing format confound. Benchmark score; no Lean check; no DT.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

DEFAULT_SUBSETS = ["abstract_algebra", "college_mathematics", "high_school_mathematics"]
LETTERS = ["A", "B", "C", "D"]


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return [round(max(0.0, center - half), 6), round(min(1.0, center + half), 6)]


def format_mmlu_prompt(question: str, choices: list[str], subject: str) -> str:
    pretty_sub = subject.replace("_", " ")
    lines = [
        f"The following is a multiple choice question (with answers) about {pretty_sub}.",
        "",
        question.strip(),
    ]
    for letter, choice in zip(LETTERS, choices):
        lines.append(f"{letter}. {str(choice).strip()}")
    lines.append("Answer:")
    return "\n".join(lines)


def option_token_ids(tokenizer: Any) -> list[int]:
    ids: list[int] = []
    for letter in LETTERS:
        toks = tokenizer.encode(f" {letter}", add_special_tokens=False)
        if len(toks) != 1:
            toks = tokenizer.encode(letter, add_special_tokens=False)
        if len(toks) != 1:
            raise ValueError(f"Expected single token for option {letter}, got {toks}")
        ids.append(int(toks[0]))
    return ids


def score_subset(
    model: Any,
    tokenizer: Any,
    subset: str,
    rows: list[dict[str, Any]],
    opt_ids: list[int],
    max_seq_len: int = 1024,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    import torch
    import torch.nn.functional as F

    device = next(model.parameters()).device
    preds: list[dict[str, Any]] = []
    n_correct = 0
    for idx, row in enumerate(rows):
        prompt = format_mmlu_prompt(str(row["question"]), list(row["choices"]), subset)
        enc = tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=max_seq_len,
            add_special_tokens=False,
        )
        input_ids = enc["input_ids"].to(device)
        with torch.no_grad():
            logits = model(input_ids=input_ids).logits[0, -1, :]
            log_probs = F.log_softmax(logits.float(), dim=-1)
        scores = [float(log_probs[tid].item()) for tid in opt_ids]
        pred_idx = int(max(range(4), key=lambda i: scores[i]))
        gold_idx = int(row["answer"])
        correct = pred_idx == gold_idx
        n_correct += int(correct)
        preds.append(
            {
                "id": f"{subset}_{idx}",
                "subset": subset,
                "gold_idx": gold_idx,
                "gold_letter": LETTERS[gold_idx],
                "pred_idx": pred_idx,
                "pred_letter": LETTERS[pred_idx],
                "option_logprobs": {LETTERS[i]: round(scores[i], 6) for i in range(4)},
                "correct": correct,
            }
        )
    n = len(rows)
    summary = {
        "subset": subset,
        "n_total": n,
        "n_correct": n_correct,
        "accuracy": round(n_correct / n, 6) if n else 0.0,
        "wilson95": wilson_ci(n_correct, n),
    }
    return preds, summary


def load_model_and_tokenizer(model_name: str, adapter: Path | None) -> tuple[Any, Any]:
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    try:
        model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype, device_map="auto")
    except TypeError:
        model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype, device_map="auto")
    if adapter is not None:
        model = PeftModel.from_pretrained(model, str(adapter))
    model.eval()
    return model, tokenizer


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--seed", default="none")
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    ap.add_argument("--adapter", type=Path, default=None)
    ap.add_argument("--output-dir", type=Path, required=True)
    ap.add_argument("--subsets", nargs="+", default=DEFAULT_SUBSETS)
    ap.add_argument("--max-seq-len", type=int, default=1024)
    ap.add_argument("--limit", type=int, default=None)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    from datasets import load_dataset

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "mmlu_summary.json"
    if summary_path.exists():
        print(f"Skipping existing {summary_path}")
        return
    model, tokenizer = load_model_and_tokenizer(args.model, args.adapter)
    opt_ids = option_token_ids(tokenizer)
    subset_summaries: dict[str, Any] = {}
    tot_c = 0
    tot_n = 0
    for sub in args.subsets:
        ds = load_dataset("cais/mmlu", sub, split="test")
        rows = [dict(ds[i]) for i in range(len(ds) if args.limit is None else min(args.limit, len(ds)))]
        preds, summ = score_subset(model, tokenizer, sub, rows, opt_ids, max_seq_len=args.max_seq_len)
        subset_summaries[sub] = summ
        tot_c += summ["n_correct"]
        tot_n += summ["n_total"]
        out_jsonl = args.output_dir / f"preds_mmlu_{sub}.jsonl"
        with out_jsonl.open("w", encoding="utf-8") as fh:
            for r in preds:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"[{args.arm} seed={args.seed}] MMLU {sub}: {summ['n_correct']}/{summ['n_total']} = {summ['accuracy']:.4f}")
    out = {
        "arm": args.arm,
        "seed": args.seed,
        "model": args.model,
        "adapter": str(args.adapter) if args.adapter else None,
        "label": "benchmark score (0-shot option log-prob MMLU; no Lean check; no DT)",
        "option_token_ids": {LETTERS[i]: opt_ids[i] for i in range(4)},
        "subsets": subset_summaries,
        "pooled": {
            "n_total": tot_n,
            "n_correct": tot_c,
            "accuracy": round(tot_c / tot_n, 6) if tot_n else 0.0,
            "wilson95": wilson_ci(tot_c, tot_n),
        },
    }
    summary_path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.output_dir / "MMLU_DONE").write_text("ok\n", encoding="utf-8")


if __name__ == "__main__":
    main()
