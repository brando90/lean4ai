from __future__ import annotations

import json

import numpy as np
import pytest

from transitions import HERE, paired, replay


def test_all_nine_types() -> None:
    left = np.array([list("111000???")] * 3)
    right = np.array([list("10?10?10?")] * 3)
    out = paired(left, right, np.random.default_rng(1))
    assert np.all(np.array(out["tables"]) == 1)
    assert out["both_n"] == [4] * 3 and out["both_net"] == out["missing_net"] == [0] * 3


def test_contributions_use_full_denominator() -> None:
    a = np.array([list("110?")] * 3)
    b = np.array([list("0?0?")] * 3)
    out = paired(a, b, np.random.default_rng(2))
    assert out["both_pp"] == out["missing_pp"] == 25
    assert out["total_pp"] == 50
    with pytest.raises(ValueError):
        paired(a[:-1], b[:-1], np.random.default_rng(2))


def test_archived_replay() -> None:
    assert replay() == json.loads((HERE / "transitions.json").read_text())
