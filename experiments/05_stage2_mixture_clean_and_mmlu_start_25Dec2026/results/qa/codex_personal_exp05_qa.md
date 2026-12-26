# Exp 05 QA — personal-codex (gpt-6.3-astra)

Round-robin pick after excluding Anthropic/Claude lanes and GitHub Copilot: personal-codex (codexd, model gpt-6.3-astra). The unconstrained picker first named stanford-claude; that lane was skipped under the Dec 22 Anthropic/Opus 5.6 protection rule because this is math QA.

**TLDR-end:** [lean4ai: Experiment 05 independent QA] **PASS — Inconclusive / moderate shift.** The mixture reduced the mean MATH-500 benchmark score by 6.67 percentage points across three seeds. The two-sided p-value of 0.03209 exceeds the preregistered Bonferroni threshold of 0.025.

## 1. Independently recomputed benchmark scores

All values are percentages. I regraded 29,104 predictions using frozen grader v2.1, including the comparison arms from Experiments 03 and 04.

| Arm | MATH-500 seed 42 | 43 | 44 | Mean | GSM8K seed 42 | 43 | 44 | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `nl_1M` | 68.40 | 68.20 | 68.20 | **68.27** | 90.07 | 89.76 | 89.54 | **89.79** |
| `mix_2M` | 61.40 | 63.80 | 59.60 | **61.60** | 88.48 | 88.02 | 87.87 | **88.12** |
| `lean_clean_2M` | 49.40 | 44.80 | 49.40 | 47.87 | 85.37 | 85.06 | 84.76 | 85.06 |
| `lean_2M` | 48.80 | 48.40 | 48.60 | 48.60 | 85.22 | 85.97 | 85.90 | 85.70 |
| `nl_2M` | 63.60 | 64.20 | 64.20 | 64.00 | 87.26 | 88.63 | 87.04 | 87.64 |
| `base` | 54.80 | — | — | 54.80 | 75.28 | — | — | 75.28 |

Each evaluation contains 500 MATH-500 items or 1,319 GSM8K items. Base has one evaluation.

## 2. Primary Stage 2 contrast

Paired t-tests across seeds, with df = 2. Differences are `mix_2M − nl_1M` in percentage points.

| Metric | MATH-500 | GSM8K |
|---|---:|---:|
| Seed 42 | −7.0000 | −1.5921 |
| Seed 43 | −4.4000 | −1.7437 |
| Seed 44 | −8.6000 | −1.6679 |
| **Mean** | **−6.6667** | **−1.6679** |
| Sample SD | 2.1197 | 0.0758 |
| t | −5.447347 | −38.105118 |
| Two-sided p | **0.03208683** | **0.00068799** |
| 95% CI | [−11.93, −1.40] | [−1.86, −1.48] |
| Meets p < 0.025 | No | Yes |

**Preregistered verdict — Inconclusive / moderate shift.**

All three MATH-500 differences are negative. However, the p-value exceeds 0.025, and the absolute mean difference exceeds the 1.5-point inertness threshold. Rule 4 therefore applies.

The GSM8K decrease independently meets the Bonferroni threshold. The preregistration assigns the primary verdict to MATH-500.

## 3. Does syntax cleaning recover the deficit?

**No.**

| MATH-500 contrast | Mean difference (pp) | Two-sided p |
|---|---:|---:|
| `lean_2M − nl_2M` | −15.40 | 0.000393 |
| `lean_clean_2M − nl_2M` | −16.13 | 0.010206 |
| `lean_clean_2M − lean_2M` | −0.73 | 0.660047 |
| `lean_clean_2M − base` | −6.93 | 0.045590 |

Cleaning leaves the deficit essentially intact. Its mean MATH-500 benchmark score is 0.73 percentage points below the unfiltered Lean arm, with no statistically significant improvement.

## 4. Pooled MMLU benchmark scores

I independently reconstructed all 7,520 predictions across 48 files using the option log probabilities. Each evaluation pools 470 questions across the three preregistered subjects.

| Arm | Seed 42 | Seed 43 | Seed 44 | Mean |
|---|---:|---:|---:|---:|
| `nl_1M` | 55.53% | 55.11% | 55.32% | **55.32%** |
| `mix_2M` | 54.68% | 55.32% | 54.26% | **54.75%** |
| `lean_clean_2M` | 53.62% | 52.55% | 53.40% | 53.19% |
| `lean_2M` | 53.62% | 53.83% | 54.47% | 53.97% |
| `nl_2M` | 55.32% | 54.89% | 54.68% | 54.96% |
| `base` | 54.26% | — | — | 54.26% |

The pooled `mix_2M − nl_1M` difference is **−0.5674 percentage points**, with t = −1.43684 and two-sided p = 0.287303 from exact counts. There is no statistically significant difference.

## 5. Numerical agreement and caveats

- **Numerical agreement:** All checked benchmark scores, counts, primary and secondary contrasts, confidence intervals, and verdicts reproduce `exp05_summary.json` at its recorded precision. The independent recomputation JSON also agrees.
- **Stored grading flags:** Grader v2.1 changed 14 stored flags across the three new arms, comprising three MATH-500 and eleven GSM8K predictions. The summary correctly incorporates these changes.
- **MMLU rounding:** The summary uses benchmark scores rounded to six decimals before testing, yielding p = 0.287277 instead of 0.287303 from exact counts. This explains the small numerical difference and leaves the conclusion unchanged.
- **Optimizer steps:** All nine `train_metrics.json` files confirm unequal training exposure.

| Arm | Training tokens | Training rows | Optimizer steps per seed |
|---|---:|---:|---:|
| `nl_1M` | 1,000,000 | 2,013 | 63 |
| `mix_2M` | 2,000,000 | 5,410 | 170 |
| `lean_clean_2M` | 2,000,000 | 6,818 | 214 |

The mixture receives 2.70 times as many optimizer steps as `nl_1M`. This limits attribution of the observed decline specifically to Lean content. Three seeds also leave substantial uncertainty. The Bonferroni-adjusted 97.5% MATH-500 confidence interval spans −14.26 to +0.93 percentage points.

All results are benchmark scores without Lean verification or differential testing. No files were modified, and no network access was used.

**PASS — Inconclusive / moderate shift.**
