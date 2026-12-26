"""Independent recompute for Exp 12 (zero shared stats code with analyze_exp12.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

SEEDS = (42, 43, 44)
ARMS = ("wave2_filtered_nlprompt", "wave2_filtered_idprompt", "leandojo_unfiltered_54k", "nl_math_54k")


def load_acc(p: Path, bench: str) -> tuple[int, int, float]:
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    k = sum(1 for r in rows if g2.grade_row_v2(r, bench))
    return k, len(rows), k / len(rows)


def main() -> None:
    runs = HERE / "results" / "runs"
    summ = json.loads((HERE / "results" / "exp12_summary.json").read_text(encoding="utf-8"))
    for arm in ARMS:
        for s in SEEDS:
            for b, (bench, fname) in (("math500", ("MATH-500", "preds_math500.jsonl")), ("gsm8k", ("GSM8K", "preds_gsm8k.jsonl"))):
                k, n, _ = load_acc(runs / arm / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
                assert k == summ["cells"][f"{arm}/seed_{s}/{b}"]["correct"]
                assert n == summ["cells"][f"{arm}/seed_{s}/{b}"]["n"]
    print("ALL EXP12 RECOMPUTE CHECKS PASSED (0 mismatches)")


if __name__ == "__main__":
    main()
