## Manuscript update — PASS WITH FIXES

The central negative result holds. I verified the manuscript diff, new section, compiled preprint, and experiment records against commit `d8278ab`. **19 of 20 benchmark-score cells in Table 3 match the underlying counts exactly after rounding.** All headline statistical contrasts reproduce.

### Concrete issues

1. **Incorrect rounding — `controlled_2026.tex:21`.** Exp 01 Lean GSM8K reports **78.07%**. The committed counts give 3,089/3,957 = **78.06%**.

2. **Misleading token exposure — `controlled_2026.tex:27,63–65`, `conclusion.tex:8`.** Exp 08a reports 2M training tokens, but `experiments/01_*/train_sft.py:257–258` counts the entire input dataset. The 124-update cap processes 3,968 of 6,750 examples. Actual consumed tokens are unavailable. The −16.00-point result holds, but simultaneous token and update matching is unestablished.

3. **Overstated preregistration — `controlled_2026.tex:5`, `supplementary.tex:20`.** Exp 09 explicitly identifies itself as post hoc. Exp 06–07 are diagnostics. Exp 09 is present in the supplied files but absent from `d8278ab`. The supplementary claim about publicly available raw predictions also overstates Exp 01 availability.

4. **Incorrect evaluation description — `controlled_2026.tex:6–8,14`.** Exp 03 used both prompts and the original grader. Grader v2.1 was introduced in Exp 04. Exp 03 reports **55.15% recovery**, classified as partial under its preregistered rule, below the 80% threshold for mostly format. Base scores are single evaluations, not three-seed means.

5. **Unreconciled 8M regrade — `controlled_2026.tex:20–22,36`.** The manuscript correctly reproduces Exp 01's frozen −36.20-point result. However, Exp 05's `results/exp01_8m_regrade_v2.json` yields −35.13 points using its v1 regrade and −35.33 using v2.1. Explain this discrepancy.

6. **Overconfident interpretation — `controlled_2026.tex:38,57,74–76`.** Extraction diagnostics cannot exclude every formatting effect. Exp 06's 4/30 consensus errors concern *any* statement or proof error. Consensus statement errors were 0/30. The audit does not independently establish semantic fidelity.

### Required limitations and release checks

| Check | Verdict |
|---|---|
| Single controlled model family, Qwen3-4B-Base | PASS |
| Exp 05 mixture inconclusive, p = 0.0321 > 0.025 | PASS |
| Mixture optimizer updates unmatched, 170 versus 63 | PASS |
| No round-trip-filtered training arm | PASS |
| Exp 05b instructed 8M results absent | PASS |
| No new internship or proprietary 8B scores | PASS |
| Accuracy metrics labeled benchmark scores | PASS |

### ICML 2027 assessment

**Borderline Reject. Award candidate: No.**

The strongest result is the replicated MATH-500 deficit of −15.40 percentage points across three seeds (95% paired *t* interval −16.71 to −14.09, p = 0.00039). The experiment establishes a useful recipe-specific negative finding. Its generality and underlying explanation remain unresolved.

[ICML 2027 explicitly welcomes negative results](https://icml.cc/Conferences/2027/ContributionTypes), with a high originality and significance bar.

**Honest venue today:** Transactions on Machine Learning Research (TMLR), after correcting the issues above. A mathematical reasoning workshop is also realistic.

**Before a solid ICML submission, in priority order:**

1. Replicate on a second model family with measured token exposure and matched updates.
2. Compare round-trip-filtered and unfiltered informalizations of the same theorems against a matched natural-language control.
3. Resolve the mixture optimization confound and complete the instructed 8M evaluation.
4. Separate theorem-identifier prompting, proof-style distribution mismatch, and informalization quality. Add independent human fidelity assessment.

The second experiment has the greatest award potential because it would connect the proposed fidelity filter directly to downstream learning.

**TLDR-end:** [Lean4AI: manuscript review] PASS WITH FIXES. The main negative finding survives scrutiny. Borderline Reject for ICML 2027, with TMLR the realistic current target. No files edited.