# Pre-Registration — Experiment 14: Neutral-Filler Step-Matched Mixture Control, Low-Epoch Wave-2 Filtered SFT, and Benchmark-Overlap Decontamination Audit

**Date frozen:** `12-29-2026` (committed to `origin/main` BEFORE launching any Exp 14 training, evaluation, or decontamination analysis)
**Experiment folder:** `experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/`
**Evidence label:** **benchmark score** (Parts 14A and 14B: instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, frozen grader v2.1; 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing) + **deterministic corpus/prediction audit** (Part 14C).

---

## 1. Scientific Motivation (Closing Independent QA Findings M1, M2/M3, and M6)

Independent opposite-family QA (`claude_vals_final_qa_12-28-2026.md`, `claude-opus-5-5`) identified three causal/methodological ambiguities remaining after Exp 13:
1. **M1 (Neutral-filler & schedule control for Exp 13B):** Exp 13B showed `mix_63steps` (`58.07%`) scored `-5.27 pp` below `nl_373k_1epoch` (`63.33%`, paired `p = 0.0234`, Welch `p = 0.0200`), but the two arms differed in optimizer updates (`63` vs `25`), cosine learning-rate horizon (`63` vs `25`), and total tokens (`~740k` vs `372.6k`) without a neutral non-math filler control.
2. **M2/M3 (Low-epoch control for Exp 13A):** Exp 13A trained `wave2_all167_nlprompt` (`167` round-trip-filtered Mathlib `v4.35.0` statements paired with unchecked informal proofs, `30,215` response tokens) for `60` updates (`~11.5` epochs), yielding `44.47%` (`-10.33 pp` below base). Testing `11` updates (`~2.11` epochs) separates `11.5`-epoch over-cycling from intrinsic failure to improve (or degrade) MATH-500.
3. **M6 (In-domain proximity / contamination audit of `AI-MO/NuminaMath-CoT`):** Quantifying exact normalized problem overlap and word `13`-gram / `8`-gram overlap between our training files (`nl_2M`, `nl_1M`, `nl_373k_1epoch`, `lean_2M`, `wave2_all167_nlprompt`) and test benchmarks (`MATH-500`, `GSM8K`), and re-scoring Exp 04, Exp 10, and Exp 13 strictly excluding all overlapping items, separates literal test leakage from general in-domain transfer.

---

## 2. Exact Experimental Protocol

### Base Model, Training, and Decoding (Identical to Exp 04 / 10 / 12 / 13)
- **Model:** `Qwen/Qwen3-4B-Base` (bf16, offline cached on SNAP `mercury2.stanford.edu`, RTX A4000 16 GB).
- **LoRA recipe:** `r = 16`, `alpha = 32`, `dropout = 0.05`, target modules `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`, response-only loss masking (`labels = -100` on prompt tokens), `max_seq_len = 1024`, `micro_batch = 2`, `grad_accum = 16` (effective batch size `32`), `learning_rate = 2e-5`, cosine LR schedule, `warmup_ratio = 0.05`.
- **Seeds:** `42, 43, 44` (`3` seeds per arm, `9` total GPU cells).
- **Evaluation prompt (exact verbatim string):** `Problem:\n<problem>\n\nPut your final answer within \boxed{}.\n\nSolution:\n`
- **Decoding:** greedy (`do_sample = False`), `max_new_tokens = 1024`, `batch_size = 16`.
- **Grader:** frozen `grader_v2.py` (v2.1, tuple- and percent-aware exact equivalence) on `MATH-500` (`n = 500`) and `GSM8K` (`n = 1,319`), plus 0-shot option log-probability `MMLU Math` (`abstract_algebra`, `college_mathematics`, `high_school_mathematics`, `n = 470`).

### Arms (`9` GPU Cells)
1. **`mix_63steps_neutral_filler` (Part 14A, `max_steps = 63`, `1.0` exact epoch):**
   - Exact `770` rows from Exp 13 `nl_373k_1epoch.jsonl` (`372,643` total / `303,877` response tokens) PLUS `1,246` deterministic non-math Wikipedia prose rows built from offline cached `hotpot_qa` (`fullwiki`, CC BY-SA 4.0) with math-topic exclusion, formatted as `Problem:\nTopic: <title>\n\nSolution:\n<prose>\n`, matched 1-to-1 on response-token length to the first `1,246` Lean rows in `mix_2M.jsonl` (`2,016` total rows, shuffled with fixed seed `20261229`).
   - Exact match to Exp 10 `mix_63steps` on optimizer updates (`63`), cosine LR horizon (`63`), total rows (`2,016`), and total/response tokens (`~745k`), replacing only Lean proofs with neutral non-math English prose.
2. **`nl_373k_63steps` (Part 14A, `max_steps = 63`, `~2.62` epochs):**
   - Byte-identical `770`-row `nl_373k_1epoch.jsonl` trained for `63` updates (`cosine` LR horizon `63`), isolating extra updates / schedule change on the same NL rows without adding any off-distribution rows.
3. **`wave2_all167_nlprompt_2ep` (Part 14B, `max_steps = 11`, `~2.11` epochs):**
   - Byte-identical `167`-row `wave2_all167_nlprompt.jsonl` (`71,941` total / `30,215` response tokens) from Exp 13A trained for `11` updates (`352` row presentations = `2.11` epochs) instead of `60` updates (`11.5` epochs).

### Deterministic Decontamination Audit (Part 14C, CPU)
- Normalize all problem texts (lowercase, strip whitespace/punctuation, collapse spaces) and extract word `8`-grams and word `13`-grams from every prompt in `nl_2M` (`nl_math_control.jsonl`), `nl_1M.jsonl`, `nl_373k_1epoch.jsonl`, `lean_2M` (`lean_unfiltered.jsonl`), and `wave2_all167_nlprompt.jsonl`.
- Flag any `MATH-500` (`n=500`) or `GSM8K` (`n=1,319`) test problem with exact normalized match, `>= 1` shared word `13`-gram, or `>= 1` shared word `8`-gram with any training prompt.
- Re-score committed per-item predictions for Exp 04 (`base`, `lean_2M`, `nl_2M`), Exp 10 (`mix_63steps`, `nl_1M`), and Exp 13 (`nl_373k_1epoch`, `wave2_all167_nlprompt`) on the strictly clean (`0` shared `8`-gram) subsets.

---

## 3. Primary Statistical Tests, Multiple-Comparison Correction, and Decision Rules

**Primary family (Bonferroni $\alpha = 0.025$ across 2 primary GPU hypotheses: H14A-1 and H14B-1; Part 14C decontamination robustness check reported at $\alpha = 0.025$):**
- For cross-run comparisons against Exp 10 / Exp 13 (no shared data-shuffle randomness across distinct runs), the **two-sided Welch `t`-test** across the `3` seed means is primary (with paired `df = 2` `t`-test also reported for continuity). For within-Exp-14 contrasts and single-run `base` comparisons, two-sided paired `t`-test (`df = 2`) is primary.

1. **H14A-1 (Primary — Lean-specific vs. generic off-distribution filler interference on MATH-500):**
   - Contrast: `exp10 mix_63steps` (`58.07%`) minus `exp14 mix_63steps_neutral_filler`.
   - **`LEAN_SPECIFIC_HARM_CONFIRMED`**: `mix_63steps < mix_63steps_neutral_filler` on `3/3` seeds AND Welch two-sided $p < 0.025$.
   - **`GENERIC_FILLER_DILUTION`**: Welch $p \ge 0.05$ (or `|Δ| < 2.0 pp`) AND `mix_63steps_neutral_filler - exp13 nl_373k_1epoch < -2.0 pp` with Welch $p < 0.05$.
   - **`INCONCLUSIVE`**: otherwise.
2. **H14B-1 (Primary — Low-epoch 2-epoch Wave 2 filtered SFT vs. base and vs. 60-step Exp 13A on MATH-500):**
   - Contrasts: `wave2_all167_nlprompt_2ep - base (54.80%)` and `wave2_all167_nlprompt_2ep - exp13 wave2_all167_nlprompt (44.47%)`.
   - **`LOW_EPOCH_POSITIVE_TRANSFER`**: `> +1.5 pp` over base on `3/3` seeds AND paired $p < 0.025$.
   - **`INTRINSIC_HARM_AT_2EP`**: `< -1.5 pp` below base on `3/3` seeds AND paired $p < 0.025$.
   - **`OVER_CYCLING_EXPLAINS_DROP_NEUTRAL_AT_2EP`**: `wave2_all167_nlprompt_2ep - exp13 wave2_all167_nlprompt > +3.0 pp` (Welch $p < 0.025$) AND `wave2_all167_nlprompt_2ep` is statistically indistinguishable from base ($p \ge 0.05$ or `|Δ| <= 2.0 pp`).
   - **`INCONCLUSIVE`**: otherwise.
3. **H14C-1 (Decontamination robustness on Exp 04 MATH-500):**
   - On the strictly `8`-gram-clean subset of MATH-500, verify whether Exp 04 `lean_2M - nl_2M < 0` (`3/3` seeds, paired $p < 0.025$) and `lean_2M - base < 0` (`3/3` seeds, paired $p < 0.025$) persist unchanged.
4. **Exploratory diagnostics (clearly labeled exploratory):** `nl_373k_63steps` vs `nl_373k_1epoch` and vs `mix_63steps_neutral_filler`; GSM8K and 0-shot MMLU Math across all Exp 14 arms; `13`-gram vs `8`-gram sensitivity.

---

## 4. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Draft (ICML 2027 Rigor 12)

- **Title:** Neutral-Filler Mixture Control, Low-Epoch Filtered Mathlib SFT, and Benchmark-Overlap Decontamination Audit for Informalized Lean SFT
- **Have any data been collected for this study already?** No new Exp 14 model training or evaluation runs have been executed; Part 14C audits already-collected Exp 04/10/13 predictions against fixed training files under a pre-specified n-gram rule.
- **Main question / hypotheses:** (1) Does replacing informalized Lean rows in a 63-step 50/50 NL+Lean mixture with length-matched neutral non-math English Wikipedia prose (`mix_63steps_neutral_filler`, `2,016` rows, `63` steps) eliminate or reproduce the `-5.27 pp` MATH-500 drop below `nl_373k_1epoch`? (2) Does reducing training on `167` round-trip-filtered Mathlib `v4.35.0` pairs from `60` steps (`11.5` epochs) to `11` steps (`2.1` epochs) eliminate the `-10.33 pp` drop below base or yield positive MATH-500 transfer? (3) Do Exp 04's negative-transfer MATH-500 gaps persist after strictly removing every test item sharing any `8`-gram with `nl_2M` or `lean_2M`?
- **Dependent variable:** Exact-match benchmark accuracy on `MATH-500` (`n=500`, primary) and `GSM8K` (`n=1,319`, secondary) under greedy decoding (`max_new_tokens=1024`) with instructed `\boxed{}` prompt and frozen grader v2.1, plus 0-shot option log-probability `MMLU Math` (`n=470`).
- **Conditions:** Three arms on `Qwen/Qwen3-4B-Base` (LoRA `r=16, alpha=32, lr=2e-5`, cosine LR): `mix_63steps_neutral_filler` (`63` steps), `nl_373k_63steps` (`63` steps), `wave2_all167_nlprompt_2ep` (`11` steps), `3` seeds (`42, 43, 44`) each (`9` runs total).
- **Analyses:** Two-sided Welch `t`-tests (primary for cross-run contrasts) and paired `df=2` `t`-tests (within-run / vs-base contrasts) with Bonferroni $\alpha = 0.025$ over the two primary GPU hypotheses (`H14A-1`, `H14B-1`); deterministic `8`-gram / `13`-gram overlap filtering for `H14C-1`.
- **ICML 2027 Pre-Registration Form Answer:** *Yes (internal git-committed pre-registration prior to data collection for Exp 14 at commit `<commit-sha>` in `experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/PREREG.md`; public anonymous OSF mirror pending author upload before camera-ready).*
