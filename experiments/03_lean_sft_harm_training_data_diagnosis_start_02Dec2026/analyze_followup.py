"""Analyze the Exp 03 follow-up exactly as PREREG_followup.md specifies.

Input: --runs <dir> containing {lean_2M,nl_2M,base}/seed_42/{eval_exp01_prompt,eval_boxed_instruction}/preds_{math500,gsm8k}.jsonl
written by Exp 01 eval_math.py. Output: JSON summary. Benchmark scores; no Lean check; no DT.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
from pathlib import Path

from diagnose import wilson

CELLS = ("lean_2M", "nl_2M", "base")
PROMPTS = ("eval_exp01_prompt", "eval_boxed_instruction")
BENCHES = {"math500": "preds_math500.jsonl", "gsm8k": "preds_gsm8k.jsonl"}
BOXED = re.compile(r"\\boxed\s*\{")
SEED = 20261202


def load_preds(path: Path) -> dict[str, dict]:
    rows: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        if obj.get("correct") is None:
            continue
        rows[str(obj["id"])] = obj
    return rows


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def cell_stats(rows: dict[str, dict]) -> dict:
    n = len(rows)
    k = sum(int(bool(r["correct"])) for r in rows.values())
    boxed = sum(1 for r in rows.values() if BOXED.search(r.get("pred_raw") or ""))
    noans = sum(1 for r in rows.values() if not (r.get("pred_answer") or "").strip())
    return {"n": n, "correct": k, "accuracy": round(k / n, 4) if n else None, "wilson95": wilson(k, n),
            "boxed_share": round(boxed / n, 4) if n else None, "no_answer_share": round(noans / n, 4) if n else None}


def paired(a: dict[str, dict], b: dict[str, dict]) -> dict:
    ids = sorted(set(a) & set(b))
    bb = sum(1 for i in ids if a[i]["correct"] and not b[i]["correct"])
    cc = sum(1 for i in ids if b[i]["correct"] and not a[i]["correct"])
    diff = (sum(int(bool(a[i]["correct"])) for i in ids) - sum(int(bool(b[i]["correct"])) for i in ids)) / len(ids)
    return {"n": len(ids), "diff_a_minus_b": round(diff, 4), "a_only": bb, "b_only": cc, "mcnemar_exact_p": mcnemar_exact(bb, cc)}


def recovery(lean0, nl0, lean1, nl1, draws: int = 10_000) -> dict:
    ids = sorted(set(lean0) & set(nl0) & set(lean1) & set(nl1))

    def ratio(sample):
        g0 = sum(int(bool(lean0[i]["correct"])) - int(bool(nl0[i]["correct"])) for i in sample)
        g1 = sum(int(bool(lean1[i]["correct"])) - int(bool(nl1[i]["correct"])) for i in sample)
        return None if g0 == 0 else 1 - g1 / g0, g0 / len(sample), g1 / len(sample)

    point, gap0, gap1 = ratio(ids)
    rng = random.Random(SEED)
    boots = []
    for _ in range(draws):
        s = [ids[rng.randrange(len(ids))] for _ in ids]
        r = ratio(s)[0]
        if r is not None:
            boots.append(r)
    boots.sort()
    ci = [round(boots[int(0.025 * len(boots))], 4), round(boots[int(0.975 * len(boots)) - 1], 4)] if boots else None
    return {"n": len(ids), "gap_exp01_prompt": round(gap0, 4), "gap_instructed": round(gap1, 4),
            "recovery": None if point is None else round(point, 4), "bootstrap95": ci, "draws": draws, "seed": SEED}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("results/followup_summary.json"))
    ap.add_argument("--draws", type=int, default=10_000)
    args = ap.parse_args()
    P = {(c, p, b): load_preds(args.runs / c / "seed_42" / p / f) for c in CELLS for p in PROMPTS for b, f in BENCHES.items()}
    out: dict = {"label": "benchmark score (exploratory follow-up; one seed; no Lean check; no DT)", "cells": {}, "paired": {}}
    for (c, p, b), rows in P.items():
        out["cells"][f"{c}/{p}/{b}"] = cell_stats(rows)
    for b in BENCHES:
        for p in PROMPTS:
            out["paired"][f"{b}/{p}/lean_2M_minus_nl_2M"] = paired(P[("lean_2M", p, b)], P[("nl_2M", p, b)])
            out["paired"][f"{b}/{p}/lean_2M_minus_base"] = paired(P[("lean_2M", p, b)], P[("base", p, b)])
        for c in CELLS:
            out["paired"][f"{b}/{c}/instructed_minus_exp01_prompt"] = paired(P[(c, PROMPTS[1], b)], P[(c, PROMPTS[0], b)])
        out[f"recovery_{b}"] = recovery(P[("lean_2M", PROMPTS[0], b)], P[("nl_2M", PROMPTS[0], b)],
                                        P[("lean_2M", PROMPTS[1], b)], P[("nl_2M", PROMPTS[1], b)], args.draws)
    cs = out["cells"]
    m0l, m0n = cs["lean_2M/eval_exp01_prompt/math500"], cs["nl_2M/eval_exp01_prompt/math500"]
    m1l = cs["lean_2M/eval_boxed_instruction/math500"]
    guard = cs["nl_2M/eval_exp01_prompt/math500"]["accuracy"] - cs["base/eval_exp01_prompt/math500"]["accuracy"]
    rec = out["recovery_math500"]["recovery"]
    g_gsm = abs(out["recovery_gsm8k"]["gap_instructed"] - out["recovery_gsm8k"]["gap_exp01_prompt"])
    out["prereg_checks"] = {
        "null_guard_nl_minus_base_math500": round(guard, 4),
        "null_guard_passed (>= +0.05)": guard >= 0.05,
        "P1_lean_minus_nl_no_boxed_math500_pp": round(100 * ((1 - m0l["boxed_share"]) - (1 - m0n["boxed_share"])), 2),
        "P1_pass (>= 15 pp)": (1 - m0l["boxed_share"]) - (1 - m0n["boxed_share"]) >= 0.15,
        "P2_lean_boxed_gain_math500_pp": round(100 * (m1l["boxed_share"] - m0l["boxed_share"]), 2),
        "P2_pass (>= 10 pp)": m1l["boxed_share"] - m0l["boxed_share"] >= 0.10,
        "P3_recovery_math500": rec,
        "P3_band": None if rec is None else ("mostly_not_format" if rec < 0.2 else "mostly_format" if rec > 0.8 else "partial (pass)"),
        "P4_gsm8k_gap_change_pp": round(100 * g_gsm, 2),
        "P4_pass (< 3 pp)": g_gsm < 0.03,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out["prereg_checks"], indent=1))


if __name__ == "__main__":
    main()
