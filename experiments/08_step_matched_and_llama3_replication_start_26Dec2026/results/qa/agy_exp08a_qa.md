**TLDR-start:** [lean4ai: independent quality assurance (QA) review of Experiment 08a] Perform a read-only independent verification of Experiment 08a ([experiments/08_step_matched_and_llama3_replication_start_26Dec2026/](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/)) by regrading 500-problem Competition Mathematics (MATH-500) and Grade School Math 8K (GSM8K) predictions with frozen grader version 2.1, recomputing pooled Massive Multitask Language Understanding (MMLU) Mathematics benchmark scores from option log-probabilities, checking step and token metadata, applying the preregistered paired Student's t-test decision rule, and comparing against [exp08a_summary.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json).
# Independent Quality Assurance (QA) Report — Experiment 08a (`lean_124steps`, As of 12-26-2026)

- **Lane Verdict:** **PASS** (`0` numerical or decision-rule discrepancies against [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json) and [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/independent_recompute_exp08a.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/independent_recompute_exp08a.json)).
- **Preregistered Experiment 08a Verdict:** **`step-confound ruled out`** under the frozen decision rule in [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md).
- **Headline Finding:** On `Qwen/Qwen3-4B-Base` trained with Low-Rank Adaptation (LoRA) supervised fine-tuning (SFT) on unfiltered informalized Lean proofs (`lean_124steps`, capped at `124` optimizer steps to match the `124` optimizer updates of the natural-language mathematics SFT control `nl_2M`), the 500-problem Hendrycks Competition Mathematics (`MATH-500`, `test` split, $n = 500$) benchmark score trails `nl_2M` in `3/3` seeds by `-0.160000` (`-16.00` percentage points (`pp`)), 95% Student's $t$ confidence interval (CI) `[-0.169937, -0.150063]`, `p-val=0.0002083` (two-sided paired Student's $t$-test across seeds `{42, 43, 44}`, degrees of freedom (`df`) `= 2`, null hypothesis $H_0: \mu_\Delta = 0$, preregistered Bonferroni threshold $p < 0.025$), trails untuned `base` in `3/3` seeds by `-0.068000` (`-6.80 pp`, `[-0.072968, -0.063032]`, `p-val=0.0002882`), and shows no recovery over 211-step `lean_2M` (`-0.006000` or `-0.60 pp`, `[-0.014605, +0.002605]`, `p-val=0.0954660`).

---

## 1. Scope, Arms, and Verification Protocol

All metrics reported below are **benchmark scores** (proportions in $[0, 1]$, with percentages and `pp` differences for readability; no Lean kernel type-check and no differential testing).

- **Arms audited (`Qwen/Qwen3-4B-Base`, Brain Floating Point 16-bit (`bf16`) precision):**
  - **`lean_124steps`**: Unfiltered informalized Lean SFT (`lean_unfiltered.jsonl`, `6,750` rows, `2,000,000` corpus tokens) capped at `--max-steps 124` (`warmup_steps = 6`), seeds `42, 43, 44`, in [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/).
  - **`nl_2M`**: Natural-language (NL) mathematics SFT control (`nl_math_control.jsonl`, `3,962` rows, `2,000,000` corpus tokens, `124` optimizer steps, `warmup_steps = 6`), seed `42` from [~/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/nl_2M/seed_42/eval_boxed_instruction/](file:///Users/brandomiranda/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/nl_2M/seed_42/eval_boxed_instruction/) and seeds `43, 44` from [~/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/nl_2M/](file:///Users/brandomiranda/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/nl_2M/).
  - **`lean_2M`**: Full one-epoch unfiltered informalized Lean SFT (`lean_unfiltered.jsonl`, `6,750` rows, `2,000,000` corpus tokens, `211` optimizer steps, `warmup_steps = 11`), seed `42` from [~/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/lean_2M/seed_42/eval_boxed_instruction/](file:///Users/brandomiranda/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/lean_2M/seed_42/eval_boxed_instruction/) and seeds `43, 44` from [~/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/lean_2M/](file:///Users/brandomiranda/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/lean_2M/).
  - **`base`**: Untuned `Qwen/Qwen3-4B-Base` single deterministic greedy evaluation (`temperature = 0`, `do_sample = False`) from [~/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/base/seed_42/eval_boxed_instruction/](file:///Users/brandomiranda/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup/base/seed_42/eval_boxed_instruction/), plus Massive Multitask Language Understanding (`MMLU`) Mathematics comparators for `base`, `lean_2M`, and `nl_2M` from [~/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/runs/](file:///Users/brandomiranda/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results/runs/).
- **Independent checks executed (read-only, in-memory):**
  1. Re-extracted and regraded all `20` JavaScript Object Notation Lines (`JSONL`) prediction files (`10 × 500 = 5,000` `MATH-500` items and `10 × 1,319 = 13,190` Grade School Math 8K (`GSM8K`, `test` split) items; `18,190` items total) directly from `pred_raw` and `gold` using frozen grader version 2.1 ([~/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/grader_v2.py](file:///Users/brandomiranda/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/grader_v2.py)), ignoring saved `correct` and `pred_answer` fields. Verified zero duplicate item identifiers, identical item-to-gold mappings across all arms and seeds, and zero Symbolic Python (`SymPy`) 1-second timeouts.
  2. Recomputed all `30` `MMLU` Mathematics subset `JSONL` files (`10` runs $\times$ `470` `test`-split items: `abstract_algebra` $n = 100$, `college_mathematics` $n = 100$, `high_school_mathematics` $n = 270$; `4,700` items total) directly from `option_logprobs` ($\arg\max_{L \in \{A, B, C, D\}} \log P(L)$ compared against `gold_letter`).

---

## 2. Benchmark Scores by Arm and Seed

### Table 2A: Instructed-Boxed `MATH-500` ($n = 500$) and `GSM8K` ($n = 1{,}319$) Benchmark Scores (Frozen Grader v2.1)

Sample standard deviation (`SD`) uses unbiased divisor $n - 1$ across the `3` seeds (`42, 43, 44`). `Saved Online` denotes the raw `correct` boolean count written prior to v2.1 regrading; `v2.1 Flips` counts item-level changes between saved flags and frozen grader v2.1.

| Arm | Optimizer Steps | Seed | `MATH-500` Correct / $n$ | `MATH-500` Benchmark Score | `MATH-500` Saved Online (`v2.1` Flips) | `GSM8K` Correct / $n$ | `GSM8K` Benchmark Score | `GSM8K` Saved Online (`v2.1` Flips) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `base` | `0` | deterministic | `274 / 500` | `0.548000` (`54.80%`) | `275` (`1`) | `993 / 1319` | `0.752843` (`75.28%`) | `992` (`1`) |
| `lean_124steps` | `124` | `42` | `240 / 500` | `0.480000` (`48.00%`) | `240` (`0`) | `1130 / 1319` | `0.856710` (`85.67%`) | `1126` (`4`) |
| `lean_124steps` | `124` | `43` | `241 / 500` | `0.482000` (`48.20%`) | `241` (`0`) | `1130 / 1319` | `0.856710` (`85.67%`) | `1123` (`7`) |
| `lean_124steps` | `124` | `44` | `239 / 500` | `0.478000` (`47.80%`) | `239` (`0`) | `1133 / 1319` | `0.858984` (`85.90%`) | `1128` (`5`) |
| **`lean_124steps` (mean ± SD)** | **`124`** | **`42–44`** | **`240.0 / 500`** | **`0.480000 ± 0.002000`** | — | **`1131.0 / 1319`** | **`0.857468 ± 0.001313`** | — |
| `lean_2M` | `211` | `42` | `244 / 500` | `0.488000` (`48.80%`) | `244` (`0`) | `1124 / 1319` | `0.852161` (`85.22%`) | `1118` (`6`) |
| `lean_2M` | `211` | `43` | `242 / 500` | `0.484000` (`48.40%`) | `242` (`0`) | `1134 / 1319` | `0.859742` (`85.97%`) | `1129` (`5`) |
| `lean_2M` | `211` | `44` | `243 / 500` | `0.486000` (`48.60%`) | `243` (`0`) | `1133 / 1319` | `0.858984` (`85.90%`) | `1130` (`3`) |
| **`lean_2M` (mean ± SD)** | **`211`** | **`42–44`** | **`243.0 / 500`** | **`0.486000 ± 0.002000`** | — | **`1130.3 / 1319`** | **`0.856962 ± 0.004176`** | — |
| `nl_2M` | `124` | `42` | `318 / 500` | `0.636000` (`63.60%`) | `318` (`2`) | `1151 / 1319` | `0.872631` (`87.26%`) | `1151` (`0`) |
| `nl_2M` | `124` | `43` | `321 / 500` | `0.642000` (`64.20%`) | `320` (`1`) | `1169 / 1319` | `0.886277` (`88.63%`) | `1169` (`0`) |
| `nl_2M` | `124` | `44` | `321 / 500` | `0.642000` (`64.20%`) | `321` (`2`) | `1148 / 1319` | `0.870356` (`87.04%`) | `1148` (`0`) |
| **`nl_2M` (mean ± SD)** | **`124`** | **`42–44`** | **`320.0 / 500`** | **`0.640000 ± 0.003464`** | — | **`1156.0 / 1319`** | **`0.876422 ± 0.008611`** | — |

### Table 2B: Zero-Shot Option Log-Probability `MMLU` Mathematics Benchmark Scores (Pooled $n = 470$)

| Arm | Seed | `abstract_algebra` ($n=100$) | `college_mathematics` ($n=100$) | `high_school_mathematics` ($n=270$) | Pooled Correct / $n$ ($n=470$) | Pooled `MMLU` Math Benchmark Score | Saved Flag Mismatches |
|---|---|---:|---:|---:|---:|---:|---:|
| `base` | deterministic | `48 / 100` (`0.4800`) | `53 / 100` (`0.5300`) | `154 / 270` (`0.570370`) | `255 / 470` | `0.542553` (`54.26%`) | `0` |
| `lean_124steps` | `42` | `49 / 100` (`0.4900`) | `52 / 100` (`0.5200`) | `148 / 270` (`0.548148`) | `249 / 470` | `0.529787` (`52.98%`) | `0` |
| `lean_124steps` | `43` | `48 / 100` (`0.4800`) | `51 / 100` (`0.5100`) | `148 / 270` (`0.548148`) | `247 / 470` | `0.525532` (`52.55%`) | `0` |
| `lean_124steps` | `44` | `49 / 100` (`0.4900`) | `51 / 100` (`0.5100`) | `151 / 270` (`0.559259`) | `251 / 470` | `0.534043` (`53.40%`) | `0` |
| **`lean_124steps` (mean ± SD)** | **`42–44`** | **`0.486667 ± 0.005774`** | **`0.513333 ± 0.005774`** | **`0.551852 ± 0.006415`** | **`249.0 / 470`** | **`0.529787 ± 0.004255`** | **`0`** |
| `lean_2M` | `42` | `49 / 100` (`0.4900`) | `51 / 100` (`0.5100`) | `152 / 270` (`0.562963`) | `252 / 470` | `0.536170` (`53.62%`) | `0` |
| `lean_2M` | `43` | `49 / 100` (`0.4900`) | `51 / 100` (`0.5100`) | `153 / 270` (`0.566667`) | `253 / 470` | `0.538298` (`53.83%`) | `0` |
| `lean_2M` | `44` | `51 / 100` (`0.5100`) | `50 / 100` (`0.5000`) | `155 / 270` (`0.574074`) | `256 / 470` | `0.544681` (`54.47%`) | `0` |
| **`lean_2M` (mean ± SD)** | **`42–44`** | **`0.496667 ± 0.011547`** | **`0.506667 ± 0.005774`** | **`0.567901 ± 0.005658`** | **`253.7 / 470`** | **`0.539716 ± 0.004429`** | **`0`** |
| `nl_2M` | `42` | `50 / 100` (`0.5000`) | `54 / 100` (`0.5400`) | `156 / 270` (`0.577778`) | `260 / 470` | `0.553191` (`55.32%`) | `0` |
| `nl_2M` | `43` | `47 / 100` (`0.4700`) | `54 / 100` (`0.5400`) | `157 / 270` (`0.581481`) | `258 / 470` | `0.548936` (`54.89%`) | `0` |
| `nl_2M` | `44` | `49 / 100` (`0.4900`) | `54 / 100` (`0.5400`) | `154 / 270` (`0.570370`) | `257 / 470` | `0.546809` (`54.68%`) | `0` |
| **`nl_2M` (mean ± SD)** | **`42–44`** | **`0.486667 ± 0.015275`** | **`0.540000 ± 0.000000`** | **`0.576543 ± 0.005658`** | **`258.3 / 470`** | **`0.549645 ± 0.003250`** | **`0`** |

---

## 3. Paired Contrasts and Two-Sided Student's $t$-Test Results ($\text{df} = 2$)

Each contrast computes per-seed differences $\Delta_s = \text{score}(\texttt{lean\_124steps}, s) - \text{score}(\text{comparator}, s)$ for seeds $s \in \{42, 43, 44\}$ (`df = 2`, null hypothesis $H_0: \mu_\Delta = 0$, 95% Student's $t$ interval $\bar{\Delta} \pm t_{0.975, 2} \cdot \text{SD} / \sqrt{3}$ with $t_{0.975, 2} = 4.302653$; resampling/inference unit = `3` training seeds, which does not capture benchmark-item sampling variance or cross-model-family variance). Both `scipy.stats.t.sf` and the exact $\text{df} = 2$ closed form $p = 1 - |t| / \sqrt{2 + t^2}$ agree to $< 10^{-15}$.

| Benchmark | Contrast | $\Delta_{42}$ | $\Delta_{43}$ | $\Delta_{44}$ | Mean $\bar{\Delta}$ (`pp`) | SD | Student's $t$ (`df=2`) | 95% Student's $t$ CI | Two-Sided $p$-Value |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`MATH-500`** ($n=500$) | `lean_124steps - nl_2M` | `-0.156000` | `-0.160000` | `-0.164000` | **`-0.160000`** (`-16.00 pp`) | `0.004000` | `-69.2820` | `[-0.169937, -0.150063]` | **`0.00020827`** (`< 0.025`) |
| **`MATH-500`** ($n=500$) | `lean_124steps - lean_2M` | `-0.008000` | `-0.002000` | `-0.008000` | **`-0.006000`** (`-0.60 pp`) | `0.003464` | `-3.0000` | `[-0.014605, +0.002605]` | `0.09546597` |
| **`MATH-500`** ($n=500$) | `lean_124steps - base` | `-0.068000` | `-0.066000` | `-0.070000` | **`-0.068000`** (`-6.80 pp`) | `0.002000` | `-58.8897` | `[-0.072968, -0.063032]` | **`0.00028823`** (`< 0.025`) |
| **`GSM8K`** ($n=1{,}319$) | `lean_124steps - nl_2M` | `-0.015921` | `-0.029568` | `-0.011372` | **`-0.018954`** (`-1.90 pp`) | `0.009469` | `-3.4669` | `[-0.042477, +0.004569]` | `0.07407407` |
| **`GSM8K`** ($n=1{,}319$) | `lean_124steps - lean_2M` | `+0.004549` | `-0.003033` | `0.000000` | **`+0.000505`** (`+0.05 pp`) | `0.003816` | `+0.2294` | `[-0.008974, +0.009985]` | `0.83987185` |
| **`GSM8K`** ($n=1{,}319$) | `lean_124steps - base` | `+0.103867` | `+0.103867` | `+0.106141` | **`+0.104625`** (`+10.46 pp`) | `0.001313` | `+138.0000` | `[+0.101363, +0.107887]` | **`0.00005251`** (`< 0.025`) |
| **Pooled `MMLU` Math** ($n=470$) | `lean_124steps - nl_2M` | `-0.023404` | `-0.023404` | `-0.012766` | **`-0.019858`** (`-1.99 pp`) | `0.006142` | `-5.6000` | `[-0.035116, -0.004601]` | `0.03043929` |
| **Pooled `MMLU` Math** ($n=470$) | `lean_124steps - lean_2M` | `-0.006383` | `-0.012766` | `-0.010638` | **`-0.009929`** (`-0.99 pp`) | `0.003250` | `-5.2915` | `[-0.018003, -0.001855]` | `0.03390822` |
| **Pooled `MMLU` Math** ($n=470$) | `lean_124steps - base` | `-0.012766` | `-0.017021` | `-0.008511` | **`-0.012766`** (`-1.28 pp`) | `0.004255` | `-5.1962` | `[-0.023337, -0.002195]` | `0.03509872` |

---

## 4. Preregistered Decision Rule Evaluation (`MATH-500`, Bonferroni $p < 0.025$)

Applying Section 1 of [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/PREREG.md#L16-L19):

| Preregistered Rule | Criterion | Observed Measurement | Triggered? |
|---|---|---|---|
| **1. Step-confound ruled out** | `lean_124steps - nl_2M < 0` in `3/3` seeds **and** two-sided $p < 0.025$, **and** `lean_124steps - base < 0` in `3/3` seeds | `lean_124steps - nl_2M` deltas `[-0.156, -0.160, -0.164]` (`3/3 < 0`), $p = 0.0002083 < 0.025$; `lean_124steps - base` deltas `[-0.068, -0.066, -0.070]` (`3/3 < 0`) | **YES (`true`)** |
| **2. Partial step-count effect** | `mean(lean_124steps - lean_2M) > +0.02` while still trailing `nl_2M` | `mean(lean_124steps - lean_2M) = -0.006000` (deltas `[-0.008, -0.002, -0.008]`, all $\le +0.02$) | **NO (`false`)** |
| **3. Step-confound explains harm** | `\|mean(lean_124steps - nl_2M)\| <= 0.015` or sign flip (`mean > 0`) | `\|mean\| = 0.160000 > 0.015`, negative in `3/3` seeds | **NO (`false`)** |

**Verified Preregistered Verdict:** **`step-confound ruled out`**.

---

## 5. Step Count and Training Token Metadata Check

Verified directly from `train_metrics.json` and Stanford Network Analysis Project (`SNAP`) `mercury2` NVIDIA Ray Tracing Texel eXtreme (`RTX`) A4000 16-gigabyte (`GB`) graphics processing unit (`GPU`) training logs ([~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/logs/](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/logs/)):

| Seed | File | `global_step` | `train_tokens` | `train_rows` | `warmup_steps` | Final `epoch` | `train_loss` | Check Result |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `42` | [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_42/train_metrics.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_42/train_metrics.json) | `124` | `2000000` | `6750` | `6` | `0.5879` | `0.607535` | **PASS** |
| `43` | [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_43/train_metrics.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_43/train_metrics.json) | `124` | `2000000` | `6750` | `6` | `0.5879` | `0.611567` | **PASS** |
| `44` | [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_44/train_metrics.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/runs/lean_124steps/seed_44/train_metrics.json) | `124` | `2000000` | `6750` | `6` | `0.5879` | `0.607830` | **PASS** |

*Provenance note on `train_tokens`:* In [~/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/train_sft.py](file:///Users/brandomiranda/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/train_sft.py#L254-L255), `train_tokens` records `sum(row["n_tokens"])` across the loaded `2,000,000`-token `lean_unfiltered.jsonl` corpus (`6,750` rows). Capping `--max-steps 124` at effective batch size `32` (`micro_batch=2 × grad_accum=16`) processes `3,968 / 6,750` examples (`0.5879` epochs, $\approx 1.18\text{M}$ consumed tokens) so that total optimizer updates (`124`) and cosine warmup/decay schedule (`warmup_steps = 6`) exactly match `nl_2M`.

---

## 6. Discrepancies vs. `exp08a_summary.json` and Audit Notes

- **Discrepancies vs. [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results/exp08a_summary.json):** **None (`0` discrepancies).** Every cell numerator/denominator, benchmark score, `online_correct` count, `v21_flips` count, `MMLU` subset score, `flag_mismatch` count, `train_metrics.json` field, contrast vector (`deltas`, `mean`, `sd`, `t`, `df`, `p_two_sided`, `ci95`, all matching within $< 10^{-14}$), and decision boolean matches our independent recomputation identically.
- **Non-blocking audit observations:**
  1. **Wall-clock `ITIMER_REAL` SymPy timeout sensitivity under high central processing unit (`CPU`) load:** [~/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py](file:///Users/brandomiranda/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py#L121-L160) executes a lazy `import sympy` inside `_sympy_equal` *after* arming a `1.0`-second wall-clock timer (`signal.setitimer(signal.ITIMER_REAL, 1.0)`). Under heavy host `CPU` contention (load average `~28.6` observed during review), cold module import or `CPU` scheduling delays can cause false-negative timeouts unless `sympy` is pre-imported. Instrumentation confirmed **0 timeouts** across all `18,190` rows in `exp08a_summary.json`.
  2. **`bf16` log-probability ties on `MMLU` Mathematics:** Because `eval_mmlu.py` computes logits in `bf16`, `32–43` of the `470` `MMLU` items per run exhibit exact top-logit ties across two or more answer letters. Both [~/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/eval_mmlu.py](file:///Users/brandomiranda/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/eval_mmlu.py#L84) and [~/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/analyze_exp08a.py](file:///Users/brandomiranda/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/analyze_exp08a.py#L46) break ties deterministically in alphabetical order (`A < B < C < D`), giving `flag_mismatch = 0`; uniform fractional tie credit (`1 / k`) leaves `lean_124steps` below `nl_2M` in `3/3` seeds (`-1.75 pp` mean), and `MMLU` is secondary to the primary `MATH-500` gate.
  3. **Deterministic `base` comparator variance:** Because `base` is evaluated once under greedy decoding, `lean_124steps - base` tests the `3` `lean_124steps` training seeds against a fixed `base` benchmark score (`0.548000` on `MATH-500`), reflecting training-seed variability rather than paired seed-to-seed noise.
  4. **Missing-answer upper bound (`MATH-500`):** Even granting 100% oracle credit to every `lean_124steps` `MATH-500` item without an extracted answer (`56`, `61`, and `70` unanswered items for seeds `42, 43, 44`), the resulting upper bounds (`0.592, 0.604, 0.618`) remain strictly below `nl_2M` (`0.636, 0.642, 0.642`) in `3/3` seeds.

**TLDR-end:** [lean4ai: independent quality assurance (QA) review of Experiment 08a] Lane verdict **PASS** with zero discrepancies against `exp08a_summary.json`; all three `lean_124steps` seeds recorded `global_step = 124` and `train_tokens = 2000000`, and the preregistered `MATH-500` decision rule confirms **step-confound ruled out** (`lean_124steps - nl_2M = -0.160000`, `3/3` seeds `< 0`, two-sided `p = 0.0002083 < 0.025`; `lean_124steps - base = -0.068000`, `3/3` seeds `< 0`).
