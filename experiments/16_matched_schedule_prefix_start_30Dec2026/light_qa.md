# Wave 4 Light QA (12-30-2026)

**Verdict.** Pass. 1 model, 1 stage. Grok 4.7 High reviewed [80f6dcf](https://github.com/brando90/lean4ai/commit/80f6dcfa30456a207c2dcbcaff726546dfdf04c4) in read-only mode. The automated Claude hold covered Stanford, so this used the authorized Cursor fallback. No second review or model-generated training data from QA.

The reviewer replayed both [Experiment 16](results.md) analyses and the [Experiment 17](../17_paired_answer_transitions_start_30Dec2026/results.md) transition counts. It checked the initial adapter match, 352 shared presentations per seed, the prefix of the 1,920-presentation run, the minute-45 snapshot versus final completion, and agreement of signs, denominators, bounds and adjusted intervals with the paper and ranked table. No corrections requested.

The deterministic checks passed for all 57 experiment tests, replays of Experiments 14–17, 49 paper checks and the anonymous PDF scan. Regrading the 16,371 new and 10,914 earlier schedule outputs matched the committed vectors and raw-file hashes exactly. All three paper editions and the combined technical report compiled with no overfull boxes or undefined references. The replay launcher now sets the same optional sampler flag as the successful evaluation.

**Scope.** The question intervals condition on the three fitted seeds. The 167 pairs have checked statements but unchecked informal proofs. There is no evidence here that applying the filter itself improves transfer.
