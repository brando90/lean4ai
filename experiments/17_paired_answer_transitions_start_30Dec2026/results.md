# Experiment 17. Where the observed accuracy differences arise (12-30-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/17_paired_answer_transitions_start_30Dec2026/results.md> · [Companion Doc](https://docs.google.com/document/d/1zxMVJtTL9Sro3XYv_K6G65Sdu_QJ1SavRogLdGtKQ0Q/edit)

**Status:** DONE. **Last updated:** 12-30-2026 20:42 CST.

Of the 231 net correct answers lost by unfiltered Lean against math on MATH-500, 154 came from pairs with answers on both sides. The earlier 11-update pilot gained 147 net correct answers over 60 updates, but 110 involved a missing answer. The apparent recovery gives weaker evidence of a change in solving performance than the unfiltered deficit does.

| Phase | Status | Count |
|---|---|---|
| Historical grades reconciled | DONE | 21,828/21,828 |
| Paired contributions and intervals | DONE | 4/4 |

## Benchmark accuracy differences

Qwen3-4B-Base, seeds 42, 43 and 44. Values are first minus second in percentage points. Both columns of contributions use the **full** benchmark denominator. Counts pool three seeds. The intervals apply only to the contribution where both answers were extractable.

| Comparison | Task | Both extracted / pairs | Total | One missing | Both extracted | 95% question interval | Adjusted interval |
|---|---|---:|---:|---:|---:|---:|---:|
| 2M Lean vs math | MATH-500 | 1,258/1,500 | −15.40 | −5.13 | −10.27 | [−13.20, −7.33] | [−14.00, −6.53] |
| 2M Lean vs math | GSM8K | 3,957/3,957 | −1.95 | 0.00 | −1.95 | [−3.41, −0.48] | [−3.82, −0.10] |
| 11 vs 60 updates | MATH-500 | 1,084/1,500 | +9.80 | +7.33 | +2.47 | [−0.33, +5.33] | [−1.13, +6.13] |
| 11 vs 60 updates | GSM8K | 3,950/3,957 | −7.15 | −0.08 | −7.08 | [−9.20, −4.95] | [−9.78, −4.37] |

The two contributions sum to the total before rounding. With answers on both sides on MATH-500, Lean alone was correct 62 times and math alone 216 times. The corresponding short and long schedules won 137 and 100 times. With one answer missing, the shorter schedule won 148 times and the longer schedule 38. On GSM8K, 280 of 283 net losses under the short schedule occurred with answers on both sides.

## Design and interpretation

The [plan at 8d78eb2](PREREG.md) preceded these tabulations and intervals, after aggregate results and missing-answer bounds were known. This is exploratory reuse of Experiments 03–04 and 13–14. No additional generation, tuning or paid calls. The 167-pair comparison changes duration and schedule together. The 2M comparison uses two different training corpora. These are benchmark scores, with no proof check or differential testing.

We used 100,000 paired bootstrap draws per comparison over 500 or 1,319 questions, keeping all three seed outcomes together. The Bonferroni intervals target 95% coverage over four comparisons with the trained models fixed. The two 2M contributions and the GSM8K schedule contribution met the adjusted interval and all-seeds direction rule. The MATH-500 schedule contribution was positive in all three seeds but inconclusive. A missing answer can reflect an unfinished solution, an incorrect answer or an extraction failure. This decomposition cannot estimate what the model would have solved under a different prompt.

## Replay

Run `python3 transitions.py | diff -u transitions.json -` in this folder with NumPy 2.2.6 and SymPy 1.14.0. The [joint tables](transitions.json) use rows for the first arm, columns for the second and the order correct, extracted wrong, missing on each axis. The [earlier codes](../16_matched_schedule_prefix_start_30Dec2026/results/historical.json) use 1, 0 and ? respectively. The code reconciles every bit with [Experiment 14](../14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results/scores.json).

The [Wave 4 Light QA](../16_matched_schedule_prefix_start_30Dec2026/light_qa.md) covered this analysis and Experiment 16 in one review.

**TLDR-end:** [lean4ai: Experiment 17] The unfiltered deficit persists in the contribution from pairs with two extracted answers. The 167-pair MATH-500 recovery is less clear.
