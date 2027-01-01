#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import random
import sys
from typing import Iterable

SURVIVOR_STATUSES = frozenset({"tier1", "tier2"})
EXPECTED_N = 200
EXPECTED_SURVIVORS = 167
N_RANDOM = 10_000
SEED_RANDOM = 190101
SEED_CLUSTER = 190102
BIN_METADATA = {
    "rule": "hyndman_fan_type7_on_all_joined_rows_before_survival_comparison",
    "field": "example_chars",
}
LENGTH_FIELDS = ("stmt_chars", "proof_chars", "example_chars", "lean_chars")
PINNED_HASHES = {
    "pairs": "442d11a80702b80363fe8ff1c8811faa265771252fcee360a05d1dc45184daea",
    "status": "e284681814a76fc1fb868a1f2ff5dbd094e6be8bf74c1c216e4ad5175ec69075",
    "survivors": "b175b27e346592cc2cd563ae7279fa71d7e675cd44ed16f8c034feb40301b067",
}
TOKENIZER_NOTE = (
    "Character counts are Unicode code points. This analysis did not measure "
    "per-row tokenizer counts. Published Experiment 13 "
    "aggregates for the 167 survivors remain 71941 total tokens and 30215 "
    "response tokens before end tokens; those aggregates do not cover the 33 "
    "non-survivors."
)


class InputError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise InputError(f"{path}: line {line_no}: {exc}") from exc
    return rows


def module_group(module: str) -> str:
    parts = module.split(".")
    if module.startswith("Mathlib.") and len(parts) >= 2:
        return parts[1]
    return parts[0]


def percentile_type7(values: list[float], p: float) -> float:
    if not values:
        raise InputError("percentile requires at least one value")
    ordered = sorted(values)
    n = len(ordered)
    if n == 1:
        return float(ordered[0])
    h = 1.0 + (n - 1) * p
    lo = math.floor(h)
    hi = math.ceil(h)
    if lo == hi:
        return float(ordered[lo - 1])
    weight = h - lo
    return float(ordered[lo - 1] + weight * (ordered[hi - 1] - ordered[lo - 1]))


def freeze_quartile_edges(example_chars: list[int]) -> dict[str, float]:
    values = [float(x) for x in example_chars]
    return {
        "q25": percentile_type7(values, 0.25),
        "q50": percentile_type7(values, 0.50),
        "q75": percentile_type7(values, 0.75),
    }


def assign_quartile(example_chars: int, edges: dict[str, float]) -> str:
    if example_chars <= edges["q25"]:
        return "q1"
    if example_chars <= edges["q50"]:
        return "q2"
    if example_chars <= edges["q75"]:
        return "q3"
    return "q4"


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        raise InputError("Wilson interval requires a positive denominator")
    phat = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    centre = phat + z2 / (2.0 * n)
    margin = z * math.sqrt((phat * (1.0 - phat) + z2 / (4.0 * n)) / n)
    lo = max(0.0, (centre - margin) / denom)
    hi = min(1.0, (centre + margin) / denom)
    return (lo, hi)


def total_variation(counts_a: Counter, counts_b: Counter) -> float:
    keys = sorted(set(counts_a) | set(counts_b))
    na = sum(counts_a.values())
    nb = sum(counts_b.values())
    if na == 0 or nb == 0:
        raise InputError("total variation requires two non-empty distributions")
    return 0.5 * sum(abs(counts_a[k] / na - counts_b[k] / nb) for k in keys)


def mean(values: Iterable[float]) -> float:
    seq = list(values)
    if not seq:
        raise InputError("mean requires at least one value")
    return sum(seq) / len(seq)


def common_support(counts_a: Counter, counts_b: Counter) -> int:
    return sum(min(counts_a[k], counts_b[k]) for k in sorted(set(counts_a) | set(counts_b)))


def join_rows(pairs: list[dict], status: dict) -> list[dict]:
    if len(pairs) != EXPECTED_N:
        raise InputError(f"expected {EXPECTED_N} pair rows, found {len(pairs)}")
    ids = [row["id"] for row in pairs]
    if len(set(ids)) != EXPECTED_N:
        raise InputError("pair identifiers are not unique")
    if set(status) != set(ids):
        raise InputError("status identifiers do not match pair identifiers")
    decls = [row["mathlib_decl"] for row in pairs]
    if len(set(decls)) != EXPECTED_N:
        raise InputError("Mathlib declaration names are not unique")
    joined = []
    for row in pairs:
        rec = status[row["id"]]
        if row.get("roundtrip_lean_status") != rec.get("status"):
            raise InputError(f"status mismatch for {row['id']}")
        if row.get("roundtrip_round") != rec.get("round"):
            raise InputError(f"round mismatch for {row['id']}")
        stmt = row["theorem_in_words_v2"]
        proof = row["faithful_informal_proof"]
        lean = row["lean_statement"]
        if not isinstance(stmt, str) or not isinstance(proof, str) or not isinstance(lean, str):
            raise InputError(f"missing text fields for {row['id']}")
        item = {
            "id": row["id"],
            "mathlib_decl": row["mathlib_decl"],
            "module": row["module"],
            "module_group": module_group(row["module"]),
            "status": rec["status"],
            "survived": rec["status"] in SURVIVOR_STATUSES,
            "stmt_chars": len(stmt),
            "proof_chars": len(proof),
            "lean_chars": len(lean),
        }
        item["example_chars"] = item["stmt_chars"] + item["proof_chars"]
        joined.append(item)
    return joined


def require_published_survivors(joined: list[dict], survivor_rows: list[dict]) -> list[str]:
    survivor_ids = sorted(row["id"] for row in joined if row["survived"])
    published = sorted(row["id"] for row in survivor_rows)
    if len(survivor_ids) != EXPECTED_SURVIVORS:
        raise InputError(f"expected {EXPECTED_SURVIVORS} survivors, found {len(survivor_ids)}")
    if published != survivor_ids:
        raise InputError("published survivor identifiers do not match the join")
    return survivor_ids


def retention_table(rows: list[dict], key: str) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[str(row[key])].append(row)
    table = []
    for name in sorted(grouped):
        members = grouped[name]
        survived = sum(1 for row in members if row["survived"])
        lo, hi = wilson_interval(survived, len(members))
        table.append({
            "stratum": name,
            "n": len(members),
            "survived": survived,
            "rate": survived / len(members),
            "wilson95": [lo, hi],
        })
    return table


def subset_stats(rows_by_id: dict[str, dict], ids: list[str]) -> dict:
    chosen = [rows_by_id[i] for i in ids]
    return {
        "module_counts": Counter(row["module_group"] for row in chosen),
        "quartile_counts": Counter(row["quartile"] for row in chosen),
        "example_char_counts": Counter(row["example_chars"] for row in chosen),
        "length_totals": {field: sum(row[field] for row in chosen) for field in LENGTH_FIELDS},
    }


def percentile_interval(draws: list[float]) -> list[float]:
    return [percentile_type7(draws, 0.025), percentile_type7(draws, 0.975)]


def length_shift(
    survivor_total: int, pool_total: int, random_totals: list[int], subset_n: int, pool_n: int
) -> dict:
    # A uniform size-matched subset has expected mean equal to the pool mean.
    # Use integer numerators for the tail comparison so ties count as extreme.
    denominator = pool_n * subset_n
    pool_scaled = subset_n * pool_total
    observed = pool_n * survivor_total - pool_scaled
    null = [pool_n * total - pool_scaled for total in random_totals]
    extreme = sum(abs(value) >= abs(observed) for value in null)
    return {
        "observed_surv_minus_random_mean": observed / denominator,
        "random_interval95": percentile_interval([(observed - value) / denominator for value in null]),
        "random_null_interval95": percentile_interval([value / denominator for value in null]),
        "randomization_p_two_sided": (extreme + 1) / (len(null) + 1),
    }


def cluster_bootstrap(rows: list[dict], n_draws: int, seed: int) -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[row["module_group"]].append(row)
    names = sorted(groups)
    rng = random.Random(seed)
    rates = []
    length_diffs = []
    for _ in range(n_draws):
        sampled = []
        for _name in names:
            sampled.extend(groups[rng.choice(names)])
        survived = [row for row in sampled if row["survived"]]
        rates.append(len(survived) / len(sampled))
        if survived:
            length_diffs.append(mean(row["example_chars"] for row in survived) - mean(row["example_chars"] for row in sampled))
    return {
        "n_groups": len(names),
        "n_draws": n_draws,
        "n_length_draws": len(length_diffs),
        "seed": seed,
        "retention_interval95": percentile_interval(rates),
        "example_chars_surv_minus_pool_interval95": percentile_interval(length_diffs),
        "retention_mean": mean(rates),
        "example_chars_surv_minus_pool_mean": mean(length_diffs),
    }


def analyze(
    joined: list[dict],
    edges: dict[str, float],
    n_random: int = N_RANDOM,
    seed_random: int = SEED_RANDOM,
    seed_cluster: int = SEED_CLUSTER,
) -> dict:
    for row in joined:
        row["quartile"] = assign_quartile(row["example_chars"], edges)
    survivors = [row for row in joined if row["survived"]]
    nonsurvivors = [row for row in joined if not row["survived"]]
    rows_by_id = {row["id"]: row for row in joined}
    all_ids = [row["id"] for row in joined]
    surv_ids = [row["id"] for row in survivors]
    pool_modules = Counter(row["module_group"] for row in joined)
    surv_modules = Counter(row["module_group"] for row in survivors)
    observed_tvd = total_variation(surv_modules, pool_modules)
    surv_stats = subset_stats(rows_by_id, surv_ids)
    pool_totals = {field: sum(row[field] for row in joined) for field in LENGTH_FIELDS}

    rng = random.Random(seed_random)
    tvd_draws = []
    random_totals: dict[str, list[int]] = {field: [] for field in LENGTH_FIELDS if field != "lean_chars"}
    quartile_support = []
    exact_support = []
    for _ in range(n_random):
        draw_ids = rng.sample(all_ids, EXPECTED_SURVIVORS)
        stats = subset_stats(rows_by_id, draw_ids)
        tvd_draws.append(total_variation(stats["module_counts"], pool_modules))
        for field, totals in random_totals.items():
            totals.append(stats["length_totals"][field])
        quartile_support.append(common_support(surv_stats["quartile_counts"], stats["quartile_counts"]))
        exact_support.append(common_support(surv_stats["example_char_counts"], stats["example_char_counts"]))

    nonsurv_quartile = Counter(row["quartile"] for row in nonsurvivors)
    nonsurv_exact = Counter(row["example_chars"] for row in nonsurvivors)
    quartile_vs_fail = common_support(surv_stats["quartile_counts"], nonsurv_quartile)
    exact_vs_fail = common_support(surv_stats["example_char_counts"], nonsurv_exact)
    status_counts = Counter(row["status"] for row in joined)
    survived_n = len(survivors)
    lo, hi = wilson_interval(survived_n, len(joined))
    cluster = cluster_bootstrap(joined, n_random, seed_cluster)
    topic_extreme = sum(value >= observed_tvd - 1e-15 for value in tvd_draws)

    return {
        "n_joined": len(joined),
        "n_survivors": survived_n,
        "n_nonsurvivors": len(nonsurvivors),
        "n_modules_exact": len({row["module"] for row in joined}),
        "n_module_groups": len(pool_modules),
        "status_counts": dict(status_counts),
        "survival_rate": survived_n / len(joined),
        "survival_wilson95": [lo, hi],
        "frozen_bins": {**BIN_METADATA, **edges},
        "retention_by_module_group": retention_table(joined, "module_group"),
        "retention_by_quartile": retention_table(joined, "quartile"),
        "topic_tvd_surv_vs_pool": observed_tvd,
        "topic_tvd_random_interval95": percentile_interval(tvd_draws),
        "topic_tvd_randomization_p": (topic_extreme + 1) / (n_random + 1),
        "length_means": {
            "survivors": {
                field: surv_stats["length_totals"][field] / survived_n for field in LENGTH_FIELDS
            },
            "pool": {
                field: pool_totals[field] / len(joined) for field in LENGTH_FIELDS
            },
            "nonsurvivors": {
                field: mean(row[field] for row in nonsurvivors) for field in LENGTH_FIELDS
            },
        },
        **{
            f"{field}_shift": length_shift(
                surv_stats["length_totals"][field], pool_totals[field], totals, survived_n, len(joined)
            )
            for field, totals in random_totals.items()
        },
        "cluster_bootstrap": cluster,
        "common_support": {
            "quartile_surv_vs_nonsurv": quartile_vs_fail,
            "quartile_surv_vs_nonsurv_fraction_of_167": quartile_vs_fail / EXPECTED_SURVIVORS,
            "exact_example_chars_surv_vs_nonsurv": exact_vs_fail,
            "exact_example_chars_surv_vs_nonsurv_fraction_of_167": exact_vs_fail / EXPECTED_SURVIVORS,
            "quartile_surv_vs_random_mean": mean(quartile_support),
            "quartile_surv_vs_random_interval95": percentile_interval(quartile_support),
            "quartile_surv_vs_random_fraction_of_167": mean(quartile_support) / EXPECTED_SURVIVORS,
            "exact_example_chars_surv_vs_random_mean": mean(exact_support),
            "exact_example_chars_surv_vs_random_interval95": percentile_interval(exact_support),
            "exact_example_chars_surv_vs_random_fraction_of_167": mean(exact_support) / EXPECTED_SURVIVORS,
        },
        "n_random_draws": n_random,
        "seed_random": seed_random,
        "character_versus_tokenizer": TOKENIZER_NOTE,
        "published_survivor_token_aggregates": {
            "rows": 167,
            "total_tokens_before_eos": 71941,
            "response_tokens_before_eos": 30215,
            "source": "experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results/manifest_exp13.json",
        },
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", type=Path, required=True)
    parser.add_argument("--status", type=Path, required=True)
    parser.add_argument("--survivors", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bins-out", type=Path)
    parser.add_argument("--n-random", type=int, default=N_RANDOM)
    args = parser.parse_args(argv)
    if args.n_random < 1:
        parser.error("--n-random must be positive")
    return args


def validate_outputs(inputs: list[Path], report: Path, bins: Path) -> None:
    # Resolve relative paths and symlinks, then check for hard-linked aliases.
    protected = [path.resolve() for path in inputs]
    for output in (report, bins):
        target = output.resolve()
        for other in protected:
            if target == other or (target.exists() and other.exists() and target.samefile(other)):
                raise InputError("output paths must be distinct from all inputs and each other")
        protected.append(target)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        got = {
            "pairs": sha256_file(args.pairs),
            "status": sha256_file(args.status),
            "survivors": sha256_file(args.survivors),
        }
        if got != PINNED_HASHES:
            raise InputError(f"input digest mismatch: {got}")
        pairs = load_jsonl(args.pairs)
        status = json.loads(args.status.read_text(encoding="utf-8"))
        survivors = load_jsonl(args.survivors)
        joined = join_rows(pairs, status)
        require_published_survivors(joined, survivors)
        edges = freeze_quartile_edges([row["example_chars"] for row in joined])
        bins_out = args.bins_out or args.out.with_name("frozen_bins.json")
        validate_outputs([args.pairs, args.status, args.survivors], args.out, bins_out)
        bins_out.parent.mkdir(parents=True, exist_ok=True)
        bins_payload = {
            "n_rows": EXPECTED_N,
            "frozen_before_survival_comparison": True,
            **BIN_METADATA,
            **edges,
        }
        bins_out.write_text(json.dumps(bins_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        report = analyze(joined, edges, n_random=args.n_random)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (InputError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
