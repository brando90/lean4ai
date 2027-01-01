# Round-trip filter composition results (01-01-2027)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/19_roundtrip_filter_composition_start_01Jan2027/results.md>

**As of 01-01-2027.** Retrospective analysis complete on the reused 200-row pilot. The initial review was followed by four independent Codex reviews of [060a629](https://github.com/brando90/lean4ai/commit/060a629a192700e5d7373d8e5cba291f3d4278a8).

The historical join reproduces 167/200 survivors. Their topic mix is farther from the 200-row pool than most random subsets of size 167. The statement and proof character-length shifts fall within the corresponding random-subset reference ranges. Quartile matching yields about 161 pairs and exact character matching yields about 140 pairs against a random subset, including declarations shared by both sets. The analysis describes composition in this pilot.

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

Total variation distance between the survivor module-group distribution and the 200-row pool is 0.0787. This distance is half the sum of absolute differences in group shares. The central 95% range across 10,000 random 167-subsets is [0.0452, 0.0797]. The upper-tail randomization p-value is 0.0311 with the plus-one correction, under the null that survival is independent of module group. The observed distance falls inside the central reference range. Its upper-tail probability is between 2.5% and 5%, so these two observations agree.

**Decision clarification, 01-01-2027.** The [original decision rule](PREREG.md#decision-rule-for-this-retrospective-check) mentions including the null without specifying a value for topic distance. Under random selection, group counts must be integers. The smallest attainable distance across the 27 groups is 739/33,400, about 0.02213. Even a random sample cannot yield zero. We therefore report both the central reference range and the prespecified share of distances at least as large as observed. Neither inclusion in this range nor an inconclusive length test establishes equivalence. We did not specify an equivalence margin and make no claim of composition neutrality.

**Post hoc check, 01-01-2027.** [An exact count](test_composition.py) of all size-167 subsets gives an upper-tail probability of 0.03139. It weights each allocation by the number of subsets with those group counts. Excluding the 14 CategoryTheory declarations, all of which survived, gives 153 survivors among 186 and an upper-tail probability of 0.08133. This sensitivity to the group composition limits the interpretation of the association.

Largest descriptive share shifts, survivors versus the pool: CategoryTheory 14/167 = 8.4% versus 14/200 = 7.0%; Topology 12/167 = 7.2% versus 12/200 = 6.0%; Probability 4/167 = 2.4% versus 8/200 = 4.0%; Tactic 3/167 = 1.8% versus 6/200 = 3.0%. Several groups have n < 8, so group-level rates are unstable. Retention by group is in the JSON report.

### Length shifts in characters

Character counts are Unicode code points of `theorem_in_words_v2`, `faithful_informal_proof`, and their sum. They are not tokenizer counts.

| Length | Survivor mean | Pool mean | Non-survivor mean | Survivor minus expected random-subset mean [95% comparison range] | Randomization p |
|---|---:|---:|---:|---|---|
| Statement characters | 742.71 | 756.85 | 828.39 | -14.14 [-34.32, 7.34] | 0.181 |
| Proof characters | 561.14 | 572.00 | 626.91 | -10.85 [-25.75, 4.61] | 0.166 |
| Example characters | 1303.85 | 1328.84 | 1455.30 | -24.99 [-55.20, 6.29] | 0.109 |

The expected mean of a uniform size-matched subset equals the full-pool mean. The comparison range holds the survivor mean fixed and varies the random subset. For the two-sided p-value, the null is that survival is independent of the measured length. It compares the absolute survivor-minus-pool shift with absolute random-subset-minus-pool shifts and applies the plus-one correction. All three comparison ranges include zero. Non-survivors are longer on average, and the randomization contrasts leave the length association uncertain.

Published Experiment 13 aggregates for the same 167 survivors are 71,941 total tokens and 30,215 response tokens before end tokens, or 430.78 total and 180.93 response tokens per survivor row. Per-row counts under the pinned tokenizer and aggregate counts for the 33 non-survivors are unmeasured.

### Module-cluster sensitivity

Resampling the 27 Mathlib-area groups with replacement gives a retention point estimate of 0.835 with a 95% percentile interval of [0.769, 0.894] and an example-length shift of -24.99 characters with an interval of [-60.46, 11.45]. All 10,000 draws had survivors. These intervals show sensitivity to resampling areas within this pilot. The topic-distance p-value uses declaration-level randomization, so cluster robustness of the topic association is unmeasured.

### Common support after length matching

| Match | Support | Fraction of 167 |
|---|---|---:|
| Quartile, survivors vs 33 non-survivors | 33 | 0.198 |
| Exact `example_chars`, survivors vs non-survivors | 7 | 0.042 |
| Quartile, survivors vs random 167-subsets | mean 160.61 [156, 165] | 0.962 |
| Exact `example_chars`, survivors vs random 167-subsets | mean 140.39 [137, 144] | 0.841 |

The random reference can contain the same declarations as the survivor set. Their expected identity overlap is `167 × 167 / 200 = 139.45` rows, close to the mean exact-character support of 140.39. Two size-167 sets cannot be disjoint in this pool. Against the 33 distinct non-survivors, quartile matching supports all 33 and exact character matching supports 7 of 33 (21.2%). The Wave 6 support counts do not establish support for Experiment 18's disjoint, exact tokenizer-length match.

## Failed assumptions and unmeasured dependencies

Declaration-level randomization treats the 200 rows as exchangeable. Shared module, writer batch, or missing definition can break that assumption. The recorded status measures whether the pipeline established statement equivalence. It leaves fidelity of unproved statements and of the informal proofs unresolved. Character length is a proxy for token length. This reused public pilot gives descriptive evidence only, with no training or held-out access.

## Review corrections

The review reproduced the join, retention, topic distance, length distributions, cluster intervals and matching support directly from the pinned inputs. It corrected the length randomization test to use a pool-centered null and the exact expected random-subset mean. The topic-tail rule in the preregistration is an upper-tail test, despite being labeled two-sided there. The preregistration remains unchanged.

**Write-order deviation, 01-01-2027.** [The initial run](https://github.com/brando90/lean4ai/blob/473d35a303dd009a7d1780c4d57ac4596cca6582/experiments/19_roundtrip_filter_composition_start_01Jan2027/analyze_composition.py#L396-L404) computed the edges in memory before comparison but wrote `frozen_bins.json` afterward, contrary to the plan. Its metadata flag alone cannot verify the write order. [The corrected implementation](https://github.com/brando90/lean4ai/blob/060a629a192700e5d7373d8e5cba291f3d4278a8/experiments/19_roundtrip_filter_composition_start_01Jan2027/analyze_composition.py#L401-L402) writes the file first. Its bytes and all three edges (984.75, 1254.0 and 1632.5 characters) are unchanged from the initial run. The write-order correction leaves the estimates unchanged.

## Implementation tests

`python3 -B -m unittest discover -s experiments/19_roundtrip_filter_composition_start_01Jan2027 -p 'test_*.py' -v` passed 16/16 tests on Python 3.11.6. The tests cover the historical 167/200 join, rejection of a digest mismatch, Unicode character counts, the length null on an enumerable fixture, writing the bins before comparison, rejection of aliased output paths, exact topic-distance probabilities and cluster draws with no survivors.

Two full reproductions with Python hash seeds 1 and 808 each matched both JSON artifacts byte-for-byte. A regression check using the frozen Experiment 18 exclusion code rejected 200/200 synthetic candidates carrying the pilot declarations and retained an unrelated synthetic control. The check used no held-out prompts.

## Remaining gate

This composition check does not supply the enlarged Mathlib pool required by Experiment 18. The next training comparison still needs an authorized v4.35.0 export, a frozen round-trip receipt, independently verified pinned tokenizer counts, and verified question-only exports, with these 200 pilot declarations excluded. No eligibility gate was relaxed.

**TLDR-end:** [lean4ai: exp19_filter_composition] The join reproduced 167/200 survivors. Length shifts are compatible with random selection. Topic distance is near the upper end of the random reference range on this reused pilot. Experiment 18 still needs an independent pool.
