#!/usr/bin/env python3
"""Independent recompute of Exp 08a benchmark scores.

Zero shared code with analyze_exp08a.py. Reuses only frozen grader_v2.py (v2.1).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "04_h1_format_controlled_seed_replication_start_13Dec2026"))
import grader_v2 as g2  # noqa: E402

EXP03 = ROOT / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
EXP04R = ROOT / "04_h1_format_controlled_seed_replication_start_13Dec2026" / "results" / "runs"
EXP05R = ROOT / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026" / "results" / "runs"
NEW = HERE / "results" / "runs" / "lean_124steps"
SEEDS = (42, 43, 44)


def load(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def boxed(path: Path, bench: str) -> tuple[int, int]:
    data = load(path)
    k = 0
    for row in data:
        if g2.grade_row_v2(row, bench):
            k += 1
    return k, len(data)


def mmlu(folder: Path) -> tuple[int, int]:
    k = n = 0
    for name in (
        "preds_mmlu_abstract_algebra.jsonl",
        "preds_mmlu_college_mathematics.jsonl",
        "preds_mmlu_high_school_mathematics.jsonl",
    ):
        for row in load(folder / name):
            scores = row["option_logprobs"]
            best = None
            best_v = None
            for letter, val in scores.items():
                if best_v is None or val > best_v:
                    best_v = val
                    best = letter
            n += 1
            if best == row["gold_letter"]:
                k += 1
    return k, n


def comparator_boxed(arm: str, seed: int, fname: str) -> Path:
    if seed == 42:
        return EXP03 / arm / "seed_42" / "eval_boxed_instruction" / fname
    return EXP04R / arm / f"seed_{seed}" / "eval_boxed_instruction" / fname


def t_p_df2(xs: list[float]) -> tuple[float, float, float]:
    n = len(xs)
    mean = sum(xs) / n
    var = sum((x - mean) ** 2 for x in xs) / (n - 1)
    sd = math.sqrt(var)
    t = mean / (sd / math.sqrt(n))
    # Closed form for Student-t df=2: CDF(t) = 1/2 + t / (2 * sqrt(2 + t^2))
    cdf = 0.5 + t / (2.0 * math.sqrt(2.0 + t * t))
    p = 2.0 * (1.0 - cdf) if t >= 0 else 2.0 * cdf
    return mean, t, p


def main() -> None:
    summary = json.loads((HERE / "results" / "exp08a_summary.json").read_text(encoding="utf-8"))
    mismatches = []
    report = {"label": "benchmark score", "cells": {}, "comparators": {}, "contrasts": {}, "mismatches": mismatches}

    new = {}
    for s in SEEDS:
        mk, mn = boxed(NEW / f"seed_{s}" / "eval_boxed_instruction" / "preds_math500.jsonl", "MATH-500")
        gk, gn = boxed(NEW / f"seed_{s}" / "eval_boxed_instruction" / "preds_gsm8k.jsonl", "GSM8K")
        uk, un = mmlu(NEW / f"seed_{s}" / "eval_mmlu")
        new[s] = {"math500": (mk, mn), "gsm8k": (gk, gn), "mmlu": (uk, un)}
        for b, (k, n) in new[s].items():
            rec = summary["cells"][f"lean_124steps/seed_{s}/{b}"]
            report["cells"][f"lean_124steps/seed_{s}/{b}"] = {"correct": k, "n": n, "acc": k / n}
            if k != rec["correct"] or n != rec["n"]:
                mismatches.append(f"lean_124steps seed {s} {b}: {k}/{n} vs {rec['correct']}/{rec['n']}")

    comps = {}
    bk_m, bn_m = boxed(EXP03 / "base" / "seed_42" / "eval_boxed_instruction" / "preds_math500.jsonl", "MATH-500")
    bk_g, bn_g = boxed(EXP03 / "base" / "seed_42" / "eval_boxed_instruction" / "preds_gsm8k.jsonl", "GSM8K")
    bk_u, bn_u = mmlu(EXP05R / "base" / "eval_mmlu")
    comps["base"] = {s: {"math500": (bk_m, bn_m), "gsm8k": (bk_g, bn_g), "mmlu": (bk_u, bn_u)} for s in SEEDS}
    for b, (k, n) in (("math500", (bk_m, bn_m)), ("gsm8k", (bk_g, bn_g)), ("mmlu", (bk_u, bn_u))):
        rec = summary["comparators"]["base"][b]
        if k != rec["correct"] or n != rec["n"]:
            mismatches.append(f"base {b}")
        report["comparators"][f"base/{b}"] = {"correct": k, "n": n, "acc": k / n}

    for arm in ("lean_2M", "nl_2M"):
        comps[arm] = {}
        for s in SEEDS:
            mk, mn = boxed(comparator_boxed(arm, s, "preds_math500.jsonl"), "MATH-500")
            gk, gn = boxed(comparator_boxed(arm, s, "preds_gsm8k.jsonl"), "GSM8K")
            uk, un = mmlu(EXP05R / arm / f"seed_{s}" / "eval_mmlu")
            comps[arm][s] = {"math500": (mk, mn), "gsm8k": (gk, gn), "mmlu": (uk, un)}
            for b, (k, n) in comps[arm][s].items():
                rec = summary["comparators"][arm][f"seed_{s}/{b}"]
                report["comparators"][f"{arm}/seed_{s}/{b}"] = {"correct": k, "n": n, "acc": k / n}
                if k != rec["correct"] or n != rec["n"]:
                    mismatches.append(f"{arm} seed {s} {b}: {k}/{n} vs {rec['correct']}/{rec['n']}")

    for b in ("math500", "gsm8k", "mmlu"):
        for other in ("nl_2M", "lean_2M", "base"):
            deltas = []
            for s in SEEDS:
                a = new[s][b][0] / new[s][b][1]
                c = comps[other][s][b][0] / comps[other][s][b][1]
                deltas.append(a - c)
            mean, t, p = t_p_df2(deltas)
            key = f"{b}/lean_124steps_minus_{other}"
            rec = summary["contrasts"][key]
            report["contrasts"][key] = {"deltas": deltas, "mean": mean, "t": t, "p_two_sided": p}
            if any(abs(x - y) > 1e-12 for x, y in zip(deltas, rec["deltas"])):
                mismatches.append(f"{key} deltas")
            if abs(mean - rec["mean"]) > 1e-12:
                mismatches.append(f"{key} mean")
            if abs(t - rec["t"]) > 1e-6:
                mismatches.append(f"{key} t {t} vs {rec['t']}")
            if abs(p - rec["p_two_sided"]) > 1e-8:
                mismatches.append(f"{key} p {p} vs {rec['p_two_sided']}")

    report["n_mismatches"] = len(mismatches)
    (HERE / "results" / "independent_recompute_exp08a.json").write_text(json.dumps(report, indent=2) + "\n")
    if mismatches:
        print("MISMATCHES", mismatches)
        raise SystemExit(1)
    print("ALL EXP08A RECOMPUTE CHECKS PASSED (0 mismatches)")
    for key, rec in report["contrasts"].items():
        print(f"{key}: mean={rec['mean']:.6f} t={rec['t']:.4f} p={rec['p_two_sided']:.8f}")


if __name__ == "__main__":
    main()

