"""Audit and match two one-pass Mathlib training arms using offline exports."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random
import re
import sys
from typing import TypeVar
import unicodedata


TARGET = 2_000_000
MAX_LENGTH = 1024
ROWS_PER_UPDATE = 32
SEEDS = (42, 43, 44)
PASS = {"tier1", "tier2"}
STATUSES = PASS | {"fail", "timeout", "x_not_compiled", "unchecked"}
HELDOUT_SIZES = {"math500": 500, "gsm8k": 1319}
PILOT_SHA256 = "442d11a80702b80363fe8ff1c8811faa265771252fcee360a05d1dc45184daea"
PINS = {
    "schema": 1,
    "lean": "v4.35.0",
    "mathlib": "v4.35.0",
    "model": "Qwen/Qwen3-4B-Base",
    "revision": "906bfd4b4dc7f14ee4320094d8b41684abff8539",
    "count_recipe": "exp16_separate_prompt_response_before_eos",
}
SHINGLE_SIZES = (8, 13)
Shape = tuple[int, int]
Json = dict[str, object]
T = TypeVar("T")


@dataclass(frozen=True)
class Row:
    row_id: str
    decl: str
    lean: str
    statement: str
    response: str
    prompt_tokens: int
    response_tokens: int
    truncated: bool | None
    status: str

    @property
    def shape(self) -> Shape:
        return (self.prompt_tokens + self.response_tokens + 1, self.response_tokens + 1)


def required_text(obj: Json, key: str) -> str:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value.strip()


def parse_row(obj: Json) -> Row:
    def text_field(key: str) -> str:
        value = obj.get(key, "")
        if not isinstance(value, str):
            raise ValueError(f"{key} must be a string")
        return value.strip()

    def token_count(key: str) -> int:
        value = obj.get(key, 0)
        if type(value) is not int:
            raise ValueError(f"{key} must be an integer")
        return value

    status = text_field("roundtrip_lean_status") or "unchecked"
    if status not in STATUSES:
        raise ValueError("unrecognized roundtrip_lean_status")
    truncated = obj.get("truncated")
    if truncated is not None and type(truncated) is not bool:
        raise ValueError("truncated must be a boolean")
    return Row(
        required_text(obj, "id"), required_text(obj, "mathlib_decl"),
        text_field("lean_statement"), text_field("theorem_in_words_v2"),
        text_field("faithful_informal_proof"),
        token_count("prompt_tokens"), token_count("response_tokens"), truncated, status,
    )


def unique_object(pairs: list[tuple[str, object]]) -> Json:
    obj: Json = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON object key")
        obj[key] = value
    return obj


def json_object(raw: bytes) -> Json:
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    return obj


def read_jsonl(path: Path, parse: Callable[[Json], T]) -> tuple[list[T], str]:
    rows = []
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for line_number, line in enumerate(stream, 1):
            digest.update(line)
            if not line.strip():
                continue
            try:
                rows.append(parse(json_object(line)))
            except (ValueError, TypeError) as exc:
                message = exc.msg if isinstance(exc, json.JSONDecodeError) else str(exc)
                raise ValueError(f"{path.name} line {line_number}: {message}") from exc
    return rows, digest.hexdigest()


def norm_words(text: str) -> list[str]:
    # Same lexical tokenization as the published Experiment 14 screen.
    return re.findall(r"[a-z0-9]+", text.lower())


def shingles(words: list[str], size: int) -> set[tuple[str, ...]]:
    return {tuple(words[i:i + size]) for i in range(len(words) - size + 1)}


def parse_prompt(obj: Json) -> tuple[str, list[str]]:
    if obj.keys() != {"id", "prompt"}:
        raise ValueError("held-out rows require exactly id and prompt")
    words = norm_words(required_text(obj, "prompt"))
    if not words:
        raise ValueError("held-out prompt has no lexical words")
    return required_text(obj, "id"), words


def validate_prompts(name: str, prompts: list[tuple[str, list[str]]]) -> None:
    expected = HELDOUT_SIZES[name]
    if len(prompts) != expected or len({item_id for item_id, _ in prompts}) != expected:
        raise ValueError(f"{name} requires {expected} unique held-out prompt IDs")


class Heldout:
    def __init__(self, prompts: list[tuple[str, list[str]]]) -> None:
        self.exact: dict[str, set[str]] = defaultdict(set)
        self.ngrams: dict[int, dict[tuple[str, ...], set[str]]] = {
            size: defaultdict(set) for size in SHINGLE_SIZES
        }
        for item_id, words in prompts:
            self.exact[" ".join(words)].add(item_id)
            for size, index in self.ngrams.items():
                for gram in shingles(words, size):
                    index[gram].add(item_id)

    def overlaps(self, fields: tuple[str, str]) -> dict[str, set[str]]:
        hits: dict[str, set[str]] = {"exact": set(), "ngram8": set(), "ngram13": set()}
        for field in fields:
            words = norm_words(field)
            hits["exact"].update(self.exact.get(" ".join(words), ()))
            for size, index in self.ngrams.items():
                for gram in shingles(words, size):
                    hits[f"ngram{size}"].update(index.get(gram, ()))
        return hits


def duplicate_keys(row: Row) -> dict[str, str]:
    return {
        "id": row.row_id,
        "mathlib_decl": row.decl,
        "lean_statement": " ".join(row.lean.split()),
        "statement": " ".join(unicodedata.normalize("NFKC", row.statement).casefold().split()),
        "response": " ".join(unicodedata.normalize("NFKC", row.response).casefold().split()),
    }


def inventory(rows: list[Row]) -> dict[str, int]:
    counted = [row for row in rows if row.prompt_tokens > 0 and row.response_tokens > 0]
    return {
        "rows": len(rows),
        "rows_with_token_counts": len(counted),
        "total_tokens": sum(row.shape[0] for row in counted),
        "supervised_tokens": sum(row.shape[1] for row in counted),
    }


def audit_pool(
    rows: list[Row], pilot: set[str], heldouts: dict[str, Heldout],
) -> tuple[list[Row], Json, dict[str, dict[str, set[str]]]]:
    counts = Counter(
        (field, key) for row in rows for field, key in duplicate_keys(row).items() if key
    )
    duplicate_rows: Counter[str] = Counter()
    exclusions: Counter[str] = Counter()
    example_hits: dict[str, dict[str, set[str]]] = {}
    hit_rows: Counter[tuple[str, str]] = Counter()
    hit_items: dict[tuple[str, str], set[str]] = defaultdict(set)
    eligible = []
    for row in rows:
        reasons = set()
        for field, key in duplicate_keys(row).items():
            if counts[field, key] > 1:
                duplicate_rows[field] += 1
                reasons.add("duplicate")
        if row.decl in pilot:
            reasons.add("pilot")
        if not row.lean or not row.statement or not row.response:
            reasons.add("missing_text")
        if min(row.prompt_tokens, row.response_tokens) <= 0:
            reasons.add("missing_or_invalid_token_counts")
        if row.truncated is not False:
            reasons.add("truncated_or_unknown")
        if row.shape[0] > MAX_LENGTH:
            reasons.add("over_context")
        if row.status == "unchecked":
            reasons.add("unchecked")

        short_hits = {}
        for name, heldout in heldouts.items():
            overlaps = heldout.overlaps((row.statement, row.response))
            short_hits[name] = overlaps["ngram8"]
            for method, items in overlaps.items():
                hit_rows[name, method] += bool(items)
                hit_items[name, method].update(items)
            if overlaps["exact"] or overlaps["ngram13"]:
                reasons.add("heldout")
        exclusions.update(reasons)
        if not reasons:
            eligible.append(row)
            if any(short_hits.values()):
                example_hits[row.row_id] = short_hits

    groups: Counter[str] = Counter()
    for (field, _), count in counts.items():
        if count > 1:
            groups[field] += 1
    report = {
        "input": inventory(rows),
        "eligible": inventory(eligible),
        "eligible_pass": inventory([row for row in eligible if row.status in PASS]),
        "input_status_counts": dict(Counter(row.status for row in rows)),
        "eligible_status_counts": dict(Counter(row.status for row in eligible)),
        "excluded_rows": len(rows) - len(eligible),
        "exclusion_reason_rows": dict(exclusions),
        "duplicate_fields": {
            field: {"groups": groups[field], "rows": duplicate_rows[field]}
            for field in ("id", "mathlib_decl", "lean_statement", "statement", "response")
        },
        "input_heldout_overlaps": {
            name: {
                method: {"pool_rows": hit_rows[name, method], "heldout_items": len(hit_items[name, method])}
                for method in ("exact", "ngram13", "ngram8")
            }
            for name in heldouts
        },
    }
    return eligible, report, example_hits


def best_length_counts(capacity: Counter[int], target: int) -> Counter[int]:
    # Binary bundles retain every count from zero up to each length's capacity.
    if sum(length * count for length, count in capacity.items()) <= target:
        return capacity.copy()
    bundles = []
    for length, capacity_at_length in sorted(capacity.items()):
        remaining = min(capacity_at_length, target // length)
        chunk = 1
        while remaining:
            count = min(chunk, remaining)
            bundles.append((length, count))
            remaining -= count
            chunk *= 2

    # Each set bit is a reachable token sum. Checkpoint between blocks, then
    # replay one block at a time to recover counts without retaining every state.
    states = 1
    mask = (1 << (target + 1)) - 1
    checkpoints = []
    block_size = 32
    for start in range(0, len(bundles), block_size):
        block = bundles[start:start + block_size]
        checkpoints.append((block, states))
        for length, count in block:
            states |= (states << (length * count)) & mask
        if states.bit_length() == target + 1:
            break
    remainder = states.bit_length() - 1
    selected: Counter[int] = Counter()
    for block, start_states in reversed(checkpoints):
        if not remainder:
            break
        prefix = [start_states]
        for length, count in block:
            previous = prefix[-1]
            prefix.append(previous | ((previous << (length * count)) & mask))
        for (length, count), previous in zip(reversed(block), reversed(prefix[:-1])):
            if not (previous >> remainder) & 1:
                remainder -= length * count
                selected[length] += count
    if remainder:
        raise RuntimeError("failed to reconstruct the matched token total")
    return selected


def choose_shapes(capacity: dict[Shape, int], target: int) -> dict[Shape, int]:
    by_length: Counter[int] = Counter()
    for (length, _), count in capacity.items():
        by_length[length] += count
    remaining = best_length_counts(by_length, target)
    chosen = {}
    for shape, capacity_at_shape in sorted(capacity.items()):
        length, _ = shape
        count = min(capacity_at_shape, remaining[length])
        if count:
            chosen[shape] = count
            remaining[length] -= count
    return chosen


def seed_plan(
    strata: dict[Shape, list[Row]], chosen: dict[Shape, int], seed: int,
    heldout_names: tuple[str, ...], short_hits: dict[str, dict[str, set[str]]],
) -> Json:
    rng = random.Random(seed)
    pairs = []
    for shape, count in chosen.items():
        rows = sorted(strata[shape], key=lambda row: row.row_id)
        filtered = rng.sample([row for row in rows if row.status in PASS], count)
        selected_ids = {row.row_id for row in filtered}
        random_rows = rng.sample([row for row in rows if row.row_id not in selected_ids], count)
        pairs.extend(zip(filtered, random_rows))
    rng.shuffle(pairs)
    filtered_ids = {a.row_id for a, _ in pairs}
    random_ids = {b.row_id for _, b in pairs}
    cross_arm_duplicates = len(filtered_ids & random_ids)
    if cross_arm_duplicates or len(filtered_ids) != len(pairs) or len(random_ids) != len(pairs):
        raise RuntimeError("matched sample contains repeated rows")
    if any(a.shape != b.shape or a.status not in PASS for a, b in pairs):
        raise RuntimeError("matched sample violates shape or filter eligibility")
    batches = []
    for start in range(0, len(pairs), ROWS_PER_UPDATE):
        batch = pairs[start:start + ROWS_PER_UPDATE]
        batches.append({
            "filtered": [a.row_id for a, _ in batch],
            "random": [b.row_id for _, b in batch],
            "total_tokens_per_arm": sum(a.shape[0] for a, _ in batch),
            "supervised_tokens_per_arm": sum(a.shape[1] for a, _ in batch),
        })

    arms = {}
    for name, index in (("filtered", 0), ("random", 1)):
        rows = [pair[index] for pair in pairs]
        arms[name] = {
            **inventory(rows),
            "pass_rows": sum(row.status in PASS for row in rows),
            "duplicate_rows": len(rows) - len({row.row_id for row in rows}),
            "heldout_exact_rows": 0,
            "heldout_ngram13_rows": 0,
            "heldout_ngram8": {
                heldout: {
                    "pool_rows": sum(bool(short_hits.get(row.row_id, {}).get(heldout)) for row in rows),
                    "heldout_items": len({
                        item for row in rows for item in short_hits.get(row.row_id, {}).get(heldout, ())
                    }),
                }
                for heldout in heldout_names
            },
        }
    return {
        "seed": seed, "optimizer_updates_per_arm": len(batches),
        "cross_arm_duplicate_rows": cross_arm_duplicates, "arms": arms, "batches": batches,
    }


def feasibility(
    rows: list[Row], pilot: set[str], heldouts: dict[str, Heldout], target: int = TARGET,
) -> Json:
    eligible, audit, short_hits = audit_pool(rows, pilot, heldouts)
    strata: dict[Shape, list[Row]] = defaultdict(list)
    for row in eligible:
        strata[row.shape].append(row)
    capacity = {
        shape: min(sum(row.status in PASS for row in members), len(members) // 2)
        for shape, members in strata.items()
    }
    chosen = choose_shapes(capacity, target)
    matched = sum(shape[0] * count for shape, count in chosen.items())
    unbounded = sum(shape[0] * count for shape, count in capacity.items())
    available = inventory(eligible)["total_tokens"]
    passing = inventory([row for row in eligible if row.status in PASS])["total_tokens"]
    return {
        "status": "feasible" if matched == target else "shortfall",
        "target_total_tokens_per_arm": target,
        "max_disjoint_matched_total_tokens_per_arm": unbounded,
        "best_matched_total_tokens_at_or_below_target_per_arm": matched,
        "best_matched_supervised_tokens_per_arm": sum(shape[1] * count for shape, count in chosen.items()),
        "shortfalls_total_tokens": {
            "eligible_random_pool_before_reserving_filtered": max(0, target - available),
            "eligible_filtered_pool": max(0, target - passing),
            "matched_capacity": max(0, target - unbounded),
            "exact_budget": target - matched,
        },
        "matched_shape_counts": [
            {"total_tokens": length, "supervised_tokens": supervised, "rows_per_arm": count}
            for (length, supervised), count in chosen.items()
        ],
        "audit": audit,
        "seed_plans": [
            seed_plan(strata, chosen, seed, tuple(heldouts), short_hits) for seed in SEEDS
        ] if matched == target else [],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("manifest", "pool", "pilot", *HELDOUT_SIZES):
        parser.add_argument(f"--{argument}", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        manifest_bytes = args.manifest.read_bytes()
        manifest = json_object(manifest_bytes)
        for field, expected in PINS.items():
            value = manifest.get(field)
            if type(value) is not type(expected) or value != expected:
                raise ValueError(f"manifest {field} differs from the frozen input contract")
        for field in ("source_snapshot", "roundtrip_receipt", "token_count_receipt", "heldout_receipt"):
            required_text(manifest, field)
        rows, pool_digest = read_jsonl(args.pool, parse_row)
        if manifest.get("pool_sha256") != pool_digest:
            raise ValueError("pool digest mismatch")
        pilot, pilot_digest = read_jsonl(args.pilot, lambda obj: required_text(obj, "mathlib_decl"))
        if pilot_digest != PILOT_SHA256 or len(pilot) != 200 or len(set(pilot)) != 200:
            raise ValueError("pilot exclusion input differs from the 200 declarations in the frozen pilot")
        heldouts = {}
        input_digests = {
            "manifest": hashlib.sha256(manifest_bytes).hexdigest(),
            "pool": pool_digest,
            "pilot": pilot_digest,
        }
        for name in HELDOUT_SIZES:
            prompts, digest = read_jsonl(getattr(args, name), parse_prompt)
            validate_prompts(name, prompts)
            if manifest.get(f"{name}_sha256") != digest:
                raise ValueError(f"{name} digest mismatch")
            heldouts[name] = Heldout(prompts)
            input_digests[name] = digest
        report = feasibility(rows, set(pilot), heldouts)
        report["input_sha256"] = input_digests
        report["heldout_prompt_counts"] = HELDOUT_SIZES
    except (OSError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    json.dump(report, sys.stdout, sort_keys=True, separators=(",", ":"))
    print()
    return 0 if report["status"] == "feasible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
