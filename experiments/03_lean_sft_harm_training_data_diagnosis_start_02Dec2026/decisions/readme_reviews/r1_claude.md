1. **Drop vs. base and gap vs. control are conflated** (title, TLDR, Mechanism section).
   - Quote: "about `20 pp` of the `-36 pp` MATH-500 gap". The -36 pp is Lean vs. control (0.2747 vs 0.6367). Lean vs. base is only -6.1 pp on MATH-500 and -2.5 pp on GSM8K.
   - Replace with: "about `20 pp` of the `-36 pp` MATH-500 gap to the control (Lean is `-6.1 pp` vs. base)".
   - Quote: "this is a task/format mismatch rather than a 'Lean is harmful' effect". Delete it or replace with: "We cannot separate 'Lean is harmful' from 'any off-format proof prose is harmful', because there is no non-Lean proof-prose arm."
   - Reword the title to "Why did the Lean arm score below base and far below the NL control?"

2. **Causal language and absolutes.**
   - Quote: "the Lean arm teaches the model to write theorem-explanation prose that never commits to an answer". Replace with: "the Lean targets are theorem-explanation prose that rarely contain an answer (`3%` per the Codex judge); we hypothesize this lowers answer-commitment."
   - Quote: "After `843` steps of that, the model commits to a boxed or final answer less often, which drives most of the MATH-500 loss." Replace with: "This is a candidate explanation for the drop in `\boxed{}` use. The 20 pp comes from conditioning on extraction, which is an accounting split, not a causal decomposition. The extracted-answer subsets may differ in difficulty."
   - Quote: "**Primary** (supported)". Replace with: "**Leading candidate; consistent with Exp 02's saved predictions, untested**."
   - Quote: "never asks a question and almost never gives an answer". "Never" is false when `0.65%` of targets have an answer marker. Use "rarely".

3. **Factor ranking contradicts the table.**
   - Quote: "Domain/task mismatch is the second factor, and low informalization quality is a plausible third." The table gives domain mismatch a "Primary" verdict too. Nothing measured supports an ordering or attributed shares.
   - Replace with: "Format drift and domain/task mismatch are both candidates that this data cannot separate, because the missing answers are a property of the proof-style task. Informalization quality is a further untested candidate."

4. **"Consensus" is overstated.**
   - Quote: "**Consensus taken**" and "Frontier consensus (below) chose". Codex and Grok chose A+B+E and Claude chose A+B+C, so it is 2 of 3.
   - Replace with: "Majority (2 of 3) taken; Claude dissented, preferring to keep the mixture (C)."
   - Also add: "Agreement among LLM advisers is not evidence about which design is scientifically better."
   - Add a caveat that the follow-up is one seed at 2M tokens, so it cannot show small effects or transfer to the 8M-token setting.

5. **The error-rate comparison is asymmetric.**
   - Quote: "Judges flag `66%` of Lean rows for an error or hallucination (control `37.5%`)". Lean rows were judged with the LeanDojo tactics as a reference and NL rows were not. Only the fidelity row carries this caveat.
   - Replace with: "...(not like-for-like: Lean rows were judged against the traced tactics, NL rows without a reference; judge error labels are unvalidated against ground truth)."
   - The same applies to "Quality ... `1.575` vs `3.36`". Add that it is confounded with task type.

6. **The eye check and inter-judge agreement are weaker than presented.**
   - Quote: "Eye check (20 rows, seed 7) agrees with the judge" and "my reading matched the judge on 20/20 rows". The author read the rows "against the Codex labels", so it is not independent. Task type and final answer are also obvious from the prompt and ending.
   - Replace with: "The author read these rows with the Codex labels visible; this is a sanity check, not independent validation."
   - Quote: "`task_type 0.99`, `explicit_final_answer 1.00`". These are raw agreement pooled across arms. The arm split alone makes them near-trivial. Report per-arm agreement or Cohen's kappa.
   - Also add that the judges are not blind to arm and that both are LLMs, so their errors may be correlated.

7. **The forgetting row does not follow from its evidence.**
   - Quote: "The same LoRA recipe ... improved the control by `+30 pp`". This does not rule out forgetting, because forgetting depends on the data. Delete it as evidence against.
   - Quote: "CI spans 0". That is absence of evidence. Give the interval and say what effect size it excludes.
   - Quote: "GSM8K extraction is 100% for every arm, so this drop is not due to missing answers". Base and Lean GSM8K `\boxed{}` shares are `0.0425` and `0.0010`, so 100% extraction presumably depends on a fallback parser. State the fallback and note that this makes the answer noisier.
   - The `-2.5 pp` GSM8K drop has no interval or seed spread. Add: "with 3 correlated seeds this may be within noise".
   - Downgrade the verdict to "**Not supported by this data; not tested**".

8. **The token-matching verdict contradicts its own caveat.**
   - Quote: "**Not a cause of the harm.** More steps on off-format text could amplify the drift, but that is untested."
   - Replace with: "**Not shown to disadvantage the Lean arm in tokens. It is a confound** (`+68%` steps on off-format data), so the Lean-vs-control gap cannot be cleanly attributed to content."

9. **The contamination claim overreaches.**
   - Quote: "There is no sign of test-set contamination in the control. Its advantage comes from in-distribution, answer-ending competition math, not from copied test items."
   - Exact match and TF-IDF cosine `>= 0.8` miss paraphrases. NuminaMath includes rewrites of MATH and GSM8K train problems (`synthetic_math`, `gsm8k`, `math`). Also, `3.8%` of MATH-500 problems have cosine `>= 0.5` to the control.
   - Replace with: "Exact-match and lexical checks found no verbatim or near-verbatim benchmark items. Paraphrase-level contamination is not excluded, and the source of the control's advantage was not tested here."

10. **The rebuild is asserted as identical but not verified.**
    - Quote: "This gives the same rows because `select_to_budget` takes a prefix." The Status table leaves the `--full-nl` equivalence check as "See commit message / update below", and the Limitations section says hashes could not be compared.
    - Replace with: "This should give the same rows (equivalence check `--full-nl`: [result or 'pending']). Rows, `8,000,000` tokens and the `843`/`502` steps are rebuilt, not matched to Exp 01's logs or hashes. R1 to R5 describe the rebuilt data."
    - Fill in the pending Status cell before publishing.

**TLDR-end:** [exp03: README review] The main fixes are to separate "below base" from "far below control", to drop the causal and "supported" wording in favor of "candidate; untested", and to fix the factor ranking and the "consensus" label.
