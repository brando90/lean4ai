# Question-level sensitivity of math transfer estimates (12-30-2026)

**As of 12-30-2026.** Frozen before computing these intervals. The anonymous draft below is a secondary analysis plan. All predictions already exist and their aggregate results were known when we chose these comparisons. No new data collection, model calls or tuning. No external registration claimed.

## Anonymous OSF / AsPredicted draft

**Question.** Do effects measured over three training seeds persist when benchmark questions vary? We expect the 2M unfiltered deficit to persist on the overlap-screened subset. We ask whether a shorter schedule trades MATH-500 for GSM8K accuracy and whether the mixture results distinguish two fillers.

**Fixed data.** Qwen/Qwen3-4B-Base, frozen base or supervised low-rank adapters (rank 16, alpha 32, dropout 0.05, cosine peak 0.00002), seeds 42, 43 and 44. Existing zero-shot prompt in Python string notation is `"Problem:\n" + problem.strip() + "\n\nPut your final answer within \\boxed{}.\n\nSolution:\n"`. Greedy decoding, no sampling, 1,024 new tokens maximum, GSM8K stops at `\nProblem:` or `\nQuestion:`. Reuse all stored completions, grader v2.1 exact match, no new inference. Require full unique matching IDs and gold answers within each benchmark. Fail on missing or duplicate rows. Keep unanswered predictions as failures.

**Six fixed differences, in order.** On MATH-500 minus the union of the two 2M training corpora's eight-word matches (435 questions), compare unfiltered Lean 2M with (1) natural-language math 2M and (2) the single fixed base. Then on MATH-500 (500) followed by GSM8K (1,319), compare (3,5) the 63-update Lean mixture with the 63-update Wikipedia mixture, and (4,6) the same 167 filtered statements with unchecked informal proofs at 11 versus 60 updates. Subtract the second accuracy from the first. Keep every contrast regardless of direction.

**Analysis.** Average the three binary scores per question per arm, keeping base fixed. Resample paired questions with replacement at the original sample size, independently for each difference. Use the multinomial distribution of counts of the seven possible seed-sum differences from −3 to +3, NumPy PCG64 seed 20261230, one stream, 100,000 draws per comparison. Report percentile intervals (linear quantiles) at 95% and Bonferroni family coverage target 95% (tails 0.05/12 and 1−0.05/12). No additional tests or p-values. Call a direction robust to question resampling only if the adjusted interval excludes zero. Require opposite robust directions on both tasks for a tradeoff. An interval spanning zero is inconclusive, never evidence of equivalence. These exploratory intervals condition on the fitted models and assume exchangeable questions within each sample. They do not capture training randomness or distribution shift.

## Submission disclosure

**ICML 2027 question on analyses using newly collected data — yes for the paper.** The paper analyzes generated model outputs. Experiment 14 had a Git plan before its new runs. Earlier predictions were reused in its overlap analysis. This follow-up uses existing data and was planned after aggregate inspection. No anonymous public registration link is available. Do not imply a prospective study-wide registration.
