#!/bin/bash
#SBATCH --job-name=fol-e2-e8
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=results/slurm-e2-e8-%j.out
#
# E2 (six-detector comparison) + E8 (size ablation ladder) on deepset.
# Runs llm_lf at each model size by restarting vLLM.
#
# Submit:  sbatch scripts/icds_e2_e8.slurm
# Override models:  MODELS="Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct" \
#                   sbatch scripts/icds_e2_e8.slurm

set -euo pipefail
mkdir -p results

# Default ladder: 7B -> 14B -> 32B (small baselines already done locally)
MODELS="${MODELS:-Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen2.5-14B-Instruct,Qwen/Qwen2.5-32B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== E2 + E8 cluster run ==="
echo "models: ${MODELS}"
echo "node:   $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

module load anaconda3 2>/dev/null || true
module load cuda 2>/dev/null || true
source activate fol 2>/dev/null || conda activate fol 2>/dev/null || true

# Helper: start vLLM for a given model, wait for it, run callback, then kill.
run_with_vllm() {
    local MODEL="$1"; shift
    local MAX_LEN="${2:-4096}"
    echo ""
    echo "--- starting vLLM: ${MODEL} ---"
    python -m vllm.entrypoints.openai.api_server \
        --model "${MODEL}" --port "${PORT}" \
        --max-model-len "${MAX_LEN}" --dtype auto \
        > "results/vllm-${SLURM_JOB_ID:-local}-${MODEL##*/}.log" 2>&1 &
    local VLLM_PID=$!
    trap "kill ${VLLM_PID} 2>/dev/null || true" RETURN

    echo "waiting for vLLM ..."
    for i in $(seq 1 120); do
        if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
            echo "vLLM ready (${i}0s)"; break; fi
        sleep 10
        kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; return 1; }
    done

    # Run all experiments that need this model
    COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"

    echo "=== E2 on deepset ==="
    python -m experiments.run e2 --data data/deepset.jsonl ${COMMON} || true
    cp results/e2_comparison_deepset.json "results/e2_deepset_${MODEL##*/}.json" 2>/dev/null || true
    cp results/e2_comparison_deepset.md   "results/e2_deepset_${MODEL##*/}.md"   2>/dev/null || true

    echo "=== E2 on hackaprompt (if available) ==="
    if [ -f data/hackaprompt.jsonl ]; then
        python -m experiments.run e2 --data data/hackaprompt.jsonl ${COMMON} || true
        cp results/e2_comparison_hackaprompt.json "results/e2_hackaprompt_${MODEL##*/}.json" 2>/dev/null || true
    fi

    echo "=== E12 unseen combos ==="
    python -m experiments.run e12 ${COMMON} || true
    cp results/e12_unseen_combos.json "results/e12_${MODEL##*/}.json" 2>/dev/null || true

    kill ${VLLM_PID} 2>/dev/null || true
    sleep 5  # let GPU memory free before next model
}

# Run each model in the ladder
IFS=',' read -ra MODEL_LIST <<< "${MODELS}"
for MODEL in "${MODEL_LIST[@]}"; do
    run_with_vllm "${MODEL}" 4096
done

# E8: collect per-model F1 into one table.
# Each model's E2 result already has the llm_lf row; e8_modelsize.py
# reads a list of model ids and hits one endpoint — run it against the
# last (largest) model in the ladder just for the size-ladder table.
LAST_MODEL="${MODEL_LIST[-1]}"
echo ""
echo "=== E8 size-ladder table ==="
python -m vllm.entrypoints.openai.api_server \
    --model "${LAST_MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
    > "results/vllm-${SLURM_JOB_ID:-local}-e8.log" 2>&1 &
E8_PID=$!
trap "kill ${E8_PID} 2>/dev/null || true" EXIT
for i in $(seq 1 120); do
    curl -sf "${HOST}/v1/models" >/dev/null 2>&1 && break; sleep 10
done
python -m experiments.e8_modelsize \
    --data data/deepset.jsonl --host "${HOST}" \
    --models "${MODELS}" || true
kill ${E8_PID} 2>/dev/null || true

echo ""
echo "=== done — results in results/ ==="
