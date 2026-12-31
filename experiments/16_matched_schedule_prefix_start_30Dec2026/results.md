# Experiment 16. Training duration and learning-rate decay (12-30-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/16_matched_schedule_prefix_start_30Dec2026/results.md> · [Companion Doc](https://docs.google.com/document/d/1zxMVJtTL9Sro3XYv_K6G65Sdu_QJ1SavRogLdGtKQ0Q/edit)

**Status:** RUNNING (started 12-30-2026 19:50 CST). **Last updated:** 12-30-2026 20:11 CST.

The [plan](PREREG.md) at [1106a7e](https://github.com/brando90/lean4ai/commit/1106a7ead50a195f2a8b93e61ec0d823ba019405) separates the effect of changing the schedule at 11 updates from continuing the same run to 60 updates.

| Phase | Status | Count |
|---|---|---|
| Earlier predictions replayed | DONE | 10,914/10,914 |
| Training checkpoints | PENDING | 0/9, device occupied at launch |
| Completions | PENDING | 0/16,371 |
| Paired contrasts | PENDING | 0/4 |

## Could missing answers explain the earlier tradeoff?

The [earlier grades](results/historical.json) agreed exactly with Experiment 14 for every seed and question. The table pools three seeds per schedule. If an unextracted answer might receive credit, grant every such answer to the second arm alone for the lower bound and to the first arm alone for the upper bound. Extracted answers keep their original grades.

| Task | Unextracted at 11 | Unextracted at 60 | 11 minus 60, points | Worst-case range |
|---|---:|---:|---:|---:|
| MATH-500 | 163/1,500 | 298/1,500 | +9.80 | [−10.07, +20.67] |
| GSM8K | 7/3,957 | 0/3,957 | −7.15 | [−7.15, −6.97] |

On MATH-500, missing answers could erase the observed gain. On GSM8K, they cannot erase the loss in any of the three seeds. These [bounds](results/historical_summary.json) describe sensitivity to missing answers only. They are not confidence intervals and do not cover incorrect extractions. The original predictions and aggregate results predate this diagnostic.

**TLDR-end:** [lean4ai: Experiment 16] Historical diagnostic complete. Waiting for an empty device.
