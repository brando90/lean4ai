from __future__ import annotations

import json

import numpy as np
import pytest

from generate import prompt
from pack import g2, read_rows
from train import SEEDS, rate, stream
from verify_numbers import RESULTS, analyze, contrast, vectors, verify_training


def test_exposure() -> None:
    for seed in SEEDS:
        order = stream(seed)
        assert len(order) == 1920 and order[:352] == stream(seed)[:352]
        for start in range(0, 1837, 167):
            assert sorted(order[start:start + 167]) == list(range(167))
    assert len({tuple(stream(s)) for s in SEEDS}) == 3


def test_rates() -> None:
    assert rate(0, 11) == rate(0, 60) == 0
    assert rate(1, 11) == rate(3, 60) == 2e-5
    assert rate(10, 11) < rate(10, 60)
    assert rate(59, 60) > 0


def test_grading() -> None:
    assert prompt(" 1+1 ") == "Problem:\n1+1\n\nPut your final answer within \\boxed{}.\n\nSolution:\n"
    for name in ("MATH-500", "GSM8K"):
        for text, expected in [(r"\boxed{2}", True), (r"\boxed{3}", False), ("", False), (r"\boxed{}", False)]:
            assert g2.grade_row_v2({"pred_raw": text, "gold": "2"}, name) == expected


def test_missing_and_bad_data(tmp_path) -> None:
    path = tmp_path / "raw.jsonl"
    path.write_text('{"id":"x","gold":"0"}\n' * 2)
    with pytest.raises(ValueError):
        read_rows(path, 2)
    with pytest.raises(ValueError):
        vectors({f"S{i}": {"codes": "1x"} for i in SEEDS}, "S", 2)


def test_bounds_and_pairing() -> None:
    a = np.array([list("11?0")] * 3)
    b = np.array([list("100?")] * 3)
    out = contrast(a, b, np.random.default_rng(42))
    assert out["mean_bounds_pp"] == [0, 50] and out["robust_to_missing"] == 0
    assert out["bins"] == [0, 0, 0, 3, 0, 0, 1]
    assert out["supported_direction"] == 0
    assert contrast(b, a)["mean_bounds_pp"] == [-50, 0]


def test_seed_veto() -> None:
    a = np.array([list("1" * 20)] * 2 + [list("0" * 20)])
    b = np.array([list("0" * 20)] * 2 + [list("1" * 20)])
    out = contrast(a, b, np.random.default_rng(42))
    assert out["adjusted"][0] > 0 and out["supported_direction"] == 0


def test_replay() -> None:
    assert analyze(True) == json.loads((RESULTS / "historical_summary.json").read_text())
    if (RESULTS / "new.json").exists():
        assert analyze(False) == json.loads((RESULTS / "summary.json").read_text())


def test_incomplete_archive(tmp_path) -> None:
    from pack import MODEL, REV, ROOT, pack, receipts, sha

    pairs = next(ROOT.glob("lean_to*/file_context_roundtrip/pairs_v2_survivors.jsonl"))
    env = dict(model=MODEL, revision=REV, pairs_sha256=sha(pairs))
    (tmp_path / "environment.json").write_text(json.dumps(env))
    assert receipts(tmp_path, partial=True)["engine"] is None
    assert not any(task["cells"] for task in pack(tmp_path, False, partial=True).values())
    with pytest.raises(FileNotFoundError):
        pack(tmp_path, False)
    with pytest.raises(FileNotFoundError):
        receipts(tmp_path)


def test_matched_receipts(tmp_path) -> None:
    verify_training()
    info = json.loads((RESULTS / "receipts.json").read_text())
    path = tmp_path / "bad.json"
    for field in ("init_sha256", "adapter_sha256"):
        bad = json.loads(json.dumps(info))
        bad["runs"]["S43"][field] = bad["runs"]["P42"][field]
        path.write_text(json.dumps(bad))
        with pytest.raises(AssertionError):
            verify_training(path)
    info["runs"]["S42"]["trace"][0][2] += 1
    path.write_text(json.dumps(info))
    with pytest.raises(AssertionError):
        verify_training(path)
