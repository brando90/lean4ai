# Experiment 02 Results: Diagnostics of Saved Experiment 01 Predictions (12-01-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/results.md>

**Date:** 12-01-2026  
**Last updated:** 12-01-2026 20:35 PST (all `6` of `6` SFT runs + `base` complete; rerun with `nl_math_control` seed `44` done, see "Seed 44 update")  
**Status:** DONE (exploratory diagnostic on all `12,733` saved prediction rows; Experiment 01's confirmatory seed-level paired $t$-test is now complete in its own `results.md`: H1 not supported)

## Seed 44 update (12-01-2026 20:35 PST): all `7` cells, `12,733` rows

`nl_math_control` seed `44` finished (Sherlock array `54319415_5`, `CELL_DONE`; `MATH-500` `322/500`, `GSM8K` `1184/1319`). `feats.csv.gz` was regenerated on Sherlock with the same `extract_feats.py` and pulled with a size and checksum check (`./exp01_runs/feats.csv.gz`, MD5 `cebb157a72a52d2d63a9397faea3b4f0`, `12,733` rows). `pytest -q tests/test_analyze.py`: `1 passed`. `analyze_exp01_preds.py` reran with the same command, same bootstrap seed `20261201`, `20,000` draws; both cross-checks show `0` mismatches across `14` benchmark runs. Model `Qwen/Qwen3-4B-Base`, harness `experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py`, **benchmark score**, no Lean check, no DT. The regenerated Experiment 01 `analyze.py` report matches Experiment 01's committed `results.md` exactly (H1 not supported); nothing in Experiment 01 changed.

**Verdict unchanged:** the locked rule still selects **`joint_format_and_substantive`** (candidate (b) ruled out as primary, candidate (c) does not explain the base lead). **One prediction check flips:** `P4a` now **passes** (the `both_extracted` CI upper bound is `-0.0533`, below the `-0.05` bound, narrowly). `P3a` and `P6` still fail, so `2` of `7` blocks fail, not `3`.

| Quantity | 6 cells (`10,914` rows, commit `6d94e18`) | 7 cells (`12,733` rows) |
|---|---|---|
| `MATH-500` `lean_unfiltered` minus `nl_math_control`, all problems ($n = 500$) | `-0.3583` `[-0.4007, -0.3160]` | **`-0.3620`** `[-0.4033, -0.3207]` |
| same, given an extracted answer (`marginal_extracted`) | `-0.1527` `[-0.2023, -0.1039]` | **`-0.1582`** `[-0.2059, -0.1107]` |
| same, `both_extracted` | `-0.1004` `[-0.1613, -0.0400]`, $n = 186$ | **`-0.1129`** `[-0.1728, -0.0533]`, $n = 183$ |
| `GSM8K` `lean_unfiltered` minus `nl_math_control` ($n = 1,319$) | `-0.1018` `[-0.1212, -0.0828]` | **`-0.1069`** `[-0.1261, -0.0882]` |
| `MATH-500` `lean_unfiltered` minus `base`, all / `both_extracted` | `-0.0613` / `+0.0385` | `-0.0613` / `+0.0385` (unchanged, no control data) |
| `GSM8K` `lean_unfiltered` minus `base` | `-0.0245` `[-0.0452, -0.0033]` | `-0.0245` `[-0.0452, -0.0033]` (unchanged) |
| `MATH-500` no-answer share, `lean_unfiltered` / `nl_math_control` / `base` | `0.4660` / `0.0510` / `0.3720` | `0.4660` / `0.0533` / `0.3720` |
| Format effect: gap cut by conditioning on an extracted answer | `20.57 pp` | `20.38 pp` |

Seed `44` per run (`MATH-500`): `nl_math_control` accuracy `0.6440`, no-answer `0.0580`, conditional accuracy `0.6837`; paired against `lean_unfiltered` seed `44` the McNemar counts are `b = 17`, `c = 195` (diff `-0.3560`, exact $p = 1.7 \times 10^{-39}$). `GSM8K` seed `44`: `0.8976` (`1184/1319`), McNemar `b = 42`, `c = 205`.

**Reading:** the third control seed moves every figure by about `0.4 pp` to `1.1 pp` and in the same direction as before, so the Exp 02 conclusions below stand: about `20 pp` of the `-36 pp` `MATH-500` gap is answer-format omission, and a `-11 pp` to `-16 pp` gap against the control remains when answers are extracted. The text in the sections below was written for the `6`-cell run; where it differs, this section and `results/exp01_diagnostics.json` (now `7` cells; the `6`-cell JSON is in git at `6d94e18`) are current. The exploratory caveat is unchanged (conditioning on an extracted answer is not a randomized contrast; no raw generations were read).

## Bottom line

Across the `10,914` saved prediction rows of `01_controlled_informalized_lean_sft_qwen3_start_29Nov2026` (`./exp01_runs/feats.csv.gz`, MD5 `c8147fbcddb133129a342a12c7fe6e75`; model `Qwen/Qwen3-4B-Base`, greedy single-call harness `experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py`, **benchmark score**, no Lean check, no differential testing [`no DT`]), the locked decision rule in [`PREREG.md`](PREREG.md) selects **`joint_format_and_substantive`** (**candidate (a) answer-delimiter omission plus a residual candidate (d) / extraction gap**) while ruling out **candidate (b)** (`max_new_tokens = 1024` truncation and `Problem:`/`Question:` run-ons) and **candidate (c)** (`base` ```` ```python ... ```output ```` code blocks):

1. **Answer-delimiter omission (candidate a) explains more than half of the `MATH-500` deficit against `nl_math_control` and nearly all of the `MATH-500` deficit against `base`:** On `MATH-500` (`test`, $n = 500$), `lean_unfiltered` omits both `\boxed{}` and `####` (`has_pred_answer == 0`) on `0.4660` (`46.60%`) of observations across seeds `42, 43, 44` (`0.4920, 0.4580, 0.4480`) versus `0.0510` (`5.10%`) for `nl_math_control` (`0.0560, 0.0460`) and `0.3720` (`37.20%`) for `base`. Conditioning on an extracted answer (`has_pred_answer == 1`) cuts the seed-pooled `lean_unfiltered` minus `nl_math_control` `MATH-500` gap by `20.57` percentage points (`pp`, where `1.00 pp = 0.01` benchmark accuracy), from **`-0.3583`** (`95%` problem-clustered percentile bootstrap CI `[-0.4007, -0.3160]`, $n = 500$ problems) to **`-0.1527`** (`95%` CI `[-0.2023, -0.1039]`), and to **`-0.1004`** (`95%` CI `[-0.1613, -0.0400]`, $n = 186$ problems) on problems where all available seeds of both conditions extracted an answer (`both_extracted`). Among problems `nl_math_control` solved that `lean_unfiltered` missed, `77.67%` (`160/206`, seed `42`) and `75.86%` (`154/203`, seed `43`) had **no extracted answer** in `lean_unfiltered`.
2. **A `-10 pp` to `-15 pp` gap against `nl_math_control` persists even when answers are extracted (candidate d + prose-extraction boundary):** Both on `MATH-500` given an extracted answer (`-0.1527` marginally; `-0.1004` on `both_extracted`, $n = 186$) and on `GSM8K` (`test`, $n = 1,319$, where `has_pred_answer == 1` is `1.0000` [`100%`] for every run and `lean_unfiltered` minus `nl_math_control` is **`-0.1018`**, `95%` CI `[-0.1212, -0.0828]`), `lean_unfiltered` remains more than `5.00 pp` below `nl_math_control`.
3. **Truncation and run-ons (candidate b) and `base` code blocks (candidate c) are ruled out as primary causes:** `runon` is `0.0000` across all `10` SFT benchmark runs; `82.26%` (`575/699`) of `lean_unfiltered`'s missing `MATH-500` answers stop *before* `1,020` tokens (`median n_tok = 244.5`, shorter than `nl_math_control`'s `284.5`); restricting to non-truncated, non-run-on problems leaves `lean_unfiltered` minus `nl_math_control` at `-0.3935` (`MATH-500`, $n = 413$) and `-0.0999` (`GSM8K`, $n = 1,310$). Removing `base` code-block problems (`base_no_codeblock`) keeps `lean_unfiltered` minus `base` negative at `-0.0471` (`MATH-500`, $n = 439$) and `-0.0246` (`GSM8K`, $n = 1,301$).
4. **Counterevidence preserved:** Relative to unmodified `base` on `MATH-500`, `lean_unfiltered`'s unconditional loss (`-0.0613`, `95%` CI `[-0.1000, -0.0227]`) largely vanishes once conditioned on `has_pred_answer == 1` (`-0.0207`, `95%` CI `[-0.0747, +0.0329]`, $p_{\text{boot}} = 0.4448$) and flips slightly positive (`+0.0385`, `95%` CI `[-0.0210, +0.0984]`, $n = 156$) on `both_extracted` (with `lean_unfiltered` conditional `algebra` accuracy `0.7477` exceeding `base` `0.6889`); on `GSM8K`, `lean_unfiltered` seed `42` versus `base` is not individually significant (`McNemar p = 0.1342`, `-0.0182`). Three preregistered sub-predictions (`P3a`, `P4a`, `P6`) failed on specific sub-clauses and are reported below.

All numbers below come directly from [`results/exp01_diagnostics.json`](results/exp01_diagnostics.json) generated by [`analyze_exp01_preds.py`](analyze_exp01_preds.py) under the locked procedure in [`PROTOCOL.md`](PROTOCOL.md). Stored `correct` verdicts from `eval_math.py` were used as-is without regrading.

![Experiment 02 diagnostic figure](results/fig_exp01_diagnostics.png)

*Figure 1: Diagnostics of saved Experiment 01 predictions (`Qwen/Qwen3-4B-Base`, harness `eval_math.py`, greedy `max_new_tokens = 1024`, benchmark score, no Lean check, no DT). Panel A: `MATH-500` (`test`, $n = 500$) format and `n_tok >= 1020` shares per condition (bars = seed mean, dots = individual seeds). Panel B: `MATH-500` unconditional accuracy vs. accuracy conditional on `has_pred_answer == 1`. Panel C: `GSM8K` (`test`, $n = 1,319$) benchmark accuracy vs. `\boxed{}` and trailing-number fallback shares (`100%` extracted answers). Panel D: Seed-pooled paired contrasts (`20,000` problem-clustered bootstrap draws, seed `20261201`, `95%` percentile CIs) against the preregistered `[-0.05, +0.05]` (`±5 pp`) band. **Takeaway:** `\boxed{}` omission drives roughly `-20.6 pp` of `lean_unfiltered`'s `-35.8 pp` `MATH-500` deficit vs. `nl_math_control`, while a `-10 pp` to `-15 pp` gap persists even where answers are extracted.*

---

## 1. Provenance & Cross-Check Against `eval_summaries.txt` and `sherlock_aggregates.txt`

- **Cross-check verdict:** **`0` mismatches** across all `12` finished benchmark runs (`6` model configurations × `2` benchmarks = `10,914` rows) between `feats.csv.gz` (`MD5 c8147fbcddb133129a342a12c7fe6e75`, `SHA-256 ea42995f0c47f498fecfa35fd643cde3227d619e9967cda4fb5ed58f1d313ad5`) and `./exp01_runs/eval_summaries.txt`, and **`0` mismatches** across all `8` count columns of `./exp01_runs/sherlock_aggregates.txt`.
- **Missing configuration:** `nl_math_control` seed `44` is explicitly listed as `not finished (queued)` in `eval_summaries.txt` and absent from `feats.csv.gz`.
- **README-vs.-artifact discrepancy note:** [`../README.md`](../README.md) (`0 runs`) and [`../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/README.md`](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/README.md) (`No SFT scores exist yet`) predate the `12-01-2026` Sherlock artifacts in `./exp01_runs/`; the run artifacts govern here while Experiment 01's folder stays untouched.

---

## 2. Per-Run Benchmark Scores, Format Shares, Length Quantiles, and Conditional Accuracy

**Common metadata for every row in Tables 1a–1b:**
- **Model:** `Qwen/Qwen3-4B-Base` (`base`: unmodified weights; `lean_unfiltered` and `nl_math_control`: LoRA `r=16, lora_alpha=32, lora_dropout=0.05` 1-epoch `8M`-token SFT via `train_sft.py`).
- **Harness:** `experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/eval_math.py` (single-call greedy decoding, `temperature=0`, `do_sample=False`, `max_new_tokens=1024`).
- **Metric class & grader:** **Benchmark score** (no Lean check, no DT); stored `correct` verdict from `eval_math.py` used as-is.
- **Interval type & resampling/sample unit:** Two-sided **95% Wilson score interval** (`z = 1.959964`) over benchmark **problems** (`n` shown per column; for conditional accuracy, `n = n_extracted`).
- **Metric directions:** `Accuracy` and `Cond. Acc.` (`higher is better`); `No-Ans Share` and `tok>=1020 Share` (`lower is better` for completeness); format shares (`\boxed{}`, `####`, ```` ```python ````, ```` ```output ````, `runon`) are descriptive emission rates in `[0, 1]`.

### Table 1a: `HuggingFaceH4/MATH-500` (`test` split, $n = 500$ problems per run)

| Condition (`arm`) | Seed | `n` | Accuracy (`n_correct/n`, higher better) | 95% Wilson CI (unit: problems) | `\boxed{}` Share | `####` Share | ```` ```python ```` Share | ```` ```output ```` Share | `runon` Share | No-Ans Share (`has_pred_answer=0`) | `n_tok >= 1020` Share (of No-Ans) | `n_tok` Med / P90 / Max | `len_chars` Med / P90 / Max | Cond. Acc. (`has_pred_answer=1`, higher better) | Cond. 95% Wilson CI (`n_ext`) |
|---|---:|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `base` | `0` | `500` | `168/500 (0.3360)` | `[0.2960, 0.3785]` | `0.6280` (`314`) | `0.0000` (`0`) | `0.1220` (`61`) | `0.1180` (`59`) | `0.0120` (`6`) | `0.3720` (`186`) | `0.1160` (`58`; `0.3011` of no-ans) | `241.0 / 1024.0 / 1024` | `664.0 / 2122.3 / 4286` | `168/314 (0.5350)` | `[0.4798, 0.5894]` |
| `lean_unfiltered` | `42` | `500` | `133/500 (0.2660)` | `[0.2292, 0.3064]` | `0.5080` (`254`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.4920` (`246`) | `0.0800` (`40`; `0.1626` of no-ans) | `246.0 / 715.6 / 1024` | `700.5 / 1625.1 / 3617` | `133/254 (0.5236)` | `[0.4623, 0.5842]` |
| `lean_unfiltered` | `43` | `500` | `135/500 (0.2700)` | `[0.2329, 0.3106]` | `0.5420` (`271`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.4580` (`229`) | `0.0860` (`43`; `0.1878` of no-ans) | `252.5 / 789.3 / 1024` | `705.0 / 1692.7 / 3807` | `135/271 (0.4982)` | `[0.4391, 0.5573]` |
| `lean_unfiltered` | `44` | `500` | `144/500 (0.2880)` | `[0.2500, 0.3292]` | `0.5520` (`276`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.4480` (`224`) | `0.0820` (`41`; `0.1830` of no-ans) | `232.5 / 636.5 / 1024` | `668.0 / 1516.0 / 3709` | `144/276 (0.5217)` | `[0.4629, 0.5800]` |
| `nl_math_control` | `42` | `500` | `320/500 (0.6400)` | `[0.5970, 0.6809]` | `0.9440` (`472`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0560` (`28`) | `0.0500` (`25`; `0.8571` of no-ans) | `284.5 / 646.0 / 1024` | `726.5 / 1626.1 / 3534` | `320/472 (0.6780)` | `[0.6345, 0.7185]` |
| `nl_math_control` | `43` | `500` | `313/500 (0.6260)` | `[0.5828, 0.6673]` | `0.9540` (`477`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0460` (`23`) | `0.0360` (`18`; `0.7826` of no-ans) | `284.0 / 641.4 / 1024` | `728.0 / 1525.2 / 3259` | `313/477 (0.6562)` | `[0.6125, 0.6974]` |
| `nl_math_control` | `44` | `500` | `missing (queued)` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` |

### Table 1b: `openai/gsm8k` (`main`, `test` split, $n = 1,319$ problems per run)

| Condition (`arm`) | Seed | `n` | Accuracy (`n_correct/n`, higher better) | 95% Wilson CI (unit: problems) | `\boxed{}` Share | `####` Share | ```` ```python ```` Share | ```` ```output ```` Share | `runon` Share | No-Ans Share (`has_pred_answer=0`) | `n_tok >= 1020` Share | `n_tok` Med / P90 / Max | `len_chars` Med / P90 / Max | Cond. Acc. (`has_pred_answer=1`, `n=1,319`) | Trailing-Number Fallback Share |
|---|---:|---:|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `base` | `0` | `1319` | `1062/1319 (0.8052)` | `[0.7829, 0.8256]` | `0.0425` (`56`) | `0.0015` (`2`) | `0.0136` (`18`) | `0.0114` (`15`) | `0.0129` (`17`) | `0.0000` (`0`) | `0.0136` (`18`) | `149.0 / 284.2 / 1024` | `468.0 / 940.0 / 4656` | `1062/1319 (0.8052)` | `0.9560` (`1261`) |
| `lean_unfiltered` | `42` | `1319` | `1038/1319 (0.7870)` | `[0.7640, 0.8082]` | `0.0008` (`1`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0030` (`4`) | `171.0 / 266.2 / 1024` | `569.0 / 894.0 / 2833` | `1038/1319 (0.7870)` | `0.9992` (`1318`) |
| `lean_unfiltered` | `43` | `1319` | `1030/1319 (0.7809)` | `[0.7578, 0.8024]` | `0.0008` (`1`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0023` (`3`) | `175.0 / 270.2 / 1024` | `580.0 / 913.2 / 2643` | `1030/1319 (0.7809)` | `0.9992` (`1318`) |
| `lean_unfiltered` | `44` | `1319` | `1021/1319 (0.7741)` | `[0.7507, 0.7958]` | `0.0015` (`2`) | `0.0000` (`0`) | `0.0015` (`2`) | `0.0015` (`2`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0038` (`5`) | `173.0 / 268.4 / 1024` | `573.0 / 902.2 / 4356` | `1021/1319 (0.7741)` | `0.9985` (`1317`) |
| `nl_math_control` | `42` | `1319` | `1160/1319 (0.8795)` | `[0.8608, 0.8959]` | `0.9719` (`1282`) | `0.0008` (`1`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0015` (`2`) | `191.0 / 303.0 / 1024` | `630.0 / 995.2 / 4375` | `1160/1319 (0.8795)` | `0.0281` (`37`) |
| `nl_math_control` | `43` | `1319` | `1168/1319 (0.8855)` | `[0.8672, 0.9016]` | `0.9560` (`1261`) | `0.0015` (`2`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0000` (`0`) | `0.0015` (`2`) | `191.0 / 301.0 / 1024` | `630.0 / 1006.2 / 3748` | `1168/1319 (0.8855)` | `0.0440` (`58`) |
| `nl_math_control` | `44` | `1319` | `missing (queued)` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` | `unavailable` |

---

## 3. Problem-Level Seed-Pooled Contrasts and Exact McNemar Per-Seed-Pair Tests

**Common settings for Tables 2a–2b:** Model `Qwen/Qwen3-4B-Base`, harness `eval_math.py`, **benchmark score** (no Lean check, no DT). Resampling unit = **problems** ($N = 500$ on `MATH-500 test`, $N = 1,319$ on `GSM8K test`), `20,000` problem-clustered bootstrap draws (`BOOTSTRAP_SEED = 20261201`), **95% percentile bootstrap confidence interval**. Per-problem correctness is averaged over available seeds (`lean_unfiltered`: `[42, 43, 44]`; `nl_math_control`: `[42, 43]`; `base`: `[0]`). Positive values mean the first-named condition (`A`) scores higher than the second-named condition (`B`).

### Table 2a: Seed-Pooled Problem-Level Contrasts Across Pre-Specified Filters

| Benchmark (`split`) | Subtraction Direction (`A minus B`) | Filter | `n` (problems) | Mean `A` | Mean `B` | Difference (`A minus B`) | 95% Problem-Bootstrap CI | Two-Sided $p_{\text{boot}}$ |
|---|---|---|---:|---:|---:|---:|---|---:|
| `MATH-500` (`test`) | `lean_unfiltered minus nl_math_control` | `all_problems` | `500` | `0.2747` | `0.6330` | `-0.3583` | `[-0.4007, -0.3160]` | `<0.0001` (`0.0`) |
| `MATH-500` (`test`) | `lean_unfiltered minus nl_math_control` | `marginal_extracted` (`has_pred_answer=1`) | `500` (`801` vs `949` obs) | `0.5144` | `0.6670` | `-0.1527` | `[-0.2023, -0.1039]` | `<0.0001` (`0.0`) |
| `MATH-500` (`test`) | `lean_unfiltered minus nl_math_control` | `both_extracted` (all seeds answered) | `186` | `0.5717` | `0.6720` | `-0.1004` | `[-0.1613, -0.0400]` | `0.0019` |
| `MATH-500` (`test`) | `lean_unfiltered minus nl_math_control` | `non_truncated_no_runon` (`n_tok<1020, runon=0`) | `413` | `0.3220` | `0.7155` | `-0.3935` | `[-0.4411, -0.3447]` | `<0.0001` (`0.0`) |
| `MATH-500` (`test`) | `lean_unfiltered minus base` | `all_problems` | `500` | `0.2747` | `0.3360` | `-0.0613` | `[-0.1000, -0.0227]` | `0.0012` |
| `MATH-500` (`test`) | `lean_unfiltered minus base` | `marginal_extracted` (`has_pred_answer=1`) | `500` (`801` vs `314` obs) | `0.5144` | `0.5350` | `-0.0207` | `[-0.0747, +0.0329]` | `0.4448` |
| `MATH-500` (`test`) | `lean_unfiltered minus base` | `both_extracted` (all seeds answered) | `156` | `0.5897` | `0.5513` | `+0.0385` | `[-0.0210, +0.0984]` | `0.2210` |
| `MATH-500` (`test`) | `lean_unfiltered minus base` | `base_no_codeblock` (`base py=0, out=0`) | `439` | `0.2878` | `0.3349` | `-0.0471` | `[-0.0881, -0.0061]` | `0.0247` |
| `MATH-500` (`test`) | `nl_math_control minus base` | `all_problems` | `500` | `0.6330` | `0.3360` | `+0.2970` | `[+0.2520, +0.3420]` | `<0.0001` (`0.0`) |
| `MATH-500` (`test`) | `nl_math_control minus base` | `marginal_extracted` (`has_pred_answer=1`) | `500` (`949` vs `314` obs) | `0.6670` | `0.5350` | `+0.1320` | `[+0.0803, +0.1847]` | `<0.0001` (`0.0`) |
| `MATH-500` (`test`) | `nl_math_control minus base` | `both_extracted` (all seeds answered) | `296` | `0.6672` | `0.5541` | `+0.1132` | `[+0.0620, +0.1650]` | `<0.0001` (`0.0`) |
| `GSM8K` (`test`) | `lean_unfiltered minus nl_math_control` | `all_problems` (`= marginal_extracted = both_extracted`) | `1319` | `0.7806` | `0.8825` | `-0.1018` | `[-0.1212, -0.0828]` | `<0.0001` (`0.0`) |
| `GSM8K` (`test`) | `lean_unfiltered minus nl_math_control` | `non_truncated_no_runon` (`n_tok<1020, runon=0`) | `1310` | `0.7860` | `0.8859` | `-0.0999` | `[-0.1191, -0.0807]` | `<0.0001` (`0.0`) |
| `GSM8K` (`test`) | `lean_unfiltered minus base` | `all_problems` (`= marginal_extracted = both_extracted`) | `1319` | `0.7806` | `0.8052` | `-0.0245` | `[-0.0452, -0.0033]` | `0.0231` |
| `GSM8K` (`test`) | `lean_unfiltered minus base` | `base_no_codeblock` (`base py=0, out=0`) | `1301` | `0.7817` | `0.8063` | `-0.0246` | `[-0.0452, -0.0033]` | `0.0224` |
| `GSM8K` (`test`) | `nl_math_control minus base` | `all_problems` (`= marginal_extracted = both_extracted`) | `1319` | `0.8825` | `0.8052` | `+0.0773` | `[+0.0565, +0.0989]` | `<0.0001` (`0.0`) |

### Table 2b: Exact Two-Sided McNemar Tests Per Seed Pair (`b` = `A` right & `B` wrong; `c` = `A` wrong & `B` right)

| Benchmark (`split`, `n`) | Ordered Seed Pair (`A minus B`) | Both Right (`a`) | `b` (`A=1, B=0`) | `c` (`A=0, B=1`) | Both Wrong (`d`) | `(b - c) / n` | Exact Two-Sided McNemar $p$ |
|---|---|---:|---:|---:|---:|---:|---:|
| `MATH-500` (`test`, `500`) | `lean_unfiltered (42) minus nl_math_control (42)` | `114` | `19` | `206` | `161` | `-0.3740` | `7.5460e-41` |
| `MATH-500` (`test`, `500`) | `lean_unfiltered (43) minus nl_math_control (43)` | `110` | `25` | `203` | `162` | `-0.3560` | `7.7132e-36` |
| `MATH-500` (`test`, `500`) | `lean_unfiltered (42) minus base (0)` | `89` | `44` | `79` | `288` | `-0.0700` | `2.0450e-03` |
| `MATH-500` (`test`, `500`) | `lean_unfiltered (43) minus base (0)` | `88` | `47` | `80` | `285` | `-0.0660` | `4.3308e-03` |
| `MATH-500` (`test`, `500`) | `lean_unfiltered (44) minus base (0)` | `96` | `48` | `72` | `284` | `-0.0480` | `3.5324e-02` |
| `MATH-500` (`test`, `500`) | `nl_math_control (42) minus base (0)` | `147` | `173` | `21` | `159` | `+0.3040` | `6.3757e-31` |
| `MATH-500` (`test`, `500`) | `nl_math_control (43) minus base (0)` | `145` | `168` | `23` | `164` | `+0.2900` | `2.0859e-28` |
| `GSM8K` (`test`, `1319`) | `lean_unfiltered (42) minus nl_math_control (42)` | `991` | `47` | `169` | `112` | `-0.0925` | `2.3731e-17` |
| `GSM8K` (`test`, `1319`) | `lean_unfiltered (43) minus nl_math_control (43)` | `985` | `45` | `183` | `106` | `-0.1046` | `6.2232e-21` |
| `GSM8K` (`test`, `1319`) | `lean_unfiltered (42) minus base (0)` | `932` | `106` | `130` | `151` | `-0.0182` | `1.3418e-01` |
| `GSM8K` (`test`, `1319`) | `lean_unfiltered (43) minus base (0)` | `932` | `98` | `130` | `159` | `-0.0243` | `3.9835e-02` |
| `GSM8K` (`test`, `1319`) | `lean_unfiltered (44) minus base (0)` | `926` | `95` | `136` | `162` | `-0.0311` | `8.3521e-03` |
| `GSM8K` (`test`, `1319`) | `nl_math_control (42) minus base (0)` | `996` | `164` | `66` | `93` | `+0.0743` | `8.3025e-11` |
| `GSM8K` (`test`, `1319`) | `nl_math_control (43) minus base (0)` | `1006` | `162` | `56` | `95` | `+0.0804` | `3.8969e-13` |

---

## 4. `base`-to-`lean_unfiltered` Problem-Level Transition Table

| Benchmark (`split`, `n`) | `lean_unfiltered` Seed | `right_to_right` (`1 -> 1`) | `right_to_wrong` (`1 -> 0`, Total) | `right_to_wrong` with No Extracted Answer (`lean has_pred_answer=0`) | `right_to_wrong` with Wrong Extracted Answer (`lean has_pred_answer=1`) | `wrong_to_right` (`0 -> 1`) | `wrong_to_wrong` (`0 -> 0`) | Net (`wrong_to_right - right_to_wrong`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `MATH-500` (`test`, `500`) | `42` | `89` (`0.1780`) | `79` (`0.1580`) | `62` (`78.48%` of `R->W`) | `17` (`21.52%` of `R->W`) | `44` (`0.0880`) | `288` (`0.5760`) | `-35` (`-0.0700`) |
| `MATH-500` (`test`, `500`) | `43` | `88` (`0.1760`) | `80` (`0.1600`) | `60` (`75.00%` of `R->W`) | `20` (`25.00%` of `R->W`) | `47` (`0.0940`) | `285` (`0.5700`) | `-33` (`-0.0660`) |
| `MATH-500` (`test`, `500`) | `44` | `96` (`0.1920`) | `72` (`0.1440`) | `52` (`72.22%` of `R->W`) | `20` (`27.78%` of `R->W`) | `48` (`0.0960`) | `284` (`0.5680`) | `-24` (`-0.0480`) |
| `MATH-500` (`test`, `500`) | **Mean (42–44)** | **`91.0` (`0.1820`)** | **`77.0` (`0.1540`)** | **`58.0` (`75.32%` of `R->W`)** | **`19.0` (`24.68%` of `R->W`)** | **`46.3` (`0.0927`)** | **`285.7` (`0.5713`)** | **`-30.7` (`-0.0613`)** |
| `GSM8K` (`test`, `1319`) | `42` | `932` (`0.7066`) | `130` (`0.0986`) | `0` (`0.00%`) | `130` (`100.0%`) | `106` (`0.0804`) | `151` (`0.1145`) | `-24` (`-0.0182`) |
| `GSM8K` (`test`, `1319`) | `43` | `932` (`0.7066`) | `130` (`0.0986`) | `0` (`0.00%`) | `130` (`100.0%`) | `98` (`0.0743`) | `159` (`0.1205`) | `-32` (`-0.0243`) |
| `GSM8K` (`test`, `1319`) | `44` | `926` (`0.7020`) | `136` (`0.1031`) | `0` (`0.00%`) | `136` (`100.0%`) | `95` (`0.0720`) | `162` (`0.1228`) | `-41` (`-0.0311`) |
| `GSM8K` (`test`, `1319`) | **Mean (42–44)** | **`930.0` (`0.7051`)** | **`132.0` (`0.1001`)** | **`0.0` (`0.00%`)** | **`132.0` (`100.0%`)** | **`99.7` (`0.0756`)** | **`157.3` (`0.1193`)** | **`-32.3` (`-0.0245`)** |

Across seeds `42–44`, on `MATH-500` (`base == 1`: `168` problems; `base == 0`: `332` problems), `lean_unfiltered` solves `0/3, 1/3, 2/3, 3/3` seeds on `53, 26, 20, 69` of the `168` `base`-correct problems and `254, 37, 21, 20` of the `332` `base`-wrong problems. On `GSM8K` (`base == 1`: `1,062`; `base == 0`: `257`), the corresponding counts are `84, 51, 42, 885` (`base`-correct) and `135, 21, 25, 76` (`base`-wrong).

---

## 5. `MATH-500` (`test`, $n = 500$) Per-Subject Accuracy and Answer-Omission Breakdown

Parsed from `test/<subject>/<N>.json` (`Qwen/Qwen3-4B-Base`, `eval_math.py`, benchmark score, no DT; per-run 95% Wilson CIs are stored in [`results/exp01_diagnostics.json`](results/exp01_diagnostics.json)):

| Subject (`MATH-500 test`) | `n` | `base` Acc. (`Cond. Acc.`, `No-Ans`) | `lean` s42 Acc. | `lean` s43 Acc. | `lean` s44 Acc. | `lean` Pooled Acc. (`Cond. Acc.`, `No-Ans`) | `ctrl` s42 Acc. | `ctrl` s43 Acc. | `ctrl` Pooled Acc. (`Cond. Acc.`, `No-Ans`) |
|---|---:|---|---:|---:|---:|---|---:|---:|---|
| `algebra` | `124` | `0.5000` (`0.6889`, `0.2742`) | `0.4274` | `0.4194` | `0.4435` | `0.4301` (`0.7477`, `0.4247`) | `0.8468` | `0.8306` | `0.8387` (`0.8703`, `0.0363`) |
| `counting_and_probability` | `38` | `0.1053` (`0.2857`, `0.6316`) | `0.1579` | `0.1316` | `0.1579` | `0.1491` (`0.4722`, `0.6842`) | `0.6316` | `0.6053` | `0.6184` (`0.6528`, `0.0526`) |
| `geometry` | `41` | `0.2195` (`0.3462`, `0.3659`) | `0.2927` | `0.2927` | `0.2683` | `0.2846` (`0.4795`, `0.4065`) | `0.5122` | `0.5122` | `0.5122` (`0.5122`, `0.0000`) |
| `intermediate_algebra` | `97` | `0.2165` (`0.3281`, `0.3402`) | `0.1856` | `0.1753` | `0.2268` | `0.1959` (`0.3098`, `0.3677`) | `0.3711` | `0.4124` | `0.3918` (`0.4497`, `0.1289`) |
| `number_theory` | `62` | `0.4194` (`0.6842`, `0.3871`) | `0.2097` | `0.3065` | `0.3226` | `0.2796` (`0.5361`, `0.4785`) | `0.7419` | `0.7258` | `0.7339` (`0.7647`, `0.0403`) |
| `prealgebra` | `82` | `0.3659` (`0.6818`, `0.4634`) | `0.2317` | `0.2195` | `0.2073` | `0.2195` (`0.5870`, `0.6260`) | `0.7439` | `0.7195` | `0.7317` (`0.7317`, `0.0000`) |
| `precalculus` | `56` | `0.2857` (`0.4211`, `0.3214`) | `0.2143` | `0.2143` | `0.2321` | `0.2202` (`0.3524`, `0.3750`) | `0.4821` | `0.3929` | `0.4375` (`0.4712`, `0.0714`) |

*(Note: in `counting_and_probability` [$n=38$] and `geometry` [$n=41$], `lean_unfiltered` actually exceeds unmodified `base` unconditionally [`0.1491` vs. `0.1053`; `0.2846` vs. `0.2195`], while losing heavily to `base` in `prealgebra` [`-0.1463`] and `number_theory` [`-0.1398`] where `\boxed{}` omission jumped to `0.6260` and `0.4785`.)*

---

## 6. Evaluation of Preregistered Predictions (`PREREG.md`) — Including Failed Predictions

Out of `7` preregistered prediction blocks in [`PREREG.md`](PREREG.md), **`4` passed completely (`P1a`, `P2a`, `P2b`, `P5`)** and **`3` failed on a specific quantitative sub-clause (`P3a`, `P4a`, `P6`)**:

- **`P1a` (PASSED):** `lean_unfiltered` `MATH-500` `no_extracted_answer_share` landed in `[0.4480, 0.4920]` (predicted `[0.44, 0.50]`), `nl_math_control` in `[0.0460, 0.0560]` (`< 0.06`), `has_hash` was `0.0000` across all `MATH-500` runs (`< 0.02`) and `<= 0.0015` across `GSM8K` runs (`< 0.05` SFT, `< 0.10` `base`), and `99.85%–99.92%` of `lean_unfiltered` `GSM8K` answers came from `extract_last_number` (`> 94%`) vs. `95.60%–97.19%` `\boxed{}` in `nl_math_control` (`> 95%`).
- **`P2a` & `P2b` (PASSED):** `lean_unfiltered` had `0.0000` `runon`, `< 0.09` `MATH-500` truncation (`0.0800–0.0860`), `< 0.004` `GSM8K` truncation (`0.0023–0.0038`), `< 0.20` share of missing `MATH-500` answers at `n_tok >= 1020` (`0.1626–0.1878`), shorter median `MATH-500` `n_tok` (`244.5` vs. `284.5`, `< 550`), and large gaps on `non_truncated_no_runon` (`-0.3935` `MATH-500`, `-0.0999` `GSM8K`).
- **`P3a` (FAILED on sub-clause 1; PASSED on sub-clause 2):** We predicted `base` would score *lower* unconditionally on `MATH-500` when `has_py == 1` (`n = 61`) than when `has_py == 0` (`n = 439`). **Failed:** `base` scored slightly *higher* unconditionally on `has_py == 1` (`21/61 = 0.3443`, Wilson95 `[0.2375, 0.4695]`) than on `has_py == 0` (`147/439 = 0.3349`, `[0.2923, 0.3803]`), because `has_py == 1` rows emitted `\boxed{}` far more often (`49/61 = 0.8033` vs. `265/439 = 0.6036`), offsetting their lower conditional accuracy (`21/49 = 0.4286` vs. `147/265 = 0.5547`). Sub-clause 2 passed: removing `base` code-block items still left `lean_unfiltered` minus `base` at `-0.0471` (`MATH-500`) and `-0.0246` (`GSM8K`).
- **`P4a` (FAILED on `both_extracted` CI upper-bound threshold; PASSED on primary decision rule and all point estimates):** The locked decision rule selected `joint_format_and_substantive`, `marginal_extracted` `MATH-500` CI was `[-0.2023, -0.1039]` (`< -0.05`), `GSM8K` CI was `[-0.1212, -0.0828]` (`< -0.05`), and `both_extracted` ($n = 186$) point estimate was `-0.1004` (inside predicted `[-0.22, -0.10]`). **Failed:** the `both_extracted` 95% bootstrap CI upper bound was **`-0.0400`**, which is strictly `< 0` (`p_boot = 0.0019`) but missed `P4a`'s stricter secondary prediction that the upper bound would also lie `< -0.05`.
- **`P5` (PASSED):** In all three seeds, `right_to_wrong > wrong_to_right` on both benchmarks (`McNemar p <= 0.0353` on `MATH-500`), with `72.22%–78.48%` (`>= 50%`) of `MATH-500` `right_to_wrong` losses having `has_pred_answer == 0`.
- **`P6` (FAILED on top-omission subject; PASSED on `7/7` subject ordering):** `lean_unfiltered` trailed `nl_math_control` unconditionally in all `7/7` `MATH-500` subjects, as predicted. **Failed:** `lean_unfiltered`'s highest `no_extracted_answer_share` occurred in **`counting_and_probability` (`0.6842`, $n = 38$)** and **`prealgebra` (`0.6260`, $n = 82$)** rather than `{geometry, number_theory, intermediate_algebra}` (`0.4065, 0.4785, 0.3677`), matching word-problem subjects where `base` also omitted `\boxed{}` most often (`0.6316` and `0.4634`).

---

## 7. What `feats.csv.gz` Can vs. Cannot Separate Among (a)–(d), and Exact Sherlock Check Needed

### What `feats.csv.gz` separates cleanly
- **Eliminates (b) length-cap truncation and multi-problem run-ons** as primary causes of `lean_unfiltered`'s low scores (`0%` SFT run-ons; `82.26%` of `lean_unfiltered`'s unextracted `MATH-500` outputs stop before `1,020` tokens; non-truncated contrasts remain `-0.3935` and `-0.0999`).
- **Eliminates (c) `base` Python/tool-output blocks** as the explanation for `lean_unfiltered < base` (`base_no_codeblock` preserves `-0.0471` on `MATH-500` and `-0.0246` on `GSM8K`).
- **Isolates a large (a) `\boxed{}` omission penalty (`~20.6 pp` on `MATH-500`) alongside a persistent `-10 pp` to `-15 pp` gap even where answers are extracted.**

### What `feats.csv.gz` cannot separate without `pred_raw` on Sherlock
1. **Unboxed `MATH-500` prose content (`575/699` non-truncated `has_pred_answer == 0` observations in `lean_unfiltered`):** Feature counts cannot tell whether these short (`median ~245 tokens`) unboxed completions (i) compute the right mathematical value in plain English (`"... so the answer is 14/3."`) without `\boxed{}`, (ii) compute a wrong value, or (iii) imitate `AI4M/leandojo-informalized` theorem-proof prose (`"Theorem: ... Proof. By induction ... Q.E.D."`) without ever solving for a value.
2. **Endogenous selection in `has_pred_answer == 1` on `MATH-500`:** Because `lean_unfiltered` emits `\boxed{}` on `53.40%` of items vs. `94.90%` for `nl_math_control`, even `both_extracted` ($n = 186$) only observes items where `lean_unfiltered` retained `base`'s `\boxed{}` habit.
3. **Trailing-number mis-extraction on `GSM8K` (`99.90%` `extract_last_number` in `lean_unfiltered` vs. `96.40%` `\boxed{}` in `nl_math_control`):** On `GSM8K`, `has_pred_answer == 1` does **not** guarantee `eval_math.py` extracted the model's intended final answer: any trailing step, case, or equation numeral after the true answer (e.g., `"Thus she has 45 dollars, completing Case 1."`) yields `pred_answer = "1"` and `correct = 0`.

### Exact raw-generation check on Sherlock to settle the remaining split (`0` GPU, ~15 min CPU)
On Sherlock (`$SCRATCH/lean4ai_exp01/runs/`), run one read-only Python inspection script over `preds_math500.jsonl` and `preds_gsm8k.jsonl` (seed `42`):
1. **`MATH-500` unboxed audit (`n = 30` stratified rows):** Sample `30` problems from the `120+` non-truncated (`n_tok < 1020`) rows where `nl_math_control` seed `42` scored `correct == 1` and `lean_unfiltered` seed `42` had `has_pred_answer == 0`. Record the exact share in three buckets: *(A) gold value stated at end of prose without `\boxed{}`*, *(B) wrong value computed*, *(C) qualitative theorem/proof prose with no computed value*.
2. **`GSM8K` trailing-number audit (`n = 30` discordant rows):** Sample `30` problems from the `c = 169` rows where `nl_math_control` seed `42` scored `correct == 1` and `lean_unfiltered` seed `42` scored `correct == 0`. Check `pred_raw` (and whether `gold` appears in the final two sentences before a trailing step/case number) to separate parser mis-extraction from genuine arithmetic error.

**TLDR-end:** [lean4ai: exp02_prediction_diagnostics] Across `10,914` saved Experiment 01 predictions (`Qwen/Qwen3-4B-Base`, `eval_math.py`, benchmark score, no DT; `0` summary mismatches), missing `\boxed{}` delimiters (`46.6%` vs. `5.1%` on `MATH-500`) account for roughly `-20.6 pp` of `lean_unfiltered`'s `-35.8 pp` `MATH-500` gap against `nl_math_control` (and nearly all of its `-6.1 pp` `MATH-500` drop below `base`), while truncation/run-ons and `base` Python blocks are ruled out and a `-10.0 pp` to `-15.3 pp` deficit against `nl_math_control` persists even when answers are extracted (`MATH-500` conditional and `GSM8K`).
