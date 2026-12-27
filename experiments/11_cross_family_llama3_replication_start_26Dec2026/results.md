# Exp 11 — Cross-Family Replication on `NousResearch/Meta-Llama-3.1-8B`

**Status:** SUBMITTED / QUEUED on Sherlock L40S (`12-27-2026 01:32Z`, Slurm Job ID `57175952`; CPU data prep Job `57148818` `COMPLETED` in `8m16s`)
**Code / Prereg:** [`PREREG.md`](PREREG.md), [`prepare_llama_data.py`](prepare_llama_data.py), [`sherlock/prepare_llama_data_cpu.sbatch`](sherlock/prepare_llama_data_cpu.sbatch), [`sherlock/run_exp11_packed_single_job.sbatch`](sherlock/run_exp11_packed_single_job.sbatch)

## Cluster Note (`12-26-2026 19:12Z`)
- Sherlock `gpu` QOS (`MaxSubmitPU=100`) is currently at `100/100` from Brando's other active projects (`w3-w9`, `w3-w10`, `jr1-e14/15a/16`, `tdc_g1g2/g3`, `e29-stgate-s3/drgrpo-s3`). Per cluster etiquette, none of those jobs are touched.
- Data preparation (`prepare_llama_data_cpu.sbatch`) is dispatched on Sherlock `normal` CPU partition (`~18/2000` slots used).
- All 6 SFT cells + `base` eval + smoke test are packed into a single 1-slot L40S job (`run_exp11_packed_single_job.sbatch`, `-t 12:00:00`) so it launches as soon as `GPU_EXPANDED < 100` (needs only 1 slot instead of 7).
