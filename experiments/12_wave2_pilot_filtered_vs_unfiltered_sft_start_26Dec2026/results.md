# Exp 12 — Wave 2 Mini-Scale 4-Arm Filtered vs. Unfiltered SFT Factorial

**Status:** RUNNING (queued immediately after Exp 10 on the same 4 SNAP `mercury2.stanford.edu` RTX A4000 16GB workers, `12-26-2026`)
**Code / Prereg:** [`PREREG.md`](PREREG.md), [`prepare_exp12_data.py`](prepare_exp12_data.py), [`analyze_exp12.py`](analyze_exp12.py), [`snap/run_exp12_cell.sh`](snap/run_exp12_cell.sh)
**Exact Shared Token Budget (verified on `mercury2`):** `33,303` tokens across all 4 arms (`60` steps, `lr=2e-5`, 3 seeds `42, 43, 44`, `Qwen/Qwen3-4B-Base`, LoRA bf16).

## Exact Token-Matched Data Manifest (`33,303` tokens per arm)

| Arm | Rows | Exact Tokens | SHA-256 (prefix) | GPU / Tmux Session |
|:--|--:|--:|:--|:--|
| `wave2_filtered_nlprompt` | 72 | 33,303 | `35ae605dc99c` | GPU 4 (`exp10_12_gpu4`) |
| `wave2_filtered_idprompt` | 167 | 33,303 | `d0766da5adcc` | GPU 5 (`exp10_12_gpu5`) |
| `leandojo_unfiltered_54k` | 120 | 33,303 | `3bfe58e162d2` | GPU 6 (`exp10_12_gpu6`) |
| `nl_math_54k` | 70 | 33,303 | `6f12c4de38cf` | GPU 7 (`exp10_12_gpu7`) |

Results will be harvested, graded with `sympy 1.13.1`, and independently recomputed on Mac upon completion.
