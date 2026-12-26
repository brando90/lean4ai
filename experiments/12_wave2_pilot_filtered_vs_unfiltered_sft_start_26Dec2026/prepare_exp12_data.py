"""Build exact token-matched JSONLs for Exp 12 Wave 2 mini-scale 4-arm factorial."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

EXP01 = Path(__file__).resolve().parent.parent / "01_controlled_informalized_lean_sft_qwen3_start_29Nov2026"
EXP05 = Path(__file__).resolve().parent.parent / "05_stage2_mixture_clean_and_mmlu_start_25Dec2026"
sys.path.insert(0, str(EXP01))
sys.path.insert(0, str(EXP05))

import prepare_data as p01  # noqa: E402
import prepare_exp05_data as p05  # noqa: E402
from formatting import file_sha256, render_pair, write_jsonl  # noqa: E402


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_exact_pairs(tok: Any, pairs: list[tuple[str, str]], max_seq_len: int = 1024) -> tuple[list[dict[str, Any]], int]:
    rows = []
    tot = 0
    for prob, sol in pairs:
        packed = p01.truncate_pair(tok, prob, sol, max_seq_len, max_seq_len)
        if packed is None:
            continue
        prompt, response, n_tok = packed
        rows.append({"n_tokens": n_tok, "prompt": prompt, "response": response, "text": prompt + response})
        tot += n_tok
    return rows, tot


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--survivors-jsonl", type=Path, required=True)
    ap.add_argument("--data-2m-dir", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    args = ap.parse_args()

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    survs = [json.loads(l) for l in args.survivors_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]

    nl_prompt_pairs = [(str(r["theorem_in_words_v2"]).strip(), str(r["faithful_informal_proof"]).strip()) for r in survs]
    id_prompt_pairs = [(f"Theorem: {str(r['mathlib_decl']).strip()}", str(r["faithful_informal_proof"]).strip()) for r in survs]

    nl_p_rows, nl_p_tok = pack_exact_pairs(tok, nl_prompt_pairs)
    id_p_rows, id_p_tok = pack_exact_pairs(tok, id_prompt_pairs)

    # Shared exact token budget = min(nl_p_tok, id_p_tok) so all 4 arms match to the exact token!
    budget = min(nl_p_tok, id_p_tok)
    arm_nl_p, t1 = p05.prefix_to_exact_budget(tok, nl_p_rows, budget)
    arm_id_p, t2 = p05.prefix_to_exact_budget(tok, id_p_rows, budget)

    lean_2m = p05.read_jsonl(args.data_2m_dir / "lean_unfiltered.jsonl")
    nl_2m = p05.read_jsonl(args.data_2m_dir / "nl_math_control.jsonl")
    arm_ld, t3 = p05.prefix_to_exact_budget(tok, lean_2m, budget)
    arm_nl, t4 = p05.prefix_to_exact_budget(tok, nl_2m, budget)
    assert t1 == t2 == t3 == t4 == budget

    args.out_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {
        "label": "Exp 12 Wave 2 mini-scale 4-arm factorial manifest (not a benchmark score)",
        "shared_token_budget": budget,
        "arms": {},
    }
    for name, rows in (
        ("wave2_filtered_nlprompt", arm_nl_p),
        ("wave2_filtered_idprompt", arm_id_p),
        ("leandojo_unfiltered_54k", arm_ld),
        ("nl_math_54k", arm_nl),
    ):
        p = args.out_dir / f"{name}.jsonl"
        write_jsonl(p, rows)
        manifest["arms"][name] = {
            "rows": len(rows),
            "tokens": sum(r["n_tokens"] for r in rows),
            "sha256": file_sha256(p),
            "md5": file_md5(p),
        }
    (args.out_dir / "manifest_exp12.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
