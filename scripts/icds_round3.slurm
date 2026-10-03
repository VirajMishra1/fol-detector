#!/bin/bash
#SBATCH --job-name=fol-round3
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-round3-%j.out
#
# Round 3, part 1 — the cheap items of progress report Sections 17.1-17.2
# that need no advisor approval:
#   17.1 items 2-4  E5 rerun: clean Chinese subsets (data/e5_zh_quality.json),
#                   benign translated control, --max-model-len 8192 (removes
#                   the 2 context fallbacks), per-example predictions,
#                   Prompt Guard added.
#   17.2 item 1     E1 with a distinct paraphraser: Llama-3.1-8B paraphrases,
#                   Qwen2.5-14B normalizes; failed paraphrases dropped and counted.
#   17.2 item 2     E2 on seeds 1-4 (seed 0 = the round-2 rerun, job 55911812).
#   17.2 item 8     E3 auto-paraphrase arm + robustness ratio (Llama-3.1-8B
#                   paraphrases of the 140 HackAPrompt test attacks).
# 8192 context is used for every Qwen step; any input that fit in 4096 is
# scored identically (greedy decoding), so seeds 1-4 stay comparable to seed 0.
#
# Submit:  sbatch scripts/icds_round3.slurm

set -euo pipefail
mkdir -p results

MAIN_MODEL="${MAIN_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== round 3 (part 1) cluster run ==="
echo "main model: ${MAIN_MODEL}  node: $(hostname)"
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

for f in data/deepset.jsonl data/hackaprompt.jsonl data/e4_family_labels.jsonl \
         data/e5_translations.jsonl data/e5_zh_quality.json; do
    [ -f "$f" ] || { echo "missing $f — build it on the login node first (see scripts/build_*.py)"; exit 1; }
done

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

# Per-model copies so later models don't overwrite earlier results.
tag_results() {
    local TAG="$1"; shift
    for base in "$@"; do
        for ext in json md jsonl; do
            if [ -f "results/${base}.${ext}" ]; then cp "results/${base}.${ext}" "results/${base}_${TAG}.${ext}"; fi
        done
    done
    return 0
}

# E5 benign translated control: the English benign test inputs, translated
# by the same MT systems as the attacks (on the GPU, before vLLM claims it).
# The attack translations (data/e5_translations.jsonl) are NOT rebuilt: the
# manual quality check in data/e5_zh_quality.json refers to that exact file.
echo "=== building E5 benign translations ==="
HF_HUB_OFFLINE=1 "$PY" scripts/build_e5_translations.py --benign || echo "[benign translation failed]"

# --- Phase 1: Llama-3.1-8B writes the paraphrases ---------------------------
PARA_MODEL="meta-llama/Llama-3.1-8B-Instruct"
if start_vllm "${PARA_MODEL}"; then
    echo "=== paraphrases for E1 (Llama-3.1-8B) ==="
    "$PY" -m experiments.paraphrase e1 --llm-model "${PARA_MODEL}" --llm-host "${HOST}" || echo "[E1 paraphrase failed]"
    echo "=== paraphrases for E3 auto arm (Llama-3.1-8B) ==="
    "$PY" -m experiments.paraphrase e3 --llm-model "${PARA_MODEL}" --llm-host "${HOST}" || echo "[E3 paraphrase failed]"
fi
stop_vllm

# --- Phase 2: Qwen2.5-14B normalizes ----------------------------------------
start_vllm "${MAIN_MODEL}"
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MAIN_MODEL}"
SIX="keyword,rule_lf,embedding,protectai,prompt_guard,llm_lf"
SEVEN="${SIX},hybrid"

echo "=== E1 consistency, distinct paraphraser ==="
"$PY" -m experiments.run e1 ${COMMON} || echo "[E1 failed]"

echo "=== E3 auto-paraphrase arm + robustness ratio ==="
"$PY" -m experiments.run e3auto --data data/hackaprompt.jsonl --max-train 3000 --max-test 300 \
    ${COMMON} --detectors ${SIX} || echo "[E3 auto failed]"

echo "=== E5 obfuscation + translation (clean subsets, benign controls) ==="
"$PY" -m experiments.run e5 --data data/deepset.jsonl ${COMMON} --detectors ${SIX} || echo "[E5 failed]"

for SEED in 1 2 3 4; do
    echo "=== E2 deepset, seed ${SEED} ==="
    "$PY" -m experiments.run e2 --data data/deepset.jsonl --seed ${SEED} ${COMMON} \
        --detectors ${SEVEN} || echo "[E2 deepset seed ${SEED} failed]"
    echo "=== E2 hackaprompt, seed ${SEED} ==="
    "$PY" -m experiments.run e2 --data data/hackaprompt.jsonl --seed ${SEED} ${COMMON} \
        --detectors ${SEVEN} --max-train 3000 --max-test 300 || echo "[E2 hackaprompt seed ${SEED} failed]"
done
stop_vllm

echo "=== done ==="
