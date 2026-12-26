"""Unit tests for Exp 05 data filter, MMLU formatting, and Stage 2 stats."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import analyze_exp05 as a05
import eval_mmlu as emmlu
import prepare_exp05_data as p05


def test_clean_lean_filter() -> None:
    good = "Let x and y be real numbers with x < y. By monotonicity of addition we obtain x + 1 < y + 1, which establishes the desired inequality directly."
    assert p05.is_clean_lean_response(good) is True
    assert p05.is_clean_lean_response("Short.") is False
    assert p05.is_clean_lean_response(good + "\n```lean\ntheorem foo : True := trivial\n```") is False
    assert p05.is_clean_lean_response(good + "\nbegin\n  exact rfl\nend") is False
    heavy_lean = "`a` `b` `c` ∀ x → y ↔ z ∈ S ⊆ T ≤ U ≥ V ≠ W ∘ λ " * 5
    assert p05.is_clean_lean_response(heavy_lean) is False


def test_mmlu_prompt_format() -> None:
    p = emmlu.format_mmlu_prompt("What is 2+2?", ["3", "4", "5", "6"], "college_mathematics")
    assert "college mathematics" in p
    assert "A. 3\nB. 4\nC. 5\nD. 6\nAnswer:" in p


def test_t_test_df2_known_values() -> None:
    res = a05.t_test_df2([-0.148, -0.158, -0.156])
    assert abs(res["mean"] - (-0.154)) < 1e-4
    assert abs(res["t"] - (-50.41)) < 0.1
    assert abs(res["p_two_sided"] - 0.00039) < 5e-5
