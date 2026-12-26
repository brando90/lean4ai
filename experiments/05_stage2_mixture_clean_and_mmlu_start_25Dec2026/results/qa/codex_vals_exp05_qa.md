# Exp 05 QA — vals-codex (gpt-6.3-astra)

Second non-Anthropic lane, picked after excluding personal-codex: vals-codex (codexd-vals, model gpt-6.3-astra).

## Experiment 05 independent QA

**Verdict — Inconclusive / moderate shift.** The MATH-500 benchmark score decreased on all three seeds, but the paired test missed the preregistered Bonferroni threshold.

I independently regraded 29,104 predictions using frozen grader v2.1 and verified 7,520 MMLU predictions against their option log-probabilities. No files were modified.

### 1. Benchmark scores

All benchmark scores are percentages. Seed order is **42 / 43 / 44**.

| Arm | MATH-500 (n=500) | GSM8K (n=1,319) | MMLU pooled (n=470) |
|---|---|---|---|
| `base` | 54.80 | 75.28 | 54.26 |
| `lean_2M` | 48.80 / 48.40 / 48.60 | 85.22 / 85.97 / 85.90 | 53.62 / 53.83 / 54.47 |
| `nl_2M` | 63.60 / 64.20 / 64.20 | 87.26 / 88.63 / 87.04 | 55.32 / 54.89 / 54.68 |
| `nl_1M` | 68.40 / 68.20 / 68.20 | 90.07 / 89.76 / 89.54 | 55.53 / 55.11 / 55.32 |
| `mix_2M` | 61.40 / 63.80 / 59.60 | 88.48 / 88.02 / 87.87 | 54.68 / 55.32 / 54.26 |
| `lean_clean_2M` | 49.40 / 44.80 / 49.40 | 85.37 / 85.06 / 84.76 | 53.62 / 52.55 / 53.40 |

The base model has one evaluation. I retrieved the comparison arms' boxed predictions from Experiments 03 and 04.

### 2. Primary Stage 2 contrast

`mix_2M − nl_1M`, paired two-sided t-test, df = 2. Differences are percentage points (pp).

| Statistic | MATH-500 | GSM8K |
|---|---:|---:|
| Seed 42 | −7.0000 | −1.5921 |
| Seed 43 | −4.4000 | −1.7437 |
| Seed 44 | −8.6000 | −1.6679 |
| **Mean** | **−6.6667** | **−1.6679** |
| Sample SD | 2.1197 | 0.0758 |
| t | −5.447347 | −38.105118 |
| Two-sided p | **0.032087** | **0.000688** |
| 95% CI (pp) | [−11.93, −1.40] | [−1.86, −1.48] |
| Meets p < 0.025 | No | Yes |

MATH-500 satisfies the three-negative-seeds condition but misses the significance threshold. The mean difference also exceeds the ±1.5 pp inert region. Its Bonferroni-adjusted 97.5% confidence interval is [−14.26, +0.93] pp.

**Preregistered rule 4 applies.** GSM8K provides significant evidence of a decrease under the same threshold. MATH-500 determines the primary verdict.

### 3. Does syntax cleaning recover the deficit?

**No.** The MATH-500 benchmark score deficit persists.

| Contrast | Mean difference | Two-sided p |
|---|---:|---:|
| `lean_2M − nl_2M` | −15.40 pp | 0.000393 |
| `lean_clean_2M − nl_2M` | −16.13 pp | 0.010206 |
| `lean_clean_2M − lean_2M` | −0.73 pp | 0.660047 |
| `lean_clean_2M − base` | −6.93 pp | 0.045590 |

Cleaning produced no measurable recovery. The cleaned arm remains below both `nl_2M` and base.

### 4. Pooled MMLU benchmark scores

| Arm | Mean benchmark score |
|---|---:|
| `base` | 54.26% |
| `lean_2M` | 53.97% |
| `nl_2M` | 54.96% |
| `nl_1M` | 55.32% |
| `mix_2M` | 54.75% |
| `lean_clean_2M` | 53.19% |

For `mix_2M − nl_1M`, the pooled difference is **−0.5674 pp**, with t = −1.436842 and p = 0.287303. There is no statistically significant difference. These results do not establish equivalence.

### 5. Numerical agreement

- **MATH-500 and GSM8K:** All 32 benchmark-score cells and all reported primary and secondary contrasts match `exp05_summary.json` at its stored precision.
- **Frozen grader:** 35 stored `correct` flags disagreed with v2.1 across all arms, including 14 in the three new arms. I used the regraded results throughout.
- **MMLU:** All 48 prediction files agree with the reported benchmark scores. The summary calculates contrasts using benchmark scores rounded to six decimals. This explains the pooled p-value of 0.287277 versus 0.287303 from exact counts. The largest rounding-induced p-value difference across the MMLU contrasts is 0.000064. No significance decisions change.
- **Independent recomputation:** All 18 reported regraded cells and both primary contrasts agree with `independent_recompute_exp05.json`.

### 6. Caveats

I verified all nine new `train_metrics.json` files. Counts were identical across seeds within each arm.

| Arm | Training tokens | Optimizer steps | Warmup steps |
|---|---:|---:|---:|
| `nl_1M` | 1,000,000 | 63 | 3 |
| `mix_2M` | 2,000,000 | 170 | 8 |
| `lean_clean_2M` | 2,000,000 | 214 | 11 |

- The primary comparison holds NL token dosage constant while changing total tokens, optimizer steps and learning-rate schedule duration. This limits causal attribution to Lean content alone.
- Three seeds leave substantial uncertainty in the primary contrast.
- Three secondary MMLU college-mathematics contrasts have zero between-seed variance. Their reported p-values of zero or one reflect the analysis script's convention. The ordinary paired t-statistic is undefined in those cases.
- All reported outcomes are benchmark scores without Lean verification or differential testing.

**TLDR-end:** [lean4ai: Experiment 05 QA] **PASS for numerical agreement — Inconclusive / moderate shift.**
