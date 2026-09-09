#!/bin/bash
# One-time ICDS environment setup. Run this ONCE after cloning the repo.
# Usage:  bash scripts/icds_setup.sh
#
# What it does:
#   1. Creates a conda env at <repo>/.conda_envs/fol with Python 3.11
#   2. Installs vLLM (for serving models) and all project deps
#   3. Fetches the deepset dataset so jobs can start immediately
#
# IMPORTANT: run this with the repo checked out under /scratch (or another
# large filesystem), not under /storage/home — home quota on ROAR Collab is
# only ~16 GB, and the conda env + pip cache + HF model cache together need
# tens of GB. This script places all caches under the repo directory itself,
# so as long as the repo lives on scratch, everything does.

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_PREFIX="${PROJECT_DIR}/.conda_envs/fol"
PYTHON_VERSION="3.11"

echo "=== FOL detector — ICDS setup ==="
echo "node: $(hostname)"
echo "project dir: ${PROJECT_DIR}"

case "${PROJECT_DIR}" in
    /storage/home/*)
        echo "WARNING: repo is under /storage/home (small quota)."
        echo "Recommended: clone into /scratch/\$USER instead." ;;
esac

# Caches — kept inside the repo so they live wherever the repo lives (scratch).
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
export CONDA_PKGS_DIRS="${PROJECT_DIR}/.cache/conda/pkgs"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${CONDA_PKGS_DIRS}"

# Redirecting HF_HOME above orphans any token from the default location
# (~/.cache/huggingface/token) — huggingface_hub only looks under $HF_HOME.
# Copy it in if present, so gated models/datasets (Prompt-Guard, HackAPrompt)
# still authenticate correctly.
if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
    echo "Copied HF token from ~/.cache/huggingface/token into \$HF_HOME."
fi

# Load modules (ROAR Collab). miniforge gives a modern conda/mamba; the old
# `anaconda3` module on this cluster ships conda 4.10, which is unreliable
# for solving a fresh Python 3.11 + vLLM environment.
module load miniforge 2>/dev/null || true
module load cuda 2>/dev/null || true

# Create env at an explicit prefix if it doesn't exist
if [ ! -d "${ENV_PREFIX}" ]; then
    echo "Creating conda env at ${ENV_PREFIX} with Python ${PYTHON_VERSION} ..."
    conda create -y -p "${ENV_PREFIX}" python="${PYTHON_VERSION}"
fi

conda activate "${ENV_PREFIX}"

echo "Python: $(python --version)"

# Install vLLM (GPU build, CUDA 12.x)
echo "Installing vLLM ..."
pip install vllm --quiet

# Install project with all optional deps
echo "Installing fol-detector + deps ..."
pip install -e "${PROJECT_DIR}[all]" --quiet

# Fetch deepset dataset (546 examples, ~1 MB)
echo "Fetching deepset/prompt-injections dataset ..."
python -m fol_detector.fetch_data --dataset deepset

# Optionally fetch hackaprompt (large — needed for E3/E4/E9; the
# icds_e3_e4_e9.slurm job also fetches it automatically if missing)
echo "Fetching HackAPrompt dataset (needed for E3/E9) ..."
python -m fol_detector.fetch_data --dataset hackaprompt || \
    echo "  (skipped/failed — icds_e3_e4_e9.slurm will retry on the compute node)"

echo ""
echo "=== Setup complete. Submit jobs with: ==="
echo "  sbatch scripts/icds_e2_e8.slurm          # core comparison + size ladder (7B/14B/32B-AWQ)"
echo "  sbatch scripts/icds_e5.slurm             # obfuscation + hard-benign rerun"
echo "  sbatch scripts/icds_e3_e4_e9.slurm       # HackAPrompt + family + cross-dataset"
echo "  sbatch scripts/icds_e1_e7_e10.slurm      # consistency + task-relative + schema ablation"
echo "  sbatch scripts/icds_e6.slurm             # adaptive attacker (needs manual validation)"
echo ""
echo "Override model:  MODELS=\"Qwen/Qwen2.5-14B-Instruct\" sbatch scripts/icds_e2_e8.slurm"
echo "Env prefix: ${ENV_PREFIX}"
echo "HF cache:   ${HF_HOME}"
