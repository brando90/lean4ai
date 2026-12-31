"""Exact attribution on the original denominator, paired by question within each seed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E16 = next(HERE.parent.glob("16_*"))
sys.path.insert(0, str(E16))
from pack import OLD, SEEDS, TASKS, grade, read_rows

CODES = "10?"  # correct, extracted wrong, unextracted


def paired(a: np.ndarray, b: np.ndarray, rng: np.random.Generator) -> dict:
    if a.shape != b.shape or a.ndim != 2 or a.shape[0] != 3:
        raise ValueError("Three paired seeds required")
    if not all(np.isin(arr, list(CODES)).all() for arr in (a, b)):
        raise ValueError("Unknown grade")
    n = a.shape[1]
    tables = np.array([[[((left == x) & (right == y)).sum() for y in CODES] for x in CODES]
                       for left, right in zip(a, b, strict=True)])
    assert np.all(tables.sum(axis=(1, 2)) == n)
    gap = (a == "1").astype(int) - (b == "1").astype(int)
    common = (a != "?") & (b != "?")
    part = (gap * common).sum(axis=1)
    missing = (gap * ~common).sum(axis=1)
    assert np.array_equal(part, tables[:, 0, 1] - tables[:, 1, 0])
    assert np.array_equal(missing, tables[:, 0, 2] - tables[:, 2, 0])
    assert np.array_equal(part + missing, gap.sum(axis=1))
    bins = np.bincount((gap * common).sum(axis=0) + 3, minlength=7)
    draws = rng.multinomial(n, bins / n, size=100_000) @ np.arange(-3, 4)
    ci = np.quantile(draws * (100 / (3 * n)), [.025, .975, .00625, .99375], method="linear")
    signed = 1 if min(part) > 0 and ci[2] > 0 else -1 if max(part) < 0 and ci[3] < 0 else 0
    return dict(n=n, tables=tables.tolist(), both_n=common.sum(axis=1).tolist(),
                both_net=part.tolist(), missing_net=missing.tolist(),
                both_pp=round(float(100 * part.mean() / n), 6),
                missing_pp=round(float(100 * missing.mean() / n), 6),
                total_pp=round(float(100 * gap.mean()), 6),
                bins=bins.tolist(), ci95=ci[:2].round(6).tolist(),
                adjusted=ci[2:].round(6).tolist(), supported_direction=signed)


def replay() -> dict:
    historical = json.loads((E16 / "results/historical.json").read_text())
    scores = json.loads(next(HERE.parent.glob("14_*/results/scores.json")).read_text())
    rng = np.random.Generator(np.random.PCG64(171230))
    result = {}
    for group, arms in (("unfiltered", ("lean_2M", "nl_2M")), ("schedule", ("S", "L"))):
        for task, (name, n) in TASKS.items():
            file = f"preds_{task}.jsonl"
            base = next(HERE.parent.glob(f"03_*/results/followup/base/seed_42/eval_boxed_instruction/{file}"))
            labels = {k: v["gold"] for k, v in read_rows(base, n).items()}
            assert historical[task]["id_sha256"] == scores[task]["id_sha256"]
            matrices = []
            for arm in arms:
                rows = []
                for j, seed in enumerate(SEEDS):
                    if group == "schedule":
                        codes = historical[task]["cells"][arm + str(seed)]["codes"]
                        alias = OLD[arm][1]
                    else:
                        folder = "03_*/results/followup" if seed == 42 else "04_*/results/runs"
                        path = next(HERE.parent.glob(f"{folder}/{arm}/seed_{seed}/eval_boxed_instruction/{file}"))
                        codes = grade(path, labels, name)["codes"]
                        alias = arm
                    assert len(codes) == n and codes.replace("?", "0") == scores[task]["scores"][alias][j]
                    rows.append(list(codes))
                matrices.append(np.array(rows))
            result[f"{group}/{task}"] = paired(*matrices, rng)
    return result


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
