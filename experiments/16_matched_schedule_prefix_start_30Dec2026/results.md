# Experiment 16. Training duration and learning-rate decay (12-30-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/16_matched_schedule_prefix_start_30Dec2026/results.md> · [Companion Doc](https://docs.google.com/document/d/1zxMVJtTL9Sro3XYv_K6G65Sdu_QJ1SavRogLdGtKQ0Q/edit)

**Status:** DONE. **Last updated:** 12-30-2026 20:42 CST.

The [plan](PREREG.md) at [1106a7e](https://github.com/brando90/lean4ai/commit/1106a7ead50a195f2a8b93e61ec0d823ba019405) separates the effect of changing the schedule at 11 updates from continuing the same run to 60 updates.

| Phase | Status | Count |
|---|---|---|
| Earlier predictions replayed | DONE | 10,914/10,914 |
| Training checkpoints | DONE | 9/9 |
| Completions | DONE | 16,371/16,371 |
| Paired contrasts | DONE | 4/4 |

## What changes along one training trajectory?

**At update 11 of the same 60-update run, MATH-500 accuracy was 9.87 points higher and GSM8K accuracy 6.62 points lower than at the endpoint.** Both contrasts met the adjusted interval and three-seed rule. Changing the learning-rate schedule at fixed exposure gave inconclusive effects on both tasks. This leaves the value of filtering open.

At update 11, S has finished its short learning-rate schedule and P is partway through the longer one. L is the same run as P at update 60. P−L measures early stopping on a common trajectory. S−P varies the schedule, including warmup, for the same first 352 presentations. The difference S−L is their sum.

| Task | Checkpoint | Correct | Accuracy | Missing |
|---|---|---:|---:|---:|
| MATH-500 | S | 808/1,500 | 53.87% | 166/1,500 |
| MATH-500 | P | 791/1,500 | 52.73% | 168/1,500 |
| MATH-500 | L | 643/1,500 | 42.87% | 314/1,500 |
| GSM8K | S | 3,082/3,957 | 77.89% | 11/3,957 |
| GSM8K | P | 3,119/3,957 | 78.82% | 5/3,957 |
| GSM8K | L | 3,381/3,957 | 85.44% | 0/3,957 |

### Differences in accuracy points

| Task | Contrast | Mean | Seeds 42, 43, 44 | Question 95% | Question 98.75% | Seed 95% | Decision |
|---|---|---:|---|---|---|---|---|
| MATH-500 | P−L | +9.87 | +9.00, +11.60, +9.00 | [+6.27, +13.47] | [+5.27, +14.53] | [+6.14, +13.60] | Positive |
| MATH-500 | S−P | +1.13 | +2.20, −0.20, +1.40 | [−1.40, +3.67] | [−2.07, +4.40] | [−1.90, +4.17] | Inconclusive |
| GSM8K | P−L | −6.62 | −7.05, −5.84, −6.97 | [−8.62, −4.68] | [−9.15, −4.12] | [−8.31, −4.93] | Negative |
| GSM8K | S−P | −0.94 | −0.61, −1.59, −0.61 | [−2.25, +0.38] | [−2.60, +0.73] | [−2.35, +0.48] | Inconclusive |

We resampled questions 100,000 times per comparison with the three seed scores kept together. The Bonferroni-adjusted intervals target 95% coverage over four contrasts, conditional on the fitted models. A direction requires the adjusted interval to exclude zero and every seed to have that sign. The paired seed t intervals with two degrees of freedom describe a different source of uncertainty. Three seeds cannot establish population stability. The joint prediction requires P−L positive on MATH-500 and negative on GSM8K.

### What if missing answers earned credit?

| Task | Contrast | Mean | Possible range | Same strict sign on all seeds after rescoring? |
|---|---|---:|---|---|
| MATH-500 | P−L | +9.87 | [−11.07, +21.07] | No |
| MATH-500 | S−P | +1.13 | [−10.07, +12.20] | No |
| MATH-500 | S−L | +11.00 | [−9.93, +22.07] | No |
| GSM8K | P−L | −6.62 | [−6.62, −6.49] | Yes |
| GSM8K | S−P | −0.94 | [−1.06, −0.66] | Yes |
| GSM8K | S−L | −7.56 | [−7.56, −7.28] | Yes |

The prefix gave 148 more correct grades than the endpoint on MATH-500 and 146 fewer missing answers. These are separate totals. They need not involve the same questions. Crediting missing answers to the endpoint alone could erase the gain. On GSM8K the prefix gave 262 fewer correct grades, with only five missing answers. Even crediting all five leaves the prefix behind on every seed.

We spot-checked a correct, wrong and missing grade on each benchmark without changing the grader. One MATH-500 response gave the same interval as the reference but omitted the variable and membership symbol in the extracted field. It scored zero. One missing grade contained prose with a proposed answer outside the expected format. Extracted and unextracted responses can both be misclassified. The bounds cover only the latter.

All comparisons reuse the earlier test sets. The new implementation batches across epoch boundaries. Its exact 352 and 1,920 presentations need not reproduce the earlier Trainer's counts. Continued training changes repetition, accumulated optimization and learning rates together. These results identify neither the value of filtering nor a change in mathematical reasoning.

## Could missing answers explain the earlier tradeoff?

The [earlier grades](results/historical.json) agreed exactly with Experiment 14 for every seed and question. The table pools three seeds per schedule. If an unextracted answer might receive credit, grant every such answer to the second arm alone for the lower bound and to the first arm alone for the upper bound. Extracted answers keep their original grades.

| Task | Unextracted at 11 | Unextracted at 60 | 11 minus 60, points | Worst-case range |
|---|---:|---:|---:|---:|
| MATH-500 | 163/1,500 | 298/1,500 | +9.80 | [−10.07, +20.67] |
| GSM8K | 7/3,957 | 0/3,957 | −7.15 | [−7.15, −6.97] |

On MATH-500, missing answers could erase the observed gain. On GSM8K, they cannot erase the loss in any of the three seeds. These [bounds](results/historical_summary.json) describe sensitivity to missing answers only. They are not confidence intervals and do not cover incorrect extractions. The original predictions and aggregate results predate this diagnostic.

## Minute-45 snapshot

At the minute-45 snapshot (12-30-2026 20:29 CST), all nine adapters were saved, with 0/18 benchmark files and 0/16,371 generations archived. The first engine (2225470, parent 2214730) failed during the FlashInfer sampling kernel build before generating any answers. Its exit trap showed 0 MiB. The direct retry on skampere2 GPU 6 started at 20:28:57 CST (shell 2256117, no Slurm job, generate2.log), disabling the optional FlashInfer sampler under unchanged greedy decoding. No further polling. [Snapshot](results/minute45.json). The harvest command for this snapshot is below. Copy only output metadata and predictions, then run `python3 pack.py ./runs` here for a complete archive or add `--partial` for an incomplete one.

```bash
rsync -a --include='*/' --include='receipt.json' --include='environment.json' --include='engine.json' --include='preds_*.jsonl' --exclude='*' skampere2:/lfs/skampere2/0/brando9/lean4ai_exp16_30Dec2026/runs/ ./runs/
```

**Final harvest, 20:36 CST.** The same retry finished at 20:35 CST. The engine completed all requests, the process manager terminated a remaining worker during teardown and the exit check reported 0 MiB on device 6. We checked all IDs and reference labels in 18/18 files before the statistical tests and then rechecked every raw file hash. No work remains on SNAP for this experiment. New paid spend was $0.00.

## Replay

The [receipts](results/receipts.json) record the model revision, environment, adapter hashes, step sizes, supervised token counts, losses and gradient norms. Within each seed the two runs started with identical adapters. Training order matched the frozen stream and the 11-step prefix of the longer run. The [aligned grades](results/new.json) follow sorted benchmark IDs. The code uses 1 for correct, 0 for an extracted wrong answer and ? for missing. Raw generations stay on cluster scratch.

Run `python3 verify_numbers.py | diff -u results/summary.json -` and `python3 verify_numbers.py --historical | diff -u results/historical_summary.json -` here using NumPy 2.2.6. The [full summary](results/summary.json) includes every seed and missing-answer bound. See the [checkpoint](CKPT_wave4.md) for execution details.

[Light QA](light_qa.md) passed for both experiments. The minute-45 snapshot precedes the final results. No additional training or scoring jobs are active.

**TLDR-end:** [lean4ai: Experiment 16] All nine checkpoints evaluated. Earlier stopping gained 9.87 MATH-500 points and lost 6.62 on GSM8K. The schedule-only test was inconclusive.
