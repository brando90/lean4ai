# Experiment 14. What explains the MATH-500 gap? (12-30-2026)

**Doc link:** [GitHub](https://github.com/brando90/lean4ai/blob/main/experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) · [Companion Doc](https://docs.google.com/document/d/1ChQg8SngYNQBJT668Jmxt8YorVtMT9dcFV8g0T9bN40/edit)

**As of 12-30-2026.** All 9/9 runs finished. Wikipedia prose reproduced most of the mixture deficit on MATH-500. Shorter training recovered MATH-500 accuracy and lost GSM8K accuracy. The unfiltered 2M deficit survived the literal-overlap screen.

## Benchmark scores

Qwen/Qwen3-4B-Base, low-rank adaptation, seeds 42/43/44. Counts are correct answers per seed, followed by mean accuracy. MATH-500 and GSM8K use the boxed-answer instruction and grader v2.1. Massive Multitask Language Understanding (MMLU) Math uses zero-shot option likelihood. No Lean check or differential testing enters the scores.

| Training rows | Updates | MATH-500 /500 | GSM8K /1,319 | MMLU Math /470 |
|---|---:|---|---|---|
| 770 math + 1,246 Wikipedia | 63 | 287/294/287 (57.87%) | 1,149/1,151/1,152 (87.24%) | 251/251/253 (53.55%) |
| 770 math repeated | 63 | 341/338/334 (67.53%) | 1,195/1,195/1,183 (90.30%) | 261/258/260 (55.25%) |
| 167 filtered pairs | 11 | 268/277/269 (54.27%) | 1,028/1,027/1,018 (77.66%) | 251/256/256 (54.11%) |

## Decisions and limits

The [plan at 2b88b84](PREREG.md) set a Bonferroni threshold of 0.025 for two primary GPU hypotheses. Intervals below are marginal 95% t intervals over seeds in percentage points. The [summary](results/exp14_summary.json) retains the exact decision labels. Their mechanistic wording exceeds what the contrasts can identify.

- **14A.** Lean mixture minus Wikipedia at 63 updates was +0.20 [−1.75, +2.15] (58.07% vs 57.87%, two-sided Welch p=0.711). Wikipedia minus the 25-update control was −5.47 [−8.19, −2.75] (p=0.0068), meeting the plan's secondary dilution rule. The comparison supports a role for generic filler or displaced math practice. Equivalence remains unproven. Repeating the math rows alone scored 67.53%, an exploratory +4.20 vs 25 updates. On GSM8K the Lean mixture scored 89.06% vs 87.24% for Wikipedia (+1.82 points, adjusted question interval [+0.05, +3.61]).
- **14B.** The same 167 filtered statements with unchecked informal proofs gained 9.80 [7.71, 11.89] at 11 vs 60 updates (Welch p=0.00023), meeting the recovery rule. Against the fixed base (274/500), the paired difference was −0.53 [−2.98, +1.92] (p=0.448). Duration, repetition and learning-rate schedule change together. Exploratory GSM8K fell from 84.81% to 77.66%, both above base (993/1,319, 75.28%). See [question sensitivity](../15_paired_item_sensitivity_start_30Dec2026/results.md).
- **14C.** Zero exact normalized prompt matches across five files. The 2M math corpus shared eight-word sequences with 65/500 and 5/1,319 questions, versus zero for 2M Lean. Among 435 retained MATH-500 items, Lean scored 51.19%, math 66.59%, base 57.24%. Lean minus math was −15.40 [−17.46, −13.34] (paired p=0.00096), Lean minus base −6.05 [−6.38, −5.72] (p=0.00016), both negative on 3/3 seeds at the separate 0.025 threshold. The 13-word screen retained 493/500 and all 1,319. See [screened counts for every arm](results/screened_counts.json). Prompt overlap cannot rule out paraphrases, pretraining leakage or domain proximity.

## Protocol differences and replay

Exp 10 sampled a shuffled 5,410-row file. Exp 14 used a fixed prefix of 770 math rows plus Wikipedia passages matched against the first 1,246 Lean rows. Only updates and nominal row presentations match exactly. Filler response tokens were 345,002 vs 343,924 (ratio 1.0031). The [manifest](results/manifest_exp14.json) retokenizes concatenated text (732,095 and 371,873 tokens), while [training logs](results/training_mmlu.json) sum stored row counts (732,865 and 372,643). The 770-row and 167-row hashes match Exp 13. We use logged updates because partial batches can affect nominal epoch counts.

Run `python3 verify_numbers.py` here and compare stdout with `results/screened_counts.json`. [Aligned scores](results/scores.json) contain binary grader outputs ordered by string ID, one vector per seed, one for base. The raw replay requires local Exp 10, 13 and 14 run directories. Run `python3 analyze_exp14.py`, `python3 recompute_exp14.py` and `python3 pack_scores.py`. The harvest checked all 16,371 generation records and 4,230 MMLU records. Preloading SymPy 1.14 before the one-second per-answer timeout preserved every score.

**ICML 2027 form.** Yes, the paper analyzes newly generated model outputs. We committed the Exp 14 plan before training and used existing predictions for 14C. The [anonymous draft](PREREG.md#4-ready-to-paste-anonymous-osf--aspredicted-pre-registration-draft-icml-2027-rigor-12) is historical. No anonymous public deposit is verified. Omit the optional link and disregard the draft's prospective upload wording.
