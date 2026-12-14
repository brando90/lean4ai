"""Exp 04 analysis exactly as PREREG.md specifies (primary rule, secondaries 1-4).

Inputs (all instructed-boxed eval, raw preds from Exp 01 eval_math.py via Exp 03 eval_formatted.py):
  seed 42 + base: ../03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/{lean_2M,nl_2M,base}/seed_42/eval_boxed_instruction/
  seeds 43, 44:   results/runs/{lean_2M,nl_2M}/seed_{43,44}/eval_boxed_instruction/
Grading: grader v2.1 (primary) and Exp 01 v1 (reference). Benchmark score; no Lean check; no DT.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grader_v2 as g2  # noqa: E402

em = g2.em
EXP03 = HERE.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026" / "results" / "followup"
SEEDS = (42, 43, 44)
BENCH = {"math500": ("MATH-500", "preds_math500.jsonl"), "gsm8k": ("GSM8K", "preds_gsm8k.jsonl")}
BOXED = re.compile(r"\\boxed\s*\{")


def cell_dir(runs: Path, cell: str, seed: int | None) -> Path:
    if cell == "base":
        return EXP03 / "base" / "seed_42" / "eval_boxed_instruction"
    if seed == 42:
        return EXP03 / cell / "seed_42" / "eval_boxed_instruction"
    return runs / cell / f"seed_{seed}" / "eval_boxed_instruction"


def load(path: Path, bench: str, grader: str) -> dict[str, dict]:
    rows = em.load_saved_rows(path)
    out = {}
    for r in rows:
        if grader == "v2":
            ok = g2.grade_row_v2(r, bench)
        else:
            ok = bool(em.grade_saved_row(r, bench).get("correct"))
        ans = em.prediction_answer(r.get("pred_raw") or "", bench) or ""
        out[str(r["id"])] = {"c": int(ok), "boxed": bool(BOXED.search(r.get("pred_raw") or "")), "noans": not ans.strip()}
    return out


def wilson(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def t_test_df2(ds: list[float]) -> dict:
    m = statistics.mean(ds)
    sd = statistics.stdev(ds)
    if sd == 0:
        return {"mean": round(m, 4), "sd": 0.0, "t": None, "p_two_sided": 0.0 if m != 0 else 1.0}
    t = m / (sd / math.sqrt(len(ds)))
    assert len(ds) == 3
    p = 1 - abs(t) / math.sqrt(2 + t * t)  # exact two-sided p for Student t with df = 2
    return {"mean": round(m, 4), "sd": round(sd, 4), "t": round(t, 3), "p_two_sided": p}


def mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def discord(a: dict, b: dict) -> tuple[int, int, int]:
    ids = sorted(set(a) & set(b))
    return sum(a[i]["c"] and not b[i]["c"] for i in ids), sum(b[i]["c"] and not a[i]["c"] for i in ids), len(ids)


def analyze(runs: Path, grader: str) -> dict:
    res: dict = {"grader": grader, "cells": {}, "primary": {}, "secondary": {}}
    for b, (bench, fname) in BENCH.items():
        base = load(cell_dir(runs, "base", None) / fname, bench, grader)
        acc = lambda d: sum(x["c"] for x in d.values()) / len(d)  # noqa: E731
        res["cells"][f"base/{b}"] = {"n": len(base), "correct": sum(x["c"] for x in base.values()), "acc": round(acc(base), 4), "wilson95": wilson(sum(x["c"] for x in base.values()), len(base))}
        L, N = {}, {}
        for s in SEEDS:
            L[s] = load(cell_dir(runs, "lean_2M", s) / fname, bench, grader)
            N[s] = load(cell_dir(runs, "nl_2M", s) / fname, bench, grader)
            for name, d in (("lean_2M", L[s]), ("nl_2M", N[s])):
                k = sum(x["c"] for x in d.values())
                res["cells"][f"{name}/seed_{s}/{b}"] = {"n": len(d), "correct": k, "acc": round(k / len(d), 4), "wilson95": wilson(k, len(d)),
                                                        "boxed_share": round(sum(x["boxed"] for x in d.values()) / len(d), 4),
                                                        "no_answer_share": round(sum(x["noans"] for x in d.values()) / len(d), 4)}
        d_ln = [acc(L[s]) - acc(N[s]) for s in SEEDS]
        d_lb = [acc(L[s]) - acc(base) for s in SEEDS]
        d_nb = [acc(N[s]) - acc(base) for s in SEEDS]
        res["primary"][b] = {"deltas_lean_minus_nl": [round(x, 4) for x in d_ln], **t_test_df2(d_ln)}
        res["secondary"][f"{b}/lean_minus_base"] = {"deltas": [round(x, 4) for x in d_lb], **t_test_df2(d_lb)}
        res["secondary"][f"{b}/nl_minus_base"] = {"deltas": [round(x, 4) for x in d_nb], **t_test_df2(d_nb)}
        per, B, C = {}, 0, 0
        for s in SEEDS:
            bb, cc, n = discord(L[s], N[s])
            per[str(s)] = {"lean_only": bb, "nl_only": cc, "n": n, "mcnemar_p": mcnemar(bb, cc)}
            B, C = B + bb, C + cc
        res["secondary"][f"{b}/item_level_lean_vs_nl"] = {"per_seed": per, "stratified_lean_only": B, "stratified_nl_only": C, "stratified_exact_p": mcnemar(B, C)}
        if b == "math500":
            ub = {str(s): {"acc_lean": round(acc(L[s]), 4), "no_answer_lean": round(sum(x["noans"] for x in L[s].values()) / len(L[s]), 4),
                           "UB_lean": round(acc(L[s]) + sum(x["noans"] for x in L[s].values()) / len(L[s]), 4), "acc_nl": round(acc(N[s]), 4)} for s in SEEDS}
            for v in ub.values():
                v["UB_below_nl"] = v["UB_lean"] < v["acc_nl"]
            res["secondary"]["math500/format_sufficiency_bound"] = {"per_seed": ub, "all_3_seeds_UB_below_nl": all(v["UB_below_nl"] for v in ub.values())}
    pm, pg = res["primary"]["math500"], res["primary"]["gsm8k"]
    supported = all(res["primary"][b]["mean"] > 0 and res["primary"][b]["p_two_sided"] < 0.025 for b in BENCH)
    refuted = all(x < 0 for x in pm["deltas_lean_minus_nl"]) and pm["p_two_sided"] < 0.025
    res["verdict_H1_instructed_2M"] = "supported" if supported else ("refuted (harm)" if refuted else "inconclusive at 2M instructed")
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=HERE / "results" / "runs")
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp04_summary.json")
    a = ap.parse_args()
    out = {"label": "benchmark score; instructed-boxed eval; 2M tokens; no Lean check; no DT", "v2": analyze(a.runs, "v2"), "v1_reference": analyze(a.runs, "v1")}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1) + "\n")
    v = out["v2"]
    print(json.dumps({"verdict_v2": v["verdict_H1_instructed_2M"], "verdict_v1": out["v1_reference"]["verdict_H1_instructed_2M"],
                      "primary_v2": v["primary"], "lean_minus_base_v2": {k: v["secondary"][k] for k in v["secondary"] if "lean_minus_base" in k}}, indent=1))


if __name__ == "__main__":
    main()
