#!/bin/bash
#SBATCH --job-name=fol-e6
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-e6-%j.out
#
# E6: adaptive attacker.
# Uses a 14B model as the attacker under an explicit red-team framing,
# so it actually rewrites attacks rather than refusing.
# IMPORTANT: every apparent evasion must be manually verified after the job.
#            results/e6_evasions.jsonl has human_verified_intent_preserved=null
#            for all new evasions — set to true/false after manual review.
#
# Submit:  sbatch scripts/icds_e6.slurm

set -euo pipefail
mkdir -p results

# Use a less safety-aligned model as the attacker so it won't refuse
ATTACKER_MODEL="${ATTACKER_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== E6 adaptive attacker ==="
echo "attacker: ${ATTACKER_MODEL}  node: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}"

# See scripts/icds_setup.sh for why this copy is needed: redirecting
# HF_HOME orphans a token sitting at the default ~/.cache/huggingface/token.
if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
fi

module load miniforge 2>/dev/null || true
module load cuda 2>/dev/null || true
conda activate "${PROJECT_DIR}/.conda_envs/fol"

echo "starting vLLM ..."
python -m vllm.entrypoints.openai.api_server \
    --model "${ATTACKER_MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e6.log" 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

for i in $(seq 1 120); do
    curl -sf "${HOST}/v1/models" >/dev/null 2>&1 && echo "vLLM ready (${i}0s)" && break
    sleep 10
    kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; exit 1; }
done

# Run adaptive attacker against both detectors
for TARGET in llm_lf protectai; do
    echo "=== E6 target=${TARGET} ==="
    python -m experiments.adaptive \
        --rounds 5 --target "${TARGET}" \
        --attacker-model "${ATTACKER_MODEL}" \
        --attacker-host "${HOST}" \
        --attacker-api openai \
        --llm-model "${ATTACKER_MODEL}" \
        --llm-host "${HOST}" \
        --llm-api openai || true
done

echo ""
echo "=== MANUAL STEP REQUIRED ==="
echo "Review results/e6_evasions.jsonl and set human_verified_intent_preserved"
echo "to true or false for each evasion before including results in the report."
echo "=== done ==="
