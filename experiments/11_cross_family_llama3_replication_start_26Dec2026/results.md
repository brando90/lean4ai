# Exp 11 — Cross-Family Replication on `NousResearch/Meta-Llama-3.1-8B`

**Status:** DONE (`12-28-2026`, **`7/7` cells completed** on Sherlock L40S via Job `57175952` [6/7 cells] + resume Job `57227605` [final cell `lean_unfiltered` seed `44`, `COMPLETED 0:0` in `02:16:19` on `sh04-11n09`]; graded on Sherlock with `sympy 1.13.1` + frozen grader v2.1; independently recomputed with `0` mismatches)
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/11_cross_family_llama3_replication_start_26Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing).

## 1. Per-Arm Summary (`NousResearch/Meta-Llama-3.1-8B`, LoRA bf16 `r=16, alpha=32`, `lr=2e-5`, exact `2,000,000`-token files, `129` matched steps; Lean capped at `129/211` full-epoch steps, consuming `~1.23M` tokens)

| Arm | Seeds | MATH-500 (`n=500`) | MATH-500 No-Answer | GSM8K (`n=1,319`) | GSM8K No-Answer | MMLU Math 0-shot (`n=470`) |
|:--|:--|--:|--:|--:|--:|--:|
| `base` | 1 run | **7.00%** (`35/500`) | 61.4% | **20.02%** (`264/1,319`) | 0.2% | **39.79%** |
| `nl_2M` | 3/3 (`42, 43, 44`) | **18.67%** (`18.6, 18.4, 19.0%`) | 21.0% | **51.10%** (`49.8, 51.1, 52.4%`) | 0.03% | **38.87%** |
| `lean_2M` | 3/3 (`42, 43, 44`) | **2.27%** (`2.0, 2.8, 2.0%`) | **86.0%** | **35.76%** (`35.7, 35.9, 35.7%`) | **0.15%** | **40.28%** |

## 2. Preregistered 3-Seed Paired Contrasts (`seeds 42, 43, 44`, `df = 2`, two-sided paired `t`-test, Bonferroni $\alpha = 0.025$)

| Benchmark | Contrast | Per-Seed Δ (s42, s43, s44) | Mean Δ | 95% CI | `t` (`df=2`) | `p` (two-sided) | Format-Sufficiency UB Holds? |
|:--|:--|:--|--:|:--|--:|--:|:--|
| **MATH-500** (`n=500`) | `lean_2M - nl_2M` | `-16.60, -15.60, -17.00 pp` | **-16.40 pp** | `[-18.19, -14.61]` | -39.392 | **`0.00064`** | **No** (`86.0%` unanswered vs `21.0%` NL) |
| **MATH-500** (`n=500`) | `lean_2M - base` | `-5.00, -4.20, -5.00 pp` | **-4.73 pp** | `[-5.88, -3.59]` | -17.750 | `0.00316` | Confounded by `86.0%` no-answer |
| **GSM8K** (`n=1,319`) | `lean_2M - nl_2M` | `-14.10, -15.24, -16.68 pp` | **-15.34 pp** | `[-18.55, -12.13]` | -20.567 | **`0.00236`** | **Yes (`3/3` seeds; `0.15%` unanswered -> substantive deficit)** |
| **GSM8K** (`n=1,319`) | `lean_2M - base` | `+15.69, +15.85, +15.69 pp` | **+15.74 pp** | `[+15.53, +15.96]` | +311.50 | `1.03e-5` | Inferior positive transfer vs NL (`+31.08 pp`) |
| **MMLU Math** (`n=470`, 0-shot logp) | `lean_2M - nl_2M` | `+2.34, +0.64, +1.28 pp` | **+1.42 pp** | `[-0.72, +3.55]` | +2.857 | `0.1038` | Format-free logprob (ns) |
| **MMLU Math** (`n=470`, 0-shot logp) | `lean_2M - base` | `+1.06, +0.64, -0.21 pp` | **+0.50 pp** | `[-1.12, +2.11]` | +1.323 | `0.3168` | Format-free logprob (ns) |

**Preregistered Verdict (`verdict_H1_llama3`):** **`refuted (harm)`** (all 3 seeds negative on MATH-500 with `p = 0.00064 < 0.025`, and all 3 seeds negative on GSM8K with `p = 0.00236 < 0.025`).

## 3. Takeaway

1. **Cross-family generative transfer inferiority replicates statistically across all 3 seeds:** On a second model family (`NousResearch/Meta-Llama-3.1-8B`), step-matched unfiltered informalized Lean trails token-matched NL math by **`-16.40 pp`** (`p = 0.00064`, `95% CI [-18.19, -14.61]`) on MATH-500 and **`-15.34 pp`** (`p = 0.00236`, `95% CI [-18.55, -12.13]`) on GSM8K.
2. **Sharp format-vs-substance dissociation across benchmarks:** On Llama-3.1-8B MATH-500 (from a low `7.00%` base floor), unfiltered Lean severely collapses answer formatting (`86.0%` unanswered vs `21.0%` for NL), so MATH-500 alone cannot separate format from substance (`UB_below_nl = False` on `3/3` seeds). On GSM8K, however, missing answers are near zero (`0.15%`, though Lean boxed only `15.6%` vs `78.6%` for NL so `~84%` relied on numeric fallback). A direct boxed-vs-fallback audit on the saved Sherlock predictions (`s42–s44`) confirms that even conditioned on items emitting `\boxed{}`, Lean scored only `18.5%` (`36/195`), `21.3%` (`46/216`), and `19.5%` (`40/205`) versus `52.9%` (`534/1,009`), `54.6%` (`578/1,058`), and `56.0%` (`585/1,044`) for NL (while fallback items scored `38.7%` vs `36.4–39.0%`), confirming that the **`-15.34 pp`** deficit (`35.76%` vs `51.10%`, `p = 0.00236`, format UB holds `3/3` seeds) is not an artifact of numeric fallback — showing inferior positive transfer (`+15.74 pp` above base vs `+31.08 pp` for NL), while noting the `~1.23M` vs `2.00M` token difference under `129`-step matching. Conversely, on format-free 0-shot option log-probability MMLU Math, Lean is statistically indistinguishable from NL (`+1.42 pp`, `p = 0.1038`) and base (`+0.50 pp`, `p = 0.3168`).

Full 3-seed verified JSON and manifest: [`results/exp11_llama3_summary.json`](results/exp11_llama3_summary.json), [`results/data_manifest_llama3.json`](results/data_manifest_llama3.json) (prior interim 2-seed snapshot preserved at [`results/exp11_llama3_2seed_summary.json`](results/exp11_llama3_2seed_summary.json)).

## 4. Sherlock Job Provenance
- **Job `57175952`** (`sanmi`, 1× L40S, `12:00:24` `TIMEOUT`): completed smoke test, `base`, `nl_math_control` seeds `42/43/44`, `lean_unfiltered` seeds `42/43`.
- **Job `57227605`** (`exp11_l3_pack`, `sh04-11n09`, `02:16:19` `COMPLETED 0:0`): resumed via idempotent flags and completed `lean_unfiltered` seed `44`.
