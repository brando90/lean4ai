# Experiment 03: Why did the Lean arm score below base and far below the NL control? A training-data diagnosis (12-02-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/README.md>

**Date:** 12-02-2026 (overnight run by the Lean To NL Maths Grok Bot)

**TLDR:** We rebuilt [Exp 01](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/)'s training arms on CPU with Exp 01's own preparation code. Identity with the original Sherlock files is unverified. We then labeled a fixed-seed sample with two frontier judges. The Lean arm differs from the NuminaMath control in kind:
- **All** `26,961` Lean prompts are a bare Lean identifier (for example `Theorem: Set.Iic_diff_right`).
- Only `0.65%` of Lean targets contain one of our explicit answer markers (`\boxed{}`, `####`, "the answer is"), against `93.5%` of control targets.
- The Codex judge labels `95.5%` of Lean targets as proofs of general statements, and only `3%` as ending in a final answer.

Together with [Exp 02](../02_exp01_prediction_diagnostics_start_01Dec2026/)'s prediction features, this makes **answer-style/format drift plus task mismatch** the leading hypothesis for the Lean arm's deficits: MATH-500 `-6.1 pp` vs base and `-36.2 pp` vs the control. Low informalization quality is a further candidate. Forgetting and unequal training exposure (the Lean arm had `+68%` optimizer steps) are not ruled out. This experiment describes training data only; no model was trained or evaluated, so none of these mechanisms is causally established. A preregistered single-seed GPU follow-up ([`PREREG_followup.md`](PREREG_followup.md)) is designed to test whether an answer-format instruction at eval time recovers part of the deficit. It has now been run (see [`results.md`](results.md)): the instruction recovers about `55%` of the Lean-vs-NL MATH-500 benchmark-score gap (`-33.0` to `-14.8 pp`; one seed, 2M tokens), a partial recovery, and it changes the eval prompt, not the training data.

## Question

Exp 01 trained `Qwen/Qwen3-4B-Base` with LoRA on `AI4M/leandojo-informalized` (`lean_unfiltered`) or on a token-matched `AI-MO/NuminaMath-CoT` control (`nl_math_control`). Preregistered H1 was not supported ([`results.md`](../01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/results.md), commit `526cd1f`). Seed-pooled benchmark scores (recomputed here from `feats.csv.gz` in Exp 02):

| Arm | GSM8K benchmark score | MATH-500 benchmark score | MATH-500 no extracted answer | MATH-500 `\boxed{}` share | GSM8K `\boxed{}` share |
|---|---|---|---|---|---|
| `base` | `0.8052` | `0.3360` | `0.3720` | `0.6280` | `0.0425` |
| `lean_unfiltered` (seeds 42-44) | `0.7806` | `0.2747` | `0.4660` | `0.5340` | `0.0010` |
| `nl_math_control` (seeds 42-44) | `0.8875` | `0.6367` | `0.0533` | `0.9467` | `0.9598` |

Harness: Exp 01 `eval_math.py`, greedy, `max_new_tokens=1024`, no Lean check, no differential testing. All accuracies are **benchmark scores**.

This experiment describes the properties of the training targets that motivate hypotheses about that pattern.

## Method

1. **Reconstruct the arms; identity with the original Sherlock files is unverified** ([`reconstruct_arms.py`](reconstruct_arms.py)). The script imports Exp 01's own `prepare_data.py` / `formatting.py` and uses the same datasets, the `Qwen/Qwen3-4B-Base` tokenizer, shuffle seed `42`, the `8,000,000`-token budget and `max_seq_len=1024`. For the NL arm it tokenizes only the shuffled prefix that reaches the budget. Prefix selection should reproduce the full packing when inputs are identical, because `select_to_budget` takes a prefix. `--full-nl` re-runs Exp 01's unmodified `pack_arm` as an equivalence check (see Status). That check is separate from verifying identity with the Sherlock files, which we could not do. R1 to R5 describe the rebuilt data. Hub revisions are recorded in [`results/manifest.json`](results/manifest.json): `AI4M/leandojo-informalized@e831e39`, `AI-MO/NuminaMath-CoT@9d8d210`, tokenizer `Qwen/Qwen3-4B-Base@906bfd4`.
2. **Text features on every training row** ([`features.py`](features.py), [`diagnose.py`](diagnose.py)). Features are regex counts: answer markers, a QED phrase, Lean syntax markers, code fences, a Lean 3 `begin` block, 4-space indentation, and hitting the 1,024-token cap. We also record lengths, supervised (response) tokens versus prompt tokens, and optimizer steps. Provenance comes from Mathlib file paths for Lean rows and the NuminaMath `source` for control rows.
3. **Benchmark overlap** (`diagnose.py`). We fit a TF-IDF model (word 1-2 grams) on both arms plus MATH-500 and GSM8K test problems. For each benchmark problem we take the max cosine similarity to any training row, and we also check for exact normalized problem matches.
4. **Frontier judging** ([`judge/RUBRIC.md`](judge/RUBRIC.md), [`judge/run_judge.sh`](judge/run_judge.sh), [`aggregate_judges.py`](aggregate_judges.py)). We drew `200` rows per arm with seed `20261202`. `diagnose.py` regenerates the sample files `results/judge_sample_*.jsonl`. They are not committed, because `AI4M/leandojo-informalized` has an empty license field (see Exp 01 PREREG); only ids and labels are committed. Judge 1 was the Codex CLI on the Vals plan (Round Robin lane 1) and labeled all `400` rows in batches of 25. Judge 2 was Claude Code on the Vals plan (lane 2) and labeled the first `50` rows per arm, to measure agreement. Lean items include the LeanDojo traced tactics so the judge can check fidelity. Labels are in `judge/out_*`.
5. **Eye check**. The author read 20 rows (10 per arm, seed 7) against the Codex labels (table below).

## Results

All numbers below are recomputed by the scripts in this folder from the raw files. They describe **training data, not benchmark scores**.

### R1. Lean prompts are bare theorem identifiers, and Lean targets rarely contain explicit answer markers

| Property (all rows) | `lean_unfiltered` (`n=26,961`) | `nl_math_control` (`n=16,042`) |
|---|---|---|
| Prompt is only `Theorem: <Lean identifier>` | `1.0000` | `0.0000` |
| Median prompt length (chars) | `34` | `214` |
| Target contains `\boxed{` | `0.0058` (`157`) | `0.9275` (`14,879`) |
| Any explicit answer marker (`\boxed`, `####`, "the answer is"/"final answer") | `0.0065` (`176`) | `0.9354` (`15,006`) |
| QED-style ending phrase ("this completes the proof", ...) | `0.0961` | `0.0031` |
| Has 4-space-indented lines (dataset artifact) | `0.6629` | `0.0521` |
| Has a code fence | `0.0582` | `0.0019` |
| Contains a Lean 3 `begin` block | `0.0069` | `0.0000` |
| Median Lean-syntax markers (backtick, `⊢ ↑ ∀ ∃ → ↔ ∈ ...`) per 1k chars | `13.0` | `0.0` |
| Median digit fraction of target | `0.0011` | `0.0506` |
| Hit the 1,024-token cap (target cut) | `0.0025` | `0.0677` |
| Median / P90 tokens per row | `265` / `491` | `446` / `923` |

These shares cover every row of the rebuilt corpora, so they carry no sampling uncertainty for those corpora. The Wilson intervals in [`results/data_diagnostics.json`](results/data_diagnostics.json) do not capture rebuild uncertainty or regex measurement error. A missing answer marker does not mean a target has no mathematical conclusion: a proof can fully answer a proof task without a boxed or numeric final answer. The point is that these targets do not model the answer format GSM8K and MATH-500 are graded on.

### R2. Frontier judges: proofs of abstract statements, often unfaithful

The Codex judge labeled `n=200` per arm. Claude labeled `50` rows per arm. Agreement with Codex, reported per arm because pooling across arms inflates it (Cohen's kappa):

| Label | Lean (`n=50`) | NL (`n=50`) |
|---|---|---|
| `explicit_final_answer` | `1.00` | `1.00` |
| `has_math_error_or_hallucination` | `0.823` | `0.737` |
| `worked_computation` | `0.521` | `0.359` |
| `task_type` | `1.00` | `0.941` |

The judges disagree most on `worked_computation`. The mean absolute difference was `0.41` on fidelity and `0.38` on quality (1-5 scales, pooled). Both judges are LLMs and were not blind to arm, so their errors may be correlated. Agreement between them is not validation against ground truth.

| Label (Codex judge, share or mean) | `lean_unfiltered` | `nl_math_control` |
|---|---|---|
| Task type `proof_of_statement` | `0.955` (`191/200`) | `0.100` (`20/200`) |
| Task type `computational_problem` | `0.005` (`1/200`) | `0.855` (`171/200`) |
| Ends with an explicit final answer | `0.030` [`0.014, 0.064`] | `0.870` [`0.816, 0.910`] |
| Carries out a worked computation | `0.265` [`0.209, 0.330`] | `0.940` [`0.898, 0.965`] |
| Clear math error or hallucination | `0.660` [`0.592, 0.722`] | `0.375` [`0.311, 0.444`] |
| Fidelity / correctness, 1-5 (see note) | `2.605` | `3.715` |
| Quality as GSM8K/MATH training target, 1-5 | `1.575` | `3.36` |
| Benchmark-skill overlap, 0-2 | `0.75` | `1.91` |

Claude's values on its 50+50 subset point the same way: final answer `0.02` vs `0.84`, error/hallucination `0.62` vs `0.28`, quality `1.48` vs `3.08`. The error, fidelity and quality rows are **not like-for-like** across arms. Lean rows were judged against the LeanDojo traced tactics, while NL rows had no reference solution. "Fidelity" means faithfulness to the Lean source for Lean rows but solution correctness for NL rows. Quality is confounded with task type, because the rubric scores value for GSM8K/MATH training. The control is also noisy: the judges flag about a third of its rows.

Lean topics (Codex): abstract algebra `33`, order/lattice/set/logic `31`, data structures/CS `27`, algebra `17`, topology/measure `15`, category theory `15`, linear algebra `14`, calculus/analysis `13`, number theory `13`, counting/probability `9`, geometry `6`, prealgebra `4`, precalculus `2`, other `1`. Mathlib provenance over all rows: `Mathlib/Data` `26.7%`, `Algebra` `11.2%`, `Analysis` `9.1%`, `Topology` `7.7%`, `MeasureTheory` `5.2%`, `Order` `5.2%`, `CategoryTheory` `4.8%`, `NumberTheory` `1.6%`. NuminaMath sources: `cn_k12` `32.8%`, `synthetic_math` `19.9%`, `orca_math` `17.3%`, `olympiads` `16.7%`, `synthetic_amc` `7.3%`, `aops_forum` `3.7%`, `gsm8k` `1.0%`, `math` `0.8%`, `amc_aime` `0.4%`.

### R3. Lean has lower lexical similarity to the benchmarks; no exact benchmark problems were found in either arm

| TF-IDF max-cosine to the nearest training row | `lean_unfiltered` | `nl_math_control` |
|---|---|---|
| MATH-500 mean (median) | `0.160` (`0.145`) | `0.265` (`0.246`) |
| MATH-500 share `>= 0.5` | `0.010` | `0.038` |
| GSM8K mean (median) | `0.0630` (`0.0583`) | `0.1926` (`0.1805`) |
| Share `>= 0.8`, either benchmark | `0.000` | `0.000` |
| Training rows whose problem exactly equals a benchmark problem | `0` | `0` |

These checks found no exact normalized matches and no max cosine of `0.8` or more. They do not exclude paraphrased benchmark items. NuminaMath includes rewrites of MATH/GSM8K-style problems (`synthetic_math`, `gsm8k`, `math` sources), and `3.8%` of MATH-500 problems have cosine `>= 0.5` to some control row. The source of the control's advantage was not tested here.

### R4. Matching total tokens left supervised tokens and optimizer steps unequal

The token budget counts prompt plus response tokens, but the loss covers response tokens only. Lean prompts are tiny, so the Lean arm gets `15.6%` more supervised tokens and `68%` more optimizer steps than the control. The effect of that extra exposure is unknown:

| | `lean_unfiltered` | `nl_math_control` |
|---|---|---|
| Rows | `26,961` | `16,042` |
| Total tokens (prompt + response + EOS) | `8,000,000` | `8,000,000` |
| Prompt tokens | `400,245` | `1,424,115` |
| Supervised tokens (response + EOS) | `7,599,755` | `6,575,885` |
| Optimizer steps (micro-batch 2 x accum 16, 1 epoch) | `843` | `502` |

### R5. Eye check (20 rows, seed 7): a sanity check, not independent validation

| id | My read | Codex: task / final answer / error |
|---|---|---|
| `lean-10795` | proof prose, vague | proof / no / no |
| `lean-5418` | says `Iic a` runs to `+∞` (wrong) | proof / no / yes |
| `lean-13269` | statement garbled | proof / no / yes |
| `lean-21062` | pastes Lean 3 `begin ... end` code | proof / no / yes |
| `lean-2168` | proof prose | proof / no / yes |
| `lean-2558` | proof prose | proof / no / yes |
| `lean-17423` | hand-waving equivalence | proof / no / yes |
| `lean-3559` | proof prose, plausible | proof / no / no |
| `lean-12352` | vague category theory | proof / no / yes |
| `lean-18652` | short, correct | proof / no / no |
| `nl_m-6309` | worked algebra, boxed `13` | computational / yes / no |
| `nl_m-3090` | worked, boxed | computational / yes / yes |
| `nl_m-7862` | worked, boxed interval | computational / yes / yes |
| `nl_m-13632` | worked AMC, boxed | computational / yes / yes |
| `nl_m-727` | worked, boxed `-41` | computational / yes / yes |
| `nl_m-1451` | cut off at 1,024 tokens | computational / no / yes |
| `nl_m-11008` | hedged two-part boxed answer | computational / yes / no |
| `nl_m-1754` | worked word problem, boxed | computational / yes / no |
| `nl_m-7222` | worked, boxed `225` | computational / yes / no |
| `nl_m-11800` | boxed prose instead of a value | computational / yes / yes |

I read these rows with the Codex labels visible, so this is not an independent check. Task type and final answer are also easy to see from the prompt and ending. My reading matched the judge on those two labels for 20/20 rows. I did not re-derive the NL solutions, so the error column is the judge's call.

## Mechanism hypotheses: evidence for and against

None of these is causally identified here. "Gap" below means `lean_unfiltered` minus `nl_math_control` (MATH-500 `-36.2 pp`, GSM8K `-10.7 pp`). "Drop" means `lean_unfiltered` minus `base` (MATH-500 `-6.1 pp`, GSM8K `-2.5 pp`). These are two separate questions.

| Hypothesis | Evidence for | Evidence against / caveats | Verdict |
|---|---|---|---|
| **Format / answer-style drift** | `0.65%` of Lean targets have an answer marker, and `100%` of prompts are Lean names. MATH-500 `\boxed{}` use falls from `0.628` (base) to `0.534` (Lean), while the control reaches `0.947`. The no-answer share rises from `0.372` to `0.466`. In Exp 02, restricting to outputs with an extracted answer shrinks the observed MATH-500 gap by about `20 pp` (`-0.362` to `-0.158`). The MATH-500 drop vs base becomes `-0.021` (95% bootstrap `[-0.075, +0.033]`). | That restriction is an accounting split, not a causal decomposition: extraction is itself affected by training, and the extracted subsets may differ in difficulty. A `-11` to `-16 pp` gap remains among extracted answers. GSM8K extraction is 100% for every arm only because of a trailing-number fallback parser, so GSM8K says little about format. | **Leading candidate; consistent with the data, untested causally** (the follow-up tests eval-time recoverability only) |
| **Domain / task mismatch** | `95.5%` of targets are proofs of general statements, and `26.5%` contain worked computation (control `94%`). Topics are dominated by abstract algebra, order theory and CS data structures. Skill overlap is `0.75/2` vs `1.91/2`, and TF-IDF similarity is lower on both benchmarks. | Inseparable from format drift in this data, because the missing answers are a property of the proof-style task. It explains the lack of a gain more naturally than a drop below base. There is no non-Lean proof-prose arm, so "Lean is harmful" cannot be separated from "any off-format proof prose is harmful". | **Leading candidate, entangled with format** |
| **Low-quality informalizations** | Judges flag `66%` of Lean rows for a clear error or hallucination (control `37.5%`), and Lean fidelity is `2.6/5`. The eye check found misdefined objects and pasted Lean 3 code. | Not like-for-like: Lean rows were judged against tactics, NL rows had no reference. The control is also noisy and still helps. Quality is confounded with task type. No quality-filtered arm exists yet (Wave 2). | **Candidate; untested** |
| **Forgetting (LoRA recipe)** | The GSM8K drop vs base is `-2.5 pp` (95% bootstrap `[-4.5, -0.3] pp`, Exp 02). Missing answers cannot be assessed on GSM8K, because the trailing-number fallback always extracts some number. The Lean arm had `843` steps vs `502`. | The MATH-500 drop restricted to extracted answers has a CI spanning 0 (`[-7.5, +3.3] pp`). That interval cannot rule out moderate forgetting, and the control's gain does not rule out forgetting under Lean data. | **Not identified; not ruled out** |
| **Token-matching / exposure** | Rows, supervised tokens (`+15.6%`) and optimizer steps (`+68%`) differ (R4). | It did not give the Lean arm fewer training tokens. Its effect is unknown, and more steps on off-format text could amplify drift. | **A confound, not ruled out as a contributor** |

**Leading hypothesis (not established):** Exp 01's Lean arm pairs a bare Lean identifier with explanatory proof prose that rarely ends in an answer of the form the graders look for (`3%` per the Codex judge). We hypothesize that training on it lowers the model's tendency to commit to a boxed or final answer, which would account for much of the MATH-500 drop vs base. The rebuilt Lean data also contain far less explicit-final-answer practice than the control. Whether that difference contributes to the control's gain is untested. Informalization errors, forgetting and the extra optimizer steps may contribute to the residual gap. This design cannot separate them.

## Limitations

- **No model outputs were read and no model was run in this experiment.** The Exp 01 Wave 1 adapters and raw predictions exist only on Sherlock, and Sherlock was off-limits for tonight's run. The only prediction-side evidence is Exp 02's committed `feats.csv.gz`, and every claim linking data to behavior is correlational.
- The arms were rebuilt from the Hub, not copied from Sherlock. The Sherlock `data_manifest.json` SHA-256s are not in the repo, so the rebuild could not be hash-checked against them. It uses the same code, seed and budget; the dataset revisions are recorded, but whether they are identical to what Sherlock downloaded on 11-29 is unverified.
- Codex labeled 200 rows per arm, Claude labeled 50 per arm, and the author read 10 per arm with the labels visible. Judge inputs were capped at 1,500 characters for problems, 3,000 for solutions and 1,500 for tactics. That truncated `2/200` Lean solutions, `25/200` Lean tactic traces, `1/200` NL solutions and `1/200` NL problems. The rubric is not blind to arm, the two judges may share errors, and the label intervals do not include systematic judge error.
- There is no non-Lean proof-prose arm, so the effect of Lean content cannot be separated from that of off-format proof prose.
- The regex features are heuristics. For example, `last_line_has_digit` counts Lean subscripts.
- TF-IDF overlap is a lexical proxy for domain overlap, not a semantic one.

## Next step

A 2-of-3 majority of the frontier advisers (below) chose a small, one-seed GPU follow-up at a reduced `2M`-token scale: `lean_2M` and `nl_2M`, each evaluated twice, once with the Exp 01 prompt and once with an added "put the final answer in `\boxed{}`" instruction. The goal is to measure how much of the Lean deficit an explicit answer-format instruction recovers. With one seed at 2M tokens, it can only show large effects and may not transfer to the 8M setting. It is preregistered separately in [`PREREG_followup.md`](PREREG_followup.md) before launch. Wave 2 (Lean-checked filtered arm) remains the test of the quality hypothesis.

## Decisions (frontier advisers, 2-of-3 majority; Brando was not asked, per his 12-02 9:17 PM instruction)

| Decision | Asked | Answers | Taken (majority) |
|---|---|---|---|
| D1: which GPU follow-up, if any ([prompt](decisions/decision1_gpu_followup.md)) | Codex CLI (Vals, lane 1); Claude Code (Vals, lane 2); this bot (Grok) | Codex: A+B+E (no mixture: confounded without an NL-only 1M reference). Claude: A+B+C, with E as a free extra eval on A and B. Grok: A+B+E | **A (`lean_2M`) + B (`nl_2M`) + E (format-instructed re-eval of both, plus base)**, 2 of 3. Claude dissented, preferring to keep the mixture (C); C was dropped as confounded without an NL-only 1M reference. Agreement among LLM advisers is not evidence that the design is better. |

## Files

- `reconstruct_arms.py`: rebuilds the Exp 01 arms with Exp 01's packing code.
- `features.py`: pure regex/length features; `tests/test_features.py` covers them.
- `diagnose.py`: per-arm feature summary, provenance, TF-IDF overlap, and the fixed-seed judge samples written to `results/`.
- `aggregate_judges.py`: per-lane judge summary and inter-judge agreement, written to `results/judge_summary.json`.
- `judge/`: rubric, batch runner, and raw labels (`out_codex_vals/`, `out_claude_vals/`, keyed by `id` = arm prefix plus row index in the rebuilt arm). Input batches are regenerated from the judge samples (25 per file, in sample order, problem capped at 1,500 chars, solution at 3,000, tactics at 1,500).
- `decisions/`: decision prompts and raw frontier answers; `decisions/readme_reviews/` holds the two rounds of README overclaiming review (Codex and Claude), whose fixes are applied above.
- `results/manifest.json`, `results/data_diagnostics.json`, `results/judge_summary.json`.

## Reproduce

```bash
pip install datasets transformers huggingface_hub numpy scikit-learn pytest
python -m pytest -q tests
python reconstruct_arms.py --out /tmp/arms            # about 3 min on 8 CPUs
python diagnose.py --arms-dir /tmp/arms --out results
python judge/make_batches.py
bash judge/run_judge.sh codex_vals out_codex_vals          # needs a signed-in Codex CLI; writes judge/out_codex_vals
python aggregate_judges.py
```

## Status

| Step | Status |
|---|---|
| Claim row in `agent-sync` | Done (`69f4f8b`) |
| Arms rebuilt, features, overlap | Done |
| Frontier judging (Codex 400, Claude 100) | Done |
| `--full-nl` equivalence check | **Passed** (12-02 22:08 PST): the full unmodified Exp 01 `pack_arm` over all `859,494` NL rows gives byte-identical JSONLs (`nl_math_control` SHA-256 `8ca19fd0...`, `lean_unfiltered` `58130256...`; `results/manifest_fullcheck.json`). Identity with the Sherlock files is still unverified |
| GPU follow-up | **Done 12-03-2026**, results in [`results.md`](results.md). Was running since 12-02 21:59 PST on SNAP `skampere1` (direct SSH, no Slurm job id), A100 GPUs 5/6/7 by UUID: `lean_2M` pid `792347`, `nl_2M` pid `792349`, `base` pid `792350`. Logs in `/lfs/skampere1/0/brando9/lean4ai_exp03/logs/`. Measured speed: training about 45 min (`lean_2M`, 211 steps) / 27 min (`nl_2M`); MATH-500 eval about 33 min per pass. ETA for all cells about 12-03 01:30-02:30 PST |
| Follow-up analysis | `analyze_followup.py` (with fixture test) committed before any result, then run: `python analyze_followup.py --runs <copied runs dir>` |
