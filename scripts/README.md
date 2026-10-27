# Research scripts

This directory contains data preparation, analysis and audit tools, manuscript
builders, and the Slurm launchers used for recorded experiments.

## Manuscripts

| Command, from the repository root | Output |
|---|---|
| `bash scripts/build_thesis_pdf.sh` | Current thesis assembled from `docs/thesis/parts/` |
| `python3 scripts/consolidate_paper.py` | Single-file paper, after compiling `docs/paper/main.tex` to refresh its bibliography |
| `python3 scripts/build_advisor_package.py` | Optional historical review package from the retained draft and saved artifacts |

Paper compilation instructions are in [docs/paper/README.md](../docs/paper/README.md).
Thesis builds require Pandoc, XeLaTeX, and the fonts named in the build script.
Manuscript generation does not require model calls.

## Data and analysis

- `convert_external.py`: external benchmark conversion, subject to dataset permissions.
- `build_e12_combos.py`, `build_e7_conflict.py`: constructed evaluation sets.
- `build_e4_labels.py`, `e4_spotcheck.py`: label preparation and review accounting.
- `e2_multiseed.py`: aggregation across core comparison splits.
- `faithfulness_by_input.py`: input-grouped evidence-deletion analysis.
- `adaptive_capitalization_sensitivity.py`: sensitivity analysis of saved searches.
- `audit_*.py`: study-specific receipt and metric audits.
- `make_thesis_figures.py`: thesis visualizations from saved results.
- `check_paper_consistency.py --render-figures`: focused-paper numerical audit
  and four paper plots from saved predictions, written separately under
  `docs/paper/consistency-check/`; no inference or frozen-result overwrites.

Read a script's command help or module documentation before running it. Some
analyses overwrite their named output; some audits require private receipts
that are intentionally absent from Git.

## Recorded Slurm workflow

The `icds_*.slurm` files target Penn State ICDS ROAR Collab. Their account,
partition, GPU, module, cache, and wall-time settings describe the recorded
workflow and may need adaptation for another allocation or cluster.

Typical launchers include:

| Launcher | Study |
|---|---|
| `icds_e2_e8.slurm` | Core comparisons and normalizer size ladder |
| `icds_e1_e7_e10.slurm` | Paraphrase consistency, task context, schema ablation |
| `icds_e6b_full.slurm` | Function-preserving scripted adaptive attack |
| `icds_e6b_modeB.slurm` | Exploratory agentic adaptive attack |
| `icds_library_retrieval.slurm` | Attack-library analysis |
| `icds_direct_verdict.slurm` | Same-model verdict controls |
| `icds_retention_v2.slurm` | Representation-retention study |
| `icds_quotation_followup.slurm` | Quotation / context development study |
| `icds_quotation_transfer.slurm` | Exploratory external transfer |

Historical round/pilot launchers remain for provenance. `icds_normalize.slurm`
is an earlier launcher; the study-specific scripts describe later runs.

## Environment and hardware

`icds_setup.sh` provisions the original environment with caches inside the
checkout; place large environments and model caches on storage with sufficient
capacity. The later recorded environments are
[environment-oct12.txt](environment-oct12.txt) and
[retention-environment-oct11.txt](retention-environment-oct11.txt).
See [reproducibility documentation](../docs/reproducibility.md) for their scope.

The size-ladder launcher uses an AWQ-quantized Qwen-32B checkpoint because its
full bfloat16 weights do not fit on the recorded single 40 GB A100. Quantization,
actual GPU hardware, tokenizer/model revisions, decoding, and retry counters
must remain part of the result identity. Reusing the same prompt with another
backend does not by itself establish equivalent predictions.

Model-serving endpoints use an OpenAI-compatible API; this describes the
interface, not the model provider. Adaptive attacker runs have additional
provider dependencies and recorded budgets. Scheduler submission can start
new inference and consume allocated compute; analysis and build commands are
separate from those launchers.
