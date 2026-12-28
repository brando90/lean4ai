# Preregistration: Exp 13 — Unconfounded Response-Token-Matched Wave 2 Prompt Isolation (All 167 Survivors) & Exp 10 Additive Content-Harm Control (12-28-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/PREREG.md>

**Date:** 12-28-2026 (frozen before any Exp 13 GPU training or evaluation job launches)

**TLDR:** Closes the two causal confounds identified in the Exp 10/12 audit (`experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/qa/agy_post_wave2_icml_qa.md`) on `Qwen/Qwen3-4B-Base` (LoRA `r=16, alpha=32, dropout=0.05`, `lr=2e-5`, seeds `42, 43, 44`, instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, frozen grader v2.1, plus 0-shot option log-probability MMLU Math `n=470`; all metrics are **benchmark scores**, no Lean check, no differential testing):
1. **Part 13A (Prompt-structure isolation on ALL 167 survivors):** Holds the exact same **167** Mathlib `v4.35.0` round-trip survivors, exact same **30,215** supervised response tokens (0 truncation in either arm; `max_tot = 922 <= 1024` for NL prompt, `max_tot = 526 <= 1024` for bare-ID prompt), exact same **167** rows, exact same **60** optimizer updates (`11.50` epochs), and exact same per-seed shuffle order (`data_seed = seed`) fixed under response-only loss masking (`-100` on prompt tokens).
2. **Part 13B (Exp 10 pure additive content-harm control at fixed NL dosage):** Trains `nl_373k_1epoch` (exact `372,643`-token prefix of `nl_1M`, 1 epoch, `~24` steps, zero repetition — matching the exact `~373k` NL tokens consumed in `mix_63steps` without adding the `~373k` Lean tokens) to cleanly separate pure additive Lean content harm (`mix_63steps - nl_373k_1epoch`) from NL-dosage dilution (`mix_63steps - nl_1M`).

## 1. Arms (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32`, `lr=2e-5`, seeds `42, 43, 44`)

| Part | Arm | Rows | Total Tokens | Supervised Response Tokens | Updates | Isolates |
|:--|:--|--:|--:|--:|--:|:--|
| 13A | `wave2_all167_nlprompt` | 167 | 71,941 | **30,215** | 60 | All 167 Mathlib `v4.35.0` survivors with NL theorem prompt |
| 13A | `wave2_all167_idprompt` | 167 | 33,189 | **30,215** | 60 | Exact same 167 survivors, identical 30,215 response tokens, bare-ID prompt |
| 13B | `nl_373k_1epoch` | ~750 | 372,643 | exact prefix of `nl_1M` | ~24 (1 ep) | Exact NL-only dosage of Exp 10 `mix_63steps` without added Lean tokens |

## 2. Preregistered Primary Contrasts & Decision Rules (MATH-500, two-sided paired `t`-test, `df = 2`)

- **H13A (Prompt-structure isolation, $\alpha = 0.05$):** `wave2_all167_nlprompt - wave2_all167_idprompt` on MATH-500.
  - **Prompt-structure confirmed:** positive on 3/3 seeds and two-sided $p < 0.05$. Also check MATH-500 format-sufficiency upper bound (`acc_id + noans_id < acc_nl`) to distinguish extraction recovery from substantive reasoning recovery, and compare `wave2_all167_nlprompt` against Exp 04 `base` (`54.80%`) and Exp 12 `nl_math_54k` (`67.20%`, exploratory cross-run reference on identical hardware).
- **H13B (Pure additive Lean content harm at fixed NL dosage, $\alpha = 0.05$):** Exp 10 `mix_63steps` (same host/model/seeds `42, 43, 44`, `58.07%` MATH-500) minus `nl_373k_1epoch` on MATH-500.
  - **Pure additive content harm confirmed:** `mix_63steps - nl_373k_1epoch < 0` on 3/3 seeds and two-sided $p < 0.05$.
  - **Dilution-only / neutral:** $p \ge 0.05$ or CI spans 0 (meaning Exp 10's `-10.20 pp` vs `nl_1M` is explained by NL-dosage reduction from `1,000k` to `373k` rather than additive harm from the `373k` Lean tokens).

Secondary outcomes: GSM8K (`n=1,319`), 0-shot option log-probability MMLU Math (`n=470`), and per-arm boxed/no-answer rates for all arms.
