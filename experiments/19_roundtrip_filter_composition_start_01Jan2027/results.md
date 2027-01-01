# Round-trip filter composition results (01-01-2027)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/19_roundtrip_filter_composition_start_01Jan2027/results.md>

**Status:** retrospective analysis complete on the reused 200-row pilot (01-01-2027). Coordinator QA pending.
**Last updated:** 01-01-2027 13:04 CST

The historical join reproduces 167/200 survivors. On this reused pilot, survivor statement and proof character lengths are compatible with a size-matched random 167-subset. Topic mix is farther from the 200-row pool than most random subsets. Quartile matching keeps most of a random subset; exact character matching keeps less. These are descriptive composition measurements, not a reasoning result.

## Phase table

| Phase | Status |
|---|---|
| Preregistration | DONE (commit `7a7e657`) |
| Join gate and 167/200 reproduction | DONE |
| Frozen bins, retention, composition, length shifts, cluster sensitivity, common support | DONE |
| Training, held-out scoring, enlarged Mathlib pool | OUT OF SCOPE |

## Scientific outcomes

Estimand: among the 200 historical public Mathlib v4.35.0 pilot declarations, compare the Lean-checked survivors with size-matched random 167-subsets of the same 200. Denominator for survival is 200 joined rows. Uncertainty uses Wilson intervals for rates, 10,000 declaration-level random subsets with seed 190101, and 10,000 module-group cluster draws with seed 190102. Source files and SHA-256 digests are those frozen in the [preregistration](PREREG.md). Full machine-readable output is in [`results/composition_report.json`](results/composition_report.json). Frozen quartile edges are in [`results/frozen_bins.json`](results/frozen_bins.json).

### Reproduction

The join of `pairs_v2.jsonl` to `roundtrip_status.json` yields 200 unique identifiers, 200 unique declarations, matching status and round fields, and 167 survivors, identical to `pairs_v2_survivors.jsonl`. Status counts are tier1 116, tier2 51, fail 29, timeout 3, x_not_compiled 1. Survival is 167/200 = 0.835, Wilson 95% interval [0.777, 0.880], matching the published 83.5% [77.7%, 88.0%] receipt. There are 189 exact modules and 27 frozen module groups. Four rows sit under `Mathlib.Basic.*` and therefore form the frozen `Basic` group.

### Retention by frozen length quartile

Quartile edges on all 200 `example_chars` values, computed before the survival comparison: q25 = 984.75, q50 = 1254.0, q75 = 1632.5.

| Quartile | Survived / n | Rate [Wilson 95%] |
|---|---:|---|
| q1 (`example_chars` <= 984.75) | 42/50 | 0.840 [0.715, 0.917] |
| q2 | 47/51 | 0.922 [0.815, 0.969] |
| q3 | 41/49 | 0.837 [0.710, 0.915] |
| q4 (`example_chars` > 1632.5) | 37/50 | 0.740 [0.604, 0.841] |

The longest quartile has the lowest point retention. This table is descriptive. No quartile test was a preregistered decision contrast.

### Topic composition versus a size-matched random subset

Total variation distance between the survivor module-group distribution and the 200-row pool is 0.0787. On 10,000 random 167-subsets the same distance has interval [0.0452, 0.0797] and one-sided randomization p-val=0.0311 (plus-one correction; null: survival independent of module group). The observed distance lies inside that 95% interval and above most random draws.

Largest descriptive share shifts, survivors versus the pool: CategoryTheory 14/167 = 8.4% versus 14/200 = 7.0%; Topology 12/167 = 7.2% versus 12/200 = 6.0%; Probability 4/167 = 2.4% versus 8/200 = 4.0%; Tactic 3/167 = 1.8% versus 6/200 = 3.0%. Several groups have n < 8, so group-level rates are unstable. Retention by group is in the JSON report.

### Length shifts in characters

Character counts are Unicode code points of `theorem_in_words_v2`, `faithful_informal_proof`, and their sum. They are not tokenizer counts.

| Length | Survivor mean | Pool mean | Non-survivor mean | Survivor minus random-subset mean [random 95%] | Randomization p |
|---|---:|---:|---:|---|---|
| Statement characters | 742.71 | 756.85 | 828.39 | -14.19 [-34.32, 7.34] | 0.513 |
| Proof characters | 561.14 | 572.00 | 626.91 | -10.92 [-25.75, 4.61] | 0.510 |
| Example characters | 1303.85 | 1328.84 | 1455.30 | -25.10 [-55.20, 6.29] | 0.503 |

All three length-shift intervals include zero. Non-survivors are longer on average, but the size-matched comparison does not separate the survivor means from random 167-subsets of this reused pool.

Published Experiment 13 aggregates for the same 167 survivors remain 71,941 total tokens and 30,215 response tokens before end tokens, or 430.78 total and 180.93 response tokens per survivor row. Those token aggregates cannot be compared with the 33 non-survivors here. Per-row tokenizer counts for all 200 rows are unmeasured: the pinned `Qwen/Qwen3-4B-Base` revision `906bfd4b4dc7f14ee4320094d8b41684abff8539` tokenizer is not present locally, and this assignment did not download it.

### Module-cluster sensitivity

Resampling the 27 module groups with replacement gives retention 0.834 [0.769, 0.894] and survivor-minus-pool mean example-character difference -24.41 [-60.46, 11.45]. The length-shift interval includes zero. Exact-module clustering is weak: 189 modules cover 200 declarations. The cluster interval addresses Mathlib-area grouping inside this pilot. It does not create a new Mathlib sample.

### Common support after length matching

| Match | Support | Fraction of 167 |
|---|---|---:|
| Quartile, survivors vs 33 non-survivors | 33 | 0.198 |
| Exact `example_chars`, survivors vs non-survivors | 7 | 0.042 |
| Quartile, survivors vs random 167-subsets | mean 160.61 [156, 165] | 0.962 |
| Exact `example_chars`, survivors vs random 167-subsets | mean 140.39 [137, 144] | 0.841 |

A filtered-versus-random comparison on this 200-row pilot would keep most rows after quartile matching and about 140 of 167 after exact character matching. Matching survivors to non-survivors leaves little exact-length support because only 33 rows failed the filter. Experiment 18 still excludes all 200 of these declarations from any later training pool.

## Failed assumptions and unmeasured dependencies

Declaration-level randomization treats the 200 rows as exchangeable. Shared module, writer batch, or missing definition can break that assumption; the module-group bootstrap is the planned sensitivity check. "Not proved" remains distinct from "wrong". Informal proofs were not Lean-checked. Character length is a proxy for token length. The sample is the reused public pilot, so no confirmatory claim is made about filtering or natural-language math. Held-out MATH-500 and GSM8K items were not read.

## Implementation tests

`python3 -B -m unittest discover -s experiments/19_roundtrip_filter_composition_start_01Jan2027 -p 'test_*.py' -v` passed 11/11 tests on Python 3.11. The tests cover module grouping, character-versus-token distinction, type-7 quartile edges, join failure on status mismatch, the tier1+tier2 survivor rule, total variation and common support, Wilson intervals, deterministic size-matched draws, loss of exact-length support on a separated fixture, fail-closed digest mismatch, and the historical 167/200 join with pinned digests.

## Remaining gate

This composition check does not supply the enlarged Mathlib pool required by Experiment 18. The next training comparison still needs an authorized v4.35.0 export, a frozen round-trip receipt, independently verified pinned tokenizer counts, and verified question-only exports, with these 200 pilot declarations excluded. No eligibility gate was relaxed.

**TLDR-end:** [lean4ai: exp19_filter_composition] Reproduced 167/200; length shifts match a size-matched random subset; topic distance is elevated on this reused pilot; Experiment 18's pool gate remains.
