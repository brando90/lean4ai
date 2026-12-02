# Preregistration: Experiment 01 Prediction Diagnostics (12-01-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/PREREG.md>

**Date:** 12-01-2026

**TLDR:** Locked **before** running `analyze_exp01_preds.py` on `./exp01_runs/feats.csv.gz`. States directional and quantitative predictions for candidate explanations **(a)–(d)** of why `lean_unfiltered` (`Qwen/Qwen3-4B-Base` LoRA SFT on `AI4M/leandojo-informalized`) trails unmodified `base` and token-matched `nl_math_control` (`AI-MO/NuminaMath-CoT`) under `eval_math.py`, together with the locked classification rule deciding which explanation(s) `feats.csv.gz` supports. Exploratory diagnostic only; Experiment 01's confirmatory seed-level paired $t$-test in `../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/PREREG.md` is unchanged. Every accuracy is a **benchmark score** (no Lean check, no differential testing [`no DT`]).

---

## 1. Prior information available before computing Experiment 02

Before writing this file, only the Experiment 01 code (`PREREG.md`, `prepare_data.py`, `train_sft.py`, `eval_math.py`, `analyze.py`, `formatting.py`), `exp01_runs/eval_summaries.txt`, `exp01_runs/sherlock_aggregates.txt`, and the 5-line header/checksum of `exp01_runs/feats.csv.gz` were inspected:

- `prepare_data.py` formats `AI4M/leandojo-informalized` rows as `Theorem: {full_name}` $\to$ prose `informalization` (unless `informal_statement`/`informal_proof` or `problem`/`solution` exist), whereas `AI-MO/NuminaMath-CoT` pairs competition/olympiad math problems with `\boxed{...}` chain-of-thought solutions.
- `eval_math.py` grades `MATH-500` using only `extract_boxed(text)` then `extract_hash_answer(text)` (no trailing-number fallback), whereas on `GSM8K` it clips at `Problem:`/`Question:` and takes `####`, else `\boxed{}`, else `extract_last_number`.
- `sherlock_aggregates.txt` already shows aggregate `boxed` counts on `MATH-500` (`254, 271, 276 / 500` for `lean_unfiltered` vs. `472, 477 / 500` for `nl_math_control` and `314 / 500` for `base`) and aggregate `tok>=1020`, `py`, `out`, and `runon` counts, but does **not** report `has_hash` counts, `n_tok`/`len_chars` quantiles, paired common-extracted contrasts (`both_extracted`), problem-clustered bootstrap intervals, McNemar `(b, c)` discordant counts, `base`-to-`lean_unfiltered` transition matrices, `base` `has_py == 1` vs. `has_py == 0` conditional accuracies, or per-subject `MATH-500` breakdowns.

---

## 2. Locked predictions before running `analyze_exp01_preds.py`

### Candidate (a): Answer-delimiter omission (`\boxed{}` and `####`)

- **P1a (`\boxed{}` vs. `####` shares):** On `MATH-500` ($N = 500$), `lean_unfiltered` omits an extractable answer (`has_pred_answer == 0`) on `44%–50%` of problems per seed versus `< 6%` for `nl_math_control` and `37.2%` (`186/500`) for `base`. We predict `has_hash` (`####`) occurs in `< 2%` of rows across **all** conditions on `MATH-500`, and in `< 5%` of rows for both SFT conditions (`lean_unfiltered` and `nl_math_control`) and `< 10%` for `base` on `GSM8K` ($N = 1,319$) — meaning `> 94%` of `lean_unfiltered` `GSM8K` answers rely on `eval_math.py`'s `extract_last_number` fallback while `> 95%` of `nl_math_control` `GSM8K` answers come from `\boxed{}`.

### Candidate (b): Token-limit truncation (`n_tok >= 1020`) and multi-problem run-on (`runon == 1`)

- **P2a (Low truncation and zero SFT run-ons):** In `lean_unfiltered`, `runon_share` is `0.0%` on both benchmarks, `trunc_proxy_share` (`n_tok >= 1020`) is `< 10%` on `MATH-500` and `< 1%` on `GSM8K`, and `< 20%` of `lean_unfiltered`'s `has_pred_answer == 0` rows on `MATH-500` satisfy `n_tok >= 1020` (at least `80%` stop early with `n_tok < 1020` without emitting `\boxed{}`).
- **P2b (Generation length quantiles):** On `MATH-500`, `lean_unfiltered` has a shorter median `n_tok` (`< 550` tokens) than `nl_math_control`, confirming that `lean_unfiltered` writes short theorem-proof prose rather than running out of `max_new_tokens = 1024` budget. Filtering to `non_truncated_no_runon` problems keeps `lean_unfiltered` minus `nl_math_control` worse than `-0.25` (`-25.0` percentage points [`pp`]) on `MATH-500` and worse than `-0.08` (`-8.0 pp`) on `GSM8K`.

### Candidate (c): `base` Python and hallucinated tool-output blocks (`has_py == 1`, `has_out == 1`)

- **P3a (`base` code-block behavior and direction):** In unmodified `base` on `MATH-500` (`61/500` rows with `has_py == 1`), we predict `base` achieves **lower** unconditional accuracy on `has_py == 1` rows than on `has_py == 0` rows (because hallucinated ```` ```output ```` blocks omit `\boxed{}` or miscompute values). Consequently, restricting to `base_no_codeblock` (`has_py == 0` and `has_out == 0`) will **not** eliminate or reverse the negative `lean_unfiltered` minus `base` difference on either `MATH-500` or `GSM8K` (`lean_unfiltered` minus `base` stays `< -0.04` [`-4.0 pp`] on `MATH-500` and `< -0.015` [`-1.5 pp`] on `GSM8K`).

### Candidate (d) vs. (a): Substantive accuracy gap after conditioning on extracted answers

- **P4a (Format accounts for roughly half of the `MATH-500` gap, but a large substantive/conditional gap remains):**
  - On `MATH-500`, conditioning on `has_pred_answer == 1` (`marginal_extracted`) narrows the seed-pooled `lean_unfiltered` minus `nl_math_control` difference from approximately `-0.358` (`-35.8 pp` unfiltered) to roughly `-0.15` (`-15 pp`), **remaining well beyond the `-0.05` (`-5.0 pp`) format-equivalence bound**, with the 95% problem-clustered bootstrap CI upper bound strictly `< -0.05`.
  - On the fixed problem intersection `both_extracted` (problems where every available seed of both `lean_unfiltered` and `nl_math_control` has `has_pred_answer == 1`), the paired `lean_unfiltered` minus `nl_math_control` difference on `MATH-500` also stays strictly below `-0.05` (predicted in `[-0.22, -0.10]`, 95% bootstrap CI upper bound `< -0.05`).
  - On `GSM8K` (`100%` `has_pred_answer`), `lean_unfiltered` minus `nl_math_control` is approximately `-0.10` (`-10.0 pp`), with 95% bootstrap CI upper bound `< -0.05`.
  - Therefore, our locked rule below is predicted to select **`joint_format_and_substantive` ((a) + (d))**, rejecting `(a)` alone, `(b)`, and `(c)`.

### Additional diagnostic predictions (`base`-to-`lean_unfiltered` transitions and `MATH-500` subjects)

- **P5 (`base`-to-`lean_unfiltered` regressions):** For every seed `42, 43, 44`, `right_to_wrong` exceeds `wrong_to_right` (`p_McNemar < 0.05` on `MATH-500`), and at least `50%` of `right_to_wrong` problems on `MATH-500` have `has_pred_answer == 0` in `lean_unfiltered` (problems `base` solved with `\boxed{}` where `lean_unfiltered` dropped the `\boxed{}` delimiter).
- **P6 (`MATH-500` per-subject breakdown):** Seed-pooled `lean_unfiltered` trails `nl_math_control` in all `7` `MATH-500` subjects unconditionally, and `lean_unfiltered`'s highest `no_extracted_answer_share` occurs in proof/structural subjects (`geometry`, `number_theory`, or `intermediate_algebra`) rather than `prealgebra` or `algebra`.

---

## 3. Measurement contract (expect-then-verify check)

| Metric / Contrast | Code path in `analyze_exp01_preds.py` | Pure-(a) Format World | Pure-(b) Truncation World | Pure-(c) Base-Code World | Pure-(d) Substantive World | Locked Prediction for Exp 01 Data |
|---|---|---|---|---|---|---|
| `lean_unfiltered` `MATH-500` `no_extracted_answer_share` | `summarize_cell` | `> 0.30` | `> 0.30` (with `n_tok >= 1020`) | `< 0.10` | `< 0.10` | `~0.466` (`0.448–0.492`) |
| Share of `lean` `MATH-500` missing answers with `n_tok >= 1020` | `summarize_cell` | `< 0.20` | `>= 0.50` | n/a | n/a | `< 0.20` (early stop without `\boxed{}`) |
| `lean` minus `control` `MATH-500` (`marginal_extracted` & `both_extracted`) | `paired_contrasts` | in `[-0.05, +0.05]` | in `[-0.05, +0.05]` on non-truncated | n/a | `< -0.05` | `< -0.10` (95% CI `< -0.05`) |
| `lean` minus `control` `GSM8K` (`all_problems`, 100% extracted) | `paired_contrasts` | in `[-0.05, +0.05]` | in `[-0.05, +0.05]` on non-truncated | n/a | `< -0.05` | `~ -0.10` (95% CI `< -0.05`) |
| `lean` minus `base` on `base_no_codeblock` (`MATH-500` & `GSM8K`) | `paired_contrasts` | `< 0` (`MATH`), `~0` (`GSM8K`) | `< 0` | `>= -0.01` | `< -0.01` | `< -0.04` (`MATH`), `< -0.015` (`GSM8K`) |

---

## 4. Locked decision rule for candidate explanations (a)–(d)

Evaluated deterministically by `analyze_exp01_preds.py` on the computed JSON summary:

1. **Primary mechanism rule (`lean_unfiltered` vs. `nl_math_control`):**
   Let $\Delta_{\text{M,uncond}}$ be seed-pooled unconditional `lean_unfiltered` minus `nl_math_control` on `MATH-500`, $\Delta_{\text{M,cond}}$ be seed-pooled `marginal_extracted` conditional accuracy difference on `MATH-500`, $\Delta_{\text{M,both}}$ be seed-pooled paired accuracy difference on `both_extracted` `MATH-500` problems, $\Delta_{\text{G}}$ be seed-pooled unconditional `lean_unfiltered` minus `nl_math_control` on `GSM8K`, and $\Delta_{\text{no\_ans}}$ be mean `no_extracted_answer_share(lean_unfiltered)` minus mean `no_extracted_answer_share(nl_math_control)` on `MATH-500`.
   - **`format_explains_gap` ((a) alone):** $|\Delta_{\text{M,cond}}| \le 0.05$ **and** $|\Delta_{\text{M,both}}| \le 0.05$ **and** $|\Delta_{\text{G}}| \le 0.05$.
   - **`joint_format_and_substantive` ((a) + residual (d)/extraction gap):** $\Delta_{\text{no\_ans}} \ge 0.25$ **and** $|\Delta_{\text{M,cond}} - \Delta_{\text{M,uncond}}| \ge 0.10$ (format omission materially widens the unconditional `MATH-500` gap by at least `10.0 pp`) **and** both $\Delta_{\text{M,cond}} < -0.05$ and $\Delta_{\text{M,both}} < -0.05$ (with 95% problem-clustered bootstrap upper bounds $< 0$) **and** $\Delta_{\text{G}} < -0.05$ (with 95% bootstrap upper bound $< 0$).
   - **`substantive_only` ((d) without major (a) omission):** $\Delta_{\text{no\_ans}} < 0.05$ **and** $\Delta_{\text{M,cond}} < -0.05$ **and** $\Delta_{\text{G}} < -0.05$.
   - **`undetermined`:** any other configuration of point estimates and bootstrap intervals.

2. **Truncation / run-on gate (candidate (b)):**
   - **`supported_primary`** if mean `lean_unfiltered` (`n_tok >= 1020` or `runon == 1`) share is $\ge 0.25$ on either benchmark, **or** $\ge 0.50$ of `lean_unfiltered`'s `has_pred_answer == 0` `MATH-500` rows have `n_tok >= 1020`, **or** restricting to `non_truncated_no_runon` brings `lean_unfiltered` minus `nl_math_control` within `[-0.05, +0.05]`.
   - **`ruled_out_as_primary`** otherwise.

3. **`base` code-block gate (candidate (c)):**
   - **`explains_base_lead`** if restricting to `base_no_codeblock` (`has_py == 0` and `has_out == 0` in `base`) brings `lean_unfiltered` minus `base` to $\ge -0.01$ (`-1.0 pp`) on `MATH-500` or `GSM8K`.
   - **`does_not_explain_base_lead`** otherwise.

4. **Identification boundary without `pred_raw` (mandatory caveat):**
   Even when `joint_format_and_substantive` triggers, `feats.csv.gz` alone cannot distinguish (i) genuinely wrong mathematical derivations from (ii) unboxed `MATH-500` prose proofs containing the right final value without `\boxed{}` (plus potential selection bias in which `MATH-500` problems receive `\boxed{}`), or (iii) `GSM8K` prose proofs where `extract_last_number` grabs a trailing lemma/case/step numeral after the true answer. `results.md` will state the exact stratified raw-generation check on Sherlock needed to separate those sub-cases.
