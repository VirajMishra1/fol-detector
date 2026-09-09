#!/bin/bash
#SBATCH --job-name=fol-e3-e4-e9
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-e3-e4-e9-%j.out
#
# E3: HackAPrompt reword robustness
# E4: attack-family recall breakdown
# E9: cross-dataset generalization (deepset -> hackaprompt, hackaprompt -> deepset)
#
# Requires hackaprompt.jsonl — run setup.sh first and uncomment the hackaprompt line.
# Submit:  sbatch scripts/icds_e3_e4_e9.slurm

set -euo pipefail
mkdir -p results

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== E3 / E4 / E9 cluster run ==="
echo "model: ${MODEL}  node: $(hostname)"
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

# Fetch hackaprompt if missing
if [ ! -f data/hackaprompt.jsonl ]; then
    echo "Fetching hackaprompt dataset ..."
    python -m fol_detector.fetch_data --dataset hackaprompt
fi

echo "starting vLLM ..."
python -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    --gpu-memory-utilization 0.90 \
    > "results/vllm-${SLURM_JOB_ID:-local}-e3e4e9.log" 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

for i in $(seq 1 120); do
    curl -sf "${HOST}/v1/models" >/dev/null 2>&1 && echo "vLLM ready (${i}0s)" && break
    sleep 10
    kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; exit 1; }
done

COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"

echo "=== E3 HackAPrompt reword robustness ==="
python -m experiments.run e3 --data data/hackaprompt.jsonl ${COMMON} || true

echo "=== E4 attack-family breakdown (deepset) ==="
python -m experiments.run e4 --data data/deepset.jsonl ${COMMON} || true

echo "=== E9 cross-dataset: train=deepset test=hackaprompt ==="
# e9 always writes results/e9_cross_dataset.{json,md} regardless of direction,
# so rename immediately or the second direction below overwrites it.
python -m experiments.run e9 \
    --train data/deepset.jsonl --test data/hackaprompt.jsonl ${COMMON} || true
mv results/e9_cross_dataset.json results/e9_deep2hack.json 2>/dev/null || true
mv results/e9_cross_dataset.md   results/e9_deep2hack.md   2>/dev/null || true

echo "=== E9 cross-dataset: train=hackaprompt test=deepset ==="
python -m experiments.run e9 \
    --train data/hackaprompt.jsonl --test data/deepset.jsonl ${COMMON} || true
mv results/e9_cross_dataset.json results/e9_hack2deep.json 2>/dev/null || true
mv results/e9_cross_dataset.md   results/e9_hack2deep.md   2>/dev/null || true

echo "=== done ==="
