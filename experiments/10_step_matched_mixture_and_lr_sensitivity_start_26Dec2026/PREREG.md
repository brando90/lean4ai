# Preregistration: Exp 10, Step-Matched Mixture (`mix_63steps`, `nl_1M_170steps`) & Learning-Rate Sensitivity (`LR = 5e-6`, 124 Steps) on `Qwen3-4B-Base` (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/PREREG.md>

**Date:** 12-26-2026 (frozen before any Exp 10 GPU training or evaluation job launches)

**TLDR:** Resolves two major optimization confounds flagged by `agy`, Codex, and Grok QA on Exp 05/09: (A) `mix_2M` (`170` updates) vs. `nl_1M` (`63` updates) was unmatched in optimizer steps and inconclusive (`-6.67 pp`, `p = 0.0321`), while `nl_1M` beat `nl_2M` (`124` updates) by `+4.27 pp` (`p = 0.0039`); (B) all controlled runs used one learning rate (`LR = 2e-5`). Exp 10 runs four step-matched 3-seed arms (`seeds 42, 43, 44`) on `Qwen/Qwen3-4B-Base` (SNAP `mercury2` RTX A4000s): `mix_63steps`, `nl_1M_170steps`, `lean_2M_lr5e6` (`124` steps), and `nl_2M_lr5e6` (`124` steps). All accuracy metrics are **benchmark scores** (instructed-boxed MATH-500 & GSM8K with frozen grader v2.1 + 0-shot option log-prob MMLU Math; no Lean check, no differential testing).

## 1. Arms & Exact Controls (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32, dropout=0.05`, seeds `42, 43, 44`)

| Arm | Training Data (Exp 04/05 exact JSONLs) | LR | `--max-steps` | Comparator | Question Settled |
|---|---|---:|---:|---|---|
| `mix_63steps` | `mix_2M.jsonl` (1M Lean + 1M NL) | `2e-5` | `63` | Exp 05 `nl_1M` (`63` steps, `68.27%`) | Does adding Lean harm at equal `63` updates? |
| `nl_1M_170steps` | `nl_1M.jsonl` (1M NL, multi-epoch) | `2e-5` | `170` | Exp 05 `mix_2M` (`170` steps, `61.60%`) & `nl_1M` (`63` steps) | Does `mix_2M` still trail at equal `170` updates, and does over-stepping explain `nl_1M > nl_2M`? |
| `lean_2M_lr5e6` | `lean_unfiltered.jsonl` (2M Lean) | `5e-6` | `124` | `nl_2M_lr5e6` (`124` steps) & `base` (`54.80%`) | Does `4×` lower LR remove the `-15.4/-16.0 pp` Lean deficit? |
| `nl_2M_lr5e6` | `nl_math_control.jsonl` (2M NL) | `5e-6` | `124` | `lean_2M_lr5e6` (`124` steps) & `base` (`54.80%`) | Matched low-LR NL control |

## 2. Primary Decision Rules (MATH-500, two-sided paired `t`-test, `df=2`, Bonferroni `p < 0.025`)

1. **Step-matched mixture at 63 updates (`mix_63steps - nl_1M`):**
   - *Active content harm at 63 steps:* `d < 0` on `3/3` seeds and `p < 0.025`.
   - *Inert at 63 steps:* `|mean d| <= 1.5 pp` and `p >= 0.025`.
   - Otherwise *inconclusive / moderate shift*.
2. **Step-matched mixture at 170 updates (`mix_2M - nl_1M_170steps`):** Same rule (`d < 0` on `3/3` seeds and `p < 0.025` -> active harm at 170 steps; `|mean d| <= 1.5 pp` -> inert). Also report `nl_1M_170steps - nl_1M` (tests whether extra NL updates cause LoRA over-stepping).
3. **LR sensitivity (`lean_2M_lr5e6 - nl_2M_lr5e6`):** `d < 0` on `3/3` seeds and `p < 0.025` -> **LR-overfitting confound ruled out**.

Secondary: GSM8K (`n=1,319`) and 0-shot option log-probability MMLU Math (`n=470`) reported for all four arms.
