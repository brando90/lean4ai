"""Exp 10 analysis: step-matched mixture (63 & 170 steps) and LR=5e-6 sensitivity (grader v2.1)."""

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
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
EXP05_RUNS = HERE.parent / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026" / "results" / "runs"
EXP03_FOLLOWUP = HERE.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

em = g2.em
SEEDS = (42, 43, 44)
BENCH = {"math500": ("MATH-500", "preds_math500.jsonl"), "gsm8k": ("GSM8K", "preds_gsm8k.jsonl")}
BOXED = re.compile(r"\\boxed\s*\{")


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def t_df2(ds: list[float]) -> dict[str, Any]:
    m = statistics.mean(ds)
    sd = statistics.stdev(ds)
    if sd == 0:
        return {"mean": round(m, 4), "sd": 0.0, "t": None, "p_two_sided": 0.0 if m != 0 else 1.0, "ci95": [round(m, 4), round(m, 4)]}
    se = sd / math.sqrt(3)
    t = m / se
    p = 1.0 - abs(t) / math.sqrt(2.0 + t * t)
    return {"mean": round(m, 4), "sd": round(sd, 4), "t": round(t, 3), "p_two_sided": p, "ci95": [round(m - 4.3026527 * se, 4), round(m + 4.3026527 * se, 4)]}


def load_preds(path: Path, bench: str) -> dict[str, dict[str, Any]]:
    rows = em.load_saved_rows(path)
    out = {}
    for r in rows:
        raw = r.get("pred_raw") or ""
        ans = em.prediction_answer(raw, bench) or ""
        out[str(r["id"])] = {"c": int(g2.grade_row_v2(r, bench)), "boxed": bool(BOXED.search(raw)), "noans": not ans.strip()}
    return out


def pair_contrast(a: dict[int, dict[str, Any]], b: dict[int, dict[str, Any]]) -> dict[str, Any]:
    acc = lambda d: sum(x["c"] for x in d.values()) / len(d)  # noqa: E731
    ds = [acc(a[s]) - acc(b[s]) for s in SEEDS]
    return {"deltas": [round(x, 4) for x in ds], **t_df2(ds)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=HERE / "results" / "runs")
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp10_summary.json")
    args = ap.parse_args()

    res: dict[str, Any] = {
        "label": "benchmark score; Exp 10 step-matched mixture (63 & 170 steps) + LR=5e-6 sensitivity; grader v2.1; no Lean check; no DT",
        "cells": {},
        "contrasts": {},
        "verdicts": {},
        "mmlu": {"cells": {}, "contrasts": {}},
    }
    arms = ("mix_63steps", "nl_1M_170steps", "lean_2M_lr5e6", "nl_2M_lr5e6")
    for b, (bench, fname) in BENCH.items():
        base = load_preds(EXP03_FOLLOWUP / "base" / "seed_42" / "eval_boxed_instruction" / fname, bench)
        nl_1m = {s: load_preds(EXP05_RUNS / "nl_1M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
        mix_2m = {s: load_preds(EXP05_RUNS / "mix_2M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
        data: dict[str, dict[int, dict[str, Any]]] = {}
        for arm in arms:
            data[arm] = {}
            for s in SEEDS:
                d = load_preds(args.runs / arm / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
                data[arm][s] = d
                k = sum(x["c"] for x in d.values())
                res["cells"][f"{arm}/seed_{s}/{b}"] = {
                    "n": len(d), "correct": k, "acc": round(k / len(d), 4), "wilson95": wilson(k, len(d)),
                    "boxed_share": round(sum(x["boxed"] for x in d.values()) / len(d), 4),
                    "no_answer_share": round(sum(x["noans"] for x in d.values()) / len(d), 4),
                }
        res["contrasts"][f"{b}/mix_63steps_minus_nl_1M"] = pair_contrast(data["mix_63steps"], nl_1m)
        res["contrasts"][f"{b}/mix_2M_minus_nl_1M_170steps"] = pair_contrast(mix_2m, data["nl_1M_170steps"])
        res["contrasts"][f"{b}/nl_1M_170steps_minus_nl_1M"] = pair_contrast(data["nl_1M_170steps"], nl_1m)
        res["contrasts"][f"{b}/lean_2M_lr5e6_minus_nl_2M_lr5e6"] = pair_contrast(data["lean_2M_lr5e6"], data["nl_2M_lr5e6"])
        acc_b = sum(x["c"] for x in base.values()) / len(base)
        ds_lb = [sum(x["c"] for x in data["lean_2M_lr5e6"][s].values()) / len(base) - acc_b for s in SEEDS]
        res["contrasts"][f"{b}/lean_2M_lr5e6_minus_base"] = {"deltas": [round(x, 4) for x in ds_lb], **t_df2(ds_lb)}

    def classify_mix(c: dict[str, Any]) -> str:
        if all(x < 0 for x in c["deltas"]) and c["p_two_sided"] < 0.025:
            return "active_content_harm"
        if abs(c["mean"]) <= 0.015 and c["p_two_sided"] >= 0.025:
            return "inert"
        return "inconclusive_or_moderate_shift"

    res["verdicts"]["mix_63steps_vs_nl_1M"] = classify_mix(res["contrasts"]["math500/mix_63steps_minus_nl_1M"])
    res["verdicts"]["mix_2M_vs_nl_1M_170steps"] = classify_mix(res["contrasts"]["math500/mix_2M_minus_nl_1M_170steps"])
    c_lr = res["contrasts"]["math500/lean_2M_lr5e6_minus_nl_2M_lr5e6"]
    res["verdicts"]["lr_5e6_confound"] = "lr_overfitting_ruled_out" if (all(x < 0 for x in c_lr["deltas"]) and c_lr["p_two_sided"] < 0.025) else "lr_sensitive_or_inconclusive"

    for arm in arms:
        for s in SEEDS:
            p = args.runs / arm / f"seed_{s}" / "eval_mmlu" / "mmlu_summary.json"
            if p.exists():
                m = json.loads(p.read_text())
                res["mmlu"]["cells"][f"{arm}/seed_{s}"] = {k: m["subsets"][k]["accuracy"] for k in m["subsets"]} | {"pooled": m["pooled"]["accuracy"]}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdicts": res["verdicts"], "math500": {k: v for k, v in res["contrasts"].items() if k.startswith("math500/")}}, indent=2))


if __name__ == "__main__":
    main()
