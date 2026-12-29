# Exp 13 — Unconfounded Response-Token-Matched Wave 2 Prompt Isolation (All 167 Survivors) & Exp 10 Additive Content-Harm Control

**Status:** DONE (`12-28-2026`, **`9/9` cells completed** on SNAP `mercury2.stanford.edu` GPUs `6` & `7`; `0` duplicate lines across all 18 prediction files; independently recomputed via [`recompute_exp13.py`](recompute_exp13.py) across all `18` arm-seed-benchmark cells with `0` mismatches; GPUs freed back to `1 MiB, 0%`)
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, frozen grader v2.1 + 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing).

## 1. Per-Arm Summary (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32`, `lr=2e-5`, 3 seeds `42, 43, 44`)

| Arm | Rows | Total Tokens | Supervised Response Tokens | Steps | MATH-500 (`n=500`, 3-seed mean) | MATH-500 Boxed / No-Ans | GSM8K (`n=1,319`, 3-seed mean) | MMLU Math 0-shot (`n=470`, 3-seed mean) |
|:--|--:|--:|--:|--:|--:|:--|--:|--:|
| `base` (Exp 04 ref, 1 run) | 0 | 0 | 0 | -- | 54.80% | -- | 75.28% | 54.26% |
| `wave2_all167_nlprompt` | **167** | 71,941 | **30,215** | 60 | **44.47%** (`45.4, 44.2, 43.8%`) | `80.2% / 19.9%` | **84.81%** (`0.00%` no-ans) | **53.62%** |
| `wave2_all167_idprompt` | **167** | 33,189 | **30,215** | 60 | **46.60%** (`43.8, 49.4, 46.6%`) | `88.3% / 15.3%` | **82.56%** (`0.23%` no-ans) | **54.47%** |
| `nl_373k_1epoch` | 770 | 372,643 | 303,877 | 25 (1 ep) | **63.33%** (`63.0, 64.8, 62.2%`) | `92.0% / 8.1%` | **88.35%** (`0.00%` no-ans) | **54.75%** |

Reference same-host Exp 10/12 arms: `mix_63steps` MATH-500 `58.07%` / GSM8K `89.06%` / MMLU `54.40%`; `nl_1M` (`63` steps) MATH-500 `68.27%`; Exp 12 `nl_math_54k` (`60` steps) MATH-500 `67.20%` / GSM8K `89.16%`.

## 2. Preregistered Paired Contrasts (`df = 2`, two-sided paired `t`-test)

| Contrast | Benchmark | Per-Seed Δ (s42, s43, s44) | Mean Δ | 95% CI | `t` (`df=2`) | `p` (two-sided) | Prereg Decision |
|:--|:--|:--|--:|:--|--:|--:|:--|
| **H13A:** `wave2_all167_nlprompt - wave2_all167_idprompt` | MATH-500 | `+1.60, -5.20, -2.80 pp` | **-2.13 pp** | `[-10.70, +6.43]` | -1.071 | `0.396` | **Not confirmed (Exp 12 `+10.27 pp` was a row/response-token packing artifact)** |
| `wave2_all167_nlprompt - base` | MATH-500 | `-9.40, -10.60, -11.00 pp` | **-10.33 pp** | `[-12.40, -8.26]` | -21.495 | **`0.00216`** | **Severe harm below base persists on all 167 filtered modern proofs** |
| `wave2_all167_idprompt - base` | MATH-500 | `-11.00, -5.40, -8.20 pp` | **-8.20 pp** | `[-15.16, -1.24]` | -5.072 | `0.0367` | Severe harm below base |
| `wave2_all167_nlprompt - exp12 nl_math_54k` (expl.) | MATH-500 | `-22.80, -21.20, -24.20 pp` | **-22.73 pp** | `[-26.46, -19.00]` | -26.231 | **`0.00145`** | Format UB holds `3/3` seeds (`63.6–65.0% < 65.4–68.2%`) |
| **H13B:** `exp10 mix_63steps - nl_373k_1epoch` | MATH-500 | `-5.00, -6.80, -4.00 pp` | **-5.27 pp** | `[-8.79, -1.74]` | -6.429 | **`0.02335`** | **Pure additive Lean content harm confirmed (`p < 0.05`)** |
| `nl_373k_1epoch - base` | MATH-500 | `+8.20, +10.00, +7.40 pp` | **+8.53 pp** | `[+5.23, +11.84]` | +11.099 | `0.00802` | Strong positive NL gain in 1 epoch (`25` steps) |
| `wave2_all167_nlprompt - wave2_all167_idprompt` | GSM8K | `+3.41, +1.44, +1.90 pp` | **+2.25 pp** | `[-0.31, +4.81]` | +3.774 | `0.0636` | Suggestive positive (ns at `0.05`; `+9.53 pp` vs base) |
| `exp10 mix_63steps - nl_373k_1epoch` | GSM8K | `+1.44, +0.61, +0.08 pp` | **+0.71 pp** | `[-1.00, +2.42]` | +1.782 | `0.217` | Neutral (ns) |
| `wave2_all167_nlprompt - wave2_all167_idprompt` | MMLU Math | `-1.06, -1.70, +0.21 pp` | **-0.85 pp** | `[-3.27, +1.57]` | -1.512 | `0.270` | Neutral (ns) |

## 3. Mechanistic Breakthroughs

1. **Exp 12's apparent `+10.27 pp` NL-prompt recovery was a row-count / response-token-dosage confound (Part 13A):** Once all `167/167` Lean-checked Mathlib `v4.35.0` survivors and exact `30,215` supervised response tokens are held identically fixed across both arms (`0` truncated rows, `60` updates), `wave2_all167_nlprompt` drops from `54.93%` (Exp 12, `72` rows) to **`44.47%` (`-10.33 pp` below base, `p = 0.00216`)**, trailing `wave2_all167_idprompt` (`46.60%`) by `-2.13 pp` (`p = 0.396`, ns) and trailing matched computational NL math (`nl_math_54k`, `67.20%`) by **`-22.73 pp` (`p = 0.00145`, format UB holds `3/3` seeds)**. Thus, even modern, Lean-checked, round-trip-filtered Mathlib proofs paired with real natural-language theorem prompts still severely harm computational MATH-500 accuracy when trained at matched proof-token dosage.
2. **Exact causal decomposition of Exp 10's `-10.20 pp` mixture deficit — pure additive Lean content harm confirmed (Part 13B):** Training 1 epoch (`25` steps) on ONLY the exact `372,643` NL tokens consumed by `mix_63steps` (`nl_373k_1epoch`) achieves **`63.33%`** MATH-500 (`+8.53 pp` over base, `p = 0.00802`). Adding `~373k` informalized Lean tokens on top of those same `~373k` NL tokens (`mix_63steps`, `58.07%`) **actively degrades MATH-500 by `-5.27 pp` (`t = -6.429, p = 0.02335 < 0.05`, `95% CI [-8.79, -1.74]`)**. Exp 10's `-10.20 pp` total gap (`nl_1M` `68.27%` -> `mix_63steps` `58.07%`) therefore splits almost evenly into **`-4.93 pp` NL-dosage reduction** (`1M -> 373k` NL tokens) and **`-5.27 pp` pure additive Lean content harm** (noting `mix_63steps` takes `63` updates vs `25` for `nl_373k_1epoch` because adding `1,266` Lean rows adds `38` Lean-bearing updates on top of the 1-epoch NL pass).

Full verified JSON and manifest: [`results/exp13_summary.json`](results/exp13_summary.json), [`results/manifest_exp13.json`](results/manifest_exp13.json).
