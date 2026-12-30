"""Reproduce seed contrasts, per-arm screened scores and MMLU counts from public data."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import ttest_ind, ttest_rel

ROOT = Path(__file__).parent / "results"


def verify() -> dict[str, dict]:
    summary = json.loads((ROOT / "exp14_summary.json").read_text())
    aux = json.loads((ROOT / "training_mmlu.json").read_text())
    assert len(aux) == 9 and len(summary["cells"]) == 18
    for key, record in aux.items():
        k = sum(record["mmlu_correct"].values())
        assert round(k / 470, 6) == summary["mmlu"]["cells"][key]["pooled"]
    tables = {}
    for b, entry in json.loads((ROOT / "scores.json").read_text()).items():
        n = 500 if b == "math500" else 1319
        matrix = {k: np.array([list(row) for row in v], dtype=int) for k, v in entry["scores"].items()}
        for arm, scores in matrix.items():
            assert scores.shape == (1 if arm == "base" else 3, n)
            assert np.isin(scores, [0, 1]).all()
            for i, row in enumerate(scores):
                if f"{arm}/seed_{42+i}" in aux:
                    cell = summary["cells"][f"{arm}/seed_{42+i}/{b}"]
                    assert (cell["n"], cell["correct"]) == (n, row.sum())
        for width in ("8", "13"):
            keep = np.ones(n, dtype=bool)
            keep[entry["excluded"][width]] = False
            clean = summary["decontam_rescore"][b]
            assert keep.sum() == clean[f"n_clean_{width}g"]
            tables[f"{b}_{width}g"] = {"n": int(keep.sum()), "correct": {
                a: rows[:, keep].sum(axis=1).tolist() for a, rows in matrix.items()}}
            for control in ("nl_2M", "base"):
                x = matrix["lean_2M"][:, keep].mean(axis=1)
                y = matrix[control][:, keep].mean(axis=1)
                ref = clean[f"exp04_lean_minus_{control.split('_')[0]}_clean_{width}g"]
                assert np.isclose(ref["p_two_sided"], ttest_rel(x, np.broadcast_to(y, x.shape)).pvalue)
                assert abs(ref["mean"] - (x - y).mean()) < 0.000051
        for key, ref in summary["contrasts"].items():
            if not key.startswith(b + "/"):
                continue
            a, c = key.split("/")[1].removeprefix("exp10_").split("_minus_")
            c = c.removeprefix("exp13_")
            x = matrix[a].mean(axis=1)
            y = matrix["wave2_all167_nlprompt" if c == "60steps" else c].mean(axis=1)
            paired = ttest_rel(x, np.broadcast_to(y, x.shape))
            assert abs(ref["mean"] - (x - y).mean()) < 0.000051
            assert np.isclose(ref["p_two_sided"], paired.pvalue)
            if c != "base":
                welch = ttest_ind(x, y, equal_var=False)
                assert np.isclose(ref["p_welch"], welch.pvalue)
                assert np.allclose(ref["ci95_welch"], welch.confidence_interval(), atol=0.000051)
    return tables


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
