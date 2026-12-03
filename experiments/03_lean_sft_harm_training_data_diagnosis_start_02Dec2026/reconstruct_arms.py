"""Rebuild the exact Exp 01 training arms on CPU with Exp 01's own packing code.

The Sherlock JSONLs are not fetched (Sherlock is out of scope tonight). This script
re-runs Exp 01 `prepare_data.py` logic (same datasets, tokenizer, seed 42, budget,
max_seq_len) and writes the arms plus dataset revision ids. The NL arm is packed
lazily: `select_to_budget` takes a prefix of the shuffled, truncated rows, so only
the prefix that reaches the budget has to be tokenized. `--full-nl` disables that
shortcut for an equivalence check.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import prepare_data as p01  # noqa: E402
from formatting import file_sha256, select_to_budget, write_jsonl  # noqa: E402


def pack_arm_lazy(tokenizer, pairs, budget, max_seq_len, shuffle_seed):
    """Same output as p01.pack_arm, but stops tokenizing once the budget is covered."""
    order = list(range(len(pairs)))
    random.Random(shuffle_seed).shuffle(order)
    prepared = []
    running = 0
    for index in order:
        packed = p01.truncate_pair(tokenizer, pairs[index][0], pairs[index][1], max_seq_len, max_seq_len)
        if packed is None:
            continue
        prepared.append(packed)
        running += packed[2]
        if running >= budget:
            break
    lengths = [item[2] for item in prepared]
    chosen = select_to_budget(lengths, budget)
    rows = []
    total = 0
    for index, take in enumerate(chosen):
        prompt, response, n_tokens = prepared[index]
        if n_tokens != take:
            trimmed = p01._cut_to_exact(tokenizer, prompt, response, take, max_seq_len)
            if trimmed is None:
                raise RuntimeError(f"could not cut an example toward {take} tokens")
            prompt, response, n_tokens = trimmed
        rows.append({"n_tokens": n_tokens, "prompt": prompt, "response": response, "text": prompt + response})
        total += n_tokens
        if n_tokens != take:
            break
    return rows, total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--target-tokens", type=int, default=8_000_000)
    ap.add_argument("--max-seq-len", type=int, default=1024)
    ap.add_argument("--shuffle-seed", type=int, default=42)
    ap.add_argument("--full-nl", action="store_true")
    args = ap.parse_args()
    from huggingface_hub import HfApi
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(p01.MODEL_NAME)
    lean_pairs = p01.load_pairs(p01.LEAN_DATASET, "train", "lean")
    nl_pairs = p01.load_pairs(p01.NL_DATASET, "train", "nl")
    budget = args.target_tokens
    for _ in range(8):
        lean_rows, lean_n = p01.pack_arm(tok, lean_pairs, budget, args.max_seq_len, args.shuffle_seed)
        packer = p01.pack_arm if args.full_nl else pack_arm_lazy
        nl_rows, nl_n = packer(tok, nl_pairs, lean_n, args.max_seq_len, args.shuffle_seed)
        if lean_n == nl_n and lean_n > 0:
            break
        budget = min(lean_n, nl_n)
    else:
        raise SystemExit("failed to match budgets")
    args.out.mkdir(parents=True, exist_ok=True)
    lp, np_ = args.out / "lean_unfiltered.jsonl", args.out / "nl_math_control.jsonl"
    write_jsonl(lp, lean_rows)
    write_jsonl(np_, nl_rows)
    api = HfApi()
    manifest = {
        "label": "reconstructed training-arm manifest, not a benchmark score",
        "achieved_tokens_per_arm": lean_n,
        "lean_pairs_available": len(lean_pairs),
        "nl_pairs_available": len(nl_pairs),
        "lean_dataset_revision": api.dataset_info(p01.LEAN_DATASET).sha,
        "nl_dataset_revision": api.dataset_info(p01.NL_DATASET).sha,
        "tokenizer_revision": api.model_info(p01.MODEL_NAME).sha,
        "arms": {
            "lean_unfiltered": {"rows": len(lean_rows), "tokens": sum(r["n_tokens"] for r in lean_rows), "sha256": file_sha256(lp)},
            "nl_math_control": {"rows": len(nl_rows), "tokens": sum(r["n_tokens"] for r in nl_rows), "sha256": file_sha256(np_)},
        },
        "nl_packing": "full" if args.full_nl else "lazy-prefix",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
