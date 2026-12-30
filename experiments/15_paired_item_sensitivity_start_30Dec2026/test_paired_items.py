import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_items as p


def test_fixed_base_and_incomplete_rows() -> None:
    assert list(p.seed_sum(["10"], 2)) == [3, 0]
    for bad in (["10", "11"], ["101"], ["1?"]):
        with pytest.raises(ValueError):
            p.seed_sum(bad, 2)


def test_no_difference() -> None:
    assert p.estimate(np.zeros(5, dtype=int), np.random.default_rng(3))["bonferroni"] == [0, 0]


def test_frozen_results() -> None:
    actual = p.analyze(json.loads(p.INPUT.read_text()))
    assert actual == json.loads((p.HERE / "intervals.json").read_text())
    assert [v["n"] for v in actual.values()] == [435, 435, 500, 500, 1319, 1319]
