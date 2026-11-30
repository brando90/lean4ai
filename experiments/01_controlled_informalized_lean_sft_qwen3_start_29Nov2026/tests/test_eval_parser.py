"""Extractor and token-budget tests. No model download."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval_math import (  # noqa: E402
    answers_equivalent,
    extract_boxed,
    extract_hash_answer,
    normalize_answer,
    prediction_answer,
)
from formatting import select_to_budget  # noqa: E402


class ExtractorTests(unittest.TestCase):
    def test_last_boxed_wins(self) -> None:
        text = r"try \boxed{1} then \boxed{42}"
        self.assertEqual(extract_boxed(text), "42")

    def test_nested_boxed_fraction(self) -> None:
        text = r"final \boxed{\frac{1}{2}}"
        self.assertEqual(extract_boxed(text), r"\frac{1}{2}")

    def test_hash_answer_and_commas(self) -> None:
        self.assertEqual(extract_hash_answer("work\n#### 1,000"), "1,000")
        self.assertEqual(normalize_answer("1,000"), "1000")

    def test_trailing_zeros(self) -> None:
        self.assertEqual(normalize_answer("2.0"), "2")
        self.assertEqual(normalize_answer("2.50"), "2.5")
        self.assertTrue(answers_equivalent("2.0", "2"))

    def test_fraction_equivalence(self) -> None:
        self.assertTrue(answers_equivalent(r"\frac{1}{2}", "0.5"))
        self.assertTrue(answers_equivalent(r"\dfrac{1}{2}", "1/2"))

    def test_gsm8k_prefers_hash_and_math_prefers_box(self) -> None:
        text = "#### 3\n\\boxed{9}"
        self.assertEqual(prediction_answer(text, "GSM8K"), "3")
        self.assertEqual(prediction_answer(text, "MATH-500"), "9")

    def test_missing_answer_is_not_equivalent(self) -> None:
        self.assertFalse(answers_equivalent("", "4"))


class BudgetTests(unittest.TestCase):
    def test_exact_shorten_last(self) -> None:
        self.assertEqual(select_to_budget([5, 5, 5], 12), [5, 5, 2])

    def test_caps_at_available(self) -> None:
        self.assertEqual(select_to_budget([3, 4], 100), [3, 4])

    def test_sum_matches_request(self) -> None:
        taken = select_to_budget([10, 10, 10, 10], 25)
        self.assertEqual(sum(taken), 25)


if __name__ == "__main__":
    unittest.main()
