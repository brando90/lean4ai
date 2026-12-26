#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 12:00:00
#SBATCH --requeue
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp11_l3_pack
#SBATCH --output=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%j.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%j.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp11_llama3"
REPO="${SCRATCH}/lean4ai_exp01/repo"
EXP05="${REPO}/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026"
EXP11="${REPO}/experiments/11_cross_family_llama3_replication_start_26Dec2026"
MODEL="NousResearch/Meta-Llama-3.1-8B"

export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TMPDIR="${WORK_DIR}/tmp"
export TOKENIZERS_PARALLELISM=false
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p "${WORK_DIR}/data" "${WORK_DIR}/runs/base/eval_boxed_instruction" "${WORK_DIR}/runs/base/eval_mmlu" "${WORK_DIR}/logs" "${TMPDIR}"

source "${SCRATCH}/lean4ai_exp01/venv/bin/activate"

if [ ! -f "${WORK_DIR}/data/data_manifest_llama3.json" ]; then
  python3 "${EXP11}/prepare_llama_data.py" --out-dir "${WORK_DIR}/data" --model "${MODEL}"
fi

# 2-step smoke test to verify bf16 LoRA fits cleanly on L40S 48GB
if [ ! -f "${WORK_DIR}/SMOKE_PASSED" ]; then
  python3 "${EXP05}/train_exp05.py" \
    --train-jsonl "${WORK_DIR}/data/nl_math_control.jsonl" \
    --output-dir "${WORK_DIR}/smoke_test" \
    --arm nl_math_control --seed 42 --model "${MODEL}" --smoke
  rm -rf "${WORK_DIR}/smoke_test"
  touch "${WORK_DIR}/SMOKE_PASSED"
  echo "$(date) LLAMA3_SMOKE_PASSED"
fi

if [ ! -f "${WORK_DIR}/runs/base/eval_boxed_instruction/CELL_DONE" ]; then
  python3 "${EXP05}/eval_exp05_boxed.py" --arm base --model "${MODEL}" \
    --output-dir "${WORK_DIR}/runs/base/eval_boxed_instruction" --batch-size 8
fi

if [ ! -f "${WORK_DIR}/runs/base/eval_mmlu/MMLU_DONE" ]; then
  python3 "${EXP05}/eval_mmlu.py" --arm base --seed none --model "${MODEL}" \
    --output-dir "${WORK_DIR}/runs/base/eval_mmlu"
fi
echo "$(date) EXP11_BASE_DONE"

MATCHED_STEPS=$(python3 -c "import json; print(json.load(open('${WORK_DIR}/data/data_manifest_llama3.json'))['matched_global_step'])")

for ENTRY in \
  "nl_math_control:42:" \
  "nl_math_control:43:" \
  "nl_math_control:44:" \
  "lean_unfiltered:42:--max-steps ${MATCHED_STEPS}" \
  "lean_unfiltered:43:--max-steps ${MATCHED_STEPS}" \
  "lean_unfiltered:44:--max-steps ${MATCHED_STEPS}"; do
  IFS=':' read -r ARM SEED EXTRA <<< "${ENTRY}"
  OUT="${WORK_DIR}/runs/${ARM}/seed_${SEED}"
  mkdir -p "${OUT}/eval_boxed_instruction" "${OUT}/eval_mmlu"

  if [ ! -f "${OUT}/TRAIN_DONE" ]; then
    # shellcheck disable=SC2086
    python3 "${EXP05}/train_exp05.py" \
      --train-jsonl "${WORK_DIR}/data/${ARM}.jsonl" \
      --output-dir "${OUT}" \
      --arm "${ARM}" \
      --seed "${SEED}" \
      --model "${MODEL}" \
      ${EXTRA}
  fi
  rm -rf "${OUT}/trainer"

  if [ ! -f "${OUT}/eval_boxed_instruction/CELL_DONE" ]; then
    python3 "${EXP05}/eval_exp05_boxed.py" --arm "${ARM}" --seed "${SEED}" \
      --model "${MODEL}" --adapter "${OUT}/adapter" \
      --output-dir "${OUT}/eval_boxed_instruction" --batch-size 8
  fi

  if [ ! -f "${OUT}/eval_mmlu/MMLU_DONE" ]; then
    python3 "${EXP05}/eval_mmlu.py" --arm "${ARM}" --seed "${SEED}" \
      --model "${MODEL}" --adapter "${OUT}/adapter" \
      --output-dir "${OUT}/eval_mmlu"
  fi
  echo "$(date) EXP11_CELL_DONE ${ARM} seed=${SEED}"
done
echo "$(date) EXP11_ALL_DONE"
