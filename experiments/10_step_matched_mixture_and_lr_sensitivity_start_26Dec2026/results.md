# Exp 10 — Step-Matched Mixture & Learning-Rate Sensitivity (`lr=5e-6`)

**Status:** RUNNING (launched `12-26-2026` at `~19:15Z` on SNAP `mercury2.stanford.edu`, 4× RTX A4000 16GB pinned by UUID)
**Code / Prereg:** [`PREREG.md`](PREREG.md), [`train_exp10.py`](train_exp10.py), [`eval_exp10_boxed.py`](eval_exp10_boxed.py), [`snap/run_exp10_cell.sh`](snap/run_exp10_cell.sh)
**Commit:** `2083a1a` (code), `Qwen/Qwen3-4B-Base` (LoRA bf16, `r=16`, `alpha=32`), 3 seeds (`42, 43, 44`) per arm, frozen grader v2.1 (`sympy 1.13.1`).

## Live Worker Dispatch (`mercury2.stanford.edu`)

| Arm | Steps | LR | Data | GPU Index / UUID | Tmux Session |
|:--|:--|--:|:--|:--|:--|
| `mix_63steps` | 63 | `2e-5` | `/tmp/brando9_lean4ai_exp05/data/mix_2M.jsonl` | GPU 4 (`GPU-bf3ee2ff-4e0d-ee15-2c3d-109d6b729f1c`) | `exp10_12_gpu4` |
| `nl_1M_170steps` | 170 | `2e-5` | `/tmp/brando9_lean4ai_exp05/data/nl_1M.jsonl` | GPU 5 (`GPU-57095f96-4e72-a693-4f6b-e6a64287a3aa`) | `exp10_12_gpu5` |
| `lean_2M_lr5e6` | 124 | `5e-6` | `/lfs/mercury2/0/brando9/lean4ai_exp04/data_2M/lean_unfiltered.jsonl` | GPU 6 (`GPU-c1d20954-a0d3-0071-024a-722941972831`) | `exp10_12_gpu6` |
| `nl_2M_lr5e6` | 124 | `5e-6` | `/lfs/mercury2/0/brando9/lean4ai_exp04/data_2M/nl_math_control.jsonl` | GPU 7 (`GPU-ad340bcc-5ba4-cf96-39ee-de2ff56866fe`) | `exp10_12_gpu7` |

Results will be harvested, graded with `sympy 1.13.1`, and independently recomputed on Mac upon completion.
