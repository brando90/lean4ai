# Exp 11 — Cross-Family Replication on `NousResearch/Meta-Llama-3.1-8B`

**Status:** PARTIAL_VERIFIED (`12-28-2026`, **`6/7` cells completed** on Sherlock L40S via Job `57175952`: `base`, `nl_math_control` seeds `42, 43, 44`, and `lean_unfiltered` seeds `42, 43`; final cell `lean_unfiltered` seed `44` remains queued in Sherlock resume Job `57227605`; graded on Sherlock with `sympy 1.13.1` + frozen grader v2.1)
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/11_cross_family_llama3_replication_start_26Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing). **Interim / descriptive until seed 44 completes.**

## 1. Per-Arm Summary (`NousResearch/Meta-Llama-3.1-8B`, LoRA bf16 `r=16, alpha=32`, `lr=2e-5`, exact `2,000,000` tokens, `129` matched steps)

| Arm | Completed Seeds | MATH-500 (`n=500`) | MATH-500 No-Answer | GSM8K (`n=1,319`) | GSM8K No-Answer | MMLU Math 0-shot (`n=470`) |
|:--|:--|--:|--:|--:|--:|--:|
| `base` | 1 run | **7.00%** (`35/500`) | 61.4% | **20.02%** (`264/1,319`) | 0.2% | **39.79%** |
| `nl_2M` | 3/3 (`42, 43, 44`) | **18.67%** (`18.6, 18.4, 19.0%`) | 21.0% | **51.10%** (`49.8, 51.1, 52.4%`) | 0.0% | **38.87%** |
| `lean_2M` | 2/3 (`42, 43`; s44 queued) | **2.40%** (`2.0, 2.8%`) | **85.2%** | **35.78%** (`35.7, 35.9%`) | **0.2%** | **40.64%** |

## 2. Paired 2-Seed Contrasts (`seeds 42, 43`, descriptive pending seed 44)

| Benchmark | Paired `lean - nl` (s42, s43) | Mean Δ | `lean - base` (s42, s43) | Format-Sufficiency UB Holds? |
|:--|:--|--:|--:|:--|
| **MATH-500** (`n=500`) | `-16.60, -15.60 pp` | **-16.10 pp** | `-4.60 pp` | **No** (`85.2%` unanswered vs `21.4%` for NL) |
| **GSM8K** (`n=1,319`) | `-14.10, -15.24 pp` | **-14.67 pp** | `+15.77 pp` | **Yes** (`0.2%` unanswered vs `0.0–0.1%` for NL -> substantive deficit) |
| **MMLU Math** (`n=470`, 0-shot logprob) | `+2.34, +0.64 pp` | **+1.49 pp** | `+0.85 pp` | Format-free logprob |

## 3. Takeaway

1. **Cross-family negative transfer replicates on generative math:** On a second model family (`NousResearch/Meta-Llama-3.1-8B`), step-matched unfiltered informalized Lean trails token-matched NL math by **`-16.10 pp`** on MATH-500 and **`-14.67 pp`** on GSM8K across both completed paired seeds (`42, 43`).
2. **Sharp format-vs-substance dissociation across benchmarks:** On Llama-3.1-8B MATH-500, unfiltered Lean severely collapses answer formatting (`85.2%` unanswered vs `21.4%` for NL), so MATH-500 alone cannot separate format from substance. On GSM8K, however, missing answers are near zero (`0.2%`), so the **`-14.67 pp`** deficit (`35.78%` vs `50.45%` paired s42–43) is **unambiguously substantive**. Conversely, on 0-shot option log-probability MMLU Math, Lean slightly edges NL (`40.64%` vs `39.15%`, `+1.49 pp`).

Full interim JSON and manifest: [`results/exp11_llama3_2seed_summary.json`](results/exp11_llama3_2seed_summary.json), [`results/data_manifest_llama3.json`](results/data_manifest_llama3.json).

## 4. Timeout Note (`12-27-2026 17:30Z`, Slurm Job `57175952`)
- **Outcome:** `TIMEOUT` at `12:00:24` (`sanmi`, 1× L40S, 8 CPU, 64G), started `12-26 21:14 PST`, ended `12-27 09:14 PST` (MaxRSS ~48 GB of 64 GB). Not a hang or OOM; 7 packed cells simply exceeded 12 h (`~1.5–2 h` per cell).
- **Completed before limit:** smoke test, `base` boxed + MMLU, `nl_math_control` seeds `42/43/44`, `lean_unfiltered` seeds `42/43`.
- **Rerun:** Resume Job `57227605` (`exp11_l3_pack`, `-t 4:00:00`, broadened to `GPU_SKU:L40S|GPU_SKU:H100_SXM5`) skips all completed cells via `TRAIN_DONE`/`CELL_DONE`/`MMLU_DONE` and runs only `lean_unfiltered` seed `44`.
