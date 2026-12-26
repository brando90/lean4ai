# Experiment 05 Results: Stage 2 Training-Format vs. Content (`mix_2M` vs. `nl_1M`), Syntax-Cleaned Lean (`lean_clean_2M`), and MMLU Math (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results.md>

**Status:** SNAP `mercury2` cells DONE. Analysis, independent recompute, and two-lane non-Anthropic QA DONE.
**Last updated:** 12-26-2026 07:25 CST (Exp 05b added)

All accuracy metrics are **benchmark scores** (no Lean check, no differential testing). Plan frozen before launch in [`PREREG.md`](PREREG.md) (`b7776c6`). Grader: frozen Exp 04 `grader_v2.py` (v2.1).

## TLDR

Stage 2 primary verdict on MATH-500 is **inconclusive / moderate shift**. Adding 1M Lean tokens on top of 1M NL tokens (`mix_2M`) is below dosage-matched `nl_1M` on every seed (deltas −7.0, −4.4, −8.6 pp; mean **−6.67 pp**; paired t = −5.447, df = 2, two-sided **p = 0.0321**). All three seeds are negative, but p is not below the preregistered Bonferroni threshold of 0.025, and |mean| is above the 1.5 pp inertness band, so neither "active content harm" nor "inert" is declared.

GSM8K `mix_2M − nl_1M` is negative on all three seeds (mean **−1.67 pp**, p = 0.00069).

Syntax cleaning does **not** recover the Lean deficit: MATH-500 `lean_clean_2M − nl_2M` mean **−16.13 pp** (p = 0.0102), versus Exp 04 `lean_2M − nl_2M` mean −15.40 pp. `lean_clean_2M − lean_2M` mean −0.73 pp (p = 0.660).

Pooled MMLU Math `mix_2M − nl_1M` mean **−0.57 pp** (p = 0.287), no significant difference.

Caveat: the primary arms are not optimizer-step matched. `nl_1M` ran 63 steps, `mix_2M` 170 steps, and `lean_clean_2M` 214 steps.

Exp 05b (Sherlock 8M instructed + MMLU eval-only, Slurm `57101169`) finished: all 7 cells COMPLETED. At 8M tokens `lean_unfiltered − nl_math_control` on MATH-500 is −15.73 pp (mean, all 3 seeds negative); see the Exp 05b section below.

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
| Exp 05b 8M instructed + MMLU eval-only | Sherlock Slurm `57101169` (L40S) | DONE | All 7 array tasks COMPLETED exit 0, 12-26-2026 03:17–05:11 PST; `results/exp05b_8m_eval.json` |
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

## Exp 05b: Exp 01 8M adapters, eval-only on Sherlock (Slurm `57101169`)

All accuracy metrics are **benchmark scores** (no Lean check, no differential testing). Eval-only, zero training, on `base` and the six already-trained Exp 01 8M-token adapters (`lean_unfiltered`, `nl_math_control`, seeds 42, 43, 44). Model `Qwen/Qwen3-4B-Base`; instructed-boxed MATH-500 (n = 500) and GSM8K (n = 1,319), greedy (`do_sample=false`, `max_new_tokens=1024`, GSM8K stop strings `\nProblem:`, `\nQuestion:`), batch 16, harness `experiments/03_*/eval_formatted.py`; MMLU Math 0-shot option log-probability (pooled n = 470, `eval_mmlu.py`); reported scores use grader v2.1 (`experiments/04_*/regrade_v2.py`).

**Job history.** `57099783` (all 7 cells FAILED in 3 to 5 min: CUDA out of memory at batch 16 on 11 GB RTX 2080 Ti nodes, `7c737c0`) → pinned to L40S. `57101026` and `57101140` were cancelled by us while still pending (0 s elapsed, no node; Slurm mail fixed to both addresses, `bca32b6`). `57101169` (array 0-6, L40S, 8 CPU, 48 GB, 4 h limit) is the only run with results: tasks 0 to 6 all COMPLETED exit 0, 29 to 40 min each. Nothing was resubmitted after it. Each cell has `CELL_DONE`, `MMLU_DONE`, both summaries and all five prediction files on Sherlock under `/scratch/users/brando9/lean4ai_exp01/exp05b_8m_eval/<arm>/seed_<seed>/`.

| Task | Arm | Seed | MATH-500 (v2.1) | GSM8K (v2.1) | MMLU Math pooled | Task time |
|---|---|---|---:|---:|---:|---|
| `57101169_0` | `base` | none | 53.20 (266) | 75.89 (1001) | 54.68 (257) | 29:36 |
| `57101169_1` | `lean_unfiltered` | 42 | 48.20 (241) | 84.99 (1121) | 51.91 (244) | 39:00 |
| `57101169_2` | `lean_unfiltered` | 43 | 48.20 (241) | 84.76 (1118) | 52.34 (246) | 39:35 |
| `57101169_3` | `lean_unfiltered` | 44 | 46.60 (233) | 84.31 (1112) | 52.98 (249) | 38:56 |
| `57101169_4` | `nl_math_control` | 42 | 64.80 (324) | 83.47 (1101) | 53.62 (252) | 37:33 |
| `57101169_5` | `nl_math_control` | 43 | 62.80 (314) | 83.24 (1098) | 53.83 (253) | 39:11 |
| `57101169_6` | `nl_math_control` | 44 | 62.60 (313) | 83.62 (1103) | 53.40 (251) | 39:04 |

| Arm | MATH-500 mean | GSM8K mean | MMLU Math mean |
|---|---:|---:|---:|
| `lean_unfiltered` (8M) | 47.67 | 84.69 | 52.41 |
| `nl_math_control` (8M) | 63.40 | 83.44 | 53.62 |
| `lean_unfiltered − nl_math_control` (per seed 42 / 43 / 44) | −16.6 / −14.6 / −16.0, mean **−15.73 pp** | +1.52 / +1.52 / +0.69, mean +1.24 pp | −1.71 / −1.49 / −0.42, mean −1.21 pp |

MMLU subsets (correct of n): `base` abstract_algebra 47/100, college_mathematics 57/100, high_school_mathematics 153/270; `lean_unfiltered` 42/43/44: 47, 47, 47 / 50, 49, 52 / 147, 150, 150; `nl_math_control` 42/43/44: 48, 47, 47 / 50, 50, 49 / 154, 156, 155. Per-file counts are in `results/exp05b_8m_eval.json`.

**Grading note.** The online grade differs from v2.1 on 20 flags (14 files regraded): MATH-500 `base` 267 → 266 and `nl_math_control` +1 on each seed; GSM8K `base` 999 → 1001, `lean_unfiltered` +4, +4, +6. Online counts and every flip are in `results/exp05b_8m_eval.json` (`regrade_v1_v2`).

**Caveats.** (1) These are descriptive per-seed numbers only; no preregistered test is attached to Exp 05b and no t-test was run here. (2) `base` here (MATH-500 53.2, GSM8K 75.89, MMLU 54.68) differs slightly from the SNAP `mercury2` `base` row (54.8, 75.28, 54.26): same greedy decoding, different GPU (L40S vs mercury2) and batch layout, so small numeric drift between hosts is expected. (3) Do not compare these 8M rows with the earlier Exp 01 non-instructed MATH-500 numbers (`base` 33.0): the eval harness differs. (4) Adapters are not optimizer-step matched across arms.

## Grading note

The saved prediction `correct` flags are the online eval grades. Regrading with frozen grader v2.1 flips 14 flags in the three new arms: the known MATH-500 tuple-order case (`-2,1` vs `1, -2`) on all three `nl_1M` seeds, plus percent-suffixed GSM8K answers. Reported benchmark scores use grader v2.1. `recompute_exp05.py` and `results/independent_recompute_exp05.json` match `results/exp05_summary.json`.

## QA

- [`results/qa/codex_personal_exp05_qa.md`](results/qa/codex_personal_exp05_qa.md): PASS, inconclusive / moderate shift.
- [`results/qa/codex_vals_exp05_qa.md`](results/qa/codex_vals_exp05_qa.md): PASS, inconclusive / moderate shift.

**TLDR-end:** [lean4ai: exp05] SNAP Exp 05 is done. MATH-500 `mix_2M − nl_1M` is −6.67 pp on average and negative on all 3 seeds, but p = 0.0321 misses the 0.025 Bonferroni bar, so the preregistered verdict is inconclusive / moderate shift. Syntax-cleaned Lean does not recover the MATH-500 deficit (−16.13 pp vs `nl_2M`). Both non-Anthropic QA lanes passed the numbers.
