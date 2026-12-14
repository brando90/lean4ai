# Experiment 04: H1 under a format-controlled eval, 3-seed replication (12-13-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/README.md>

**TLDR:** Adds seeds 43 and 44 to the Exp 03 2M-token Lean vs NL follow-up, evaluates with the instructed-boxed prompt, regrades with a fixed grader (grader v2), and applies Exp 01's H1 rule to that format-controlled eval. Benchmark scores only; no Lean check; no DT. Plan frozen in [PREREG.md](PREREG.md); design consensus in [decisions/design_consensus.md](decisions/design_consensus.md).

## Files

- [PREREG.md](PREREG.md): frozen hypothesis, cells, grader, decision rules (written before launch).
- [decisions/design_consensus.md](decisions/design_consensus.md): the brief sent to Cursor and Gemini and how consensus was reached.
- [grader_v2.py](grader_v2.py) and [tests/test_grader_v2.py](tests/test_grader_v2.py): tuple-aware, percent-aware grader on top of Exp 01's.
- [snap/run_chain.sh](snap/run_chain.sh): per-GPU chain (train with Exp 01 train_sft.py, then Exp 03 instructed eval) for seeds 43 then 44.

## Status

| Step | Status |
|---|---|
| Prereg + grader v2 | committed before launch |
| lean_2M seeds 43, 44 | running on SNAP mercury2 (RTX A4000) |
| nl_2M seeds 43, 44 | running on SNAP mercury2 (RTX A4000) |
| Regrade of saved predictions (v1 vs v2) | CPU, see results |
| Analysis + mega-QA | after the GPU cells finish |
