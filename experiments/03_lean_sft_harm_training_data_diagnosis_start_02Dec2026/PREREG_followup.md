# Preregistration: Exp 03 GPU follow-up, format-instruction recovery at 2M tokens (12-02-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/PREREG_followup.md>

**TLDR:** This is an exploratory, single-seed, reduced-scale (`2,000,000` tokens per arm) follow-up chosen by frontier consensus (README, decision D1). We retrain `lean_unfiltered` and `nl_math_control` with Exp 01's unchanged `train_sft.py` and evaluate each adapter, plus the untouched base, twice. One eval uses the Exp 01 prompt. The other adds `Put your final answer within \boxed{}.` to the prompt (`eval_formatted.py`). Question: how much of the Lean arm's MATH-500 deficit does an explicit answer-format instruction recover? All scores are benchmark scores (no Lean check, no DT). This file is frozen before any follow-up job starts.

## Cells

| Cell | Training data | Rows | Steps (micro 2 x accum 16) | Evals |
|---|---|---|---|---|
| `lean_2M` | first `2M` tokens of the Exp 01 `lean_unfiltered` shuffle (`results/manifest_2M.json`) | `6,750` | `211` | Exp 01 prompt; boxed instruction |
| `nl_2M` | first `2M` tokens of the Exp 01 `nl_math_control` shuffle | `3,962` | `124` | Exp 01 prompt; boxed instruction |
| `base` | none | n/a | n/a | Exp 01 prompt; boxed instruction |

Recipe: Exp 01 defaults (LoRA `r=16`, `alpha=32`, dropout `0.05`, `lr 2e-5` cosine, 5% warmup, 1 epoch, `max_seq_len 1024`), seed `42`. Eval: Exp 01 `eval_math.py`, greedy, `max_new_tokens=1024`, MATH-500 (`n=500`) and GSM8K test (`n=1,319`). The only change is `--batch-size 16` instead of 2, to fit the night. It applies to every cell, so all cells in this follow-up are comparable to each other. Exp 01 numbers are a reference only, not a paired comparison. Host: SNAP `skampere1`, one A100-80GB per cell, logs under `/lfs/skampere1/0/brando9/lean4ai_exp03/logs/`.

## Predictions (written before any job)

Gap = `lean_2M` minus `nl_2M` MATH-500 benchmark score; recovery = 1 - gap(instructed) / gap(Exp 01 prompt).

- **P1 (format drift reproduces at 2M):** Under the Exp 01 prompt, `lean_2M`'s MATH-500 no-`\boxed{}` share exceeds `nl_2M`'s by at least `15 pp`.
- **P2 (instruction moves format):** The instruction raises `lean_2M`'s MATH-500 `\boxed{}` share by at least `10 pp`.
- **P3 (partial recovery):** Recovery on MATH-500 is between `0.2` and `0.8`. Below `0.2` means the deficit is mostly not format. Above `0.8` means it is mostly format.
- **P4 (GSM8K):** GSM8K answers are already 100% extracted, so the GSM8K gap changes by less than `3 pp` in absolute value under the instruction.
- **Null-result guard:** if `nl_2M` minus `base` on MATH-500 (Exp 01 prompt) is below `+5 pp`, the 2M recipe is too weak to show the Exp 01 effect, and P1-P4 are reported as uninformative.

## Analysis

`analyze_followup.py` (written after the jobs, using only this plan) reports per-cell accuracy with Wilson 95% CIs, `\boxed{}` and no-answer shares, paired exact McNemar tests on identical problems, and the recovery ratio with a 10,000-draw problem bootstrap CI (seed `20261202`). There is one training seed: the CIs capture problem sampling, not seed variance. This is an exploratory result and cannot overturn Exp 01's preregistered decision.
