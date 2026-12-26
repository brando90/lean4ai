"""Independent recompute of Exp 05 summary metrics (zero shared code with analyze_exp05.py).

Reuses only frozen grader_v2.py (v2.1). Asserts exact agreement with exp05_summary.json.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

em = g2.em
SEEDS = (42, 43, 44)


def load_acc(jsonl_path: Path, bench: str) -> tuple[int, int, float]:
    rows = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    k = sum(1 for r in rows if g2.grade_row_v2(r, bench))
    return k, len(rows), k / len(rows)


def paired_t_df2_numeric(xs: list[float]) -> tuple[float, float, float]:
    m = sum(xs) / 3.0
    var = sum((x - m) ** 2 for x in xs) / 2.0
    sd = math.sqrt(var)
    if sd == 0.0:
        return m, 0.0, 0.0 if m != 0.0 else 1.0
    t = m / (sd / math.sqrt(3.0))
    # Numerical Simpson integration of Student-t (df=2) PDF from -|t| to |t|
    n_steps = 4000
    a = abs(t)
    h = a / n_steps
    pdf = lambda u: (1.0 + u * u / 2.0) ** (-1.5) / (2.0 * math.sqrt(2.0))  # noqa: E731
    s = pdf(0.0) + pdf(a)
    for i in range(1, n_steps):
        s += (4.0 if i % 2 == 1 else 2.0) * pdf(i * h)
    cdf_pos = 0.5 + (h / 3.0) * s
    p = max(0.0, min(1.0, 2.0 * (1.0 - cdf_pos)))
    return m, t, p


def main() -> None:
    runs = HERE / "results" / "runs"
    summ = json.loads((HERE / "results" / "exp05_summary.json").read_text(encoding="utf-8"))
    for b, (bench, fname) in (("math500", ("MATH-500", "preds_math500.jsonl")), ("gsm8k", ("GSM8K", "preds_gsm8k.jsonl"))):
        deltas = []
        for s in SEEDS:
            km, nm, am = load_acc(runs / "mix_2M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            kn, nn, an = load_acc(runs / "nl_1M" / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
            assert km == summ["cells"][f"mix_2M/seed_{s}/{b}"]["correct"]
            assert kn == summ["cells"][f"nl_1M/seed_{s}/{b}"]["correct"]
            deltas.append(am - an)
        m, t, p = paired_t_df2_numeric(deltas)
        rec = summ["stage2_primary"][b]
        assert abs(m - rec["mean"]) < 5e-4, f"{b} mean mismatch: {m} vs {rec['mean']}"
        if rec["t"] is not None:
            assert abs(t - rec["t"]) < 5e-3, f"{b} t mismatch: {t} vs {rec['t']}"
        assert abs(p - rec["p_two_sided"]) < 1e-4, f"{b} p mismatch: {p} vs {rec['p_two_sided']}"
        print(f"RECOMPUTE OK {b}: mean={m:.4f}, t={t:.3f}, p={p:.6f}")
    print("ALL EXP05 RECOMPUTE CHECKS PASSED (0 mismatches)")


if __name__ == "__main__":
    main()
