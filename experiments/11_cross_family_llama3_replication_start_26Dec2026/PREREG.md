# Preregistration: Exp 11, Cross-Family Replication on `NousResearch/Meta-Llama-3.1-8B` (Step-Matched, 3 Seeds, Sherlock L40S) (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/11_cross_family_llama3_replication_start_26Dec2026/PREREG.md>

**Date:** 12-26-2026 (frozen before any Exp 11 GPU training or evaluation job launches)

**TLDR:** Addresses the #2 ICML 2027 criticism ("single model family `Qwen3-4B-Base`") by replicating Exp 04 + Exp 08a on an ungated 8B non-Qwen base model family (`NousResearch/Meta-Llama-3.1-8B`), retokenized with Llama-3.1's own tokenizer to exact `2,000,000` tokens per arm, with `lean_2M` capped at `nl_2M`'s exact `global_step` (step-matched, zero step-count confound!), across seeds `42, 43, 44`. Evaluated on instructed-boxed MATH-500 (`n=500`) and GSM8K (`n=1,319`) with frozen grader v2.1 plus 0-shot option log-probability MMLU Math (`n=470`). All accuracy metrics are **benchmark scores** (no Lean check, no differential testing).

## 1. Model, Data, & Recipe

- **Base model:** `NousResearch/Meta-Llama-3.1-8B` (ungated HuggingFace mirror of Meta-Llama-3.1-8B).
- **Token-matched corpora (Llama-3.1 tokenizer, `add_special_tokens=False`, `shuffle_seed=42`, `max_seq_len=1024`, exact `2,000,000` tokens per arm):**
  - `lean_unfiltered`: `AI4M/leandojo-informalized` (`Theorem: {full_name}` -> `informalization`).
  - `nl_math_control`: `AI-MO/NuminaMath-CoT` (`problem` -> `solution`).
- **Step matching:** `nl_2M` trains for 1 full epoch (`NL_STEPS = ceil(len(nl_rows) / 32)`). `lean_2M` trains with `--max-steps $NL_STEPS` so both arms execute the exact same number of optimizer updates (`global_step`).
- **LoRA recipe:** identical to Exp 01/04/08a (`r=16, alpha=32, dropout=0.05`, `q/k/v/o/gate/up/down_proj`, `lr=2e-5`, cosine, `warmup_ratio=0.05` integer steps, `micro_batch=2`, `grad_accum=16`, effective batch `32`, `bf16`, response-only loss masking, seeds `42, 43, 44`).
- **Hardware:** Stanford Sherlock `gpu` partition (`L40S 48 GB`, 1 GPU per task, Slurm array `--array=0-5` dependent on `prepare_and_eval_base`).

## 2. Primary & Secondary Decision Rules

- **Primary (MATH-500 & GSM8K instructed-boxed, grader v2.1):** For `d_b(s) = acc(lean_2M, s) - acc(nl_2M, s)` across seeds `{42, 43, 44}`, two-sided paired `t`-test (`df=2`), Bonferroni `p < 0.025`:
  - **H1-Llama3 supported:** `mean d > 0` and `p < 0.025` on both MATH-500 and GSM8K.
  - **H1-Llama3 refuted (harm):** on MATH-500 `d < 0` on all `3/3` seeds and `p < 0.025`.
  - Otherwise **inconclusive on Llama-3.1-8B**.
- **Secondary:** `lean_2M - base`, `nl_2M - base`, MATH-500 format-sufficiency upper bound (`UB_lean < acc_nl` on 3/3 seeds), and zero-format-confound 0-shot option log-probability MMLU Math (`abstract_algebra`, `college_mathematics`, `high_school_mathematics`, pooled `n=470`).

## 3. Not Claimed

Uses unfiltered `AI4M/leandojo-informalized` (not round-trip-filtered data). All numbers are **benchmark scores** (no Lean check, no DT).
