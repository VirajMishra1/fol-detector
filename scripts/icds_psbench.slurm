#!/bin/bash
#SBATCH --job-name=fol-psbench
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=02:30:00
#SBATCH --output=results/slurm-psbench-%j.out
#
# PromptSleuth-Bench head-to-head (Easy/Medium/Hard, full), v1 all detectors + v2 llm_lf only
#
# Submit:  sbatch scripts/icds_psbench.slurm

set -euo pipefail
mkdir -p results
MAIN_MODEL="Qwen/Qwen2.5-14B-Instruct"
PORT=8000
HOST="http://localhost:${PORT}"
echo "=== psbench === node: $(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true

PROJECT_DIR="$(pwd)"
export HF_HOME="${PROJECT_DIR}/.cache/huggingface"
export HF_HUB_CACHE="${HF_HOME}/hub"
export PIP_CACHE_DIR="${PROJECT_DIR}/.cache/pip"
# Per-job flashinfer JIT cache — see scripts/icds_e5.slurm for the NFS
# "Stale file handle" race this avoids.
export FLASHINFER_WORKSPACE_BASE="${PROJECT_DIR}/.cache/flashinfer-${SLURM_JOB_ID:-local}"
mkdir -p "${HF_HOME}" "${PIP_CACHE_DIR}" "${FLASHINFER_WORKSPACE_BASE}"

# See scripts/icds_setup.sh: redirecting HF_HOME orphans the default token.
if [ -f "${HOME}/.cache/huggingface/token" ] && [ ! -f "${HF_HOME}/token" ]; then
    cp "${HOME}/.cache/huggingface/token" "${HF_HOME}/token"
    chmod 600 "${HF_HOME}/token"
fi

module load cuda 2>/dev/null || true

# Point at the env directly instead of conda activate — see
# scripts/icds_e2_e8.slurm for the Lmod reload hang this avoids.
CONDA_ENV_DIR="${PROJECT_DIR}/.conda_envs/fol"
export PATH="${CONDA_ENV_DIR}/bin:${PATH}"
export CONDA_PREFIX="${CONDA_ENV_DIR}"
export LD_LIBRARY_PATH="${CONDA_ENV_DIR}/lib:${LD_LIBRARY_PATH:-}"
PY="${CONDA_ENV_DIR}/bin/python"
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=8
export MKL_NUM_THREADS=8
export OPENBLAS_NUM_THREADS=8
export TOKENIZERS_PARALLELISM=false
PSBENCH_PHASE="${PSBENCH_PHASE:-all}"
PSBENCH_LEVELS="${PSBENCH_LEVELS:-easy medium hard}"
case "${PSBENCH_PHASE}" in all|v1|v2) ;; *) echo "Invalid PSBENCH_PHASE"; exit 1 ;; esac


VLLM_PID=""
start_vllm() {
    local MODEL="$1"
    local QUANT_FLAG=""
    case "${MODEL}" in
        *AWQ*|*awq*) QUANT_FLAG="--quantization awq" ;;
    esac
    echo ""
    echo "--- starting vLLM: ${MODEL} ---"
    "$PY" -m vllm.entrypoints.openai.api_server \
        --model "${MODEL}" --port "${PORT}" --max-model-len 8192 --dtype auto \
        --gpu-memory-utilization 0.70 ${QUANT_FLAG} \
        > "results/vllm-${SLURM_JOB_ID:-local}-${MODEL##*/}.log" 2>&1 &
    VLLM_PID=$!
    for i in $(seq 1 120); do
        if curl -sf "${HOST}/v1/models" >/dev/null 2>&1; then
            # /v1/models answers before inference is really up — probe a
            # real completion (see scripts/icds_e5.slurm).
            PROBE=$(curl -sf -m 30 -X POST "${HOST}/v1/chat/completions" \
                -H "Content-Type: application/json" \
                -d "{\"model\":\"${MODEL}\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" 2>/dev/null || true)
            if echo "${PROBE}" | grep -q '"choices"'; then
                echo "vLLM ready (${i}0s)"; return 0
            fi
        fi
        sleep 10
        kill -0 ${VLLM_PID} 2>/dev/null || { echo "vLLM died"; return 1; }
    done
    echo "vLLM never became ready"; return 1
}
stop_vllm() {
    if [ -n "${VLLM_PID}" ]; then
        kill ${VLLM_PID} 2>/dev/null || true
        wait ${VLLM_PID} 2>/dev/null || true
        VLLM_PID=""
        sleep 5  # let GPU memory free before the next model
    fi
    return 0
}
trap stop_vllm EXIT


start_vllm "${MAIN_MODEL}"
if [ "${PSBENCH_PHASE}" != "v2" ]; then
    echo "=== psbench v1 (headline): all detectors $(date) ==="
    "$PY" -m experiments.external psbench --resume --baseline-device cuda \
        --levels ${PSBENCH_LEVELS} --llm-model "${MAIN_MODEL}" --llm-host "${HOST}"
fi
if [ "${PSBENCH_PHASE}" != "v1" ]; then
    echo "=== psbench v2 normalizer: llm_lf only $(date) ==="
    mkdir -p results/v2_final
    FOL_LLM_PROMPT=v2 FOL_RESULTS_DIR=results/v2_final "$PY" -m experiments.external psbench --resume --c0-only \
        --levels ${PSBENCH_LEVELS} --llm-model "${MAIN_MODEL}" --llm-host "${HOST}"
fi
echo "=== done $(date): results/ext_promptsleuth_*.md, results/v2_final/ext_promptsleuth_*.md ==="
