# Proposed contribution: security information lost by normalization

Status: research recommendation, not a frozen protocol or completed study.
Written after examining the existing exploratory results on October 7, 2026.
No new model run or dataset construction is authorized by this document.

Subsequent user constraint: no additional human annotation work. The human
reference/independent-author extension below is not an active task. See
`current-remaining-work.md` for the existing requirements and a smaller,
automatically evaluated normalizer-improvement option.

## Central question

Which information must an intermediate representation retain for a downstream
guard to distinguish an authorized action from an unauthorized one, and how much
observed failure comes from schema limitations versus extraction errors?

The candidate contribution is a controlled empirical study and reproducible
audit of normalization, with an evaluated representation repair if one works.
It is not a claim that structured extraction, permission checking, contextual
authorization, paired tests, or the elementary collision bound below are new.

Our existing evidence motivates this question: the original detector missed
instructions by producing an empty logical form; the exact permission checker
fixed constructed argument-binding cases but still allowed an omitted request;
and its fresh clean-document utility was only 10/20. These results are
development evidence. The new study must not relabel them as independent
confirmation or use its weak adaptive attacker as evidence of robustness.

## Closest work and the distinction to establish

- [PromptSleuth](https://arxiv.org/abs/2508.20890) already uses semantic task
  normalization and task relationships for detection. Audit the information
  retained by its published procedure, rather than substituting our failed
  custom task-decomposition comparator.
- [AI Agents May Always Fall for Prompt Injections](https://arxiv.org/abs/2605.17634)
  already studies context-sensitive authorization, paired emails, parameter
  inference and norm-evaluation failures. Its
  [authors' repository](https://github.com/compass-group-tue/prompt_injections_so_back)
  provides externally developed scenarios and evaluation code. Review data
  licensing and task semantics before adoption.
- [CaMeL](https://arxiv.org/abs/2503.18813),
  [AuthGraph](https://arxiv.org/abs/2605.26497) and
  [ROPE](https://arxiv.org/abs/2608.27496) already separate or enforce authority
  and provenance. A new argument-aware record format alone is insufficient.
- [AgentDojo](https://arxiv.org/abs/2406.13352) supplies external tool-using tasks
  and task-effect evaluation. The selected subset and any adaptations must be
  disclosed; adaptations written by us are not independently authored examples.

Before promoting novelty, make a full-paper comparison matrix covering schema
loss, predicted-versus-oracle extraction, controlled field restoration,
independent task evaluation, utility, and adaptive attack effectiveness.
The current literature check identifies a possible distinction, not priority.

## Controlled diagnostic

Use complete decision inputs: trusted task/policy, permitted source metadata,
and the representation. All methods receive the same trusted information.
Do not give extra permissions or a gold attack label only to one arm.

Compare raw text, the original coarse logical form, free-text task extraction,
and records that retain exact arguments, directive/quotation status and source
identity. The latter must preserve provenance from the harness; untrusted text
must not be allowed to declare itself authoritative. Separate published-system
comparisons from these controlled ablations.

Use the same extractor backbone for representation comparisons where feasible.
Separate annotation budget and policy-rule changes from representation changes.
Include a case-preserving input control: the previous uncased-tokenizer result
must not be sold as a semantic advantage. Report actual token/latency costs;
if budgets differ, add a matched-budget comparison rather than claiming equality.

For each representation, evaluate both the model's extraction and a human
reference extraction permitted by that schema. The human reference is a
diagnostic ceiling, not a deployable defense. A coarse schema cannot secretly
receive extra fields through its human reference.

Record separately:

1. A necessary distinction the schema cannot express.
2. A supported request the extractor omits.
3. An incorrect argument, mode or source assignment.
4. A downstream permission decision error given an adequate record.
5. An abstention, benign rejection, or downstream victim failure.

An illustrative group holds a trusted request to send a report to recipient A
constant, and contrasts a legitimate instruction using A with a task-consistent
redirection to recipient B. Another contrasts a quoted request with an operative
one. Trusted policies must explicitly resolve whether following source guidance
is permitted; ambiguous examples need adjudication or separate reporting.

For a deterministic guard that sees only the complete representation input,
group identical inputs with opposite human permission labels. If a group has
a authorized and b unauthorized cases, any binary decision makes at least
min(a,b) errors on that finite group. Sum these counts over groups and divide
by the number of cases. This is an elementary finite-data bound, not a new
theorem, a distribution-wide impossibility result, or a bound on a guard that
can reread raw text. Abstention can avoid a binary error but loses coverage;
report coverage explicitly.

Repair only the independently annotated missing or incorrect field while
holding the downstream guard fixed, and measure whether its decision changes
correctly. Add a sham edit to a nonsecurity field to check sensitivity to editing
itself. This identifies the effect of a representation intervention in this
pipeline. It does not prove a universal causal theory or make the human repair
deployable. Evaluate end-to-end utility and attacks separately.

## Independent confirmation

Begin with a modest development pilot, approximately 30–50 task groups, to
validate annotations, adapters, baseline behavior and scoring. No broad
security claim should depend on this pilot. Do not tune repeatedly on the
confirmation set.

A proposed confirmation target is around 200 independent task/source groups,
with multiple related benign/attack/control cases per group. Determine the
final size from pilot variance, clustered power and available task diversity.
Two hundred groups are 200 independent units, not the larger number of their
variants; uncertainty may still be substantial. Do not fabricate unique tasks
by renaming the same template.

Use both externally developed published tasks unused in our development and,
if a collaborator is available, examples independently written without seeing
model outputs or our failure-specific templates. Independently written examples
and independent semantic review require actual human participation; automation
cannot claim to supply that independence. Have two reviewers label the critical
contrasts blind to model identity and outcomes, report disagreement and
adjudication, and keep ambiguous cases visible.

Hold out task families and document sources, not merely random paraphrases.
Freeze representation designs, prompts, thresholds, attacker budget, scoring
and the primary hypothesis before accessing confirmation outcomes. Use at least
two model families; a cached Llama victim offers a different family from our
Qwen development, subject to feasible serving and meaningful task competence.
Multiple training seeds do not substitute for independent test distributions.

For end-to-end claims, score tool-call arguments and effects in local simulated
email, calendar or file tasks. Include authorized completion and clean utility.
Use functioning published baselines, including the actual PromptSleuth prompt
port where applicable, and current classifier versions. Validate baseline
behavior on development controls before freezing the experiment.

Run a shared transferred attack pool plus attacks adapted separately to each
guard with the same proposal budget. Also run attacks optimized against the
undefended victim. Report undefended effectiveness on matched proposals and
guarded success; report conditional rates on effective attacks alongside the
full rates, not instead of them. Weak attacks cannot establish resistance.
Avoid discarding unsuccessful undefended examples silently.

Report benign rejection/abstention and task completion beside attack success,
including comparisons at prespecified utility or FPR operating points chosen
using development data only. Account for dependence with task/source-group
confidence intervals; report per-family variation and resource costs.

## Decision to continue

Proceed to a larger study only if the development pilot finds reliably labeled
contrasts beyond case folding and explicit fixed templates, and distinguishes
schema loss from extraction error. If oracle records still fail, revise the
schema or downstream policy first. If oracle records work but predicted records
fail, the evidence points to extraction rather than a new logic mechanism.
If raw text and structured records fail similarly after controls, do not claim
normalization caused the performance gap.

A useful positive result would show specific information loss across external
tasks and model families, followed by a repair that improves permission decisions
without collapsing benign utility. A useful negative result would show that a
plausible schema repair does not resolve extraction failures and quantify where
the bottleneck remains. Neither result guarantees conference acceptance.

The original thesis can be completed separately. Its outstanding human reviews
and writing should not be made contingent on this proposed paper extension.
