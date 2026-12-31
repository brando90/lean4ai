# lean4ai results, consolidated (updated 12-30-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md>

**TLDR:** Public 2026 Lean-checked measurements and controlled `Qwen3-4B-Base` (Exp 01–10, 12–17) + complete 3-seed `Meta-Llama-3.1-8B` (Exp 11 `7/7` cells) LoRA fine-tuning results only. The 2024 internship scores, including a proprietary 8B model, stay in the private consolidated Doc until Soonho Kong and Zhizhen Qin approve them.

**As of 12-30-2026.** [Experiment 16](16_matched_schedule_prefix_start_30Dec2026/results.md) evaluated nine checkpoints and 16,371 predictions. At update 11 of the same 60-update trajectory, MATH-500 accuracy was 9.87 points higher [+5.27, +14.53] and GSM8K accuracy 6.62 points lower [−9.15, −4.12] across 500 and 1,319 questions, respectively. Both 98.75% question intervals adjust for four contrasts with the three fitted seeds held fixed. Changing the learning-rate schedule at equal exposure was inconclusive on both tasks.

The historical diagnostic checked all 10,914 earlier schedule grades. Crediting only missing answers can move the MATH-500 difference through zero but leaves the shorter schedule behind on GSM8K. [Experiment 17](17_paired_answer_transitions_start_30Dec2026/results.md) decomposed four prior comparisons over 21,828 grades, including those same 10,914. Pairs with both answers extractable contributed −10.27 points [−14.00, −6.53] to the 2M Lean-minus-math MATH-500 gap and +2.47 [−1.13, +6.13] to the 11-minus-60 gap. Intervals adjust for four exploratory question comparisons and hold trained models fixed. [Companion Doc](https://docs.google.com/document/d/1zxMVJtTL9Sro3XYv_K6G65Sdu_QJ1SavRogLdGtKQ0Q/edit).

**As of 12-30-2026.** [Exp 14](14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) and [Exp 15](15_paired_item_sensitivity_start_30Dec2026/results.md) qualify the earlier mixture claim. Lean minus Wikipedia is +0.20 points on MATH-500 (adjusted question interval −3.80 to +4.20). Training the 167 pairs for 11 vs 60 updates gained 9.80 points on MATH-500 and lost 7.15 on GSM8K. All nine runs finished.

One place for the lean4ai results that can be public. Every number carries a label:
**Lean-checked** (Lean 4 decided it), **benchmark score** (answer accuracy against a key), **reading** (a person or model judged text).
None of these results use differential testing (no DT).

The 2024 internship results (Qwen2-1.5B, Llama3.1-8B, InternLM, DeepSeek-Coder, an Amazon 8B model) are held back until the collaborators approve public release; the full consolidated tables are in a private Doc.

As of 11-27-2026: when Brando referred to the Amazon “data” from Soonho, he meant the tables, plots, figures, and evaluation results Soonho already sent on 11-01-2026, not a raw generated training corpus. Do not wait on Soonho for generated training data, and do not copy internship or proprietary 8B model numbers from that archive or from the private Doc into this file. Decisions and the agent prompt: `experiments/lean2agi_tmlr_2026/qa.md`, `experiments/lean2agi_tmlr_2026/mega_prompt.md`.

## Current results (2026)

### 1. Controlled `Qwen3-4B-Base` LoRA SFT on Public Informalized Lean (Exp 01–05b, 07–09; **benchmark score**, no Lean check, no DT)

All controlled 2026 runs fine-tuned `Qwen/Qwen3-4B-Base` (LoRA `r=16, alpha=32, dropout=0.05`, `lr=2e-5`, seeds `42, 43, 44`, greedy `max_new_tokens=1024`) on public `AI4M/leandojo-informalized` (unfiltered or syntactically cleaned) versus token-matched `AI-MO/NuminaMath-CoT` controls. Instructed-boxed rows use `"Put your final answer within \boxed{}."` and frozen tuple/percent-aware grader v2.1.

| Experiment | Arm | Dataset tokens | Updates | MATH-500 (`n=500`, 3-seed mean) | GSM8K (`n=1,319`, 3-seed mean) | MMLU Math 0-shot (`n=470`, 3-seed mean) |
|---|---|---:|---:|---:|---:|---:|
| Exp 01 (orig. prompt) | `base` (1 run) | 0 | -- | 33.60% | 80.52% | -- |
| Exp 01 (orig. prompt) | `lean_unfiltered` | 8M | -- | 27.47% | 78.06% | -- |
| Exp 01 (orig. prompt) | `nl_math_control` | 8M | -- | 63.67% | 88.75% | -- |
| Exp 04 (instructed, SNAP) | `base` (1 run) | 0 | -- | 54.80% | 75.28% | 54.26% |
| Exp 04 (instructed, SNAP) | `lean_2M` | 2M | 211 | 48.60% | 85.70% | 53.97% |
| Exp 04 (instructed, SNAP) | `nl_2M` | 2M | 124 | 64.00% | 87.64% | 54.96% |
| Exp 08a (step-matched) | `lean_124steps` | 2M* | 124 | 48.00% | 85.75% | 52.98% |
| Exp 05 (Stage 2, SNAP) | `nl_1M` | 1M | 63 | 68.27% | 89.79% | 55.32% |
| Exp 05 (Stage 2, SNAP) | `mix_2M` (1M Lean + 1M NL) | 2M | 170 | 61.60% | 88.12% | 54.75% |
| Exp 05 (clean ablation) | `lean_clean_2M` | 2M | 214 | 47.87% | 85.06% | 53.19% |
| Exp 05b (8M instructed, Sherlock L40S) | `base` (1 run) | 0 | -- | 53.20% | 75.89% | 54.68% |
| Exp 05b (8M instructed, Sherlock L40S) | `lean_unfiltered` (8M) | 8M | -- | 47.67% | 84.69% | 52.41% |
| Exp 05b (8M instructed, Sherlock L40S) | `nl_math_control` (8M) | 8M | -- | 63.40% | 83.45% | 53.62% |
| Exp 10 (step-matched mix, SNAP) | `mix_63steps` | 2M* | 63 | 58.07% | 89.06% | 54.40% |
| Exp 10 (step-matched NL, SNAP) | `nl_1M_170steps` | 1M | 170 | 64.07% | 87.41% | 55.32% |
| Exp 10 (`lr=5e-6`, SNAP) | `lean_2M_lr5e6` | 2M* | 124 | 52.07% | 80.87% | 54.26% |
| Exp 10 (`lr=5e-6`, SNAP) | `nl_2M_lr5e6` | 2M | 124 | 65.67% | 90.35% | 55.11% |
| Exp 12 (Wave 2 pilot, SNAP) | `wave2_filtered_nlprompt` | 33.3k | 60 | 54.93% | 81.91% | 53.19% |
| Exp 12 (Wave 2 pilot, SNAP) | `wave2_filtered_idprompt` | 33.3k | 60 | 44.67% | 83.19% | 53.48% |
| Exp 12 (Wave 2 pilot, SNAP) | `leandojo_unfiltered_54k` | 33.3k | 60 | 51.00% | 86.88% | 53.97% |
| Exp 12 (Wave 2 pilot, SNAP) | `nl_math_54k` | 33.3k | 60 | 67.20% | 89.16% | 55.74% |
| Exp 13 (Wave 2 all-167 resp-match, SNAP) | `wave2_all167_nlprompt` | 71.9k (30.2k resp) | 60 | 44.47% | 84.81% | 53.62% |
| Exp 13 (Wave 2 all-167 resp-match, SNAP) | `wave2_all167_idprompt` | 33.2k (30.2k resp) | 60 | 46.60% | 82.56% | 54.47% |
| Exp 13 (Exp 10 additive-harm ctrl, SNAP) | `nl_373k_1epoch` | 372.6k | 25 | 63.33% | 88.35% | 54.75% |
| Exp 11 (`Llama-3.1-8B`, Sherlock L40S) | `base` (1 run) | 0 | -- | 7.00% | 20.02% | 39.79% |
| Exp 11 (`Llama-3.1-8B`, Sherlock L40S) | `nl_2M` (3 seeds) | 2M | 129 | 18.67% | 51.10% | 38.87% |
| Exp 11 (`Llama-3.1-8B`, Sherlock L40S) | `lean_2M` (3 seeds) | 2M* | 129 | 2.27% | 35.76% | 40.28% |

*\*`lean_124steps` capped training at `124` updates (processing 3,968 of 6,750 rows) to match `nl_2M`'s exact update count.*

Key paired contrasts (3 seeds, `df = 2`, two-sided paired `t`-test):
- **Exp 01 (8M, original prompt, frozen gate):** MATH-500 `lean - nl = -36.20 pp` (`p = 0.00027`), GSM8K `-10.69 pp` (`p = 0.0071`). Verdict: **H1 not supported**. Sherlock Exp 01 JSONLs verified byte-identical (SHA-256) to Exp 03 rebuilt arms; grader v2.1 regrade preserves direction and verdict.
- **Exp 03 (2M seed 42, format recovery):** Instructed-boxed prompt recovers `55.15%` (`95%` bootstrap CI `[41.6%, 67.3%]`) of the MATH-500 gap (`-33.0 pp -> -14.8 pp`), below the `0.80` "mostly format" line. Training-data audit (**reading** + regex): `100%` bare-identifier Lean prompts, `0.65%` vs `93.5%` answer markers, `95.5%` general proofs vs `85.5%` computational problems, `66.0%` vs `37.5%` error/hallucination rate (Codex `n=200`, Claude `n=50`, per-arm `kappa = 0.74–1.00`).
- **Exp 04 (2M instructed, 3 seeds, grader v2.1, frozen gate):** MATH-500 `lean_2M - nl_2M = -15.40 pp` (`t = -50.41, p = 0.00039`, `95% CI [-16.7, -14.1] pp`), `lean_2M - base = -6.20 pp` (`p = 0.00035`); format-sufficiency upper bound `UB_lean = 0.610–0.620 < 0.636–0.642` holds on all 3 seeds. GSM8K `-1.95 pp` (`p = 0.0476`, not significant at `0.025`; `+10.4 pp` above base). Verdict: **H1 refuted (harm) for unfiltered informalized Lean under this recipe**.
- **Exp 05b (8M instructed + MMLU, Sherlock L40S, descriptive):** MATH-500 `lean_8M - nl_8M = -15.73 pp` (`t = -26.55, p = 0.0014`, 3/3 seeds negative; format-sufficiency upper bound `0.608–0.618 < 0.626–0.648` holds on all 3 seeds), `lean_8M - base = -5.53 pp` (`p = 0.0092`); GSM8K `+1.24 pp` (`p = 0.0469`); pooled MMLU Math `-1.21 pp` vs NL (`p = 0.0926`) and `-2.27 pp` vs base (`p = 0.0181`).
- **Exp 08a (124-step-matched Lean control, frozen gate):** MATH-500 `lean_124steps - nl_2M = -16.00 pp` (`t = -69.28, p = 0.00021`), `lean_124steps - base = -6.80 pp` (`p = 0.00029`), `lean_124steps - lean_2M = -0.60 pp` (`p = 0.095`). Verdict: **step-confound ruled out**.
- **Exp 05 (Stage 2 mixture & syntax cleaning, frozen gate):** MATH-500 `mix_2M - nl_1M = -6.67 pp` (`t = -5.45, p = 0.0321`, all 3 seeds negative but misses `0.025` Bonferroni bar; **inconclusive / moderate shift**, arms not step-matched: `170` vs `63` updates); GSM8K `-1.67 pp` (`p = 0.00069`); `lean_clean_2M - nl_2M = -16.13 pp` (`p = 0.0102`); pooled MMLU Math `mix_2M - nl_1M = -0.57 pp` (`p = 0.287`).
- **Exp 07 & Exp 09 (diagnostics, exploratory):** `lean_2M` trails `nl_2M` on `7/7` MATH-500 subjects, forgets `73.3` base-correct items/seed (`75.5%` with extractable wrong boxed answers), and compresses reasoning length `-13.6%` (`907 -> 784` chars); `mix_2M` retains NL-like `94.8%` boxing while `nl_1M` beats `nl_2M` by `+4.27 pp` (`p = 0.0039`).
- **Exp 10 (step-matched mixture & `lr=5e-6` sensitivity, frozen gate):** MATH-500 `mix_63steps - nl_1M = -10.20 pp` (`t = -88.34, p = 0.00013`, NL-dosage substitution/dilution harm at fixed 63 updates since `mix_63steps` consumes `~373k` NL + `~373k` Lean tokens vs `1,000k` NL); `nl_1M_170steps - nl_1M = -4.20 pp` (`p = 0.0261`, `mix_2M - nl_1M_170steps = -2.47 pp`, `p = 0.326`, GSM8K `+0.71 pp`, `p = 0.0339`); `lean_2M_lr5e6 - nl_2M_lr5e6 = -13.60 pp` (`t = -9.99, p = 0.00987`, **`lr_overfitting_ruled_out`**; `-2.73 pp` vs base, `p = 0.0501`; GSM8K `-9.48 pp`, `p = 0.00102`).
- **Exp 12 (Wave 2 mini-scale 4-arm controlled factorial, exact `33,303` total tokens, `60` steps, frozen gate):** `wave2_filtered_nlprompt` (`72` rows) minus `wave2_filtered_idprompt` (`167` rows) = `+10.27 pp` MATH-500 (`t = +8.32, p = 0.0142 < 0.0167` Bonferroni; confounded by row count, response-only loss masking ~45% vs ~92%, and extraction rate `9.7%` vs `17.3%`); `wave2_filtered_nlprompt - base = +0.13 pp` (`p = 0.837`, 95% CI `[-2.32, +2.58]`, no significant harm below base); `wave2_filtered_nlprompt - leandojo_unfiltered_54k = +3.93 pp` (`p = 0.0628`, 3/3 seeds positive); `wave2_filtered_nlprompt - nl_math_54k = -12.27 pp` (`t = -36.80, p = 0.00074`, format UB holds `3/3` seeds, **still trails computational NL math**; GSM8K `-7.25 pp` vs NL and `-4.98 pp` vs LeanDojo; MMLU Math `53.19%`).
- **Exp 11 (`NousResearch/Meta-Llama-3.1-8B`, Sherlock L40S, step-matched `129` updates, `~1.23M` Lean vs `2.00M` NL tokens, COMPLETE `7/7` cells — base + 3/3 NL + 3/3 Lean, `verdict_H1_llama3 = refuted (harm)`):** **GSM8K `lean_2M - nl_2M = -15.34 pp` (`35.76%` vs `51.10%`, `t = -20.57`, `df = 2`, `p = 0.00236`, `95% CI [-18.55, -12.13]`, `noans = 0.15%` vs `0.03%` for NL, format UB holds `3/3` seeds, boxed-only accuracy `18.5–21.3%` vs `52.9–56.0%`, fallback `38.7%` vs `36.4–39.0%`, while `+15.74 pp` above base `20.02%`)**; MATH-500 `lean_2M - nl_2M = -16.40 pp` (`2.27%` vs `18.67%`, `t = -39.39`, `df = 2`, `p = 0.00064`, `95% CI [-18.19, -14.61]`, `-4.73 pp` vs low `7.00%` base, `p = 0.00316`; severely format-confounded by `86.0%` unanswered vs `21.0%` for NL); and 0-shot option log-prob MMLU Math `+1.42 pp` vs NL (`40.28%` vs `38.87%`, `p = 0.1038`, ns; `+0.50 pp` vs base `39.79%`, `p = 0.3168`).
- **Exp 13 (`13_unconfounded_wave2_and_mix_controls_start_28Dec2026/`, DONE `9/9` cells on SNAP `mercury2`, `0` recompute mismatches):**
  - **Part 13A (All `167/167` round-trip-filtered statements paired with unchecked informal proofs, exact `30,215` supervised response tokens, `60` steps / `~11.5` epochs, `H13A` NOT confirmed):** `wave2_all167_nlprompt` (`44.47%`) minus `wave2_all167_idprompt` (`46.60%`) = **`-2.13 pp`** MATH-500 (`95% CI [-10.70, +6.43]`, `p = 0.396`, ns; GSM8K `+2.25 pp`, `p = 0.0636`; MMLU Math `-0.85 pp`, `p = 0.270`), dropping **`-10.33 pp` below base (`p = 0.00216`)** and **`-22.73 pp` below the exploratory, cross-run, unmatched Exp 12 `nl_math_54k` reference (paired `p = 0.00145`, Welch `p = 0.00018`, format UB holds `3/3` seeds)** — showing Exp 12's `+10.27 pp` NL-prompt advantage did not survive response-token matching across all 167 survivors and that 11.5 epochs on 167 round-trip-filtered statements with unchecked proofs still substantially degrade MATH-500 below base.
  - **Part 13B (Exp 10 additive-data control at approximately fixed NL dosage, `H13B` CONFIRMED):** `nl_373k_1epoch` (`770` rows, `372,643` NL tokens matching the expected `2016/5410 * 1M` share, `25` steps) scores **`63.33%`** MATH-500 (`+8.53 pp` above base, `p = 0.00802`), so adding `~373k` Lean tokens and `1,246` Lean rows (`38` extra updates, `63` vs `25` steps, different cosine LR horizon, without a neutral-filler control) in `exp10 mix_63steps` (`58.07%`) lowered MATH-500 by **`-5.27 pp` (paired `t = -6.429, p = 0.02335`, Welch `t = -6.825, p = 0.0200`, `95% CI [-8.79, -1.74]`)** alongside `-4.94 pp` from reducing NL dosage from `1M` (`68.27%`) to `372.6k` (`63.33%`) (GSM8K `+0.71 pp`, `p = 0.217`, ns).

### 2. Qwen3-Base pass@k on ProofNet-v3 test (Lean-checked compile, not translation correctness)
183 tasks, N=100 samples per task, Lean 4.15 + Mathlib. Details and runner: `experiments/qwen3_repro_2026_11_01/`.

| Model | pass@1 | pass@5 | pass@10 | pass@50 | pass@100 | tasks with >=1 pass | gold compiles |
|---|---|---|---|---|---|---|---|
| Qwen3-1.7B-Base | 0.156 | 0.428 | 0.582 | 0.891 | 0.967 | 177/183 | 183/183 |
| Qwen3-4B-Base | 0.234 | 0.589 | 0.756 | 0.977 | 0.989 | 181/183 | 183/183 |
| Qwen3-8B-Base | 0.186 | 0.493 | 0.657 | 0.941 | 0.995 | 182/183 | 183/183 |

### 3. Lean to text to Lean round trip, 200 modern Mathlib statements (Lean-checked + Exp 06 audit)
167 of 200 survive (83.5%, 95% Wilson CI 77.7 to 88.0%), a Lean-checked round-trip survival rate (an automated fidelity proxy pending human audit, not an unconditional fidelity bound on English statements): 116 tier 1, 51 tier 2, 29 fail, 3 timeout, 1 not compiled (`153` Round 1 + `14/16` Round-2 repaired). **Exp 06 (`06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/`):** truncated `def ... :=` stubs (`93/200`) do not statistically explain overall survival (`80/93 = 86.0%` vs `87/107 = 81.3%`, Fisher `p = 0.446`; Tier-1 `64.5%` vs `52.3%`, `p = 0.087`, **Lean-checked**); `99/167` (`59.3%`) survivors carry writer uncertainties. In a blinded dual-model audit of `n=30` stratified survivors (**reading**, `codex` `gpt-6.3-astra` + `agy` `gemini-4-carbon-high`, `90.0%` overall agreement, `kappa = 0.6715`; proof `kappa = 0.7115`), both judges flagged `4/30` (`13.3%`, `[5.3%, 29.7%]`) consensus statement/proof errors (all 4 in `stub_exposed` vs `0/15` `stub_free`; `0/30` consensus statement errors; `7/30 = 23.3%` union). Note (**reading**): survivor `p167` (`IsRightContinuous.inv₀`) misstates right-continuity on arbitrary preorders while blind re-formalization restores `IsRightContinuous`. Figure: `experiments/lean2agi_tmlr_2026/paper/fig_roundtrip.pdf`; code: `experiments/lean_to_nl_modern_pilot_2026/`. Not done: human mathematician audit, scaling filtered pairs to 2M--8M tokens (mini-scale 167-pair downstream SFT pilots completed in Exp 12--13).

### 4. Compile versus faithful
In `brando90/agi4lean`, `experiments/03_passk_small_models` (Lean-checked): the pipeline accepts 94.5% of ProofNet gold statements taken from a different task (99.1% on MiniF2F); exact match with gold is at most 0.3% at pass@1.

### 5. Pantograph SFT scaling (`pantograph_sft_scaling_2026/`)
Plan only, no results yet.

## Appendix: superseded results (kept)
- Qwen3 pass@k, first batch (retracted): Qwen3-1.7B-Base pass@1 0.140, pass@10 0.567, pass@100 0.962 (176/183); 4B 0.156, 0.589, 0.951 (174/183); 8B 0.540, 0.821, 0.989 (181/183). Wrong: the batched Lean check charged errors to the wrong lines, so failing statements counted as passing. Replaced by the table above.
- Earlier model-reading audit of the 200 round-trip pairs (reading): replaced by the Lean-checked round trip.
