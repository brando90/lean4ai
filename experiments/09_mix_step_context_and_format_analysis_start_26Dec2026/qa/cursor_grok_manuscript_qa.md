**Verdict on the manuscript update: PASS WITH FIXES**

The added controlled fine-tuning numbers match the committed `results.md` files. The five requested limitations are stated. No 2024 internship or proprietary 8B (8-billion-parameter) scores were added. The remaining issues are claim wording, one over-broad “preregistered” label, and a stale conclusion.

Paper: *Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter* (no arXiv identifier in this checkout).

**Strength.** The update reports a real negative MATH-500 result on Qwen3-4B-Base: at 2M tokens under the boxed-answer evaluation, Lean supervised fine-tuning (SFT) is −15.40 percentage points (pp) below the natural-language (NL) math control (paired *t*, *p* = 0.0004), and the gap remains −16.00 pp after capping Lean at 124 optimizer updates (*p* = 0.0002).

### Number and claim check

I compared every added number in `~/ltnm8/manuscript.diff`, `~/ltnm8/lean4ai/latex_paper/lean2agi_tmlr_2026/sections/controlled_2026.tex`, and `~/ltnm8/lean4ai/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf` with:

- `~/ltnm8/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/results.md`
- `~/ltnm8/lean4ai/experiments/02_exp01_prediction_diagnostics_start_01Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/results.md`
- `~/ltnm8/lean4ai/experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/results.md`

**Numerical mismatches: none.** Table 3 means, seed deltas, *p*-values, optimizer-step counts, Massive Multitask Language Understanding (MMLU) Math figures, and the Experiment 06 / 07 / 09 diagnostics all match those files (ordinary rounding such as *p* = 0.000208 → 0.0002). The preprint PDF matches the TeX.

Headline values that check out:

| Claim | Manuscript | Source |
|---|---|---|
| Exp. 01 MATH-500 Lean − NL | −36.20 pp, *p* = 0.0003 | Exp. 01: mean −0.362000, *p* = 0.000275 |
| Exp. 04 MATH-500 Lean − NL | −15.40 pp, *p* = 0.0004 | Exp. 04: mean −0.154, *p* = 0.00039 |
| Exp. 08a Lean-124 − NL 2M | −16.00 pp, *p* = 0.0002 | Exp. 08a: mean −0.1600, *p* = 0.000208 |
| Exp. 05 mix − NL 1M | −6.67 pp, *p* = 0.0321 | Exp. 05: mean −0.0667, *p* = 0.032087 |
| Mixture steps | 170 vs 63 | Exp. 05 / Exp. 09 |

### Limitations, withheld numbers, metric labels

All five requested limitations are in `limitations.tex` and in Section 4.5 of the PDF:

- Single family: Qwen3-4B-Base only; Meta-Llama-3.1-8B replication scripted, not run.
- Mixture inconclusive: *p* = 0.0321 vs the preregistered 0.025 threshold.
- Mixture arms not step-matched: 170 vs 63 updates.
- No round-trip-filtered training arm.
- Experiment 05b 8M instructed results absent.

No new 2024 internship or proprietary 8B scores appear. Those tables remain named and empty. New accuracy numbers are labeled **benchmark score** in the abstract, Section 4.5, Table 3, and the reproducibility appendix.

### Concrete issues

1. **Overstated format claim.** `~/ltnm8/lean4ai/latex_paper/lean2agi_tmlr_2026/sections/controlled_2026.tex` line 8 says the boxed-answer instruction “removes most of the answer-format penalty.” Experiment 03 recovered 55% of the MATH-500 gap (−33.0 → −14.8 pp) and records that as partial recovery, below the 0.8 “mostly format” line. The later paragraph in the same section correctly says “about 55%.”
2. **Introduction contribution 3 drops the 8M evaluation setup.** It reports −36.20 pp at 8M tokens, then separately marks the 2M result as format-controlled. Experiment 01 used the original prompt. Experiment 02 found 46.6% of Lean MATH-500 items with no extractable answer, versus 5.3% for the control. Section 4.5 states the original-prompt setup; the contribution list should too.
3. **“Preregistered sequence … Exp. 01–09” is too broad.** Experiment 09 is labeled exploratory and post hoc in `~/ltnm8/lean4ai/experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/results.md`. Experiments 02, 06, and 07 are diagnostics or audits, not confirmatory SFT tests.
4. **Conclusion still undersells the new result.** After adding the controlled 2026 SFT finding, `conclusion.tex` still says the supported public contribution is the fidelity filter and the compile-versus-faithful diagnostic. That sentence now conflicts with contribution 3.
5. **Abstract *p*-value is coarser than the body.** Abstract: mixture *p* = 0.032. Body, limitations, and Experiment 05: *p* = 0.0321. The inconclusive verdict is unchanged; the digits should match.
6. **New section has no `% Provenance:` comments.** Other experiment sections cite source paths. The new numbers currently have no such comments.

### ICML 2027 / award / venue

International Conference on Machine Learning (ICML) 2027 asks Negative Results papers for a rigorous finding that changes understanding of an important question, plus analysis of why it matters. Soundness here is good: preregistered gates, three seeds, format controls, and a step-matched Lean control. Significance is still limited: one 4B model, one unfiltered 2023 LeanDojo corpus, an inconclusive mixture, and no training run on round-trip-filtered data.

| Question | Assessment |
|---|---|
| ICML 2027 now | **Borderline Reject** |
| Award-paper candidate | **No** |
| Honest venue now | **Transactions on Machine Learning Research (TMLR)**, which is already the manuscript’s stated target |

**What would change the ICML score.** A 3-seed, step-matched Meta-Llama-3.1-8B replication of the 2M Lean-versus-NL MATH-500 contrast. If that gap stays negative at *p* < 0.025, I would move toward Borderline Accept. If the gap disappears, the Qwen3-4B-Base result is family-specific and the ICML case weakens.

**What remains before a solid ICML submission**

- [p 9/10] Run the scripted Meta-Llama-3.1-8B step-matched replication (3 seeds). ICML significance currently rests on one family.
- [p 9/10] Train a round-trip-filtered Lean arm against unfiltered Lean and the NL control. That is the missing link between the filter and the downstream claim.
- [p 8/10] Add a step-matched mixture control (for example mix capped at 63 updates, or NL 1M trained for 170 updates). The mixture result is still confounded.
- [p 7/10] Finish Experiment 05b: instructed re-evaluation of the 8M models. The 8M headline is still the original-prompt score.
- [p 6/10] Apply the six manuscript fixes above before any ICML or TMLR submit.

**Checks not performed.** This checkout has no visible `.git`, so I could not confirm base commit `d8278ab`. I checked `results.md` (and Experiment 09 JSON), not raw prediction files. I read the arXiv preprint PDF, not the TMLR build. The ICML Call for Papers fetch was declined; I used the ICML 2027 reviewer instructions and contribution-type pages from search.

**TLDR-end:** [lean4ai: manuscript review] PASS WITH FIXES: added numbers match the experiment `results.md` files and the five limitations are honest; ICML 2027 is Borderline Reject, not an award candidate, and TMLR is the honest venue until a second model family and a filtered-data training arm exist.
