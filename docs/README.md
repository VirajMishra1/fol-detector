# Research documentation

## Current manuscripts

- [Paper PDF](paper/v2main.pdf) and [LaTeX / Overleaf guide](paper/README.md): focused evaluation of same-model detection, semantic recovery, and adaptive evasion.
- [Thesis PDF](thesis/thesis.pdf), [Markdown source](thesis/thesis.md), and [build guide](thesis/README.md): the broader research study.
- [Original honors proposal](honors-proposal-original.md) and [detailed proposal](proposal.md): historical scope and commitments, rather than a description of current completion status.

## Reproduction and results

- [Reproduction guide](reproducibility.md): installation, offline checks, model provenance, and data access.
- [Experiment guide](experiments.md): experiment identifiers, runners, and saved outputs.
- [Results index](../results/README.md): principal analyses and exploratory studies.
- [Recorded retention environment](reproducibility-oct11.md): pinned environment and runtime details for the October 11 study.
- [Cluster and analysis scripts](../scripts/README.md).

## Methods and protocols

These documents record study designs, continuation criteria, and interpretation
limits. Dates and original filenames identify historical protocols; they are not
an active task list. Original committed versions and per-run source snapshots
remain the evidence for what was frozen before inference.

| Study | Protocol / methods | Analysis |
|---|---|---|
| Same-model verdicts (E15) | [Protocol](direct-verdict-plan-oct12.md), [exact prompts](paper/prompts.md) | [Saved results](../results/direct_verdict/summary.md) |
| Attack-library retrieval (E14) | [Protocol](library-retrieval-plan-oct12.md) | [Saved results](../results/library_retrieval/summary.md) |
| Adaptive rewriting (E6b) | [Scripted protocol](proposal-e6b-adaptive-attacker.md), [agentic protocol](e6b-mode-b.md) | [Primary results](../results/e6b_main_v1/summary.md), [agentic results](../results/e6b_modeB_200_v2/summary.md) |
| Semantic-output audit | [Paper methods](paper/paper-content/TINT.tex) | [Recovery](../results/explain_correctness.md), [evidence sensitivity](../results/explain_faithfulness.md) |
| Representation retention | [Initial design](retention-plan.md), [protocol amendment](retention-amendment-oct11.md) | [Thesis](thesis/thesis.md), [results index](../results/README.md) |
| Quotation / context follow-up | [Development protocol](quotation-followup-plan-oct12.md), [external-transfer protocol](quotation-transfer-plan-oct12.md) | [Development results](quotation-followup-results-oct12.md), [transfer results](quotation-transfer-results-oct12.md) |
| Permission binding | [Static protocol](permission-binding-protocol.md), [adaptive protocol](permission-binding-adaptive-protocol.md) | [Results and limitations](permission-binding-results.md) |
| Consistency training | [Development protocol](logic-training-development.md), [binding probe](logic-training-binding-probe.md) | [Results and limitations](logic-training-results.md) |
| Authorization / intervention | [Development protocol](authorization-intervention-development.md) | [Results](authorization-intervention-results.md) |

## Supporting research records

- [Detection literature review](literature-review-detection.md).
- [Earlier agent-security reading notes](literature-review.md) and [research-direction comparison](research-direction.md): background explorations, not claims about the final detector.
- [Proposal conformance](proposal-conformance.md): differences between the initial scope and the executed studies.
- [Human-review methodology](human-review-oct12.md) and [E4 review codebook](e4-spotcheck.md): assistance, sampling, and annotation limitations.
- [Normalizer revision protocol](normalizer-v2-plan.md): exploratory prompt changes remain separate from the primary configuration.

Experimental prompts and model-role descriptions are part of the scientific
methods and remain available for reproduction.
