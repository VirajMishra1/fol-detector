#!/bin/bash
#SBATCH --job-name=fol-normalize
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-%j.out

# ICDS ROAR Collab job: run the LLM normalizer at scale with a larger model
# than the laptop can hold. Serves Qwen2.5-14B-Instruct via vLLM (an
# OpenAI-compatible endpoint) and points the experiment harness at it.
#
# Cost: A100 is ~0.0645 credits/GPU-hour (~$0.20/hr). A 2-hour job is ~0.13
# credits, so the full experiment matrix stays well inside the 3 free credits.
#
# Submit with:  sbatch scripts/icds_normalize.slurm
# Override the model:  MODEL=Qwen/Qwen2.5-32B-Instruct sbatch scripts/icds_normalize.slurm

set -euo pipefail

MODEL="${MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== FOL normalizer cluster run ==="
echo "model: ${MODEL}"
echo "node:  $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

# --- environment -----------------------------------------------------------
module load anaconda3 2>/dev/null || true
module load cuda 2>/dev/null || true
source activate fol 2>/dev/null || conda activate fol 2>/dev/null || true

# vLLM + our package must be installed in the 'fol' env:
#   pip install vllm && pip install -e ".[all]"

# --- start vLLM server in the background -----------------------------------
echo "starting vLLM server..."
python -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" \
    --port "${PORT}" \
    --max-model-len 4096 \
    --dtype auto \
    > results/vllm-${SLURM_JOB_ID:-local}.log 2>&1 &
VLLM_PID=$!
trap "kill ${VLLM_PID} 2>/dev/null || true" EXIT

# --- wait until the server answers -----------------------------------------
echo "waiting for vLLM to load ${MODEL} (can take a few minutes)..."
for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
        echo "vLLM is up after ${i}0s"
        break
    fi
    sleep 10
    if ! kill -0 ${VLLM_PID} 2>/dev/null; then
        echo "ERROR: vLLM process died. See results/vllm-*.log"
        exit 1
    fi
done

# --- run the experiments against the served model --------------------------
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"

for DS in deepset hackaprompt; do
    if [ -f "data/${DS}.jsonl" ]; then
        echo "=== E2 on ${DS} ==="
        python -m experiments.run e2 --data "data/${DS}.jsonl" ${COMMON} || true
        mv results/e2_comparison.md "results/e2_${DS}_${MODEL##*/}.md" 2>/dev/null || true
        mv results/e2_comparison.json "results/e2_${DS}_${MODEL##*/}.json" 2>/dev/null || true
    fi
done

echo "=== E5 obfuscation (deepset) ==="
python -m experiments.run e5 --data data/deepset.jsonl ${COMMON} || true

echo "=== E12 unseen combinations ==="
python -m experiments.run e12 ${COMMON} || true

echo "=== done. results in results/ ==="
