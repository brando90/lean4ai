# Experiment 17 checkpoint (12-30-2026)

Created: 12-30-2026 19:59 CST
Last updated: 12-30-2026 20:00 CST

## Goal

Explain the two existing accuracy comparisons by counting observed answer transitions.

## What ran

No new training. Bounded local CPU replay, one process, ten minutes maximum, $0.00. The inputs are already local. Codex owns the combined Wave 4 notification.

## Results

All 4 comparisons complete. MATH-500 both-answer contribution −10.27 [−14.00, −6.53] for 2M Lean vs math and +2.47 [−1.13, +6.13] for 11 vs 60 updates. See [results](results.md).

## Stuck / blocked

Nothing.

## Next steps

Replay with `python3 transitions.py | diff -u transitions.json -` here. No model calls.

## Brando to-do

None.

## Log

12-30-2026 20:00 CST -- Plan 8d78eb2 preceded the analysis. Verified 21,828 grades. No outstanding jobs for Experiment 17.
