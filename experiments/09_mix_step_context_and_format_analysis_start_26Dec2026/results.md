# Experiment 09: Optimizer-Step Context and Answer-Format Reading of the Exp 05 Mixture Arm (CPU, exploratory) (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/results.md>

**Status:** DONE (CPU only, 12-26-2026). Exploratory and post hoc: nothing here was preregistered, and it does not change the Exp 05 preregistered verdict (inconclusive / moderate shift).

All accuracy metrics are **benchmark scores** (instructed-boxed eval, frozen grader v2.1; no Lean check, no differential testing).

## TLDR

- Exp 05b (instructed-boxed + MMLU eval-only sweep of the Exp 01 8M adapters) had **no results in the repository when Exp 09 ran**. *(Addendum 12-26-2026: Exp 05b subsequently completed all 7 Sherlock L40S tasks in `b93bdb9`/`cd9e979` — see `experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results.md`, showing 8M instructed MATH-500 `lean - nl = -15.73 pp`, `p = 0.0014`.)*
- The mixture arm cannot be step-matched from saved artifacts: trainer checkpoints were deleted after training, so no intermediate-step mixture model exists. The reading below uses only the committed final predictions.
- **Answer format does not explain the mixture deficit.** `mix_2M` boxes MATH-500 answers 94.8% of the time (nl_1M 93.6-94.0%) and leaves 5.2-5.6% of items unanswered (nl_1M 6.2-6.4%). Even if every unanswered `mix_2M` MATH-500 item were credited as correct, `mix_2M` would stay below `nl_1M` on seeds 42 and 44 (-1.8 and -3.0 pp) and would exceed it only on seed 43 (+1.2 pp).
- **Optimizer steps are an unresolved confound for the mixture, but the direction of the step effect is not established.** `mix_2M` took 170 updates, `nl_1M` 63, `nl_2M` 124. Within NL-only training, going from 1M tokens / 63 steps (`nl_1M`, MATH-500 mean 68.27) to 2M tokens / 124 steps (`nl_2M`, 64.00) lowered the MATH-500 benchmark score by 4.27 pp (p = 0.0039), so more NL training was not better. Against `nl_2M`, `mix_2M` is -2.40 pp (p = 0.187), not significant. Neither comparison isolates steps from token count or content.
- `mix_2M` is well above pure Lean: `mix_2M - lean_2M` MATH-500 mean +13.00 pp (p = 0.0096), and above base by +6.80 pp (p = 0.0306).
- Forgetting on MATH-500 (base-correct items later wrong): `mix_2M` 36.3 per seed, `nl_1M` 27.3, `nl_2M` 37.7, `lean_2M` 73.3, `lean_124steps` 76.3.
- `mix_2M` is below `nl_1M` on all 7 MATH-500 subjects; the largest gaps are precalculus (-13.7 pp) and geometry (-8.1 pp).

## Optimizer steps (from committed train_metrics.json)

| Arm | Train tokens | Train rows | Optimizer updates |
|---|---:|---:|---:|
| `nl_1M` | 1,000,000 | 2,013 | 63 |
| `nl_2M` | 2,000,000 | 3,962 | 124 (seeds 43, 44 recorded) |
| `mix_2M` | 2,000,000 | 5,410 | 170 |
| `lean_2M` | 2,000,000 | 6,750 | 211 (seeds 43, 44 recorded) |
| `lean_clean_2M` | 2,000,000 | 6,818 | 214 |
| `lean_124steps` | 2,000,000 | 6,750 | 124 |

## Benchmark scores and format (grader v2.1, 3-seed means unless noted)

| Arm | MATH-500 | MATH-500 boxed share | MATH-500 no-answer share | MATH-500 mean chars | GSM8K |
|---|---:|---:|---:|---:|---:|
| `base` (1 run) | 54.80 | 0.888 | 0.112 | 907 | 75.28 |
| `nl_1M` | 68.27 | 0.936-0.940 | 0.062-0.064 | 1141-1165 | 89.79 |
| `nl_2M` | 64.00 | 0.934-0.954 | 0.046-0.066 | 933-957 | 87.64 |
| `mix_2M` | 61.60 | 0.948 | 0.052-0.056 | 912-970 | 88.12 |
| `lean_2M` | 48.60 | 0.866-0.878 | 0.122-0.134 | 781-789 | 85.70 |
| `lean_clean_2M` | 47.87 | 0.854-0.890 | 0.110-0.146 | 816-828 | 85.06 |
| `lean_124steps` | 48.00 | 0.860-0.888 | 0.112-0.140 | 731-757 | 85.75 |

## Contrasts (paired by seed, df 2, two-sided)

| Contrast | Benchmark | Deltas (42, 43, 44), pp | Mean, pp | p |
|---|---|---|---:|---:|
| `mix_2M - nl_1M` | MATH-500 | -7.0, -4.4, -8.6 | -6.67 | 0.0321 |
| `mix_2M - nl_2M` | MATH-500 | -2.2, -0.4, -4.6 | -2.40 | 0.187 |
| `nl_1M - nl_2M` | MATH-500 | +4.8, +4.0, +4.0 | +4.27 | 0.0039 |
| `mix_2M - lean_2M` | MATH-500 | +12.6, +15.4, +11.0 | +13.00 | 0.0096 |
| `mix_2M - base` | MATH-500 | +6.6, +9.0, +4.8 | +6.80 | 0.0306 |
| `mix_2M - nl_1M` | GSM8K | -1.59, -1.74, -1.67 | -1.67 | 0.00069 |
| `mix_2M - nl_2M` | GSM8K | +1.21, -0.61, +0.83 | +0.48 | 0.478 |

## Format-sufficiency bound (MATH-500, mix upper bound minus comparator)

| Comparator | Seed 42 | Seed 43 | Seed 44 |
|---|---:|---:|---:|
| `nl_1M` | -1.8 pp | +1.2 pp | -3.0 pp |
| `nl_2M` | +3.0 pp | +5.2 pp | +1.0 pp |

GSM8K has no unanswered items in these arms, so its bound equals the observed score.

## Interpretation (exploratory)

Adding 1M Lean tokens to 1M NL tokens does not help, and the point estimate is negative on every seed, but the preregistered test stays inconclusive. The mixture keeps NL-like answer formatting, so the deficit is not a missing-answer artifact. Because the mixture took 170 updates versus 63 for `nl_1M`, and because NL-only training itself scored lower at 2M tokens than at 1M, a step-matched or token-schedule-matched mixture control (for example `mix_2M` capped at 63 updates, or `nl_1M` trained for 170 updates by repeating NL rows) would be needed to separate the Lean content from the extra updates. That run needs a GPU and was not done here.

## Checks

- `analyze_mix_step_context.py` writes `results/mix_step_context_summary.json`.
- `recompute_mix_step_context.py` regrades the raw predictions and matches all 32 overlapping MATH-500/GSM8K cell counts in Exp 05's `results/exp05_summary.json` (0 mismatches), and reproduces `mix_2M - nl_1M` MATH-500 mean -6.67 pp, p = 0.0321 (`results/independent_recompute_exp09.json`).
- Requires SymPy (grader v2.1 falls back to string match without it, which undercounts MATH-500 by several items per cell).

## Reproduce

```bash
python experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/analyze_mix_step_context.py
python experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/recompute_mix_step_context.py
```
