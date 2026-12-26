#!/usr/bin/env bash
#SBATCH -p normal
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com,brandojazz@gmail.com
#SBATCH --job-name=exp11_l3_data
#SBATCH --output=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%j.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp11_llama3/logs/%x-%j.err

set -euo pipefail

WORK_DIR="${SCRATCH}/lean4ai_exp11_llama3"
REPO="${SCRATCH}/lean4ai_exp01/repo"
EXP11="${REPO}/experiments/11_cross_family_llama3_replication_start_26Dec2026"
MODEL="NousResearch/Meta-Llama-3.1-8B"

export HF_HOME="${HF_HOME:-/scratch/users/brando9/.huggingface}"
export TMPDIR="${WORK_DIR}/tmp"
export TOKENIZERS_PARALLELISM=false
mkdir -p "${WORK_DIR}/data" "${WORK_DIR}/logs" "${TMPDIR}"

source "${SCRATCH}/lean4ai_exp01/venv/bin/activate"

if [ ! -f "${WORK_DIR}/data/data_manifest_llama3.json" ]; then
  python3 "${EXP11}/prepare_llama_data.py" --out-dir "${WORK_DIR}/data" --model "${MODEL}"
fi
echo "$(date) EXP11_CPU_DATA_PREP_DONE"
