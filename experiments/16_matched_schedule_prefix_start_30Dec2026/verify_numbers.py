"""Replay Experiment 16 from aligned scores. No training or model dependencies."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from train import SEEDS, rate, REV, MODEL

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def vectors(cells: dict, arm: str, n: int) -> np.ndarray:
    rows = [cells[f"{arm}{s}"]["codes"] for s in SEEDS]
    if any(len(row) != n or set(row) - set("01?") for row in rows):
        raise ValueError("Invalid score vector")
    return np.array([list(row) for row in rows])


def contrast(a: np.ndarray, b: np.ndarray, rng: np.random.Generator | None = None) -> dict:
    assert a.shape == b.shape and len(a) == 3
    n = a.shape[1]
    diff = (a == "1").astype(int) - (b == "1").astype(int)
    delta = diff.sum(axis=1)
    bounds = np.column_stack((delta - (b == "?").sum(axis=1), delta + (a == "?").sum(axis=1)))
    direction = 1 if min(bounds[:, 0]) > 0 else -1 if max(bounds[:, 1]) < 0 else 0
    d = delta * (100 / n)
    out = dict(delta_pp=round(float(d.mean()), 6), seed_pp=d.round(6).tolist(),
               bounds_pp=(bounds * (100 / n)).round(6).tolist(),
               mean_bounds_pp=(bounds.mean(axis=0) * (100 / n)).round(6).tolist(),
               robust_to_missing=direction)
    if rng is not None:
        counts = np.bincount(diff.sum(axis=0) + 3, minlength=7)
        draws = rng.multinomial(n, counts / n, 100_000) @ np.arange(-3, 4)
        ci = np.quantile(draws * (100 / (3 * n)), [.025, .975, .00625, .99375], method="linear")
        support = 1 if ci[2] > 0 and min(delta) > 0 else -1 if ci[3] < 0 and max(delta) < 0 else 0
        half = 4.302652729696142 * d.std(ddof=1) / np.sqrt(3)
        out.update(bins=counts.tolist(), question95=ci[:2].round(6).tolist(),
                   adjusted=ci[2:].round(6).tolist(), supported_direction=support,
                   seed95=(d.mean() + np.array([-half, half])).round(6).tolist())
    return out


def verify_training(path: Path = RESULTS / "receipts.json") -> None:
    info = json.loads(path.read_text())
    pairs = next(ROOT.parent.glob("lean_to*/file_context_roundtrip/pairs_v2_survivors.jsonl"))
    assert info["environment"]["pairs_sha256"] == hashlib.sha256(pairs.read_bytes()).hexdigest()
    engine = info["engine"]
    assert engine["tokenizer_revision"] == REV and engine["dtype"] == "bfloat16"
    assert engine["enable_lora"] and engine["max_lora_rank"] == 16
    for record in (info["environment"], info["engine"]):
        assert (record["model"], record["revision"]) == (MODEL, REV)
    runs = info["runs"]
    assert len(runs) == len({r["adapter_sha256"] for r in runs.values()}) == 9
    assert len({r["init_sha256"] for r in runs.values()}) == len(SEEDS)
    for seed in SEEDS:
        s, p, l = [runs[f"{a}{seed}"] for a in "SPL"]
        assert s["init_sha256"] == p["init_sha256"] == l["init_sha256"]
        assert p["trace"] == l["trace"][:11]
        assert [t[2] for t in s["trace"]] == [t[2] for t in p["trace"]]
        for arm, record in zip("SPL", (s, p, l)):
            length = 60 if arm == "L" else 11
            h = 11 if arm == "S" else 60
            assert (record["seed"], record["arm"], record["horizon"]) == (seed, arm, h)
            logs = np.array(record["trace"])
            assert logs.shape == (length, 5) and np.isfinite(logs).all()
            assert np.all(logs[:, 2] > 0) and np.all(logs[:, 2] == logs[:, 2].astype(int))
            assert np.all(logs[:, 3:] >= 0)
            assert np.array_equal(logs[:, 0], np.arange(1, length + 1))
            assert np.allclose(logs[:, 1], [rate(i, h) for i in range(length)], rtol=1e-12, atol=1e-18)


def analyze(historical: bool) -> dict:
    prefix = "historical" if historical else "new"
    data = json.loads((RESULTS / f"{prefix}.json").read_text())
    old = json.loads(next(ROOT.parent.glob("14_*/results/scores.json")).read_text())
    if not historical:
        verify_training()
    rng = np.random.Generator(np.random.PCG64(161230))
    result = {}
    for task, n in (("math500", 500), ("gsm8k", 1319)):
        assert data[task]["id_sha256"] == old[task]["id_sha256"]
        cells = data[task]["cells"]
        arms = "SL" if historical else "SPL"
        assert set(cells) == {f"{a}{s}" for a in arms for s in SEEDS}
        mat = {a: vectors(cells, a, n) for a in arms}
        entry = {"n": n}
        for a, scores in mat.items():
            if historical:
                alias = "wave2_all167_nlprompt" + ("_2ep" if a == "S" else "")
                assert ["".join(r).replace("?", "0") for r in scores] == old[task]["scores"][alias]
            entry[a] = dict(correct=(scores == "1").sum(axis=1).tolist(),
                            missing=(scores == "?").sum(axis=1).tolist(),
                            accuracy=round(float((scores == "1").mean() * 100), 6))
        entry["SL"] = contrast(mat["S"], mat["L"])
        if not historical:
            for a, b in ("PL", "SP"):
                entry[a+b] = contrast(mat[a], mat[b], rng)
            assert abs(entry["SL"]["delta_pp"] - entry["PL"]["delta_pp"] - entry["SP"]["delta_pp"]) < 2e-6
        result[task] = entry
    if not historical:
        result["tradeoff"] = (result["math500"]["PL"]["supported_direction"] == 1 and
                              result["gsm8k"]["PL"]["supported_direction"] == -1)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    print(json.dumps(analyze(args.historical), indent=2))
