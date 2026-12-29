"""Part 14C: Deterministic benchmark-overlap / decontamination audit (M6).
Checks exact normalized string match, 13-gram word overlap, and 8-gram word overlap between
training corpora (nl_2M, nl_1M, nl_373k_1epoch, lean_2M, wave2_all167_nlprompt) and test
benchmarks (MATH-500 n=500, GSM8K n=1,319), then outputs exact clean-subset item IDs.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any


def norm_words(text: str) -> list[str]:
    s = text.lower()
    s = re.sub(r"^problem:\s*", "", s)
    s = re.sub(r"\s*solution:\s*$", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s.split()


def ngrams(words: list[str], n: int) -> set[tuple[str, ...]]:
    if len(words) < n:
        return set()
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def load_corpus_index(path: Path) -> tuple[int, set[str], set[tuple[str, ...]], set[tuple[str, ...]]]:
    exact: set[str] = set()
    g13: set[tuple[str, ...]] = set()
    g8: set[tuple[str, ...]] = set()
    n_rows = 0
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            n_rows += 1
            r = json.loads(line)
            w = norm_words(str(r.get("prompt", "")))
            if w:
                exact.add(" ".join(w))
                g13.update(ngrams(w, 13))
                g8.update(ngrams(w, 8))
    return n_rows, exact, g13, g8


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hf-datasets-cache", type=Path, required=True)
    ap.add_argument("--nl-2m", type=Path, required=True)
    ap.add_argument("--nl-1m", type=Path, required=True)
    ap.add_argument("--nl-373k", type=Path, required=True)
    ap.add_argument("--lean-2m", type=Path, required=True)
    ap.add_argument("--wave2-167", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    os.environ["HF_DATASETS_CACHE"] = str(args.hf_datasets_cache)
    os.environ["HF_HUB_OFFLINE"] = "1"
    from datasets import load_dataset

    math500 = load_dataset("HuggingFaceH4/MATH-500", split="test")
    gsm8k = load_dataset("openai/gsm8k", "main", split="test")

    benches = {
        "math500": [(str(r["unique_id"]), str(r["problem"])) for r in math500],
        "gsm8k": [(str(i), str(r["question"])) for i, r in enumerate(gsm8k)],
    }

    corpora = {
        "nl_2M": args.nl_2m,
        "nl_1M": args.nl_1m,
        "nl_373k_1epoch": args.nl_373k,
        "lean_2M": args.lean_2m,
        "wave2_all167_nlprompt": args.wave2_167,
    }

    out: dict[str, Any] = {
        "label": "deterministic benchmark-overlap / decontamination audit (not a benchmark score)",
        "benchmarks": {k: len(v) for k, v in benches.items()},
        "corpora": {},
    }

    for cname, cpath in corpora.items():
        n_rows, exact, g13, g8 = load_corpus_index(cpath)
        c_res: dict[str, Any] = {"rows": n_rows, "overlaps": {}}
        for bname, items in benches.items():
            hit_exact, hit_13, hit_8 = [], [], []
            for item_id, prob in items:
                w = norm_words(prob)
                if " ".join(w) in exact:
                    hit_exact.append(item_id)
                if ngrams(w, 13) & g13:
                    hit_13.append(item_id)
                if ngrams(w, 8) & g8:
                    hit_8.append(item_id)
            c_res["overlaps"][bname] = {
                "n_bench": len(items),
                "exact_count": len(hit_exact),
                "exact_rate": round(len(hit_exact) / len(items), 4),
                "ngram13_count": len(hit_13),
                "ngram13_rate": round(len(hit_13) / len(items), 4),
                "ngram8_count": len(hit_8),
                "ngram8_rate": round(len(hit_8) / len(items), 4),
                "exact_ids": hit_exact,
                "ngram13_ids": hit_13,
                "ngram8_ids": hit_8,
            }
        out["corpora"][cname] = c_res

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for cname, c_res in out["corpora"].items():
        m = c_res["overlaps"]["math500"]
        g = c_res["overlaps"]["gsm8k"]
        print(
            f"{cname:24s} ({c_res['rows']:5d} rows) | "
            f"MATH-500 exact={m['exact_count']:3d} 13g={m['ngram13_count']:3d} 8g={m['ngram8_count']:3d} | "
            f"GSM8K exact={g['exact_count']:3d} 13g={g['ngram13_count']:3d} 8g={g['ngram8_count']:3d}"
        )


if __name__ == "__main__":
    main()
