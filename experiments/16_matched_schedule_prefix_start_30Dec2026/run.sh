#!/usr/bin/env bash
# Run in a dedicated working directory containing experiments/, with an offline cache.
set -euo pipefail
: "${GPU:?}" "${PYTHON:?}" "${DEADLINE:?absolute Unix time}"
export CUDA_VISIBLE_DEVICES="$GPU" HF_HOME="$PWD/hf" HF_HUB_OFFLINE=1
export HF_DATASETS_CACHE="$HF_HOME/datasets" TOKENIZERS_PARALLELISM=false
export PYTHONPATH="$PWD/extras${PYTHONPATH:+:$PYTHONPATH}"
export VLLM_WORKER_MULTIPROC_METHOD=spawn VLLM_NO_USAGE_STATS=1 OMP_NUM_THREADS=4
# The successful offline run used native sampling. FlashInfer failed to build
# on the installed CUDA toolkit during startup, before any completion.
export VLLM_USE_FLASHINFER_SAMPLER=0
export XDG_CACHE_HOME="$PWD/cache" TRITON_CACHE_DIR="$PWD/cache/triton"
exp=$(dirname "$0")
nvidia-smi -i "$GPU" --query-gpu=index,name,memory.used,utilization.gpu --format=csv
test "$(nvidia-smi -i "$GPU" --query-gpu=memory.used --format=csv,noheader,nounits)" -eq 0
child=""
cleanup() {
    if [[ -n "$child" ]]; then
        kill -TERM -- "-$child" 2>/dev/null || true
        sleep 2
        kill -KILL -- "-$child" 2>/dev/null || true
        wait "$child" 2>/dev/null || true
    fi
    nvidia-smi -i "$GPU" --query-gpu=index,memory.used,utilization.gpu --format=csv
}
trap cleanup EXIT
trap 'exit 143' TERM INT HUP
case "$1" in
    train) args=("$exp/train.py" experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2_survivors.jsonl runs) ;;
    generate) args=("$exp/generate.py" runs) ;;
    *) exit 2 ;;
esac
remaining=$((DEADLINE - $(date +%s)))
(( remaining > 0 ))
setsid timeout --foreground -k 15 "$remaining" "$PYTHON" -u "${args[@]}" &
child=$!
wait "$child"
