# Light QA for experiments 14 and 15 (12-30-2026)

**As of 12-30-2026.** One model, one stage. Stanford Claude Code reported `claude-sonnet-5-5` with a verdict of `PASS_WITH_MINOR_NOTES`. It checked the paired replay and tables against the paper and both report fragments. It did not independently rerun the 14C counts. Codex verified those separately with SciPy and the aligned score vectors.

We added the fixed base and GSM8K comparisons, qualified the duration comparison and separated the original decision labels from causal interpretations. The paper identifies 14C as reuse of prior predictions and 15 as an exploratory plan frozen after viewing aggregate results. It states the limits of the exposure match and question bootstrap and distinguishes the two gaps that both round to −15.40.

The raw regrade agreed on 18/18 generation files. The local parser suite initially failed four fraction checks during a cold start. Loading SymPy before the per-answer timeout gave an identical summary and identical aligned scores. A subsequent ordinary pytest run passed. No changes were made to the frozen grader or either plan.
