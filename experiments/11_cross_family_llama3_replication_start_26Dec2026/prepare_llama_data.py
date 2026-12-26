"""Build exact 2,000,000-token JSONL arms tokenized with NousResearch/Meta-Llama-3.1-8B."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
EXP03 = Path(__file__).resolve().parent.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026"
sys.path.insert(0, str(EXP01))
sys.path.insert(0, str(EXP03))

import prepare_data as p01  # noqa: E402
import reconstruct_arms as r03  # noqa: E402
from formatting import file_sha256, write_jsonl  # noqa: E402


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="NousResearch/Meta-Llama-3.1-8B")
    ap.add_argument("--target-tokens", type=int, default=2_000_000)
    ap.add_argument("--max-seq-len", type=int, default=1024)
    ap.add_argument("--shuffle-seed", type=int, default=42)
    args = ap.parse_args()

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(args.model)
    lean_pairs = p01.load_pairs(p01.LEAN_DATASET, "train", "lean")
    nl_pairs = p01.load_pairs(p01.NL_DATASET, "train", "nl")

    budget = args.target_tokens
    for _ in range(8):
        lean_rows, lean_n = r03.pack_arm_lazy(tok, lean_pairs, budget, args.max_seq_len, args.shuffle_seed)
        nl_rows, nl_n = r03.pack_arm_lazy(tok, nl_pairs, lean_n, args.max_seq_len, args.shuffle_seed)
        if lean_n == nl_n and lean_n > 0:
            break
        budget = min(lean_n, nl_n)
    else:
        raise SystemExit("failed to match Llama-3.1 2M budgets")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    lp = args.out_dir / "lean_unfiltered.jsonl"
    np_ = args.out_dir / "nl_math_control.jsonl"
    write_jsonl(lp, lean_rows)
    write_jsonl(np_, nl_rows)

    nl_steps = max(1, math.ceil(len(nl_rows) / 32))
    lean_full_steps = max(1, math.ceil(len(lean_rows) / 32))
    manifest = {
        "label": "Exp 11 Meta-Llama-3.1-8B 2M training-arm manifest (not a benchmark score)",
        "model": args.model,
        "achieved_tokens_per_arm": lean_n,
        "max_seq_len": args.max_seq_len,
        "shuffle_seed": args.shuffle_seed,
        "matched_global_step": nl_steps,
        "arms": {
            "lean_unfiltered": {
                "rows": len(lean_rows),
                "tokens": sum(r["n_tokens"] for r in lean_rows),
                "full_epoch_steps": lean_full_steps,
                "capped_steps": nl_steps,
                "sha256": file_sha256(lp),
                "md5": file_md5(lp),
            },
            "nl_math_control": {
                "rows": len(nl_rows),
                "tokens": sum(r["n_tokens"] for r in nl_rows),
                "full_epoch_steps": nl_steps,
                "sha256": file_sha256(np_),
                "md5": file_md5(np_),
            },
        },
    }
    (args.out_dir / "data_manifest_llama3.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
