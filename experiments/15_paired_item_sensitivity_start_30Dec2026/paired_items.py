"""Exploratory paired question bootstrap, fixed fitted models (see PREREG.md)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "14_neutral_filler_low_epoch_and_decontam_start_29Dec2026" / "results" / "scores.json"
PAIRS = (("mix_63steps", "mix_63steps_neutral_filler"),
         ("wave2_all167_nlprompt_2ep", "wave2_all167_nlprompt"))


def seed_sum(bits: list[str], n: int) -> np.ndarray:
    if len(bits) not in (1, 3) or any(len(s) != n or set(s) - set("01") for s in bits):
        raise ValueError("Expected complete binary score vectors")
    return np.array([list(s) for s in bits], dtype=int).sum(axis=0) * (3 // len(bits))


def estimate(diff: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    n = len(diff)
    counts = np.bincount(diff + 3, minlength=7)
    draws = rng.multinomial(n, counts / n, size=100_000) @ np.arange(-3, 4)
    tail = .05 / 12
    bounds = np.quantile(draws * (100 / (3 * n)), [.025, .975, tail, 1 - tail], method="linear")
    return {"n": n, "counts_minus3_to_3": counts.tolist(), "delta_pp": round(float(diff.mean() * 100 / 3), 4),
            "ci95": bounds[:2].round(4).tolist(), "bonferroni": bounds[2:].round(4).tolist()}


def analyze(data: dict[str, Any]) -> dict[str, Any]:
    rng = np.random.Generator(np.random.PCG64(20261230))
    out = {}
    for sample, n, pairs in (("screened", 500, (("lean_2M", "nl_2M"), ("lean_2M", "base"))),
                             ("math500", 500, PAIRS), ("gsm8k", 1319, PAIRS)):
        record = data["gsm8k" if sample == "gsm8k" else "math500"]
        for a, b in pairs:
            x, y = record["scores"][a], record["scores"][b]
            assert len(x) == 3 and len(y) == (1 if b == "base" else 3)
            diff = seed_sum(x, n) - seed_sum(y, n)
            if sample == "screened":
                diff = np.delete(diff, record["excluded"]["8"])
                assert len(diff) == 435
            out[f"{sample}/{a}_minus_{b}"] = estimate(diff, rng)
    return out


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(INPUT.read_text())), indent=2))
