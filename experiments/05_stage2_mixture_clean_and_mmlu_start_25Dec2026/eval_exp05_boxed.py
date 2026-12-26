"""Exp 05 instructed-boxed eval wrapper (extends Exp 01 eval_math.py --arm choices).

Uses the exact Exp 03 instructed-boxed prompt ("Put your final answer within \\boxed{}.")
and Exp 01 greedy decoding (max_new_tokens=1024). Benchmark score; no Lean check; no DT.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import eval_math as em  # noqa: E402
from formatting import PROMPT_HEAD, PROMPT_TAIL  # noqa: E402

INSTRUCTION = "\n\nPut your final answer within \\boxed{}."
EXP05_ARMS = ["base", "lean_unfiltered", "nl_math_control", "nl_1M", "mix_2M", "lean_clean_2M"]


def instructed_prompt(problem: str) -> str:
    return f"{PROMPT_HEAD}{problem.strip()}{INSTRUCTION}{PROMPT_TAIL}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", required=True, choices=EXP05_ARMS)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    parser.add_argument("--adapter", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-new-tokens", type=int, default=1024)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--regrade-only", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    return parser.parse_args()


em.eval_prompt = instructed_prompt
em.parse_args = parse_args

if __name__ == "__main__":
    em.main()
