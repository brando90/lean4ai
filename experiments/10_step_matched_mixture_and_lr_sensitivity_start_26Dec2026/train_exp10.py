"""LoRA SFT wrapper for Exp 10 & Exp 12 (extends Exp 01 train_sft.py with new arm names).

Note: When --max-steps is set > 1 epoch (e.g. nl_1M_170steps or Exp 12 60 steps),
HuggingFace Trainer automatically cycles across epochs until global_step == max_steps.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import train_sft as t01  # noqa: E402

ARMS = [
    "mix_63steps",
    "nl_1M_170steps",
    "lean_2M_lr5e6",
    "nl_2M_lr5e6",
    "wave2_filtered_nlprompt",
    "wave2_filtered_idprompt",
    "leandojo_unfiltered_54k",
    "nl_math_54k",
    "nl_1M",
    "mix_2M",
    "lean_clean_2M",
    "lean_unfiltered",
    "nl_math_control",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-jsonl", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--arm", required=True, choices=ARMS)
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
