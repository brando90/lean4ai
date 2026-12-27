"""Independent recompute for Exp 11 (zero shared stats code with analyze_exp11.py)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP04 = HERE.parent / "04_h1_format_controlled_seed_replication_start_13Dec2026"
sys.path.insert(0, str(EXP04))
import grader_v2 as g2  # noqa: E402

SEEDS = (42, 43, 44)


def load_acc(p: Path, bench: str) -> tuple[int, int, float]:
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    k = sum(1 for r in rows if g2.grade_row_v2(r, bench))
    return k, len(rows), k / len(rows)


def main() -> None:
    runs = HERE / "results" / "runs"
    summ = json.loads((HERE / "results" / "exp11_llama3_summary.json").read_text(encoding="utf-8"))
    for b, (bench, fname) in (("math500", ("MATH-500", "preds_math500.jsonl")), ("gsm8k", ("GSM8K", "preds_gsm8k.jsonl"))):
        kb, nb, _ = load_acc(runs / "base" / "eval_boxed_instruction" / fname, bench)
        assert kb == summ["cells"][f"base/{b}"]["correct"]
        assert nb == summ["cells"][f"base/{b}"]["n"]
        for dir_arm, key_arm in (("lean_unfiltered", "lean_2M"), ("nl_math_control", "nl_2M")):
            for s in SEEDS:
                k, n, _ = load_acc(runs / dir_arm / f"seed_{s}" / "eval_boxed_instruction" / fname, bench)
                assert k == summ["cells"][f"{key_arm}/seed_{s}/{b}"]["correct"]
                assert n == summ["cells"][f"{key_arm}/seed_{s}/{b}"]["n"]
    print("ALL EXP11 RECOMPUTE CHECKS PASSED (0 mismatches)")


if __name__ == "__main__":
    main()
