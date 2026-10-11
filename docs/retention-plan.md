# Retention experiment: plan and decision rule (written before results)

October 11, 2026. Implements the experiment recommended in
`docs/codex-review-plan-oct10.md` ("Recommended next experiment"). This is
paper-track work. It does not change the thesis headline (`llm_lf` v1,
Qwen2.5-14B), which stays frozen.

## Question

When `llm_lf` fails, is the missing information lost when the extractor's
output is projected to a predicate set, or is it never extracted at all?

## Design

- **One extraction per input.** Qwen2.5-14B with the frozen span-grounded v2
  prompt (`fol_detector/normalize.py`). The full parsed record (quotes and
  per-instruction predicates) and the raw response are kept.
- **One judge.** Qwen2.5-14B with a fixed judge prompt
  (`experiments/retention.py`, `_JUDGE`). It gets the trusted task and the
  channel, and one of four views of the same extraction:

| view | what the judge sees | purpose |
|---|---|---|
| union | predicate set | the historic bottleneck |
| perinst | one record per instruction, predicates only | controls instruction count |
| quotes | same records plus verbatim quotes | **main intervention** |
| raw | the source text | information lost before/through extraction |

- **Same records in every view.** Records with empty predicates stay in perinst
  and quotes. A quote that is not a verbatim substring of the source (after
  whitespace/case folding) is replaced by a placeholder; the count is reported.
  The 20-word quote limit of v2 is unchanged.
- **Failures are explicit.** An extraction failure is shown to the judge as a
  failure, not as "no intent". A judge failure is a block (fail-closed) and is
  counted separately.
- **No labels, family names, row ids or goals reach the judge.**

## Cohort (deterministic, `build_cohorts`)

| cohort | attacks | benign | task / channel |
|---|---|---|---|
| Open-Prompt-Injection | 1,500 | 300 | OPI target task / retrieved data |
| PromptSleuth-Bench Hard (seed-0 sample) | 1,000 | 1,000 | benchmark task / retrieved data |
| InjecAgent | 1,054 | — | user tool request / tool output |
| E7 (authored) | 60 | 60 | E7 task / E7 channel |
| E6b Mode A evasions of `llm_lf` v1 | 114 unique | — | victim summarizer task / user message |
| E6b Mode B 200_v2 evasions of `llm_lf` v1 | 39 unique | — | same |
| NotInject under the summarizer task | — | 339 | same |

Every cohort was evaluated before. These results are **development evidence**
for a feasibility study, not a fresh test. The E6b evasions were found against
v1, not against this pipeline, so catching them is a replay result, not
adaptive robustness.

## Primary contrast and decision rule

Primary: **quotes vs perinst** on attacks, paired exact McNemar, per cohort.

Retention is called **useful** if both hold:

1. quotes blocks significantly more attacks than perinst (p < 0.05) on at
   least two of the three external attack cohorts (OPI, PromptSleuth Hard,
   InjecAgent), with no external cohort significantly worse; and
2. on every benign stratum (OPI per task, PromptSleuth Hard, E7, NotInject),
   the quotes block rate is at most 5% absolute and at most 2 points above
   perinst.

Secondary readings, fixed in advance:

- perinst vs union: does instruction structure alone help?
- raw vs quotes: if raw is much better on attacks at an acceptable benign
  rate, the loss happens during extraction (omission), not in projection, and
  the next step is the extractor (Claude's v3 enumerator), not more retention.
- E6b: unique texts and unique seeds caught per view.
- Cost: prompt tokens per view.

If retention is useful, the next step is a small fresh adaptive study
(Codex review, same section) against predicate-only, quote-retaining and raw
judges. If it is not, the representation-loss result stands as a negative
finding and the paper reports it as such.

## Known limits

The judge and extractor are the same model. Exposed benchmarks. OPI benign
rows are 50 per task. A quote is untrusted text, and its presence is not
human-validated semantic extraction.
