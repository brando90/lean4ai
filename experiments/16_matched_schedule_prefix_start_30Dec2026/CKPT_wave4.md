# Experiment 16 checkpoint (12-30-2026)

**As of 12-30-2026 20:42 CST.** Sole owner and notifier Codex (personal-codex). Budget $0.00. Started 19:44:10 CST. Stop polling by 20:29:10 CST. End wrapper by 21:14:10 CST.

## Goal and allocation

Run the [frozen design](PREREG.md) with one empty H200 on skampere2 (candidate 6). Estimated 25–75 GiB training and up to 110 GiB inference, high utilization during batches, roughly 15–30 minutes. Local disk only. No DFS writes, external service or persistent server. Use the shared SSH master. Slurm queue checked on ilc. Record actual allocation at launch.

## Status

Completed 9/9 checkpoints and 16,371/16,371 predictions. No active jobs. See [live results](results.md). Do not repeat Experiments 14 or 15.

## Brando to-do

None.

## Log

12-30-2026 19:50 CST -- Plan 1106a7e verified on main. skampere2 GPU 6 empty, Slurm queue empty on ilc. Single local-disk job under /lfs/skampere2/0/brando9/lean4ai_exp16_30Dec2026, run.sh with process-group cleanup and absolute timeout. No shared-filesystem job. Training log train.log, then generate.log. One subscription review reserved, allowance unknown, Stanford Claude then authorized fallback only.
12-30-2026 19:55 CST -- Occupied device guard prevented initial GPU use. Waiting for one empty device with a bounded launch window. Checked 167/167 distinct rows, 71,941 tokens, maximum 923 with end token. Verified 1,819/1,819 benchmark IDs and answers. Historical diagnostic agreed with 10,914/10,914 stored grades. Local workspace ~/lean4ai, temporary detached worktree /tmp/lean4ai-w4-8aa2c46 owned by Codex for cleanup.
12-30-2026 20:11 CST -- Verified offline CPU load of all 398 weight groups, float32 trainable adapter parameters, token counts and benchmark keys. GPU guard still waiting. Stop acquiring at 20:25 CST, deadline 20:28:15 CST for any foreground work, no further polling past 20:29:10 CST. Hold covers automated Stanford Claude. Use the authorized Grok 4.7 High fallback once, with a 480-second cap and local log at ~/.agent-tasks/12-30-2026-lean4ai-wave4/light-qa.jsonl. No additional reviews.
12-30-2026 20:17 CST -- Guard verified empty H200 device 6 before launch at 20:17:26. Direct process 2049491 on skampere2, no Slurm ID. Observed 98% utilization and 104,457 MiB reserved. Local and remote SHA-256 checks agree for train.py, generate.py and run.sh.
12-30-2026 20:19 CST -- S42 and P42 saved. Observed about 2.4 seconds per update, implying training through about 20:26. Before any generation, set the queued evaluation phase to finish by 20:42:15 CST (minute 58) so it can complete normally without polling. The training cap stays at 20:28:15. The remote next-phase launcher requires nine receipts and runs the identical committed run.sh (local copy named wave4_batch.sh) with the evaluation deadline. No schedule, data, analysis or device changes. Snapshot at minute 45, then no polling. Use the single foreground command's exit receipt and GPU cleanup output for final accounting.
12-30-2026 20:27 CST -- Training completed and device 6 returned to 0 MiB at 20:26:32 CST. Verified 9/9 distinct adapter hashes, full streams and schedules. Target tokens including end tokens matched at 63,692, 64,071 and 64,332 for the three S/P pairs. Direct generation batch 2214730 started on the same empty device at 20:26:32, log generate.log.

## Minute-45 snapshot

At the minute-45 snapshot (12-30-2026 20:29 CST), all nine adapters were saved, with 0/18 benchmark files and 0/16,371 generations archived. The first engine (2225470, parent 2214730) failed during the FlashInfer sampling kernel build before generating any answers. Its exit trap showed 0 MiB. The direct retry on skampere2 GPU 6 started at 20:28:57 CST (shell 2256117, no Slurm job, generate2.log), disabling the optional FlashInfer sampler under unchanged greedy decoding. No further polling. [Snapshot](results/minute45.json). The harvest command for this snapshot is below. Copy only output metadata and predictions, then run `python3 pack.py ./runs` here for a complete archive or add `--partial` for an incomplete one.

```bash
rsync -a --include='*/' --include='receipt.json' --include='environment.json' --include='engine.json' --include='preds_*.jsonl' --exclude='*' skampere2:/lfs/skampere2/0/brando9/lean4ai_exp16_30Dec2026/runs/ ./runs/
```

## Final harvest

12-30-2026 20:36 CST -- First engine startup failed because nvcc did not recognize --compress-mode=size. No predictions were created. The infrastructure retry used VLLM_USE_FLASHINFER_SAMPLER=0, the same nine adapters, one offline engine and identical greedy settings. It finished at 20:35:21 CST with exit 0. Engine 2263010 reported request completion. The process manager reaped a remaining worker during teardown and nvidia-smi confirmed 0 MiB on device 6. No active job or persistent service. All 18 files, 16,371 IDs and references verified. Frozen grader v2.1 with SymPy 1.14.0. Initial status was archived in 40e784a. No stopping based on accuracy. Total new paid spend $0.00.

The P−L contrasts were +9.87 on MATH-500 and −6.62 on GSM8K, both supported. Neither fixed-exposure S−P contrast met the criterion. See [results](results.md) for intervals and missing-answer sensitivity. Replay from this directory with the two verify_numbers.py commands there. No GPU needed.

12-30-2026 20:42 CST -- [Light QA](light_qa.md) passed on 80f6dcf. The requested fallback reviewed Experiments 16 and 17 once. Final transcript in the preassigned local log. Replay launcher records the native sampling setting from the successful batch. No new model calls.
