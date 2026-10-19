# Saved research results

This directory contains aggregate results, per-input predictions where permitted,
audit receipts, manifests, source snapshots, and historical runtime logs. It is
a research record: pilot, superseded, rejected, and incomplete runs are retained
with their original identities. Directory names are not rankings or acceptance
claims.

## Focused paper

| Analysis | Results | Interpretation |
|---|---|---|
| Same-model verdicts | [direct_verdict/summary.md](direct_verdict/summary.md), [JSON](direct_verdict/summary.json) | Typed, matched, and plain prompting conditions; distinct-input paired tests and split variability |
| Intended-action recovery | [explain_correctness.md](explain_correctness.md), [JSON](explain_correctness.json) | Conditional action coverage; exact predicate-set agreement is available for E12 |
| Evidence deletion | [explain_faithfulness.md](explain_faithfulness.md), [input-level audit](thesis_review_oct12/faithfulness_by_input.json) | Post hoc evidence sensitivity, with input grouping accounted for |
| Controlled combinations | [Qwen-14B E12 results](e12_unseen_combos_Qwen2.5-14B-Instruct.md) | Authored attack combinations and harmless controls; novelty is relative to 16 references |
| Scripted adaptive attack | [e6b_main_v1/summary.md](e6b_main_v1/summary.md), [rescoring](e6b_main_v1/rescore.md) | Functional evasion on screened seeds; capitalization sensitivity is separate from the primary rule |
| Mitigation replays | [e6b_mitigation.md](e6b_mitigation.md) | Recovery of saved evasions, not fresh adaptive robustness |

The paper discloses differences between normalization passes. For example, E12
has 141 detections in the original semantic/static analysis and 142 in the later
same-model comparison. Compare each reported number against its own source.

## Broader thesis analyses

- [Five-split detector comparisons](e2_multiseed.md) and [threshold analysis](e2_threshold_analysis.md).
- [Attack-library matching and retrieval](library_retrieval/summary.md).
- [Model-size comparisons](e8_modelsize.md) and [schema ablation](e10_schema_ablation.md).
- [Agentic adaptive attack](e6b_modeB_200_v2/summary.md).
- [External OPI](ext_opi.md), [InjecAgent](ext_injecagent.md), and [verified PromptSleuth-Bench aggregates](psbench_v2_verified/).
- [Quotation development report](quotation_followup_oct12/report.md) and [external-transfer report](quotation_transfer_oct12/report.md).
- [Authorization / intervention pilot](authorization_intervention_dev1_formatfix/summary.md).
- [Permission-binding summary](permission_binding_dev1/summary.md).
- [Numerical audit](number_audit/audit.json).

The thesis's Appendix A provides a more detailed table-to-source mapping.
[Experiment documentation](../docs/experiments.md) explains the identifiers.

## Artifact conventions

- `summary.json` / `.md`: aggregate metrics, paired comparisons, and cohort counts.
- `manifest.json`, `source-*`, and audit JSON: configuration identity, executed
  source snapshots, environment/data hashes, and independent accounting checks.
- Prediction JSONL: raw or structured predictions where redistribution permits.
- `slurm-*.out` and `vllm-*.log`: historical runtime and model-serving records.
  New transient logs are ignored by Git; existing provenance records remain.

Some raw receipts and restricted benchmark texts are held outside Git.
An absent private file can prevent a full receipt audit even when its public
aggregate report is present. Do not infer a run's completeness from a directory
name: consult its summary, manifest, and audit.

Store new exploratory outputs in a distinct run directory. Reusing a frozen
run name with different source, data, or scoring obscures the comparison.
