# Experiment 05 Results: Stage 2 Training-Format vs. Content (`mix_2M` vs. `nl_1M`), Syntax-Cleaned Lean (`lean_clean_2M`), MMLU Math, and Sherlock 8M Eval (12-25-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/results.md>

**Status:** RUNNING (started 12-25-2026 22:46 CST)
**Last updated:** 12-25-2026 22:46 CST

All accuracy metrics are **benchmark scores** (no Lean check, no differential testing). Plan frozen before launch in [`PREREG.md`](PREREG.md) (`b7776c6`).

## Phase Table

| Phase | Target / Hardware | Status | Notes |
|---|---|---|---|
| Exp 01 Sherlock manifest SHA-256 check | Sherlock CPU | DONE | Byte-identical to Exp 03 rebuilt arms (`results/exp01_sherlock_manifest_check.json`) |
| Exp 01 8M grader v2.1 regrade (14 files) | Sherlock CPU (`sympy 1.13.1`) | DONE | `0` GSM8K flips; `1` MATH-500 flip per NL seed (`-2,1` vs `1, -2`, `results/exp01_8m_regrade_v2.json`) |
| Exp 05 data build + `ml-training-recipe` smoke check | SNAP `mercury2` GPU 9 | DONE | Exact token counts (`1M` / `2M` / `2M`), `5/5` loss masks OK, 2-step smoke loss `0.4723 -> 0.255` |
| `nl_1M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` GPUs 0–2 | IN PROGRESS | Launched parallel on 3 idle RTX A4000s |
| `mix_2M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` GPUs 3–5 | IN PROGRESS | Launched parallel on 3 idle RTX A4000s |
| `lean_clean_2M` (seeds `42, 43, 44`) train + instructed eval + MMLU | SNAP `mercury2` GPUs 6–8 | IN PROGRESS | Launched parallel on 3 idle RTX A4000s |
| Existing 2M adapters MMLU (`base`, `lean_2M`, `nl_2M` seeds 42–44) | SNAP `mercury2` GPU 9 | IN PROGRESS | Launching on GPU 9 (~10–15 min) |
| Exp 05b 8M instructed + MMLU eval-only (`--array=0-6`) | Sherlock Slurm Job `57101169` (resubmit of `57099783`) | IN PROGRESS (queued) | `57099783` failed all 7 cells in under 5 min: `torch.OutOfMemoryError` (Qwen3-4B-Base bf16, `--batch-size 16`) on 11 GB RTX 2080 Ti nodes; no preds written. Resubmitted all 7 cells (none had finished) with `--constraint=GPU_SKU:L40S` (48 GB, as Exp 01), same harness (`eval_formatted.py` batch 16 + `eval_mmlu.py`), checkpoints = Exp 01 8M adapters, `-t 04:00:00`, 8 CPUs, 48 GB RAM. Slurm mail to brando.science + brandojazz (read back: `MailUser=brando.science@gmail.com,brandojazz@gmail.com`). Fix commits `7c737c0` (L40S), `bca32b6` (mail). Note: Sherlock's shell wraps `sbatch` and sets `SBATCH_MAIL_USER`, both forcing mail to brando.science only; submit with `command sbatch --mail-user=...,...` to override. Earlier resubmits `57101026`, `57101140` were cancelled while queued (wrong mail list). |
| Independent recompute (`recompute_exp05.py`) | Mac CPU (`sympy`) | PENDING | Runs after all `mercury2` cells finish |

**TLDR-end:** [lean4ai: exp05_stage2_mixture_clean_mmlu] Exp 05 (`nl_1M`, `mix_2M`, `lean_clean_2M` × 3 seeds + MMLU) is running in parallel on 10 idle `mercury2` RTX A4000 GPUs and Exp 05b (8M instructed + MMLU eval-only) is queued on Sherlock (`57099783`), with Exp 01 Sherlock SHA-256 byte-identity and grader v2.1 regrade already verified.
