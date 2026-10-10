#!/bin/bash
#SBATCH --job-name=fol-logic-literalfix
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --output=results/slurm-logic-literalfix-%j.out

set -euo pipefail
PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
export CUBLAS_WORKSPACE_CONFIG=:4096:8
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=8
module load cuda 2>/dev/null || true
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
"${CONDA_ENV_DIR}/bin/python" -m experiments.logic_training --output results/logic_training_dev1_literalfix
"${CONDA_ENV_DIR}/bin/python" -m experiments.logic_binding_probe --training results/logic_training_dev1_literalfix --output results/logic_binding_probe1_literalfix
"${CONDA_ENV_DIR}/bin/python" scripts/audit_logic_training.py --output results/logic_training_dev1_literalfix --bootstrap
