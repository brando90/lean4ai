#!/usr/bin/env bash
set -euo pipefail

if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH is not set" >&2
  exit 1
fi

VENV="${SCRATCH}/lean4ai_exp01/venv"
python3 -m venv "${VENV}"
# shellcheck disable=SC1091
source "${VENV}/bin/activate"
python -m pip install --upgrade pip
python -m pip install torch transformers peft datasets accelerate safetensors sympy
echo "venv ready at ${VENV}"
