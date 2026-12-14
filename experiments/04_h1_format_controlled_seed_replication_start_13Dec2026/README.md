# Experiment 04: H1 under a format-controlled eval, 3-seed replication (12-13-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/README.md>

**TLDR:** Adds seeds 43 and 44 to the Exp 03 2M-token Lean vs NL follow-up, evaluates with the instructed-boxed prompt, regrades with a fixed grader (grader v2), and applies Exp 01's H1 rule to that format-controlled eval. Benchmark scores only; no Lean check; no DT. Plan frozen in [PREREG.md](PREREG.md); design consensus in [decisions/design_consensus.md](decisions/design_consensus.md).

## Files

- [PREREG.md](PREREG.md): frozen hypothesis, cells, grader, decision rules (written before launch).
- [decisions/design_consensus.md](decisions/design_consensus.md): the brief sent to Cursor and Gemini and how consensus was reached.
- [grader_v2.py](grader_v2.py) and [tests/test_grader_v2.py](tests/test_grader_v2.py): tuple-aware, percent-aware grader on top of Exp 01's.
- [snap/run_chain.sh](snap/run_chain.sh): per-GPU chain (train with Exp 01 train_sft.py, then Exp 03 instructed eval) for seeds 43 then 44.

## Status (12-13-2026 23:20 PST)

| Step | Status |
|---|---|
| Prereg + grader v2 | committed 6d13b74 before launch; grader v2.1 amendment eadf5ce (before any seed 43/44 prediction) |
| lean_2M seeds 43 then 44 | RUNNING, SNAP mercury2 GPU 8 (UUID GPU-6ca80fde...), chain PID 2296005, log /lfs/mercury2/0/brando9/lean4ai_exp04/logs/lean_2M.log; started 23:06 PST |
| nl_2M seeds 43 then 44 | RUNNING, SNAP mercury2 GPU 9 (UUID GPU-c5e6f79d...), chain PID 2296006, log /lfs/mercury2/0/brando9/lean4ai_exp04/logs/nl_2M.log; started 23:06 PST |
| Regrade of the 12 saved Exp 03 prediction files (v1 vs v2.1) | DONE: results/regrade_v1_v2_exp03.json |
| analyze_exp04.py | committed; pipeline-checked on a fixture that reuses seed 42 as 43/44 (degenerate sd = 0, not a result) |
| Analysis + mega-QA | after both chains print CHAIN_DONE |

Training is ~50 min per cell on the A4000; the instructed eval (MATH-500 + GSM8K, batch 16) is expected to take ~2-3 h per cell, so each chain should finish around 05:00-07:00 PST 12-14.
Finish: `bash snap/finish_from_mac.sh` from the Mac, then independent recompute + Cursor/Gemini QA, then results.md.
