#!/usr/bin/env python3
"""Exp 08a analysis: 124-step-matched Lean control vs Exp 04 comparators.

All accuracy metrics are benchmark scores. MATH-500 and GSM8K are regraded
with frozen grader v2.1. MMLU is recomputed from option log-probabilities.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXP03 = ROOT / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
EXP04 = ROOT / "04_h1_format_controlled_seed_replication_start_13Dec2026"
EXP05 = ROOT / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026" / "results" / "runs"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

SEEDS = (42, 43, 44)
RUNS = HERE / "results" / "runs" / "lean_124steps"


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def grade_file(path: Path, bench: str) -> dict:
    data = rows(path)
    graded = [bool(g2.grade_row_v2(r, bench)) for r in data]
    online = [bool(r.get("correct")) for r in data]
    flips = sum(int(a != b) for a, b in zip(graded, online))
    k = sum(graded)
    return {"n": len(data), "correct": k, "acc": k / len(data), "online_correct": sum(online), "v21_flips": flips}


def mmlu_dir(path: Path) -> dict:
    subsets = {}
    total_k = total_n = 0
    flag_mismatch = 0
    for subset in ("abstract_algebra", "college_mathematics", "high_school_mathematics"):
        data = rows(path / f"preds_mmlu_{subset}.jsonl")
        k = 0
        for r in data:
            lp = r["option_logprobs"]
            pred = max(lp, key=lp.get)
            ok = pred == r["gold_letter"]
            if bool(r.get("correct")) != ok:
                flag_mismatch += 1
            k += int(ok)
        subsets[subset] = {"correct": k, "n": len(data), "acc": k / len(data)}
        total_k += k
        total_n += len(data)
    return {"correct": total_k, "n": total_n, "acc": total_k / total_n, "subsets": subsets, "flag_mismatch": flag_mismatch}


def comp_boxed(arm: str, seed: int, fname: str) -> Path:
    if seed == 42:
        return EXP03 / arm / "seed_42" / "eval_boxed_instruction" / fname
    return EXP04 / "results" / "runs" / arm / f"seed_{seed}" / "eval_boxed_instruction" / fname


def paired(xs: list[float]) -> dict:
    from scipy import stats
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    if sd == 0:
        t = 0.0 if m == 0 else math.copysign(math.inf, m)
        p = 1.0 if m == 0 else 0.0
        ci = [m, m]
    else:
        t = m / (sd / math.sqrt(len(xs)))
        p = float(2 * stats.t.sf(abs(t), len(xs) - 1))
        crit = float(stats.t.ppf(0.975, len(xs) - 1))
        half = crit * sd / math.sqrt(len(xs))
        ci = [m - half, m + half]
    return {"deltas": xs, "mean": m, "sd": sd, "t": t, "df": len(xs) - 1, "p_two_sided": p, "ci95": ci}


def main() -> None:
    cells = {}
    for s in SEEDS:
        base = RUNS / f"seed_{s}"
        cells[f"lean_124steps/seed_{s}/math500"] = grade_file(base / "eval_boxed_instruction" / "preds_math500.jsonl", "MATH-500")
        cells[f"lean_124steps/seed_{s}/gsm8k"] = grade_file(base / "eval_boxed_instruction" / "preds_gsm8k.jsonl", "GSM8K")
        cells[f"lean_124steps/seed_{s}/mmlu"] = mmlu_dir(base / "eval_mmlu")
        tm = json.loads((base / "train_metrics.json").read_text())
        cells[f"lean_124steps/seed_{s}/train"] = {"global_step": tm["global_step"], "train_tokens": tm["train_tokens"], "train_rows": tm["train_rows"]}

    comps = {"base": {}, "lean_2M": {}, "nl_2M": {}}
    comps["base"]["math500"] = grade_file(EXP03 / "base" / "seed_42" / "eval_boxed_instruction" / "preds_math500.jsonl", "MATH-500")
    comps["base"]["gsm8k"] = grade_file(EXP03 / "base" / "seed_42" / "eval_boxed_instruction" / "preds_gsm8k.jsonl", "GSM8K")
    comps["base"]["mmlu"] = mmlu_dir(EXP05 / "base" / "eval_mmlu")
    for arm in ("lean_2M", "nl_2M"):
        for s in SEEDS:
            comps[arm][f"seed_{s}/math500"] = grade_file(comp_boxed(arm, s, "preds_math500.jsonl"), "MATH-500")
            comps[arm][f"seed_{s}/gsm8k"] = grade_file(comp_boxed(arm, s, "preds_gsm8k.jsonl"), "GSM8K")
            comps[arm][f"seed_{s}/mmlu"] = mmlu_dir(EXP05 / arm / f"seed_{s}" / "eval_mmlu")

    def acc(arm, s, b):
        if arm == "lean_124steps":
            return cells[f"lean_124steps/seed_{s}/{b}"]["acc"]
        if arm == "base":
            return comps["base"][b]["acc"]
        return comps[arm][f"seed_{s}/{b}"]["acc"]

    contrasts = {}
    for b in ("math500", "gsm8k", "mmlu"):
        for other in ("nl_2M", "lean_2M", "base"):
            deltas = [acc("lean_124steps", s, b) - acc(other, s, b) for s in SEEDS]
            contrasts[f"{b}/lean_124steps_minus_{other}"] = paired(deltas)

    m = contrasts["math500/lean_124steps_minus_nl_2M"]
    vs_base = contrasts["math500/lean_124steps_minus_base"]
    vs_lean = contrasts["math500/lean_124steps_minus_lean_2M"]
    rule1 = all(d < 0 for d in m["deltas"]) and m["p_two_sided"] < 0.025 and all(d < 0 for d in vs_base["deltas"])
    still_trails = all(d < 0 for d in m["deltas"])
    rule2 = vs_lean["mean"] > 0.02 and still_trails
    rule3 = abs(m["mean"]) <= 0.015 or (m["mean"] > 0)
    if rule1 and not rule2:
        verdict = "step-confound ruled out"
    elif rule2 and not rule3:
        verdict = "partial step-count effect"
    elif rule3:
        verdict = "step-confound explains harm"
    else:
        verdict = "does not meet a preregistered decision rule"
    # If both rule1 and rule2, report both; prefer the more specific partial label only if recovery exceeds 2pp.
    if rule1 and rule2:
        verdict = "step-confound ruled out, with partial step-count recovery"

    out = {
        "label": "benchmark score",
        "grader": "frozen Exp 04 grader_v2.py (v2.1)",
        "cells": cells,
        "comparators": comps,
        "contrasts": contrasts,
        "decision": {
            "rule1_step_confound_ruled_out": rule1,
            "rule2_partial_step_count_effect": rule2,
            "rule3_step_confound_explains_harm": rule3,
            "verdict": verdict,
        },
    }
    dest = HERE / "results" / "exp08a_summary.json"
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"decision": out["decision"], "contrasts": {k: {"deltas": v["deltas"], "mean": v["mean"], "t": v["t"], "p": v["p_two_sided"]} for k, v in contrasts.items()}}, indent=2))
    for s in SEEDS:
        for b in ("math500", "gsm8k", "mmlu"):
            c = cells[f"lean_124steps/seed_{s}/{b}"]
            extra = ""
            if b != "mmlu":
                extra = f" online={c['online_correct']} flips={c['v21_flips']}"
            else:
                extra = f" flag_mismatch={c['flag_mismatch']}"
            print(f"lean_124steps seed {s} {b}: {c['correct']}/{c['n']} acc={c['acc']:.6f}{extra}")
    print("base", {b: comps["base"][b]["acc"] for b in ("math500", "gsm8k", "mmlu")})
    for arm in ("lean_2M", "nl_2M"):
        for s in SEEDS:
            print(arm, s, {b: comps[arm][f"seed_{s}/{b}"]["acc"] for b in ("math500", "gsm8k", "mmlu")})


if __name__ == "__main__":
    main()

