"""LoRA SFT for Exp 05 (extends Exp 01 train_sft.py with Stage 2 arm names).

Identical LoRA hyperparameters, masking, optimizer, schedule, and seed logic to Exp 01.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import train_sft as t01  # noqa: E402

EXP05_ARMS = ["nl_1M", "mix_2M", "lean_clean_2M", "lean_unfiltered", "nl_math_control"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-jsonl", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--arm", required=True, choices=EXP05_ARMS)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    parser.add_argument("--max-seq-len", type=int, default=1024)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--warmup-ratio", type=float, default=0.05)
    parser.add_argument("--micro-batch", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=16)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--lora-dropout", type=float, default=0.05)
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--smoke", action="store_true")
    return parser.parse_args()


t01.parse_args = parse_args

if __name__ == "__main__":
    t01.main()
