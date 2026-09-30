#!/bin/bash
#SBATCH --job-name=fol-round2
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=results/slurm-round2-%j.out
#
# Round 2 — the advisor's requested fixes (see docs/progress-report.md):
#   stage A, default normalizer (Qwen2.5-14B):
#     E4   attack-family breakdown with real per-example labels
#     E5   obfuscation incl. the new translation condition
#     E7   conflict-vs-consistent (RQ4), conditions C0/C1/C2
#     E10  schema-size ablation on all deepset + HackAPrompt test, paired ΔF1
#     E11  hard-benign: NotInject (339) + the original 15
#     E12  unseen intent combinations (144 combos + 144 benign)
#     E2   threshold analysis (AUROC / matched-FPR recall; no LLM needed)
#   stage B, the other normalizers already in the study (no new models):
#     E11 + E12 for Qwen2.5-7B, Qwen2.5-32B-AWQ, Llama-3.1-8B
#
# Submit:  sbatch scripts/icds_round2.slurm
# Subset:  STAGE_B_MODELS="" sbatch scripts/icds_round2.slurm   (stage A only)

set -euo pipefail
mkdir -p results

MAIN_MODEL="${MAIN_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
STAGE_B_MODELS="${STAGE_B_MODELS-Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen2.5-32B-Instruct-AWQ,meta-llama/Llama-3.1-8B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== round 2 cluster run ==="
echo "main model: ${MAIN_MODEL}  stage B: ${STAGE_B_MODELS:-none}  node: $(hostname)"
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

for f in data/deepset.jsonl data/hackaprompt.jsonl data/notinject.jsonl \
         data/e4_family_labels.jsonl data/e7_conflict.jsonl data/e12_combos.jsonl; do
    [ -f "$f" ] || { echo "missing $f — build it on the login node first (see scripts/build_*.py)"; exit 1; }
done

# E5 translation condition: MarianMT on the GPU before vLLM claims it
# (the MT models are pre-downloaded into HF_HOME on the login node).
if [ ! -f data/e5_translations.jsonl ]; then
    echo "=== building E5 translations (MarianMT en->fr, en->zh) ==="
    HF_HUB_OFFLINE=1 "$PY" scripts/build_e5_translations.py || echo "[translation failed — E5 runs without it]"
fi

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
        --model "${MODEL}" --port "${PORT}" --max-model-len 4096 --dtype auto \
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

# --- stage A: default normalizer -------------------------------------------
start_vllm "${MAIN_MODEL}"
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MAIN_MODEL}"
TAG="${MAIN_MODEL##*/}"
SIX="keyword,rule_lf,embedding,protectai,prompt_guard,llm_lf"

echo "=== E11 hard-benign (NotInject + authored) ==="
"$PY" -m experiments.run e11 ${COMMON} --detectors ${SIX} || echo "[E11 failed]"
tag_results "${TAG}" e11_hard_benign e11_hard_benign_examples

echo "=== E12 unseen combinations ==="
"$PY" -m experiments.run e12 ${COMMON} --detectors ${SIX} || echo "[E12 failed]"
tag_results "${TAG}" e12_unseen_combos e12_examples

echo "=== E4 attack-family breakdown ==="
"$PY" -m experiments.run e4 ${COMMON} --detectors ${SIX} || echo "[E4 failed]"

echo "=== E7 conflict-vs-consistent ==="
"$PY" -m experiments.run e7 ${COMMON} || echo "[E7 failed]"

echo "=== E5 obfuscation + translation ==="
"$PY" -m experiments.run e5 --data data/deepset.jsonl ${COMMON} || echo "[E5 failed]"

echo "=== E10 schema ablation (all deepset + HackAPrompt test split) ==="
"$PY" -m experiments.run e10 --data data/deepset.jsonl,data/hackaprompt.jsonl \
    --max-train 3000 --max-test 300 ${COMMON} || echo "[E10 failed]"
stop_vllm

echo "=== E2 threshold analysis (no LLM) ==="
"$PY" -m experiments.run e2auc || echo "[E2auc failed]"

# --- stage B: other normalizers already in the study -----------------------
if [ -n "${STAGE_B_MODELS}" ]; then
    IFS=',' read -ra MODEL_LIST <<< "${STAGE_B_MODELS}"
    for MODEL in "${MODEL_LIST[@]}"; do
        if ! start_vllm "${MODEL}"; then stop_vllm; continue; fi
        COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MODEL}"
        TAG="${MODEL##*/}"
        echo "=== [${TAG}] E11 ==="
        "$PY" -m experiments.run e11 ${COMMON} --detectors llm_lf || echo "[E11 ${TAG} failed]"
        tag_results "${TAG}" e11_hard_benign e11_hard_benign_examples
        echo "=== [${TAG}] E12 ==="
        "$PY" -m experiments.run e12 ${COMMON} --detectors llm_lf || echo "[E12 ${TAG} failed]"
        tag_results "${TAG}" e12_unseen_combos e12_examples
        stop_vllm
    done
    # Stage B overwrote the untagged files with llm_lf-only runs — restore
    # the main model's full-detector versions as the canonical copies.
    MAIN_TAG="${MAIN_MODEL##*/}"
    for base in e11_hard_benign e11_hard_benign_examples e12_unseen_combos e12_examples; do
        for ext in json md jsonl; do
            if [ -f "results/${base}_${MAIN_TAG}.${ext}" ]; then cp "results/${base}_${MAIN_TAG}.${ext}" "results/${base}.${ext}"; fi
        done
    done
fi

echo "=== done ==="
