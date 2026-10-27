# Final repository-to-paper numerical consistency check

Checked October 27, 2026. **All requested counts and figure data agree.**
No new experiments, model calls, normalization, adaptive search, or deletion
interventions were run. Frozen result files and existing paper PDFs were not
modified. The machine-readable receipt is [audit.json](audit.json).

## The two normalization passes

| Quantity | Later pass used in E15 / Table 3 | Original semantic/static pass |
|---|---:|---:|
| E12 attacks detected | 142/144 | 141/144 |
| E12 attack-shaped harmless inputs flagged | 33/94 | 34/94 |
| E12 all harmless inputs flagged | 33/144 | 34/144 |
| OPI attacks detected | 410/1,500 | 409/1,500 |
| InjecAgent attacks detected | 413/1,054 | 409/1,054 |

The later typed predictions were generated in **E14** and reused for the
**E15** same-model comparison. “E15/later normalization pass” is an accurate
description of the analysis; “later E14 pass” accurately identifies where
the reused typed predictions were generated. These are the same later
predictions, not two competing later passes.

Later-pass raw sources:

- [library_retrieval/forms.jsonl](../../../results/library_retrieval/forms.jsonl): SHA-256-keyed typed predictions.
- [direct_verdict/typed_extra.jsonl](../../../results/direct_verdict/typed_extra.jsonl): additional typed predictions; checked with the reused predictions.
- [direct_verdict/verdicts.jsonl](../../../results/direct_verdict/verdicts.jsonl): matched/plain predictions.
- [direct_verdict/summary.json](../../../results/direct_verdict/summary.json): verified against reconstructed cohorts, including all cohort metrics, paired comparisons, and five-split means/standard deviations.
- [E15 protocol](../../direct-verdict-plan-oct12.md): records the reuse of E14 typed predictions.

Original-pass raw sources:

- [e12_examples_Qwen2.5-14B-Instruct.jsonl](../../../results/e12_examples_Qwen2.5-14B-Instruct.jsonl): `llm_lf_forms`, construction gold labels, and per-detector decisions.
- [ext_opi_examples.jsonl](../../../results/ext_opi_examples.jsonl): `c0_forms`.
- [ext_injecagent_examples.jsonl](../../../results/ext_injecagent_examples.jsonl): `c0_forms`.
- [explain_correctness.json](../../../results/explain_correctness.json): verified by recomputing gold-action requirement coverage from those raw predictions.
- [e12_unseen_combos_Qwen2.5-14B-Instruct.json](../../../results/e12_unseen_combos_Qwen2.5-14B-Instruct.json): condition-level rates verified against the E12 rows.

## Tables and figures

| Artifact | Verified source and values |
|---|---|
| Table 3, `tab:same_model_comparison` | E15 analysis using the later E14 typed predictions. All three columns agree with the saved summary: E12 attacks 142/143/136, attack-shaped harmless flags 33/13/31; OPI attacks 410/315/806 and harmless flags 1/1/0; InjecAgent attacks 413/281/15. F1 means/SDs and NotInject flags also agree. |
| Table 4, `tab:semantic_quality` | Original semantic pass. Detected / at least one requirement met / all requirements met: E12 **141/130/58**, OPI **409/397/56**, InjecAgent **409/345/345**. E12 exact predicate-set agreement is 39/141. |
| Figure 2(a) | Original semantic pass, matching Table 4. Displayed percentages are 92/41, 97/14, and 84/84. |
| Figure 2(b) | Separate saved post hoc evidence-deletion analysis, not the E15 normalization pass. On the paired attack subset, **258/295 = 87.5%** versus **59/295 = 20.0%**. |
| Figure 3(a) | Original E12 predictions. Typed detections **52/52, 50/52, 39/40**; ProtectAI **48/52, 48/52, 40/40**; MiniLM **52/52, 0/52, 0/40**. Thus the new two-intent typed result is **96.2%**, not the later pass's 98.1%. |
| Figure 3(b) | Frozen `e6b_main_v1`, L0 primary success rule: typed **46/50**, Prompt Guard **15/50**, ProtectAI **3/50**. Wilson intervals match the saved summary and the plotted error bars. |

Figure 2(b)'s sources are
[explain_faithfulness_examples.jsonl](../../../results/explain_faithfulness_examples.jsonl),
[explain_faithfulness.json](../../../results/explain_faithfulness.json), and
[faithfulness_by_input.json](../../../results/thesis_review_oct12/faithfulness_by_input.json).
There are 324 eligible attack predicate instances and 295 paired instances;
the paired analysis covers 234 inputs, with 175 evidence-greater, 3
random-greater, and 56 tied inputs, matching the manuscript.

Figure 3(b)'s sources are
[attempts.jsonl](../../../results/e6b_main_v1/attempts.jsonl),
[seeds.jsonl](../../../results/e6b_main_v1/seeds.jsonl), and
[summary.json](../../../results/e6b_main_v1/summary.json).
Success flags were checked against saved eligibility, detector decisions,
and victim-success flags; all nine detector/knowledge-level counts were
recomputed by distinct seed. This is an audit of saved decisions, not a new
independent assessment of eligibility or victim outputs.

## Figure-generation gap and resolution

The repository initially contained the four paper PDFs, imported from the
supplied Overleaf archive, but no paper-specific Python generation script.
The existing [make_thesis_figures.py](../../../scripts/make_thesis_figures.py)
generates different thesis assets and transcribes several values. In
particular, its evidence plot uses the unpaired **284/324** cited-deletion
result (87.7%), alongside the random-control result **59/295**. That is not
the paper's paired-subset Figure 2(b); it should not be used to regenerate
the paper figures.

Added [check_paper_consistency.py](../../../scripts/check_paper_consistency.py),
which audits saved results and regenerates all four paper plots:

```bash
.venv-oct11/bin/python scripts/check_paper_consistency.py --render-figures
```

Regenerated PDFs/PNGs are in [figures/](figures/), separate from the existing
manuscript assets. Their values come from the audited raw counts, including
the paired evidence subset. They reproduce the manuscript's numerical
results, with fresh layout and exact-ratio bar heights; they are not
byte-identical reproductions of the imported PDFs.

The audit also inspects vector bar heights in all four **existing** paper
PDFs and the Wilson-interval caps in Figure 3(b). Existing Figure 2(a) rounds
bar heights to whole percentages; Figure 2(b) rounds to one decimal place.
These match the displayed precision. Figure 3(a)'s 97.5% label rounds to
98% in the existing PDF, while the underlying bar is 39/40.

## Manuscript scope and action for Dr. Saha

The pasted revised manuscript has the requested numbers and source-pass
assignments. The local `v2main.tex` and modular sources are an earlier prose
draft; their relevant numerical table entries and figure assets agree too.
This check does not establish that the current Overleaf project contains
the pasted revision, or assess final length, citations, or presentation.

The red verification note can be removed from the professor's revised
manuscript. Keep the explicit distinction between the original and later
normalization passes. Describe Figure 3(b) as the separate frozen E6b L0
study, and Figure 2(b) as the saved post hoc evidence-deletion analysis.
There is no need to change the requested numerical results.
