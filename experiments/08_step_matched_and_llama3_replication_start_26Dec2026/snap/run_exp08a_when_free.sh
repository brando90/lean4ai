#!/usr/bin/env bash
# Polls mercury2 every 60s until 3 GPUs are genuinely idle (<500 MiB, <5% util),
# then launches Exp 08a (lean_124steps, seeds 42, 43, 44) in parallel on those 3 GPUs.
set -euo pipefail
W=/tmp/brando9_lean4ai_exp08a
SCRIPT=$W/repo/experiments/08_step_matched_and_llama3_replication_start_26Dec2026/snap/run_exp08a_cell.sh
mkdir -p "$W/logs"

echo "$(date) WAITER_START pid=$$ host=$(hostname -s)"
while true; do
  FREE_GPUS=($(nvidia-smi --query-gpu=uuid,memory.used,utilization.gpu --format=csv,noheader,nounits | awk -F', ' '$2 < 500 && $3 < 5 {print $1}'))
  if [ "${#FREE_GPUS[@]}" -ge 3 ]; then
    echo "$(date) FOUND ${#FREE_GPUS[@]} FREE GPUS: ${FREE_GPUS[0]} ${FREE_GPUS[1]} ${FREE_GPUS[2]}"
    nohup bash "$SCRIPT" 42 "${FREE_GPUS[0]}" > "$W/logs/seed42.log" 2>&1 < /dev/null &
    P42=$!
    nohup bash "$SCRIPT" 43 "${FREE_GPUS[1]}" > "$W/logs/seed43.log" 2>&1 < /dev/null &
    P43=$!
    nohup bash "$SCRIPT" 44 "${FREE_GPUS[2]}" > "$W/logs/seed44.log" 2>&1 < /dev/null &
    P44=$!
    echo "$(date) LAUNCHED seeds 42(PID=$P42) 43(PID=$P43) 44(PID=$P44)"
    wait $P42 $P43 $P44
    echo "$(date) ALL_EXP08A_CELLS_DONE"
    exit 0
  fi
  echo "$(date) waiting (free=${#FREE_GPUS[@]}/3)..."
  sleep 60
done
