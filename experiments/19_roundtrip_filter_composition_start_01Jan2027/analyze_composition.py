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
PINNED_HASHES = {
    "pairs": "442d11a80702b80363fe8ff1c8811faa265771252fcee360a05d1dc45184daea",
    "status": "e284681814a76fc1fb868a1f2ff5dbd094e6be8bf74c1c216e4ad5175ec69075",
    "survivors": "b175b27e346592cc2cd563ae7279fa71d7e675cd44ed16f8c034feb40301b067",
}
TOKENIZER_NOTE = (
    "Character counts are Unicode code points. Per-row tokenizer counts are "
    "unmeasured because the pinned Qwen/Qwen3-4B-Base tokenizer is not present "
    "locally and this assignment does not download it. Published Experiment 13 "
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
        "rule": "hyndman_fan_type7_on_all_joined_rows_before_survival_comparison",
        "field": "example_chars",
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
        "stmt_chars": mean(row["stmt_chars"] for row in chosen),
        "proof_chars": mean(row["proof_chars"] for row in chosen),
        "example_chars": mean(row["example_chars"] for row in chosen),
        "lean_chars": mean(row["lean_chars"] for row in chosen),
    }


def randomization_p(observed: float, draws: list[float], larger_is_extreme: bool) -> float:
    if larger_is_extreme:
        extreme = sum(1 for value in draws if value >= observed - 1e-15)
    else:
        extreme = sum(1 for value in draws if abs(value) >= abs(observed) - 1e-15)
    return (extreme + 1) / (len(draws) + 1)


def percentile_interval(draws: list[float]) -> list[float]:
    ordered = sorted(draws)
    return [percentile_type7(ordered, 0.025), percentile_type7(ordered, 0.975)]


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
        else:
            length_diffs.append(0.0)
    return {
        "n_groups": len(names),
        "n_draws": n_draws,
        "seed": seed,
        "retention_interval95": percentile_interval(rates),
        "example_chars_surv_minus_pool_interval95": percentile_interval(length_diffs),
        "retention_mean": mean(rates),
        "example_chars_surv_minus_pool_mean": mean(length_diffs),
    }


def analyze(joined: list[dict], n_random: int = N_RANDOM, seed_random: int = SEED_RANDOM, seed_cluster: int = SEED_CLUSTER) -> dict:
    edges = freeze_quartile_edges([row["example_chars"] for row in joined])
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
    pool_example = mean(row["example_chars"] for row in joined)
    pool_stmt = mean(row["stmt_chars"] for row in joined)
    pool_proof = mean(row["proof_chars"] for row in joined)

    rng = random.Random(seed_random)
    tvd_draws = []
    stmt_diffs = []
    proof_diffs = []
    example_diffs = []
    quartile_support = []
    exact_support = []
    for _ in range(n_random):
        draw_ids = rng.sample(all_ids, EXPECTED_SURVIVORS)
        stats = subset_stats(rows_by_id, draw_ids)
        tvd_draws.append(total_variation(stats["module_counts"], pool_modules))
        stmt_diffs.append(surv_stats["stmt_chars"] - stats["stmt_chars"])
        proof_diffs.append(surv_stats["proof_chars"] - stats["proof_chars"])
        example_diffs.append(surv_stats["example_chars"] - stats["example_chars"])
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

    def shift_block(observed: float, draws: list[float]) -> dict:
        return {
            "observed_surv_minus_random_mean": observed,
            "random_interval95": percentile_interval(draws),
            "randomization_p_two_sided": randomization_p(observed, draws, larger_is_extreme=False),
        }

    return {
        "n_joined": len(joined),
        "n_survivors": survived_n,
        "n_nonsurvivors": len(nonsurvivors),
        "n_modules_exact": len({row["module"] for row in joined}),
        "n_module_groups": len(pool_modules),
        "status_counts": dict(status_counts),
        "survival_rate": survived_n / len(joined),
        "survival_wilson95": [lo, hi],
        "frozen_bins": edges,
        "retention_by_module_group": retention_table(joined, "module_group"),
        "retention_by_quartile": retention_table(joined, "quartile"),
        "topic_tvd_surv_vs_pool": observed_tvd,
        "topic_tvd_random_interval95": percentile_interval(tvd_draws),
        "topic_tvd_randomization_p": randomization_p(observed_tvd, tvd_draws, larger_is_extreme=True),
        "length_means": {
            "survivors": {
                "stmt_chars": surv_stats["stmt_chars"],
                "proof_chars": surv_stats["proof_chars"],
                "example_chars": surv_stats["example_chars"],
                "lean_chars": surv_stats["lean_chars"],
            },
            "pool": {
                "stmt_chars": pool_stmt,
                "proof_chars": pool_proof,
                "example_chars": pool_example,
                "lean_chars": mean(row["lean_chars"] for row in joined),
            },
            "nonsurvivors": {
                "stmt_chars": mean(row["stmt_chars"] for row in nonsurvivors),
                "proof_chars": mean(row["proof_chars"] for row in nonsurvivors),
                "example_chars": mean(row["example_chars"] for row in nonsurvivors),
                "lean_chars": mean(row["lean_chars"] for row in nonsurvivors),
            },
        },
        "stmt_chars_shift": shift_block(mean(stmt_diffs), stmt_diffs),
        "proof_chars_shift": shift_block(mean(proof_diffs), proof_diffs),
        "example_chars_shift": shift_block(mean(example_diffs), example_diffs),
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
    parser.add_argument("--skip-hash-check", action="store_true")
    parser.add_argument("--n-random", type=int, default=N_RANDOM)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        if not args.skip_hash_check:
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
        report = analyze(joined, n_random=args.n_random)
        bins_out = args.bins_out or args.out.with_name("frozen_bins.json")
        bins_out.parent.mkdir(parents=True, exist_ok=True)
        bins_payload = {
            "n_rows": EXPECTED_N,
            "frozen_before_survival_comparison": True,
            **report["frozen_bins"],
        }
        bins_out.write_text(json.dumps(bins_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (InputError, OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
