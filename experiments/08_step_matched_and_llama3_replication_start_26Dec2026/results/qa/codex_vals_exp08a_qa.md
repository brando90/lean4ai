# Experiment 08a — Independent QA Report

**Lane verdict: PASS**  
**Preregistered verdict: Step-confound ruled out**  
**Review date:** 12-26-2026 · 1 model, 1 stage

Matching optimizer updates at 124 leaves a **−16.00 percentage-point MATH-500 benchmark score deficit** relative to `nl_2M` (two-sided p = 0.000208). All three seeds also remain below the untuned base model.

## 1. Independent benchmark score recomputation

I independently recomputed all 22,890 predictions before opening either summary JSON.

- **MATH-500 and GSM8K:** Frozen [grader v2.1](experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/grader_v2.py), using raw predictions and gold answers.
- **MMLU Math:** Highest `option_logprobs` letter compared against `gold_letter`, pooling all 470 questions across three subjects.
- Verified matching item identifiers, gold answers and denominators across all conditions.

### MATH-500 benchmark scores (n = 500)

| Condition | Seed 42 | Seed 43 | Seed 44 | Mean |
|---|---:|---:|---:|---:|
| `base` | 54.80% | — | — | 54.80% |
| `nl_2M` | 63.60% | 64.20% | 64.20% | 64.00% |
| `lean_2M` | 48.80% | 48.40% | 48.60% | 48.60% |
| **`lean_124steps`** | **48.00%** | **48.20%** | **47.80%** | **48.00%** |

### GSM8K benchmark scores (n = 1,319)

| Condition | Seed 42 | Seed 43 | Seed 44 | Mean |
|---|---:|---:|---:|---:|
| `base` | 75.28% | — | — | 75.28% |
| `nl_2M` | 87.26% | 88.63% | 87.04% | 87.64% |
| `lean_2M` | 85.22% | 85.97% | 85.90% | 85.70% |
| **`lean_124steps`** | **85.67%** | **85.67%** | **85.90%** | **85.75%** |

### Pooled MMLU Math benchmark scores (n = 470)

| Condition | Seed 42 | Seed 43 | Seed 44 | Mean |
|---|---:|---:|---:|---:|
| `base` | 54.26% | — | — | 54.26% |
| `nl_2M` | 55.32% | 54.89% | 54.68% | 54.96% |
| `lean_2M` | 53.62% | 53.83% | 54.47% | 53.97% |
| **`lean_124steps`** | **52.98%** | **52.55%** | **53.40%** | **52.98%** |

The untuned base has one fixed evaluation, reused across seed comparisons.

## 2. Independently recomputed contrasts

Each contrast subtracts the comparator's benchmark score from `lean_124steps`. Differences and 95% confidence intervals are in percentage points (pp). All tests are two-sided, with three seed differences and two degrees of freedom.

| Benchmark | Comparator | Mean Δ (pp) | 95% confidence interval (pp) | t | Two-sided p |
|---|---|---:|---:|---:|---:|
| **MATH-500** | **`nl_2M`** | **−16.00** | **[−16.99, −15.01]** | **−69.282** | **0.000208** |
| MATH-500 | `lean_2M` | −0.60 | [−1.46, +0.26] | −3.000 | 0.095466 |
| MATH-500 | `base` | −6.80 | [−7.30, −6.30] | −58.890 | 0.000288 |
| GSM8K | `nl_2M` | −1.90 | [−4.25, +0.46] | −3.467 | 0.074074 |
| GSM8K | `lean_2M` | +0.05 | [−0.90, +1.00] | +0.229 | 0.839872 |
| GSM8K | `base` | +10.46 | [+10.14, +10.79] | +138.000 | 0.000053 |
| MMLU Math | `nl_2M` | −1.99 | [−3.51, −0.46] | −5.600 | 0.030439 |
| MMLU Math | `lean_2M` | −0.99 | [−1.80, −0.19] | −5.292 | 0.033908 |
| MMLU Math | `base` | −1.28 | [−2.33, −0.22] | −5.196 | 0.035099 |

The preregistered decision uses MATH-500 and the Bonferroni threshold of p < 0.025.

## 3. Preregistered decision audit

Source: [PREREG.md, Section 1](experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md#L14-L17).

| MATH-500 contrast | Seed 42 | Seed 43 | Seed 44 |
|---|---:|---:|---:|
| `lean_124steps − nl_2M` | −15.60 pp | −16.00 pp | −16.40 pp |
| `lean_124steps − base` | −6.80 pp | −6.60 pp | −7.00 pp |
| `lean_124steps − lean_2M` | −0.80 pp | −0.20 pp | −0.80 pp |

| Preregistered rule | Observed evidence | Satisfied |
|---|---|---|
| Step-confound ruled out | Negative versus `nl_2M` in 3/3 seeds, p = 0.000208 < 0.025, and negative versus `base` in 3/3 seeds | **YES** |
| Partial step-count effect | Mean recovery −0.60 pp, below the required +2.00 pp | NO |
| Step-confound explains harm | Absolute mean deficit 16.00 pp exceeds 1.50 pp, with no sign reversal | NO |

**Exactly one preregistered rule is satisfied.**

## 4. Training record verification

| Seed | `global_step` | `train_tokens` | `train_rows` | Check |
|---|---:|---:|---:|---|
| 42 | 124 | 2,000,000 | 6,750 | PASS |
| 43 | 124 | 2,000,000 | 6,750 | PASS |
| 44 | 124 | 2,000,000 | 6,750 | PASS |

**Interpretation caveat.** The [training implementation](experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/train_sft.py#L238-L258) calculates `train_tokens` by summing the entire input dataset. The records establish the dataset token count and completed optimizer steps. Actual token consumption through step 124 remains unverified.

## 5. Discrepancy audit

| Verification | Result |
|---|---|
| Benchmark scores against `exp08a_summary.json` | PASS — 30/30 matched |
| Benchmark scores against `independent_recompute_exp08a.json` | PASS — 30/30 matched |
| Contrast means and two-sided p-values against both files | PASS — 9/9 matched |
| Training records | PASS — 3/3 matched |
| Preregistered decision | PASS — exact agreement |
| MMLU recomputed letters versus saved predictions | PASS — zero mismatches |

The frozen grader changed 6 MATH-500 and 31 GSM8K saved correctness flags across all conditions. For `lean_124steps` specifically, it changed 0 MATH-500 flags and 4, 7 and 5 GSM8K flags for seeds 42, 43 and 44 respectively. The analysis summary accounts for every change.

**No unexplained numerical discrepancies.** All differences between independently computed statistics and the two JSON files were within floating-point tolerance.

No files were modified and no commits were made.

**TLDR-end:** [lean4ai: Experiment 08a QA] **PASS.** The independent recomputation confirms the preregistered step-confound-ruled-out verdict, with a −16.00 pp MATH-500 benchmark score deficit relative to `nl_2M` (p = 0.000208).