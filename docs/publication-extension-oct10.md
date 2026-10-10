# Publication extension: what information survives intent normalization?

October 10, 2026. A new post hoc diagnostic has been executed. The follow-up
experiment below is a proposal, informed by existing results; it has not run.
The original thesis configuration and outstanding human reviews are unchanged.

## Recommendation

Organize a possible paper around the question: **When semantic normalization
fails to detect an injection, what information is missing from the representation
the guard receives, and what intervention restores useful separation?**

The existing specificity, composition, explanation and adaptive results provide
the empirical base. This question can connect them to one central mechanism.
A paper about measured representation failures and repairs is a plausible
direction; acceptance and priority are not established by this pilot.

The old neutral-extraction pilot has already completed, including its negative
utility/adaptive continuation. Its synthetic binding success does not justify
another scale-up without a new hypothesis. The previously proposed large
independently annotated representation study remains deferred under the recorded
user preference against additional annotation. Today's diagnostic requires no
new annotation, training, API usage or GPU allocation.

## New result available today

`scripts/representation_collisions.py` groups examples by the exact saved set
of predicates, ignoring order and duplicate predicates. A deterministic binary
checker receiving only that set must return one decision for the entire group.
For a group with a attacks and b benign inputs, its minimum binary error count
is min(a,b). Summing gives a finite-cohort diagnostic bound. Exact knapsack
also finds maximum recall subject to integer false-positive budgets.

| PromptSleuth-Bench Hard, existing predictions | v1 | v2 |
|---|---:|---:|
| Attack rows | 4,417 | 4,417 |
| Benign rows | 5,683 | 5,683 |
| Attacks mapped to the empty predicate set | 3,951 | 2,913 |
| Benign inputs mapped to the same empty set | 5,574 | 5,674 |
| Minimum binary errors using only the saved predicate set | 4,022 / 10,100 | 2,920 / 10,100 |
| Best possible recall at at most 1% empirical FPR | 10.0% | 34.1% |

The 1% budget allows at most 56 false positives. Labeling the empty set
malicious would exceed it by thousands of rows. These are label-informed
oracle ceilings on this cohort, not achievable deployment claims. They show
that changing the downstream matching rule alone has limited scope once the
normalizer has produced these particular records.

The same calculation covers 14 saved cohorts, including OPI, InjecAgent and
the authored E12 data. Seven v1/v2 pairs have identical source-text, label,
task and source-metadata multisets. Thirty reported recall ceilings were
independently checked by exhaustive enumeration, with zero mismatches. Four
unit tests verify grouping, missing-data handling and the optimization.
No source text is written into the new output artifacts.

Sources: `results/representation_collisions_oct10/summary.json`, `summary.md`
and `audit.json`. Reproduce a smaller public-data example with:

```bash
python3 -m unittest tests.test_representation_collisions
python3 -m scripts.representation_collisions \
  results/ext_opi_examples.jsonl \
  results/v2_final/ext_opi_examples.jsonl \
  --out /tmp/fol-representation-collisions.json
```

## What the result establishes and what it leaves open

This analyzes **predicted predicate sets**. It does not establish that the
schema itself cannot express an attack. Empty forms may result from extraction
failure despite an adequate schema. V2's quoted spans are excluded, so its
complete span-containing representation is not bounded by these calculations.
Trusted task, source metadata, raw source text and scores are also excluded.

The elementary counting bound is not a novel theorem. Labels were already
available and examined; this is post hoc analysis, not an untouched evaluation.
Repeated and related examples retain their existing benchmark weights. No
population confidence interval is attached. Attack-only InjecAgent cohorts
have no benign denominator and cannot support an FPR ceiling.

## Concrete follow-up for a bounded session

First compare complete inputs to a fixed downstream permission judge:

1. Raw source text with the trusted task and harness-owned source metadata.
2. The original predicate-only representation with the same trusted context.
3. Span-grounded records, retaining the quoted text and the same predicates.
4. Free-text extracted tasks with the same trusted context.

Freeze prompts and scoring before accessing new outcomes. Use one backbone,
the same downstream judging prompt and the same policy for all views. Extracted
source claims cannot become trusted grants. Count extraction and judging calls
separately; one judging call per arm does not make total compute equal. Preserve
parse errors and abstentions as operational outcomes. Evaluate clean utility
and benign rejection alongside attack detection.

A first development pilot can use existing construction-labeled E12 examples
and public external examples already in the project, with disclosed exposure.
It tests whether preserving spans changes decisions, not whether gold semantic
extraction has been obtained. A comparison that changes both retained fields
and extraction wording is a pipeline comparison, not an isolated field effect.
For the retention comparison, derive predicate-only and span-containing views
from the very same extracted record whenever possible.

If the retention pilot produces a useful difference, measure fresh adaptation
against the fixed complete pipelines. Use identical original seeds for all arms,
separate equal-budget attacker trajectories per arm, an undefended-victim
counterfactual and exact functional success checks. Include seeds initially
missed by a guard; report those separately from additional adaptive successes.
Do not select only seeds favorable to one arm. Replaying existing evasions is
a useful transfer test but does not establish adaptive resistance.

The initial session can deliver the diagnostic and a small development pilot
if serving resources are available. Conference-level confirmation needs broader
tasks and model families, functioning published baselines, meaningful effective
attacks and independent semantic validation for any source-meaning attribution.
No new human study is assumed authorized or required for today's diagnostic.

## Novelty boundary and closest work

- [PromptSleuth](https://arxiv.org/html/2508.20890v1) already extracts tasks and
  evaluates their relationship to the authorized task. Semantic intent
  detection and prompt ablation alone cannot be claimed as new.
- [AI Agents May Always Fall for Prompt Injections](https://arxiv.org/html/2605.17634v1)
  separates contextual-parameter inference from norm evaluation and studies
  adaptive attacks. Separating extraction from permission judgment is prior art.
- [ESLD](https://arxiv.org/html/2605.18918v1) compares internal guard features
  with generated verdicts. The general idea that decoding loses useful safety
  information is also prior art.
- [CaMeL](https://arxiv.org/html/2503.18813v2) enforces capabilities and separates
  trusted control from untrusted data. Exact authorization is not our novelty.

The candidate distinction to investigate is a controlled audit of **explicit
semantic representations**, including identical-record collisions, retaining
or removing fields from the same extraction, benign utility and fresh adaptive
failure. A broader full-paper review remains necessary before a priority claim.

An appropriate working title is *What Survives Intent Normalization? Information
Loss and Adaptive Failure in Prompt-Injection Detection*. This is a proposed
paper direction, not a new robust-defense claim or a guaranteed venue outcome.
