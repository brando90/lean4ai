"""Build deterministic JSONLs for Exp 14:
1. mix_63steps_neutral_filler.jsonl: exact 770 nl_373k_1epoch rows + 1,246 length-matched neutral
   non-math Wikipedia prose rows (from offline cached hotpot_qa fullwiki, CC BY-SA 4.0) = 2,016 rows
   (exact 63 steps = 1.0 epoch, exact cosine LR horizon 63, matched response-token length to 1,246 Lean rows).
2. nl_373k_63steps.jsonl: byte-identical copy of nl_373k_1epoch.jsonl (770 rows, trained for 63 steps).
3. wave2_all167_nlprompt_2ep.jsonl: byte-identical copy of wave2_all167_nlprompt.jsonl (167 rows, trained for 11 steps).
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

from formatting import file_sha256, write_jsonl  # noqa: E402

MATH_BAN_RE = re.compile(
    r"(\b(?:math(?:ematics|ematical)?|theorem|lemma|corollary|algebra(?:ic)?|calculus|geometry|geometric|"
    r"equation|polynomial|integral|derivative|number theory|trigonometry|combinatorics|probability|"
    r"matrix|matrices|vector space|topology|arithmetic|differential|proof|axiom|conjecture|primes?)\b|"
    r"\\boxed|\\frac|\$)",
    re.IGNORECASE,
)


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def build_neutral_filler_rows(
    tok: Any,
    lean_target_rows: list[dict[str, Any]],
    hotpot_cache: Path,
    max_seq_len: int = 1024,
) -> list[dict[str, Any]]:
    import os

    os.environ["HF_DATASETS_CACHE"] = str(hotpot_cache)
    os.environ["HF_HUB_OFFLINE"] = "1"
    from datasets import load_dataset

    ds = load_dataset("hotpot_qa", "fullwiki", split="train")

    # Collect clean non-math Wikipedia multi-paragraph documents (deduplicated by primary title)
    pool: list[tuple[str, str, list[int]]] = []
    seen_titles: set[str] = set()
    needed = len(lean_target_rows)
    target_resp_lens = [len(tok.encode(str(r["response"]), add_special_tokens=False)) for r in lean_target_rows]
    max_target_r = max(target_resp_lens)

    for ex in ds:
        titles = ex["context"]["title"]
        sents_list = ex["context"]["sentences"]
        clean_chunks: list[tuple[str, str]] = []
        for t, sents in zip(titles, sents_list):
            t_s = str(t).strip()
            body = " ".join(str(s).strip() for s in sents if str(s).strip()).strip()
            if not t_s or not body:
                continue
            if MATH_BAN_RE.search(t_s) or MATH_BAN_RE.search(body):
                continue
            clean_chunks.append((t_s, body))
        if not clean_chunks:
            continue
        primary_title = clean_chunks[0][0]
        if primary_title.lower() in seen_titles:
            continue
        combined = " ".join(body for _, body in clean_chunks)
        resp_ids = tok.encode(combined, add_special_tokens=False)
        if len(resp_ids) < 64:
            continue
        seen_titles.add(primary_title.lower())
        pool.append((primary_title, combined, resp_ids))
        if len(pool) >= needed * 4 and sum(1 for _, _, ids in pool if len(ids) >= max_target_r) >= needed:
            break

    # Sort both target lengths and candidate pool descending so every target gets a doc >= target_r
    order_targets = sorted(range(needed), key=lambda i: target_resp_lens[i], reverse=True)
    pool_sorted = sorted(pool, key=lambda x: len(x[2]), reverse=True)
    if len(pool_sorted) < needed:
        raise RuntimeError(f"Insufficient clean neutral docs: {len(pool_sorted)} < {needed}")

    filler_rows: list[dict[str, Any]] = [{} for _ in range(needed)]
    for rank, orig_idx in enumerate(order_targets):
        title, _combined, full_ids = pool_sorted[rank]
        target_r = target_resp_lens[orig_idx]
        prompt = f"Problem:\nTopic: {title}\n\nSolution:\n"
        p_ids = tok.encode(prompt, add_special_tokens=False)
        max_r_allowed = max_seq_len - len(p_ids) - 2
        clip_r = min(target_r, max_r_allowed, len(full_ids))
        # Slice to clip_r tokens and ensure clean trailing newline
        clipped_text = tok.decode(full_ids[:clip_r], skip_special_tokens=True).strip()
        response = f"{clipped_text}\n"
        r_ids = tok.encode(response, add_special_tokens=False)
        # If re-tokenization drifted over max_seq_len, trim safely
        while len(p_ids) + len(r_ids) + 1 > max_seq_len and clip_r > 16:
            clip_r -= 4
            clipped_text = tok.decode(full_ids[:clip_r], skip_special_tokens=True).strip()
            response = f"{clipped_text}\n"
            r_ids = tok.encode(response, add_special_tokens=False)
        n_tot = len(p_ids) + len(r_ids)
        filler_rows[orig_idx] = {
            "source": "hotpot_qa_wiki_neutral_filler",
            "n_tokens": n_tot,
            "n_prompt_tokens": len(p_ids),
            "n_response_tokens": len(r_ids),
            "prompt": prompt,
            "response": response,
            "text": prompt + response,
        }
    return filler_rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nl-373k-jsonl", type=Path, required=True)
    ap.add_argument("--mix-2m-jsonl", type=Path, required=True)
    ap.add_argument("--wave2-all167-jsonl", type=Path, required=True)
    ap.add_argument("--hotpot-cache", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-4B-Base")
    ap.add_argument("--shuffle-seed", type=int, default=20261229)
    args = ap.parse_args()

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(args.model, local_files_only=True)

    nl_373k = read_jsonl(args.nl_373k_jsonl)
    mix_2m = read_jsonl(args.mix_2m_jsonl)
    wave2_167 = read_jsonl(args.wave2_all167_jsonl)

    n_nl = len(nl_373k)
    n_filler = 63 * 32 - n_nl  # Exact 2,016 rows = 63 steps (1.0 epoch)
    assert n_nl == 770 and n_filler == 1246, f"Expected 770 + 1246 = 2016, got {n_nl} + {n_filler}"

    lean_rows = [r for r in mix_2m if str(r["prompt"]).startswith("Problem:\nTheorem:")][:n_filler]
    assert len(lean_rows) == n_filler

    lean_resp_tot = sum(len(tok.encode(str(r["response"]), add_special_tokens=False)) for r in lean_rows)
    lean_all_tot = sum(int(r["n_tokens"]) for r in lean_rows)

    filler_rows = build_neutral_filler_rows(tok, lean_rows, args.hotpot_cache)
    filler_resp_tot = sum(int(r["n_response_tokens"]) for r in filler_rows)
    filler_all_tot = sum(int(r["n_tokens"]) for r in filler_rows)

    # Tag NL rows without mutating text/prompt/response
    nl_tagged = [dict(r, source="nl_373k_1epoch") for r in nl_373k]
    combined = nl_tagged + filler_rows
    rng = random.Random(args.shuffle_seed)
    rng.shuffle(combined)
    assert len(combined) == 2016

    args.out_dir.mkdir(parents=True, exist_ok=True)
    p_mix = args.out_dir / "mix_63steps_neutral_filler.jsonl"
    p_nl63 = args.out_dir / "nl_373k_63steps.jsonl"
    p_w2 = args.out_dir / "wave2_all167_nlprompt_2ep.jsonl"

    write_jsonl(p_mix, combined)
    p_nl63.write_bytes(args.nl_373k_jsonl.read_bytes())
    p_w2.write_bytes(args.wave2_all167_jsonl.read_bytes())

    def arm_stats(path: Path, rows: list[dict[str, Any]]) -> dict[str, Any]:
        tot = sum(len(tok.encode(str(r["prompt"]) + str(r["response"]), add_special_tokens=False)) for r in rows)
        resp = sum(len(tok.encode(str(r["response"]), add_special_tokens=False)) for r in rows)
        return {
            "rows": len(rows),
            "total_tokens": tot,
            "response_tokens": resp,
            "sha256": file_sha256(path),
            "md5": file_md5(path),
        }

    manifest: dict[str, Any] = {
        "label": "Exp 14 neutral-filler step-matched control + 63-step NL control + 2-epoch Wave 2 manifest (not a benchmark score)",
        "shuffle_seed": args.shuffle_seed,
        "neutral_filler_match_audit": {
            "nl_rows": n_nl,
            "filler_rows": n_filler,
            "lean_1246_total_tokens": lean_all_tot,
            "lean_1246_response_tokens": lean_resp_tot,
            "filler_1246_total_tokens": filler_all_tot,
            "filler_1246_response_tokens": filler_resp_tot,
            "response_token_ratio_filler_to_lean": round(filler_resp_tot / lean_resp_tot, 4),
            "total_token_ratio_filler_to_lean": round(filler_all_tot / lean_all_tot, 4),
        },
        "arms": {
            "mix_63steps_neutral_filler": arm_stats(p_mix, combined),
            "nl_373k_63steps": arm_stats(p_nl63, nl_373k),
            "wave2_all167_nlprompt_2ep": arm_stats(p_w2, wave2_167),
        },
    }
    (args.out_dir / "manifest_exp14.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
