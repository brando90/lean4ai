"""Exp 13 analysis: Unconfounded response-token-matched Wave 2 prompt isolation (all 167 survivors,
exact 30,215 response tokens) + Exp 10 pure additive content-harm control (nl_373k_1epoch), grader v2.1.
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
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
EXP03_FOLLOWUP = HERE.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
EXP10_RUNS = HERE.parent / "10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026" / "results" / "runs"
EXP12_RUNS = HERE.parent / "12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026" / "results" / "runs"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

em = g2.em
SEEDS = (42, 43, 44)
ARMS = ("wave2_all167_nlprompt", "wave2_all167_idprompt", "nl_373k_1epoch")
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


def acc(d: dict[str, dict[str, Any]]) -> float:
    return sum(x["c"] for x in d.values()) / len(d)


def pair_contrast(a: dict[int, dict[str, Any]], b: dict[int, dict[str, Any]]) -> dict[str, Any]:
    ds = [acc(a[s]) - acc(b[s]) for s in SEEDS]
    return {"deltas": [round(x, 4) for x in ds], **t_df2(ds)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=HERE / "results" / "runs")
    ap.add_argument("--exp10-runs", type=Path, default=EXP10_RUNS)
    ap.add_argument("--exp12-runs", type=Path, default=EXP12_RUNS)
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp13_summary.json")
    args = ap.parse_args()

    res: dict[str, Any] = {
        "label": "benchmark score; Exp 13 unconfounded Wave 2 prompt isolation (167/167 exact 30,215 resp tok, 60 steps) + Exp 10 nl_373k_1epoch control; grader v2.1; no Lean check; no DT",
        "cells": {},
        "contrasts": {},
        "mmlu": {"cells": {}, "contrasts": {}},
    }

    for b, (bench, fname) in BENCH.items():
        base = load_preds(EXP03_FOLLOWUP / "base" / "seed_42" / "eval_boxed_instruction" / fname, bench)
        acc_b = acc(base)
        data: dict[str, dict[int, dict[str, Any]]] = {}
        for arm in ARMS:
            if all((args.runs / arm / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS):
                data[arm] = {}
                for s in SEEDS:
                    d = load_preds(args.runs / arm / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
                    data[arm][s] = d
                    k = sum(x["c"] for x in d.values())
                    res["cells"][f"{arm}/seed_{s}/{b}"] = {
                        "n": len(d),
                        "correct": k,
                        "acc": round(k / len(d), 4),
                        "wilson95": wilson(k, len(d)),
                        "boxed_share": round(sum(x["boxed"] for x in d.values()) / len(d), 4),
                        "no_answer_share": round(sum(x["noans"] for x in d.values()) / len(d), 4),
                    }
                ds_b = [acc(data[arm][s]) - acc_b for s in SEEDS]
                res["contrasts"][f"{b}/{arm}_minus_base"] = {"deltas": [round(x, 4) for x in ds_b], **t_df2(ds_b)}

        if "wave2_all167_nlprompt" in data and "wave2_all167_idprompt" in data:
            res["contrasts"][f"{b}/all167_nlprompt_minus_idprompt"] = pair_contrast(
                data["wave2_all167_nlprompt"], data["wave2_all167_idprompt"]
            )
            if b == "math500":
                ub = {}
                for s in SEEDS:
                    d_id = data["wave2_all167_idprompt"][s]
                    d_nl = data["wave2_all167_nlprompt"][s]
                    a_id = acc(d_id)
                    na_id = sum(x["noans"] for x in d_id.values()) / len(d_id)
                    a_nl = acc(d_nl)
                    ub[str(s)] = {
                        "acc_id": round(a_id, 4),
                        "no_answer_id": round(na_id, 4),
                        "UB_id": round(a_id + na_id, 4),
                        "acc_nl": round(a_nl, 4),
                        "UB_below_nl": (a_id + na_id) < a_nl,
                    }
                res["contrasts"]["math500/all167_id_format_sufficiency_bound"] = {
                    "per_seed": ub,
                    "all_3_seeds_UB_below_nl": all(v["UB_below_nl"] for v in ub.values()),
                }

        if "wave2_all167_nlprompt" in data and all(
            (args.exp12_runs / "nl_math_54k" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS
        ):
            nl12 = {s: load_preds(args.exp12_runs / "nl_math_54k" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
            res["contrasts"][f"{b}/all167_nlprompt_minus_exp12_nl_math_54k"] = pair_contrast(data["wave2_all167_nlprompt"], nl12)

        if "nl_373k_1epoch" in data and all(
            (args.exp10_runs / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS
        ):
            mix63 = {s: load_preds(args.exp10_runs / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
            res["contrasts"][f"{b}/exp10_mix_63steps_minus_nl_373k_1epoch"] = pair_contrast(mix63, data["nl_373k_1epoch"])

    mmlu_data: dict[str, dict[int, float]] = {}
    for arm in ARMS:
        mmlu_data[arm] = {}
        for s in SEEDS:
            p = args.runs / arm / f"seed_{s}" / "eval_mmlu" / "mmlu_summary.json"
            if p.exists():
                m = json.loads(p.read_text(encoding="utf-8"))
                res["mmlu"]["cells"][f"{arm}/seed_{s}"] = {k: m["subsets"][k]["accuracy"] for k in m["subsets"]} | {
                    "pooled": m["pooled"]["accuracy"]
                }
                mmlu_data[arm][s] = m["pooled"]["accuracy"]
    if len(mmlu_data["wave2_all167_nlprompt"]) == 3 and len(mmlu_data["wave2_all167_idprompt"]) == 3:
        ds = [mmlu_data["wave2_all167_nlprompt"][s] - mmlu_data["wave2_all167_idprompt"][s] for s in SEEDS]
        res["mmlu"]["contrasts"]["all167_nlprompt_minus_idprompt"] = {"deltas": [round(x, 4) for x in ds], **t_df2(ds)}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res["contrasts"].items() if k.startswith("math500/")}, indent=2))


if __name__ == "__main__":
    main()
