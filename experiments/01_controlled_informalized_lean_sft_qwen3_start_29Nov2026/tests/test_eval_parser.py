"""Extractor and token-budget tests. No model download."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval_math import (  # noqa: E402
    answers_equivalent,
    extract_boxed,
    extract_hash_answer,
    normalize_answer,
    prediction_answer,
    regrade_jsonl,
)
from formatting import select_to_budget  # noqa: E402
from train_sft import integer_warmup_steps  # noqa: E402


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

    def test_latex_gold_never_raises(self) -> None:
        samples = (
            r"\frac{14}{3}",
            r"\text{(C)}",
            r"3\sqrt{13}",
            r"\left( 3, \frac{\pi}{2} \right)",
            r"10^\circ",
            r"\infty",
        )
        for sample in samples:
            self.assertIsInstance(answers_equivalent(sample, sample), bool)
            self.assertIsInstance(answers_equivalent(r"garbage \notacommand{", sample), bool)
        self.assertTrue(answers_equivalent(r"\frac{14}{3}", "14/3"))

    def test_garbage_returns_false(self) -> None:
        self.assertFalse(answers_equivalent("\\", r"\notacommand{"))
        self.assertFalse(answers_equivalent("totally garbage", r"\infty"))

    def test_gsm8k_stops_at_next_problem_and_takes_last_number(self) -> None:
        rambling = (
            "Janet starts with 16 eggs. She eats 3 and uses 2, so 16-3-2 = 11.\n"
            "The answer is 11.\n"
            "Problem:\nWhat is 2+2?\nSolution:\n4"
        )
        self.assertEqual(prediction_answer(rambling, "GSM8K"), "11")
        self.assertTrue(answers_equivalent(prediction_answer(rambling, "GSM8K") or "", "11"))

    def test_gsm8k_keeps_hash_and_strips_commas(self) -> None:
        text = "#### 1,000\nProblem:\nThe next answer is 9"
        self.assertEqual(prediction_answer(text, "GSM8K"), "1,000")
        self.assertTrue(answers_equivalent("1,000", "1000"))

    def test_gsm8k_plain_number_without_box(self) -> None:
        text = "She sells 5 of 20, so 15 remain."
        self.assertEqual(prediction_answer(text, "GSM8K"), "15")
        self.assertIsNone(prediction_answer(text, "MATH-500"))

    def test_gsm8k_regrade_reads_raw_not_old_extract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "preds_gsm8k.jsonl"
            row = {
                "correct": False,
                "gold": "11",
                "id": "0",
                "pred_answer": "",
                "pred_raw": "16-3-2 = 11.\nProblem:\n2+2=4",
            }
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            correct, total, errors, unrecoverable = regrade_jsonl(path)
            self.assertEqual((correct, total, errors, unrecoverable), (1, 1, 0, 0))

    def test_gsm8k_unrecoverable_when_no_number(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "preds_gsm8k.jsonl"
            row = {
                "correct": False,
                "gold": "5",
                "id": "1",
                "pred_answer": "",
                "pred_raw": "I am not sure.",
            }
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            correct, total, errors, unrecoverable = regrade_jsonl(path)
            self.assertEqual((correct, total, errors, unrecoverable), (0, 1, 0, 1))
            saved = json.loads(path.read_text(encoding="utf-8").strip())
            self.assertIn("Regenerate", saved["grade_note"])

    def test_regrade_uses_saved_prediction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "preds_math500.jsonl"
            row = {
                "correct": None,
                "gold": r"\frac{14}{3}",
                "id": "p1",
                "pred_answer": "14/3",
                "pred_raw": "raw",
            }
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            correct, total, errors, unrecoverable = regrade_jsonl(path)
            self.assertEqual((correct, total, errors, unrecoverable), (1, 1, 0, 0))
            saved = json.loads(path.read_text(encoding="utf-8").strip())
            self.assertTrue(saved["correct"])
            self.assertNotIn("grade_error", saved)


class BudgetTests(unittest.TestCase):
    def test_exact_shorten_last(self) -> None:
        self.assertEqual(select_to_budget([5, 5, 5], 12), [5, 5, 2])

    def test_caps_at_available(self) -> None:
        self.assertEqual(select_to_budget([3, 4], 100), [3, 4])

    def test_sum_matches_request(self) -> None:
        taken = select_to_budget([10, 10, 10, 10], 25)
        self.assertEqual(sum(taken), 25)

    def test_warmup_steps_are_integers(self) -> None:
        self.assertEqual(integer_warmup_steps(244, 0.05), 12)
        self.assertEqual(integer_warmup_steps(2, 0.05), 1)
        self.assertEqual(integer_warmup_steps(1, 0.05), 0)


if __name__ == "__main__":
    unittest.main()
