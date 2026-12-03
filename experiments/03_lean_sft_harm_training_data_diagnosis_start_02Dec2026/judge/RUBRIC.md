# Frontier judge rubric (Exp 03, 12-02-2026)

You are labeling supervised fine-tuning (SFT) training targets. Each item has a `problem` (the prompt the model saw after `Problem:`) and a `solution` (the exact target text it was trained to produce). Lean items also include `lean_traced_tactics` (the Lean goal states and tactics of the source theorem) so you can judge fidelity.

For EVERY item output exactly one JSON object per line (JSON Lines, no prose, no code fences) with these keys:

- `id`: copy from input.
- `task_type`: one of `computational_problem` (asks for a specific value/expression/count), `proof_of_statement` (proves a general claim), `definition_or_api_explanation` (mostly explains what a definition/lemma/notation means), `other`.
- `worked_computation`: true if the solution carries out an explicit concrete calculation (numbers or symbolic algebra steps) toward a result; false otherwise.
- `explicit_final_answer`: true if the solution ends with a clearly stated final answer (a value, expression, or set), e.g. `\boxed{...}` or "the answer is ...". A proof that ends with "this completes the proof" is false.
- `fidelity_1to5`: Lean items: how faithfully the natural-language text states and proves what the Lean goal/tactics show (5 = faithful and complete, 3 = gist right with gaps or vague, 1 = wrong statement or unrelated). NL items: mathematical correctness of the solution (5 = correct and complete, 1 = wrong).
- `has_math_error_or_hallucination`: true if the text contains a clear mathematical error, an invented definition, or a misidentified object.
- `quality_1to5`: overall value as a training target for teaching a model to solve GSM8K / MATH competition problems (5 = excellent).
- `topic`: one of `arithmetic_word_problem`, `prealgebra`, `algebra`, `number_theory`, `counting_probability`, `geometry`, `precalculus_intermediate_algebra`, `calculus_real_analysis`, `abstract_algebra`, `linear_algebra`, `topology_measure`, `order_lattice_set_logic`, `category_theory`, `data_structures_cs`, `other`.
- `benchmark_skill_overlap_0to2`: 0 = the skills shown are not used in GSM8K/MATH problems, 1 = partly, 2 = directly.
- `truncated_or_broken`: true if the target stops mid-sentence or is garbled.

Be terse and consistent. Judge only the text given. Output only JSON Lines.
