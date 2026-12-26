"""Unit tests for Exp 06 round-trip filter audit."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import audit_roundtrip_filter as a06


def test_stub_detector() -> None:
    assert a06.has_truncated_def_stub("def IsRightContinuous (f : X -> Y) :=\n") is True
    assert a06.has_truncated_def_stub("noncomputable def foo (x : Nat) :=\n") is True
    assert a06.has_truncated_def_stub("def foo (x : Nat) := x + 1\n") is False
    assert a06.has_truncated_def_stub("open Function\nvariable (x : Nat)\n") is False


def test_fisher_exact_known() -> None:
    # Balanced table -> p = 1.0
    assert abs(a06.fisher_exact_two_sided(5, 5, 5, 5) - 1.0) < 1e-9
    # Extreme separation [[8, 0], [0, 8]] -> p = 2 / C(16, 8) = 2 / 12870
    assert abs(a06.fisher_exact_two_sided(8, 0, 0, 8) - (2.0 / 12870.0)) < 1e-9
