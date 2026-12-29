Warning: this sign-in can end at any time from now until 2026-12-30. Renewing it does not move that date. Run claude auth login now, or use claude setup-token for unattended jobs.
I reviewed commit `90b2249` read-only. I changed no files and skipped the usual agent-sync log line, since you said to modify nothing.

## (1) Numbers check: every Exp 11 and Exp 13 value matches the JSONs

I recomputed each mean, difference, Wilson interval, p-value and confidence interval (CI) against `exp11_llama3_summary.json`, `exp13_summary.json` and `manifest_exp13.json`. Places checked: the abstract, introduction, `controlled_2026.tex` (Table 1 and lines 147–171), limitations, conclusion, the README and the readiness doc.

**Exp 11 (Meta-Llama-3.1-8B):** all values match.
- MATH-500: 2.27% vs 18.67%, −16.40 pp, p=0.00064, CI [−18.19, −14.61]. Lean is −4.73 pp vs base, p=0.00316. Lean leaves 86.0% unanswered vs 21.0% for the natural-language (NL) arm.
- GSM8K: 35.76% vs 51.10%, −15.34 pp, p=0.00236, CI [−18.55, −12.13]. Lean is +15.74 pp vs base, p=1.0e-5. Unanswered: 0.15% vs 0.03%. Boxed answers: 15.6% vs 78.6%.
- MMLU Math: 40.28% vs 38.87%, +1.42 pp, p=0.104. Lean vs base: +0.50 pp, p=0.317.

**Exp 13:** all values match.
- Part 13A, NL prompt vs bare-ID prompt: 44.47% vs 46.60%, −2.13 pp, p=0.396, CI [−10.70, +6.43].
- NL-prompt arm vs base: −10.33 pp, p=0.00216.
- vs the Exp 12 `nl_math_54k` arm: −22.73 pp, p=0.00145. The format upper bound holds, 63.6–65.0% vs 65.4–68.2%.
- Part 13B, `mix_63steps` minus `nl_373k_1epoch`: −5.27 pp, p=0.02335, CI [−8.79, −1.74].
- `nl_373k_1epoch` scores 63.33%, +8.53 pp over base, p=0.0080.
- Secondary benchmarks: GSM8K and MMLU (84.81/82.56/88.35 and 53.62/54.47/54.75) match.

The only mismatch is the "1,266 Lean rows" figure (see MINOR m1).

## Findings

### CRITICAL
None.

### MAJOR

**M1. Part 13B does not show "pure additive Lean content harm" and does not "decompose cleanly."**
- Where: `controlled_2026.tex:147,153–155,168`, the abstract, introduction, limitations, conclusion, README rank 4 ("causally proves") and the readiness doc.
- Optimizer updates differ: `mix_63steps` takes 63, the control takes 25.
- The learning-rate schedule differs: Hugging Face Trainer decays it over `max_steps`, so 63 steps vs 25.
- Total tokens are about 2× higher in the mixture.
- The 372,643-token budget is an expected value, not the exact NL tokens the mix consumed. The code comment in `prepare_exp13_data.py:22` computes it as 2016/5410 × 1M. The control uses a prefix of `nl_1M`, not the shuffled rows the mix actually consumed.
- There is no neutral-filler arm. Nothing separates Lean-specific content from "38 extra updates on any off-distribution text."
- The parenthetical caveat on line 155 contradicts "pure" and "cleanly."
- Supported wording: "adding about 373k informalized-Lean tokens, and the 38 updates they require, at roughly fixed NL dosage lowered MATH-500 by 5.27 pp."

**M2. Part 13A's "artifact" and "proving" language goes beyond the evidence.**
- Where: `controlled_2026.tex:152` ("artifact of total-token truncation reducing supervised proof dosage"), the Figure 4b caption at line 169 ("proving"), README rank 4 and the readiness doc §2.3.
- Exp 13A changes several things at once: row count (72 → 167), which rows are used (95 new survivors), response-token dosage, and epochs (≈26.7 → 11.5).
- It is also a cross-run comparison against Exp 12.
- It supports "the Exp 12 NL-prompt advantage did not survive response-token matching." It does not identify which factor caused the advantage.
- The CI of [−10.7, +6.4] also cannot exclude moderate effects in either direction.

**M3. "Lean-checked … Mathlib proofs" mislabels the training data.**
- Where: the abstract, `controlled_2026.tex:152`, the conclusion, README ranks 4 and 6, and the readiness doc.
- The supervised responses are the `faithful_informal_proof` NL text (`prepare_exp13_data.py`). Lean only checked the statement round-trip.
- Exp 06's two-judge reading flagged errors in 13.3% of 30 audited survivors, mostly proof errors. The paper's own limitations section says the filter checks statements, not proof steps.
- The harm vs base is also measured at 11.5 epochs over 167 proof-style rows. Scope the claim to that regime.

**M4. "−22.73 pp below (matched) computational NL math" uses an unmatched, exploratory comparator.**
- The prereg itself labels this comparison exploratory.
- `nl_math_54k` has 70 rows and 33,303 total tokens, cycled over about 27 epochs, from a different run (Exp 12).
- The Exp 13 arm has 167 rows, 71,941 total tokens and 11.5 epochs.
- The conclusion calls it "matched." The abstract and README do not label it exploratory.

**M5. The Exp 11 GSM8K "substantive deficit confirmed" and "eliminates single-family critique" claims are stronger than the evidence.**
- About 84% of Lean's GSM8K answers come from the numeric fallback, since only 15.6% are boxed.
- The format upper bound only counts empty extractions, so wrongly extracted correct answers are not ruled out.
- Lean consumed about 1.23M tokens vs 2.00M for NL. The design is step-matched, not token-matched, yet the abstract and README still say "2M."
- A boxed-only regrade, or reading about 50 fallback items, would settle this.

**M6. The NL control sits close to the test distribution, and the paper never discusses this.**
- I searched the paper sections for "contamin", "in-distribution" and "in-domain" and found nothing.
- NuminaMath-CoT's sources include MATH- and GSM8K-style training problems. "Lean trails NL on MATH-500/GSM8K" is therefore partly expected.
- Lean vs base is the more informative contrast, and on GSM8K Lean is 10–16 pp *above* base on both model families.
- Reviewers will raise this, and it is the main thing holding down the ICML 2027 odds below.

### MINOR

- **m1.** "1,266 Lean rows" should be 63 × 32 − 770 = **1,246**. I searched the Exp 10 and Exp 13 folders and found no source for 1,266. Separately, the prereg said about 750 rows and about 24 steps, but the run used 770 rows and 25 steps; this change is not disclosed. The −4.93 pp figure comes from 10.20 − 5.27; directly, 68.27 − 63.33 = 4.94. That is a rounding difference only.
- **m2.** In several cells `boxed_share` + `no_answer_share` exceeds 1. For example, the bare-ID prompt arm on seed 42 has 0.874 + 0.152. The two categories overlap and should be defined.
- **m3.** Pairing by seed across runs (Exp 10 vs 13, Exp 12 vs 13) has no shared randomness. Report Welch tests as well. My Welch test for 13B gives t≈−6.8, p≈0.02, so the conclusion holds. Note that p=0.0234 only barely passes a 2-hypothesis Bonferroni threshold of 0.025.
- **m4.** The intro and abstract say Exp 11 "confirms" inferior transfer on *both* benchmarks, but the MATH-500 half is format-confounded. The Llama base score on MATH-500 is 7.0%, which also raises a floor-effect concern.
- **m5.** The readiness doc gives "85–90%" in its table and §4 but "80–90%" in §3. "Strong Accept" is not a TMLR decision category, and "Bulletproof" is hype.

## (3) Ranked Experiment-Impact Guide: numbers are right, but the order and wording need fixes

- **Exp 12 (rank 6):** its headline result was overturned by Exp 13, and its text is stale ("now being resolved by Exp 13"). Move it to Core Appendix.
- **Exp 08a (rank 7)**, the step-matched control, and **Exp 05b**, the 8M format-controlled run, are core robustness evidence. Rank both above Exp 12.
- **Rank 5:** "decomposes … cleanly" is wrong, since the 170-step contrast is inconclusive (p=0.326).
- **Ranks 2 and 4:** apply the wording fixes from M1, M2 and M5.

## (4) My independent venue odds

| Venue | Repo's estimate | My estimate |
|:--|:--|:--|
| TMLR | 85–90% | **60–70% as-is; 75–80% after fixing M1–M5** (wording plus one boxed-only regrade) |
| ICML 2027 | 5.0–5.3/10, 25–35% | **4/10 (weak reject), 10–20% accept**, held down mainly by M6, the mini-scale filtered SFT and LoRA-only training |
| Award | 0% | **<1%** |

Next steps, ranked:
1. Rewrite every "pure additive", "proving", "artifact", "cleanly" and "Lean-checked … proofs" phrase, and label the −22.73 pp comparison as exploratory and unmatched [p 9/10].
2. Regrade Exp 11 GSM8K boxed-only and disclose the 1.23M-vs-2M token mismatch [p 8/10].
3. Add a paragraph on NuminaMath being close to the test distribution, and lead with Lean-vs-base [p 7/10].
4. Fix the 1,246-row count and define the boxed/no-answer categories [p 6/10].
5. Optionally run a neutral-filler control for 13B [p 5/10].

**VERDICT: NEEDS_FIXES**

**TLDR-end:** [lean4ai: audit of Exp 11 and Exp 13 claims at 90b2249] Every Exp 11 and Exp 13 number in the paper and README matches the JSONs, apart from one row count (1,266 should be 1,246). But six major claim-scoping problems remain: 13B's "pure additive" harm, 13A's "artifact", "Lean-checked proofs", an unmatched −22.73 pp comparison, Llama GSM8K extraction, and an NL control close to the test distribution. My estimates are TMLR 60–70% as-is (75–80% after fixes), ICML 2027 4/10 with 10–20% accept odds, and award odds below 1%. VERDICT: NEEDS_FIXES.
