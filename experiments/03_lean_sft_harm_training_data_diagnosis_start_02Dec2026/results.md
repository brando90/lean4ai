# Experiment 03 GPU follow-up: results (12-03-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results.md>

**TLDR:** At 2M training tokens, the instruction "Put your final answer within `\boxed{}`." recovers about **55%** of the Lean-vs-NL MATH-500 gap (benchmark score gap `-33.0 pp` -> `-14.8 pp`; bootstrap 95% CI `[0.42, 0.67]`). That is a partial recovery, not "most": by the prereg band it is `partial (pass)`, below the `0.8` "mostly format" line. A `-14.8 pp` gap (McNemar `p = 5e-12`) remains, and `lean_2M` stays `-6.2 pp` below the equally instructed base (`p = 0.005`). Preregistered predictions: null guard, P1, P2, P3 pass; **P4 fails** (GSM8K gap changed `7.1 pp`, threshold `< 3 pp`). Exploratory, one seed, reduced scale, problem-sampling CIs only; it cannot overturn Exp 01's preregistered decision. All numbers are **benchmark scores** (no Lean check, no differential testing).

Plan: [`PREREG_followup.md`](PREREG_followup.md) (frozen before launch). Code: [`analyze_followup.py`](analyze_followup.py) (output `results/followup/followup_summary.json`), independent recompute [`qa_recompute_followup.py`](qa_recompute_followup.py). Raw predictions: `results/followup/{lean_2M,nl_2M,base}/seed_42/{eval_exp01_prompt,eval_boxed_instruction}/preds_*.jsonl`; eval summaries and train metrics (merged): `results/followup/eval_summaries_and_train_metrics.json`. The empty `CELL_DONE`/`TRAIN_DONE` markers were checked on SNAP but not committed. Run on SNAP `skampere1`, one A100 per cell, eval batch size 16, greedy, `max_new_tokens=1024`. Adapters and checkpoints were not copied.

## Benchmark scores (Wilson 95% CI)

| Cell | Prompt | MATH-500 benchmark score | MATH-500 `\boxed{}` share | MATH-500 no extracted answer | GSM8K benchmark score | GSM8K `\boxed{}` share |
|---|---|---|---|---|---|---|
| `base` | Exp 01 | `0.372` [0.331, 0.415] | `0.670` | `0.330` | `0.8006` [0.778, 0.821] | `0.0379` |
| `base` | instructed | `0.550` [0.506, 0.593] | `0.888` | `0.112` | `0.7521` [0.728, 0.775] | `0.765` |
| `lean_2M` | Exp 01 | `0.300` [0.262, 0.342] | `0.540` | `0.460` | `0.7794` [0.756, 0.801] | `0.000` |
| `lean_2M` | instructed | `0.488` [0.444, 0.532] | `0.878` | `0.122` | `0.8476` [0.827, 0.866] | `0.8438` |
| `nl_2M` | Exp 01 | `0.630` [0.587, 0.671] | `0.942` | `0.058` | `0.8757` [0.857, 0.892] | `0.8939` |
| `nl_2M` | instructed | `0.636` [0.593, 0.677] | `0.954` | `0.046` | `0.8726` [0.854, 0.890] | `0.997` |

Counts (correct / n): MATH-500 n=500: base 186 / 275, lean 150 / 244, NL 315 / 318 (Exp 01 / instructed). GSM8K n=1,319: base 1056 / 992, lean 1028 / 1118, NL 1155 / 1151. The `base` instructed MATH-500 cell is 275/500 and matches the corresponding `eval_summary.json`.

## Recovery and paired tests (lean_2M minus nl_2M)

| Benchmark | Gap, Exp 01 prompt | Gap, instructed | Recovery (1 - gap1/gap0) | Bootstrap 95% (10,000 draws, seed 20261202) |
|---|---|---|---|---|
| MATH-500 | `-0.330` (McNemar `p = 3e-34`; 21 vs 186 discordant) | `-0.148` (`p = 5e-12`; 23 vs 97) | **`0.5515`** | `[0.416, 0.673]` |
| GSM8K | `-0.0963` (`p = 2e-18`; 46 vs 173) | `-0.0250` (`p = 0.011`; 63 vs 96) | `0.7402` | `[0.539, 0.929]` |

Instruction effect within a cell (paired, instructed minus Exp 01 prompt): MATH-500 `lean_2M` `+18.8 pp` (`p = 4e-16`), `nl_2M` `+0.6 pp` (`p = 0.83`), `base` `+17.8 pp` (`p = 3e-12`). GSM8K `lean_2M` `+6.8 pp` (`p = 4e-10`), `nl_2M` `-0.3 pp` (`p = 0.78`), `base` `-4.9 pp` (`p = 6e-4`).
Lean vs base (MATH-500): `-7.2 pp` under the Exp 01 prompt (`p = 0.0017`), `-6.2 pp` instructed (`p = 0.0049`).

## Preregistered checks

| Check | Result | Verdict |
|---|---|---|
| Null guard: `nl_2M` - `base` MATH-500 (Exp 01 prompt) >= +5 pp | `+25.8 pp` | passed; P1-P4 informative |
| P1: Lean no-`\boxed{}` share exceeds NL's by >= 15 pp | `40.2 pp` | pass |
| P2: instruction raises Lean `\boxed{}` share by >= 10 pp | `+33.8 pp` | pass |
| P3: MATH-500 recovery in [0.2, 0.8] | `0.5515` | pass (partial) |
| P4: GSM8K gap changes < 3 pp | `7.13 pp` | **fail** |

P4's failure is driven by the Lean arm: its GSM8K benchmark score rises `+6.8 pp` once it is told to box, while the NL arm does not move. Prereg assumed GSM8K was insensitive because extraction is 100%. Extraction is 100% only through the trailing-number fallback, which evidently picks wrong numbers for Lean outputs that lack a final-answer statement. So GSM8K is also affected by format for the Lean arm, contradicting the prereg's P4 premise.

## Interpretation (hypotheses, not causal claims)

- The instruction closes about half of the Lean-vs-NL MATH-500 gap, by raising the Lean `\boxed{}` share from `0.54` to `0.878` (NL: `0.954`). The recovery CI excludes both 0.2 and 0.8.
- The instruction also lifts the untuned base by `+17.8 pp` on MATH-500, so much of the NL arm's advantage over base under the Exp 01 prompt (`+25.8 pp`) is answer format as well: instructed, `nl_2M` is only `+8.6 pp` over `base`.
- A residual of `-14.8 pp` vs NL (and `-6.2 pp` vs instructed base) remains. It is compatible with task mismatch/low informalization quality/forgetting, none of which this design separates. Equal-instruction comparison does not test them.
- One seed, 2M tokens (`211` vs `124` steps, so exposure also differs), and the interval reflects problem sampling only.

## Mega-QA

`qa_recompute_followup.py` re-derived, directly from the raw `preds_*.jsonl`, using no code from `analyze_followup.py`: every accuracy, `\boxed{}` and no-answer share, all 15 McNemar exact p-values (all agree to the printed precision), both gap values and recoveries, and a separate bootstrap (own RNG, 5,000 draws: MATH-500 `[0.415, 0.675]`, GSM8K `[0.547, 0.934]`, consistent with the table). All 12 cell counts match each `eval_summary.json`. No discrepancy in the table above. Further checks:

- Grader spot-check. Every row marked correct whose predicted answer is not string-equal to gold was inspected (23 on MATH-500 for each of `lean_2M`/`nl_2M` boxed runs, 112 on GSM8K for `lean_2M`). All are formatting-equivalent (`\dfrac` vs `\frac`, spacing, `\$`, `%`, `10,\!080` vs `10080`, `5.5` vs `\frac{11}{2}`, `2240/78125` vs `448/15625`) **except one false positive**.
- **Grader false positive (Exp 01 `eval_math.py`):** `normalize_answer` deletes commas, so coordinate tuples collapse: `(7,-1)` and `(8,-2)` both normalize to `(7-1)`/`(8-2)` = `6` and are graded equal. MATH-500 `test/geometry/538.json` is marked correct for `nl_2M` instructed and `base` instructed (gold `(8,-2)`, prediction `(7,-1)`). Corrected, `nl_2M` instructed is `317/500 = 0.634`, `base` instructed `274/500 = 0.548`, the instructed gap becomes `-0.146`, and recovery `0.5576`. The table above keeps the preregistered analyzer's output; the correction changes nothing of substance. Other comma-bearing correct rows (`10,\!080`, `58,500`, `\$32,\!348`, intervals) were checked and are valid. Other tuple answers were string-equal.
- **Grader false negatives (GSM8K):** a prediction like `20%` is not equal to gold `20`, so 7 instructed GSM8K rows with a trailing `%` are scored wrong (6 for `lean_2M`, 1 for `base`; max `0.5 pp`). This slightly understates the Lean instructed GSM8K score.
- The same grader is used for every cell, so within-experiment comparisons stay comparable. A full regrade with a stricter tuple-aware grader was not done; false negatives in non-tuple, non-percent MATH-500 answers (for example answers failing sympy equivalence) were not exhaustively audited.

## Reproduce

```bash
python analyze_followup.py --runs results/followup --out results/followup/followup_summary.json
python qa_recompute_followup.py results/followup
```
