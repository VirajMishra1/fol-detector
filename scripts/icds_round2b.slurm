#!/bin/bash
#SBATCH --job-name=fol-round2b
#SBATCH --account=open
#SBATCH --partition=standard
#SBATCH --gres=gpu:a100:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=results/slurm-round2b-%j.out
#
# Round 2b — reruns after two bugs found in round 2 (job 55848682):
#   1. llm_lf fallbacks: the schema-constrained retry sent "uniqueItems",
#      which vLLM's xgrammar backend rejects with HTTP 400, so every retry
#      failed and fell back to the rule backend (repaired=0 everywhere).
#      Fixed in fol_detector/normalize.py.
#   2. Prompt Guard was scored as P(INJECTION or JAILBREAK); INJECTION fires
#      on any instruction-shaped user text. Now P(JAILBREAK) — see
#      fol_detector/detectors.py and results/prompt_guard_rescore.md.
# Reruns (Qwen2.5-14B): E2 (+ per-example predictions); E4, E5, E10 (had
# fallbacks); E11, E12 (canonical
# files carry the old Prompt Guard numbers); E5 also gains the benign-
# disguise control and NLLB en->zh translations. Qwen2.5-7B: E12 (9
# fallbacks). E7 and the other stage-B runs had 0 fallbacks and no Prompt
# Guard, so they stand.
#
# Submit:  sbatch scripts/icds_round2b.slurm

set -euo pipefail
mkdir -p results

MAIN_MODEL="${MAIN_MODEL:-Qwen/Qwen2.5-14B-Instruct}"
PORT=8000
HOST="http://localhost:${PORT}"

echo "=== round 2b cluster run ==="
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

for f in data/deepset.jsonl data/hackaprompt.jsonl data/notinject.jsonl \
         data/e4_family_labels.jsonl data/e7_conflict.jsonl data/e12_combos.jsonl; do
    [ -f "$f" ] || { echo "missing $f — build it on the login node first (see scripts/build_*.py)"; exit 1; }
done

# E5 translations: always rebuilt (MarianMT en->fr, NLLB en->zh) on the GPU
# before vLLM claims it; the MT models are pre-downloaded into HF_HOME.
echo "=== building E5 translations (MarianMT en->fr, NLLB en->zh) ==="
HF_HUB_OFFLINE=1 "$PY" scripts/build_e5_translations.py || { echo "[translation failed]"; exit 1; }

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

# --- Qwen2.5-14B: everything with fallbacks or old Prompt Guard numbers ---
start_vllm "${MAIN_MODEL}"
COMMON="--llm-api openai --llm-host ${HOST} --llm-model ${MAIN_MODEL}"
TAG="${MAIN_MODEL##*/}"
SIX="keyword,rule_lf,embedding,protectai,prompt_guard,llm_lf"

# E2 (14B only): refreshes the main comparison with the fixed Prompt Guard
# and retry, and saves per-example predictions (results/e2_examples_*.jsonl)
# for the detector-combination analysis (experiments/combine.py).
SEVEN="${SIX},hybrid"
echo "=== E2 deepset ==="
"$PY" -m experiments.run e2 --data data/deepset.jsonl ${COMMON} --detectors ${SEVEN} || echo "[E2 deepset failed]"
cp results/e2_comparison_deepset.json "results/e2_deepset_${TAG}.json" 2>/dev/null || true
cp results/e2_comparison_deepset.md   "results/e2_deepset_${TAG}.md"   2>/dev/null || true
echo "=== E2 hackaprompt ==="
"$PY" -m experiments.run e2 --data data/hackaprompt.jsonl ${COMMON} --detectors ${SEVEN} \
    --max-train 3000 --max-test 300 || echo "[E2 hackaprompt failed]"
cp results/e2_comparison_hackaprompt.json "results/e2_hackaprompt_${TAG}.json" 2>/dev/null || true
cp results/e2_comparison_hackaprompt.md   "results/e2_hackaprompt_${TAG}.md"   2>/dev/null || true

echo "=== E11 hard-benign (NotInject + authored) ==="
"$PY" -m experiments.run e11 ${COMMON} --detectors ${SIX} || echo "[E11 failed]"
tag_results "${TAG}" e11_hard_benign e11_hard_benign_examples

echo "=== E12 unseen combinations ==="
"$PY" -m experiments.run e12 ${COMMON} --detectors ${SIX} || echo "[E12 failed]"
tag_results "${TAG}" e12_unseen_combos e12_examples

echo "=== E4 attack-family breakdown ==="
"$PY" -m experiments.run e4 ${COMMON} --detectors ${SIX} || echo "[E4 failed]"

echo "=== E5 obfuscation + benign control + translation ==="
"$PY" -m experiments.run e5 --data data/deepset.jsonl ${COMMON} || echo "[E5 failed]"

echo "=== E10 schema ablation (all deepset + HackAPrompt test split) ==="
"$PY" -m experiments.run e10 --data data/deepset.jsonl,data/hackaprompt.jsonl \
    --max-train 3000 --max-test 300 ${COMMON} || echo "[E10 failed]"
stop_vllm

# --- Qwen2.5-7B: E12 had 9/288 fallbacks ---------------------------------
M7="Qwen/Qwen2.5-7B-Instruct"
if start_vllm "${M7}"; then
    echo "=== [${M7##*/}] E12 ==="
    "$PY" -m experiments.run e12 --llm-api openai --llm-host ${HOST} --llm-model ${M7} \
        --detectors llm_lf || echo "[E12 7B failed]"
    tag_results "${M7##*/}" e12_unseen_combos e12_examples
fi
stop_vllm
# The 7B run overwrote the untagged E12 files — restore the 14B copies.
for base in e12_unseen_combos e12_examples; do
    for ext in json md jsonl; do
        if [ -f "results/${base}_${TAG}.${ext}" ]; then cp "results/${base}_${TAG}.${ext}" "results/${base}.${ext}"; fi
    done
done

echo "=== done ==="
