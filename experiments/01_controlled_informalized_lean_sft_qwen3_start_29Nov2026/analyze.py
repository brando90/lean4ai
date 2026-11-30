"""Summarize completed cells and the preregistered paired contrasts."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from eval_math import wilson_interval

BENCHMARKS = ("MATH-500", "GSM8K")
SEEDS = (42, 43, 44)
PRIMARY_ALPHA = 0.05 / 2
FAMILY6_ALPHA = 0.05 / 6


def regularized_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_beta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    beta_term = math.exp(log_beta)
    if x < (a + 1.0) / (a + b + 2.0):
        return beta_term * _betacf(a, b, x) / a
    return 1.0 - beta_term * _betacf(b, a, 1.0 - x) / b


def _betacf(a: float, b: float, x: float) -> float:
    am = 1.0
    bm = 1.0
    az = 1.0
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    bz = 1.0 - qab * x / qap
    previous = az
    for m in range(1, 201):
        em = float(m)
        tem = em + em
        d = em * (b - em) * x / ((qam + tem) * (a + tem))
        ap = az + d * am
        bp = bz + d * bm
        d = -(a + em) * (qab + em) * x / ((a + tem) * (qap + tem))
        app = ap + d * az
        bpp = bp + d * bz
        am = ap / bpp
        bm = bp / bpp
        az = app / bpp
        bz = 1.0
        if abs(az - previous) < 3e-14 * abs(az):
            return az
        previous = az
    raise RuntimeError("t distribution series did not converge")


def paired_t_test(deltas: list[float]) -> dict[str, float | None]:
    n = len(deltas)
    if n < 2:
        return {"df": None, "mean": None, "p": None, "t": None}
    mean = sum(deltas) / n
    var = sum((item - mean) ** 2 for item in deltas) / (n - 1)
    if var == 0.0:
        p_value = 1.0 if mean == 0.0 else 0.0
        t_stat = 0.0 if mean == 0.0 else math.copysign(math.inf, mean)
        return {"df": float(n - 1), "mean": mean, "p": p_value, "t": t_stat}
    t_stat = mean / math.sqrt(var / n)
    x = (n - 1) / ((n - 1) + t_stat * t_stat)
    p_value = regularized_beta(0.5 * (n - 1), 0.5, x)
    return {"df": float(n - 1), "mean": mean, "p": p_value, "t": t_stat}


def load_cell(path: Path) -> dict[str, Any] | None:
    summary = path / "eval_summary.json"
    if not summary.exists():
        return None
    return json.loads(summary.read_text(encoding="utf-8"))


def accuracy(cell: dict[str, Any] | None, benchmark: str) -> float | None:
    if cell is None:
        return None
    block = cell.get("benchmarks", {}).get(benchmark)
    if not isinstance(block, dict) or "accuracy" not in block:
        return None
    return float(block["accuracy"])


def fmt_cell(cell: dict[str, Any] | None, benchmark: str) -> str:
    if cell is None:
        return "missing"
    block = cell.get("benchmarks", {}).get(benchmark)
    if not isinstance(block, dict):
        return "missing"
    correct = int(block["n_correct"])
    total = int(block["n_total"])
    low, high = wilson_interval(correct, total)
    acc = correct / total if total else float("nan")
    return f"{correct}/{total} = {acc:.4f} Wilson95 [{low:.4f}, {high:.4f}]"


def contrast(name: str, deltas: list[float]) -> dict[str, object]:
    stats = paired_t_test(deltas)
    p_value = stats["p"]
    return {
        "deltas": deltas,
        "mean": stats["mean"],
        "name": name,
        "p": p_value,
        "p_below_primary_bonferroni": None if p_value is None else bool(p_value < PRIMARY_ALPHA),
        "p_below_six_test_bonferroni": None if p_value is None else bool(p_value < FAMILY6_ALPHA),
        "t": stats["t"],
    }


def discover(runs: Path) -> dict[str, Any]:
    found: dict[str, Any] = {"base": load_cell(runs / "base")}
    for arm in ("lean_unfiltered", "nl_math_control"):
        found[arm] = {seed: load_cell(runs / arm / f"seed_{seed}") for seed in SEEDS}
    return found


def build_report(runs: Path) -> str:
    cells = discover(runs)
    lines = [
        "# Wave 1 results",
        "",
        "**Date:** filled by `analyze.py` from `eval_summary.json`.",
        "",
        "**TLDR:** Every accuracy below is a benchmark score. No Lean check. No differential testing.",
        "",
        "| Arm | Seed | MATH-500 | GSM8K |",
        "|---|---|---|---|",
    ]
    base = cells["base"]
    lines.append(f"| base | none | {fmt_cell(base, 'MATH-500')} | {fmt_cell(base, 'GSM8K')} |")
    for arm in ("lean_unfiltered", "nl_math_control"):
        for seed in SEEDS:
            cell = cells[arm][seed]
            lines.append(
                f"| {arm} | {seed} | {fmt_cell(cell, 'MATH-500')} | {fmt_cell(cell, 'GSM8K')} |"
            )
    lines.extend(["", "## Paired contrasts", ""])
    h1_parts: list[bool] = []
    for benchmark in BENCHMARKS:
        lean = [accuracy(cells["lean_unfiltered"][seed], benchmark) for seed in SEEDS]
        control = [accuracy(cells["nl_math_control"][seed], benchmark) for seed in SEEDS]
        base_acc = accuracy(base, benchmark)
        complete = all(item is not None for item in lean + control)
        lines.append(f"### {benchmark}")
        if not complete or base_acc is None:
            lines.append("Incomplete. No contrast is computed until every cell exists.")
            lines.append("")
            h1_parts.append(False)
            continue
        d_primary = [float(a) - float(b) for a, b in zip(lean, control)]
        d_lean_base = [float(a) - float(base_acc) for a in lean]
        d_control_base = [float(a) - float(base_acc) for a in control]
        reports = [
            contrast("lean_unfiltered - nl_math_control", d_primary),
            contrast("lean_unfiltered - base", d_lean_base),
            contrast("nl_math_control - base", d_control_base),
        ]
        for item in reports:
            lines.append(
                f"- {item['name']}: mean {item['mean']:.6f}, t={item['t']}, "
                f"two-sided p={item['p']}, primary Bonferroni p<0.025: "
                f"{item['p_below_primary_bonferroni']}, six-test Bonferroni p<0.008333: "
                f"{item['p_below_six_test_bonferroni']}"
            )
        primary = reports[0]
        supported = bool(primary["mean"] is not None and primary["mean"] > 0 and primary["p_below_primary_bonferroni"])
        h1_parts.append(supported)
        lines.append("")
    if len(h1_parts) == 2 and all(h1_parts):
        verdict = "H1 supported on both preregistered benchmarks"
    elif any(cell is None for seed in SEEDS for cell in (
        cells["lean_unfiltered"][seed],
        cells["nl_math_control"][seed],
    )) or base is None:
        verdict = "incomplete"
    else:
        verdict = "H1 not supported"
    lines.extend(
        [
            "## Decision",
            "",
            f"Preregistered H1 gate (both benchmarks, primary contrast, p < 0.025 and mean > 0): {verdict}.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("results.md"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    text = build_report(args.runs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
