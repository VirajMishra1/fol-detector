#!/bin/bash
# One-time ICDS environment setup. Run this ONCE after cloning the repo.
# Usage:  bash scripts/icds_setup.sh
#
# What it does:
#   1. Creates a conda env 'fol' with Python 3.11
#   2. Installs vLLM (for serving models) and all project deps
#   3. Fetches the deepset dataset so jobs can start immediately

set -euo pipefail

ENV_NAME="fol"
PYTHON_VERSION="3.11"

echo "=== FOL detector — ICDS setup ==="
echo "node: $(hostname)"

# Load modules (ICDS ROAR Collab standard)
module load anaconda3 2>/dev/null || true
module load cuda 2>/dev/null || true

# Create env if it doesn't exist
if ! conda env list | grep -q "^${ENV_NAME} "; then
    echo "Creating conda env '${ENV_NAME}' with Python ${PYTHON_VERSION} ..."
    conda create -y -n "${ENV_NAME}" python="${PYTHON_VERSION}"
fi

# Activate
source activate "${ENV_NAME}" 2>/dev/null || conda activate "${ENV_NAME}"

echo "Python: $(python --version)"

# Install vLLM (GPU build, CUDA 12.x)
echo "Installing vLLM ..."
pip install vllm --quiet

# Install project with all optional deps
echo "Installing fol-detector + deps ..."
pip install -e ".[all]" --quiet

# Fetch deepset dataset (546 examples, ~1 MB)
echo "Fetching deepset/prompt-injections dataset ..."
python -m fol_detector.fetch_data --dataset deepset

# Optionally fetch hackaprompt (large — uncomment if needed for E3/E9)
# echo "Fetching hackaprompt dataset ..."
# python -m fol_detector.fetch_data --dataset hackaprompt

echo ""
echo "=== Setup complete. Submit jobs with: ==="
echo "  sbatch scripts/icds_e2_e8.slurm          # core comparison + size ladder"
echo "  sbatch scripts/icds_e5.slurm             # obfuscation"
echo "  sbatch scripts/icds_e3_e4_e9.slurm       # HackAPrompt + family + cross-dataset"
echo "  sbatch scripts/icds_e1_e10.slurm         # consistency + schema ablation"
echo "  sbatch scripts/icds_e7.slurm             # task-relative detection"
echo "  sbatch scripts/icds_e6.slurm             # adaptive attacker (needs manual validation)"
echo ""
echo "Override model:  MODEL=Qwen/Qwen2.5-32B-Instruct sbatch scripts/icds_e2_e8.slurm"
