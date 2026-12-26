# Experiment 05 Results: Stage 2 Training-Format vs. Content (`mix_2M` vs. `nl_1M`), Syntax-Cleaned Lean (`lean_clean_2M`), and MMLU Math (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results.md>

**Status:** SNAP `mercury2` cells DONE. Analysis, independent recompute, and two-lane non-Anthropic QA DONE.
**Last updated:** 12-26-2026 02:00 CST

All accuracy metrics are **benchmark scores** (no Lean check, no differential testing). Plan frozen before launch in [`PREREG.md`](PREREG.md) (`b7776c6`). Grader: frozen Exp 04 `grader_v2.py` (v2.1).

## TLDR

Stage 2 primary verdict on MATH-500 is **inconclusive / moderate shift**. Adding 1M Lean tokens on top of 1M NL tokens (`mix_2M`) is below dosage-matched `nl_1M` on every seed (deltas −7.0, −4.4, −8.6 pp; mean **−6.67 pp**; paired t = −5.447, df = 2, two-sided **p = 0.0321**). All three seeds are negative, but p is not below the preregistered Bonferroni threshold of 0.025, and |mean| is above the 1.5 pp inertness band, so neither "active content harm" nor "inert" is declared.

GSM8K `mix_2M − nl_1M` is negative on all three seeds (mean **−1.67 pp**, p = 0.00069).

Syntax cleaning does **not** recover the Lean deficit: MATH-500 `lean_clean_2M − nl_2M` mean **−16.13 pp** (p = 0.0102), versus Exp 04 `lean_2M − nl_2M` mean −15.40 pp. `lean_clean_2M − lean_2M` mean −0.73 pp (p = 0.660).

Pooled MMLU Math `mix_2M − nl_1M` mean **−0.57 pp** (p = 0.287), no significant difference.

Caveat: the primary arms are not optimizer-step matched. `nl_1M` ran 63 steps, `mix_2M` 170 steps, and `lean_clean_2M` 214 steps.

Exp 05b (Sherlock 8M instructed + MMLU eval-only, Slurm `57101169`) was not rechecked in this SNAP pass.

## Phase Table

| Phase | Target / Hardware | Status | Notes |
|---|---|---|---|
| Exp 01 Sherlock manifest SHA-256 check | Sherlock CPU | DONE | Byte-identical to Exp 03 rebuilt arms (`results/exp01_sherlock_manifest_check.json`) |
| Exp 01 8M grader v2.1 regrade (14 files) | Sherlock CPU | DONE | `results/exp01_8m_regrade_v2.json` |
| Exp 05 data build + smoke check | SNAP `mercury2` GPU 9 | DONE | Exact token counts (`1M` / `2M` / `2M`) |
| `nl_1M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` | DONE | `CELL_ALL_DONE` 12-25-2026 22:53–22:56 PST |
| `mix_2M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` | DONE | `CELL_ALL_DONE` 12-25-2026 22:42–22:45 PST |
| `lean_clean_2M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` | DONE | `CELL_ALL_DONE` 12-25-2026 22:41–22:46 PST |
| Existing 2M adapters MMLU (`base`, `lean_2M`, `nl_2M` seeds 42–44) | SNAP `mercury2` | DONE | `MMLU_DONE` 12-25-2026 21:06–21:09 PST |
| Exp 05b 8M instructed + MMLU eval-only | Sherlock Slurm `57101169` | NOT RECHECKED | Outside this SNAP monitoring pass |
| Analysis + independent recompute | Mac CPU | DONE | `results/exp05_summary.json`, `results/independent_recompute_exp05.json`; `recompute_exp05.py` reported 0 mismatches |
| Non-Anthropic round-robin QA | personal-codex + vals-codex, gpt-6.3-astra | DONE | Both lanes: PASS, verdict inconclusive / moderate shift |

## Benchmark scores

MATH-500 (n = 500) and GSM8K (n = 1,319), instructed-boxed, grader v2.1.

| Arm | MATH-500 42 / 43 / 44 | MATH-500 mean | GSM8K 42 / 43 / 44 | GSM8K mean |
|---|---|---:|---|---:|
| `base` | 54.8 | 54.8 | 75.28 | 75.28 |
| `nl_1M` | 68.4 / 68.2 / 68.2 | 68.27 | 90.07 / 89.76 / 89.54 | 89.79 |
| `mix_2M` | 61.4 / 63.8 / 59.6 | 61.60 | 88.48 / 88.02 / 87.87 | 88.12 |
| `lean_clean_2M` | 49.4 / 44.8 / 49.4 | 47.87 | 85.37 / 85.06 / 84.76 | 85.06 |
| `lean_2M` | 48.8 / 48.4 / 48.6 | 48.60 | 85.22 / 85.97 / 85.90 | 85.70 |
| `nl_2M` | 63.6 / 64.2 / 64.2 | 64.00 | 87.26 / 88.63 / 87.04 | 87.64 |

Counts: `nl_1M` MATH-500 342, 341, 341; `mix_2M` 307, 319, 298; `lean_clean_2M` 247, 224, 247. GSM8K: `nl_1M` 1188, 1184, 1181; `mix_2M` 1167, 1161, 1159; `lean_clean_2M` 1126, 1122, 1118.

## Primary Stage 2 contrast (`mix_2M − nl_1M`)

| Benchmark | Seed 42 | Seed 43 | Seed 44 | Mean | t | two-sided p | 95% CI |
|---|---:|---:|---:|---:|---:|---:|---|
| MATH-500 | −0.070 | −0.044 | −0.086 | −0.0667 | −5.447 | 0.032087 | [−0.1193, −0.0140] |
| GSM8K | −0.0159 | −0.0174 | −0.0167 | −0.0167 | −38.105 | 0.000688 | [−0.0186, −0.0148] |

Preregistered MATH-500 rule applied: **inconclusive / moderate shift**.

## Secondary contrasts (MATH-500)

| Contrast | Deltas (42, 43, 44) | Mean | two-sided p |
|---|---|---:|---:|
| `lean_clean_2M − nl_2M` | −0.142, −0.194, −0.148 | −0.1613 | 0.010206 |
| `lean_clean_2M − lean_2M` | +0.006, −0.036, +0.008 | −0.0073 | 0.660047 |
| `lean_clean_2M − base` | −0.054, −0.100, −0.054 | −0.0693 | 0.045590 |
| `mix_2M − nl_2M` | −0.022, −0.004, −0.046 | −0.0240 | 0.187257 |
| `nl_1M − nl_2M` | +0.048, +0.040, +0.040 | +0.0427 | 0.003884 |

## MMLU Math (0-shot option log-probability, pooled n = 470)

| Arm | Pooled benchmark score, seeds 42 / 43 / 44 | Mean |
|---|---|---:|
| `base` | 54.26 | 54.26 |
| `nl_1M` | 55.53 / 55.11 / 55.32 | 55.32 |
| `mix_2M` | 54.68 / 55.32 / 54.26 | 54.75 |
| `lean_clean_2M` | 53.62 / 52.55 / 53.40 | 53.19 |
| `lean_2M` | 53.62 / 53.83 / 54.47 | 53.97 |
| `nl_2M` | 55.32 / 54.89 / 54.68 | 54.96 |

Pooled `mix_2M − nl_1M`: deltas −0.85, +0.21, −1.06 pp; mean −0.57 pp; p = 0.287.

## Grading note

The saved prediction `correct` flags are the online eval grades. Regrading with frozen grader v2.1 flips 14 flags in the three new arms: the known MATH-500 tuple-order case (`-2,1` vs `1, -2`) on all three `nl_1M` seeds, plus percent-suffixed GSM8K answers. Reported benchmark scores use grader v2.1. `recompute_exp05.py` and `results/independent_recompute_exp05.json` match `results/exp05_summary.json`.

## QA

- [`results/qa/codex_personal_exp05_qa.md`](results/qa/codex_personal_exp05_qa.md): PASS, inconclusive / moderate shift.
- [`results/qa/codex_vals_exp05_qa.md`](results/qa/codex_vals_exp05_qa.md): PASS, inconclusive / moderate shift.

**TLDR-end:** [lean4ai: exp05] SNAP Exp 05 is done. MATH-500 `mix_2M − nl_1M` is −6.67 pp on average and negative on all 3 seeds, but p = 0.0321 misses the 0.025 Bonferroni bar, so the preregistered verdict is inconclusive / moderate shift. Syntax-cleaned Lean does not recover the MATH-500 deficit (−16.13 pp vs `nl_2M`). Both non-Anthropic QA lanes passed the numbers.
