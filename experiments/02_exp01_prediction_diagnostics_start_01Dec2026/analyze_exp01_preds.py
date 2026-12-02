"""CPU-only prediction diagnostics for Experiment 01 (Qwen/Qwen3-4B-Base, eval_math.py)."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np

Z95 = 1.959963984540054
MODEL_NAME = "Qwen/Qwen3-4B-Base"
HARNESS_NAME = "experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py"
METRIC_LABEL = "benchmark score (no Lean check, no DT)"
GRADER_POLICY = "stored correct field from eval_math.py used as-is; no regrading"
EXPECTED_SFT_SEEDS = (42, 43, 44)
BENCH_LABELS = {"math500": "MATH-500", "gsm8k": "GSM8K"}
REQUIRED_COLUMNS = (
    "arm",
    "seed",
    "bench",
    "id",
    "correct",
    "len_chars",
    "n_tok",
    "n_boxed",
    "has_hash",
    "has_py",
    "has_out",
    "runon",
    "has_pred_answer",
)
BINARY_COLUMNS = ("correct", "has_hash", "has_py", "has_out", "runon", "has_pred_answer")
NONNEG_INT_COLUMNS = ("len_chars", "n_tok", "n_boxed")
CONTRAST_SPECS = (
    ("lean_unfiltered minus nl_math_control", "lean_unfiltered", "nl_math_control"),
    ("lean_unfiltered minus base", "lean_unfiltered", "base"),
    ("nl_math_control minus base", "nl_math_control", "base"),
)


def wilson_interval(n_correct: int, n_total: int, z: float = Z95) -> list[float | None]:
    if n_total <= 0:
        return [None, None]
    phat = n_correct / n_total
    z2 = z * z
    denom = 1.0 + z2 / n_total
    center = (phat + z2 / (2.0 * n_total)) / denom
    margin = z * math.sqrt(phat * (1.0 - phat) / n_total + z2 / (4.0 * n_total * n_total)) / denom
    return [max(0.0, center - margin), min(1.0, center + margin)]


def exact_mcnemar_two_sided(b: int, c: int) -> float:
    n_disc = b + c
    if n_disc == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n_disc, j) for j in range(k + 1))
    return min(1.0, math.ldexp(2 * tail, -n_disc))


def file_digests(path: Path) -> dict[str, str]:
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            md5.update(chunk)
            sha256.update(chunk)
    return {"md5": md5.hexdigest(), "sha256": sha256.hexdigest()}


def parse_math_subject(item_id: str) -> str:
    parts = item_id.split("/")
    if len(parts) >= 3 and parts[0] == "test":
        return parts[1]
    return "unknown"


def load_features(path: Path) -> list[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    rows: list[dict[str, Any]] = []
    with opener(path, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise SystemExit(f"empty CSV file: {path}")
        missing = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise SystemExit(f"missing required columns {missing} in {path}")
        for line_num, raw in enumerate(reader, start=2):
            row: dict[str, Any] = {
                "arm": str(raw["arm"]).strip(),
                "seed": int(raw["seed"]),
                "bench": str(raw["bench"]).strip(),
                "id": str(raw["id"]).strip(),
            }
            for col in BINARY_COLUMNS:
                val = int(raw[col])
                if val not in (0, 1):
                    raise SystemExit(f"line {line_num}: column {col}={val} not in {{0, 1}}")
                row[col] = val
            for col in NONNEG_INT_COLUMNS:
                val = int(raw[col])
                if val < 0:
                    raise SystemExit(f"line {line_num}: column {col}={val} is negative")
                row[col] = val
            if row["correct"] == 1 and row["has_pred_answer"] == 0:
                raise SystemExit(
                    f"line {line_num}: correct=1 with has_pred_answer=0 violates eval_math.py invariant"
                )
            rows.append(row)
    if not rows:
        raise SystemExit(f"no data rows found in {path}")
    return rows


def group_and_validate(
    rows: list[dict[str, Any]],
) -> tuple[dict[tuple[str, int, str], list[dict[str, Any]]], dict[str, list[str]]]:
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]] = {}
    for row in rows:
        key = (row["arm"], int(row["seed"]), row["bench"])
        grouped.setdefault(key, []).append(row)

    bench_ids: dict[str, list[str]] = {}
    for (arm, seed, bench), cell_rows in sorted(grouped.items()):
        cell_rows.sort(key=lambda item: str(item["id"]))
        ids = [str(item["id"]) for item in cell_rows]
        if len(ids) != len(set(ids)):
            raise SystemExit(f"duplicate problem ids in ({arm}, {seed}, {bench})")
        if bench not in bench_ids:
            bench_ids[bench] = ids
        elif bench_ids[bench] != ids:
            raise SystemExit(f"problem id set mismatch in ({arm}, {seed}, {bench}) vs canonical {bench}")
    return grouped, bench_ids


def parse_eval_summaries_txt(path: Path) -> tuple[dict[tuple[str, int, str], tuple[int, int]], list[str]]:
    expected: dict[tuple[str, int, str], tuple[int, int]] = {}
    queued: list[str] = []
    bench_map = {"GSM8K": "gsm8k", "MATH-500": "math500"}
    pattern_base = re.compile(r"^base\s+GSM8K\s+(\d+)/(\d+)\s+MATH-500\s+(\d+)/(\d+)\s*$")
    pattern_sft = re.compile(
        r"^(\w+)\s+seed\s+(\d+)\s+GSM8K\s+(\d+)/(\d+)\s+MATH-500\s+(\d+)/(\d+)\s*$"
    )
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("n_correct/n_total"):
            continue
        if "not finished" in line or "queued" in line:
            queued.append(line)
            continue
        m_base = pattern_base.match(line)
        if m_base:
            expected[("base", 0, bench_map["GSM8K"])] = (int(m_base.group(1)), int(m_base.group(2)))
            expected[("base", 0, bench_map["MATH-500"])] = (int(m_base.group(3)), int(m_base.group(4)))
            continue
        m_sft = pattern_sft.match(line)
        if m_sft:
            arm = m_sft.group(1)
            seed = int(m_sft.group(2))
            expected[(arm, seed, bench_map["GSM8K"])] = (int(m_sft.group(3)), int(m_sft.group(4)))
            expected[(arm, seed, bench_map["MATH-500"])] = (int(m_sft.group(5)), int(m_sft.group(6)))
    return expected, queued


def crosscheck_eval_summaries(
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]],
    summaries_path: Path | None,
) -> dict[str, Any]:
    if summaries_path is None or not summaries_path.exists():
        return {
            "checked": False,
            "mismatches": [],
            "n_cells_checked": 0,
            "path": None,
            "queued_in_summaries": [],
        }
    expected, queued = parse_eval_summaries_txt(summaries_path)
    mismatches: list[dict[str, Any]] = []
    all_keys = sorted(set(grouped) | set(expected))
    for key in all_keys:
        in_feats = key in grouped
        in_summary = key in expected
        if in_feats and not in_summary:
            mismatches.append(
                {"cell": list(key), "issue": "present_in_feats_missing_in_eval_summaries"}
            )
            continue
        if in_summary and not in_feats:
            mismatches.append(
                {"cell": list(key), "issue": "present_in_eval_summaries_missing_in_feats"}
            )
            continue
        rows = grouped[key]
        feat_correct = sum(int(r["correct"]) for r in rows)
        feat_total = len(rows)
        exp_correct, exp_total = expected[key]
        if (feat_correct, feat_total) != (exp_correct, exp_total):
            mismatches.append(
                {
                    "cell": list(key),
                    "eval_summaries": {"n_correct": exp_correct, "n_total": exp_total},
                    "feats": {"n_correct": feat_correct, "n_total": feat_total},
                    "issue": "count_mismatch",
                }
            )
    return {
        "checked": True,
        "mismatches": mismatches,
        "n_cells_checked": len(all_keys),
        "path": summaries_path.name,
        "queued_in_summaries": queued,
    }


def crosscheck_sherlock_aggregates(
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]],
    agg_path: Path | None,
) -> dict[str, Any]:
    if agg_path is None or not agg_path.exists():
        return {"checked": False, "mismatches": [], "n_cells_checked": 0, "path": None}
    expected: dict[tuple[str, int, str], dict[str, int]] = {}
    for raw_line in agg_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("arm "):
            continue
        parts = line.split()
        if len(parts) < 11:
            continue
        arm, seed_s, bench = parts[0], parts[1], parts[2]
        expected[(arm, int(seed_s), bench)] = {
            "n": int(parts[3]),
            "correct": int(parts[4]),
            "boxed": int(parts[5]),
            "py": int(parts[6]),
            "out": int(parts[7]),
            "runon": int(parts[8]),
            "tok_ge_1020": int(parts[9]),
            "has_pred_answer": int(parts[10]),
        }
    mismatches: list[dict[str, Any]] = []
    all_keys = sorted(set(grouped) | set(expected))
    for key in all_keys:
        if key not in grouped or key not in expected:
            mismatches.append({"cell": list(key), "issue": "cell_presence_mismatch"})
            continue
        rows = grouped[key]
        observed = {
            "n": len(rows),
            "correct": sum(int(r["correct"]) for r in rows),
            "boxed": sum(1 for r in rows if int(r["n_boxed"]) >= 1),
            "py": sum(int(r["has_py"]) for r in rows),
            "out": sum(int(r["has_out"]) for r in rows),
            "runon": sum(int(r["runon"]) for r in rows),
            "tok_ge_1020": sum(1 for r in rows if int(r["n_tok"]) >= 1020),
            "has_pred_answer": sum(int(r["has_pred_answer"]) for r in rows),
        }
        if observed != expected[key]:
            mismatches.append(
                {
                    "cell": list(key),
                    "observed": observed,
                    "sherlock_aggregates": expected[key],
                }
            )
    return {
        "checked": True,
        "mismatches": mismatches,
        "n_cells_checked": len(all_keys),
        "path": agg_path.name,
    }


def quant_summary(values: list[int]) -> dict[str, float | int]:
    arr = np.asarray(values, dtype=np.float64)
    p50, p90 = np.percentile(arr, [50.0, 90.0], method="linear")
    return {
        "max": int(np.max(arr)),
        "mean": float(np.mean(arr)),
        "median": float(p50),
        "min": int(np.min(arr)),
        "p90": float(p90),
    }


def slice_accuracy(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {
            "accuracy": None,
            "cond_accuracy_extracted": None,
            "cond_wilson95": [None, None],
            "extracted_answer_share": None,
            "n": 0,
            "n_correct": 0,
            "n_extracted_answer": 0,
            "no_extracted_answer_share": None,
            "wilson95": [None, None],
        }
    n_correct = sum(int(r["correct"]) for r in rows)
    n_ext = sum(int(r["has_pred_answer"]) for r in rows)
    cond_acc = (n_correct / n_ext) if n_ext > 0 else None
    return {
        "accuracy": n_correct / n,
        "cond_accuracy_extracted": cond_acc,
        "cond_wilson95": wilson_interval(n_correct, n_ext) if n_ext > 0 else [None, None],
        "extracted_answer_share": n_ext / n,
        "n": n,
        "n_correct": n_correct,
        "n_extracted_answer": n_ext,
        "no_extracted_answer_share": (n - n_ext) / n,
        "wilson95": wilson_interval(n_correct, n),
    }


def summarize_cell(arm: str, seed: int, bench: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)
    n_correct = sum(int(r["correct"]) for r in rows)
    n_boxed_rows = sum(1 for r in rows if int(r["n_boxed"]) >= 1)
    n_multi_boxed = sum(1 for r in rows if int(r["n_boxed"]) >= 2)
    n_hash = sum(int(r["has_hash"]) for r in rows)
    n_py = sum(int(r["has_py"]) for r in rows)
    n_out = sum(int(r["has_out"]) for r in rows)
    n_runon = sum(int(r["runon"]) for r in rows)
    n_extracted = sum(int(r["has_pred_answer"]) for r in rows)
    n_no_extracted = n - n_extracted
    n_trunc = sum(1 for r in rows if int(r["n_tok"]) >= 1020)
    n_no_ans_trunc = sum(
        1 for r in rows if int(r["has_pred_answer"]) == 0 and int(r["n_tok"]) >= 1020
    )
    n_no_ans_early = n_no_extracted - n_no_ans_trunc

    # Extractor-priority attribution among extracted answers
    if bench == "gsm8k":
        n_via_hash = sum(1 for r in rows if int(r["has_pred_answer"]) == 1 and int(r["has_hash"]) == 1)
        n_via_boxed = sum(
            1
            for r in rows
            if int(r["has_pred_answer"]) == 1 and int(r["has_hash"]) == 0 and int(r["n_boxed"]) >= 1
        )
        n_via_last_num = sum(
            1
            for r in rows
            if int(r["has_pred_answer"]) == 1
            and int(r["has_hash"]) == 0
            and int(r["n_boxed"]) == 0
        )
        answer_source = {
            "boxed_without_hash_share": n_via_boxed / n,
            "hash_share": n_via_hash / n,
            "n_boxed_without_hash": n_via_boxed,
            "n_hash": n_via_hash,
            "n_trailing_number_fallback": n_via_last_num,
            "trailing_number_fallback_share": n_via_last_num / n,
        }
    else:
        n_via_boxed = sum(1 for r in rows if int(r["has_pred_answer"]) == 1 and int(r["n_boxed"]) >= 1)
        n_via_hash_only = sum(
            1
            for r in rows
            if int(r["has_pred_answer"]) == 1 and int(r["n_boxed"]) == 0 and int(r["has_hash"]) == 1
        )
        answer_source = {
            "boxed_share": n_via_boxed / n,
            "hash_without_boxed_share": n_via_hash_only / n,
            "n_boxed": n_via_boxed,
            "n_hash_without_boxed": n_via_hash_only,
        }

    py1_rows = [r for r in rows if int(r["has_py"]) == 1]
    py0_rows = [r for r in rows if int(r["has_py"]) == 0]

    summary: dict[str, Any] = {
        "accuracy": n_correct / n,
        "adapter_kind": "none (unmodified base)" if arm == "base" else "LoRA r=16 alpha=32 SFT",
        "answer_source_breakdown": answer_source,
        "arm": arm,
        "bench": bench,
        "benchmark_label": BENCH_LABELS.get(bench, bench),
        "boxed_share": n_boxed_rows / n,
        "codeblock_split": {
            "has_py_0": slice_accuracy(py0_rows),
            "has_py_1": slice_accuracy(py1_rows),
        },
        "cond_accuracy_extracted": (n_correct / n_extracted) if n_extracted > 0 else None,
        "cond_wilson95": wilson_interval(n_correct, n_extracted) if n_extracted > 0 else [None, None],
        "extracted_answer_share": n_extracted / n,
        "grader_policy": GRADER_POLICY,
        "harness": HARNESS_NAME,
        "has_hash_share": n_hash / n,
        "has_out_share": n_out / n,
        "has_py_share": n_py / n,
        "len_chars_stats": quant_summary([int(r["len_chars"]) for r in rows]),
        "metric_label": METRIC_LABEL,
        "model": MODEL_NAME,
        "multi_boxed_share": n_multi_boxed / n,
        "n": n,
        "n_boxed_rows": n_boxed_rows,
        "n_correct": n_correct,
        "n_correct_given_extracted": n_correct,
        "n_extracted_answer": n_extracted,
        "n_has_hash": n_hash,
        "n_has_out": n_out,
        "n_has_py": n_py,
        "n_multi_boxed_rows": n_multi_boxed,
        "n_no_answer_and_tok_ge_1020": n_no_ans_trunc,
        "n_no_answer_and_tok_lt_1020": n_no_ans_early,
        "n_no_extracted_answer": n_no_extracted,
        "n_runon": n_runon,
        "n_tok_ge_1020": n_trunc,
        "n_tok_stats": quant_summary([int(r["n_tok"]) for r in rows]),
        "no_answer_and_tok_ge_1020_share": n_no_ans_trunc / n,
        "no_answer_and_tok_lt_1020_share": n_no_ans_early / n,
        "no_extracted_answer_share": n_no_extracted / n,
        "runon_share": n_runon / n,
        "seed": seed,
        "share_of_no_answer_with_tok_ge_1020": (
            (n_no_ans_trunc / n_no_extracted) if n_no_extracted > 0 else None
        ),
        "trunc_proxy_share": n_trunc / n,
        "wilson95": wilson_interval(n_correct, n),
    }

    if bench == "math500":
        by_subject: dict[str, list[dict[str, Any]]] = {}
        for r in rows:
            subj = parse_math_subject(str(r["id"]))
            by_subject.setdefault(subj, []).append(r)
        summary["per_subject"] = {
            subj: slice_accuracy(s_rows) for subj, s_rows in sorted(by_subject.items())
        }
    return summary


def summarize_pooled_conditions(
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]],
    arms_seeds: dict[str, list[int]],
    benches: list[str],
) -> dict[str, Any]:
    pooled: dict[str, Any] = {}
    for bench in benches:
        pooled[bench] = {}
        for arm, seeds in sorted(arms_seeds.items()):
            valid_seeds = [s for s in seeds if (arm, s, bench) in grouped]
            if not valid_seeds:
                continue
            cell_rows_all = [r for s in valid_seeds for r in grouped[(arm, s, bench)]]
            n_problems = len(grouped[(arm, valid_seeds[0], bench)])
            n_obs = len(cell_rows_all)
            tot_correct = sum(int(r["correct"]) for r in cell_rows_all)
            tot_ext = sum(int(r["has_pred_answer"]) for r in cell_rows_all)
            tot_boxed = sum(1 for r in cell_rows_all if int(r["n_boxed"]) >= 1)
            tot_hash = sum(int(r["has_hash"]) for r in cell_rows_all)
            tot_py = sum(int(r["has_py"]) for r in cell_rows_all)
            tot_out = sum(int(r["has_out"]) for r in cell_rows_all)
            tot_runon = sum(int(r["runon"]) for r in cell_rows_all)
            tot_trunc = sum(1 for r in cell_rows_all if int(r["n_tok"]) >= 1020)
            tot_no_ext = n_obs - tot_ext
            tot_no_ans_trunc = sum(
                1
                for r in cell_rows_all
                if int(r["has_pred_answer"]) == 0 and int(r["n_tok"]) >= 1020
            )
            entry: dict[str, Any] = {
                "accuracy_mean": tot_correct / n_obs,
                "boxed_share_mean": tot_boxed / n_obs,
                "cond_accuracy_extracted_pooled": (tot_correct / tot_ext) if tot_ext > 0 else None,
                "extracted_answer_share_mean": tot_ext / n_obs,
                "has_hash_share_mean": tot_hash / n_obs,
                "has_out_share_mean": tot_out / n_obs,
                "has_py_share_mean": tot_py / n_obs,
                "len_chars_stats_pooled": quant_summary([int(r["len_chars"]) for r in cell_rows_all]),
                "n_observations": n_obs,
                "n_problems": n_problems,
                "n_seeds": len(valid_seeds),
                "n_tok_stats_pooled": quant_summary([int(r["n_tok"]) for r in cell_rows_all]),
                "no_extracted_answer_share_mean": tot_no_ext / n_obs,
                "runon_share_mean": tot_runon / n_obs,
                "seeds": valid_seeds,
                "share_of_no_answer_with_tok_ge_1020_pooled": (
                    (tot_no_ans_trunc / tot_no_ext) if tot_no_ext > 0 else None
                ),
                "trunc_proxy_share_mean": tot_trunc / n_obs,
            }
            if bench == "math500":
                by_subj: dict[str, list[dict[str, Any]]] = {}
                for r in cell_rows_all:
                    by_subj.setdefault(parse_math_subject(str(r["id"])), []).append(r)
                subj_out: dict[str, Any] = {}
                for subj, s_rows in sorted(by_subj.items()):
                    s_n_obs = len(s_rows)
                    s_n_prob = s_n_obs // len(valid_seeds)
                    s_corr = sum(int(r["correct"]) for r in s_rows)
                    s_ext = sum(int(r["has_pred_answer"]) for r in s_rows)
                    subj_out[subj] = {
                        "accuracy_mean": s_corr / s_n_obs,
                        "cond_accuracy_extracted_pooled": (s_corr / s_ext) if s_ext > 0 else None,
                        "extracted_answer_share_mean": s_ext / s_n_obs,
                        "n_observations": s_n_obs,
                        "n_problems": s_n_prob,
                        "no_extracted_answer_share_mean": (s_n_obs - s_ext) / s_n_obs,
                    }
                entry["per_subject_pooled"] = subj_out
            pooled[bench][arm] = entry
    return pooled


def _boot_percentile_ci(samples: np.ndarray) -> tuple[list[float | None], float | None]:
    valid = samples[~np.isnan(samples)]
    if valid.size == 0:
        return [None, None], None
    lo, hi = np.percentile(valid, [2.5, 97.5], method="linear")
    p_le = float(np.mean(valid <= 0.0))
    p_ge = float(np.mean(valid >= 0.0))
    p_two = min(1.0, 2.0 * min(p_le, p_ge))
    return [float(lo), float(hi)], p_two


def compute_subset_contrast(
    y_a: np.ndarray,
    y_b: np.ndarray,
    mask: np.ndarray,
    boot_idx: np.ndarray,
) -> dict[str, Any]:
    n_sub = int(np.sum(mask))
    if n_sub == 0:
        return {
            "bootstrap95": [None, None],
            "diff": None,
            "interval_type": "95% problem-clustered percentile bootstrap",
            "mean_a": None,
            "mean_b": None,
            "n_problems": 0,
            "p_boot_two_sided": None,
        }
    delta = y_a - y_b
    masked_delta = np.where(mask, delta, 0.0)
    mask_f = mask.astype(np.float64)
    mean_a = float(np.mean(y_a[mask]))
    mean_b = float(np.mean(y_b[mask]))
    diff = float(mean_a - mean_b)

    num = masked_delta[boot_idx].sum(axis=1)
    den = mask_f[boot_idx].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        boot_diffs = np.where(den > 0.0, num / den, np.nan)
    ci, p_boot = _boot_percentile_ci(boot_diffs)
    return {
        "bootstrap95": ci,
        "diff": diff,
        "interval_type": "95% problem-clustered percentile bootstrap",
        "mean_a": mean_a,
        "mean_b": mean_b,
        "n_problems": n_sub,
        "p_boot_two_sided": p_boot,
    }


def compute_marginal_extracted_contrast(
    corr_sum_a: np.ndarray,
    ext_sum_a: np.ndarray,
    corr_sum_b: np.ndarray,
    ext_sum_b: np.ndarray,
    boot_idx: np.ndarray,
) -> dict[str, Any]:
    tot_ext_a = float(np.sum(ext_sum_a))
    tot_ext_b = float(np.sum(ext_sum_b))
    if tot_ext_a == 0.0 or tot_ext_b == 0.0:
        return {
            "bootstrap95": [None, None],
            "cond_acc_a": None,
            "cond_acc_b": None,
            "diff": None,
            "interval_type": "95% problem-clustered percentile bootstrap",
            "n_extracted_obs_a": int(tot_ext_a),
            "n_extracted_obs_b": int(tot_ext_b),
            "n_problems_resampled": int(corr_sum_a.shape[0]),
            "p_boot_two_sided": None,
        }
    cond_a = float(np.sum(corr_sum_a) / tot_ext_a)
    cond_b = float(np.sum(corr_sum_b) / tot_ext_b)
    diff = cond_a - cond_b

    b_ca = corr_sum_a[boot_idx].sum(axis=1)
    b_ea = ext_sum_a[boot_idx].sum(axis=1)
    b_cb = corr_sum_b[boot_idx].sum(axis=1)
    b_eb = ext_sum_b[boot_idx].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        boot_diffs = np.where(
            (b_ea > 0.0) & (b_eb > 0.0),
            (b_ca / b_ea) - (b_cb / b_eb),
            np.nan,
        )
    ci, p_boot = _boot_percentile_ci(boot_diffs)
    return {
        "bootstrap95": ci,
        "cond_acc_a": cond_a,
        "cond_acc_b": cond_b,
        "diff": diff,
        "interval_type": "95% problem-clustered percentile bootstrap",
        "n_extracted_obs_a": int(tot_ext_a),
        "n_extracted_obs_b": int(tot_ext_b),
        "n_problems_resampled": int(corr_sum_a.shape[0]),
        "p_boot_two_sided": p_boot,
    }


def seed_pairs_for_contrast(arm_a: str, seeds_a: list[int], arm_b: str, seeds_b: list[int]) -> list[tuple[int, int]]:
    if arm_b == "base":
        return [(sa, sb) for sa in seeds_a for sb in seeds_b]
    if arm_a == "base":
        return [(sa, sb) for sa in seeds_a for sb in seeds_b]
    common = sorted(set(seeds_a) & set(seeds_b))
    return [(s, s) for s in common]


def compute_paired_contrasts(
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]],
    arms_seeds: dict[str, list[int]],
    benches: list[str],
    n_draws: int,
    seed: int,
) -> dict[str, Any]:
    results: dict[str, Any] = {}
    bench_order = {name: idx for idx, name in enumerate(("math500", "gsm8k"))}
    for fallback_idx, bench in enumerate(benches):
        b_idx = bench_order.get(bench, 100 + fallback_idx)
        rng = np.random.default_rng(np.random.SeedSequence([seed, b_idx]))

        any_key = next(k for k in sorted(grouped) if k[2] == bench)
        n_prob = len(grouped[any_key])
        boot_idx = rng.integers(0, n_prob, size=(n_draws, n_prob))

        # Build per-arm arrays aligned on sorted problem ids
        arm_arrays: dict[str, dict[str, np.ndarray]] = {}
        for arm, seeds in sorted(arms_seeds.items()):
            valid_seeds = [s for s in seeds if (arm, s, bench) in grouped]
            if not valid_seeds:
                continue
            corr_mat = np.asarray(
                [[int(r["correct"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.float64,
            )
            ext_mat = np.asarray(
                [[int(r["has_pred_answer"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.float64,
            )
            tok_mat = np.asarray(
                [[int(r["n_tok"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.int64,
            )
            runon_mat = np.asarray(
                [[int(r["runon"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.int64,
            )
            py_mat = np.asarray(
                [[int(r["has_py"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.int64,
            )
            out_mat = np.asarray(
                [[int(r["has_out"]) for r in grouped[(arm, s, bench)]] for s in valid_seeds],
                dtype=np.int64,
            )
            arm_arrays[arm] = {
                "all_ext": np.all(ext_mat == 1.0, axis=0),
                "clean_len": np.all((tok_mat < 1020) & (runon_mat == 0), axis=0),
                "corr_mat": corr_mat,
                "corr_mean": corr_mat.mean(axis=0),
                "corr_sum": corr_mat.sum(axis=0),
                "ext_mat": ext_mat,
                "ext_sum": ext_mat.sum(axis=0),
                "no_codeblock": np.all((py_mat == 0) & (out_mat == 0), axis=0),
                "seeds": np.asarray(valid_seeds, dtype=np.int64),
            }

        base_no_cb_mask = (
            arm_arrays["base"]["no_codeblock"]
            if "base" in arm_arrays
            else np.ones(n_prob, dtype=bool)
        )

        bench_contrasts: dict[str, Any] = {}
        for direction_label, arm_a, arm_b in CONTRAST_SPECS:
            if arm_a not in arm_arrays or arm_b not in arm_arrays:
                continue
            arr_a = arm_arrays[arm_a]
            arr_b = arm_arrays[arm_b]
            seeds_a = [int(x) for x in arr_a["seeds"].tolist()]
            seeds_b = [int(x) for x in arr_b["seeds"].tolist()]

            all_mask = np.ones(n_prob, dtype=bool)
            both_ext_mask = arr_a["all_ext"] & arr_b["all_ext"]
            clean_mask = arr_a["clean_len"] & arr_b["clean_len"]

            mcnemar_list: list[dict[str, Any]] = []
            for sa, sb in seed_pairs_for_contrast(arm_a, seeds_a, arm_b, seeds_b):
                rows_a = grouped[(arm_a, sa, bench)]
                rows_b = grouped[(arm_b, sb, bench)]
                ya = np.asarray([int(r["correct"]) for r in rows_a], dtype=np.int64)
                yb = np.asarray([int(r["correct"]) for r in rows_b], dtype=np.int64)
                a_cnt = int(np.sum((ya == 1) & (yb == 1)))
                b_cnt = int(np.sum((ya == 1) & (yb == 0)))
                c_cnt = int(np.sum((ya == 0) & (yb == 1)))
                d_cnt = int(np.sum((ya == 0) & (yb == 0)))
                mcnemar_list.append(
                    {
                        "a_both_right": a_cnt,
                        "acc_a": float(np.mean(ya)),
                        "acc_b": float(np.mean(yb)),
                        "b_a_right_b_wrong": b_cnt,
                        "c_a_wrong_b_right": c_cnt,
                        "d_both_wrong": d_cnt,
                        "diff": float((b_cnt - c_cnt) / n_prob),
                        "direction": f"{arm_a} (seed {sa}) minus {arm_b} (seed {sb})",
                        "n": n_prob,
                        "n_discordant": b_cnt + c_cnt,
                        "p_exact_two_sided": exact_mcnemar_two_sided(b_cnt, c_cnt),
                        "seed_a": sa,
                        "seed_b": sb,
                    }
                )

            bench_contrasts[direction_label] = {
                "all_problems": compute_subset_contrast(
                    arr_a["corr_mean"], arr_b["corr_mean"], all_mask, boot_idx
                ),
                "arm_a": arm_a,
                "arm_b": arm_b,
                "base_no_codeblock": compute_subset_contrast(
                    arr_a["corr_mean"], arr_b["corr_mean"], base_no_cb_mask, boot_idx
                ),
                "benchmark_label": BENCH_LABELS.get(bench, bench),
                "bootstrap_draws": n_draws,
                "bootstrap_seed": seed,
                "both_extracted": compute_subset_contrast(
                    arr_a["corr_mean"], arr_b["corr_mean"], both_ext_mask, boot_idx
                ),
                "direction_in_words": direction_label,
                "marginal_extracted": compute_marginal_extracted_contrast(
                    arr_a["corr_sum"],
                    arr_a["ext_sum"],
                    arr_b["corr_sum"],
                    arr_b["ext_sum"],
                    boot_idx,
                ),
                "mcnemar_per_seed_pair": mcnemar_list,
                "non_truncated_no_runon": compute_subset_contrast(
                    arr_a["corr_mean"], arr_b["corr_mean"], clean_mask, boot_idx
                ),
                "resampling_unit": "problems",
                "seeds_a": seeds_a,
                "seeds_b": seeds_b,
            }
        results[bench] = bench_contrasts
    return results


def compute_transitions(
    grouped: dict[tuple[str, int, str], list[dict[str, Any]]],
    arms_seeds: dict[str, list[int]],
    benches: list[str],
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for bench in benches:
        if "base" not in arms_seeds or "lean_unfiltered" not in arms_seeds:
            continue
        base_seeds = [s for s in arms_seeds["base"] if ("base", s, bench) in grouped]
        lean_seeds = [s for s in arms_seeds["lean_unfiltered"] if ("lean_unfiltered", s, bench) in grouped]
        if not base_seeds or not lean_seeds:
            continue
        base_rows = grouped[("base", base_seeds[0], bench)]
        n = len(base_rows)
        base_corr = np.asarray([int(r["correct"]) for r in base_rows], dtype=np.int64)

        per_seed: dict[str, Any] = {}
        lean_corr_list: list[np.ndarray] = []
        for s in lean_seeds:
            l_rows = grouped[("lean_unfiltered", s, bench)]
            l_corr = np.asarray([int(r["correct"]) for r in l_rows], dtype=np.int64)
            l_ext = np.asarray([int(r["has_pred_answer"]) for r in l_rows], dtype=np.int64)
            lean_corr_list.append(l_corr)

            r2r = int(np.sum((base_corr == 1) & (l_corr == 1)))
            r2w = int(np.sum((base_corr == 1) & (l_corr == 0)))
            w2r = int(np.sum((base_corr == 0) & (l_corr == 1)))
            w2w = int(np.sum((base_corr == 0) & (l_corr == 0)))
            r2w_no_ans = int(np.sum((base_corr == 1) & (l_corr == 0) & (l_ext == 0)))
            r2w_wrong_ans = int(np.sum((base_corr == 1) & (l_corr == 0) & (l_ext == 1)))

            per_seed[str(s)] = {
                "n": n,
                "net_lean_minus_base": w2r - r2w,
                "right_to_right": r2r,
                "right_to_right_share": r2r / n,
                "right_to_wrong": r2w,
                "right_to_wrong_no_answer": r2w_no_ans,
                "right_to_wrong_share": r2w / n,
                "right_to_wrong_wrong_answer": r2w_wrong_ans,
                "share_of_right_to_wrong_no_answer": (r2w_no_ans / r2w) if r2w > 0 else None,
                "wrong_to_right": w2r,
                "wrong_to_right_share": w2r / n,
                "wrong_to_wrong": w2w,
                "wrong_to_wrong_share": w2w / n,
            }

        lean_sum = np.sum(np.stack(lean_corr_list, axis=0), axis=0)
        joint_counts: dict[str, dict[str, int]] = {"base_0": {}, "base_1": {}}
        for k in range(len(lean_seeds) + 1):
            joint_counts["base_0"][f"lean_seeds_correct_{k}"] = int(
                np.sum((base_corr == 0) & (lean_sum == k))
            )
            joint_counts["base_1"][f"lean_seeds_correct_{k}"] = int(
                np.sum((base_corr == 1) & (lean_sum == k))
            )

        mean_r2r = float(np.mean([per_seed[str(s)]["right_to_right"] for s in lean_seeds]))
        mean_r2w = float(np.mean([per_seed[str(s)]["right_to_wrong"] for s in lean_seeds]))
        mean_w2r = float(np.mean([per_seed[str(s)]["wrong_to_right"] for s in lean_seeds]))
        mean_w2w = float(np.mean([per_seed[str(s)]["wrong_to_wrong"] for s in lean_seeds]))
        mean_r2w_no_ans = float(
            np.mean([per_seed[str(s)]["right_to_wrong_no_answer"] for s in lean_seeds])
        )
        mean_r2w_wrong_ans = float(
            np.mean([per_seed[str(s)]["right_to_wrong_wrong_answer"] for s in lean_seeds])
        )

        # Also decompose matched-seed control -> lean losses for context
        ctrl_to_lean: dict[str, Any] = {}
        if "nl_math_control" in arms_seeds:
            ctrl_seeds = [
                s for s in arms_seeds["nl_math_control"] if ("nl_math_control", s, bench) in grouped
            ]
            for s in sorted(set(ctrl_seeds) & set(lean_seeds)):
                c_rows = grouped[("nl_math_control", s, bench)]
                l_rows = grouped[("lean_unfiltered", s, bench)]
                c_corr = np.asarray([int(r["correct"]) for r in c_rows], dtype=np.int64)
                l_corr = np.asarray([int(r["correct"]) for r in l_rows], dtype=np.int64)
                l_ext = np.asarray([int(r["has_pred_answer"]) for r in l_rows], dtype=np.int64)
                c1_l0 = int(np.sum((c_corr == 1) & (l_corr == 0)))
                c1_l0_no_ans = int(np.sum((c_corr == 1) & (l_corr == 0) & (l_ext == 0)))
                c1_l0_wrong_ans = int(np.sum((c_corr == 1) & (l_corr == 0) & (l_ext == 1)))
                c0_l1 = int(np.sum((c_corr == 0) & (l_corr == 1)))
                ctrl_to_lean[str(s)] = {
                    "control_right_lean_wrong": c1_l0,
                    "control_right_lean_wrong_no_answer": c1_l0_no_ans,
                    "control_right_lean_wrong_wrong_answer": c1_l0_wrong_ans,
                    "control_wrong_lean_right": c0_l1,
                    "n": n,
                    "share_of_control_right_lean_wrong_no_answer": (
                        (c1_l0_no_ans / c1_l0) if c1_l0 > 0 else None
                    ),
                }

        out[bench] = {
            "benchmark_label": BENCH_LABELS.get(bench, bench),
            "control_to_lean_matched_seeds": ctrl_to_lean,
            "joint_base_by_lean_seed_count": joint_counts,
            "n_problems": n,
            "per_seed": per_seed,
            "seed_averaged": {
                "mean_right_to_right": mean_r2r,
                "mean_right_to_right_share": mean_r2r / n,
                "mean_right_to_wrong": mean_r2w,
                "mean_right_to_wrong_no_answer": mean_r2w_no_ans,
                "mean_right_to_wrong_share": mean_r2w / n,
                "mean_right_to_wrong_wrong_answer": mean_r2w_wrong_ans,
                "mean_wrong_to_right": mean_w2r,
                "mean_wrong_to_right_share": mean_w2r / n,
                "mean_wrong_to_wrong": mean_w2w,
                "mean_wrong_to_wrong_share": mean_w2w / n,
                "share_of_right_to_wrong_no_answer": (
                    (mean_r2w_no_ans / mean_r2w) if mean_r2w > 0 else None
                ),
            },
        }
    return out


def evaluate_prereg(
    cells: list[dict[str, Any]],
    pooled: dict[str, Any],
    contrasts: dict[str, Any],
    transitions: dict[str, Any],
) -> dict[str, Any]:
    if "math500" not in contrasts or "gsm8k" not in contrasts:
        return {"applicable": False, "reason": "requires both math500 and gsm8k benchmarks"}
    m_lc = contrasts["math500"].get("lean_unfiltered minus nl_math_control")
    g_lc = contrasts["gsm8k"].get("lean_unfiltered minus nl_math_control")
    m_lb = contrasts["math500"].get("lean_unfiltered minus base")
    g_lb = contrasts["gsm8k"].get("lean_unfiltered minus base")
    if not (m_lc and g_lc and m_lb and g_lb):
        return {"applicable": False, "reason": "requires base, lean_unfiltered, and nl_math_control"}

    d_m_uncond = float(m_lc["all_problems"]["diff"])
    d_m_cond = float(m_lc["marginal_extracted"]["diff"])
    d_m_both = float(m_lc["both_extracted"]["diff"])
    ci_m_cond = m_lc["marginal_extracted"]["bootstrap95"]
    ci_m_both = m_lc["both_extracted"]["bootstrap95"]
    d_g = float(g_lc["all_problems"]["diff"])
    ci_g = g_lc["all_problems"]["bootstrap95"]

    lean_m = pooled["math500"]["lean_unfiltered"]
    ctrl_m = pooled["math500"]["nl_math_control"]
    lean_g = pooled["gsm8k"]["lean_unfiltered"]
    ctrl_g = pooled["gsm8k"]["nl_math_control"]
    d_no_ans = float(lean_m["no_extracted_answer_share_mean"] - ctrl_m["no_extracted_answer_share_mean"])

    if abs(d_m_cond) <= 0.05 and abs(d_m_both) <= 0.05 and abs(d_g) <= 0.05:
        primary_verdict = "format_explains_gap"
    elif (
        d_no_ans >= 0.25
        and abs(d_m_cond - d_m_uncond) >= 0.10
        and d_m_cond < -0.05
        and d_m_both < -0.05
        and ci_m_cond[1] is not None
        and ci_m_cond[1] < 0.0
        and ci_m_both[1] is not None
        and ci_m_both[1] < 0.0
        and d_g < -0.05
        and ci_g[1] is not None
        and ci_g[1] < 0.0
    ):
        primary_verdict = "joint_format_and_substantive"
    elif d_no_ans < 0.05 and d_m_cond < -0.05 and d_g < -0.05:
        primary_verdict = "substantive_only"
    else:
        primary_verdict = "undetermined"

    lean_m_trunc_or_runon = float(lean_m["trunc_proxy_share_mean"] + lean_m["runon_share_mean"])
    lean_g_trunc_or_runon = float(lean_g["trunc_proxy_share_mean"] + lean_g["runon_share_mean"])
    share_no_ans_trunc = float(lean_m["share_of_no_answer_with_tok_ge_1020_pooled"] or 0.0)
    d_m_nontrunc = float(m_lc["non_truncated_no_runon"]["diff"])
    d_g_nontrunc = float(g_lc["non_truncated_no_runon"]["diff"])
    if (
        lean_m_trunc_or_runon >= 0.25
        or lean_g_trunc_or_runon >= 0.25
        or share_no_ans_trunc >= 0.50
        or (abs(d_m_nontrunc) <= 0.05 and abs(d_g_nontrunc) <= 0.05)
    ):
        cand_b_verdict = "supported_primary"
    else:
        cand_b_verdict = "ruled_out_as_primary"

    d_m_nocb = float(m_lb["base_no_codeblock"]["diff"])
    d_g_nocb = float(g_lb["base_no_codeblock"]["diff"])
    if d_m_nocb >= -0.01 or d_g_nocb >= -0.01:
        cand_c_verdict = "explains_base_lead"
    else:
        cand_c_verdict = "does_not_explain_base_lead"

    # Evaluate individual predictions P1a..P6 from PREREG.md
    math_cells = [c for c in cells if c["bench"] == "math500"]
    gsm_cells = [c for c in cells if c["bench"] == "gsm8k"]
    base_m_cell = next(c for c in math_cells if c["arm"] == "base")
    base_g_cell = next(c for c in gsm_cells if c["arm"] == "base")
    lean_m_cells = [c for c in math_cells if c["arm"] == "lean_unfiltered"]
    ctrl_m_cells = [c for c in math_cells if c["arm"] == "nl_math_control"]
    lean_g_cells = [c for c in gsm_cells if c["arm"] == "lean_unfiltered"]
    ctrl_g_cells = [c for c in gsm_cells if c["arm"] == "nl_math_control"]

    p1a_math_no_ans = all(0.44 <= c["no_extracted_answer_share"] <= 0.50 for c in lean_m_cells) and all(
        c["no_extracted_answer_share"] < 0.06 for c in ctrl_m_cells
    )
    p1a_math_hash = all(c["has_hash_share"] < 0.02 for c in math_cells)
    p1a_gsm_hash_sft = all(c["has_hash_share"] < 0.05 for c in lean_g_cells + ctrl_g_cells)
    p1a_gsm_hash_base = base_g_cell["has_hash_share"] < 0.10
    p1a_gsm_sources = all(
        c["answer_source_breakdown"]["trailing_number_fallback_share"] > 0.94 for c in lean_g_cells
    ) and all(c["boxed_share"] > 0.95 for c in ctrl_g_cells)

    p2a_pass = (
        all(c["runon_share"] == 0.0 for c in lean_m_cells + lean_g_cells)
        and all(c["trunc_proxy_share"] < 0.10 for c in lean_m_cells)
        and all(c["trunc_proxy_share"] < 0.01 for c in lean_g_cells)
        and all((c["share_of_no_answer_with_tok_ge_1020"] or 0.0) < 0.20 for c in lean_m_cells)
    )
    lean_m_med_tok = float(lean_m["n_tok_stats_pooled"]["median"])
    ctrl_m_med_tok = float(ctrl_m["n_tok_stats_pooled"]["median"])
    p2b_pass = (
        lean_m_med_tok < 550.0
        and lean_m_med_tok < ctrl_m_med_tok
        and d_m_nontrunc < -0.25
        and d_g_nontrunc < -0.08
    )

    base_py1_acc = float(base_m_cell["codeblock_split"]["has_py_1"]["accuracy"] or 0.0)
    base_py0_acc = float(base_m_cell["codeblock_split"]["has_py_0"]["accuracy"] or 0.0)
    p3a_py_lower = base_py1_acc < base_py0_acc
    p3a_contrast_holds = d_m_nocb < -0.04 and d_g_nocb < -0.015

    p4a_pass = (
        primary_verdict == "joint_format_and_substantive"
        and ci_m_cond[1] is not None
        and ci_m_cond[1] < -0.05
        and -0.22 <= d_m_both <= -0.10
        and ci_m_both[1] is not None
        and ci_m_both[1] < -0.05
        and ci_g[1] is not None
        and ci_g[1] < -0.05
    )

    m_trans = transitions["math500"]["per_seed"]
    g_trans = transitions["gsm8k"]["per_seed"]
    m_lb_mcn = {item["seed_a"]: item["p_exact_two_sided"] for item in m_lb["mcnemar_per_seed_pair"]}
    p5_math_r2w = all(v["right_to_wrong"] > v["wrong_to_right"] for v in m_trans.values())
    p5_math_p = all(p < 0.05 for p in m_lb_mcn.values())
    p5_math_no_ans = all((v["share_of_right_to_wrong_no_answer"] or 0.0) >= 0.50 for v in m_trans.values())
    p5_gsm_r2w = all(v["right_to_wrong"] > v["wrong_to_right"] for v in g_trans.values())

    lean_subj = lean_m["per_subject_pooled"]
    ctrl_subj = ctrl_m["per_subject_pooled"]
    all_subj_trail = all(
        lean_subj[s]["accuracy_mean"] < ctrl_subj[s]["accuracy_mean"] for s in lean_subj
    )
    top_no_ans_subject = max(
        lean_subj.items(), key=lambda kv: float(kv[1]["no_extracted_answer_share_mean"])
    )[0]
    p6_top_in_predicted_set = top_no_ans_subject in {
        "geometry",
        "number_theory",
        "intermediate_algebra",
    }

    return {
        "applicable": True,
        "candidate_b_truncation_verdict": cand_b_verdict,
        "candidate_c_base_codeblock_verdict": cand_c_verdict,
        "key_quantities": {
            "base_math500_has_py_0_accuracy": base_py0_acc,
            "base_math500_has_py_1_accuracy": base_py1_acc,
            "ctrl_math500_median_n_tok": ctrl_m_med_tok,
            "delta_gsm8k_uncond": d_g,
            "delta_math500_both_extracted": d_m_both,
            "delta_math500_marginal_extracted": d_m_cond,
            "delta_math500_no_extracted_answer_share": d_no_ans,
            "delta_math500_uncond": d_m_uncond,
            "lean_minus_base_gsm8k_no_codeblock": d_g_nocb,
            "lean_minus_base_math500_no_codeblock": d_m_nocb,
            "lean_math500_median_n_tok": lean_m_med_tok,
            "lean_math500_top_no_answer_subject": top_no_ans_subject,
        },
        "prediction_checks": {
            "P1a_delimiter_shares": {
                "gsm8k_base_hash_lt_10pct": p1a_gsm_hash_base,
                "gsm8k_sft_hash_lt_5pct": p1a_gsm_hash_sft,
                "gsm8k_sources_match": p1a_gsm_sources,
                "math500_hash_lt_2pct": p1a_math_hash,
                "math500_no_answer_ranges": p1a_math_no_ans,
                "passed": bool(
                    p1a_math_no_ans
                    and p1a_math_hash
                    and p1a_gsm_hash_sft
                    and p1a_gsm_hash_base
                    and p1a_gsm_sources
                ),
            },
            "P2a_low_truncation_zero_runon": {"passed": bool(p2a_pass)},
            "P2b_length_quantiles_and_nontrunc_gap": {"passed": bool(p2b_pass)},
            "P3a_base_codeblock_direction_and_robustness": {
                "base_has_py_1_lower_than_has_py_0": bool(p3a_py_lower),
                "lean_minus_base_remains_negative_without_codeblocks": bool(p3a_contrast_holds),
                "passed": bool(p3a_py_lower and p3a_contrast_holds),
            },
            "P4a_joint_format_and_substantive_gap": {"passed": bool(p4a_pass)},
            "P5_base_to_lean_transitions": {
                "gsm8k_r2w_gt_w2r_all_seeds": bool(p5_gsm_r2w),
                "math500_mcnemar_p_lt_0_05_all_seeds": bool(p5_math_p),
                "math500_r2w_gt_w2r_all_seeds": bool(p5_math_r2w),
                "math500_r2w_no_answer_ge_50pct_all_seeds": bool(p5_math_no_ans),
                "passed": bool(p5_math_r2w and p5_math_p and p5_math_no_ans and p5_gsm_r2w),
            },
            "P6_math500_per_subject": {
                "lean_trails_control_all_7_subjects": bool(all_subj_trail),
                "passed": bool(all_subj_trail and p6_top_in_predicted_set),
                "top_no_answer_subject": top_no_ans_subject,
                "top_subject_in_predicted_set": bool(p6_top_in_predicted_set),
            },
        },
        "primary_mechanism_verdict": primary_verdict,
    }


def render_figure(payload: dict[str, Any], fig_path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.8), dpi=200)
    ax_a, ax_b, ax_c, ax_d = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]

    arm_order = ["base", "lean_unfiltered", "nl_math_control"]
    arm_labels = {
        "base": "base\n(eval-only)",
        "lean_unfiltered": "lean_unfiltered\n(LoRA SFT, seeds 42-44)",
        "nl_math_control": "nl_math_control\n(LoRA SFT, avail. seeds)",
    }
    colors = {
        "base": "#4C78A8",
        "lean_unfiltered": "#E45756",
        "nl_math_control": "#54A24B",
    }

    cells = payload["cells"]
    pooled = payload["pooled_conditions"]
    contrasts = payload["paired_contrasts"]

    # Panel A: MATH-500 emission & format shares per condition
    metrics_a = [
        ("boxed_share", "\\boxed{}\nspan"),
        ("extracted_answer_share", "Extracted\nanswer"),
        ("trunc_proxy_share", "n_tok >= 1020\n(trunc. proxy)"),
        ("has_py_share", "```python\nblock"),
    ]
    x_a = np.arange(len(metrics_a))
    width = 0.25
    for idx, arm in enumerate(arm_order):
        if arm not in pooled.get("math500", {}):
            continue
        arm_cells = [c for c in cells if c["bench"] == "math500" and c["arm"] == arm]
        means = [float(np.mean([c[m_key] for c in arm_cells])) for m_key, _ in metrics_a]
        offset = (idx - 1) * width
        ax_a.bar(
            x_a + offset,
            means,
            width=width * 0.9,
            color=colors[arm],
            alpha=0.82,
            label=arm,
            zorder=3,
        )
        for j, (m_key, _) in enumerate(metrics_a):
            pts = [float(c[m_key]) for c in arm_cells]
            jitter = np.linspace(-0.03, 0.03, num=len(pts)) if len(pts) > 1 else [0.0]
            ax_a.scatter(
                np.full(len(pts), x_a[j] + offset) + jitter,
                pts,
                color="#1f1f1f",
                s=18,
                zorder=4,
            )
    ax_a.set_xticks(x_a)
    ax_a.set_xticklabels([label for _, label in metrics_a], fontsize=9)
    ax_a.set_ylim(0.0, 1.06)
    ax_a.set_ylabel("Share of MATH-500 test problems (n=500)", fontsize=9.5)
    ax_a.set_title("A. MATH-500 Format & Length-Cap Shares by Condition", fontsize=10.5, fontweight="bold")
    ax_a.legend(loc="upper right", fontsize=8.5, framealpha=0.9)
    ax_a.grid(True, which="major", alpha=0.4)

    # Panel B: MATH-500 unconditional vs conditional accuracy (has_pred_answer == 1)
    x_b = np.arange(len(arm_order))
    w_b = 0.34
    for idx, arm in enumerate(arm_order):
        arm_cells = [c for c in cells if c["bench"] == "math500" and c["arm"] == arm]
        if not arm_cells:
            continue
        uncond_vals = [float(c["accuracy"]) for c in arm_cells]
        cond_vals = [float(c["cond_accuracy_extracted"]) for c in arm_cells if c["cond_accuracy_extracted"] is not None]
        u_mean = float(np.mean(uncond_vals))
        c_mean = float(pooled["math500"][arm]["cond_accuracy_extracted_pooled"])
        b1 = ax_b.bar(
            x_b[idx] - w_b / 2,
            u_mean,
            width=w_b * 0.92,
            color=colors[arm],
            alpha=0.9,
            label="Unconditional (n=500)" if idx == 0 else None,
            zorder=3,
        )
        b2 = ax_b.bar(
            x_b[idx] + w_b / 2,
            c_mean,
            width=w_b * 0.92,
            color=colors[arm],
            alpha=0.45,
            hatch="//",
            edgecolor="#222222",
            label="Given extracted answer" if idx == 0 else None,
            zorder=3,
        )
        del b1, b2
        j_u = np.linspace(-0.03, 0.03, num=len(uncond_vals)) if len(uncond_vals) > 1 else [0.0]
        ax_b.scatter(np.full(len(uncond_vals), x_b[idx] - w_b / 2) + j_u, uncond_vals, color="#111111", s=20, zorder=4)
        j_c = np.linspace(-0.03, 0.03, num=len(cond_vals)) if len(cond_vals) > 1 else [0.0]
        ax_b.scatter(np.full(len(cond_vals), x_b[idx] + w_b / 2) + j_c, cond_vals, color="#111111", s=20, zorder=4)
    ax_b.set_xticks(x_b)
    ax_b.set_xticklabels([arm_labels[a] for a in arm_order], fontsize=8.8)
    ax_b.set_ylim(0.0, 1.0)
    ax_b.set_ylabel("MATH-500 test benchmark score (higher is better)", fontsize=9.5)
    ax_b.set_title("B. MATH-500 Unconditional vs. Extracted-Answer Accuracy", fontsize=10.5, fontweight="bold")
    ax_b.legend(loc="upper left", fontsize=8.5, framealpha=0.9)
    ax_b.grid(True, which="major", alpha=0.4)

    # Panel C: GSM8K accuracy and answer-source shares
    metrics_c = [
        ("accuracy", "Benchmark accuracy\n(higher is better)"),
        ("boxed_share", "\\boxed{} share"),
        ("trailing_fallback", "Trailing-number\nfallback share"),
    ]
    x_c = np.arange(len(metrics_c))
    for idx, arm in enumerate(arm_order):
        arm_cells = [c for c in cells if c["bench"] == "gsm8k" and c["arm"] == arm]
        if not arm_cells:
            continue
        vals_per_metric = [
            [float(c["accuracy"]) for c in arm_cells],
            [float(c["boxed_share"]) for c in arm_cells],
            [float(c["answer_source_breakdown"]["trailing_number_fallback_share"]) for c in arm_cells],
        ]
        means_c = [float(np.mean(v)) for v in vals_per_metric]
        offset = (idx - 1) * width
        ax_c.bar(
            x_c + offset,
            means_c,
            width=width * 0.9,
            color=colors[arm],
            alpha=0.82,
            label=arm,
            zorder=3,
        )
        for j, pts in enumerate(vals_per_metric):
            jitter = np.linspace(-0.03, 0.03, num=len(pts)) if len(pts) > 1 else [0.0]
            ax_c.scatter(np.full(len(pts), x_c[j] + offset) + jitter, pts, color="#1f1f1f", s=18, zorder=4)
    ax_c.set_xticks(x_c)
    ax_c.set_xticklabels([label for _, label in metrics_c], fontsize=9)
    ax_c.set_ylim(0.0, 1.06)
    ax_c.set_ylabel("GSM8K test proportion / score (n=1,319; higher is better)", fontsize=9.5)
    ax_c.set_title("C. GSM8K Accuracy & Extractor Source Shares (100% Extracted)", fontsize=10.5, fontweight="bold")
    ax_c.legend(loc="lower right", fontsize=8.5, framealpha=0.9)
    ax_c.grid(True, which="major", alpha=0.4)

    # Panel D: Seed-pooled paired contrasts (lean_unfiltered minus nl_math_control & base) with 95% bootstrap CIs
    contrast_rows: list[tuple[str, float, float, float, str]] = []
    if "math500" in contrasts and "lean_unfiltered minus nl_math_control" in contrasts["math500"]:
        mc = contrasts["math500"]["lean_unfiltered minus nl_math_control"]
        mb = contrasts["math500"]["lean_unfiltered minus base"]
        contrast_rows.extend(
            [
                (
                    "MATH-500: lean - ctrl (all, n=500)",
                    float(mc["all_problems"]["diff"]),
                    float(mc["all_problems"]["bootstrap95"][0]),
                    float(mc["all_problems"]["bootstrap95"][1]),
                    "#E45756",
                ),
                (
                    "MATH-500: lean - ctrl (given extracted)",
                    float(mc["marginal_extracted"]["diff"]),
                    float(mc["marginal_extracted"]["bootstrap95"][0]),
                    float(mc["marginal_extracted"]["bootstrap95"][1]),
                    "#F58518",
                ),
                (
                    f"MATH-500: lean - ctrl (both extracted, n={mc['both_extracted']['n_problems']})",
                    float(mc["both_extracted"]["diff"]),
                    float(mc["both_extracted"]["bootstrap95"][0]),
                    float(mc["both_extracted"]["bootstrap95"][1]),
                    "#F58518",
                ),
                (
                    f"MATH-500: lean - ctrl (non-trunc, n={mc['non_truncated_no_runon']['n_problems']})",
                    float(mc["non_truncated_no_runon"]["diff"]),
                    float(mc["non_truncated_no_runon"]["bootstrap95"][0]),
                    float(mc["non_truncated_no_runon"]["bootstrap95"][1]),
                    "#E45756",
                ),
                (
                    "MATH-500: lean - base (all, n=500)",
                    float(mb["all_problems"]["diff"]),
                    float(mb["all_problems"]["bootstrap95"][0]),
                    float(mb["all_problems"]["bootstrap95"][1]),
                    "#4C78A8",
                ),
                (
                    f"MATH-500: lean - base (base no py, n={mb['base_no_codeblock']['n_problems']})",
                    float(mb["base_no_codeblock"]["diff"]),
                    float(mb["base_no_codeblock"]["bootstrap95"][0]),
                    float(mb["base_no_codeblock"]["bootstrap95"][1]),
                    "#4C78A8",
                ),
            ]
        )
    if "gsm8k" in contrasts and "lean_unfiltered minus nl_math_control" in contrasts["gsm8k"]:
        gc = contrasts["gsm8k"]["lean_unfiltered minus nl_math_control"]
        gb = contrasts["gsm8k"]["lean_unfiltered minus base"]
        contrast_rows.extend(
            [
                (
                    "GSM8K: lean - ctrl (all, n=1,319)",
                    float(gc["all_problems"]["diff"]),
                    float(gc["all_problems"]["bootstrap95"][0]),
                    float(gc["all_problems"]["bootstrap95"][1]),
                    "#E45756",
                ),
                (
                    "GSM8K: lean - base (all, n=1,319)",
                    float(gb["all_problems"]["diff"]),
                    float(gb["all_problems"]["bootstrap95"][0]),
                    float(gb["all_problems"]["bootstrap95"][1]),
                    "#4C78A8",
                ),
            ]
        )

    y_pos = np.arange(len(contrast_rows))[::-1]
    ax_d.axvspan(-0.05, 0.05, color="#CCCCCC", alpha=0.35, label="Prereg +/-0.05 (+/-5 pp) band")
    ax_d.axvline(0.0, color="#222222", linestyle="--", linewidth=1.0)
    for y, (lbl, est, lo, hi, col) in zip(y_pos, contrast_rows):
        ax_d.errorbar(
            est,
            y,
            xerr=[[est - lo], [hi - est]],
            fmt="o",
            color=col,
            ecolor="#222222",
            elinewidth=1.4,
            capsize=3.5,
            markersize=5.5,
            zorder=4,
        )
    ax_d.set_yticks(y_pos)
    ax_d.set_yticklabels([r[0] for r in contrast_rows], fontsize=8.3)
    ax_d.set_xlabel(
        "Held-out test accuracy difference (arm A minus arm B; >0 favors lean_unfiltered)",
        fontsize=9.0,
    )
    ax_d.set_ylabel("Benchmark & pre-specified filter slice", fontsize=9.2)
    ax_d.set_title("D. Paired Contrasts (95% Problem-Bootstrap CI, 20k Draws)", fontsize=9.8, fontweight="bold")
    ax_d.legend(loc="lower left", fontsize=8.2, framealpha=0.9)
    ax_d.grid(True, which="major", alpha=0.4)

    fig.suptitle(
        "Experiment 02 Diagnostics of Saved Exp 01 Predictions (Qwen/Qwen3-4B-Base, eval_math.py, benchmark score, no DT)",
        fontsize=11.0,
        fontweight="bold",
        y=0.99,
    )
    fig.tight_layout(rect=(0.01, 0.01, 0.99, 0.968))
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_path, dpi=200)
    plt.close(fig)


def analyze_predictions(
    feats_path: Path,
    eval_summaries_path: Path | None = None,
    sherlock_aggregates_path: Path | None = None,
    bootstrap_draws: int = 20000,
    bootstrap_seed: int = 20261201,
) -> dict[str, Any]:
    rows = load_features(feats_path)
    grouped, bench_ids = group_and_validate(rows)
    benches = [b for b in ("math500", "gsm8k") if b in bench_ids] + [
        b for b in sorted(bench_ids) if b not in {"math500", "gsm8k"}
    ]
    arms_seeds: dict[str, list[int]] = {}
    for arm, seed, _bench in sorted(grouped):
        if seed not in arms_seeds.setdefault(arm, []):
            arms_seeds[arm].append(seed)
    for arm in arms_seeds:
        arms_seeds[arm].sort()

    missing_sft_seeds = {
        arm: [s for s in EXPECTED_SFT_SEEDS if s not in arms_seeds.get(arm, [])]
        for arm in ("lean_unfiltered", "nl_math_control")
    }

    if eval_summaries_path is None:
        candidate = feats_path.parent / "eval_summaries.txt"
        if candidate.exists():
            eval_summaries_path = candidate
    if sherlock_aggregates_path is None:
        candidate_agg = feats_path.parent / "sherlock_aggregates.txt"
        if candidate_agg.exists():
            sherlock_aggregates_path = candidate_agg

    eval_check = crosscheck_eval_summaries(grouped, eval_summaries_path)
    agg_check = crosscheck_sherlock_aggregates(grouped, sherlock_aggregates_path)

    cells: list[dict[str, Any]] = []
    for bench in benches:
        for arm in sorted(arms_seeds):
            for s in arms_seeds[arm]:
                if (arm, s, bench) in grouped:
                    cells.append(summarize_cell(arm, s, bench, grouped[(arm, s, bench)]))

    pooled = summarize_pooled_conditions(grouped, arms_seeds, benches)
    contrasts = compute_paired_contrasts(grouped, arms_seeds, benches, bootstrap_draws, bootstrap_seed)
    transitions = compute_transitions(grouped, arms_seeds, benches)
    prereg_eval = evaluate_prereg(cells, pooled, contrasts, transitions)

    digests = file_digests(feats_path)
    return {
        "available_seeds_by_arm": arms_seeds,
        "base_to_lean_transitions": transitions,
        "benchmarks_present": benches,
        "bootstrap_config": {
            "draws": bootstrap_draws,
            "interval_type": "95% problem-clustered percentile bootstrap",
            "resampling_unit": "problems",
            "seed": bootstrap_seed,
        },
        "cells": cells,
        "eval_summaries_crosscheck": eval_check,
        "experiment": "02_exp01_prediction_diagnostics_start_01Dec2026",
        "grader_policy": GRADER_POLICY,
        "harness": HARNESS_NAME,
        "input_file": {
            "md5": digests["md5"],
            "n_rows": len(rows),
            "name": feats_path.name,
            "sha256": digests["sha256"],
        },
        "metric_label": METRIC_LABEL,
        "missing_sft_seeds": missing_sft_seeds,
        "model": MODEL_NAME,
        "paired_contrasts": contrasts,
        "pooled_conditions": pooled,
        "prereg_evaluation": prereg_eval,
        "sherlock_aggregates_crosscheck": agg_check,
    }


def format_console_summary(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        f"Experiment: {payload['experiment']}",
        f"Model: {payload['model']} | Harness: {payload['harness']}",
        f"Metric class: {payload['metric_label']} | Grader policy: {payload['grader_policy']}",
        (
            f"Input: {payload['input_file']['name']} (rows={payload['input_file']['n_rows']}, "
            f"md5={payload['input_file']['md5']})"
        ),
        f"Available seeds by condition: {payload['available_seeds_by_arm']}",
        f"Missing SFT seeds (expected 42,43,44): {payload['missing_sft_seeds']}",
    ]
    ec = payload["eval_summaries_crosscheck"]
    if ec["checked"]:
        lines.append(
            f"eval_summaries.txt cross-check ({ec['path']}): "
            f"{len(ec['mismatches'])} mismatches across {ec['n_cells_checked']} benchmark runs"
        )
        for m in ec["mismatches"]:
            lines.append(f"  MISMATCH: {m}")
    else:
        lines.append("eval_summaries.txt cross-check: file not provided/found")

    ac = payload["sherlock_aggregates_crosscheck"]
    if ac["checked"]:
        lines.append(
            f"sherlock_aggregates.txt cross-check ({ac['path']}): "
            f"{len(ac['mismatches'])} mismatches across {ac['n_cells_checked']} benchmark runs"
        )
        for m in ac["mismatches"]:
            lines.append(f"  AGG MISMATCH: {m}")

    lines.append("\n=== Per-Run Diagnostics ===")
    for c in payload["cells"]:
        w_lo, w_hi = c["wilson95"]
        cond_s = (
            f"{c['cond_accuracy_extracted']:.4f} (n={c['n_extracted_answer']})"
            if c["cond_accuracy_extracted"] is not None
            else "n/a"
        )
        tok = c["n_tok_stats"]
        ch = c["len_chars_stats"]
        lines.append(
            f"[{c['benchmark_label']}] {c['arm']} seed={c['seed']}: "
            f"acc={c['n_correct']}/{c['n']}={c['accuracy']:.4f} Wilson95=[{w_lo:.4f},{w_hi:.4f}] | "
            f"cond_acc={cond_s} | boxed={c['boxed_share']:.4f} hash={c['has_hash_share']:.4f} "
            f"py={c['has_py_share']:.4f} out={c['has_out_share']:.4f} runon={c['runon_share']:.4f} "
            f"no_ans={c['no_extracted_answer_share']:.4f} tok>=1020={c['trunc_proxy_share']:.4f} | "
            f"n_tok(med/p90/max)={tok['median']:.1f}/{tok['p90']:.1f}/{tok['max']} "
            f"chars(med/p90/max)={ch['median']:.1f}/{ch['p90']:.1f}/{ch['max']}"
        )

    lines.append("\n=== Problem-Level Paired Contrasts ===")
    for bench, b_block in payload["paired_contrasts"].items():
        lines.append(f"-- {BENCH_LABELS.get(bench, bench)} --")
        for name, item in b_block.items():
            ap = item["all_problems"]
            me = item["marginal_extracted"]
            be = item["both_extracted"]
            lines.append(
                f"  {name} (seeds {item['seeds_a']} vs {item['seeds_b']}): "
                f"all={ap['diff']:+.4f} [{ap['bootstrap95'][0]:+.4f},{ap['bootstrap95'][1]:+.4f}] (n={ap['n_problems']}) | "
                f"given_ext={me['diff']:+.4f} [{me['bootstrap95'][0]:+.4f},{me['bootstrap95'][1]:+.4f}] | "
                f"both_ext={be['diff']:+.4f} [{be['bootstrap95'][0]:+.4f},{be['bootstrap95'][1]:+.4f}] (n={be['n_problems']})"
            )
            for mcn in item["mcnemar_per_seed_pair"]:
                lines.append(
                    f"    McNemar ({mcn['seed_a']} vs {mcn['seed_b']}): "
                    f"b={mcn['b_a_right_b_wrong']}, c={mcn['c_a_wrong_b_right']}, "
                    f"diff={mcn['diff']:+.4f}, exact_p={mcn['p_exact_two_sided']:.4e}"
                )

    lines.append("\n=== Base-to-Lean Transitions ===")
    for bench, t_block in payload["base_to_lean_transitions"].items():
        lines.append(f"-- {t_block['benchmark_label']} (n={t_block['n_problems']}) --")
        for s, st in t_block["per_seed"].items():
            lines.append(
                f"  seed {s}: R->R={st['right_to_right']}, R->W={st['right_to_wrong']} "
                f"(no_ans={st['right_to_wrong_no_answer']}, wrong_ans={st['right_to_wrong_wrong_answer']}), "
                f"W->R={st['wrong_to_right']}, W->W={st['wrong_to_wrong']}"
            )

    pe = payload["prereg_evaluation"]
    if pe.get("applicable"):
        lines.append("\n=== Preregistered Decision Verdicts ===")
        lines.append(f"  Primary mechanism verdict: {pe['primary_mechanism_verdict']}")
        lines.append(f"  Candidate (b) truncation/run-on verdict: {pe['candidate_b_truncation_verdict']}")
        lines.append(f"  Candidate (c) base code-block verdict: {pe['candidate_c_base_codeblock_verdict']}")
        for p_key, p_val in pe["prediction_checks"].items():
            lines.append(f"  {p_key}: passed={p_val['passed']} ({p_val})")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feats", type=Path, required=True, help="Path to feats.csv.gz or feats.csv")
    parser.add_argument("--out", type=Path, required=True, help="Path to output JSON summary")
    parser.add_argument(
        "--eval-summaries",
        type=Path,
        default=None,
        help="Optional path to eval_summaries.txt (defaults to sibling of --feats if present)",
    )
    parser.add_argument(
        "--sherlock-aggregates",
        type=Path,
        default=None,
        help="Optional path to sherlock_aggregates.txt (defaults to sibling of --feats if present)",
    )
    parser.add_argument(
        "--fig",
        type=Path,
        default=None,
        help="Optional path to save diagnostic PNG figure",
    )
    parser.add_argument("--bootstrap-draws", type=int, default=20000)
    parser.add_argument("--bootstrap-seed", type=int, default=20261201)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = analyze_predictions(
        feats_path=args.feats,
        eval_summaries_path=args.eval_summaries,
        sherlock_aggregates_path=args.sherlock_aggregates,
        bootstrap_draws=args.bootstrap_draws,
        bootstrap_seed=args.bootstrap_seed,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.fig is not None:
        render_figure(payload, args.fig)
    print(format_console_summary(payload))


if __name__ == "__main__":
    main()
