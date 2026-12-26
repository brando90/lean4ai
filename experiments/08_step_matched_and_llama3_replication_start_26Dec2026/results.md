# Experiment 08a Results: Optimizer-Step-Matched Lean Control (`lean_124steps`, Qwen3-4B-Base) (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results.md>

**Status:** SNAP `mercury2` cells DONE (`ALL_EXP08A_CELLS_DONE` 12-26-2026 00:16 PST). Analysis, independent recompute, and two-lane non-Anthropic QA DONE.
**Last updated:** 12-26-2026 03:15 CST

All accuracy metrics are **benchmark scores** (instructed-boxed MATH-500 and GSM8K, frozen grader v2.1, plus 0-shot option log-probability MMLU Math; no Lean check, no differential testing). Plan frozen before launch in [`PREREG.md`](PREREG.md).

## TLDR

Capping unfiltered Lean SFT at the same **124 optimizer updates** as `nl_2M` does **not** remove the MATH-500 deficit. `lean_124steps − nl_2M` is negative on seeds 42, 43, and 44 (deltas −15.6, −16.0, −16.4 pp; mean **−16.00 pp**; paired t = −69.282, df = 2, two-sided **p = 0.000208**). `lean_124steps − base` is also negative on all three seeds (mean **−6.80 pp**, p = 0.000288). The preregistered verdict is **step-confound ruled out**.

There is no partial recovery relative to the 211-step `lean_2M` arm: `lean_124steps − lean_2M` mean **−0.60 pp** (p = 0.095), which is not above the +2 pp recovery line.

Each `lean_124steps` seed recorded `global_step = 124` and `train_tokens = 2000000`.

## Benchmark scores

MATH-500 (n = 500) and GSM8K (n = 1,319), instructed-boxed, grader v2.1. Seed order 42 / 43 / 44.

| Arm | MATH-500 42 / 43 / 44 | MATH-500 mean | GSM8K 42 / 43 / 44 | GSM8K mean |
|---|---|---:|---|---:|
| `base` | 54.8 | 54.8 | 75.28 | 75.28 |
| `nl_2M` | 63.6 / 64.2 / 64.2 | 64.00 | 87.26 / 88.63 / 87.04 | 87.64 |
| `lean_2M` | 48.8 / 48.4 / 48.6 | 48.60 | 85.22 / 85.97 / 85.90 | 85.70 |
| `lean_124steps` | 48.0 / 48.2 / 47.8 | 48.00 | 85.67 / 85.67 / 85.90 | 85.75 |

Counts for `lean_124steps`: MATH-500 240, 241, 239; GSM8K 1130, 1130, 1133.

Saved online GSM8K flags differ from grader v2.1 on 4, 7, and 5 items (seeds 42, 43, 44). MATH-500 online flags match grader v2.1. Reported benchmark scores use grader v2.1.

## MATH-500 contrasts (`lean_124steps` minus comparator)

| Contrast | Seed 42 | Seed 43 | Seed 44 | Mean | t | two-sided p | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---|
| `lean_124steps − nl_2M` | −0.156 | −0.160 | −0.164 | −0.1600 | −69.282 | 0.000208 | [−0.1699, −0.1501] |
| `lean_124steps − base` | −0.068 | −0.066 | −0.070 | −0.0680 | −58.890 | 0.000288 | [−0.0730, −0.0630] |
| `lean_124steps − lean_2M` | −0.008 | −0.002 | −0.008 | −0.0060 | −3.000 | 0.095466 | [−0.0146, +0.0026] |

Preregistered rule applied: **step-confound ruled out**. Partial step-count effect: no. Step-confound explains harm: no.

## GSM8K contrasts

| Contrast | Mean | two-sided p |
|---|---:|---:|
| `lean_124steps − nl_2M` | −0.0190 | 0.074074 |
| `lean_124steps − lean_2M` | +0.0005 | 0.839872 |
| `lean_124steps − base` | +0.1046 | 0.000053 |

## MMLU Math (0-shot option log-probability, pooled n = 470)

| Arm | Pooled benchmark score, seeds 42 / 43 / 44 | Mean |
|---|---|---:|
| `base` | 54.26 | 54.26 |
| `nl_2M` | 55.32 / 54.89 / 54.68 | 54.96 |
| `lean_2M` | 53.62 / 53.83 / 54.47 | 53.97 |
| `lean_124steps` | 52.98 / 52.55 / 53.40 | 52.98 |

| Contrast | Mean | two-sided p |
|---|---:|---:|
| `lean_124steps − nl_2M` | −0.0199 | 0.030439 |
| `lean_124steps − lean_2M` | −0.0099 | 0.033908 |
| `lean_124steps − base` | −0.0128 | 0.035099 |

MMLU is secondary. The preregistered decision uses MATH-500.

## Checks

- `analyze_exp08a.py` wrote `results/exp08a_summary.json`.
- `recompute_exp08a.py` independently regraded the raw predictions and reported **0 mismatches** against that summary (`results/independent_recompute_exp08a.json`).
- Comparators: seed 42 boxed predictions from Exp 03 follow-up; seeds 43 and 44 boxed predictions from Exp 04; MMLU comparators from Exp 05.

## QA

Round-robin first named Stanford Claude. That lane was skipped under the Dec 22 Anthropic/Opus 5.6 protection rule because this is math QA.

- [`results/qa/codex_vals_exp08a_qa.md`](results/qa/codex_vals_exp08a_qa.md): vals-codex, gpt-6.3-astra. **PASS**, step-confound ruled out.
- [`results/qa/agy_exp08a_qa.md`](results/qa/agy_exp08a_qa.md): personal-google-agy, gemini-4-carbon-high, after grok-ultra failed to start (`Claude model check failed`) and GitHub Copilot was skipped as ineligible for experiment QA. **PASS**, step-confound ruled out.

## Exp 08b

Not launched in this pass. SNAP `skampere1` had no idle 80GB A100: every GPU had a resident compute process.

**TLDR-end:** [lean4ai: exp08a] Matching Lean SFT to 124 optimizer steps leaves the MATH-500 benchmark score 16.00 pp below `nl_2M` on average, negative on all 3 seeds, p = 0.000208, and 6.80 pp below base. The preregistered verdict is step-confound ruled out. Both non-Anthropic QA lanes passed.

