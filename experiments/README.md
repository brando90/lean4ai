# Experiments Directory (`brando90/lean4ai`)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/README.md>

**Date:** 11-29-2026

**TLDR:** All new work in `brando90/lean4ai` lives in experiment folders directly on `main` rather than feature branches, pull requests, or GitHub issues ([`AGENTS.md`](../AGENTS.md), [`CLAUDE.md`](../CLAUDE.md), [`.cursor/rules/`](../.cursor/rules/experiment-folders-on-main.mdc)). Consolidated public results live in [`RESULTS.md`](RESULTS.md); archived PRs/branches/issues live in [`ISSUES.md`](ISSUES.md).

## Policy: Experiment Folders on `main` (Preferred Over Branches and Issues)

- Do new work inside an experiment folder directly on `main`, and push finished work straight to `origin/main` (hosts unable to push open a PR against `main` and say so).
- Track leftover tasks and closed GitHub issue/PR records in [`ISSUES.md`](ISSUES.md) instead of opening GitHub issues or long-lived feature branches.
- Name any newly created active experiment folder using the dated numbered pattern (`experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/`), while preserving existing legacy folders below.
- Never delete `archive/pre-agi4lean-split-2026-11-01` (branch or tag), and never commit unapproved `2024` Amazon Web Services (`AWS`) / proprietary 8B scores.

## Active & Archived Contents

| Path | Purpose | Status |
|---|---|---|
| [`RESULTS.md`](RESULTS.md) | Public consolidated metrics (`Lean-checked`, `benchmark score`, `reading`, `no DT`) | Active (`11-29-2026`) |
| [`ISSUES.md`](ISSUES.md) | Inventory of folded PRs (`#2`–`#6`), branches, and closed GitHub Issue `#1` | Active (`0` open PRs/issues) |
| [`lean2agi_tmlr_2026/`](lean2agi_tmlr_2026/) | Joint paper governance (`qa.md`, `mega_prompt.md`, `HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md`) | Active |
| [`lean_to_nl_modern_pilot_2026/`](lean_to_nl_modern_pilot_2026/) | Mathlib `v4.35.0` round-trip pilot (`167/200`) & staleness audit | Folded from branch `bcce657` (`11-29-2026`) |
| [`qwen3_repro_2026_11_01/`](qwen3_repro_2026_11_01/) | ProofNet-v3 `Qwen3-Base` compile `pass@k` reproduction | Completed (`11-01-2026`) |
| [`pantograph_sft_scaling_2026/`](pantograph_sft_scaling_2026/) | Separate planned Pantograph `SFT` scaling study (`00`–`13` subfolders) | Planned (`0` runs) |
| [`01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`](01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/) | Preregistered Qwen3-4B LoRA SFT: public informalized Lean vs token-matched NL-math control | Preregistered (`11-29-2026`, `0` runs) |
| [`02_exp01_prediction_diagnostics_start_01Dec2026/`](02_exp01_prediction_diagnostics_start_01Dec2026/) | Exploratory CPU diagnostics of saved Exp 01 predictions (`feats.csv.gz`, format vs truncation vs substantive gap) | Done (`12-01-2026`, all `7/7` configs analyzed incl. `nl_math_control` seed `44`; same verdict) |
| [`03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/`](03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/) | CPU + frontier-judge diagnosis of Exp 01's rebuilt training targets (Lean prompts are bare identifiers; `0.65%` of Lean targets vs `93.5%` of control targets have an answer marker); preregistered 2M-token SNAP follow-up on format-instruction recovery | Done (`12-03-2026`): format instruction recovers about `55%` of the Lean-vs-NL MATH-500 benchmark-score gap at 2M tokens ([`results.md`](03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results.md)) |
| `march/` & `pass_at_k/` | Early historical scripts/logs | Historical |
