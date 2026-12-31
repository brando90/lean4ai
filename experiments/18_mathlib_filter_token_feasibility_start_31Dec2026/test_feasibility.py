"""Deterministic unit and offline command tests with synthetic rows."""

from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import hashlib
import io
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_feasibility as check


def row(i: int, length: int = 10, supervised: int = 3, status: str = "tier1") -> check.Row:
    return check.Row(
        f"row-{i}", f"Fixture.decl{i}", f"Lean statement {i}", f"Theorem text {i}",
        f"Proof text {i}", length - supervised, supervised - 1, False, status,
    )


def write_jsonl(path: Path, rows: list[dict]) -> str:
    with path.open("w", encoding="utf-8") as stream:
        for record in rows:
            stream.write(json.dumps(record) + "\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export(item: check.Row) -> dict:
    return {
        "id": item.row_id,
        "mathlib_decl": item.decl,
        "lean_statement": item.lean,
        "theorem_in_words_v2": item.statement,
        "faithful_informal_proof": item.response,
        "prompt_tokens": item.prompt_tokens,
        "response_tokens": item.response_tokens,
        "truncated": item.truncated,
        "roundtrip_lean_status": item.status,
    }


class CapacityTests(unittest.TestCase):
    def test_bounded_solver_matches_exhaustive_search(self) -> None:
        lengths = (1, 3, 4, 7)
        for caps in itertools.product(range(3), repeat=len(lengths)):
            capacity = Counter(dict(zip(lengths, caps)))
            attainable = {
                sum(length * count for length, count in zip(lengths, allocation))
                for allocation in itertools.product(*(range(cap + 1) for cap in caps))
            }
            for target in range(1, 17):
                candidate = check.best_length_counts(capacity, target)
                self.assertLessEqual(candidate, capacity)
                self.assertEqual(
                    sum(length * count for length, count in candidate.items()),
                    max(total for total in attainable if total <= target),
                    (capacity, target),
                )

    def test_solver_recovers_counts_across_checkpoint_blocks(self) -> None:
        capacity = Counter({length: length % 5 + 1 for length in range(169, 257)})
        target = 10_123
        possible = {0}
        for length, count in capacity.items():
            for _ in range(count):
                possible |= {total + length for total in possible if total + length <= target}
        candidate = check.best_length_counts(capacity, target)
        self.assertLessEqual(candidate, capacity)
        self.assertEqual(sum(length * count for length, count in candidate.items()), max(possible))
        self.assertGreater(len(candidate), 15)

    def test_empty_capacity_and_too_large_weights(self) -> None:
        self.assertEqual(check.best_length_counts(Counter(), 20), {})
        self.assertEqual(check.best_length_counts(Counter({31: 4}), 20), {})

    def test_joint_lengths_are_required(self) -> None:
        rows = [row(1, 12, 4), row(2, 12, 5, "fail")]
        report = check.feasibility(rows, set(), {}, target=12)
        self.assertEqual(report["status"], "shortfall")
        self.assertEqual(report["shortfalls_total_tokens"], {
            "eligible_random_pool_before_reserving_filtered": 0,
            "eligible_filtered_pool": 0, "matched_capacity": 12, "exact_budget": 12,
        })

    def test_discrete_shortfall_when_capacity_exceeds_target(self) -> None:
        rows = [row(i, 64, 16, "tier1" if i < 16 else "fail") for i in range(32)]
        report = check.feasibility(rows, set(), {}, target=1_000)
        self.assertEqual(report["max_disjoint_matched_total_tokens_per_arm"], 1024)
        self.assertEqual(report["best_matched_total_tokens_at_or_below_target_per_arm"], 960)
        self.assertEqual(report["shortfalls_total_tokens"]["exact_budget"], 40)
        self.assertEqual(report["seed_plans"], [])

    def test_disjoint_capacity_cannot_count_one_row_twice(self) -> None:
        report = check.feasibility([row(0)], set(), {}, target=10)
        self.assertEqual(report["audit"]["eligible_pass"]["rows"], 1)
        self.assertEqual(report["max_disjoint_matched_total_tokens_per_arm"], 0)
        self.assertEqual(report["status"], "shortfall")

    def test_random_arm_may_include_passing_rows(self) -> None:
        rows = [row(i, status="tier2" if i % 2 else "tier1") for i in range(4)]
        report = check.feasibility(rows, set(), {}, target=20)
        self.assertEqual(len(report["seed_plans"]), 3)
        for plan in report["seed_plans"]:
            self.assertEqual(plan["arms"]["random"]["pass_rows"], 2)
            self.assertEqual(plan["cross_arm_duplicate_rows"], 0)


class AuditTests(unittest.TestCase):
    def test_excludes_every_member_and_reports_overlapping_duplicate_reasons(self) -> None:
        one = row(1)
        rows = [
            one,
            replace(row(2), row_id=one.row_id, decl=one.decl),
            replace(row(3), lean=one.lean.replace(" ", "  ")),
            replace(row(4), statement=one.statement.upper()),
            replace(row(5), response="  " + one.response.replace(" ", "  ")),
            row(6),
        ]
        eligible, report, _ = check.audit_pool(rows, set(), {})
        self.assertEqual(eligible, [row(6)])
        self.assertEqual(report["exclusion_reason_rows"], {"duplicate": 5})
        self.assertEqual(report["duplicate_fields"], {
            name: {"groups": 1, "rows": 2}
            for name in ("id", "mathlib_decl", "lean_statement", "statement", "response")
        })

    def test_exact_and_long_overlap_block_both_input_fields(self) -> None:
        prompt = "one two three four five six seven eight nine ten eleven twelve thirteen"
        heldout = check.Heldout([("question1", prompt.split()), ("question2", ["small", "prompt"])])
        rows = [
            replace(row(1), statement="Small, prompt!"),
            replace(row(2), response=f"preface {prompt} conclusion"),
            replace(row(3), statement="one two three four five six seven eight changed"),
            row(4),
        ]
        eligible, report, hits = check.audit_pool(rows, set(), {"math500": heldout})
        self.assertEqual([x.row_id for x in eligible], ["row-3", "row-4"])
        self.assertEqual(report["input_heldout_overlaps"]["math500"], {
            "exact": {"pool_rows": 1, "heldout_items": 1},
            "ngram13": {"pool_rows": 1, "heldout_items": 1},
            "ngram8": {"pool_rows": 2, "heldout_items": 1},
        })
        self.assertEqual(hits, {"row-3": {"math500": {"question1"}}})

    def test_pilot_unchecked_truncation_and_incomplete_rows_cannot_supply_tokens(self) -> None:
        rows = [
            row(0), row(1, status="unchecked"), replace(row(2), truncated=True),
            replace(row(3), truncated=None), replace(row(4), statement=""),
            replace(row(5), response_tokens=0), row(6, 1025),
            row(7, 1024), row(8, 1024, status="timeout"),
        ]
        eligible, report, _ = check.audit_pool(rows, {row(0).decl}, {})
        self.assertEqual(eligible, rows[-2:])
        self.assertEqual(report["excluded_rows"], 7)
        self.assertEqual(report["exclusion_reason_rows"], {
            "pilot": 1, "unchecked": 1, "truncated_or_unknown": 2, "missing_text": 1,
            "missing_or_invalid_token_counts": 1, "over_context": 1,
        })
        self.assertEqual(report["eligible"]["total_tokens"], 2048)
        self.assertEqual(report["eligible_pass"]["supervised_tokens"], 3)

    def test_selected_lexical_diagnostics_count_rows_and_unique_items(self) -> None:
        phrase = "one two three four five six seven eight"
        heldout = check.Heldout([("q", phrase.split())])
        rows = [replace(row(i), response=f"{phrase} proof {i}") for i in range(4)]
        report = check.feasibility(rows, set(), {"math500": heldout}, 20)
        for plan in report["seed_plans"]:
            for arm in plan["arms"].values():
                self.assertEqual(arm["heldout_ngram8"]["math500"], {"pool_rows": 2, "heldout_items": 1})
                self.assertEqual(arm["heldout_exact_rows"], 0)
                self.assertEqual(arm["heldout_ngram13_rows"], 0)

    def test_input_order_does_not_change_seed_plans(self) -> None:
        rows = [row(i, 10 + i % 2, 3 + i % 2) for i in range(20)]
        first = check.feasibility(rows, set(), {}, target=105)
        second = check.feasibility(list(reversed(rows)), set(), {}, target=105)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "feasible")
        plans = first["seed_plans"]
        self.assertNotEqual(plans[0]["batches"], plans[1]["batches"])
        expected_shapes = {(10, 3), (11, 4)}
        row_shapes = {item.row_id: item.shape for item in rows}
        for plan in plans:
            for batch in plan["batches"]:
                filtered_shapes = [row_shapes[row_id] for row_id in batch["filtered"]]
                random_shapes = [row_shapes[row_id] for row_id in batch["random"]]
                self.assertEqual(filtered_shapes, random_shapes)
                self.assertEqual(set(filtered_shapes), expected_shapes)

    def test_parser_rejects_unknown_status_and_noninteger_token_length(self) -> None:
        for change in ({"roundtrip_lean_status": "passed"}, {"prompt_tokens": True}, {"truncated": "false"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check.parse_row({**export(row(0)), **change})

    def test_duplicate_json_keys_are_invalid(self) -> None:
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            check.json_object(b'{"id":"a","id":"b"}')

    def test_heldout_export_accepts_only_id_and_prompt(self) -> None:
        with self.assertRaisesRegex(ValueError, "exactly id and prompt"):
            check.parse_prompt({"id": "q", "prompt": "short prompt", "extra": "metadata"})


class CommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        temporary = tempfile.TemporaryDirectory(dir=Path.cwd())
        cls.addClassCleanup(temporary.cleanup)
        cls.directory = Path(temporary.name)
        cls.paths = {
            key: cls.directory / f"{key}.jsonl" for key in ("pool", "pilot", *check.HELDOUT_SIZES)
        }
        fixtures = [row(i, 1000, 400, "tier1" if i < 2050 else "fail") for i in range(4100)]
        cls.rows = {item.row_id: item for item in fixtures}
        cls.metadata = {
            **check.PINS, "source_snapshot": "synthetic", "roundtrip_receipt": "synthetic",
            "token_count_receipt": "synthetic", "heldout_receipt": "synthetic",
            "pool_sha256": write_jsonl(cls.paths["pool"], [export(r) for r in cls.rows.values()]),
        }
        cls.pilot_digest = write_jsonl(
            cls.paths["pilot"], [{"mathlib_decl": f"Excluded.decl{i}"} for i in range(200)]
        )
        for name, size in check.HELDOUT_SIZES.items():
            cls.metadata[f"{name}_sha256"] = write_jsonl(
                cls.paths[name], [{"id": str(i), "prompt": f"Unseen task {name} {i}"} for i in range(size)]
            )

    def invoke(self, manifest: dict | None = None, **paths: Path) -> tuple[int, str, str]:
        metadata = self.directory / "manifest.json"
        metadata.write_text(json.dumps(self.metadata if manifest is None else manifest), encoding="utf-8")
        args = ["--manifest", str(metadata)]
        for key, filename in {**self.paths, **paths}.items():
            args.extend((f"--{key}", str(filename)))
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(check, "PILOT_SHA256", self.pilot_digest):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                status = check.main(args)
        return status, stdout.getvalue(), stderr.getvalue()

    def test_full_target_at_all_three_seeds(self) -> None:
        status, stdout, stderr = self.invoke()
        self.assertEqual(status, 0, stderr)
        self.assertLess(len(stdout.encode("utf-8")), 12 * 1024 * 1024)
        report = json.loads(stdout)
        self.assertEqual(report["target_total_tokens_per_arm"], 2_000_000)
        self.assertEqual(report["shortfalls_total_tokens"]["exact_budget"], 0)
        self.assertEqual(report["heldout_prompt_counts"], {"math500": 500, "gsm8k": 1319})
        self.assertEqual(report["audit"]["eligible"]["rows"], 4100)
        self.assertEqual(report["audit"]["eligible_pass"]["rows"], 2050)
        self.assertEqual([plan["seed"] for plan in report["seed_plans"]], [42, 43, 44])
        for plan in report["seed_plans"]:
            self.assertEqual(plan["optimizer_updates_per_arm"], 63)
            self.assertEqual(len(plan["batches"][-1]["filtered"]), 16)
            for arm in ("filtered", "random"):
                ids = [item_id for batch in plan["batches"] for item_id in batch[arm]]
                self.assertEqual(len(ids), 2000)
                self.assertEqual(len(set(ids)), 2000)
                self.assertEqual(sum(self.rows[item_id].shape[0] for item_id in ids), 2_000_000)
                self.assertEqual(sum(self.rows[item_id].shape[1] for item_id in ids), 800_000)
                self.assertEqual(plan["arms"][arm]["duplicate_rows"], 0)
            filtered = {item_id for batch in plan["batches"] for item_id in batch["filtered"]}
            random_ids = {item_id for batch in plan["batches"] for item_id in batch["random"]}
            self.assertTrue(filtered.isdisjoint(random_ids))
            self.assertTrue(all(self.rows[item_id].status in check.PASS for item_id in filtered))
            self.assertEqual(len(plan["batches"]), 63)
            for batch in plan["batches"]:
                shapes = [[self.rows[item_id].shape for item_id in batch[arm]] for arm in ("filtered", "random")]
                self.assertEqual(shapes[0], shapes[1])
                self.assertEqual(sum(s[0] for s in shapes[0]), batch["total_tokens_per_arm"])
                self.assertEqual(sum(s[1] for s in shapes[0]), batch["supervised_tokens_per_arm"])

    def test_shortfall_exit_does_not_emit_batch_plans(self) -> None:
        path = self.directory / "short.jsonl"
        digest = write_jsonl(path, [export(row(0)), export(row(1))])
        status, stdout, stderr = self.invoke({**self.metadata, "pool_sha256": digest}, pool=path)
        self.assertEqual(status, 1, stderr)
        report = json.loads(stdout)
        self.assertEqual(report["status"], "shortfall")
        self.assertEqual(report["shortfalls_total_tokens"]["exact_budget"], 1_999_990)
        self.assertEqual(report["seed_plans"], [])

    def test_tampered_pool_and_pinned_recipe_fail_closed(self) -> None:
        for change, phrase in [
            ({"pool_sha256": "wrong"}, "pool digest mismatch"),
            ({"revision": "changed"}, "manifest revision"),
            ({"schema": True}, "manifest schema"),
        ]:
            with self.subTest(change=change):
                status, stdout, stderr = self.invoke({**self.metadata, **change})
                self.assertEqual((status, stdout), (2, ""))
                self.assertIn(phrase, stderr)

    def test_wrong_pilot_cannot_drop_the_exclusion_gate(self) -> None:
        pilot = self.directory / "wrong-pilot.jsonl"
        write_jsonl(pilot, [{"mathlib_decl": f"Wrong.decl{i}"} for i in range(200)])
        status, stdout, stderr = self.invoke(pilot=pilot)
        self.assertEqual((status, stdout), (2, ""))
        self.assertIn("frozen pilot", stderr)

    def test_missing_or_substituted_heldout_export_fails_closed(self) -> None:
        path = self.directory / "few.jsonl"
        digest = write_jsonl(path, [{"id": "1", "prompt": "synthetic"}])
        status, stdout, stderr = self.invoke({**self.metadata, "math500_sha256": digest}, math500=path)
        self.assertEqual((status, stdout), (2, ""))
        self.assertIn("500 unique", stderr)
        status, stdout, stderr = self.invoke({**self.metadata, "gsm8k_sha256": "wrong"})
        self.assertEqual((status, stdout), (2, ""))
        self.assertIn("gsm8k digest mismatch", stderr)

    def test_duplicate_heldout_ids_fail_even_when_count_matches(self) -> None:
        path = self.directory / "duplicate-heldout.jsonl"
        digest = write_jsonl(path, [{"id": "1", "prompt": f"synthetic {i}"} for i in range(500)])
        status, stdout, stderr = self.invoke({**self.metadata, "math500_sha256": digest}, math500=path)
        self.assertEqual((status, stdout), (2, ""))
        self.assertIn("500 unique", stderr)


if __name__ == "__main__":
    unittest.main()
