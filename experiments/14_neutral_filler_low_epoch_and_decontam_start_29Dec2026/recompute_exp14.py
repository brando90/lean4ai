"""Independent recompute for Exp 14 (zero shared stats code with analyze_exp14.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04))
import sympy  # noqa: F401,E402  Load before the frozen one-second per-answer timeout.
import grader_v2 as g2  # noqa: E402

SEEDS = (42, 43, 44)
ARMS = ("mix_63steps_neutral_filler", "nl_373k_63steps", "wave2_all167_nlprompt_2ep")


def main() -> None:
    runs = HERE / "results" / "runs"
    summ = json.loads((HERE / "results" / "exp14_summary.json").read_text(encoding="utf-8"))
    checked = 0
    for arm in ARMS:
        for s in SEEDS:
            for b, (bench, fname) in (("math500", ("MATH-500", "preds_math500.jsonl")), ("gsm8k", ("GSM8K", "preds_gsm8k.jsonl"))):
                key = f"{arm}/seed_{s}/{b}"
                if key not in summ["cells"]:
                    continue
                rows = [
                    json.loads(l)
                    for l in (runs / arm / f"seed_{s}" / "eval_boxed_instruction" / fname).read_text(encoding="utf-8").splitlines()
                    if l.strip()
                ]
                k = sum(1 for r in rows if g2.grade_row_v2(r, bench))
                assert k == summ["cells"][key]["correct"], f"Mismatch on {key}: {k} != {summ['cells'][key]['correct']}"
                assert len(rows) == summ["cells"][key]["n"]
                checked += 1
    assert checked == 18, f"Expected 18 Exp 14 cells checked, got {checked}"
    print(f"ALL EXP14 RECOMPUTE CHECKS PASSED ({checked} arm-seed-benchmark cells, 0 mismatches)")


if __name__ == "__main__":
    main()
