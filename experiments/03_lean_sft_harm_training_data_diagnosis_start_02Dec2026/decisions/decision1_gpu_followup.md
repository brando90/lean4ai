# Decision request (mega QA, 12-02-2026): which small GPU follow-up should run tonight?

Context. Exp 01 (lean4ai repo): Qwen/Qwen3-4B-Base, LoRA r=16 alpha=32 dropout 0.05, lr 2e-5 cosine, warmup 5%, 1 epoch, micro-batch 2 x grad-accum 16, max_seq_len 1024, loss on response tokens only, prompt template "Problem:\n{problem}\n\nSolution:\n". Arms token-matched at 8,000,000 tokens (prompt+response+EOS). Greedy eval, max_new_tokens 1024, same template; MATH-500 graded on \boxed{} (else no answer), GSM8K on \boxed / #### / trailing-number fallback. Benchmark scores (3 seeds): base GSM8K 0.805 MATH-500 0.336; lean_unfiltered ~0.781 / ~0.275; nl_math_control (NuminaMath-CoT) ~0.888 / ~0.637.

Exp 02 (saved predictions): lean_unfiltered emits no extractable MATH-500 answer on 46.6% of problems (control 5.3%, base 37.2%); conditioning on an extracted answer shrinks the lean-minus-control MATH-500 gap from -0.362 to -0.158; lean vs base conditional on extraction is -0.021 (CI spans 0). Truncation/run-ons ruled out.

Exp 03 (tonight, training data, CPU): Lean arm = 26,961 rows; 100% of prompts are just "Theorem: <Lean identifier>" (median 34 chars); targets contain \boxed{} in 0.58% (control 92.8%), any explicit answer marker 0.65% (control 93.5%); 66% have 4-space-indented lines and backtick Lean syntax (median 13 Lean markers per 1k chars vs 0). Frontier judge (Codex, n=200/arm; Claude n=50/arm, agreement 0.87-1.0 on booleans): Lean task type proof_of_statement 95.5%, explicit final answer 3%, worked computation 26.5%, math error/hallucination 66% (control 37.5%), quality-as-math-SFT 1.58/5 (control 3.36), benchmark-skill overlap 0.75/2 (control 1.91). TF-IDF max-cosine to MATH-500 problems 0.16 (control 0.27), GSM8K 0.06 (control 0.19); no exact benchmark problems in either arm. Lean arm has 843 optimizer steps vs 502 and 7.60M vs 6.58M supervised tokens (token match counted prompt tokens). Wave 1 adapters/predictions are on a cluster we cannot use tonight, so any GPU test must retrain.

Compute: one SNAP node with up to 3 free A100-80GB for ~8-10 hours, one seed, reduced scale (e.g. 2M tokens per arm instead of 8M). Same exp01 train_sft.py / eval_math.py harness. Each cell = train (~30-60 min) + eval MATH-500+GSM8K (~1-2 h).

Choose at most 3 cells (they must fit on 3 GPUs in parallel). Candidates (you may propose a variant):
 A. lean_2M: lean_unfiltered at 2M tokens (scale reference for the reduced setting).
 B. nl_2M: nl_math_control at 2M tokens (matched control at reduced scale).
 C. mix_2M: 1M Lean + 1M NL tokens shuffled (does Lean hurt when mixed with answer-style data?).
 D. lean_answerfmt_2M: Lean targets with the prompt rewritten to the theorem's first goal state (informal-ish statement) and the target ending with an explicit "Final statement proved: ..." line (format nudge without inventing numeric answers).
 E. lean_2M evaluated a second time with a format-instructed prompt ("... put the final answer in \boxed{}") to separate format drift from capability.
 F. Do not run GPU tonight.

Return ONLY a JSON object: {"choice": ["X","Y","Z"], "primary_question": "...", "predicted_outcome": "...", "why_not_others": "...", "risks": "..."}. Be decisive.
