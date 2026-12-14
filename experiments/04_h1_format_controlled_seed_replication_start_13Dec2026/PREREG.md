# Preregistration: Exp 04, H1 under a format-controlled eval, 3-seed replication (12-13-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/PREREG.md>

**Date:** 12-13-2026 (frozen before any Exp 04 GPU job starts and before any seed 43/44 prediction exists)

**TLDR:** Exp 01's frozen H1 gate already returned "not supported" at 8M tokens (Lean minus NL control on MATH-500 -0.362, p = 0.0003). The main threat to reading that as a refutation is answer format: Lean targets almost never state a final answer. Exp 04 adds seeds 43 and 44 to the Exp 03 2M-token follow-up (seed 42), evaluates every cell with the instructed-boxed prompt, grades with a fixed grader (grader v2: tuple-aware, percent-aware, frozen in this commit), and applies the Exp 01 H1 rule to that format-controlled eval. Every accuracy is a **benchmark score**: no Lean check, no differential testing (no DT).

## Design chosen by mega-QA consensus

Reviewers (design brief in [decisions/design_consensus.md](decisions/design_consensus.md)): Cursor agent (auto) and Gemini via agy (gemini-4-carbon-high). Both picked option A (seed replication with the instructed eval; grader fix on CPU). Gemini additionally asked for (i) all four new cells on the GPUs rather than splitting with a training-format arm, (ii) a CPU upper-bound audit, and (iii) a Stage 2 mixture arm with a dosage control. All three are adopted below; Stage 2 is deferred because no A100/B200 is free tonight.

## Cells

| Cell | Seeds | Train data | Eval |
|---|---|---|---|
| lean_2M | 42 (Exp 03, existing), 43, 44 (new) | Exp 03 data_2M/lean_unfiltered.jsonl, md5 511bea5e1294656cad14598c718f2229 | instructed-boxed prompt (Exp 03 eval_formatted.py) |
| nl_2M | 42 (Exp 03, existing), 43, 44 (new) | Exp 03 data_2M/nl_math_control.jsonl, md5 3fd043c467ecb6859e51bd7e59d9539a | same |
| base | none (greedy, deterministic; Exp 03 instructed eval reused) | none | same |

Training recipe is Exp 01 train_sft.py unchanged (LoRA r16, alpha 32, dropout 0.05, lr 2e-5, cosine, warmup 0.05, micro-batch 2, grad-accum 16, max_seq_len 1024, bf16, one epoch over the 2M-token arm). Eval: greedy, max_new_tokens 1024, batch 16, MATH-500 (500) and GSM8K test (1,319). Hardware differs from Exp 03 (RTX A4000 16 GB on SNAP mercury2 instead of A100 80 GB on skampere1); seed 42 is not rerun, and the hardware difference is recorded as a limitation.

Only the instructed eval is run for seeds 43/44 (the Exp 01 prompt eval is skipped to fit the compute).

## Grader v2 (frozen here)

grader_v2.py: Exp 01 answers_equivalent plus (1) top-level comma lists are compared element-wise (bracketed: ordered; bare: multiset), thousands separators still collapse to one number, a list never equals a scalar; (2) a trailing "%" or "\%" is dropped on both sides. Unit tests in tests/test_grader_v2.py. Every saved prediction in this repo (Exp 03, 12 files) is regraded with v1 and v2 and both are reported. Exp 01's 8M raw text predictions are not in the repo and are not regraded (stated as a limitation).

## Primary decision rule (H1 under the instructed eval, grader v2, 2M tokens)

For benchmark b and seed s in {42, 43, 44}: d_b(s) = acc(lean_2M, s) - acc(nl_2M, s). Two-sided paired t-test on the three deltas (df = 2), Bonferroni 0.05 / 2 = 0.025 per benchmark, exactly as Exp 01.

- **H1-instructed supported** iff mean d > 0 and p < 0.025 on both MATH-500 and GSM8K.
- **H1-instructed refuted (harm)** iff on MATH-500 d < 0 for all 3 seeds and p < 0.025. (Seed 42 was already seen; the full set {42, 43, 44} is the pre-specified unit, and the rule is not applied sequentially.)
- Otherwise **inconclusive at 2M instructed**.

The overall H1 verdict reported by this folder combines Exp 01's frozen 8M gate (unchanged) with this rule: if Exp 01 is "not supported" with a significant negative delta and Exp 04 is "refuted (harm)", H1 is reported as refuted for unfiltered informalized Lean under this recipe; if Exp 04 is "inconclusive", H1 is reported as not supported, with the negative 8M effect possibly a format artifact.

## Secondary (reported, not part of the gate)

1. lean_2M minus instructed base, each seed against the single base eval (MATH-500, GSM8K).
2. Seed-pooled item-level test: exact McNemar per seed and a stratified (Cochran-Mantel-Haenszel style, seeds as strata) test of lean vs NL; reported beside the t-test because df = 2 has low power.
3. **Eval-format sufficiency bound (CPU):** UB_lean(s) = acc(lean_2M, s) + share of lean items with no extracted answer. If UB_lean(s) < acc(nl_2M, s) on MATH-500 for all 3 seeds, a missing-answer explanation cannot account for the gap even if every unanswered Lean item were correct.
4. v1-vs-v2 grading deltas for every saved prediction set.

## Stage 2 (deferred, not run tonight)

Training-format vs content: mix_2M (1M Lean + 1M NL tokens) and a dosage control nl_1M (1M NL tokens), seeds 42-44, instructed eval. Rule written now: mix_2M < nl_1M on 3/3 seeds (p < 0.025) means Lean content actively harms; |mix_2M - nl_1M| <= 1.5 pp on MATH-500 means Lean content is inert and the pure-Lean drop is task/format forgetting; mix_2M > nl_1M (p < 0.025) means positive transfer. Launch only when A100/B200 capacity is free.

## Not claimed

No Lean-checked filtered-data (Wave 2) result: the Lean round-trip filter still does not exist at scale. No 8M-token instructed result: Exp 01's 8M adapters and raw predictions are on a cluster this run does not use. Benchmark scores only.

## Amendment 1 (12-13-2026 ~23:20 PST, before any seed 43/44 prediction existed)

Running grader v2 (commit 6d13b74) over the 12 saved Exp 03 prediction files showed v2 itself had a bug: it removed "$" before "\$" and kept LaTeX thin spaces, so gold "10,\!080" and predictions like "\$70,000" were no longer read as thousands-separated numbers (false negatives, mostly in nl_2M GSM8K). Fixed as grader v2.1 (strip "\$", "\!", "\,", "\;", "\ " first); new unit test test_v21_latex_thousands_and_dollars. Every remaining v1-vs-v2.1 flip in the 12 files was checked by hand and is a correct v2.1 decision (percent answers, the tuple false positive "(7,-1)" vs "(8,-2)" that v1 accepted via SymPy 8-2 = 7-1, and an unordered root list). Only the grader changed; cells, recipe and decision rules are unchanged. Results: results/regrade_v1_v2_exp03.json.
