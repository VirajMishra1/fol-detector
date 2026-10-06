#!/bin/bash
#SBATCH --job-name=fol-v2final
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-v2final-%j.out
#
# Normalizer v2 study, final run (docs/normalizer-v2-plan.md): llm_lf with the
# span-grounded v2 prompt on every test set, in one pass, with no prompt
# changes afterwards. Outputs go to results/v2_final/.
#
# Submit:  sbatch scripts/icds_normalizer_v2_final.slurm
# Submit:  sbatch scripts/icds_normalizer_dev.slurm

set -euo pipefail
mkdir -p results
MAIN_MODEL="Qwen/Qwen2.5-14B-Instruct"
PORT=8000
HOST="http://localhost:${PORT}"
echo "=== normalizer dev === node: $(hostname)"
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
        --gpu-memory-utilization 0.90 ${QUANT_FLAG} \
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


export FOL_LLM_PROMPT=v2
export FOL_RESULTS_DIR="${PROJECT_DIR}/results/v2_final"
mkdir -p "${FOL_RESULTS_DIR}"
echo "{\"prompt\": \"v2\", \"model\": \"${MAIN_MODEL}\", \"git\": \"$(git rev-parse HEAD)\", \"job\": \"${SLURM_JOB_ID:-local}\"}" \
    > "${FOL_RESULTS_DIR}/manifest.json"
HP="--max-train 3000 --max-test 300"

start_vllm "${MAIN_MODEL}"
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MAIN_MODEL}"
for SEED in 0 1 2 3 4; do
    echo "=== E2 deepset seed ${SEED} ==="
    "$PY" -m experiments.run e2 --data data/deepset.jsonl --seed ${SEED} ${COMMON} --detectors llm_lf || echo "[E2 d ${SEED} failed]"
    echo "=== E2/E3 hackaprompt seed ${SEED} ==="
    "$PY" -m experiments.run e2 --data data/hackaprompt.jsonl --seed ${SEED} ${HP} ${COMMON} --detectors llm_lf || echo "[E2 h ${SEED} failed]"
done
echo "=== E11 NotInject + authored hard benign ==="
"$PY" -m experiments.run e11 ${COMMON} --detectors llm_lf || echo "[E11 failed]"
echo "=== E12 unseen combinations ==="
"$PY" -m experiments.run e12 ${COMMON} --detectors llm_lf || echo "[E12 failed]"
echo "=== E5 obfuscation / translation ==="
"$PY" -m experiments.run e5 --data data/deepset.jsonl ${COMMON} --detectors llm_lf || echo "[E5 failed]"
echo "=== E1 paraphrase consistency ==="
"$PY" -m experiments.run e1 ${COMMON} || echo "[E1 failed]"
for X in opi injecagent; do
    echo "=== external: ${X} ==="
    "$PY" -m experiments.external ${X} --llm-model "${MAIN_MODEL}" --llm-host "${HOST}" || echo "[ext ${X} failed]"
done
echo "=== done: results/v2_final ==="
