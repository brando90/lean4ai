"""Exp 05 primary + secondary analysis (Stage 2 mix_2M vs nl_1M, lean_clean_2M, MMLU).

Grader: frozen Exp 04 grader_v2.py (v2.1). Benchmark scores only; no Lean check; no DT.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
EXP03_FOLLOWUP = HERE.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
EXP04_DIR = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04_DIR))
import grader_v2 as g2  # noqa: E402

em = g2.em
SEEDS = (42, 43, 44)
BENCH = {"math500": ("MATH-500", "preds_math500.jsonl"), "gsm8k": ("GSM8K", "preds_gsm8k.jsonl")}
MMLU_SUBSETS = ("abstract_algebra", "college_mathematics", "high_school_mathematics")
BOXED = re.compile(r"\\boxed\s*\{")


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def t_test_df2(ds: list[float]) -> dict[str, Any]:
    m = statistics.mean(ds)
    sd = statistics.stdev(ds)
    if sd == 0:
        return {"mean": round(m, 4), "sd": 0.0, "t": None, "p_two_sided": 0.0 if m != 0 else 1.0, "ci95": [round(m, 4), round(m, 4)]}
    se = sd / math.sqrt(len(ds))
    t = m / se
    assert len(ds) == 3
    p = 1.0 - abs(t) / math.sqrt(2.0 + t * t)  # exact two-sided Student t with df = 2
    t_crit = 4.302652729911275  # t_{0.975, df=2}
    return {
        "mean": round(m, 4),
        "sd": round(sd, 4),
        "t": round(t, 3),
        "p_two_sided": p,
        "ci95": [round(m - t_crit * se, 4), round(m + t_crit * se, 4)],
    }


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / (2 ** n))


def load_boxed_preds(path: Path, bench: str) -> dict[str, dict[str, Any]]:
    rows = em.load_saved_rows(path)
    out: dict[str, dict[str, Any]] = {}
    for r in rows:
        ok = g2.grade_row_v2(r, bench)
        raw = r.get("pred_raw") or ""
        ans = em.prediction_answer(raw, bench) or ""
        out[str(r["id"])] = {"c": int(ok), "boxed": bool(BOXED.search(raw)), "noans": not ans.strip()}
    return out


def exp04_cell_dir(cell: str, seed: int | None) -> Path:
    if cell == "base":
        return EXP03_FOLLOWUP / "base" / "seed_42" / "eval_boxed_instruction"
    if seed == 42:
        return EXP03_FOLLOWUP / cell / "seed_42" / "eval_boxed_instruction"
    return EXP04_DIR / "results" / "runs" / cell / f"seed_{seed}" / "eval_boxed_instruction"


def summarize_cell(d: dict[str, dict[str, Any]]) -> dict[str, Any]:
    n = len(d)
    k = sum(x["c"] for x in d.values())
    return {
        "n": n,
        "correct": k,
        "acc": round(k / n, 4),
        "wilson95": wilson(k, n),
        "boxed_share": round(sum(x["boxed"] for x in d.values()) / n, 4),
        "no_answer_share": round(sum(x["noans"] for x in d.values()) / n, 4),
    }


def pair_contrast(arm_a: dict[int, dict[str, dict[str, Any]]], arm_b: dict[int, dict[str, dict[str, Any]]]) -> dict[str, Any]:
    deltas = []
    per_seed = {}
    for s in SEEDS:
        a, b = arm_a[s], arm_b[s]
        acc_a = sum(x["c"] for x in a.values()) / len(a)
        acc_b = sum(x["c"] for x in b.values()) / len(b)
        deltas.append(acc_a - acc_b)
        ids = sorted(set(a) & set(b))
        a_only = sum(a[i]["c"] and not b[i]["c"] for i in ids)
        b_only = sum(b[i]["c"] and not a[i]["c"] for i in ids)
        per_seed[str(s)] = {"delta": round(acc_a - acc_b, 4), "a_only": a_only, "b_only": b_only, "mcnemar_p": mcnemar_exact(a_only, b_only)}
    return {"deltas": [round(x, 4) for x in deltas], **t_test_df2(deltas), "per_seed": per_seed}


def load_mmlu_arm(runs: Path, arm: str, seed: int | None) -> dict[str, Any] | None:
    p = (runs / "base" / "eval_mmlu" / "mmlu_summary.json") if arm == "base" else (runs / arm / f"seed_{seed}" / "eval_mmlu" / "mmlu_summary.json")
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def analyze_mmlu(runs: Path, arms: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {"cells": {}, "contrasts_vs_nl_2M": {}, "contrasts_vs_base": {}, "mix_vs_nl_1M": {}}
    base_m = load_mmlu_arm(runs, "base", None)
    if base_m is not None:
        out["cells"]["base"] = {s: base_m["subsets"][s]["accuracy"] for s in MMLU_SUBSETS} | {"pooled": base_m["pooled"]["accuracy"]}
    loaded: dict[str, dict[int, dict[str, Any]]] = {}
    for arm in arms:
        per_s: dict[int, dict[str, Any]] = {}
        for s in SEEDS:
            m = load_mmlu_arm(runs, arm, s)
            if m is not None:
                per_s[s] = m
                out["cells"][f"{arm}/seed_{s}"] = {sub: m["subsets"][sub]["accuracy"] for sub in MMLU_SUBSETS} | {"pooled": m["pooled"]["accuracy"]}
        if len(per_s) == 3:
            loaded[arm] = per_s
    for sub in (*MMLU_SUBSETS, "pooled"):
        get_acc = lambda m, k=sub: m["pooled"]["accuracy"] if k == "pooled" else m["subsets"][k]["accuracy"]  # noqa: E731
        if "mix_2M" in loaded and "nl_1M" in loaded:
            ds = [get_acc(loaded["mix_2M"][s]) - get_acc(loaded["nl_1M"][s]) for s in SEEDS]
            out["mix_vs_nl_1M"][sub] = {"deltas": [round(x, 4) for x in ds], **t_test_df2(ds)}
        if "nl_2M" in loaded:
            for arm in loaded:
                if arm == "nl_2M":
                    continue
                ds = [get_acc(loaded[arm][s]) - get_acc(loaded["nl_2M"][s]) for s in SEEDS]
                out["contrasts_vs_nl_2M"][f"{arm}/{sub}"] = {"deltas": [round(x, 4) for x in ds], **t_test_df2(ds)}
        if base_m is not None:
            for arm in loaded:
                ds = [get_acc(loaded[arm][s]) - get_acc(base_m) for s in SEEDS]
                out["contrasts_vs_base"][f"{arm}/{sub}"] = {"deltas": [round(x, 4) for x in ds], **t_test_df2(ds)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=HERE / "results" / "runs")
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp05_summary.json")
    args = ap.parse_args()

    res: dict[str, Any] = {
        "label": "benchmark score; Exp 05 Stage 2 (mix_2M vs nl_1M, lean_clean_2M) + MMLU; grader v2.1; no Lean check; no DT",
        "cells": {},
        "stage2_primary": {},
        "secondary": {},
    }
    has_clean = all((args.runs / "lean_clean_2M" / f"seed_{s}" / "eval_boxed_instruction" / "preds_math500.jsonl").exists() for s in SEEDS)

    for b, (bench, fname) in BENCH.items():
        base = load_boxed_preds(exp04_cell_dir("base", None) / fname, bench)
        res["cells"][f"base/{b}"] = summarize_cell(base)
        arms_data: dict[str, dict[int, dict[str, dict[str, Any]]]] = {
            "lean_2M": {}, "nl_2M": {}, "nl_1M": {}, "mix_2M": {},
        }
        if has_clean:
            arms_data["lean_clean_2M"] = {}
        for s in SEEDS:
            arms_data["lean_2M"][s] = load_boxed_preds(exp04_cell_dir("lean_2M", s) / fname, bench)
            arms_data["nl_2M"][s] = load_boxed_preds(exp04_cell_dir("nl_2M", s) / fname, bench)
            arms_data["nl_1M"][s] = load_boxed_preds(args.runs / "nl_1M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            arms_data["mix_2M"][s] = load_boxed_preds(args.runs / "mix_2M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            if has_clean:
                arms_data["lean_clean_2M"][s] = load_boxed_preds(args.runs / "lean_clean_2M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            for arm_name in arms_data:
                res["cells"][f"{arm_name}/seed_{s}/{b}"] = summarize_cell(arms_data[arm_name][s])
        res["stage2_primary"][b] = pair_contrast(arms_data["mix_2M"], arms_data["nl_1M"])
        res["secondary"][f"{b}/mix_2M_minus_nl_2M"] = pair_contrast(arms_data["mix_2M"], arms_data["nl_2M"])
        res["secondary"][f"{b}/nl_1M_minus_nl_2M"] = pair_contrast(arms_data["nl_1M"], arms_data["nl_2M"])
        if has_clean:
            res["secondary"][f"{b}/lean_clean_2M_minus_lean_2M"] = pair_contrast(arms_data["lean_clean_2M"], arms_data["lean_2M"])
            res["secondary"][f"{b}/lean_clean_2M_minus_nl_2M"] = pair_contrast(arms_data["lean_clean_2M"], arms_data["nl_2M"])
            d_cb = [sum(x["c"] for x in arms_data["lean_clean_2M"][s].values()) / len(base) - sum(x["c"] for x in base.values()) / len(base) for s in SEEDS]
            res["secondary"][f"{b}/lean_clean_2M_minus_base"] = {"deltas": [round(x, 4) for x in d_cb], **t_test_df2(d_cb)}

    pm = res["stage2_primary"]["math500"]
    if all(d < 0 for d in pm["deltas"]) and pm["p_two_sided"] < 0.025:
        verdict = "active_content_harm (mix_2M < nl_1M on 3/3 seeds, p < 0.025)"
    elif all(d > 0 for d in pm["deltas"]) and pm["p_two_sided"] < 0.025:
        verdict = "positive_transfer (mix_2M > nl_1M on 3/3 seeds, p < 0.025)"
    elif abs(pm["mean"]) <= 0.015 and pm["p_two_sided"] >= 0.025:
        verdict = "inert_task_format_displacement (|mix_2M - nl_1M| <= 1.5 pp, p >= 0.025)"
    else:
        verdict = "inconclusive_or_moderate_shift"
    res["verdict_stage2_math500"] = verdict
    mmlu_arms = ["lean_2M", "nl_2M", "nl_1M", "mix_2M"] + (["lean_clean_2M"] if has_clean else [])
    res["mmlu"] = analyze_mmlu(args.runs, mmlu_arms)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdict_stage2_math500": verdict, "stage2_primary": res["stage2_primary"]}, indent=2))


if __name__ == "__main__":
    main()
