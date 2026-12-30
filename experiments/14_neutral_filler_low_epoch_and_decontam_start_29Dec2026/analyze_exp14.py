"""Exp 14 analysis:
- Part 14A: Neutral-filler step-matched mixture control (mix_63steps_neutral_filler) & 63-step NL control (nl_373k_63steps)
- Part 14B: Low-epoch (11 steps, ~2.11 ep) Wave 2 filtered SFT control (wave2_all167_nlprompt_2ep)
- Part 14C: Decontaminated re-scoring of Exp 04, Exp 10, and Exp 13 excluding all 8-gram overlapping test items
All evaluations use frozen grader v2.1; cross-run comparisons report Welch t-test (primary) and paired df=2 t-test.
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
EXP04_RUNS = EXP04 / "results" / "runs"
EXP05_RUNS = HERE.parent / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026" / "results" / "runs"
EXP10_RUNS = HERE.parent / "10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026" / "results" / "runs"
EXP13_RUNS = HERE.parent / "13_unconfounded_wave2_and_mix_controls_start_28Dec2026" / "results" / "runs"
sys.path.insert(0, str(EXP04))
import sympy  # noqa: F401,E402  Load before the frozen one-second per-answer timeout.
import grader_v2 as g2  # noqa: E402

em = g2.em
SEEDS = (42, 43, 44)
ARMS = ("mix_63steps_neutral_filler", "nl_373k_63steps", "wave2_all167_nlprompt_2ep")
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


def welch_t(xs: list[float], ys: list[float]) -> dict[str, Any]:
    from scipy import stats

    mx, my = statistics.mean(xs), statistics.mean(ys)
    vx, vy = statistics.variance(xs), statistics.variance(ys)
    nx, ny = len(xs), len(ys)
    diff = mx - my
    se = math.sqrt(vx / nx + vy / ny)
    if se == 0:
        return {"mean": round(diff, 4), "t_welch": None, "df_welch": None, "p_welch": 0.0 if diff != 0 else 1.0, "ci95_welch": [round(diff, 4), round(diff, 4)]}
    t_val = diff / se
    df = (vx / nx + vy / ny) ** 2 / (((vx / nx) ** 2) / (nx - 1) + ((vy / ny) ** 2) / (ny - 1))
    p_val = float(2.0 * stats.t.sf(abs(t_val), df))
    t_crit = float(stats.t.ppf(0.975, df))
    return {
        "mean": round(diff, 4),
        "t_welch": round(t_val, 3),
        "df_welch": round(df, 3),
        "p_welch": p_val,
        "ci95_welch": [round(diff - t_crit * se, 4), round(diff + t_crit * se, 4)],
    }


def load_preds(path: Path, bench: str) -> dict[str, dict[str, Any]]:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    n = {"MATH-500": 500, "GSM8K": 1319}[bench]
    if len(rows) != n or len({str(r["id"]) for r in rows}) != n or any(type(r["correct"]) is not bool for r in rows):
        raise ValueError(f"Missing, duplicate or ungraded predictions in {path}")
    out = {}
    for r in rows:
        raw = r.get("pred_raw") or ""
        ans = em.prediction_answer(raw, bench) or ""
        out[str(r["id"])] = {"c": int(g2.grade_row_v2(r, bench)), "boxed": bool(BOXED.search(raw)), "noans": not ans.strip()}
    return out


def acc(d: dict[str, dict[str, Any]], exclude_ids: set[str] | None = None) -> float:
    if not exclude_ids:
        return sum(x["c"] for x in d.values()) / len(d)
    kept = [x["c"] for k, x in d.items() if k not in exclude_ids]
    return sum(kept) / len(kept)


def contrast_both(a: dict[int, dict[str, Any]], b: dict[int, dict[str, Any]], exclude_ids: set[str] | None = None) -> dict[str, Any]:
    xs = [acc(a[s], exclude_ids) for s in SEEDS]
    ys = [acc(b[s], exclude_ids) for s in SEEDS]
    ds = [x - y for x, y in zip(xs, ys)]
    return {"deltas": [round(x, 4) for x in ds], **t_df2(ds), **welch_t(xs, ys)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=HERE / "results" / "runs")
    ap.add_argument("--decontam-json", type=Path, default=HERE / "results" / "exp14c_decontam_audit.json")
    ap.add_argument("--out", type=Path, default=HERE / "results" / "exp14_summary.json")
    args = ap.parse_args()

    # Missing historical runs once produced a plausible but incomplete summary.
    required = [*(args.runs / a / f"seed_{s}" for a in ARMS for s in SEEDS),
                *(EXP10_RUNS / "mix_63steps" / f"seed_{s}" for s in SEEDS),
                *(EXP13_RUNS / a / f"seed_{s}" for a in ("nl_373k_1epoch", "wave2_all167_nlprompt") for s in SEEDS)]
    for root in required:
        for _, fname in BENCH.values():
            if not (root / "eval_boxed_instruction" / fname).is_file():
                raise FileNotFoundError(f"Missing raw predictions in {root}. For public replay use verify_numbers.py.")
    res: dict[str, Any] = {
        "label": "benchmark score; Exp 14 neutral-filler step-matched control (63st), 63-step NL control, 2-epoch Wave 2 control (11st), and decontaminated Exp 04/10/13 audit; grader v2.1; no Lean check; no DT",
        "cells": {},
        "contrasts": {},
        "mmlu": {"cells": {}, "contrasts": {}},
        "decontam_rescore": {},
        "interpretation": "Decision labels reproduce the frozen rules. They do not establish equivalence or identify causal mechanisms.",
        "prereg_verdicts": {},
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

        if "mix_63steps_neutral_filler" in data and "nl_373k_63steps" in data:
            res["contrasts"][f"{b}/mix_63steps_neutral_filler_minus_nl_373k_63steps"] = contrast_both(
                data["mix_63steps_neutral_filler"], data["nl_373k_63steps"]
            )

        if "mix_63steps_neutral_filler" in data and all(
            (EXP10_RUNS / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS
        ):
            mix63 = {s: load_preds(EXP10_RUNS / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
            res["contrasts"][f"{b}/exp10_mix_63steps_minus_mix_63steps_neutral_filler"] = contrast_both(
                mix63, data["mix_63steps_neutral_filler"]
            )

        if all((EXP13_RUNS / "nl_373k_1epoch" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS):
            nl373_1ep = {s: load_preds(EXP13_RUNS / "nl_373k_1epoch" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
            if "mix_63steps_neutral_filler" in data:
                res["contrasts"][f"{b}/mix_63steps_neutral_filler_minus_exp13_nl_373k_1epoch"] = contrast_both(
                    data["mix_63steps_neutral_filler"], nl373_1ep
                )
            if "nl_373k_63steps" in data:
                res["contrasts"][f"{b}/nl_373k_63steps_minus_exp13_nl_373k_1epoch"] = contrast_both(
                    data["nl_373k_63steps"], nl373_1ep
                )

        if "wave2_all167_nlprompt_2ep" in data and all(
            (EXP13_RUNS / "wave2_all167_nlprompt" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS
        ):
            w2_60 = {s: load_preds(EXP13_RUNS / "wave2_all167_nlprompt" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
            res["contrasts"][f"{b}/wave2_all167_nlprompt_2ep_minus_exp13_60steps"] = contrast_both(
                data["wave2_all167_nlprompt_2ep"], w2_60
            )

    # MMLU Math 0-shot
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

    # Part 14C: Decontaminated re-scoring of Exp 04, Exp 10, Exp 13
    if args.decontam_json.exists():
        dc = json.loads(args.decontam_json.read_text(encoding="utf-8"))
        for b, (bench, fname) in BENCH.items():
            union_8g = set(dc["corpora"]["nl_2M"]["overlaps"][b]["ngram8_ids"]) | set(
                dc["corpora"]["lean_2M"]["overlaps"][b]["ngram8_ids"]
            )
            union_13g = set(dc["corpora"]["nl_2M"]["overlaps"][b]["ngram13_ids"]) | set(
                dc["corpora"]["lean_2M"]["overlaps"][b]["ngram13_ids"]
            )
            base = load_preds(EXP03_FOLLOWUP / "base" / "seed_42" / "eval_boxed_instruction" / fname, bench)
            n_total = len(base)
            n_clean_8g = n_total - len(union_8g)
            n_clean_13g = n_total - len(union_13g)
            entry: dict[str, Any] = {
                "n_total": n_total,
                "n_union_8g_removed": len(union_8g),
                "n_clean_8g": n_clean_8g,
                "n_union_13g_removed": len(union_13g),
                "n_clean_13g": n_clean_13g,
                "base_clean_8g": round(acc(base, union_8g), 4),
            }
            def exp04_pred_path(arm: str, s: int) -> Path:
                root = EXP03_FOLLOWUP if s == 42 else EXP04_RUNS
                return root / arm / f"seed_{s}" / "eval_boxed_instruction" / fname

            if all(exp04_pred_path(a, s).exists() for a in ("lean_2M", "nl_2M") for s in SEEDS):
                l04 = {s: load_preds(exp04_pred_path("lean_2M", s), bench) for s in SEEDS}
                n04 = {s: load_preds(exp04_pred_path("nl_2M", s), bench) for s in SEEDS}
                entry["exp04_lean_2M_clean_8g_mean"] = round(statistics.mean(acc(l04[s], union_8g) for s in SEEDS), 4)
                entry["exp04_nl_2M_clean_8g_mean"] = round(statistics.mean(acc(n04[s], union_8g) for s in SEEDS), 4)
                entry["exp04_lean_minus_nl_clean_8g"] = contrast_both(l04, n04, union_8g)
                ds_lb = [acc(l04[s], union_8g) - acc(base, union_8g) for s in SEEDS]
                entry["exp04_lean_minus_base_clean_8g"] = {"deltas": [round(x, 4) for x in ds_lb], **t_df2(ds_lb)}
                entry["exp04_lean_minus_nl_clean_13g"] = contrast_both(l04, n04, union_13g)
                ds_lb13 = [acc(l04[s], union_13g) - acc(base, union_13g) for s in SEEDS]
                entry["exp04_lean_minus_base_clean_13g"] = {"deltas": [round(x, 4) for x in ds_lb13], **t_df2(ds_lb13)}
            if all((EXP10_RUNS / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS) and all(
                (EXP13_RUNS / "nl_373k_1epoch" / f"seed_{s}" / "eval_boxed_instruction" / fname).exists() for s in SEEDS
            ):
                mix63 = {s: load_preds(EXP10_RUNS / "mix_63steps" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
                nl373 = {s: load_preds(EXP13_RUNS / "nl_373k_1epoch" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench) for s in SEEDS}
                entry["exp13b_mix63_minus_nl373k_clean_8g"] = contrast_both(mix63, nl373, union_8g)
            res["decontam_rescore"][b] = entry

    # Evaluate preregistered verdicts automatically
    c_14a = res["contrasts"].get("math500/exp10_mix_63steps_minus_mix_63steps_neutral_filler")
    c_14a_vs_1ep = res["contrasts"].get("math500/mix_63steps_neutral_filler_minus_exp13_nl_373k_1epoch")
    if c_14a and c_14a_vs_1ep:
        if all(d < 0 for d in c_14a["deltas"]) and c_14a["p_welch"] < 0.025:
            res["prereg_verdicts"]["H14A_1"] = "LEAN_SPECIFIC_HARM_CONFIRMED"
        elif (c_14a["p_welch"] >= 0.05 or abs(c_14a["mean"]) < 0.02) and c_14a_vs_1ep["mean"] < -0.02 and c_14a_vs_1ep["p_welch"] < 0.05:
            res["prereg_verdicts"]["H14A_1"] = "GENERIC_FILLER_DILUTION"
        else:
            res["prereg_verdicts"]["H14A_1"] = "INCONCLUSIVE"

    c_14b_base = res["contrasts"].get("math500/wave2_all167_nlprompt_2ep_minus_base")
    c_14b_60 = res["contrasts"].get("math500/wave2_all167_nlprompt_2ep_minus_exp13_60steps")
    if c_14b_base and c_14b_60:
        if all(d > 0.015 for d in c_14b_base["deltas"]) and c_14b_base["p_two_sided"] < 0.025:
            res["prereg_verdicts"]["H14B_1"] = "LOW_EPOCH_POSITIVE_TRANSFER"
        elif all(d < -0.015 for d in c_14b_base["deltas"]) and c_14b_base["p_two_sided"] < 0.025:
            res["prereg_verdicts"]["H14B_1"] = "INTRINSIC_HARM_AT_2EP"
        elif c_14b_60["mean"] > 0.03 and c_14b_60["p_welch"] < 0.025 and (c_14b_base["p_two_sided"] >= 0.05 or abs(c_14b_base["mean"]) <= 0.02):
            res["prereg_verdicts"]["H14B_1"] = "OVER_CYCLING_EXPLAINS_DROP_NEUTRAL_AT_2EP"
        else:
            res["prereg_verdicts"]["H14B_1"] = "INCONCLUSIVE"

    dc_m = res["decontam_rescore"].get("math500", {})
    if "exp04_lean_minus_nl_clean_8g" in dc_m:
        c_ln = dc_m["exp04_lean_minus_nl_clean_8g"]
        c_lb = dc_m["exp04_lean_minus_base_clean_8g"]
        ok = (
            all(d < 0 for d in c_ln["deltas"])
            and c_ln["p_two_sided"] < 0.025
            and all(d < 0 for d in c_lb["deltas"])
            and c_lb["p_two_sided"] < 0.025
        )
        res["prereg_verdicts"]["H14C_1"] = "DECONTAM_ROBUSTNESS_CONFIRMED" if ok else "DECONTAM_SENSITIVE"

    if len(res["mmlu"]["cells"]) != 9 or len(res["prereg_verdicts"]) != 3:
        raise ValueError("Incomplete MMLU or screening results. Refusing to overwrite the summary.")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"prereg_verdicts": res["prereg_verdicts"], "math500_contrasts": {k: v for k, v in res["contrasts"].items() if k.startswith("math500/")}}, indent=2))


if __name__ == "__main__":
    main()
