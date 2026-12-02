# Folder 02 — PROTOCOL (LOCKED before computing results) (12-01-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/PROTOCOL.md>

**Date:** 12-01-2026

This file locks the analysis procedure **before** computing any Experiment 02 statistics from `./exp01_runs/feats.csv.gz`. Any discrepancy or post-hoc observation discovered during execution is documented in `results.md`, **not** by editing this file.

## Scope and relationship to Experiment 01 (mandatory disclosure)

1. **Exploratory diagnostic of saved predictions:** Experiment `02_exp01_prediction_diagnostics_start_01Dec2026` is an **exploratory**, CPU-only diagnostic of the per-problem feature table extracted from saved Experiment `01_controlled_informalized_lean_sft_qwen3_start_29Nov2026` generations (`./exp01_runs/feats.csv.gz`, MD5 `c8147fbcddb133129a342a12c7fe6e75`, `10,914` data rows across `6` finished model configurations).
2. **Experiment 01's confirmatory rule is unchanged:** This study does **not** modify, replace, or supersede the locked confirmatory decision rule in [`../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/PREREG.md`](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/PREREG.md) (the two-sided paired $t$-test across seeds `42, 43, 44`, $\text{df} = 2$, Bonferroni $\alpha = 0.025$ per benchmark on `lean_unfiltered` minus `nl_math_control`), which remains `incomplete` until `nl_math_control` seed `44` finishes on Sherlock.
3. **Metric class, model, and harness:** Every accuracy and contrast reported here is a **benchmark score** (not Lean-checked, no differential testing [`no DT`]). All evaluated generations come from base model `Qwen/Qwen3-4B-Base` (either unmodified `base` or Low-Rank Adaptation [`LoRA`, `r = 16`, `lora_alpha = 32`] supervised fine-tuning [`SFT`] adapters trained for 1 epoch on `8,000,000` tokens via `train_sft.py` without `trl` on Stanford Sherlock L40S GPUs under `transformers` 5) evaluated by the single-call greedy harness [`../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py`](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py) (`temperature = 0`, `do_sample = False`, `max_new_tokens = 1024`).
4. **Upstream README vs. run-artifact reconciliation:** [`../README.md`](../README.md) (`Preregistered (11-29-2026, 0 runs)`) and [`../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/README.md`](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/README.md) (`No SFT scores exist yet; only the base eval was attempted`) predate the Sherlock runs recorded on `12-01-2026` in `./exp01_runs/eval_summaries.txt`, `./exp01_runs/sherlock_aggregates.txt`, and `./exp01_runs/feats.csv.gz`. Those run artifacts win over the older README status lines: `1` `base` evaluation (`seed = 0`) and `5` SFT evaluations (`lean_unfiltered` seeds `42, 43, 44`; `nl_math_control` seeds `42, 43`) have completed (`12` benchmark runs, `6 × (500 + 1,319) = 10,914` problem rows), while `nl_math_control` seed `44` remains queued in Slurm. Frozen Experiment 01 files are not edited.

---

## Scientific question (locked)

Why does `lean_unfiltered` (`Qwen/Qwen3-4B-Base` LoRA SFT on `AI4M/leandojo-informalized`) score below unmodified `base` and far below token-matched `nl_math_control` (`AI-MO/NuminaMath-CoT`) on `MATH-500` (`test`, $N = 500$) and `GSM8K` (`test`, $N = 1,319$) under `eval_math.py`? Specifically, to what extent do the per-problem features in `feats.csv.gz` support or rule out four candidate mechanisms:

- **(a) Answer-delimiter omission:** `lean_unfiltered` fails to emit `\boxed{...}` (or `####`), causing `eval_math.py` on `MATH-500` (which extracts only the last `\boxed{...}` span, else `####`) to extract an empty answer (`has_pred_answer == 0`, automatically graded `correct = 0`), whereas `nl_math_control` reliably emits `\boxed{...}`.
- **(b) Generation length truncation or multi-problem run-on:** `lean_unfiltered` generations exhaust `max_new_tokens = 1024` (`n_tok >= 1020`) before reaching a final answer, or continue into a new `Problem:` / `Question:` block (`runon == 1`).
- **(c) Base-model code-block distortion:** unmodified `base` emits ```` ```python ```` and hallucinated ```` ```output ```` blocks (`has_py == 1`, `has_out == 1`) that distort `base` benchmark scores relative to the SFT conditions.
- **(d) Substantive mathematical problem-solving gap (beyond delimiter omission, truncation, and code blocks):** even when answers are extracted (`has_pred_answer == 1`, and on `GSM8K` where trailing numbers are extracted without `\boxed{}`), `lean_unfiltered` produces fewer correct mathematical answers than `nl_math_control` (and `base`).

Operational classification thresholds and directional predictions for **(a)–(d)** are locked in [`PREREG.md`](PREREG.md) prior to running `analyze_exp01_preds.py`.

---

## Terminology and provenance mapping

Following [`skills/scientific-terminology`](https://github.com/brando90/agents-config/blob/main/skills/scientific-terminology/SKILL.md), each concept uses one fixed term across prose, code, tables, and figures:

- **Condition** (CSV column `arm`): one of `base` (evaluation-only `Qwen/Qwen3-4B-Base`), `lean_unfiltered` (LoRA SFT on `AI4M/leandojo-informalized`), or `nl_math_control` (token-matched LoRA SFT on `AI-MO/NuminaMath-CoT`).
- **Benchmark run** (CSV key `(arm, seed, bench)`): one evaluated configuration on one benchmark (`math500` $\to$ `MATH-500`, `gsm8k` $\to$ `GSM8K`).
- **Problem** (CSV column `id`): one held-out test task (`N = 500` on `MATH-500`, `N = 1,319` on `GSM8K`), which is the independent resampling unit across benchmark items.
- **Percentage points (pp):** absolute difference in benchmark accuracy multiplied by $100$ (`1.0 pp = 0.01` accuracy difference); proportions in JSON and primary tables stay on `[0, 1]`.

---

## Locked parameters, statistics, filters, and subtraction directions

### 1. Stored grader verdict (no regrading)

- Use the `correct` column (`0` or `1`) in `feats.csv.gz` **as stored** from `eval_math.py`. Do **not** re-parse answers or build a new grader.
- Cross-check every `(arm, seed, bench)` total (`n_correct = sum(correct)` and `n_total = count`) against `./exp01_runs/eval_summaries.txt` (and all shared feature sums against `./exp01_runs/sherlock_aggregates.txt` when present). Report every mismatch plainly (`0` mismatches expected).
- Verify that `correct == 1` never occurs when `has_pred_answer == 0` (per `eval_math.py` line 260: `graded["correct"] = bool(answer) and answers_equivalent(...)`).

### 2. Automatic seed discovery (single-command rerun readiness)

- Discover available seeds dynamically from `--feats`:
  - `base`: expected seed `[0]`.
  - `lean_unfiltered`: sorted available seeds (currently `[42, 43, 44]`).
  - `nl_math_control`: sorted available seeds (currently `[42, 43]`; automatically becomes `[42, 43, 44]` when seed `44` finishes and `feats.csv.gz` is regenerated).
- No hardcoded cell count prevents rerunning when `nl_math_control` seed `44` lands. Missing seeds among `{42, 43, 44}` are recorded explicitly in the output JSON under `missing_sft_seeds`.

### 3. Per-run (`arm × seed × bench`) statistics

For every available benchmark run `(arm, seed, bench)` with $n$ problems:

1. **Sample size and unconditional accuracy:** `n`, `n_correct`, `accuracy = n_correct / n`.
2. **Unconditional interval type:** two-sided **95% Wilson score confidence interval** with $z = 1.959963984540054$ (identical to `eval_math.wilson_interval`), over the $n$ problems.
3. **Feature and emission shares (count and fraction of $n$):**
   - `boxed_share`: rows with `n_boxed >= 1` (at least one `\boxed` span; also record `multi_boxed_share` for `n_boxed >= 2`).
   - `has_hash_share`: rows with `has_hash == 1` (a `####` line).
   - `has_py_share`: rows with `has_py == 1` (a ```` ```python ```` block).
   - `has_out_share`: rows with `has_out == 1` (a ```` ```output ```` block, hallucinated tool result).
   - `runon_share`: rows with `runon == 1` (a second `Problem:` or `Question:` marker).
   - `no_extracted_answer_share`: rows with `has_pred_answer == 0` (and complement `extracted_answer_share` with `has_pred_answer == 1`).
   - `trunc_proxy_share`: rows with `n_tok >= 1020` (truncation proxy under `max_new_tokens = 1024`), plus the joint decomposition of `has_pred_answer == 0` into `no_answer_trunc_share` (`has_pred_answer == 0` and `n_tok >= 1020`) and `no_answer_early_stop_share` (`has_pred_answer == 0` and `n_tok < 1020`).
4. **What the truncation proxy `n_tok >= 1020` can and cannot show:**
   - *What it can show:* `eval_math.py` generates with `max_new_tokens = 1024`, decodes `new_tokens` with `skip_special_tokens = True`, and `feats.csv.gz` records `n_tok` by tokenizing `pred_raw` with the `Qwen3` tokenizer. Generations terminated by hitting the `1,024`-token cap lose at most a few special/EOS or boundary-merge tokens upon decode/re-encode and therefore satisfy `n_tok >= 1020`. Jointly inspecting `n_tok >= 1020` and `has_pred_answer == 0` bounds how many missing answers were cut off by `max_new_tokens` versus stopping well below `1,020` tokens without `\boxed{}`.
   - *What it cannot show:* (i) A generation that naturally finishes its final token at `1,020–1,024` tokens is counted as truncated (rare false positive); (ii) input-prompt truncation (`max_length = 1024` in `generate_greedy`) is invisible in completion `n_tok`; (iii) on `GSM8K`, `stop_strings = ("\nProblem:", "\nQuestion:")` halts SFT runs at run-on boundaries before `1,020` tokens, so `n_tok < 1020` does not prove absence of run-on termination; (iv) when `n_tok < 1020` and `has_pred_answer == 0`, `n_tok` shows the model stopped before the token limit without `\boxed{}`, but without `pred_raw` it cannot show whether the unboxed prose derived the correct mathematical value.
5. **Length quantiles:** `median` (50th percentile), `p90` (90th percentile), and `max` of both `n_tok` and `len_chars`, computed via `numpy.percentile(..., [50.0, 90.0], method="linear")`.
6. **Conditional accuracy given an extracted answer (`filter: has_pred_answer == 1`):**
   - `n_extracted = sum(has_pred_answer == 1)`, `n_correct_extracted = sum(correct == 1 and has_pred_answer == 1)`, `cond_accuracy = n_correct_extracted / n_extracted` (if `n_extracted > 0`, else `null`), and its two-sided **95% Wilson score interval** over `n_extracted`.
   - *Post-treatment conditioning caveat:* `has_pred_answer == 1` is a post-treatment behavior, so marginal conditional accuracies compare potentially different self-selected problem subsets across conditions. To bound selection effects, we also compute paired contrasts on the jointly-answered problem intersection (`filter: both_extracted`, below).
7. **Code-block conditioning for `base` (`filter: has_py == 1` vs. `has_py == 0`):** accuracy, `extracted_answer_share`, and 95% Wilson intervals within `has_py == 1` and `has_py == 0` slices of `base` (and across all runs with `has_py >= 1`).
8. **`MATH-500` per-subject accuracy:** parse `<subject>` from `id` matching `test/<subject>/<file>.json` (`7` subjects: `algebra`, `counting_and_probability`, `geometry`, `intermediate_algebra`, `number_theory`, `prealgebra`, `precalculus`); report `n`, `n_correct`, `accuracy`, 95% Wilson interval, `extracted_answer_share`, and `cond_accuracy` per subject for each `(arm, seed)` run and seed-pooled per condition.

### 4. Locked filters for problem-level contrasts

1. **`all_problems` (primary unfiltered):** all $N = 500$ `MATH-500` problems or all $N = 1,319$ `GSM8K` problems.
2. **`marginal_extracted` (primary format-conditioned check):** within each problem-clustered bootstrap draw, compare condition $A$'s seed-pooled conditional accuracy on `has_pred_answer == 1` rows against condition $B$'s seed-pooled conditional accuracy on `has_pred_answer == 1` rows:
   $$\hat{\Delta}_{\text{cond}} = \frac{\sum_{i=1}^N \sum_{s \in S_A} \text{correct}_{A,s,i}}{\sum_{i=1}^N \sum_{s \in S_A} \text{has\_pred\_answer}_{A,s,i}} - \frac{\sum_{i=1}^N \sum_{s \in S_B} \text{correct}_{B,s,i}}{\sum_{i=1}^N \sum_{s \in S_B} \text{has\_pred\_answer}_{B,s,i}}.$$
3. **`both_extracted` (paired common-problem sensitivity filter):** restrict to problems $i$ where **every** available seed of condition $A$ and **every** available seed of condition $B$ has `has_pred_answer == 1`, then take the paired problem-level mean difference on that fixed subset $N_{\text{both}}$.
4. **`non_truncated_no_runon` (candidate b sensitivity filter):** restrict to problems $i$ where **every** available seed of condition $A$ and **every** available seed of condition $B$ satisfies `n_tok < 1020` and `runon == 0`.
5. **`base_no_codeblock` (candidate c sensitivity filter, contrasts involving `base`):** restrict to problems $i$ where `base` (`seed = 0`) satisfies `has_py == 0` and `has_out == 0`.

### 5. Problem-level paired contrasts, bootstrap parameters, and subtraction directions

- **Resampling unit:** **benchmark problems** (`id`), $N = 500$ for `MATH-500` and $N = 1,319$ for `GSM8K`, sorted lexicographically by `id` before resampling so row order in `--feats` cannot change bootstrap draws.
- **Seed pooling per problem:** for condition $A$ with available seed set $S_A$, define per-problem mean correctness $\bar{y}_{A,i} = \frac{1}{|S_A|} \sum_{s \in S_A} \text{correct}_{A,s,i}$. Currently $|S_{\text{lean\_unfiltered}}| = 3$ (`42, 43, 44`), $|S_{\text{nl\_math\_control}}| = 2$ (`42, 43`; becomes `3` when seed `44` lands), and $|S_{\text{base}}| = 1$ (`0`).
- **Three locked subtraction directions (in words):**
  1. **`lean_unfiltered` minus `nl_math_control`:** $\Delta_i = \bar{y}_{\text{lean\_unfiltered}, i} - \bar{y}_{\text{nl\_math\_control}, i}$ (positive favors `lean_unfiltered`; negative favors `nl_math_control`).
  2. **`lean_unfiltered` minus `base`:** $\Delta_i = \bar{y}_{\text{lean\_unfiltered}, i} - \bar{y}_{\text{base}, i}$ (positive favors `lean_unfiltered`; negative favors `base`).
  3. **`nl_math_control` minus `base`:** $\Delta_i = \bar{y}_{\text{nl\_math\_control}, i} - \bar{y}_{\text{base}, i}$ (positive favors `nl_math_control`; negative favors `base`).
- **Bootstrap seed and draw count:**
  - Fixed master seed: `BOOTSTRAP_SEED = 20261201`.
  - Number of bootstrap draws: `B = 20,000`.
  - Seeding rule: for each benchmark in `("math500", "gsm8k")`, spawn an independent `numpy.random.Generator` from `numpy.random.SeedSequence([20261201, bench_idx])` (`bench_idx = 0` for `math500`, `1` for `gsm8k`), draw one `(20000, N)` integer index matrix `idx = rng.integers(0, N, size=(20000, N))`, and evaluate all contrasts on that shared problem-cluster resample matrix.
  - **Interval type:** two-sided **95% problem-clustered percentile bootstrap confidence interval**, `[np.percentile(boot_stats, 2.5, method="linear"), np.percentile(boot_stats, 97.5, method="linear")]`. Also record the two-sided bootstrap tail probability $p_{\text{boot}} = \min(1, 2 \min(\Pr(\hat{\Delta}^* \le 0), \Pr(\hat{\Delta}^* \ge 0)))$ as a descriptive problem-sampling check (noting that problem resampling holds the trained adapters fixed and does not estimate across-seed training variance).

### 6. Exact McNemar test per seed pair

For each benchmark and each ordered contrast **`A` minus `B`**:

- **Seed pairs tested:**
  - `lean_unfiltered` minus `nl_math_control`: matched training seeds $(s, s)$ for every $s \in S_{\text{lean\_unfiltered}} \cap S_{\text{nl\_math\_control}}$ (currently `(42, 42)` and `(43, 43)`; automatically adds `(44, 44)` when seed `44` lands).
  - `lean_unfiltered` minus `base`: `(s, 0)` for every $s \in S_{\text{lean\_unfiltered}}$ (`(42, 0)`, `(43, 0)`, `(44, 0)`).
  - `nl_math_control` minus `base`: `(s, 0)` for every $s \in S_{\text{nl\_math\_control}}$ (`(42, 0)`, `(43, 0)`, and `(44, 0)` when available).
- **Discordant counts `(b, c)` (locked orientation matching `A minus B`):**
  - `a`: problems with `correct_A == 1` and `correct_B == 1` (both right).
  - `b`: problems with `correct_A == 1` and `correct_B == 0` (**`A` right, `B` wrong**).
  - `c`: problems with `correct_A == 0` and `correct_B == 1` (**`A` wrong, `B` right**).
  - `d`: problems with `correct_A == 0` and `correct_B == 0` (both wrong).
  - Identity check: $(b - c) / N = \text{accuracy}(A, s_A) - \text{accuracy}(B, s_B)$.
- **Exact two-sided McNemar $p$-value:** let $n_{\text{disc}} = b + c$ and $k = \min(b, c)$. If $n_{\text{disc}} == 0$, $p = 1.0$; else
  $$p_{\text{McNemar}} = \min\!\left(1.0,\; 2 \sum_{j=0}^{k} \binom{n_{\text{disc}}}{j} 2^{-n_{\text{disc}}}\right),$$
  computed using exact Python integer binomial coefficients `math.comb(n_disc, j)` and `math.ldexp`.

### 7. `base`-to-`lean_unfiltered` transition table per problem

For each benchmark (`MATH-500`, `GSM8K`):

1. **Per seed $s \in S_{\text{lean\_unfiltered}}$:** report counts and shares of $N$ for `right_to_right` (`base=1, lean=1`), `right_to_wrong` (`base=1, lean=0`), `wrong_to_right` (`base=0, lean=1`), and `wrong_to_wrong` (`base=0, lean=0`). Further split `right_to_wrong` into `right_to_wrong_no_answer` (`base=1, lean=0, lean_has_pred_answer=0`) and `right_to_wrong_wrong_answer` (`base=1, lean=0, lean_has_pred_answer=1`).
2. **Seed-pooled problem summary:** report mean transition counts/rates across the $|S_{\text{lean\_unfiltered}}|$ seeds, plus the joint distribution of `base` correctness $\in \{0, 1\}$ against the number of `lean_unfiltered` seeds solving the problem $\in \{0, 1, \dots, |S_{\text{lean\_unfiltered}}|\}$.

---

## Scale verification (no further normalization)

Binary columns (`correct`, `has_hash`, `has_py`, `has_out`, `runon`, `has_pred_answer`) take integer values in `{0, 1}` (`n_boxed`, `n_tok`, `len_chars` are non-negative integers). All accuracies, shares, and differences in JSON outputs are unrescaled proportions in `[0, 1]` (or `[-1, 1]` for differences), with no post-hoc rescaling or regrading.

## Verified data schema

Input `./exp01_runs/feats.csv.gz` (gzipped UTF-8 CSV, 1 header line + `10,914` rows currently; `12,733` rows once `nl_math_control` seed `44` lands):

- `arm` (`str`): `base`, `lean_unfiltered`, `nl_math_control`
- `seed` (`int`): `0` for `base`; `42, 43, 44` for SFT conditions
- `bench` (`str`): `math500` (`N = 500`), `gsm8k` (`N = 1,319`)
- `id` (`str`): unique problem identifier within `(arm, seed, bench)` (`test/<subject>/<N>.json` on `math500`; `"0"`..`"1318"` on `gsm8k`)
- `correct` (`int` in `{0, 1}`): stored `eval_math.py` benchmark verdict
- `len_chars` (`int >= 0`): character length of `pred_raw`
- `n_tok` (`int >= 0`): `Qwen3` tokenizer token count of `pred_raw` (`max_new_tokens = 1024`)
- `n_boxed` (`int >= 0`): count of `\boxed` occurrences in `pred_raw`
- `has_hash`, `has_py`, `has_out`, `runon`, `has_pred_answer` (`int` in `{0, 1}`)

## Pre-conditions for run

- Local CPU-only Python 3.10+ with `numpy` (and `matplotlib` when generating the figure; `pytest` for unit tests).
- Zero LLM calls, zero network access, zero GPU usage, zero Lean compilation.
- Unset `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, and `XAI_API_KEY` prior to every CLI execution.

## Estimated wall-clock

Under `5` seconds of single-host CPU wall-clock time for CSV ingestion, per-run statistics, `20,000` vectorized problem-clustered bootstrap draws across both benchmarks, exact McNemar tests, JSON serialization, and matplotlib figure generation.

## Pass/fail / abort rules

- **Abort (`SystemExit` nonzero):** missing required CSV columns; duplicate `id` within any `(arm, seed, bench)` slice; mismatch in problem `id` set across runs of the same benchmark; non-binary value in `{0, 1}` columns; negative value in integer count columns; `correct == 1` with `has_pred_answer == 0`.
- **Report plainly without hiding:** any discrepancy between `feats.csv.gz` per-run `n_correct`/`n_total` and `eval_summaries.txt` (or `sherlock_aggregates.txt`), and any missing SFT seed (`nl_math_control` seed `44` while queued).

## Identity / contact crib (verified)

- Repository: `brando90/lean4ai` (`main` only; no branches, no PRs, no GitHub issues; no git commit/push in this pre-QA workspace).
- Owner: Brando Miranda (`brando9`), co-authors on joint paper: Soonho Kong (AWS) and Zhizhen Qin (AWS). No credentials or withheld 2024 AWS scores appear in any file.
