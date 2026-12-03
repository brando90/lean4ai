"""Exp 01 eval_math.py with one change: the prompt adds an explicit boxed-answer instruction.

Prompt: "Problem:\n{problem}\n\nPut your final answer within \\boxed{}.\n\nSolution:\n".
Everything else (decoding, grading, files) is Exp 01's harness. Benchmark score; no Lean check; no DT.
"""

from __future__ import annotations

import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import eval_math as em  # noqa: E402
from formatting import PROMPT_HEAD, PROMPT_TAIL  # noqa: E402

INSTRUCTION = "\n\nPut your final answer within \\boxed{}."


def instructed_prompt(problem: str) -> str:
    return f"{PROMPT_HEAD}{problem.strip()}{INSTRUCTION}{PROMPT_TAIL}"


em.eval_prompt = instructed_prompt

if __name__ == "__main__":
    em.main()
