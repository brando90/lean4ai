#!/bin/bash
# Run from Brando's Mac (it can ssh to both hosts). Copies Exp 04 predictions mercury2 -> skampere1 repo clone, analyzes, commits to main.
# Usage: bash finish_from_mac.sh   (safe to rerun; only copies preds, eval summaries, train metrics, adapters are NOT copied)
set -euo pipefail
E=experiments/04_h1_format_controlled_seed_replication_start_13Dec2026
ssh mercury2 'cd /lfs/mercury2/0/brando9/lean4ai_exp04/runs && grep -h CHAIN_DONE ../logs/lean_2M.log ../logs/nl_2M.log | wc -l' | grep -q '^2$' || { echo "chains not done"; exit 1; }
ssh mercury2 'cd /lfs/mercury2/0/brando9/lean4ai_exp04/runs && tar czf - */seed_4[34]/eval_boxed_instruction/preds_*.jsonl */seed_4[34]/eval_boxed_instruction/eval_summary.json $(ls */seed_4[34]/*.json 2>/dev/null)' \
  | ssh skampere1 "cd /lfs/skampere1/0/brando9/lean4ai_exp03/repo && git pull -q --ff-only && mkdir -p $E/results/runs && tar xzf - -C $E/results/runs && cd $E && /lfs/skampere1/0/brando9/lean4ai_exp03/venv/bin/python -W ignore analyze_exp04.py"
