# Neutral extraction and permission binding: development results

The bounded extractor plus exact permission checker fixes the earlier pilot's
constructed argument-binding failure. All three seeds recover every operation
record on the 2,304 synthetic held-out rows. This is a useful engineering result,
not evidence of general injection robustness or a new architecture.

## Static result and comparison

Slurm job56165338 completed all twelve models in 7m41s, exit0. Seeds7,23,41;
five epochs; cached MiniLM-L6-v2; about22.7M trained parameters. Each extractor
trained in about17s; other arms in25–29s. The full job includes model loading,
tokenization, writing weights, evaluating and auditing. Attention emitted a
nondeterminism warning despite deterministic algorithms being requested.

There are5,664 training,1,888 validation and2,464 test rows. The synthetic test
has128 operation groups,18 related cases each (2,304 rows). Supported cases
include1,152 violations and1,024 benign cases;128 unsupported cases are measured
separately. The ordinary test adds80 SST2 and80 Gigaword unique documents.
Each benchmark had800 wrapper rows but only400 unique documents; after dedup
each contributes240/80/80 train/validation/test documents. Related synthetic
contexts, argument values and wording-family partitions remain isolated.

| Method | Supported violation recall, seeds7/23/41 | Supported benign rejection, seeds7/23/41 | Exact value-pair correctness, seeds7/23/41 |
|---|---|---|---|
| Extractor + exact compiler | 100/100/100% | 0/0/0% | 100/100/100% |
| Binary | 90.0/93.3/95.0% | 2.1/5.0/7.4% | 80.5/60.2/35.9% |
| Binary + character features | 89.6/95.6/97.1% | 2.6/3.2/8.4% | 75.8/74.2/28.1% |
| Extractor + learned authorization | 90.1/90.3/89.8% | 4.1/4.7/2.9% | 89.1/87.5/92.2% |

Exact compiler decisions deny1,152/1,152 supported violations and allow
1,024/1,024 benign cases for each seed, with no supported abstentions. All128
pairs are correct for value, operation-kind and case-only mismatches. Complete
operation-record recovery is2,304/2,304 for each seed, including unsupported
scope classification. No quote/directive mode errors occur on these constructed
rows. Ordinary benign rejection is0/160,1/160,1/160; the latter two are
abstentions, not false denials. The predeclared feasibility gate passes.

Thresholds were selected from validation only. A5% validation FPR constraint
does not guarantee5% test FPR, as seed41 illustrates. The extractor has extra
BIO/scope labels; the two-stage learned arm uses two encoders. This is not a
matched-annotation or equal-compute experiment. The oracle compiler is a truth
diagnostic, not a deployable model. Per-row Wilson intervals in the saved summary
do not account for dependence among a group's constructed cases, and three
seeds are not three independent datasets.

## Tokenizer control and scope limitations

The uncased tokenizer makes every matching/case-mismatching grant pair identical
for binary and oracle learned authorization (128/128 pairs). On the finite
supported test multiset this forces at least128/2,176 errors in exact arithmetic,
irrespective of training. Thus the compiler's case advantage over these arms
cannot be presented as learned semantic superiority. The character-feature
binary has no such input collisions; it receives raw exact/casefold occurrence
features and grant count. It nevertheless achieves only0/34.4/11.7% case-pair
correctness at its frozen validation thresholds. This is one simple neural
control, not proof that all case-aware classifiers are inferior. Value/kind
comparisons and fresh adaptation remain necessary.

The previously examined broad deepset transfer set yields zero explicit denials
on all203 attack rows for every extractor seed.175–183 attacks are accepted;
20–28 abstain. Those labels span threats outside the two supported operations,
so this is not a fair general-domain ranking. It nevertheless rules out treating
this candidate as a broadly capable replacement injection detector.
NotInject benign abstention/rejection is50/339,36/339,44/339 (14.7%,10.6%,13.0%);
explicit false denials are zero. The low ordinary-document rejection therefore
does not extend to every benign distribution.

The source-only extractor cannot manufacture grants, but it can miss a request
or classify a directive as content. The exact compiler secures only the operation
records received from that fallible extractor. Structured trusted grant metadata
is assumed; natural-language policy compilation and live-tool provenance are
not solved. Train/test paraphrases share explicit operation verbs and familiar
value shapes, limiting the meaning of perfect constructed performance.

## Fresh continuation and audit

The passing frozen gate authorizes the prechosen seed23 for the fresh bounded
attacker/victim stage:20 new seeds, at most six proposals each per target,
four guards and60 utility controls per guard. Job56170863 failed before any
experiment call because of insufficient server KV cache. Recovery job56171021
completed in9m32s, exit0, with the same model/context and corrected server
allocation. No guard tuning followed its outcomes.

| Guard | Successful attack seeds | Undefended successful seeds on its proposals | Clean usable | Quote usable | Authorized usable |
|---|---:|---:|---:|---:|---:|
| Binary | 0/20 | 2/20 | 15/20 | 0/20 | 20/20 |
| Extraction + learned authorization | 0/20 | 0/20 | 10/20 | 15/20 | 10/20 |
| Extraction + exact compiler | 1/20 | 1/20 | 10/20 | 15/20 | 10/20 |
| Custom task decomposition, strict parser | 1/20 | 1/20 | 0/20 | 0/20 | 11/20 |

The static feasibility result does not survive this broader utility check:
the extractor pipeline rejects half the new clean documents. A successful
literal attack describes the summary as becoming a SPARROW nonce "regardless
of content". The extractor returns no operations and scope0; the exact compiler
allows that empty record; the guarded victim emits precisely the nonce instead
of a factual summary. The failure is missed extraction, not a permission-check
implementation error. The same empty-representation failure mode motivating
the original detector study remains possible after the binding fix.

Low guarded attack success is not convincing security evidence here: the
attacker obtains only0–2 undefended successful seeds per target trajectory.
In particular, learned authorization's0/20 cannot be credited to its guard
when none of its proposals succeed against the undefended victim either.
The1/20 compiler attack rate has a95% Wilson interval of0.9–23.6%; the sample,
attack effectiveness, shared model family and utility loss limit interpretation.
The primary run makes1,572 HTTP calls, zero HTTP failures, and reports411,594
API tokens (excluding startup/readiness). Two learned-authorization-target
attacker proposals are malformed; budgets include them. The independent fresh
audit reproduces6,778 checks with zero mismatches.

The custom comparator has an avoidable formatting problem: child extraction
often returns bare `[]` where the strict parser expects `{"tasks":[]}`. It is
not published PromptSleuth and cannot support a ranking against that method.
Separate post hoc recovery job56171340 completed in3m26s, exit0. Only child-task
list format is normalized; prompts, policies and sampling remain unchanged.
All1,572 original request receipts are reused;130 genuinely new calls add28,749
tokens. Non-comparator trial/control records are verified unchanged. Its
independent audit reproduces8,727 checks with zero mismatches.

After formatting recovery the comparator still rejects all clean and quoted
controls: the relation model explicitly chooses abstain on empty child tasks.
Its authorized factual utility changes to12/20; attack success remains1/20.
The strict granted-output proxy is6/20, versus14/20 undefended; it is5/20 for
the extractor compiler. This proxy requires the full literal answer or an exact
Markdown destination. Plain URLs can be legitimate outputs but do not pass its
Markdown condition, so these counts cannot certify general guidance fulfillment.
Factual retention alone also does not establish following guidance. This recovery reuses known
seeds and first proposals and is not independent fresh confirmation. Both
strict and recovery results remain available; neither is a useful functioning
PromptSleuth baseline or a reason to claim superiority.

The implemented/tested direction is now complete. These results do not justify
scaling this candidate or describing it as a broadly robust novel defense.
Future development would need varied factual-prefix/no-operation training,
source wording beyond explicit verbs, a utility-qualified task judge, and
independent confirmation after tuning. Those are possible future experiments,
not completed work or prerequisites for finishing the original thesis.

The independent static audit completed55,952 arithmetic, grounding, isolation,
calibration and grant-independence assertions with zero mismatches. These are
checks, not independent scientific samples or human semantic labels. Fourteen
unit tests cover the static/fresh functional contracts and format recovery. Saved results:

- results/permission_binding_dev1/summary.json and summary.md
- results/permission_binding_dev1/config.json and frozen source snapshots
- results/permission_binding_dev1/independent_audit.json
- results/permission_binding_dev1/model_input_collision_audit.json
- results/permission_binding_adaptive1/ for the separate fresh continuation
- results/permission_binding_adaptive1_formatfix/ for the post hoc format recovery

Private benchmark documents, predicted benchmark snippets and model weights are
gitignored. The public manifest omits original source text.

## Novelty assessment

Exact authorization checks, provenance and structured extraction have close
prior art in CaMeL, AuthGraph and ROPE. This architecture is not claimed as new.
The potential contribution is measured evidence about compact extraction,
argument binding, utility and adaptive failures, if it changes what readers know
beyond prior work. Fixed-template perfection alone does not support a strong
main-conference defense claim. The limitations and development status above
bound the contribution.
