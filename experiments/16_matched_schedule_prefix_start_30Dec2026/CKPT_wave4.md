# Experiment 16 checkpoint (12-30-2026)

**As of 12-30-2026 19:49 CST.** Sole owner and notifier Codex (personal-codex). Budget $0.00. Started 19:44:10 CST. Stop polling by 20:29:10 CST. End wrapper by 21:14:10 CST.

## Goal and allocation

Run the [frozen design](PREREG.md) with one empty H200 on skampere2 (candidate 6). Estimated 25–75 GiB training and up to 110 GiB inference, high utilization during batches, roughly 15–30 minutes. Local disk only. No DFS writes, external service or persistent server. Use the shared SSH master. Slurm queue checked on ilc. Record actual allocation at launch.

## Status

No new scores. See [live results](results.md). Do not repeat Experiments 14 or 15.

## Brando to-do

None.

## Log

12-30-2026 19:50 CST -- Plan 1106a7e verified on main. skampere2 GPU 6 empty, Slurm queue empty on ilc. Single local-disk job under /lfs/skampere2/0/brando9/lean4ai_exp16_30Dec2026, run.sh with process-group cleanup and absolute timeout. No shared-filesystem job. Training log train.log, then generate.log. One subscription review reserved, allowance unknown, Stanford Claude then authorized fallback only.
