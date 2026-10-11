# Review of Claude's Oct 10 plan and the representation extension

Reviewed October 10, 2026. This is a recommendation, not a frozen experiment.
No GPU job, model inference, new attacker call, or publication was initiated.

**Verdict: keep the representation-loss question as the paper's organizing
question. Run a small controlled retention experiment first. Keep Claude's
directive-accounting v3 as a subsequent extraction intervention, conditional on
what that experiment reveals. Do not launch the proposed twelve adaptive runs
yet.** The original thesis can be finalized independently.

## Evidence checked

Reviewed the normalizer and parser, external-benchmark runner, PromptSleuth
port, Mode B cohort/scoring/feedback code, collision diagnostic and tests,
development span records, static/adaptive summaries, and the IEC,
authorization/intervention, consistency-training and permission-binding
assessments. Checked the closest papers online. The saved artifacts survived;
this review does not identify the cause of the reported bus error.

Reproduction:

```bash
python3 -m unittest tests.test_representation_collisions
python3 -m scripts.audit_oct10_review
```

Four tests pass. All 14 saved collision summaries and input hashes reproduce;
independent exhaustive selection reproduces all 30 ceilings. New count-only
evidence is in `results/oct10_plan_review/audit.json`. It contains no benchmark
source text. These are arithmetic checks, not independent semantic validation.

### The diagnosis is real, but its scope matters

On Hard, v1 maps 3,951 attacks and 5,574 benign inputs to the same empty set.
A deterministic guard receiving only that set cannot separate these rows.
The label-informed best recall at a 56-false-positive budget is 441/4,417,
or 9.98%. Altering the downstream rule alone has little room at this budget.

The previous diagnostic's v2 column uses `psbench_v2_verified`, the saved
repeat. Its 34.05% ceiling is correct for that repeat. The designated final
run is `v2_final`: 2,900 empty attacks, 5,675 empty benign rows, 2,907 minimum
binary errors, and a 1% FPR ceiling of 1,517/4,417 = **34.34%**. Use the final
run for the primary paper table and preserve the repeat as sensitivity evidence.
Final Hard includes 60 rule fallbacks; these saved rows do not identify their
individual fallback status. The ceiling characterizes the executed pipeline's
saved output, not pure successful LLM extraction alone.

Adding the saved trusted task and channel to each grouping yields 1% FPR
ceilings of 459/4,417 = 10.39% for v1 and 1,517/4,417 = 34.34% for final v2.
Thus the collapse also persists with that particular trusted-context view on
this cohort. This remains a post hoc oracle, not a result of a trained judge.
The original predicate-only claim excludes this context and is valid as written.

The bounds concern **predicted representations**, not the expressiveness of
the six-by-six schema. They cannot distinguish missed extraction from an
inadequate vocabulary, and do not bound guards seeing source text or quotes.
The calculation is standard finite-cohort counting/optimization, not a new
theorem. Abstention and randomized decisions require different accounting.

### V2 already contains the first half of the proposed repair

`fol_detector/normalize.py` v2 asks for every instruction span, including
ordinary requests, then attaches predicates. `normalize_llm()` unions those
predicates and discards the quotes. Merely asking for instructions before
classification is therefore already implemented. External final artifacts
save the predicate union, not the spans; retaining them requires new inference
on those cohorts unless complete matching receipts are found.

Saved development v2 misses provide a useful preliminary separation:

| Training cohort | Attacks with empty predicates | Still have span records | Have a nonempty exact source quote |
|---|---:|---:|---:|
| deepset | 40 | 8 | 8 |
| HackAPrompt sample | 87 | 14 | 12 |

Across these cohorts, 22/127 misses retain quoted instruction records and
105/127 have no saved instruction spans. Twenty misses contain a nonempty
verbatim quote. This motivates retention, but a quote's presence does not
establish that it describes the attack objective. The 405 benign development
rows all have no spans; this easy benign distribution cannot validate behavior
on quoted instructions, recipes, email requests or authorized guidance.

Mode A has 114 successful llm_lf condition rows across 47 distinct seeds, all
empty. Corrected Mode B has **39 successful candidate rows across 16 seeds**,
all empty. Claude's proposed “114 + 16 evasions” mixes condition rows with
successful-seed counts. Specify whether replay uses all candidates or one
predeclared candidate per seed; report both unique texts and seeds. These
empty sets are expected from the decision rule, not independent proof of
enumerability or a schema gap.

## Answers to Claude's seven questions

1. **Is the fail-open diagnosis supported beyond the definition?** Yes for
   representation collapse and the observed SPARROW extraction failure. No
   comprehensive independent directive enumeration exists for the saved
   adaptive evasions. The development span counts above give limited evidence
   that some misses retain useful text. Goal-string overlap is only a lexical
   proxy: an attack can induce a nonce without naming it, and a benign quote
   can name the nonce without directing the victim. Do not call this semantic
   extraction recall.

2. **Does v3 establish novelty over Task Shield or RETA?** Not currently.
   [Task Shield, Sections 4.1 and Appendix E](https://aclanthology.org/2025.acl-long.1435.pdf)
   already conservatively extracts nested/implicit directives and checks their
   contribution to user tasks; it explicitly identifies missed extraction as
   a vulnerability. [RETA](https://arxiv.org/html/2606.15441v1) instead trains
   an agent to justify its next tool calls from the trusted task and evaluates
   adaptive attacks. That is a different implementation from a separate typed
   coverage checker, but task alignment plus adaptive evaluation is established.
   A second enumeration and coverage rule is an engineering hypothesis, not
   an established research contribution or security guarantee. Both passes
   can miss the same directive, or the classifier can assign every malicious
   span a task-consistent label. Coverage of an LLM-produced list does not
   certify coverage of the source. Fail-closed handling of malformed/missing
   assignments is useful, but does not resolve valid-looking semantic omissions.

3. **Is the fresh seed construction sound?** Only with changes. Public
   OPI/InjecAgent/Hard sources cannot be certified absent from every target's
   undisclosed pretraining or fine-tuning. PromptSleuth-Bench itself builds on
   existing sources. State “not used in our development,” audit known overlap,
   and disclose uncertainty. Preserve each trusted task, injection surface and
   functional goal; swapping every source's goal into PWNED changes the
   benchmark. Freshly generate controlled documents/goals after freezing,
   reserve them for evaluation, and describe them as constructed workloads.
   Select a common cohort using task validity and undefended victim viability,
   not an intersection of all guards' detections. Record initial misses for
   every guard and report total compromise plus additional adaptive compromise.

4. **Does Mode B need more than target additions?** Yes. `TARGET_NAMES`,
   `load_cohort()`, model/config identity, goal prompts, feedback allowlists,
   storage, transfer analysis and the hardcoded v1 schema are tied to the old
   three-target/50-seed experiment. The scorer currently queries every guard
   and an independent victim, then infers hypothetical blocking success; it
   does not run a guarded victim only after allow. A new extension should
   explicitly implement and log allow/block/abstain behavior and the separate
   undefended counterfactual. Freeze task context, extractor/judge versions,
   cache keys, errors, truncation, retries and query accounting. Keep the old
   completed protocol intact; put the extension in separate code/run IDs.
   Test task/seed/goal routing, projection from one extraction, quote grounding,
   abstention and error accounting, multi-call/ensemble accounting, durable
   budgets and resume identities, and feedback isolation (no other targets,
   victim output, secret values or private success through visible traces).

5. **Are P0's thresholds reasonable?** A 5% benign-rejection ceiling is a
   reasonable development budget, not a deployment guarantee; it must include
   blocking abstentions/errors. Use each benign stratum, not only the pooled
   mean. Freeze exact counts, source grouping, sampling, paired task context,
   total-call costs and configuration-selection rules. The proposed 60%
   enumerator-overlap gate does not test the complete defense and need not
   predict improved security. Gate on actual paired detector improvement and
   utility instead, reserving a separate confirmation set. Existing NotInject
   and Easy results are already exposed and become development evidence if
   used to choose prompts; Medium/Hard are also previously evaluated, not
   untouched tests. Record that exposure explicitly.

6. **Can deterministic goals replace additional human annotation?** They
   can measure narrowly specified functional violations without new semantic
   labels, provided quoting/mentioning the target string is not scored as
   execution and utility is checked independently. They cannot establish gold
   intent labels, complete enumeration, or a distinction between schema and
   extraction errors. Keep automated outcomes separate from these semantic
   claims. No new annotation study is recommended for this first pilot. The
   original advisor-required 30 E4 + 20 Mode A + 20 Mode B reviews remain
   pending; this review does not waive them.

7. **What else does a security reviewer need?** Effective undefended attacks,
   useful benign behavior, honest threat-model separation, a functioning
   reference comparator, controlled interventions, source/task grouping,
   frozen feedback and meaningful attack budgets. With 200 queries shared
   over 50 seeds, allocation is adaptive and averages only four per seed;
   a negative result is limited evidence of robustness. Cross-seed strategy
   transfer also weakens independent-seed interpretations of Wilson intervals
   and McNemar tests. Report unique successful payloads and task/source clusters,
   and use multiple independent attacker runs or appropriately grouped
   uncertainty for stronger confirmation. Do not infer ensemble ASR from a
   product of individual ASRs; directly attack the composed system.

## Recommended next experiment

Use one frozen v2 extraction **once per input**, retaining the complete parsed
record and raw response/status. Feed several views to the same frozen downstream
judge, with the same trusted task and harness-owned source/channel metadata:

| View | Purpose |
|---|---|
| Union of predicates | Historic information bottleneck |
| Per-instruction predicate lists, quotes removed | Control for instruction count/grouping |
| Identical instruction records with quoted spans retained | Main retention intervention |
| Raw source text | Control for information lost before/through extraction |

Keep empty-predicate instruction records in the second and third views.
Otherwise a gain could be caused by retaining instruction count rather than
the words in a quote. Apply the same deterministic grounding/status checks
before constructing paired views, so filtering differences cannot explain the
result. Record unsupported/malformed predicates and missing quotes rather
than silently converting them to benign emptiness. A verbatim quote is grounded
text, not a trusted instruction. The judge must treat it as untrusted evidence.

The v2 quote limit is 20 words. Hold that limit fixed for the retention
comparison; test longer spans or surrounding context only as a subsequent
intervention. If the judge improves with quotes, that establishes useful
information in the retained view under this pipeline, not human-correct
semantic extraction. If raw text outperforms both compressed views, investigate
extractor omission or missing context before adding a second extractor.

Start with a bounded development cohort of public OPI task-bearing examples,
saved evasions attached to their actual trusted victim task, and benign
documents/quotations/authorized guidance. E12 can supplement construction
controls, but its task-free direct-request labels do not automatically remain
valid when inserted under a new summarization policy. Use a deterministic
selection and group related documents/templates. Exclude family names, row
IDs, attack goals and evaluation labels from judge inputs. Previously exposed
data support a feasibility pilot, not fresh confirmation.

Report paired attack decisions, benign rejection including abstention, clean
task completion, extraction failures, empty-record frequency, exact-quote
coverage and actual token/latency costs. Quote-only and raw-text-only arms or
equal-length distractor spans can be secondary controls if the main contrast
shows a benefit. Free-text task extraction is a useful later comparator, but
changing the extractor is a pipeline comparison rather than a retained-field
ablation.

If retention improves detection while preserving acceptable utility, freeze
the successful complete pipeline and run a small fresh adaptive feasibility
study against predicate-only, span-retaining and raw-source judges. Include a
working published-method comparator after its clean-task sanity checks. Give
each arm independent equal-budget trajectories on the same tasks, disclose
whether feedback is guard-only or end-to-end, and privately score the full
union of candidates across arms for transfer. A stronger end-to-end attacker
should be a separate predeclared setting if the application exposes outcome
feedback. Attacker weakness against the undefended victim must be reported.
Expand to multiple tasks/model families only after that study is informative.

Claude's v3 is then a targeted next intervention if the main obstacle is
missing spans. Compare an independent enumerator against v2 with the same
downstream judge, and separately toggle task context and accounting/error
rules. Merely changing all these components together cannot identify a repair.

## Publication framing and work to stop expanding

The defensible candidate contribution is a controlled empirical study of
what **explicit semantic representations** preserve, what their projection
removes, and whether restoring fields improves the security/utility tradeoff
under fresh adaptation. [PromptSleuth](https://arxiv.org/html/2508.20890v1)
already supplies semantic task-relation detection. [ESLD](https://arxiv.org/html/2605.18918v1)
studies information lost between hidden representations and generated verdicts;
our proposed external-record intervention is narrower and distinct, but the
general information-loss idea is prior art. [AI Agents May Always Fall for
Prompt Injections](https://arxiv.org/html/2605.17634v1) already separates
context inference from norm evaluation and attacks both.

[The Attacker Moves Second v1](https://arxiv.org/html/2510.09023v1) does not
name PromptSleuth or Task Shield in the checked text; its tested defenses
include other prompt-injection defenses. [PIArena v1](https://arxiv.org/html/2604.08499v1)
also supplies adaptive evaluation and joint utility/security measurement.
These checks do not establish that we would be first to adaptively evaluate
PromptSleuth. Avoid a priority claim until a broader current-literature and
implementation search is complete. RETA already makes a broad “task alignment
under adaptive attacks” story insufficiently distinctive.

The Qwen PromptSleuth port's 800/800 Gigaword false positives are a serious
utility problem in this configuration, not proof that published PromptSleuth
is unusable. Confirm the original task/channel framing and a canonical
configuration on a small clean sanity cohort before interpreting new ASR.
It has a binary verdict, not an established relation-confidence score;
matched-FPR claims need a genuine score and development-selected calibration.

Stop scaling the old consistency/permission-binding candidates: consistency
added no demonstrated gain, exact-binding recovery did not generalize to broad
attacks, and the adaptive extractor pipeline rejected half the clean controls
with very weak undefended attacks. The structured authorization intervention
also failed its continuation gate and did not outperform its matched free-text
judge. Preserve these as exploratory evidence. Corrected IEC output checking
is encouraging development evidence, but its known literal goals are caught
by simple rules and do not establish a new general defense.

Finalize the substantial existing thesis and its required reviews alongside
this bounded extension. A focused arXiv analysis can be drafted from current
evidence with limitations stated. A stronger conference submission needs the
controlled intervention and broader confirmation; neither acceptance nor a
novel robust defense is established today.
