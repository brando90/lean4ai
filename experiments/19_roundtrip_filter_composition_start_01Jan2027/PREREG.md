# Does round-trip filtering change which mathematics survives? (01-01-2027)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/19_roundtrip_filter_composition_start_01Jan2027/PREREG.md>

**As of 01-01-2027.** This plan precedes any composition, retention, length-shift or common-support measurement on the historical pilot. The published 167/200 survival count and Experiment 06 stub-exposure result informed the question. Source snapshot `b90e091df60c88a424dbd3f88a6122cffd39b675`.

## Question and scope

The joint paper asks whether training on informalized Lean proofs, including a Lean-checked fidelity filter, improves natural-language math. Experiment 18 asks whether one Mathlib pool can supply matched filtered and random arms. This experiment asks a prior composition question on the already published 200-declaration Mathlib v4.35.0 pilot: after the statement round-trip filter, do the surviving rows differ from a size-matched random subset of the same 200 in topic mix or statement and proof length?

Use only the historical public pilot rows. Keep all 200 declarations excluded from Experiment 18. Do not train, do not read MATH-500 or GSM8K items, and do not score held-out outcomes. This reused sample cannot support a confirmatory claim about filtering or reasoning.

## Inputs and join gate

| File | SHA-256 |
|---|---|
| `experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2.jsonl` | `442d11a80702b80363fe8ff1c8811faa265771252fcee360a05d1dc45184daea` |
| `experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/roundtrip_status.json` | `e284681814a76fc1fb868a1f2ff5dbd094e6be8bf74c1c216e4ad5175ec69075` |
| `experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2_survivors.jsonl` | `b175b27e346592cc2cd563ae7279fa71d7e675cd44ed16f8c034feb40301b067` |

Join `pairs_v2.jsonl` to `roundtrip_status.json` on `id`. Require 200 unique identifiers in both files, identical status and round fields, and 200 unique Mathlib declaration names. A survivor is a joined row whose status is `tier1` or `tier2`. Fail closed unless that rule yields exactly 167 survivors and the published survivor file contains the same 167 identifiers. Status values `fail`, `timeout` and `x_not_compiled` are non-survivors. "Not proved" remains distinct from "wrong".

## Frozen grouping and length bins

Freeze these rules before any survival comparison.

- **Module group.** If `module` starts with `Mathlib.`, the group is the second dotted component; otherwise the group is the first component. Exact `module` strings are a finer cluster label only.
- **Character lengths.** Count Unicode code points with Python `len`. Primary fields: `theorem_in_words_v2` (`stmt_chars`), `faithful_informal_proof` (`proof_chars`), `lean_statement` (`lean_chars`), and `example_chars = stmt_chars + proof_chars`. Character counts are not tokenizer counts.
- **Length bins.** After the join gate, compute the 25th, 50th and 75th percentiles of `example_chars` on all 200 rows with the Hyndman-Fan type 7 rule (linear interpolation; NumPy default). Assign quartile 1 as `example_chars <= q25`, quartile 2 as `q25 < example_chars <= q50`, quartile 3 as `q50 < example_chars <= q75`, and quartile 4 as `example_chars > q75`. Write the edges to `results/frozen_bins.json` before comparing survivors with any random subset. Do not retune edges after seeing retention or composition.
- **Tokenizer counts.** The pinned Experiment 16 tokenizer is `Qwen/Qwen3-4B-Base` revision `906bfd4b4dc7f14ee4320094d8b41684abff8539`, with separate prompt and response encoding and no special tokens. If that tokenizer is not already present locally, do not download it. Mark per-row tokenizer counts unmeasured. Published Experiment 13 aggregates for the 167 survivors remain 71,941 total tokens and 30,215 response tokens before end tokens. Those aggregates do not describe the 33 non-survivors.

## Estimands, denominators and comparisons

The analysis population is the 200 joined historical pilot declarations. The filtered set is the 167 survivors. The size-matched reference is a uniform random subset of 167 declarations from the same 200, drawn without replacement.

Prespecified quantities:

1. **Reproduction.** Survival 167/200 with a Wilson 95% interval, plus status counts 116/51/29/3/1 if the join matches the published receipt.
2. **Retention.** Survival rate overall and inside each frozen module group and length quartile, each with a Wilson 95% interval. Denominator is the number of the 200 rows in that stratum.
3. **Topic composition.** Module-group distribution of the 167 survivors versus the 200-row pool, summarized by total variation distance. Compare the observed distance with the distribution of the same distance on 10,000 size-matched random 167-subsets, seed `190101`. Report the two-sided randomization p-value as the share of draws whose distance is at least the observed distance, with the usual plus-one correction.
4. **Length shifts.** Mean `stmt_chars`, `proof_chars` and `example_chars` for survivors minus the corresponding mean on size-matched random 167-subsets. Use the same 10,000 draws and seed. Report the observed difference, the 2.5th and 97.5th percentiles of the random-subset differences, and the two-sided randomization p-value with plus-one correction.
5. **Module-cluster sensitivity.** Resample module groups with replacement, keeping every declaration in a sampled group, for 10,000 draws with seed `190102`. Report 95% percentile intervals for overall retention and for the survivor-minus-pool mean `example_chars` difference. This interval addresses clustering of declarations inside Mathlib areas. It does not create a new Mathlib sample.
6. **Common support after length matching.** Using the frozen quartiles, and separately using exact `example_chars` values:
   - survivors versus the 33 non-survivors: `sum min(n_surv, n_nonsurv)` and the retained fraction of 167;
   - survivors versus size-matched random 167-subsets: mean over the 10,000 draws of `sum min(n_surv, n_rand)`, and the retained fraction of 167.

A length-matched filtered-versus-random comparison can use only the overlapping support. Report that remaining support. Do not treat unmatched rows as exchangeable.

## Uncertainty, assumptions and unmeasured dependencies

Headline rates use Wilson intervals. Composition and length contrasts use randomization over declaration-level subsets of the fixed 200. Cluster intervals use module-group resampling. Declaration-level randomization treats the 200 rows as exchangeable under the null that survival is independent of the measured labels. That assumption fails if nearby declarations share a module, a writer batch or a missing definition. The cluster interval is the sensitivity check for module grouping.

These intervals cannot cover a new Mathlib draw, another writer or re-formaliser sample, human fidelity labels, proof checking, or tokenizer-length shifts. Experiment 06 already reported stub-exposure retention; this plan does not reopen that contrast as a new discovery. No threshold here authorizes training or a reasoning claim.

## Decision rule for this retrospective check

Report the measurements even if they are null. Call the historical filter composition-neutral on this reused pilot only if the randomization intervals for topic distance and the three length shifts all include the null and the cluster interval for the example-length shift includes zero. Otherwise report the observed association and keep it descriptive. Either outcome leaves Experiment 18's real-pool token gate unchanged. All 200 pilot declarations stay excluded from that later pool.
