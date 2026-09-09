# Running on ICDS ROAR Collab

This directory holds the cluster job for the large-model normalizer runs. The
laptop handles development and the small-model results; the cluster is only for
the experiments that need a model larger than 18 GB of RAM can hold.

## One-time setup

**Clone into `/scratch/$USER`, not `/storage/home`.** Home quota on ROAR
Collab is small (single-digit GB free is typical); the conda env + pip cache
+ HuggingFace model cache together need tens of GB. `icds_setup.sh` puts all
caches under the repo directory itself (`.conda_envs/`, `.cache/`), so as
long as the repo lives on scratch, everything does.

```bash
# on a ROAR Collab login/submit node
cd /scratch/$USER
git clone https://github.com/VirajMishra1/fol-detector.git
cd fol-detector
bash scripts/icds_setup.sh   # creates .conda_envs/fol, installs deps, fetches data
```

`icds_setup.sh` uses the `miniforge` module (modern conda/mamba) rather than
`anaconda3` — the `anaconda3` module on this cluster ships conda 4.10, which
is unreliable for solving a fresh Python 3.11 + vLLM environment.

## Submit a run

```bash
sbatch scripts/icds_e2_e8.slurm          # core comparison + size ladder (7B/14B/32B)
sbatch scripts/icds_e5.slurm             # obfuscation + hard-benign rerun
sbatch scripts/icds_e3_e4_e9.slurm       # HackAPrompt + family + cross-dataset
sbatch scripts/icds_e1_e7_e10.slurm      # consistency + task-relative + schema ablation
sbatch scripts/icds_e6.slurm             # adaptive attacker (then manually validate)
```

Each job:
1. requests one A100 (`--gres=gpu:a100:1 --partition=standard --account=open`),
2. serves a model with vLLM on an OpenAI-compatible endpoint,
3. runs its experiments against it (`--llm-api openai`),
4. writes tables to `results/`.

`icds_normalize.slurm` is deprecated — use the per-experiment scripts above.

## A100 memory — why 32B uses an AWQ checkpoint

This cluster's `standard` partition A100s are the **40GB PCIe** variant, not
80GB. Full-precision (bf16) weights alone need ~14GB for a 7B model, ~28GB
for 14B, and ~65GB for 32B — the 32B case does not fit on one 40GB GPU.
`icds_e2_e8.slurm` therefore defaults its size ladder to
`Qwen/Qwen2.5-32B-Instruct-AWQ` (4-bit, ~19GB) for the top of the ladder
instead of the full-precision 32B model. Override with `MODELS=...` if you
have access to an 80GB part or want to run 32B across 2 GPUs instead.

## Cost

This job set runs under the `open` account (`--account=open`), the
shared/lower-priority ROAR Collab pool. This session did not find a
`roar-balance` command or another local way to check a credit balance —
confirm your account's billing model and any balance directly in the
[ICDS portal](https://www.icds.psu.edu) before running many jobs back to
back. Each job here defaults to a 2-4 hour wall-clock ceiling; wall time is
the number worth watching regardless of how the account is billed.

## Why vLLM and not Ollama on the cluster

The same `normalize_llm()` code targets either backend. Locally we use Ollama
(`--llm-api ollama`); on the cluster vLLM gives batched, high-throughput
inference and a standard OpenAI endpoint. The prompt and the predicate parser
are identical, so laptop and cluster numbers are directly comparable — only the
model size changes.
