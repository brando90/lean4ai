"""Exp 09 (CPU, exploratory): optimizer-step context and answer-format reading of the
Exp 05 Stage 2 mixture arm (mix_2M = 1M Lean + 1M NL) against nl_1M, nl_2M, lean_2M,
lean_124steps and base.

All accuracy metrics are benchmark scores (instructed-boxed eval, frozen grader v2.1;
no Lean check, no differential testing).
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments"
E03 = E / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup"
E04 = E / "04_h1_format_controlled_seed_replication_start_13Dec2026"
E05 = E / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/runs"
E08 = E / "08_step_matched_and_llama3_replication_start_26Dec2026/results/runs"
sys.path.insert(0, str(E04))
from grader_v2 import grade_row_v2  # noqa: E402

SEEDS = [42, 43, 44]


def pred_path(arm: str, seed: int, bench: str) -> Path:
    fn = "preds_math500.jsonl" if bench == "MATH-500" else "preds_gsm8k.jsonl"
    if arm == "base":
        return E03 / "base/seed_42/eval_boxed_instruction" / fn
    if arm in ("lean_2M", "nl_2M"):
        if seed == 42:
            return E03 / arm / "seed_42/eval_boxed_instruction" / fn
        return E04 / f"results/runs/{arm}/seed_{seed}/eval_boxed_instruction" / fn
    if arm in ("mix_2M", "nl_1M", "lean_clean_2M"):
        return E05 / arm / f"seed_{seed}/eval_boxed_instruction" / fn
    if arm == "lean_124steps":
        return E08 / arm / f"seed_{seed}/eval_boxed_instruction" / fn
    raise ValueError(arm)


def steps(arm: str, seed: int):
    cands = {
        "mix_2M": E05 / f"mix_2M/seed_{seed}/train_metrics.json",
        "nl_1M": E05 / f"nl_1M/seed_{seed}/train_metrics.json",
        "lean_clean_2M": E05 / f"lean_clean_2M/seed_{seed}/train_metrics.json",
        "lean_124steps": E08 / f"lean_124steps/seed_{seed}/train_metrics.json",
        "lean_2M": E04 / f"results/runs/lean_2M/seed_{seed}/train_metrics.json",
        "nl_2M": E04 / f"results/runs/nl_2M/seed_{seed}/train_metrics.json",
    }
    p = cands.get(arm)
    if p is None or not p.exists():
        return None
    m = json.loads(p.read_text())
    return {"global_step": m["global_step"], "train_tokens": m["train_tokens"], "train_rows": m["train_rows"]}


def load(arm, seed, bench):
    rows = [json.loads(l) for l in pred_path(arm, seed, bench).read_text().splitlines() if l.strip()]
    out = {}
    for r in rows:
        out[r["id"]] = {
            "correct": bool(grade_row_v2(r, bench)),
            "boxed": "\\boxed" in r.get("pred_raw", ""),
            "has_answer": bool(str(r.get("pred_answer", "") or "").strip()),
            "chars": len(r.get("pred_raw", "")),
        }
    return out


def t_p_df2(d):
    m = statistics.mean(d)
    sd = statistics.stdev(d)
    if sd == 0:
        return m, sd, None, 0.0 if m != 0 else 1.0
    t = m / (sd / math.sqrt(len(d)))
    # two-sided p for Student t, df=2: P(|T|>t) = 1 - |t|/sqrt(2+t^2)
    p = 1 - abs(t) / math.sqrt(2 + t * t)
    return m, sd, t, p


def main():
    arms = ["base", "nl_1M", "nl_2M", "mix_2M", "lean_2M", "lean_clean_2M", "lean_124steps"]
    res = {"label": "benchmark score; exploratory CPU analysis; no Lean check; no DT", "cells": {}, "steps": {}}
    data = {}
    for bench in ("MATH-500", "GSM8K"):
        for arm in arms:
            for seed in ([42] if arm == "base" else SEEDS):
                rows = load(arm, seed, bench)
                data[(bench, arm, seed)] = rows
                n = len(rows)
                c = sum(v["correct"] for v in rows.values())
                res["cells"][f"{bench}/{arm}/{seed}"] = {
                    "n": n,
                    "correct": c,
                    "benchmark_score": c / n,
                    "boxed_share": sum(v["boxed"] for v in rows.values()) / n,
                    "no_answer_share": sum(not v["has_answer"] for v in rows.values()) / n,
                    "mean_chars": statistics.mean(v["chars"] for v in rows.values()),
                }
    for arm in arms[1:]:
        res["steps"][arm] = {str(s): steps(arm, s) for s in SEEDS}

    contrasts = {}
    pairs = [("mix_2M", "nl_1M"), ("mix_2M", "nl_2M"), ("mix_2M", "lean_2M"), ("nl_1M", "nl_2M"),
             ("mix_2M", "base"), ("lean_124steps", "nl_2M")]
    for bench in ("MATH-500", "GSM8K"):
        for a, b in pairs:
            d = []
            for s in SEEDS:
                ca = res["cells"][f"{bench}/{a}/{s}"]["benchmark_score"]
                cb = res["cells"][f"{bench}/{b}/{42 if b == 'base' else s}"]["benchmark_score"]
                d.append(ca - cb)
            m, sd, t, p = t_p_df2(d)
            contrasts[f"{bench}/{a}-{b}"] = {"deltas": d, "mean": m, "sd": sd, "t": t, "p_two_sided": p}
    res["contrasts"] = contrasts

    # Format-sufficiency bound: credit every mix item with no extracted answer as correct.
    bounds = {}
    for bench in ("MATH-500", "GSM8K"):
        for comp in ("nl_1M", "nl_2M"):
            rows = []
            for s in SEEDS:
                mix = data[(bench, "mix_2M", s)]
                n = len(mix)
                ub = (sum(v["correct"] for v in mix.values()) + sum((not v["has_answer"]) and (not v["correct"]) for v in mix.values())) / n
                cc = res["cells"][f"{bench}/{comp}/{s}"]["benchmark_score"]
                rows.append({"seed": s, "mix_upper_bound": ub, "comparator": cc, "bound_minus_comparator": ub - cc})
            bounds[f"{bench}/mix_upper_bound-{comp}"] = rows
    res["format_sufficiency_bound"] = bounds

    # Forgetting vs base on MATH-500
    forget = {}
    base = data[("MATH-500", "base", 42)]
    base_correct = {i for i, v in base.items() if v["correct"]}
    for arm in ("nl_1M", "nl_2M", "mix_2M", "lean_2M", "lean_124steps"):
        per = []
        sets = []
        for s in SEEDS:
            a = data[("MATH-500", arm, s)]
            f = {i for i in base_correct if not a[i]["correct"]}
            fw = {i for i in f if a[i]["has_answer"]}
            g = {i for i in a if a[i]["correct"] and i not in base_correct}
            sets.append(f)
            per.append({"seed": s, "forgotten": len(f), "forgotten_with_answer": len(fw), "gained": len(g)})
        forget[arm] = {"base_correct": len(base_correct), "per_seed": per,
                       "mean_forgotten": statistics.mean(x["forgotten"] for x in per),
                       "mean_forgotten_with_answer": statistics.mean(x["forgotten_with_answer"] for x in per),
                       "unanimous_forgotten": len(set.intersection(*sets))}
    res["forgetting_math500"] = forget

    # Subject breakdown for mix vs nl_1M (MATH-500)
    subj = {}
    for s in SEEDS:
        for i in data[("MATH-500", "mix_2M", s)]:
            sj = i.split("/")[1]
            subj.setdefault(sj, {"n": 0})
    for sj in subj:
        ids = [i for i in base if i.split("/")[1] == sj]
        subj[sj]["n"] = len(ids)
        for arm in ("base", "nl_1M", "nl_2M", "mix_2M", "lean_2M"):
            vals = []
            for s in ([42] if arm == "base" else SEEDS):
                a = data[("MATH-500", arm, s)]
                vals.append(sum(a[i]["correct"] for i in ids) / len(ids))
            subj[sj][arm] = statistics.mean(vals)
        subj[sj]["mix_minus_nl_1M"] = subj[sj]["mix_2M"] - subj[sj]["nl_1M"]
    res["subject_math500"] = subj

    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    (out / "mix_step_context_summary.json").write_text(json.dumps(res, indent=1, sort_keys=True))
    print(json.dumps({k: res[k] for k in ("steps", "contrasts")}, indent=1))


if __name__ == "__main__":
    main()
