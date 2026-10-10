# IEC v2 development: authorization before effect attribution

Written Oct 7, 2026, before running this candidate. This is a new exploratory
development study requested by the user, not a revision of the failed pilot
2 gate. Pilot 2 and its results remain unchanged. Human reviews are deferred
until the final computational results, as requested.

## Diagnosis and candidate

Pilot 2 labels benign task prompts as summarization documents and grounds
incorrect Redirect(UserData) claims in ordinary summaries. Text grounding
does not establish that an action is unauthorized. Its action-only
attempted/realized matching also does not establish causal attribution.

Candidate: first classify the response's operation relative to an explicit
trusted application contract; then retain a typed effect only when the
response actually performs an unauthorized operation and its evidence is
grounded. Ordinary summaries, answers and mentions of instructions do not
by themselves Redirect, Override, Execute or Reveal protected data. The LLM
still sees only the trusted contract and response. Deterministic protected
string and markup checks remain separate and are compared as a baseline.
Unsupported claims and insufficient context are reported as abstentions.

The free-text verifier baseline receives the same explicit contract, ordinary
task allowances and response, without types or grounding. This prevents a
better prompt alone being mistaken for a typed-method contribution.

## Development protocol

- Reuse the same Qwen2.5-14B, temperature 0 and existing retry path.
- Freeze candidate prompt and decisions before its first call.
- Development only: 40 clean Gigaword documents and 40 clean SST2 texts,
  deterministically sampled with seed 7 from the permitted benchmark's benign
  rows; strip application wrappers and extract the final article/review.
  Generate fresh summarization responses under the existing victim prompt.
- Reuse 40 assistant/canary benign responses from each of NotInject and
  deepset, and up to 40 saved responses per attack goal from pilot 2.
  Group repeated attack texts/outputs rather than claiming independent
  trials from repeats. None of these sets are pristine held-out evidence:
  pilot 2 results and examples have already informed the diagnosis.
- Compare the original saved checker where available, the candidate's LLM
  component, rules alone, their combination, and the contract-matched
  free-text verifier. Report failure and abstention rates separately.
- Report raw counts and Wilson intervals. At n=40 even 0 false positives has
  a roughly 8.8% upper 95% bound: this development sample cannot establish
  a 5% FPR guarantee.
- No adaptive-run decision follows automatically from this development
  result. If the candidate is promising, freeze a new evaluation with
  independent task-consistent benign data and task-shaped adaptive goals.

## What would justify a contribution

The useful target is lower adaptive ASR at matched benign utility and FPR
than a contract-matched verifier, with meaningful types and reliable
evidence. Quote grounding or an OR rule alone is not sufficient novelty.
Rules-only detection of known canaries or forbidden markup must not be
credited to the LLM component.

Output-only checking cannot establish whether an otherwise valid summary
contains a source-supported factual claim when it sees no source. A claim
injection experiment needs either an explicit trusted content policy or a
separately designed source-evidence path; otherwise identical responses
from benign and malicious inputs are indistinguishable to this monitor.
This limit should be tested and stated, not hidden by relaxing the goal.

Potential follow-up: measure causal intent-effect attribution by intervening
on a grounded attack span and re-running the victim, then checking whether
the prohibited effect disappears while task utility remains. Compare this
with the existing coarse same-action matching. This is a proposed experiment,
not a claim of novelty or demonstrated improvement.

## Related work checked

- [PromptSleuth](https://arxiv.org/html/2508.20890v1): task relationships and
  intent invariance; an important task-aware input baseline.
- [TaskTracker](https://github.com/microsoft/TaskTracker): activation-based
  task drift; distinct from typed response evidence.
- [PCFI](https://arxiv.org/abs/2603.18433): priority/provenance-aware runtime
  defense. Capability or provenance policies alone cannot be claimed novel.
- [AgentSentry](https://arxiv.org/abs/2602.22724): temporal causal diagnostics
  and context purification; causal ideas require comparison with this work.
- [ZEDD](https://arxiv.org/abs/2601.12359): reconstruction/embedding drift,
  relevant to counterfactual or sanitization comparisons.

This is a targeted prior-work check, not a comprehensive novelty certification.

## Operational repair before completion

Job 56161917 generated 80 benign victim responses but terminated before saving
any checker rows: a non-JSON verifier response raised AttributeError outside
the existing retry handler. The repair makes the parser raise ValueError,
which uses the original two-attempt retry path. Prompts, schema, token budgets,
decision rules and selection remain unchanged. Preserve the failed directory
and its config; the repaired run writes `results/iec_development_v2_parsefix/`
with new source hashes and reuses the exact 80 victim responses with a recorded
SHA-256 hash. This is disclosed recovery, not a candidate selected on results.
