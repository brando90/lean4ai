"""Build deterministic, unconfounded JSONLs for Exp 13A (all 167 survivors matched on exact 30,215 response tokens)
and Exp 13B (exact 372,643-token NL-only prefix matching mix_63steps NL dosage).
"""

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

import prepare_exp05_data as p05  # noqa: E402
from formatting import file_sha256, write_jsonl  # noqa: E402

NL_373K_BUDGET = 372_643  # Exact 2016/5410 * 1,000,000 NL tokens consumed by Exp 10 mix_63steps


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_all167_arm(tok: Any, pairs: list[tuple[str, str]], max_seq_len: int = 1024) -> tuple[list[dict[str, Any]], int, int]:
    rows: list[dict[str, Any]] = []
    tot_tok = 0
    resp_tok = 0
    for idx, (prob, sol) in enumerate(pairs):
        prompt = f"Problem:\n{prob}\n\nSolution:\n"
        response = f"{sol}\n"
        n_p = len(tok.encode(prompt, add_special_tokens=False))
        n_r = len(tok.encode(response, add_special_tokens=False))
        n_tot = n_p + n_r
        if n_tot + 1 > max_seq_len:
            raise RuntimeError(f"Row {idx} exceeds max_seq_len={max_seq_len} (n_tot+1={n_tot + 1})")
        rows.append(
            {
                "n_tokens": n_tot,
                "n_prompt_tokens": n_p,
                "n_response_tokens": n_r,
                "prompt": prompt,
                "response": response,
                "text": prompt + response,
            }
        )
        tot_tok += n_tot
        resp_tok += n_r
    return rows, tot_tok, resp_tok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--survivors-jsonl", type=Path, required=True)
    ap.add_argument("--nl-1m-jsonl", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    args = ap.parse_args()

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True)
    survs = [json.loads(l) for l in args.survivors_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]

    nl_pairs = [(str(r["theorem_in_words_v2"]).strip(), str(r["faithful_informal_proof"]).strip()) for r in survs]
    id_pairs = [(f"Theorem: {str(r['mathlib_decl']).strip()}", str(r["faithful_informal_proof"]).strip()) for r in survs]

    rows_nl, tot_nl, resp_nl = build_all167_arm(tok, nl_pairs)
    rows_id, tot_id, resp_id = build_all167_arm(tok, id_pairs)
    assert len(rows_nl) == len(rows_id) == 167, f"Expected 167 rows, got {len(rows_nl)}, {len(rows_id)}"
    assert resp_nl == resp_id, f"Response token mismatch: {resp_nl} vs {resp_id}"
    assert [r["response"] for r in rows_nl] == [r["response"] for r in rows_id], "Responses must be byte-identical!"

    nl_1m = p05.read_jsonl(args.nl_1m_jsonl)
    rows_373k, tot_373k = p05.prefix_to_exact_budget(tok, nl_1m, NL_373K_BUDGET)
    resp_373k = sum(len(tok.encode(r["response"], add_special_tokens=False)) for r in rows_373k)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {
        "label": "Exp 13 unconfounded Wave 2 (all 167 exact response match) + Exp 10 nl_373k manifest (not a benchmark score)",
        "arms": {},
    }
    for name, rows, tot, resp in (
        ("wave2_all167_nlprompt", rows_nl, tot_nl, resp_nl),
        ("wave2_all167_idprompt", rows_id, tot_id, resp_id),
        ("nl_373k_1epoch", rows_373k, tot_373k, resp_373k),
    ):
        p = args.out_dir / f"{name}.jsonl"
        write_jsonl(p, rows)
        manifest["arms"][name] = {
            "rows": len(rows),
            "total_tokens": tot,
            "response_tokens": resp,
            "sha256": file_sha256(p),
            "md5": file_md5(p),
        }
    (args.out_dir / "manifest_exp13.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
