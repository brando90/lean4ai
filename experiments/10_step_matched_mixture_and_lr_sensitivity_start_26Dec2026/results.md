# Exp 10 — Step-Matched Mixture & Learning-Rate Sensitivity (`lr=5e-6`)

**Status:** DONE (`12-27-2026`, `12/12` cells completed on SNAP `mercury2.stanford.edu`, graded with `sympy 1.13.1` + frozen grader v2.1, independently recomputed on Mac with `0` mismatches via [`recompute_exp10.py`](recompute_exp10.py))
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing).

## 1. Per-Arm Summary (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32`, 3 seeds `42, 43, 44`)

| Arm | Steps | LR | MATH-500 (`n=500`, 3-seed mean) | MATH-500 Boxed | GSM8K (`n=1,319`, 3-seed mean) | MMLU Math 0-shot (`n=470`, 3-seed mean) |
|:--|--:|--:|--:|--:|--:|--:|
| `mix_63steps` | 63 | `2e-5` | **58.07%** (`58.0, 58.0, 58.2%`) | 91.9% | **89.06%** | **54.40%** |
| `nl_1M_170steps` | 170 | `2e-5` | **64.07%** (`64.2, 62.8, 65.2%`) | 94.2% | **87.41%** | **55.32%** |
| `lean_2M_lr5e6` | 124 | `5e-6` | **52.07%** (`51.0, 52.0, 53.2%`) | 91.3% | **80.87%** | **54.26%** |
| `nl_2M_lr5e6` | 124 | `5e-6` | **65.67%** (`65.2, 67.6, 64.2%`) | 92.3% | **90.35%** | **55.11%** |

Reference Exp 04/05 arms (`lr=2e-5`): `base` MATH-500 `54.80%`, `nl_1M` (`63` steps) `68.27%`, `mix_2M` (`170` steps) `61.60%`, `nl_2M` (`124` steps) `64.00%`, `lean_124steps` (`124` steps) `48.00%`.

## 2. Preregistered Paired Contrasts (`df = 2`, two-sided paired `t`-test)

| Contrast | Benchmark | Mean Δ | 95% CI | `t` (`df=2`) | `p` (two-sided) | Prereg Verdict |
|:--|:--|--:|:--|--:|--:|:--|
| `mix_63steps - nl_1M` (63-step matched) | MATH-500 | **-10.20 pp** | `[-10.70, -9.70]` | -88.34 | `0.00013` | **`active_content_harm`** |
| `mix_2M - nl_1M_170steps` (170-step matched) | MATH-500 | **-2.47 pp** | `[-10.70, +5.76]` | -1.29 | `0.326` | `inconclusive_or_moderate_shift` |
| `nl_1M_170steps - nl_1M` (step effect on NL) | MATH-500 | **-4.20 pp** | `[-7.18, -1.22]` | -6.06 | `0.0261` | Multi-epoch NL degradation |
| `lean_2M_lr5e6 - nl_2M_lr5e6` (`lr=5e-6`, 124 steps) | MATH-500 | **-13.60 pp** | `[-19.46, -7.74]` | -9.99 | `0.00987` | **`lr_overfitting_ruled_out`** |
| `lean_2M_lr5e6 - base` (`lr=5e-6`, 124 steps) | MATH-500 | **-2.73 pp** | `[-5.47, 0.00]` | -4.30 | `0.0501` | Below base on 3/3 seeds |
| `lean_2M_lr5e6 - nl_2M_lr5e6` (`lr=5e-6`, 124 steps) | GSM8K | **-9.48 pp** | `[-10.78, -8.17]` | -31.25 | `0.00102` | Strong negative shift |
| `mix_63steps - nl_1M` (63-step matched) | GSM8K | **-0.73 pp** | `[-1.31, -0.16]` | -5.48 | `0.0317` | Negative on 3/3 seeds |

## 3. Takeaway

1. **Learning-rate overfitting ruled out:** Lowering the learning rate 4× (`2e-5 -> 5e-6`) at matched `124` updates improves `nl_2M` (`64.00% -> 65.67%`) and softens `lean_2M` slightly (`48.00% -> 52.07%`), yet `lean_2M_lr5e6` still trails `nl_2M_lr5e6` by **`-13.60 pp` (`p = 0.00987`)** on MATH-500 and **`-9.48 pp` (`p = 0.00102`)** on GSM8K.
2. **Mixture step-matching decomposes Exp 05:** Matching at `63` steps (`mix_63steps` vs `nl_1M`) yields a clean **`-10.20 pp` (`p = 0.00013`)** active content-harm signal (`58.07%` vs `68.27%`). Conversely, pushing `nl_1M` to `170` steps (~2.7 epochs) degrades NL itself by **`-4.20 pp`** (`68.27% -> 64.07%`, `p = 0.0261`), narrowing the `170`-step-matched `mix_2M - nl_1M_170steps` gap to `-2.47 pp` (`p = 0.326`).

Full summary JSON: [`results/exp10_summary.json`](results/exp10_summary.json).
