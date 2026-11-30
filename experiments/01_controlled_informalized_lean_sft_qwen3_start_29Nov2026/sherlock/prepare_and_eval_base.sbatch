#!/usr/bin/env bash
#SBATCH -p gpu
#SBATCH --constraint=GPU_SKU:L40S
#SBATCH -G 1
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-06:00:00
#SBATCH --requeue
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
#SBATCH --job-name=exp01_prep
#SBATCH --output=/scratch/users/%u/lean4ai_exp01/logs/%x-%j.out
#SBATCH --error=/scratch/users/%u/lean4ai_exp01/logs/%x-%j.err

set -euo pipefail

EXP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="${SCRATCH}/lean4ai_exp01"
mkdir -p "${ROOT}/logs" "${ROOT}/runs/base" "${EXP_DIR}/data"
# shellcheck disable=SC1091
source "${ROOT}/venv/bin/activate"
export HF_HOME="${HF_HOME:-${SCRATCH}/.huggingface}"
export TOKENIZERS_PARALLELISM=false
cd "${EXP_DIR}"

python3 prepare_data.py --output-dir "${EXP_DIR}/data" --target-tokens 8000000
python3 eval_math.py \
  --arm base \
  --model Qwen/Qwen3-4B-Base \
  --output-dir "${ROOT}/runs/base"
