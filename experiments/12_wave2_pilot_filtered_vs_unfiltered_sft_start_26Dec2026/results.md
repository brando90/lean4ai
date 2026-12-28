# Exp 12 — Wave 2 Mini-Scale 4-Arm Filtered vs. Unfiltered SFT Factorial

**Status:** DONE (`12-27-2026`, `12/12` cells completed on SNAP `mercury2.stanford.edu`, graded with `sympy 1.13.1` + frozen grader v2.1, independently recomputed on Mac with `0` mismatches via [`recompute_exp12.py`](recompute_exp12.py))
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing).
**Scope caveat:** Mini-scale controlled Wave 2 pilot (**exact `33,303` unique tokens per arm**, matched to `60` optimizer updates across all 4 arms); tests direction and causal mechanism, not 2M–8M token scaling.

## 1. Per-Arm Summary (`Qwen/Qwen3-4B-Base`, LoRA `r=16, alpha=32`, `lr=2e-5`, `60` steps, 3 seeds `42, 43, 44`)

| Arm | Rows | Exact Tokens | MATH-500 (`n=500`, 3-seed mean) | MATH-500 Boxed | GSM8K (`n=1,319`, 3-seed mean) | MMLU Math 0-shot (`n=470`, 3-seed mean) |
|:--|--:|--:|--:|--:|--:|--:|
| `base` (Exp 04 ref, 1 run) | 0 | 0 | 54.80% | -- | 75.28% | 54.26% |
| `wave2_filtered_nlprompt` | 72 | 33,303 | **54.93%** (`55.6, 53.8, 55.4%`) | 90.7% | **81.91%** | **53.19%** |
| `wave2_filtered_idprompt` | 167 | 33,303 | **44.67%** (`43.0, 45.4, 45.6%`) | 83.3% | **83.19%** | **53.48%** |
| `leandojo_unfiltered_54k` | 120 | 33,303 | **51.00%** (`49.6, 50.8, 52.6%`) | 88.3% | **86.88%** | **53.97%** |
| `nl_math_54k` | 70 | 33,303 | **67.20%** (`68.2, 65.4, 68.0%`) | 92.4% | **89.16%** | **55.74%** |

## 2. Preregistered Paired Contrasts (MATH-500, `df = 2`, Bonferroni `0.05 / 3 = 0.0167`)

| Contrast | Isolates | Mean Δ | 95% CI | `t` (`df=2`) | `p` (two-sided) | Decision |
|:--|:--|--:|:--|--:|--:|:--|
| `wave2_filtered_nlprompt - wave2_filtered_idprompt` | **Prompt-structure effect** (NL theorem statement vs bare Lean ID, same 167 filtered proofs) | **+10.27 pp** | `[+4.95, +15.58]` | +8.32 | **`0.0142`** | **Significant (`< 0.0167`)** |
| `wave2_filtered_nlprompt - leandojo_unfiltered_54k` | **Fidelity + modernity + NL prompt vs legacy unfiltered LeanDojo** | **+3.93 pp** | `[-0.52, +8.39]` | +3.80 | `0.0628` | Positive on 3/3 seeds (ns at `0.0167`) |
| `wave2_filtered_nlprompt - base` | **Harm-below-base check** | **+0.13 pp** | `[-2.32, +2.58]` | +0.23 | `0.837` | **Harm eliminated (neutral vs base)** |
| `wave2_filtered_nlprompt - nl_math_54k` | **Filtered modern Lean vs matched computational NL math** | **-12.27 pp** | `[-13.70, -10.83]` | -36.80 | **`0.00074`** | **Significant deficit (`< 0.0167`)** |
| `wave2_filtered_idprompt - base` | Bare-ID prompt harm on filtered modern Mathlib | **-10.13 pp** | `[-13.73, -6.54]` | -12.13 | `0.00673` | Severe harm from bare-ID prompts |
| `leandojo_unfiltered_54k - base` | Legacy unfiltered LeanDojo vs base | **-3.80 pp** | `[-7.55, -0.05]` | -4.36 | `0.0488` | Below base on 3/3 seeds |
| `nl_math_54k - base` | Matched-budget computational NL math vs base | **+12.40 pp** | `[+8.52, +16.28]` | +13.75 | `0.00525` | Strong positive gain |

Secondary benchmarks: on GSM8K (`n=1,319`), `wave2_filtered_nlprompt` (`81.91%`, `+6.62 pp` over base, `p=0.0080`) still trails `nl_math_54k` (`89.16%`) by `-7.25 pp` (`p=0.0052`) and `leandojo_unfiltered_54k` (`86.88%`) by `-4.98 pp` (`p=0.0140`). On 0-shot MMLU Math (`n=470`), `wave2_filtered_nlprompt` (`53.19%`) trails `nl_math_54k` (`55.74%`).

## 3. Mechanistic Takeaway

Exp 12 cleanly separates two mechanisms in a single 4-arm factorial at exact `33,303`-token parity:
1. **Total-token packing confound between `nlprompt` (`72` rows) and `idprompt` (`167` rows):** matching exact total (prompt + response) tokens (`33,303`) truncated `wave2_filtered_nlprompt` to `72` rows while keeping all `167` rows in `wave2_filtered_idprompt`, and under response-only loss masking (`-100` on prompts), `nlprompt` received ~45% supervised proof tokens vs ~92% in `idprompt` (~26.7 vs ~11.5 epochs) with fewer unanswered MATH-500 items (`9.7%` vs `17.3%`). The **`+10.27 pp` (`p = 0.0142`)** MATH-500 difference (leaving `nlprompt` at `+0.13 pp` vs base, `95% CI [-2.32, +2.58]`, no significant harm below base) therefore confounds prompt structure with row count, supervised-token dosage, and extraction rate.
2. **Filtered modern proofs still trail computational NL math:** `wave2_filtered_nlprompt` (`54.93%`) still trails token- and step-matched computational NL math SFT (`nl_math_54k`, `67.20%`) by **`-12.27 pp` (`p = 0.00074`, format UB holds 3/3 seeds)** on MATH-500, trails both `nl_math_54k` (`-7.25 pp`, `p = 0.0052`) and `leandojo_unfiltered_54k` (`-4.98 pp`, `p = 0.0140`) on GSM8K, and scores lowest on 0-shot MMLU Math (`53.19%` vs base `54.26%`).

Full summary JSON and manifest: [`results/exp12_summary.json`](results/exp12_summary.json), [`results/manifest_exp12.json`](results/manifest_exp12.json).
