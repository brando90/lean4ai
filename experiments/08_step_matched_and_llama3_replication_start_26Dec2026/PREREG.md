# Preregistration: Exp 08 — Optimizer-Step-Matched Control (08a, Qwen3-4B-Base) & Cross-Family Replication (08b, Meta-Llama-3.1-8B) (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md>

**Date:** 12-26-2026 (frozen before any Exp 08 GPU training or evaluation launches)

**TLDR:** Addresses the two highest-priority empirical gaps identified by Exp 07's two-lane round-robin ICML 2027 audit: (08a) matching optimizer updates (`max_steps=124`) on `Qwen/Qwen3-4B-Base` to rule out the +70.2% step-count confound (`211` vs. `124` updates in Exp 04), and (08b) replicating the controlled 2M-token Lean vs. NL SFT comparison on a second model family (`meta-llama/Meta-Llama-3.1-8B`, seeds `42, 43, 44`, retokenized for Llama-3.1 with matched optimizer updates). All accuracy metrics are **benchmark scores** (instructed-boxed MATH-500 & GSM8K with grader v2.1 + 0-shot log-prob MMLU Math; no Lean check, no differential testing).

## 1. Exp 08a: Optimizer-Step-Matched Control (`Qwen/Qwen3-4B-Base`, SNAP `mercury2` RTX A4000)

- **Question:** Does the `-15.4 pp` MATH-500 deficit of `lean_2M` vs. `nl_2M` (and `-6.2 pp` drop below `base`) persist when `lean_2M` is capped at the exact same `124` optimizer updates as `nl_2M`?
- **Arm:** `lean_124steps` — identical data (`lean_unfiltered.jsonl`), model (`Qwen/Qwen3-4B-Base`), LoRA recipe (`r=16, alpha=32, dropout=0.05, lr=2e-5, warmup_ratio=0.05, micro_batch=2, grad_accum=16, bf16`), and seeds (`42, 43, 44`) as Exp 04, with `--max-steps 124`.
- **Comparators:** Existing Exp 04 `nl_2M` (`124` steps, seeds `42, 43, 44`), `lean_2M` (`211` steps, seeds `42, 43, 44`), and untuned `base`.
- **Decision rule (MATH-500, two-sided paired t-test, df=2, Bonferroni `p < 0.025`):**
  1. **Step-confound ruled out:** `lean_124steps - nl_2M < 0` in 3/3 seeds and `p < 0.025` (and `lean_124steps - base < 0` in 3/3 seeds).
  2. **Partial step-count effect:** `lean_124steps - lean_2M > +0.02` (2 pp recovery) while still trailing `nl_2M`.
  3. **Step-confound explains harm:** `|mean(lean_124steps - nl_2M)| <= 0.015` or sign flip.

## 2. Exp 08b: Second Model Family Replication (`meta-llama/Meta-Llama-3.1-8B`, SNAP `skampere1` A100-80GB)

- **Question:** Does unfiltered informalized Lean SFT (`AI4M/leandojo-informalized`) also harm or underperform token-matched NL math SFT (`AI-MO/NuminaMath-CoT`) on a non-Qwen base model?
- **Model:** `meta-llama/Meta-Llama-3.1-8B` (cached locally on `skampere1`).
- **Arms:** `base` (eval-only), `lean_2M` (seeds `42, 43, 44`), `nl_2M` (seeds `42, 43, 44`).
- **Recipe:** LoRA `r=16, alpha=32, dropout=0.05`, all 7 proj modules, `lr=2e-5`, cosine, `warmup_ratio=0.05`, `micro_batch=2, grad_accum=16, max_seq_len=1024, bf16`, response-only loss masking. Both arms record exact `train_rows`, `train_tokens`, `supervised_tokens`, and `global_step`; `lean_2M` is capped at `nl_2M`'s exact `global_step` (step-matched) so the cross-family test is free of the step-count confound.
- **Evaluations:** Instructed-boxed MATH-500 (`n=500`), instructed-boxed GSM8K (`n=1,319`), grader v2.1, plus 0-shot option log-prob MMLU Math (`n=470`).
- **Decision rule:** Same as Exp 04 (`d(s) = acc(lean, s) - acc(nl, s)`, two-sided paired t-test, df=2, Bonferroni `p < 0.025`).

**TLDR-end:** [lean4ai: exp08_prereg] Frozen preregistration for Exp 08a (124-step-matched Qwen3-4B-Base Lean control on mercury2) and Exp 08b (Meta-Llama-3.1-8B cross-family replication on skampere1).
