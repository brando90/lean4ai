# Experiments Directory (`brando90/lean4ai`)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/README.md>

**As of 01-01-2027.**

**TLDR:** All new work in `brando90/lean4ai` lives in experiment folders directly on `main` rather than feature branches, pull requests, or GitHub issues ([`AGENTS.md`](../AGENTS.md), [`CLAUDE.md`](../CLAUDE.md), [`.cursor/rules/`](../.cursor/rules/experiment-folders-on-main.mdc)). Consolidated public results live in [`RESULTS.md`](RESULTS.md); archived PRs/branches/issues live in [`ISSUES.md`](ISSUES.md).

## Policy: Experiment Folders on `main` (Preferred Over Branches and Issues)

- Do new work inside an experiment folder directly on `main`, and push finished work straight to `origin/main` (hosts unable to push open a PR against `main` and say so).
- Track leftover tasks and closed GitHub issue/PR records in [`ISSUES.md`](ISSUES.md) instead of opening GitHub issues or long-lived feature branches.
- Name any newly created active experiment folder using the dated numbered pattern (`experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/`), while preserving existing legacy folders below.
- Never delete `archive/pre-agi4lean-split-2026-11-01` (branch or tag), and never commit unapproved `2024` Amazon Web Services (`AWS`) / proprietary 8B scores.

## Active & Archived Contents

| Path | Purpose | Status |
|---|---|---|
| [`19_roundtrip_filter_composition_start_01Jan2027/`](19_roundtrip_filter_composition_start_01Jan2027/PREREG.md) | Check whether round-trip filtering changes topic mix or length among the 200 public Mathlib pilot declarations | WIP (01-01-2027). Protocol frozen; measurements pending. |
| [`18_mathlib_filter_token_feasibility_start_31Dec2026/`](18_mathlib_filter_token_feasibility_start_31Dec2026/results.md) | Check whether one Mathlib pool supports two matched two-million-token arms without repetition | WIP (12-31-2026). Real-pool gate pending. |
| [`17_paired_answer_transitions_start_30Dec2026/`](17_paired_answer_transitions_start_30Dec2026/results.md) | Decompose historical score differences by answer availability | Done (12-30-2026) |
| [`16_matched_schedule_prefix_start_30Dec2026/`](16_matched_schedule_prefix_start_30Dec2026/results.md) | Separate the schedule from continued training on 167 filtered pairs | Done, 9/9 checkpoints and 16,371 predictions (12-30-2026) |
| [`RESULTS.md`](RESULTS.md) | Public consolidated metrics (`Lean-checked`, `benchmark score`, `reading`, `no DT`) | Active (`12-30-2026`) |
| [`ISSUES.md`](ISSUES.md) | Inventory of folded PRs (`#2`–`#6`), branches, and closed GitHub Issue `#1` | Active (`0` open PRs/issues) |
| [`lean2agi_tmlr_2026/`](lean2agi_tmlr_2026/) | Joint paper governance (`qa.md`, `mega_prompt.md`, `HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md`) | Active |
| [`lean_to_nl_modern_pilot_2026/`](lean_to_nl_modern_pilot_2026/) | Mathlib `v4.35.0` round-trip pilot (`167/200`) & staleness audit | Folded (`11-29-2026`) |
| [`qwen3_repro_2026_11_01/`](qwen3_repro_2026_11_01/) | ProofNet-v3 `Qwen3-Base` compile `pass@k` reproduction | Completed (`11-01-2026`) |
| [`pantograph_sft_scaling_2026/`](pantograph_sft_scaling_2026/) | Separate planned Pantograph `SFT` scaling study (`00`–`13` subfolders) | Planned (`0` runs) |
| [`01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`](01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/) | Preregistered `Qwen3-4B-Base` 8M LoRA SFT: unfiltered Lean vs token-matched NL control (`3` seeds) | Done (`12-01-2026`): H1 not supported (`-36.20 pp` MATH-500, `p = 0.00027`; `-10.69 pp` GSM8K, `p = 0.0071`) |
| [`02_exp01_prediction_diagnostics_start_01Dec2026/`](02_exp01_prediction_diagnostics_start_01Dec2026/) | Exploratory CPU diagnostics of saved Exp 01 predictions (`12,733` rows) | Done (`12-01-2026`): `joint_format_and_substantive` (`46.6%` vs `5.3%` unextracted MATH-500) |
| [`03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/`](03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/) | Training-data audit (regex + Codex/Claude judges) + 2M seed-42 format-instruction recovery | Done (`12-03-2026`): instruction recovers `55.2%` of MATH-500 gap (`-33.0 -> -14.8 pp`); SHA-256 verified identical to Sherlock Exp 01 |
| [`04_h1_format_controlled_seed_replication_start_13Dec2026/`](04_h1_format_controlled_seed_replication_start_13Dec2026/) | 2M 3-seed format-controlled instructed-boxed replication + tuple/percent-aware grader v2.1 | Done (`12-14-2026`): **H1 refuted (harm)** (`-15.40 pp` MATH-500, `p = 0.00039`; format UB holds `3/3` seeds) |
| [`05_stage2_mixture_clean_and_mmlu_start_25Dec2026/`](05_stage2_mixture_clean_and_mmlu_start_25Dec2026/) | Stage 2 mixture (`mix_2M` vs `nl_1M`), syntax-cleaned Lean (`lean_clean_2M`), 0-shot MMLU Math, + Exp 05b 8M Sherlock instructed/MMLU eval | Done (`12-26-2026`): Stage 2 `mix - nl_1M = -6.67 pp` (`p = 0.0321`, inconclusive); `lean_clean - nl_2M = -16.13 pp`; Exp 05b 8M instructed `-15.73 pp` (`p = 0.0014`) |
| [`06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/`](06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/) | Mathlib `v4.35.0` stub-exposure stratification (`n=200`, Lean-checked) + blinded dual-model survivor audit (`n=30`, reading) | Done (`12-25-2026`): stubs `86.0%` vs `81.3%` (`p = 0.446`); `4/30` (`13.3%`) consensus errors (`kappa = 0.67`), all in `stub_exposed` |
| [`07_mechanism_analysis_and_icml_qa_start_26Dec2026/`](07_mechanism_analysis_and_icml_qa_start_26Dec2026/) | Per-subject MATH-500 forgetting, length compression, optimizer-step audit + two-lane ICML QA | Done (`12-26-2026`): Lean loses on `7/7` subjects, `-13.6%` length, `73.3` forgets/seed |
| [`08_step_matched_and_llama3_replication_start_26Dec2026/`](08_step_matched_and_llama3_replication_start_26Dec2026/) | Exp 08a `124`-step-matched Qwen control (`lean_124steps`); Exp 08b `Meta-Llama-3.1-8B` replication | Exp 08a Done (`12-26-2026`): `-16.00 pp` MATH-500 (`p = 0.00021`, **step-confound ruled out**); Exp 08b scripted, awaiting free 80GB GPU |
| [`09_mix_step_context_and_format_analysis_start_26Dec2026/`](09_mix_step_context_and_format_analysis_start_26Dec2026/) | Exploratory CPU mixture step-context & format reading + manuscript QA reports | Done (`12-26-2026`): `mix_2M` keeps `94.8%` boxing; `nl_1M` beats `nl_2M` `+4.27 pp` (`p = 0.0039`) |
| [`10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/`](10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/) | Step-matched mixture (`mix_63steps`, `nl_1M_170steps`) + 4× lower LR (`5e-6`) sensitivity | Done (`12-27-2026`): `mix_63steps - nl_1M = -10.20 pp` (`p = 0.00013`, NL-dosage dilution + additive-data harm); `lr=5e-6` `-13.60 pp` (`p = 0.00987`, LR confound ruled out) |
| [`11_cross_family_llama3_replication_start_26Dec2026/`](11_cross_family_llama3_replication_start_26Dec2026/) | Cross-family step-matched (`129` updates, `~1.23M` Lean vs `2.00M` NL tokens) replication on `NousResearch/Meta-Llama-3.1-8B` (Sherlock L40S) | Done (`12-28-2026`, `7/7` cells): **H1 refuted (harm)** — GSM8K `-15.34 pp` (`p = 0.00236`, `0.15%` no-answer, boxed-only `18.5–21.3%` vs `52.9–56.0%`, `+15.74 pp` vs base); MATH-500 `-16.40 pp` (`p = 0.00064`, format-confounded `86.0%` no-answer from `7.0%` base); MMLU Math `+1.42 pp` (`p = 0.104`, ns) |
| [`12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/`](12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/) | Wave 2 mini-scale 4-arm controlled factorial (`33,303` tokens, `60` steps) bridging Mathlib `v4.35.0` filter to SFT | Done (`12-27-2026`): NL prompt (`72` rows) scores `+10.27 pp` over bare-ID (`167` rows, `p = 0.0142`, confounded by row count & response masking), neutral vs base (`+0.13 pp`), still trails NL math `-12.27 pp` (`p = 0.00074`) |
| [`13_unconfounded_wave2_and_mix_controls_start_28Dec2026/`](13_unconfounded_wave2_and_mix_controls_start_28Dec2026/) | Response-token-matched Wave 2 prompt isolation (`167/167` filtered statements + unchecked proofs, exact `30,215` resp tokens, `60` steps) + Exp 10 additive-data control (`nl_373k_1epoch`, `770` rows, `25` steps) | Done (`12-28-2026`, `9/9` cells, `0` mismatches): **13A** `nlprompt - idprompt = -2.13 pp` (`p = 0.396`, ns; `-10.33 pp` vs base `p = 0.00216` — Exp 12 `+10.27 pp` advantage did not survive response-token matching); **13B** `mix_63steps - nl_373k_1epoch = -5.27 pp` (paired `p = 0.02335`, Welch `p = 0.0200`, 63 vs 25 steps without neutral-filler control) |
| [14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/](14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) | Filler, schedule and prompt overlap controls | 9/9 complete |
| [15_paired_item_sensitivity_start_30Dec2026/](15_paired_item_sensitivity_start_30Dec2026/results.md) | Paired question sensitivity on saved predictions | 6/6 complete. [Frozen plan](15_paired_item_sensitivity_start_30Dec2026/PREREG.md) |
| `march/` & `pass_at_k/` | Early historical scripts/logs | Historical |
