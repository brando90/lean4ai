"""Exp 11 analysis: Meta-Llama-3.1-8B step-matched 2M Lean vs NL (3 seeds, grader v2.1)."""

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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp11_llama3_summary.json")
    args = ap.parse_args()

    res: dict[str, Any] = {"label": "benchmark score; Exp 11 NousResearch/Meta-Llama-3.1-8B step-matched 2M; grader v2.1; no Lean check; no DT", "cells": {}, "primary": {}, "secondary": {}, "mmlu": {"cells": {}, "contrasts": {}}}
    for b, (bench, fname) in BENCH.items():
        base = load_preds(args.runs / "base" / "eval_boxed_instruction" / fname, bench)
        acc = lambda d: sum(x["c"] for x in d.values()) / len(d)  # noqa: E731
        kb = sum(x["c"] for x in base.values())
        res["cells"][f"base/{b}"] = {"n": len(base), "correct": kb, "acc": round(kb / len(base), 4), "wilson95": wilson(kb, len(base))}
        L, N = {}, {}
        for s in SEEDS:
            L[s] = load_preds(args.runs / "lean_unfiltered" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            N[s] = load_preds(args.runs / "nl_math_control" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            for nm, d in (("lean_2M", L[s]), ("nl_2M", N[s])):
                k = sum(x["c"] for x in d.values())
                res["cells"][f"{nm}/seed_{s}/{b}"] = {"n": len(d), "correct": k, "acc": round(k / len(d), 4), "wilson95": wilson(k, len(d)),
                                                      "boxed_share": round(sum(x["boxed"] for x in d.values()) / len(d), 4),
                                                      "no_answer_share": round(sum(x["noans"] for x in d.values()) / len(d), 4)}
        d_ln = [acc(L[s]) - acc(N[s]) for s in SEEDS]
        d_lb = [acc(L[s]) - acc(base) for s in SEEDS]
        d_nb = [acc(N[s]) - acc(base) for s in SEEDS]
        res["primary"][b] = {"deltas": [round(x, 4) for x in d_ln], **t_df2(d_ln)}
        res["secondary"][f"{b}/lean_minus_base"] = {"deltas": [round(x, 4) for x in d_lb], **t_df2(d_lb)}
        res["secondary"][f"{b}/nl_minus_base"] = {"deltas": [round(x, 4) for x in d_nb], **t_df2(d_nb)}
        if b == "math500":
            ub = {str(s): {"acc_lean": round(acc(L[s]), 4), "no_answer_lean": round(sum(x["noans"] for x in L[s].values()) / len(L[s]), 4),
                           "UB_lean": round(acc(L[s]) + sum(x["noans"] for x in L[s].values()) / len(L[s]), 4), "acc_nl": round(acc(N[s]), 4)} for s in SEEDS}
            for v in ub.values():
                v["UB_below_nl"] = v["UB_lean"] < v["acc_nl"]
            res["secondary"]["math500/format_sufficiency_bound"] = {"per_seed": ub, "all_3_seeds_UB_below_nl": all(v["UB_below_nl"] for v in ub.values())}

    pm, pg = res["primary"]["math500"], res["primary"]["gsm8k"]
    supported = pm["mean"] > 0 and pm["p_two_sided"] < 0.025 and pg["mean"] > 0 and pg["p_two_sided"] < 0.025
    refuted = all(x < 0 for x in pm["deltas"]) and pm["p_two_sided"] < 0.025
    res["verdict_H1_llama3"] = "supported" if supported else ("refuted (harm)" if refuted else "inconclusive on Llama-3.1-8B")

    bm = json.loads((args.runs / "base" / "eval_mmlu" / "mmlu_summary.json").read_text())
    res["mmlu"]["cells"]["base"] = {k: bm["subsets"][k]["accuracy"] for k in bm["subsets"]} | {"pooled": bm["pooled"]["accuracy"]}
    LM, NM = {}, {}
    for s in SEEDS:
        LM[s] = json.loads((args.runs / "lean_unfiltered" / f"seed_{s}" / "eval_mmlu" / "mmlu_summary.json").read_text())
        NM[s] = json.loads((args.runs / "nl_math_control" / f"seed_{s}" / "eval_mmlu" / "mmlu_summary.json").read_text())
        res["mmlu"]["cells"][f"lean_2M/seed_{s}"] = {k: LM[s]["subsets"][k]["accuracy"] for k in LM[s]["subsets"]} | {"pooled": LM[s]["pooled"]["accuracy"]}
        res["mmlu"]["cells"][f"nl_2M/seed_{s}"] = {k: NM[s]["subsets"][k]["accuracy"] for k in NM[s]["subsets"]} | {"pooled": NM[s]["pooled"]["accuracy"]}
    ds_ln = [LM[s]["pooled"]["accuracy"] - NM[s]["pooled"]["accuracy"] for s in SEEDS]
    ds_lb = [LM[s]["pooled"]["accuracy"] - bm["pooled"]["accuracy"] for s in SEEDS]
    res["mmlu"]["contrasts"]["lean_minus_nl_pooled"] = {"deltas": [round(x, 4) for x in ds_ln], **t_df2(ds_ln)}
    res["mmlu"]["contrasts"]["lean_minus_base_pooled"] = {"deltas": [round(x, 4) for x in ds_lb], **t_df2(ds_lb)}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": res["verdict_H1_llama3"], "primary": res["primary"]}, indent=2))


if __name__ == "__main__":
    main()
