"""Build deterministic, exact-token-budget JSONL arms for Exp 05.

Arms:
  - nl_1M: exact 1,000,000-token prefix of Exp 03/04 nl_2M (AI-MO/NuminaMath-CoT)
  - mix_2M: exact 1,000,000-token prefix of Exp 03/04 lean_2M + exact nl_1M,
            deterministically shuffled (seed 42) -> 2,000,000 tokens (50/50 split)
  - lean_clean_2M: exact 2,000,000-token subset of AI4M/leandojo-informalized
            passing deterministic syntax-cleaning (no code fences, no Lean 3
            `begin` blocks, len >= 100 chars, lean_markers_per_kchar < 10.0),
            shuffled with seed 42, zero repetition.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
sys.path.insert(0, str(EXP01))

import prepare_data as p01  # noqa: E402
from formatting import file_sha256, select_to_budget, write_jsonl  # noqa: E402

CODE_FENCE = re.compile(r"```")
LEAN3_BLOCK = re.compile(r"(?m)^\s*begin\s*$")
LEAN_MARKERS = re.compile(r"[⊢↑∀∃→↔∈⊆≤≥≠λ∘]|`")


def is_clean_lean_response(response: str, min_chars: int = 100, max_lpk: float = 10.0) -> bool:
    text = response.strip()
    if len(text) < min_chars:
        return False
    if CODE_FENCE.search(text) or LEAN3_BLOCK.search(text):
        return False
    lpk = 1000.0 * len(LEAN_MARKERS.findall(text)) / len(text)
    return lpk < max_lpk


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def prefix_to_exact_budget(
    tokenizer: Any,
    rows: list[dict[str, Any]],
    budget: int,
    max_seq_len: int = 1024,
) -> tuple[list[dict[str, Any]], int]:
    lengths = [int(r["n_tokens"]) for r in rows]
    chosen = select_to_budget(lengths, budget)
    out: list[dict[str, Any]] = []
    total = 0
    for idx, take in enumerate(chosen):
        row = rows[idx]
        n_tok = int(row["n_tokens"])
        prompt = str(row["prompt"])
        response = str(row["response"])
        if n_tok != take:
            trimmed = p01._cut_to_exact(tokenizer, prompt, response, take, max_seq_len)
            if trimmed is None:
                raise RuntimeError(f"Could not trim row {idx} to exact {take} tokens")
            prompt, response, n_tok = trimmed
        out.append({"n_tokens": n_tok, "prompt": prompt, "response": response, "text": prompt + response})
        total += n_tok
        if n_tok != take:
            break
    if total != budget:
        raise RuntimeError(f"Expected exact budget {budget}, got {total}")
    return out, total


def build_lean_clean_2m(
    tokenizer: Any,
    budget: int = 2_000_000,
    max_seq_len: int = 1024,
    shuffle_seed: int = 42,
) -> tuple[list[dict[str, Any]], int, dict[str, int]]:
    pairs = p01.load_pairs(p01.LEAN_DATASET, "train", "lean")
    clean_pairs = [(p, s) for p, s in pairs if is_clean_lean_response(s)]
    rows, total = p01.pack_arm(tokenizer, clean_pairs, budget, max_seq_len, shuffle_seed)
    if total != budget:
        raise RuntimeError(f"lean_clean_2M achieved {total} != {budget}")
    stats = {"total_lean_pairs": len(pairs), "clean_lean_pairs": len(clean_pairs)}
    return rows, total, stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-2m-dir", type=Path, required=True, help="Directory with Exp 03/04 lean_unfiltered.jsonl & nl_math_control.jsonl")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    ap.add_argument("--shuffle-seed", type=int, default=42)
    ap.add_argument("--skip-clean", action="store_true")
    args = ap.parse_args()

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    lean_2m = read_jsonl(args.data_2m_dir / "lean_unfiltered.jsonl")
    nl_2m = read_jsonl(args.data_2m_dir / "nl_math_control.jsonl")

    nl_1m_rows, nl_1m_tok = prefix_to_exact_budget(tok, nl_2m, 1_000_000)
    lean_1m_rows, lean_1m_tok = prefix_to_exact_budget(tok, lean_2m, 1_000_000)

    mix_rows = list(lean_1m_rows) + list(nl_1m_rows)
    random.Random(args.shuffle_seed).shuffle(mix_rows)
    mix_tok = sum(int(r["n_tokens"]) for r in mix_rows)
    assert mix_tok == 2_000_000, f"mix_2M tokens={mix_tok}"

    args.out_dir.mkdir(parents=True, exist_ok=True)
    nl_1m_path = args.out_dir / "nl_1M.jsonl"
    mix_2m_path = args.out_dir / "mix_2M.jsonl"
    write_jsonl(nl_1m_path, nl_1m_rows)
    write_jsonl(mix_2m_path, mix_rows)

    manifest: dict[str, Any] = {
        "label": "Exp 05 training-arm manifest (not a benchmark score)",
        "shuffle_seed": args.shuffle_seed,
        "source_data_2m": {
            "lean_unfiltered_md5": file_md5(args.data_2m_dir / "lean_unfiltered.jsonl"),
            "nl_math_control_md5": file_md5(args.data_2m_dir / "nl_math_control.jsonl"),
        },
        "arms": {
            "nl_1M": {
                "rows": len(nl_1m_rows),
                "tokens": nl_1m_tok,
                "sha256": file_sha256(nl_1m_path),
                "md5": file_md5(nl_1m_path),
            },
            "mix_2M": {
                "rows": len(mix_rows),
                "lean_rows": len(lean_1m_rows),
                "nl_rows": len(nl_1m_rows),
                "lean_tokens": lean_1m_tok,
                "nl_tokens": nl_1m_tok,
                "tokens": mix_tok,
                "sha256": file_sha256(mix_2m_path),
                "md5": file_md5(mix_2m_path),
            },
        },
    }
    if not args.skip_clean:
        clean_rows, clean_tok, cstats = build_lean_clean_2m(tok, 2_000_000, 1024, args.shuffle_seed)
        clean_path = args.out_dir / "lean_clean_2M.jsonl"
        write_jsonl(clean_path, clean_rows)
        manifest["arms"]["lean_clean_2M"] = {
            "rows": len(clean_rows),
            "tokens": clean_tok,
            "sha256": file_sha256(clean_path),
            "md5": file_md5(clean_path),
            "filter_rule": "no code fence (```), no Lean 3 begin block, len >= 100 chars, lean_markers_per_kchar < 10.0",
            **cstats,
        }
    (args.out_dir / "manifest_exp05.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
