# Preregistration: Exp 12, Wave 2 Mini-Scale Controlled Factorial — Lean-Checked Modern Mathlib `v4.35.0` Survivors (`n = 167`) vs. Bare-ID Prompt vs. Unfiltered LeanDojo vs. NL Math Control (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/PREREG.md>

**Date:** 12-26-2026 (frozen before any Exp 12 GPU training or evaluation job launches)

**TLDR:** Directly bridges the paper's two halves — the Lean-checked Mathlib `v4.35.0` round-trip fidelity filter (`167` survivors) and downstream `Qwen3-4B-Base` LoRA fine-tuning — in a clean 4-arm matched-budget, matched-step (`60` optimizer updates, exact same step scale as `nl_1M`'s `63` updates) factorial across seeds `42, 43, 44` on SNAP `mercury2`. Explicitly scoped as a **Wave 2 mini-scale pilot** (~54k unique tokens per arm, cycled to `60` updates across all 4 arms identically), not a 2M-token claim. All accuracy metrics are **benchmark scores** (instructed-boxed MATH-500 & GSM8K with frozen grader v2.1 + 0-shot option log-prob MMLU Math; no Lean check, no differential testing).

## 1. Four Matched Arms (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32, dropout=0.05`, `LR=2e-5`, `--max-steps 60`, seeds `42, 43, 44`)

All four arms are packed to the **exact token count `B`** of all `167` Lean-checked Mathlib `v4.35.0` round-trip survivors (`experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2_survivors.jsonl`) under the `Qwen/Qwen3-4B-Base` tokenizer (`max_seq_len=1024`), and trained for the exact same **`60` optimizer updates** (`effective batch = 32`):

| Arm | Source | Prompt Format | Isolates |
|---|---|---|---|
| `wave2_filtered_nlprompt` | `167` Lean-checked Mathlib `v4.35.0` survivors | Real NL theorem statement (`theorem_in_words_v2`) | Filtered modern Mathlib + NL statement prompt |
| `wave2_filtered_idprompt` | Exact same `167` survivors (trimmed/matched to `B`) | Bare identifier (`Theorem: {mathlib_decl}`) | Bare-identifier prompt confound (holding fidelity & corpus fixed) |
| `leandojo_unfiltered_54k` | Exact `B`-token prefix of `AI4M/leandojo-informalized` | Bare identifier (`Theorem: {full_name}`) | Unfiltered legacy 2023 LeanDojo vs. modern filtered Mathlib |
| `nl_math_54k` | Exact `B`-token prefix of `AI-MO/NuminaMath-CoT` | Real NL competition math problem | Matched-budget, matched-step NL math control |

## 2. Primary Contrasts & Decision Rules (MATH-500, two-sided paired `t`-test, `df = 2`, Bonferroni `0.05 / 3 = 0.0167`)

1. **Prompt-structure effect:** `wave2_filtered_nlprompt - wave2_filtered_idprompt` (tests whether giving a real NL statement in the prompt instead of a bare Lean identifier improves MATH-500).
2. **Fidelity + modernity effect:** `wave2_filtered_nlprompt - leandojo_unfiltered_54k` (tests whether Lean-checked modern Mathlib `v4.35.0` survivors beat unfiltered 2023 LeanDojo at matched token & step budget).
3. **Filtered Lean vs. NL control:** `wave2_filtered_nlprompt - nl_math_54k` (and vs. instructed `base` `54.80%`; tests whether even Lean-checked, modern, NL-prompted Mathlib proofs beat or trail computational NL math SFT).

Secondary: GSM8K (`n=1,319`) and 0-shot option log-probability MMLU Math (`n=470`) reported for all four arms.

## 3. Scope Caveat

Because `B` is ~54k unique tokens (~11 epochs to reach `60` updates), Exp 12 is a **mini-scale controlled Wave 2 pilot** testing direction and mechanism; it does not substitute for scaling the round-trip filter to 2M–8M unique tokens.
