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
12-30-2026 19:55 CST -- Occupied device guard prevented initial GPU use. Waiting for one empty device with a bounded launch window. Checked 167/167 distinct rows, 71,941 tokens, maximum 923 with end token. Verified 1,819/1,819 benchmark IDs and answers. Historical diagnostic agreed with 10,914/10,914 stored grades. Local workspace ~/lean4ai, temporary detached worktree /tmp/lean4ai-w4-8aa2c46 owned by Codex for cleanup.
12-30-2026 20:11 CST -- Verified offline CPU load of all 398 weight groups, float32 trainable adapter parameters, token counts and benchmark keys. GPU guard still waiting. Stop acquiring at 20:25 CST, deadline 20:28:15 CST for any foreground work, no further polling past 20:29:10 CST. Hold covers automated Stanford Claude. Use the authorized Grok 4.7 High fallback once, with a 480-second cap and local log at ~/.agent-tasks/12-30-2026-lean4ai-wave4/light-qa.jsonl. No additional reviews.
