"""Exp 03: CPU diagnosis of the exact Exp 01 training targets.

Inputs: arms rebuilt by reconstruct_arms.py. Outputs: results/data_diagnostics.json and
results/judge_sample_{arm}.jsonl (fixed-seed sample for frontier judging).
Every number here describes training data, not a benchmark score.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import random
import re
from pathlib import Path

import numpy as np

from features import features

SAMPLE_SEED = 20261202
ARMS = ("lean_unfiltered", "nl_math_control")


def wilson(k: int, n: int, z: float = 1.959964) -> list[float]:
    if n == 0:
        return [float("nan"), float("nan")]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]


def quant(xs, qs=(0.1, 0.5, 0.9)):
    a = np.asarray(xs, dtype=float)
    return {f"p{int(q*100)}": float(np.quantile(a, q)) for q in qs} | {"mean": float(a.mean()), "max": float(a.max())}


def norm_text(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def problem_of(prompt: str) -> str:
    return prompt.removeprefix("Problem:\n").removesuffix("\n\nSolution:\n").strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("results"))
    ap.add_argument("--sample-n", type=int, default=200)
    args = ap.parse_args()
    from datasets import load_dataset
    from sklearn.feature_extraction.text import TfidfVectorizer

    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-4B-Base")
    args.out.mkdir(parents=True, exist_ok=True)
    rows = {a: [json.loads(l) for l in open(args.arms_dir / f"{a}.jsonl", encoding="utf-8")] for a in ARMS}
    out: dict = {"label": "training-data diagnostics, not a benchmark score", "arms": {}}

    lean_ds = load_dataset("AI4M/leandojo-informalized", split="train")
    lean_meta = {}
    for r in lean_ds:
        lean_meta.setdefault(r["full_name"], r)
    nl_ds = load_dataset("AI-MO/NuminaMath-CoT", split="train")
    nl_src = {}
    for p, s in zip(nl_ds["problem"], nl_ds["source"]):
        nl_src.setdefault(p.strip(), s)

    for arm in ARMS:
        feats = [features(r["prompt"], r["response"], int(r["n_tokens"])) for r in rows[arm]]
        n = len(feats)
        summ = {"rows": n, "tokens": int(sum(r["n_tokens"] for r in rows[arm]))}
        for key in ("has_boxed", "has_hash_answer", "has_answer_phrase", "has_explicit_answer_marker",
                    "last_line_has_digit", "qed_phrase", "has_code_fence", "lean3_begin_block", "has_4space_indented_line", "prompt_is_lean_name_only", "hit_max_seq_len"):
            k = int(sum(f[key] for f in feats))
            summ[key] = {"k": k, "share": round(k / n, 4), "wilson95": wilson(k, n)}
        for key in ("n_tokens", "resp_chars", "digit_frac", "lean_markers_per_kchar"):
            summ[key] = quant([f[key] for f in feats])
        prompt_tok = [len(tok.encode(r["prompt"], add_special_tokens=False)) for r in rows[arm]]
        summ["prompt_tokens_total"] = int(sum(prompt_tok))
        summ["supervised_tokens_total"] = int(summ["tokens"] - sum(prompt_tok))
        summ["optimizer_steps_at_micro2_accum16"] = math.ceil(n / 32)
        summ["prompt_chars"] = quant([len(problem_of(r["prompt"])) for r in rows[arm]])
        if arm == "lean_unfiltered":
            areas = collections.Counter()
            for r in rows[arm]:
                name = problem_of(r["prompt"]).removeprefix("Theorem:").strip()
                fp = lean_meta.get(name, {}).get("file_path", "UNMAPPED")
                parts = fp.split("/")
                areas["/".join(parts[:2]) if len(parts) > 2 else fp] += 1
            summ["mathlib_area_top15"] = [[k, v, round(v / n, 4)] for k, v in areas.most_common(15)]
        else:
            srcs = collections.Counter(nl_src.get(problem_of(r["prompt"]), "UNMAPPED") for r in rows[arm])
            summ["numina_source"] = [[k, v, round(v / n, 4)] for k, v in srcs.most_common()]
        out["arms"][arm] = summ

    math500 = [r["problem"] for r in load_dataset("HuggingFaceH4/MATH-500", split="test")]
    gsm = [r["question"] for r in load_dataset("openai/gsm8k", "main", split="test")]
    bench = {"math500": math500, "gsm8k": gsm}
    train_text = {a: [problem_of(r["prompt"]) + "\n" + r["response"] for r in rows[a]] for a in ARMS}
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=400_000, sublinear_tf=True)
    vec.fit(train_text["lean_unfiltered"] + train_text["nl_math_control"] + math500 + gsm)
    T = {a: vec.transform(train_text[a]) for a in ARMS}
    overlap = {}
    for b, probs in bench.items():
        B = vec.transform(probs)
        nb = {norm_text(p) for p in probs}
        for a in ARMS:
            sims = (B @ T[a].T).max(axis=1).toarray().ravel()
            exact = sum(1 for r in rows[a] if norm_text(problem_of(r["prompt"])) in nb)
            overlap[f"{b}__{a}"] = {
                "mean_max_cosine": round(float(sims.mean()), 4),
                "median_max_cosine": round(float(np.median(sims)), 4),
                "share_max_cosine_ge_0.5": round(float((sims >= 0.5).mean()), 4),
                "share_max_cosine_ge_0.8": round(float((sims >= 0.8).mean()), 4),
                "n_ge_0.8": int((sims >= 0.8).sum()),
                "train_rows_with_exact_benchmark_problem": exact,
            }
    out["benchmark_overlap_tfidf"] = overlap
    out["overlap_method"] = ("TF-IDF word 1-2 grams (sublinear tf, min_df=2), fit on both arms + both benchmarks; "
                             "per benchmark problem, max cosine over all training rows (problem + solution). "
                             "Exact = normalized problem string equality.")

    rng = random.Random(SAMPLE_SEED)
    for a in ARMS:
        idx = sorted(rng.sample(range(len(rows[a])), args.sample_n))
        with open(args.out / f"judge_sample_{a}.jsonl", "w", encoding="utf-8") as h:
            for i in idx:
                r = rows[a][i]
                item = {"id": f"{a[:4]}-{i}", "arm": a, "row_index": i, "n_tokens": r["n_tokens"],
                        "problem": problem_of(r["prompt"]), "solution": r["response"]}
                if a == "lean_unfiltered":
                    name = item["problem"].removeprefix("Theorem:").strip()
                    meta = lean_meta.get(name, {})
                    item["file_path"] = meta.get("file_path", "")
                    tt = meta.get("traced_tactics", "")
                    item["lean_traced_tactics"] = (tt if isinstance(tt, str) else str(tt))[:2500]
                h.write(json.dumps(item, ensure_ascii=False) + "\n")
    out["judge_sample"] = {"seed": SAMPLE_SEED, "n_per_arm": args.sample_n}
    (args.out / "data_diagnostics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
