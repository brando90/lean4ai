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

*Metric definitions (`m2`): `boxed_share` counts responses containing the regex `\boxed{` anywhere (including empty `\boxed{}` or unclosed braces truncated at `max_new_tokens`), whereas `no_answer_share` counts responses for which `prediction_answer()` extracts an empty string; the two can overlap (so `boxed_share + no_answer_share` can exceed `1.0`, e.g., `13/500` items on `wave2_all167_idprompt` seed 42).*

## 2. Preregistered Paired Contrasts (`df = 2`, two-sided paired `t`-test; Welch two-sample `t`-tests reported for cross-run comparisons)

| Contrast | Benchmark | Per-Seed Δ (s42, s43, s44) | Mean Δ | 95% CI | `t` (`df=2`) | `p` (two-sided) | Prereg Decision |
|:--|:--|:--|--:|:--|--:|--:|:--|
| **H13A:** `wave2_all167_nlprompt - wave2_all167_idprompt` | MATH-500 | `+1.60, -5.20, -2.80 pp` | **-2.13 pp** | `[-10.70, +6.43]` | -1.071 | `0.396` | **Not confirmed (Exp 12 `+10.27 pp` advantage did not survive response-token matching across all 167 survivors)** |
| `wave2_all167_nlprompt - base` | MATH-500 | `-9.40, -10.60, -11.00 pp` | **-10.33 pp** | `[-12.40, -8.26]` | -21.495 | **`0.00216`** | **Substantial harm below base persists at 11.5 epochs on 167 filtered statements with unchecked proofs** |
| `wave2_all167_idprompt - base` | MATH-500 | `-11.00, -5.40, -8.20 pp` | **-8.20 pp** | `[-15.16, -1.24]` | -5.072 | `0.0367` | Harm below base |
| `wave2_all167_nlprompt - exp12 nl_math_54k` (exploratory, cross-run, unmatched) | MATH-500 | `-22.80, -21.20, -24.20 pp` | **-22.73 pp** | `[-26.46, -19.00]` | -26.231 | **`0.00145`** (Welch `0.00018`) | Format UB holds `3/3` seeds (`63.6–65.0% < 65.4–68.2%`) |
| **H13B:** `exp10 mix_63steps - nl_373k_1epoch` (cross-run, 63 vs 25 steps) | MATH-500 | `-5.00, -6.80, -4.00 pp` | **-5.27 pp** | `[-8.79, -1.74]` | -6.429 | **`0.02335`** (Welch `0.0200`) | **Additive-data harm at ~fixed NL dosage confirmed (`p < 0.05`; differs in steps/LR horizon, no neutral-filler control)** |
| `nl_373k_1epoch - base` | MATH-500 | `+8.20, +10.00, +7.40 pp` | **+8.53 pp** | `[+5.23, +11.84]` | +11.099 | `0.00802` | Strong positive NL gain in 1 epoch (`25` steps) |
| `wave2_all167_nlprompt - wave2_all167_idprompt` | GSM8K | `+3.41, +1.44, +1.90 pp` | **+2.25 pp** | `[-0.31, +4.81]` | +3.774 | `0.0636` | Suggestive positive (ns at `0.05`; `+9.53 pp` vs base) |
| `exp10 mix_63steps - nl_373k_1epoch` | GSM8K | `+1.44, +0.61, +0.08 pp` | **+0.71 pp** | `[-1.00, +2.42]` | +1.782 | `0.217` | Neutral (ns) |
| `wave2_all167_nlprompt - wave2_all167_idprompt` | MMLU Math | `-1.06, -1.70, +0.21 pp` | **-0.85 pp** | `[-3.27, +1.57]` | -1.512 | `0.270` | Neutral (ns) |

## 3. Mechanistic Takeaways (Scoped)

1. **Exp 12's `+10.27 pp` NL-prompt advantage did not survive response-token matching (Part 13A):** Once all `167/167` round-trip-filtered Mathlib `v4.35.0` statements (paired with unchecked informal proofs) and exact `30,215` supervised response tokens are held identically fixed across both arms (`0` truncated rows, `60` updates, `~11.5` epochs), `wave2_all167_nlprompt` scores **`44.47%` (`-10.33 pp` below base, `p = 0.00216`)**, statistically indistinguishable from `wave2_all167_idprompt` (`46.60%`, `-2.13 pp`, `p = 0.396`, 95% CI `[-10.70, +6.43]`, which cannot exclude moderate effects in either direction) and `-22.73 pp` below the exploratory, cross-run, unmatched Exp 12 `nl_math_54k` reference (`67.20%`, paired `p = 0.00145`, Welch `p = 0.00018`, format UB holds `3/3` seeds). Because 13A simultaneously changes row count (`72 -> 167`), added survivors (`95`), response dosage, and epochs (`~26.7 -> 11.5`), it does not isolate which factor drove Exp 12's jump, but shows that 11.5 epochs on 167 round-trip-filtered statements with unchecked proofs still substantially degrade MATH-500 below base.
2. **Additive-data harm at approximately fixed NL dosage (Part 13B):** Training 1 epoch (`770` rows, `25` steps, vs. `~750` rows / `~24` steps estimated in preregistration) on a `372,643`-token prefix of `nl_1M` matching the expected NL token share (`2016/5410 * 1M`) of Exp 10 `mix_63steps` achieves **`63.33%`** MATH-500 (`+8.53 pp` over base, `p = 0.00802`). Adding `~373k` informalized Lean tokens (`1,246` Lean rows and `38` additional updates, `63` vs `25` steps, `~2x` total tokens, different cosine LR horizon, without a neutral-filler step control) lowered MATH-500 by **`-5.27 pp` (paired `t = -6.429, p = 0.02335`, Welch `t = -6.825, p = 0.0200`, `95% CI [-8.79, -1.74]`)**, alongside `-4.94 pp` from reducing NL dosage from `1M` (`68.27%`) to `372.6k` (`63.33%`).

Full verified JSON and manifest: [`results/exp13_summary.json`](results/exp13_summary.json), [`results/manifest_exp13.json`](results/manifest_exp13.json).
