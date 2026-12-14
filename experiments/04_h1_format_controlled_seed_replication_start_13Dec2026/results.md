# Exp 04 results: H1 under a format-controlled eval, 3-seed replication (12-14-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results.md>

**TLDR:** H1 (unfiltered informalized Lean SFT beats an NL math control) is **refuted (harm)** under the frozen Exp 04 rule. With the instructed-boxed eval and grader v2.1, Lean-SFT is below NL-SFT on MATH-500 in all 3 seeds (mean difference -15.4 pp, paired t p = 0.0004, df 2 < 0.025). The gap is not a missing-final-answer artifact (format-sufficiency bound holds on all seeds). On GSM8K Lean is also lower (-1.95 pp) but p = 0.0476 does not pass the 0.025 Bonferroni threshold. All numbers are **benchmark scores** (no Lean check, no differential testing). 2M training tokens, LoRA, seeds 42 (Exp 03, A100) and 43, 44 (SNAP mercury2, A4000).

## Verdict under PREREG.md

- Supported iff mean d > 0 and p < 0.025 on both benchmarks: **no**.
- Refuted (harm) iff MATH-500 d < 0 for all 3 seeds and p < 0.025: **yes** (d = -0.148, -0.158, -0.156; p = 0.00039).
- Verdict: **H1 refuted (harm) at 2M instructed**. Combined with Exp 01's frozen 8M gate ("not supported", MATH-500 -0.362, p = 0.0003), H1 is reported as refuted for unfiltered informalized Lean under this recipe.
- Grader v1 (Exp 01 reference) gives the same verdict.

## Benchmark scores (grader v2.1, instructed-boxed, greedy; Wilson 95% CI)

| Cell | Seed | MATH-500 benchmark score | GSM8K benchmark score |
|---|---|---|---|
| base (instructed) | n/a | 0.548 [0.504, 0.591] | 0.7528 [0.729, 0.775] |
| lean_2M | 42 | 0.488 [0.444, 0.532] | 0.8522 [0.832, 0.870] |
| lean_2M | 43 | 0.484 [0.441, 0.528] | 0.8597 [0.840, 0.877] |
| lean_2M | 44 | 0.486 [0.443, 0.530] | 0.8590 [0.839, 0.877] |
| nl_2M | 42 | 0.636 [0.593, 0.677] | 0.8726 [0.854, 0.890] |
| nl_2M | 43 | 0.642 [0.599, 0.683] | 0.8863 [0.868, 0.902] |
| nl_2M | 44 | 0.642 [0.599, 0.683] | 0.8704 [0.851, 0.887] |

## Primary: paired difference Lean minus NL (df 2, two-sided)

| Benchmark | Per-seed deltas (42, 43, 44) | Mean | SD | t | p | 95% t-CI of mean delta |
|---|---|---|---|---|---|---|
| MATH-500 | -0.148, -0.158, -0.156 | -0.154 | 0.0053 | -50.41 | 0.00039 | [-0.167, -0.141] |
| GSM8K | -0.0205, -0.0265, -0.0114 | -0.0195 | 0.0076 | -4.42 | 0.0476 | [-0.038, -0.0005] |

## Secondary

- Lean minus instructed base: MATH-500 mean -0.062 (p = 0.00035); GSM8K mean +0.104 (p = 0.00054). NL minus base: MATH-500 +0.092 (p = 0.00047); GSM8K +0.124 (p = 0.0016).
- Item level Lean vs NL, MATH-500 (lean-only correct / NL-only correct): seed 42 22/96, seed 43 28/107, seed 44 21/99; per-seed exact McNemar p about 1e-12 on every seed. GSM8K: 64/91, 51/86, 72/87 (McNemar p = 0.036, 0.0035, 0.27). The pooled/stratified exact p in the summary JSON reuses the same items across seeds, so it is too small and is **not** used for inference.
- Format-sufficiency bound (MATH-500): Lean share with no extracted answer is 12.2%, 13.4%, 13.4%; the upper bound if every unanswered item were correct (0.610, 0.618, 0.620) is still below NL (0.636, 0.642, 0.642) on all 3 seeds.
- Boxed share, Lean vs NL: MATH-500 0.866-0.878 vs 0.934-0.954; GSM8K 0.844-0.851 vs 0.997-0.999.

## Format vs content interpretation

- Format is a real but partial factor: Lean-SFT models box answers less often (87% vs 93-95% on MATH-500; 85% vs 99.7% on GSM8K) and leave 12-13% of MATH-500 items with no answer. The bound shows format alone cannot explain the MATH-500 gap: even crediting every unanswered item, Lean stays 2.2-2.6 pp below NL.
- Content/task forgetting explains the rest: Lean-SFT is below even the untouched instructed base on MATH-500 (-6.2 pp), while NL-SFT is +9.2 pp above it. On GSM8K Lean still gains over base (+10.4 pp), so the harm is concentrated in harder MATH-style reasoning.
- The GSM8K Lean-NL gap is small and borderline (p = 0.0476, not significant at 0.025); the pre-registered gate is the seed-level t-test. GSM8K Lean is still +10.4 pp above base, so avoid claiming absolute GSM8K degradation.
- This does not separate training-format from content; that is Stage 2 (mix_2M vs nl_1M), still deferred.

## Verification

Numbers were recomputed independently (recompute_exp04.py: own loaders, mean/SD/t, numeric-integration p, CIs; frozen grader v2.1 reused) and match analyze_exp04.py exactly. Reviewers (run on skampere1): Cursor agent (auto) and Gemini via agy (gemini-4-carbon-high) both returned AGREE that the numbers match and that "refuted (harm)" is the correct verdict under PREREG.md. Both flagged that the pooled stratified p reuses items across seeds (not valid inference). Gemini noted seed 42 was seen before the rule; restricting to unseen seeds 43 and 44 alone still gives p = 0.0041 (df 1) with both deltas negative.

## Limitations

Seeds 43/44 ran on RTX A4000 vs A100 for seed 42 (hardware differs). Only the instructed eval for seeds 43/44. df = 2 gives low power (the GSM8K result is borderline). No Lean-checked filtered data (Wave 2) and no 8M instructed result. Benchmark scores only.
