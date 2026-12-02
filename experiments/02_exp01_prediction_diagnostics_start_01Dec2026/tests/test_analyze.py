"""Unit tests for analyze_exp01_preds.py on a hand-computed tiny fixture."""

from __future__ import annotations

import csv
import gzip
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP_DIR))

from analyze_exp01_preds import (  # noqa: E402
    REQUIRED_COLUMNS,
    analyze_predictions,
    exact_mcnemar_two_sided,
)


def _write_tiny_fixture(path: Path) -> None:
    # 4 MATH-500 problems across base (seed 0), lean_unfiltered (seeds 42, 43), nl_math_control (seed 42):
    # Problem 1 (algebra): base=1, lean42=0 (no ans), lean43=0 (no ans), ctrl42=1
    # Problem 2 (algebra): base=1 (py+out), lean42=1, lean43=1, ctrl42=1
    # Problem 3 (geometry): base=0 (no ans, trunc), lean42=0 (wrong ans), lean43=1, ctrl42=1
    # Problem 4 (geometry): base=0, lean42=0 (no ans, trunc), lean43=0 (no ans), ctrl42=0 (no ans, trunc)
    rows = [
        # base seed 0: n=4, correct=2 (acc=0.5), boxed=2, has_pred=3, py=1, out=1, trunc=1
        ["base", 0, "math500", "test/algebra/1.json", 1, 300, 120, 1, 0, 0, 0, 0, 1],
        ["base", 0, "math500", "test/algebra/2.json", 1, 500, 200, 1, 0, 1, 1, 0, 1],
        ["base", 0, "math500", "test/geometry/3.json", 0, 2200, 1024, 0, 0, 0, 0, 1, 0],
        ["base", 0, "math500", "test/geometry/4.json", 0, 400, 150, 0, 1, 0, 0, 0, 1],
        # lean_unfiltered seed 42: n=4, correct=1 (acc=0.25), extracted=2 (cond_acc=0.5), trunc=1
        ["lean_unfiltered", 42, "math500", "test/algebra/1.json", 0, 350, 140, 0, 0, 0, 0, 0, 0],
        ["lean_unfiltered", 42, "math500", "test/algebra/2.json", 1, 450, 180, 1, 0, 0, 0, 0, 1],
        ["lean_unfiltered", 42, "math500", "test/geometry/3.json", 0, 600, 250, 1, 0, 0, 0, 0, 1],
        ["lean_unfiltered", 42, "math500", "test/geometry/4.json", 0, 2100, 1020, 0, 0, 0, 0, 0, 0],
        # lean_unfiltered seed 43: n=4, correct=2 (acc=0.50), extracted=2 (cond_acc=1.0), trunc=0
        ["lean_unfiltered", 43, "math500", "test/algebra/1.json", 0, 320, 130, 0, 0, 0, 0, 0, 0],
        ["lean_unfiltered", 43, "math500", "test/algebra/2.json", 1, 460, 190, 1, 0, 0, 0, 0, 1],
        ["lean_unfiltered", 43, "math500", "test/geometry/3.json", 1, 580, 240, 1, 0, 0, 0, 0, 1],
        ["lean_unfiltered", 43, "math500", "test/geometry/4.json", 0, 390, 160, 0, 0, 0, 0, 0, 0],
        # nl_math_control seed 42: n=4, correct=3 (acc=0.75), extracted=3 (cond_acc=1.0), trunc=1
        ["nl_math_control", 42, "math500", "test/algebra/1.json", 1, 510, 210, 1, 0, 0, 0, 0, 1],
        ["nl_math_control", 42, "math500", "test/algebra/2.json", 1, 520, 220, 1, 0, 0, 0, 0, 1],
        ["nl_math_control", 42, "math500", "test/geometry/3.json", 1, 610, 260, 1, 0, 0, 0, 0, 1],
        ["nl_math_control", 42, "math500", "test/geometry/4.json", 0, 2300, 1024, 0, 0, 0, 0, 0, 0],
    ]
    with gzip.open(path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(REQUIRED_COLUMNS)
        writer.writerows(rows)


class AnalyzePredsTests(unittest.TestCase):
    def test_hand_computed_counts_contrasts_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_s:
            tmp = Path(tmp_s)
            feats = tmp / "fixture_feats.csv.gz"
            out_json = tmp / "out.json"
            _write_tiny_fixture(feats)

            payload = analyze_predictions(feats_path=feats, bootstrap_draws=500, bootstrap_seed=7)
            by_key = {(c["arm"], c["seed"], c["bench"]): c for c in payload["cells"]}

            # Hand-computed check on lean_unfiltered seed 42:
            # n=4, n_correct=1, accuracy=0.25, boxed_share=0.5, no_extracted_answer_share=0.5,
            # trunc_proxy_share (n_tok >= 1020) = 1/4 = 0.25, cond_accuracy_extracted = 1/2 = 0.5.
            lean42 = by_key[("lean_unfiltered", 42, "math500")]
            self.assertEqual(lean42["n"], 4)
            self.assertEqual(lean42["n_correct"], 1)
            self.assertAlmostEqual(lean42["accuracy"], 0.25)
            self.assertAlmostEqual(lean42["boxed_share"], 0.50)
            self.assertAlmostEqual(lean42["no_extracted_answer_share"], 0.50)
            self.assertAlmostEqual(lean42["trunc_proxy_share"], 0.25)
            self.assertAlmostEqual(lean42["cond_accuracy_extracted"], 0.50)
            self.assertEqual(lean42["per_subject"]["algebra"]["n"], 2)
            self.assertEqual(lean42["per_subject"]["algebra"]["n_correct"], 1)
            self.assertEqual(lean42["per_subject"]["geometry"]["n_correct"], 0)

            # Seed-pooled lean_unfiltered per-problem correctness across seeds (42, 43):
            # p1=0.0, p2=1.0, p3=0.5, p4=0.0 -> mean = 1.5 / 4 = 0.375.
            # nl_math_control (seed 42): p1=1, p2=1, p3=1, p4=0 -> mean = 0.75.
            # lean_unfiltered minus nl_math_control = 0.375 - 0.75 = -0.375.
            lc = payload["paired_contrasts"]["math500"]["lean_unfiltered minus nl_math_control"]
            self.assertAlmostEqual(lc["all_problems"]["diff"], -0.375)
            # McNemar on seed pair (42, 42): p1=(0,1)->c, p2=(1,1)->a, p3=(0,1)->c, p4=(0,0)->d
            # so b=0, c=2, exact two-sided p = 2 * (1/4) = 0.5.
            mcn = lc["mcnemar_per_seed_pair"][0]
            self.assertEqual((mcn["b_a_right_b_wrong"], mcn["c_a_wrong_b_right"]), (0, 2))
            self.assertAlmostEqual(mcn["p_exact_two_sided"], 0.5)
            self.assertAlmostEqual(exact_mcnemar_two_sided(0, 0), 1.0)

            # Base-to-lean transitions for seed 42:
            # p1: 1->0 (no_ans), p2: 1->1, p3: 0->0, p4: 0->0 => R->R=1, R->W=1 (no_ans=1), W->R=0, W->W=2
            tr42 = payload["base_to_lean_transitions"]["math500"]["per_seed"]["42"]
            self.assertEqual(tr42["right_to_right"], 1)
            self.assertEqual(tr42["right_to_wrong"], 1)
            self.assertEqual(tr42["right_to_wrong_no_answer"], 1)
            self.assertEqual(tr42["wrong_to_right"], 0)
            self.assertEqual(tr42["wrong_to_wrong"], 2)

            # End-to-end CLI smoke test (--feats, --out, and --fig)
            fig_png = tmp / "out_fig.png"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(EXP_DIR / "analyze_exp01_preds.py"),
                    "--feats",
                    str(feats),
                    "--out",
                    str(out_json),
                    "--fig",
                    str(fig_png),
                    "--bootstrap-draws",
                    "200",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertIn("lean_unfiltered seed=42", proc.stdout)
            self.assertTrue(fig_png.exists() and fig_png.stat().st_size > 1000)
            saved = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(saved["input_file"]["n_rows"], 16)


if __name__ == "__main__":
    unittest.main()
