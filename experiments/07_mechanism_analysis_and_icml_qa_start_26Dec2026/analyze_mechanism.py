"""Deterministic mechanism, forgetting, subject-breakdown, and optimizer-step audit
for Exp 03 & Exp 04 MATH-500 predictions (instructed-boxed eval, grader v2.1).

All accuracy metrics are benchmark scores (no Lean check, no differential testing).
"""

from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EXP04_DIR = REPO_ROOT / "experiments/04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04_DIR))
from grader_v2 import grade_row_v2  # noqa: E402

PRED_PATHS = {
    "base": REPO_ROOT / "experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/base/seed_42/eval_boxed_instruction/preds_math500.jsonl",
    "lean_42": REPO_ROOT / "experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/lean_2M/seed_42/eval_boxed_instruction/preds_math500.jsonl",
    "lean_43": EXP04_DIR / "results/runs/lean_2M/seed_43/eval_boxed_instruction/preds_math500.jsonl",
    "lean_44": EXP04_DIR / "results/runs/lean_2M/seed_44/eval_boxed_instruction/preds_math500.jsonl",
    "nl_42": REPO_ROOT / "experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/nl_2M/seed_42/eval_boxed_instruction/preds_math500.jsonl",
    "nl_43": EXP04_DIR / "results/runs/nl_2M/seed_43/eval_boxed_instruction/preds_math500.jsonl",
    "nl_44": EXP04_DIR / "results/runs/nl_2M/seed_44/eval_boxed_instruction/preds_math500.jsonl",
}

TRAIN_METRICS_PATHS = {
    "lean_43": EXP04_DIR / "results/runs/lean_2M/seed_43/train_metrics.json",
    "lean_44": EXP04_DIR / "results/runs/lean_2M/seed_44/train_metrics.json",
    "nl_43": EXP04_DIR / "results/runs/nl_2M/seed_43/train_metrics.json",
    "nl_44": EXP04_DIR / "results/runs/nl_2M/seed_44/train_metrics.json",
}

LEAN_LEAK_RE = re.compile(r"\b(sorry|by\s+intro|rw\s*\[|simp\s*\[|linarith|nlinarith|ring_nf|omega|exact\s|apply\s|⊢|∀|∃)\b")


def load_preds(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for r in rows:
        r["v2_correct"] = bool(grade_row_v2(r, "math500"))
        r["subject"] = r["id"].split("/")[1] if "/" in r["id"] else "unknown"
        r["has_answer"] = bool(r.get("pred_answer", "").strip())
        r["raw_len"] = len(r.get("pred_raw", ""))
        r["has_lean_tactic_leak"] = bool(LEAN_LEAK_RE.search(r.get("pred_raw", "")))
    return rows


def main() -> None:
    data = {k: load_preds(p) for k, p in PRED_PATHS.items()}
    n_total = len(data["base"])
    assert all(len(v) == n_total for v in data.values()), "Mismatched item counts"

    # 1. Aggregate & failure-mode breakdown
    cells = {}
    for k, rows in data.items():
        n_correct = sum(r["v2_correct"] for r in rows)
        no_ans = sum(not r["has_answer"] for r in rows)
        wrong_w_ans = sum((not r["v2_correct"]) and r["has_answer"] for r in rows)
        tactic_leak = sum(r["has_lean_tactic_leak"] for r in rows)
        cells[k] = {
            "n_total": n_total,
            "n_correct": n_correct,
            "benchmark_score": round(n_correct / n_total, 6),
            "no_answer_count": no_ans,
            "no_answer_rate": round(no_ans / n_total, 6),
            "wrong_with_answer_count": wrong_w_ans,
            "wrong_with_answer_rate": round(wrong_w_ans / n_total, 6),
            "mean_chars": round(statistics.mean(r["raw_len"] for r in rows), 1),
            "median_chars": round(statistics.median(r["raw_len"] for r in rows), 1),
            "lean_tactic_leak_count": tactic_leak,
        }

    # 2. Per-subject MATH-500 benchmark score
    subjects = sorted({r["subject"] for r in data["base"]})
    per_subject = {}
    for sub in subjects:
        idxs = [i for i, r in enumerate(data["base"]) if r["subject"] == sub]
        b = sum(data["base"][i]["v2_correct"] for i in idxs) / len(idxs)
        l_seeds = [sum(data[f"lean_{s}"][i]["v2_correct"] for i in idxs) / len(idxs) for s in (42, 43, 44)]
        n_seeds = [sum(data[f"nl_{s}"][i]["v2_correct"] for i in idxs) / len(idxs) for s in (42, 43, 44)]
        l_mean = statistics.mean(l_seeds)
        n_mean = statistics.mean(n_seeds)
        per_subject[sub] = {
            "n": len(idxs),
            "base": round(b, 6),
            "lean_mean": round(l_mean, 6),
            "nl_mean": round(n_mean, 6),
            "lean_minus_base": round(l_mean - b, 6),
            "lean_minus_nl": round(l_mean - n_mean, 6),
        }

    # 3. Forgetting vs. new-solve transition matrix vs base
    transitions = {}
    for arm in ("lean", "nl"):
        per_seed = []
        for s in (42, 43, 44):
            rows = data[f"{arm}_{s}"]
            keep_c = sum(data["base"][i]["v2_correct"] and rows[i]["v2_correct"] for i in range(n_total))
            forget = sum(data["base"][i]["v2_correct"] and (not rows[i]["v2_correct"]) for i in range(n_total))
            forget_with_ans = sum(data["base"][i]["v2_correct"] and (not rows[i]["v2_correct"]) and rows[i]["has_answer"] for i in range(n_total))
            gain = sum((not data["base"][i]["v2_correct"]) and rows[i]["v2_correct"] for i in range(n_total))
            keep_w = sum((not data["base"][i]["v2_correct"]) and (not rows[i]["v2_correct"]) for i in range(n_total))
            assert keep_c + forget + gain + keep_w == n_total
            per_seed.append({
                "seed": s,
                "keep_correct": keep_c,
                "forget": forget,
                "forget_with_extractable_answer": forget_with_ans,
                "gain": gain,
                "keep_wrong": keep_w,
                "net": gain - forget,
            })
        unan_forget = sum(
            data["base"][i]["v2_correct"] and all(not data[f"{arm}_{s}"][i]["v2_correct"] for s in (42, 43, 44))
            for i in range(n_total)
        )
        unan_forget_ans = sum(
            data["base"][i]["v2_correct"] and all((not data[f"{arm}_{s}"][i]["v2_correct"]) and data[f"{arm}_{s}"][i]["has_answer"] for s in (42, 43, 44))
            for i in range(n_total)
        )
        unan_gain = sum(
            (not data["base"][i]["v2_correct"]) and all(data[f"{arm}_{s}"][i]["v2_correct"] for s in (42, 43, 44))
            for i in range(n_total)
        )
        transitions[arm] = {
            "per_seed": per_seed,
            "mean_forget": round(statistics.mean(x["forget"] for x in per_seed), 2),
            "mean_forget_with_extractable_answer": round(statistics.mean(x["forget_with_extractable_answer"] for x in per_seed), 2),
            "mean_gain": round(statistics.mean(x["gain"] for x in per_seed), 2),
            "mean_net": round(statistics.mean(x["net"] for x in per_seed), 2),
            "unanimous_3of3_forget": unan_forget,
            "unanimous_3of3_forget_with_extractable_answer": unan_forget_ans,
            "unanimous_3of3_gain": unan_gain,
        }

    # 4. Optimizer-update confound audit from Exp 04 train_metrics.json
    train_audit = {}
    for k, p in TRAIN_METRICS_PATHS.items():
        if p.exists():
            m = json.loads(p.read_text())
            hp = m.get("hyperparameters", {}) if isinstance(m.get("hyperparameters"), dict) else {}
            train_audit[k] = {
                "train_rows": m.get("train_rows"),
                "train_tokens": m.get("train_tokens"),
                "global_step": m.get("global_step"),
                "warmup_ratio": hp.get("warmup_ratio"),
                "train_loss": round(float(m["train_loss"]), 6) if "train_loss" in m else None,
            }

    out = {
        "label": "benchmark score (MATH-500 instructed-boxed eval, grader v2.1; no Lean check; no DT)",
        "n_total": n_total,
        "cells": cells,
        "per_subject": per_subject,
        "transitions_vs_base": transitions,
        "optimizer_update_audit": train_audit,
    }
    out_path = Path(__file__).resolve().parent / "results/mechanism_summary.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print("WROTE:", out_path)
    print("OPTIMIZER AUDIT:", json.dumps(train_audit, indent=2))
    print("TRANSITIONS:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "per_seed"} for k, v in transitions.items()}, indent=2))


if __name__ == "__main__":
    main()
