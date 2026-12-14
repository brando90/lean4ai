# Design consensus (12-13-2026, before launch)

Reviewers: Cursor agent CLI (`--model auto`, Brando's account) and Gemini via agy (`gemini-4-carbon-high`, Brando's Google plan). Both were run on SNAP skampere1 (the Mac's disk is full, so cursor-agent could not start there; agy on the Mac returned an INVALID_ARGUMENT tool-schema error).

## Brief sent (verbatim, Brando's voice)

```text
I'm Brando. Mega-QA design review for my lean4ai project (Lean-to-NL math). I'm asleep, so be decisive. Give a short, concrete answer: (1) pick ONE option below or propose a strictly better one that fits the compute, (2) list any design flaw that would make the result non-decisive, (3) list the decision rule you'd preregister. Max 350 words. No tools needed; reason from this brief.

## Main hypothesis (frozen prereg, Exp 01)
H1: LoRA SFT on informalized Lean 4 proofs (AI4M/leandojo-informalized, prompt "Theorem: <id>", target = DeepSeek-Math informalization) improves NL math reasoning over a token-matched NL math SFT control (AI-MO/NuminaMath-CoT) under identical hyperparameters, >=3 seeds. Qwen3-4B-Base, LoRA r16, lr 2e-5, 8M tokens, 1 epoch, greedy eval, MATH-500 + GSM8K. Rule: H1 supported only if on BOTH benchmarks the mean seed delta (lean - control) is positive and paired t-test (df=2) p < 0.025.
Wave 1 result (8M tokens, seeds 42/43/44): lean MATH-500 ~0.27 vs control ~0.64 (delta -0.362, p=0.0003), GSM8K ~0.78 vs ~0.89. Base 0.336 / 0.8052. So H1 not supported; the effect is significantly in the opposite direction. Wave 2 (Lean-checked round-trip filtered arm) was deferred because the filter (167/200 pilot) does not exist at scale.
Exp 02/03 diagnosis: Lean targets almost never contain a final answer (0.65% have an answer marker vs 93.5% of control); mostly general proofs. Part of the gap is answer format. 2M-token one-seed follow-up (seed 42): adding "Put your final answer within \boxed{}." to the eval prompt recovered 55% of the MATH-500 gap (lean-nl -33.0pp -> -14.8pp, bootstrap CI on recovery [0.416,0.673], McNemar p=5e-12 residual). Instructed: base 0.550, lean_2M 0.488, nl_2M 0.636 on MATH-500; GSM8K instructed lean 0.8476 vs nl 0.8726 (gap -2.5pp, p=0.011). Lean is also -6.2pp below instructed base (p=0.005).
Known grader bugs: normalize_answer strips commas (collapses tuples like (1,2) vs 12); '%' answers can be false negatives on GSM8K. Exp 01 raw text predictions are only on a cluster I may not use tonight; Exp 03's 2M predictions are in the repo.

## Compute tonight
Only two free 16 GB RTX A4000 GPUs (all A100/B200 on SNAP are occupied by other users; I will not touch them). Estimate per 2M-token cell on A4000: ~3h train + ~5h for one eval prompt over MATH-500+GSM8K (HF generate, batch 16, 1024 new tokens). So ~8h per cell per GPU; ~2 cells finish by ~8 AM, 4 cells by ~4 PM tomorrow. No API spending beyond included plans. Wave 2 filtered arm is not buildable tonight.

## Options
A. Seed replication of the 2M follow-up: lean_2M and nl_2M at seeds 43 then 44 (chained per GPU), instructed-boxed eval only (base instructed already measured, greedy so deterministic). Combined with seed 42 gives a 3-seed paired t-test of lean-nl under the instructed prompt, applying the H1 rule to the format-controlled eval. Plus CPU: fixed grader v2 (tuple-aware, percent-aware), regrade all saved predictions.
B. Format-controlled TRAINING arm at 2M, seed 42: Lean+answer-format (e.g. append "The final answer is \boxed{...}"? not possible since most Lean theorems have no numeric answer) or a 50/50 Lean+NL mixture arm, compared with nl_2M seed 42. Plus the grader fix.
C. A then B if GPUs free up.
Which gives the most decisive evidence for the H1 verdict and for whether the Lean harm is format vs content?
```

## Answers (summarized)

| Point | Cursor | Gemini | Consensus |
|---|---|---|---|
| Option | A (seeds 43/44, instructed eval, grader v2); not B tonight | "Upgraded C": A on all 4 cells now, B with a dosage control later | **A now, all 4 cells chained on the 2 GPUs; Stage 2 later** |
| Why not B | Lean+boxed undefined (no answers); 50/50 mixture confounds format with NL dose; one seed | Mixture vs nl_2M confounds adding Lean with halving NL; needs nl_1M control and 3 seeds | B deferred; Stage 2 = mix_2M + nl_1M, seeds 42-44 |
| Grader | Fix before reading new scores | Freeze unit-tested grader_v2 before seed 43/44 evals | grader_v2 frozen in the prereg commit |
| Seed 42 peeked | Treat {42,43,44} as one pre-specified unit | (same intent) | Written into PREREG |
| 2M vs 8M | 2M result does not reopen the frozen 8M gate | - | Overall verdict combines both, as written in PREREG |
| df = 2 power | Low; p >= 0.025 is not equivalence | Add seed-stratified item-level test | Stratified McNemar/CMH reported as secondary |
| Extra audit | - | Upper bound: lean accuracy + unanswered/truncated share vs NL | UB_lean audit adopted (secondary 3) |
| Train-format confound | Instructed eval fixes test-time format only | Same | Stated as a limitation; Stage 2 addresses it |

No disagreement on the primary choice. The one difference (Gemini's stricter "refuted" rule with McNemar p < 0.01) was settled by keeping Exp 01's t-test rule as primary and reporting the stratified item-level test beside it.
