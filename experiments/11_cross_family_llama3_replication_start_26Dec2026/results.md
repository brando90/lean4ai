# Exp 11 — Cross-Family Replication on `NousResearch/Meta-Llama-3.1-8B`

**Status:** SUBMITTED / QUEUED on Sherlock L40S (`12-27-2026 01:32Z`, Slurm Job ID `57175952`; CPU data prep Job `57148818` `COMPLETED` in `8m16s`)
**Code / Prereg:** [`PREREG.md`](PREREG.md), [`prepare_llama_data.py`](prepare_llama_data.py), [`sherlock/prepare_llama_data_cpu.sbatch`](sherlock/prepare_llama_data_cpu.sbatch), [`sherlock/run_exp11_packed_single_job.sbatch`](sherlock/run_exp11_packed_single_job.sbatch)

## Cluster Note (`12-26-2026 19:12Z`)
- Sherlock `gpu` QOS (`MaxSubmitPU=100`) is currently at `100/100` from Brando's other active projects (`w3-w9`, `w3-w10`, `jr1-e14/15a/16`, `tdc_g1g2/g3`, `e29-stgate-s3/drgrpo-s3`). Per cluster etiquette, none of those jobs are touched.
- Data preparation (`prepare_llama_data_cpu.sbatch`) is dispatched on Sherlock `normal` CPU partition (`~18/2000` slots used).
- All 6 SFT cells + `base` eval + smoke test are packed into a single 1-slot L40S job (`run_exp11_packed_single_job.sbatch`, `-t 12:00:00`) so it launches as soon as `GPU_EXPANDED < 100` (needs only 1 slot instead of 7).

## Timeout note (`12-27-2026 17:30Z`, Slurm Job `57175952`)
- **Outcome:** `TIMEOUT` at 12:00:24 (`sanmi`, 1x L40S, 8 CPU, 64G), started `12-26 21:14 PST`, ended `12-27 09:14 PST`. TotalCPU 11:55 over 12:00 wall on 8 cores = ~12% CPU efficiency; MaxRSS ~48 GB of 64 GB.
- **Cause: not a hang, I/O stall or memory problem; the packed serial design needs more than 12 h.** Logs show steady progress to the end (training ~12 min per cell at ~5.6 s/it; each cell's boxed-instruction eval plus MMLU takes ~1.5-2 h). Low CPU efficiency is expected for a 1-GPU job that keeps 8 cores allocated. Memory was under the limit.
- **Completed before the limit (marker files on `/scratch/users/brando9/lean4ai_exp11_llama3`):** smoke test, `base` boxed + MMLU, `nl_math_control` seeds 42/43/44, `lean_unfiltered` seeds 42/43 (`EXP11_CELL_DONE` 09:11 for seed 43).
- **Lost:** `lean_unfiltered` seed 44 (killed mid-training; its `trainer/` dir is stale and the script removes it on resume).
- **Rerun:** Job `57227605` (`exp11_l3_pack`, same script, `-t 4:00:00`, submitted `12-27 09:19:55 PST`, pending on the L40S `gpu` QOS) was already submitted by the owning session. The script skips every cell with `TRAIN_DONE` / `CELL_DONE` / `MMLU_DONE`, so only `lean_unfiltered` seed 44 remains (~2 h). No duplicate submitted; settings unchanged.
