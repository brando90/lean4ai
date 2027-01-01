"""Synthetic fixtures and the historical 167/200 join gate."""

from collections import Counter, defaultdict
import contextlib
import io
import json
from math import comb
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import analyze_composition as ac

PILOT = Path(__file__).resolve().parents[2] / "experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip"


def fixture_row(i: int, status: str, module: str, stmt: str, proof: str, lean: str = "theorem t : True") -> dict:
    return {
        "id": f"p{i:03d}",
        "mathlib_decl": f"decl_{i}",
        "module": module,
        "theorem_in_words_v2": stmt,
        "faithful_informal_proof": proof,
        "lean_statement": lean,
        "roundtrip_lean_status": status,
        "roundtrip_round": 1,
    }


class CompositionTests(unittest.TestCase):
    def test_module_group_uses_mathlib_area(self) -> None:
        self.assertEqual(ac.module_group("Mathlib.Algebra.Lie.Basic"), "Algebra")
        self.assertEqual(ac.module_group("Init.Data.Nat"), "Init")

    def test_join_counts_unicode_code_points_in_text_fields(self) -> None:
        pairs = [fixture_row(i, "tier1", "Mathlib.Algebra.Basic", "é x", "e\u0301", "ℕ") for i in range(1, 201)]
        status = {row["id"]: {"status": "tier1", "round": 1} for row in pairs}
        row = ac.join_rows(pairs, status)[0]
        self.assertEqual((row["stmt_chars"], row["proof_chars"], row["example_chars"], row["lean_chars"]), (3, 2, 5, 1))

    def test_quartile_edges_use_type7_and_right_closed_bins(self) -> None:
        edges = ac.freeze_quartile_edges([1, 2, 3, 4, 5, 6, 7, 8])
        self.assertAlmostEqual(edges["q25"], 2.75)
        self.assertAlmostEqual(edges["q50"], 4.5)
        self.assertAlmostEqual(edges["q75"], 6.25)
        self.assertEqual(ac.assign_quartile(2, edges), "q1")
        self.assertEqual(ac.assign_quartile(3, edges), "q2")
        self.assertEqual(ac.assign_quartile(5, edges), "q3")
        self.assertEqual(ac.assign_quartile(7, edges), "q4")

    def test_join_requires_matching_status_and_ids(self) -> None:
        pairs = [fixture_row(i, "tier1", "Mathlib.Algebra.Basic", "aa", "bb") for i in range(1, 201)]
        status = {row["id"]: {"status": "tier1", "round": 1, "rt_statement": "x"} for row in pairs}
        joined = ac.join_rows(pairs, status)
        self.assertEqual(len(joined), 200)
        status["p001"]["status"] = "fail"
        with self.assertRaises(ac.InputError):
            ac.join_rows(pairs, status)

    def test_survivor_rule_is_tier1_or_tier2(self) -> None:
        pairs = []
        status = {}
        survivors = []
        for i in range(1, 201):
            kind = "tier1" if i <= 116 else "tier2" if i <= 167 else "fail"
            row = fixture_row(i, kind, "Mathlib.Order.Basic", "stmt", "proof")
            pairs.append(row)
            status[row["id"]] = {"status": kind, "round": 1, "rt_statement": "x"}
            if kind in ac.SURVIVOR_STATUSES:
                survivors.append(row)
        joined = ac.join_rows(pairs, status)
        ids = ac.require_published_survivors(joined, survivors)
        self.assertEqual(len(ids), 167)
        survivors[0] = fixture_row(200, "fail", "Mathlib.Order.Basic", "stmt", "proof")
        with self.assertRaises(ac.InputError):
            ac.require_published_survivors(joined, survivors)

    def test_total_variation_and_common_support(self) -> None:
        left = Counter({"a": 3, "b": 1})
        right = Counter({"a": 1, "b": 3})
        self.assertAlmostEqual(ac.total_variation(left, right), 0.5)
        self.assertEqual(ac.total_variation(left, right), ac.total_variation(right, left))
        self.assertEqual(ac.common_support(left, right), 2)

    def test_wilson_interval_contains_rate(self) -> None:
        lo, hi = ac.wilson_interval(167, 200)
        self.assertLess(lo, 167 / 200)
        self.assertGreater(hi, 167 / 200)

    def test_length_randomization_uses_the_pool_centered_null(self) -> None:
        # Enumerate every one-row subset. Only 4 is at least six characters from the pool mean.
        result = ac.length_shift(4, 40, [4, 10, 11, 15], subset_n=1, pool_n=4)
        self.assertEqual(result["observed_surv_minus_random_mean"], -6)
        self.assertAlmostEqual(result["randomization_p_two_sided"], 2 / 5)
        self.assertAlmostEqual(result["random_null_interval95"][0], -5.55)
        self.assertAlmostEqual(result["random_interval95"][0], -10.7)

    def test_cluster_draws_without_survivors_have_no_length_shift(self) -> None:
        rows = [
            {"module_group": "Algebra", "survived": True, "example_chars": 10},
            {"module_group": "Topology", "survived": False, "example_chars": 30},
        ]
        result = ac.cluster_bootstrap(rows, n_draws=100, seed=0)
        self.assertGreater(result["n_length_draws"], 0)
        self.assertLess(result["n_length_draws"], 100)
        self.assertEqual(result["example_chars_surv_minus_pool_interval95"], [-10.0, 0.0])

    def test_size_matched_random_is_deterministic(self) -> None:
        pairs = []
        status = {}
        for i in range(1, 201):
            kind = "tier1" if i <= 167 else "fail"
            module = "Mathlib.Algebra.Basic" if i <= 100 else "Mathlib.Topology.Basic"
            stmt = "s" * (10 + (i % 7))
            proof = "p" * (20 + (i % 5))
            row = fixture_row(i, kind, module, stmt, proof)
            pairs.append(row)
            status[row["id"]] = {"status": kind, "round": 1, "rt_statement": "x"}
        joined = ac.join_rows(pairs, status)
        edges = ac.freeze_quartile_edges([row["example_chars"] for row in joined])
        first = ac.analyze(joined, edges, n_random=50, seed_random=7, seed_cluster=9)
        second = ac.analyze(joined, edges, n_random=50, seed_random=7, seed_cluster=9)
        self.assertEqual(first["topic_tvd_surv_vs_pool"], second["topic_tvd_surv_vs_pool"])
        self.assertEqual(first["example_chars_shift"], second["example_chars_shift"])
        self.assertEqual(first["common_support"], second["common_support"])
        self.assertEqual(first["cluster_bootstrap"], second["cluster_bootstrap"])

    def test_length_matched_support_drops_when_lengths_separate(self) -> None:
        pairs = []
        status = {}
        for i in range(1, 201):
            kind = "tier1" if i <= 167 else "fail"
            length = 10 if i <= 167 else 1000
            row = fixture_row(i, kind, "Mathlib.Data.Nat.Basic", "s" * length, "p" * length)
            pairs.append(row)
            status[row["id"]] = {"status": kind, "round": 1, "rt_statement": "x"}
        joined = ac.join_rows(pairs, status)
        edges = ac.freeze_quartile_edges([row["example_chars"] for row in joined])
        report = ac.analyze(joined, edges, n_random=20, seed_random=1, seed_cluster=2)
        self.assertEqual(report["common_support"]["exact_example_chars_surv_vs_nonsurv"], 0)
        self.assertLess(report["common_support"]["quartile_surv_vs_nonsurv"], 167)

    def test_hash_mismatch_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pairs = root / "pairs.jsonl"
            status = root / "status.json"
            survivors = root / "survivors.jsonl"
            pairs.write_text("{}\n", encoding="utf-8")
            status.write_text("{}\n", encoding="utf-8")
            survivors.write_text("{}\n", encoding="utf-8")
            out = root / "out.json"
            code = ac.main([
                "--pairs", str(pairs), "--status", str(status),
                "--survivors", str(survivors), "--out", str(out),
            ])
            self.assertEqual(code, 2)
            self.assertFalse(out.exists())

    def test_cli_rejects_output_aliases_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inputs = []
            for name in ("pairs_v2.jsonl", "roundtrip_status.json", "pairs_v2_survivors.jsonl"):
                copy = root / name
                copy.write_bytes((PILOT / name).read_bytes())
                inputs.append(copy)
            argv = ["--pairs", str(inputs[0]), "--status", str(inputs[1]),
                    "--survivors", str(inputs[2]), "--n-random", "1"]
            report = root / "report.json"
            bins = root / "frozen_bins.json"
            link = root / "linked.json"
            link.symlink_to(inputs[1])
            hard = root / "hard.json"
            hard.hardlink_to(inputs[0])
            collisions = [(bins, None), (report, root / "nested" / ".." / report.name)]
            for target in [*inputs, link, hard]:
                collisions.extend([(target, bins), (report, target)])
            for out, edges in collisions:
                with self.subTest(out=out, edges=edges), contextlib.redirect_stderr(io.StringIO()) as err:
                    command = [*argv, "--out", str(out)]
                    if edges is not None:
                        command += ["--bins-out", str(edges)]
                    self.assertEqual(ac.main(command), 2)
                    self.assertIn("output paths must be distinct", err.getvalue())
                    self.assertFalse(report.exists())
                    self.assertFalse(bins.exists())
                    self.assertFalse((root / "nested").exists())
                    for copy in inputs:
                        self.assertEqual(copy.read_bytes(), (PILOT / copy.name).read_bytes())

    def test_cli_writes_frozen_bins_before_comparing_survivors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            bins = out.with_name("frozen_bins.json")
            analyze = ac.analyze

            def verify_bins_before_analysis(joined: list[dict], edges: dict[str, float], n_random: int) -> dict:
                stored = json.loads(bins.read_text(encoding="utf-8"))
                self.assertTrue(stored["frozen_before_survival_comparison"])
                self.assertEqual({key: stored[key] for key in edges}, edges)
                return analyze(joined, edges, n_random=n_random)

            with patch.object(ac, "analyze", side_effect=verify_bins_before_analysis) as compare:
                code = ac.main([
                    "--pairs", str(PILOT / "pairs_v2.jsonl"),
                    "--status", str(PILOT / "roundtrip_status.json"),
                    "--survivors", str(PILOT / "pairs_v2_survivors.jsonl"),
                    "--out", str(out), "--n-random", "5",
                ])
            self.assertEqual(code, 0)
            compare.assert_called_once()
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["n_survivors"], 167)

    def test_exact_topic_reference_on_archived_groups(self) -> None:
        # Count subsets by excluded rows and integer numerator of total variation.
        # Each choice of i exclusions in a group of m has comb(m, i) realizations.
        path = Path(__file__).parent / "results" / "composition_report.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        groups = report["retention_by_module_group"]
        self.assertEqual(len(groups), 27)
        for omit, expected_p in [(None, 0.03139413482), ("CategoryTheory", 0.08132766167)]:
            rows = [r for r in groups if r["stratum"] != omit]
            n = sum(r["n"] for r in rows)
            k = sum(r["survived"] for r in rows)
            observed = sum(abs(n * r["survived"] - k * r["n"]) for r in rows)
            counts = {(0, 0): 1}
            for row in rows:
                m = row["n"]
                next_counts: dict[tuple[int, int], int] = defaultdict(int)
                for (excluded, distance), weight in counts.items():
                    for i in range(min(m, n - k - excluded) + 1):
                        delta = abs(n * i - (n - k) * m)
                        next_counts[excluded + i, distance + delta] += weight * comb(m, i)
                counts = next_counts
            mass = {d: w for (excluded, d), w in counts.items() if excluded == n - k}
            self.assertEqual(sum(mass.values()), comb(n, k))
            tail = sum(w for d, w in mass.items() if d >= observed)
            self.assertAlmostEqual(tail / comb(n, k), expected_p, places=10)
            if omit is None:
                self.assertEqual((n, k, min(mass)), (200, 167, 1478))
                self.assertAlmostEqual(observed / (2 * n * k), report["topic_tvd_surv_vs_pool"])

    def test_historical_join_reproduces_167_survivors(self) -> None:
        pairs_path = PILOT / "pairs_v2.jsonl"
        status_path = PILOT / "roundtrip_status.json"
        survivors_path = PILOT / "pairs_v2_survivors.jsonl"
        self.assertEqual(ac.sha256_file(pairs_path), ac.PINNED_HASHES["pairs"])
        self.assertEqual(ac.sha256_file(status_path), ac.PINNED_HASHES["status"])
        self.assertEqual(ac.sha256_file(survivors_path), ac.PINNED_HASHES["survivors"])
        joined = ac.join_rows(ac.load_jsonl(pairs_path), json.loads(status_path.read_text(encoding="utf-8")))
        ids = ac.require_published_survivors(joined, ac.load_jsonl(survivors_path))
        self.assertEqual(len(ids), 167)
        self.assertEqual(sum(1 for row in joined if row["status"] == "tier1"), 116)
        self.assertEqual(sum(1 for row in joined if row["status"] == "tier2"), 51)


if __name__ == "__main__":
    unittest.main()
