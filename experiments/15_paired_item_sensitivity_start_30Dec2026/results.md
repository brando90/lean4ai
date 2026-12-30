# Experiment 15. Does the choice of questions change the conclusion? (12-30-2026)

**Doc link:** [GitHub](https://github.com/brando90/lean4ai/blob/main/experiments/15_paired_item_sensitivity_start_30Dec2026/results.md) · [Companion Doc](https://docs.google.com/document/d/1ChQg8SngYNQBJT668Jmxt8YorVtMT9dcFV8g0T9bN40/edit)

**As of 12-30-2026.** Relative to 60 updates, 11 updates helped MATH-500 and hurt GSM8K even after adjustment for six comparisons. The unfiltered Lean deficit persisted on screened MATH-500. The mixture comparison leaves room for gains or losses on MATH-500.

## Question-level uncertainty

Exploratory benchmark scores. We saw aggregate results before freezing the [plan](PREREG.md) at `4455b19`. Each difference is first minus second, in percentage points. Seeds 42, 43 and 44 were averaged within each question, with one fixed base evaluation. Each of 100,000 draws resamples paired questions, holding the trained models fixed. The adjusted percentile intervals target 95% family coverage using Bonferroni across all six comparisons. They assume exchangeable questions and omit training variation.

| Comparison | Sample | Difference | 95% interval | Adjusted interval |
|---|---|---:|---|---|
| 2M Lean vs math | MATH-500, 435 retained | −15.40 | [−19.00, −11.88] | [−20.31, −10.57] |
| 2M Lean vs base | MATH-500, 435 retained | −6.05 | [−10.19, −1.92] | [−11.65, −0.46] |
| Lean vs Wikipedia mixture | MATH-500, 500 | +0.20 | [−2.73, +3.20] | [−3.80, +4.20] |
| 11 vs 60 updates | MATH-500, 500 | +9.80 | [+5.93, +13.67] | [+4.60, +15.07] |
| Lean vs Wikipedia mixture | GSM8K, 1,319 | +1.82 | [+0.51, +3.13] | [+0.05, +3.61] |
| 11 vs 60 updates | GSM8K, 1,319 | −7.15 | [−9.30, −5.03] | [−10.06, −4.32] |

The shorter schedule scored 54.27% vs base 54.80% on MATH-500 (seed interval for the difference [−2.98, +1.92]). Both GSM8K scores (77.66% and 84.81%) exceeded the fixed base (75.28%). The 63-update mixtures approximate math exposure. The GSM8K lower bound of +0.05 barely clears zero. The 167-pair schedule comparison changes repetition and learning-rate decay. Neither result establishes a general mechanism.

## Replay

Run `python3 paired_items.py | diff -u intervals.json -` with NumPy 2.2.6. The [input](../14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results/scores.json) stores only aligned correctness and exclusion indices. [Full output](intervals.json) includes all seven bins of question-level differences. [Seed results](../14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) answer a different uncertainty question.
