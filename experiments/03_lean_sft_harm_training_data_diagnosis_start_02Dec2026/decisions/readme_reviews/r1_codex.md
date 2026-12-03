1. **Replace the causal conclusion.** Change the paragraph beginning “**Most likely mechanism:**” to:

   > **Mechanism hypotheses:** The reconstructed Lean data differ from the control in prompt format, task type, answer style, and judge-rated quality. These differences motivate hypotheses about the benchmark results but do not identify their causal contributions. The MATH-500 deficit relative to base is approximately 6.1 percentage points; the deficit relative to the control is approximately 36.2 percentage points. Explaining the control’s advantage and explaining deterioration relative to base are distinct questions.

2. **Remove the mechanism ranking from the TLDR.** Replace the passage from “Our reading is that the Lean arm teaches the model to write theorem-explanation prose that never commits to an answer.” through “Catastrophic forgetting and the token-matching rule have weak support as primary causes.” with:

   > The reconstructed Lean targets predominantly contain proof explanations and rarely contain explicit final answers. Together with Exp 02’s prediction features, this motivates hypotheses involving answer style, task mismatch, and informalization quality. These observations do not establish what the model learned, rank the mechanisms’ causal contributions, or rule out forgetting and differences in training exposure.

3. **Do not interpret conditioning on answer extraction as recovering performance or identifying mediation.** Replace:

   > “conditioning on an extracted answer removes about `20 pp` of the `-36 pp` gap”

   with:

   > Restricting the comparison to outputs with extracted answers reduces the observed score gap by about 20 percentage points. Extraction is itself affected by training, and this restriction may compare different problem subsets; the reduction does not estimate how much of the gap a formatting intervention would recover.

   Replace “**Primary** (supported)” in that row with “**Plausible mechanism; causal contribution unmeasured**.”

4. **Narrow the contamination claim to the checks performed.** Replace:

   > “Domain overlap with the benchmarks is low for Lean, and neither arm contains benchmark problems”

   with:

   > Lean has lower lexical similarity to the benchmarks; no exact normalized problem matches were detected.

   Replace:

   > “There is no sign of test-set contamination in the control. Its advantage comes from in-distribution, answer-ending competition math, not from copied test items.”

   with:

   > These checks found no exact normalized problem matches or maximum cosine similarities of at least 0.8 in the reconstructed data. They do not exclude paraphrased or otherwise transformed benchmark items, and they do not establish the source of the control’s advantage.

5. **More supervised tokens and steps do not necessarily favor performance.** Replace:

   > “The token match did not shortchange the Lean arm”

   with:

   > Matching total tokens left supervised-token counts and optimizer steps unequal.

   Replace:

   > “The differences favor the Lean arm (`+15.6%` supervised tokens, `+68%` steps). Neither arm has benchmark items (R3).”

   with:

   > The Lean arm received 15.6% more supervised tokens and 68% more optimizer steps. The effect of this additional exposure is unknown; more exposure to different training targets need not improve benchmark performance.

   Replace “**Not a cause of the harm.**” with “**Not ruled out as a contributor.**”

6. **Remove the unsupported upper bound on forgetting.** Replace:

   > “**Weak; at most a small share of the GSM8K drop**”

   with:

   > **Unresolved; the contribution of forgetting is not identified.** Improvement under the control’s training distribution does not rule out forgetting under Lean training. A confidence interval spanning zero after conditioning on answer extraction does not establish preserved capability or bound forgetting’s contribution.

7. **Qualify the reconstruction’s claimed exactness.** Replace:

   > “We rebuilt the exact training targets”

   with:

   > We reconstructed candidate training targets using Exp 01’s preparation code and reported settings; identity with the original training artifacts remains unverified.

   Replace “**Rebuild the exact arms**” with “**Reconstruct the arms; original-artifact identity unverified**,” and replace:

   > “This gives the same rows because `select_to_budget` takes a prefix.”

   with:

   > Prefix selection should reproduce the full-packing selection when upstream inputs and preprocessing are identical. The full-packing equivalence check is separate from verifying identity with the original Sherlock artifacts.

8. **Distinguish missing answer markers from missing answers.** Replace:

   > “The Lean arm never asks a question and almost never gives an answer”

   with:

   > Lean prompts contain only theorem identifiers, and Lean targets rarely contain the specified explicit answer markers.

   Add:

   > Absence of these markers does not establish absence of a mathematical answer or conclusion. A proof can fully answer a proof task without a boxed or numerical final answer.

9. **State what the judge evidence cannot validate, including input truncation.** Replace:

   > “Judge labels come from two frontier models and one reader on a 200-row-per-arm sample.”

   with:

   > Codex labeled 200 rows per arm; Claude labeled 50 per arm; the author inspected 10 per arm and did not re-derive the NL solutions. Agreement between judges is not validation against independently established correctness labels. Judge inputs were capped at 1,500 characters for problems, 3,000 for solutions, and 1,500 for tactics; omitted context or endings could affect error, fidelity, and final-answer labels. Report how many inputs were truncated in each arm. Reported label intervals do not account for systematic judge error.

10. **Do not present full-corpus feature intervals as sampling precision.** Replace:

    > “95% Wilson intervals for every share are in [`results/data_diagnostics.json`](results/data_diagnostics.json); with `n > 16,000` they are all narrower than `±0.01`.”

    with:

    > These feature shares describe every row in the reconstructed corpora, so they have no sampling uncertainty for those fixed corpora. Wilson intervals would require a specified population-sampling interpretation and do not capture reconstruction uncertainty or regex measurement error.