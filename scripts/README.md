# Running on ICDS ROAR Collab

This directory holds the cluster job for the large-model normalizer runs. The
laptop handles development and the small-model results; the cluster is only for
the experiments that need a model larger than 18 GB of RAM can hold.

## One-time setup

```bash
# on a ROAR Collab login node
module load anaconda3
conda create -n fol python=3.11 -y
conda activate fol

git clone https://github.com/VirajMishra1/fol-detector.git
cd fol-detector
pip install -e ".[all]"
pip install vllm            # OpenAI-compatible server for the normalizer

# fetch datasets once (login node has internet)
python -m fol_detector.fetch_data
```

## Submit a run

```bash
sbatch scripts/icds_normalize.slurm                       # Qwen2.5-14B (default)
MODEL=Qwen/Qwen2.5-32B-Instruct sbatch scripts/icds_normalize.slurm   # 32B ablation
```

The job:
1. requests one A100 (`--gres=gpu:a100:1 --partition=standard --account=open`),
2. serves the model with vLLM on an OpenAI-compatible endpoint,
3. runs E2, E5, and E12 against it (`--llm-api openai`),
4. writes tables to `results/`.

## Cost

A100 metering is ~0.0645 credits/GPU-hour (~$0.20/hr). The default 2-hour
wall-clock ceiling is ~0.13 credits per job. Running the 14B and 32B models on
both datasets stays under ~1 credit total — well inside the 3 free discovery
credits.

Check usage with `roar-balance` (or the ICDS portal) before and after.

## Why vLLM and not Ollama on the cluster

The same `normalize_llm()` code targets either backend. Locally we use Ollama
(`--llm-api ollama`); on the cluster vLLM gives batched, high-throughput
inference and a standard OpenAI endpoint. The prompt and the predicate parser
are identical, so laptop and cluster numbers are directly comparable — only the
model size changes.
