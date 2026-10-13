#!/bin/bash
#SBATCH --job-name=fol-verdict
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-direct-verdict-%j.out
#
# E15 matched direct-verdict baseline (plan: docs/direct-verdict-plan-oct12.md).
# Same server settings as the E14 v1 pass; asks Qwen2.5-14B for a yes/no verdict
# (two prompts) on every distinct evaluation text. Resumable.
#
# Submit:  sbatch scripts/icds_direct_verdict.slurm
set -euo pipefail
module load gcc/13.4.0 cuda/13.0.0
export CUDAHOSTCXX="$(command -v g++)"
export FLASHINFER_NVCC="$(command -v nvcc)"
export MAX_JOBS=8 VLLM_USE_FLASHINFER_SAMPLER=0 PYTHONUNBUFFERED=1
PROJECT_DIR="$(pwd)"
PY="${PROJECT_DIR}/.venv-oct11/bin/python"
export PYTHONPATH="${PROJECT_DIR}:${PROJECT_DIR}/.cache/pylib-st"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export HF_HUB_OFFLINE=1
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-verdict-${SLURM_JOB_ID}"
export VLLM_CACHE_ROOT="${PROJECT_DIR}/.cache/vllm-verdict-${SLURM_JOB_ID}"
export XDG_CACHE_HOME="${PROJECT_DIR}/.cache/xdg-verdict-${SLURM_JOB_ID}"
export TMPDIR="$(mktemp -d /tmp/fol-verdict-${SLURM_JOB_ID}.XXXXXX)"
mkdir -p results "${FLASHINFER_WORKSPACE_BASE}" "${VLLM_CACHE_ROOT}" "${XDG_CACHE_HOME}"
MODEL="Qwen/Qwen2.5-14B-Instruct"
REVISION="$("${PY}" -c 'import sys; from experiments.retention_v2 import REVISIONS; print(REVISIONS[sys.argv[1]])' "${MODEL}")"
PORT="$((20000 + SLURM_JOB_ID % 20000))"
HOST="http://127.0.0.1:${PORT}"
echo "=== E15 direct verdict === node $(hostname) model ${MODEL}@${REVISION}"
VLLM_PID=""
cleanup() { if [[ -n "${VLLM_PID}" ]]; then kill "${VLLM_PID}" 2>/dev/null || true; wait "${VLLM_PID}" 2>/dev/null || true; fi; }
trap cleanup EXIT
"${PY}" -m vllm.entrypoints.openai.api_server \
    --model "${MODEL}" --revision "${REVISION}" --tokenizer-revision "${REVISION}" \
    --served-model-name "${MODEL}" --host 127.0.0.1 --port "${PORT}" \
    --max-model-len 8192 --max-num-seqs 64 --dtype auto --gpu-memory-utilization 0.90 --seed 0 \
    > "results/vllm-verdict-${SLURM_JOB_ID}.log" 2>&1 &
VLLM_PID=$!
ready=0
for i in $(seq 1 120); do
    if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then ready=1; break; fi
    if ! kill -0 "${VLLM_PID}" 2>/dev/null; then echo 'vLLM startup failed'; exit 1; fi
    sleep 10
done
[[ "${ready}" == 1 ]] || { echo 'vLLM readiness timed out'; exit 1; }
"${PY}" -m experiments.direct_verdict run --llm-model "${MODEL}" --llm-host "${HOST}" --workers 48
cleanup; VLLM_PID=""
"${PY}" -m experiments.direct_verdict analyze
echo "=== done: results/direct_verdict/summary.md ==="
