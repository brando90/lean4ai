# Preregistration: controlled informalized-Lean SFT, Qwen3-4B (11-29-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/PREREG.md>

**Date:** 11-29-2026

**TLDR:** Wave 1 tests whether LoRA supervised fine-tuning (SFT) on public non-Claude informalized Lean text beats a token-matched natural-language math control on MATH-500 and GSM8K, under one recipe and seeds 42, 43, and 44. The Lean-checked filtered arm is Wave 2. Every accuracy is a benchmark score: no Lean check and no differential testing (no DT).

This file is frozen before any Wave 1 training or evaluation job from this folder. Do not change the hypothesis, arms, recipe, token budget, seeds, or decision rule after those jobs start.

## Hypothesis

**H1.** Supervised fine-tuning on informalized Lean 4 proofs improves natural-language math reasoning over a token-matched non-Lean natural-language math SFT control under identical hyperparameters and at least three seeds.

The confirmatory comparison is `lean_unfiltered` minus `nl_math_control`. The untouched base model is a reference, not the control that H1 names.

## Base model

`Qwen/Qwen3-4B-Base`.

On Sherlock the weights are already cached. Jobs set `HF_HOME` to `${HF_HOME:-/scratch/users/brando9/.huggingface}`. Python takes every output directory from the batch script, under `$SCRATCH/lean4ai_exp01`.

## Wave 1 arms

Three arms. Six training cells: two SFT arms times three seeds. The base arm is eval-only and has no seed.

| Arm | What runs | Data |
|---|---|---|
| `base` | Eval only | None |
| `lean_unfiltered` | LoRA SFT, then eval | `AI4M/leandojo-informalized` (public DeepSeek-Math informalizations, not Claude) |
| `nl_math_control` | LoRA SFT, then eval | `AI-MO/NuminaMath-CoT`, token-budget matched to `lean_unfiltered` |

Shared prompt template, used for both training arms and for evaluation prompts:

```text
Problem:
{problem}

Solution:
```

The completion is the solution text. For `AI4M/leandojo-informalized` the problem line is `Theorem: {full_name}` and the solution is the `informalization` field, unless the row already has `problem`/`solution` or `informal_statement`/`informal_proof`. For `AI-MO/NuminaMath-CoT` the problem and solution columns are used. Rows with an empty problem or solution are dropped. The script prints the column names it sees and exits if none of the expected fields exist.

## Dataset license gap

`AI4M/leandojo-informalized` currently has an empty Hugging Face license field (`cardData.license: []`). Record this gap in `data/data_manifest.json` when the data are built. Re-check the Hub card before any public derivative dataset release. This preregistration does not grant that release.

`AI-MO/NuminaMath-CoT` is a separate corpus used only as the control.

## Wave 2

`lean_filtered`, the Lean-checked round-trip filtered arm, is Wave 2. The existing 167/200 pilot is too small for this SFT token budget. Scaling that filter has to happen before a filtered training arm exists. Wave 1 does not train on the 167 surviving statements and does not claim a filtered-data result.

## Token-matching protocol

Default `--target-tokens 8000000` (8,000,000 tokens per arm).

1. Shuffle each corpus with seed 42.
2. Tokenize with `Qwen/Qwen3-4B-Base`, `add_special_tokens=False`.
3. A training sequence is prompt ids, response ids, and one end-of-sequence id, truncated to `max_seq_len=1024`.
4. Take whole sequences while they fit. Shorten the last sequence so the sum does not pass the budget.
5. If either corpus cannot supply the target, set the shared budget to the smaller achieved count and pack both arms to that same count.
6. Repeat the pack until the two arms report the same token total. `data/data_manifest.json` stores that total, the row counts, and the SHA-256 of each JSONL file.

Both arms then train for one epoch on their JSONL. That is the fixed token exposure. Examples are not repeated to fill a step budget.

## Training recipe

Identical for `lean_unfiltered` and `nl_math_control`.

| Knob | Value |
|---|---|
| Method | LoRA |
| `r` | 16 |
| `lora_alpha` | 32 |
| `lora_dropout` | 0.05 |
| Target modules | `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj` |
| Precision | bf16 |
| Gradient checkpointing | on |
| Learning rate | `2e-5` |
| Schedule | cosine, warmup ratio 0.05, passed as integer `warmup_steps` (`round(ratio * optimizer_steps)`, at least 1 when there is more than one step). transformers 5 has no `warmup_ratio` argument. |
| Micro-batch | 2 |
| Gradient accumulation | 16 |
| Effective batch | 32 |
| `max_seq_len` | 1024 |
| Seeds | 42, 43, 44 |
| Loss | response tokens only (prompt tokens masked) |

Loss is a training diagnostic, not a benchmark score.

Slurm jobs use one L40S (48 GB), 8 CPUs, 64 GB RAM, `--requeue`, and a 24 hour wall clock for each training cell. Checkpoints every 100 steps, two checkpoints kept, so a requeue resumes instead of starting over. The prepare-and-base job uses a 6 hour wall clock.

## Evaluation

Greedy decoding: `temperature=0`, `do_sample=False`, `max_new_tokens=1024`.

| Benchmark | Source | Split | Size |
|---|---|---|---|
| MATH-500 | `HuggingFaceH4/MATH-500` | test | 500 |
| GSM8K | `openai/gsm8k` config `main` | test | 1,319 |

MATH-500 uses the last `\boxed{...}` span, then a `####` line. That rule is unchanged.

GSM8K, amended 12-01-2026 before any SFT cell finished (only the base eval had been started): stop at the next `Problem:` or `Question:` line, then take a `####` answer if present, else a `\boxed{}` span, else the last number before that cutoff. Commas in numbers are stripped. A generation with none of those is incorrect and marked `answer_unrecoverable`. Regrading can recover an answer only when it is already in `pred_raw`. If `max_new_tokens` cut the generation off before any number, regrading cannot invent it and that item has to be regenerated.

Grading normalizes commas, LaTeX wrappers, fractions, and trailing zeros, then checks string equality and, if needed, symbolic equality. A SymPy failure counts as not equivalent. It does not abort the cell.

Each cell writes `preds_math500.jsonl`, `preds_gsm8k.jsonl`, `eval_summary.json`, and `CELL_DONE`. Predictions append and skip ids already in the JSONL, so a requeue does not repeat finished items.

Every reported accuracy is a **benchmark score**. It is not Lean-checked. No differential testing.

`eval_summary.json` stores `n_correct`, `n_total`, accuracy, and a Wilson 95% interval.

## Statistical decision rule

Confirmatory family: the primary contrast on MATH-500 and the same contrast on GSM8K (2 tests). Bonferroni threshold `0.05 / 2 = 0.025` per benchmark.

For each benchmark and each seed `s` in `{42, 43, 44}`:

`d(s) = accuracy(lean_unfiltered, s) - accuracy(nl_math_control, s)`

Report the three deltas, their mean, and a two-sided paired t-test on those three deltas (`df = 2`). Wilson intervals are per cell, not on the difference.

**H1 is supported only if, on both benchmarks, the mean delta is positive and the two-sided p-value is below 0.025.** Otherwise H1 is not supported. Missing cells mean the decision is incomplete. Do not impute.

Secondary contrasts, not part of the H1 gate:

- `lean_unfiltered - base`, pairing each training seed with the single base eval
- `nl_math_control - base`, same way

The base arm is one measurement, so those secondary contrasts are not two independent training replicates. A six-test Bonferroni note (`0.05 / 6`) is reported beside them for readers who want every contrast in one family. It does not replace the two-test gate above.

With three seeds this t-test has low power. That is a property of the preregistered design, not a reason to change the rule after seeing scores.

## What this folder will not claim

Wave 1 does not estimate a filtered-data effect, does not check answers in Lean, and does not release a derivative training set while the LeanDojo informalization license field is empty.
