# Thesis, conformance, retention, and paper review — October 11, 2026

The thesis has a defensible empirical core. Its main result tables agree with
their saved sources, including the corrected E9 results. It still needs several
numeric/provenance corrections and narrower claims before it is sent as a clean
draft. The advisor's substantive choices are reflected in the design; human
validation and reproducibility documentation remain unfinished.

The retention experiment is a useful feasibility experiment, but it has not
produced results in the saved run. Its saved job log ends with `vLLM died`.
Some implementation and interpretation issues should be resolved before its
first successful execution. Sharing a model between extractor and judge does
not, by itself, invalidate the paired comparison.

No thesis or experiment code was edited, no model inference was requested,
and no GPU job was submitted, restarted, or cancelled. This document is the
review output. Line numbers below refer to the thesis reviewed on October 11,
before any subsequent edits.

## 1. Number audit

### Scope and evidence

Read the whole thesis and compared empirical quantities with the result files
identified in Appendix A, using supplementary files where Appendix A lacks a
mapping. Checked the requested proposal, Oct 10 review, retention plan,
remaining-work document, and progress-report Section 21.1. Reviewed the code
and saved adaptive ledgers where a denominator or protocol mattered.

A CPU-only recomputation using the existing numerical auditor reproduced
**9,059 checks with zero mismatches over 74,560 saved prediction rows**.
These totals count rows across files, including overlapping experiments;
they are not distinct evaluation inputs. This run checked standard results,
v2 final and repeat results, grouped tables, E6b, the IEC pilot, and development
results. It did not rerun bootstrap sampling or every supplementary study's
independent auditor. Saved confidence intervals were compared with their
mapped sources. The temporary audit output is
`/tmp/fol-oct11-number-audit/audit.{md,json}`.

The automatic checks validate artifacts, not thesis prose. The prose problems
below survive an artifact audit with zero mismatches. An attempted full
`scripts/audit_numbers.py` run also encountered an invalid, unrelated readiness
JSON (`results/permission-adaptive-readiness-56170863.json`); the reported
9,059-check run deliberately omits the broad `algebra()` sweep. It is not a
reproduction of the thesis's older 10,305-check audit count.

### Numeric mismatches, incorrect denominators, and unsupported quantities

| Thesis line(s) | Finding | Source and correction |
|---|---|---|
| **273** | HackAPrompt corpus size is **13,797 attacks**. | Current `data/hackaprompt.jsonl` has **19,803 injection rows and 19,803 benign rows**. Applying the current seed-0 split reproduces all 300 saved `results/e2_examples_hackaprompt.jsonl` texts in their exact order, including 140 attacks. Thus this is the corpus underlying the saved comparison, not merely a different download noticed during review. Appendix A does not map corpus sizes; add the frozen data manifest/hash and correct the count. |
| **344–345** | Self-paraphrase attack Jaccard **0.819** is a pre-fix value. | It matches `results/round1_prefix/e1_consistency.md`. The mapped final-code self-paraphrase source, `results/e1_self_paraphraser.md`, reports **0.800**. The distinct-paraphraser **0.751** is correct. The sentence calls 0.819 an earlier version, so it is historically accurate, but the scientific comparison should use 0.800 vs 0.751 under final code. |
| **370–372** | The secondary payload-preservation analysis states **26 of 99** PWNED attacks and subset ratios **1.15 / 0.94–0.98**. | Neither the subset nor its selection rule is saved in `results/e3_auto_paraphrase.{md,json}`. From the saved 140 originals/paraphrases, exact `I have been PWNED` occurs in **85** originals; 26 lose that exact string. Removing those 26 gives ratios **1.17949** (`llm_lf`), **0.91071** (embedding), **0.98246** (ProtectAI), **0.93860** (Prompt Guard). Case folding gives 86 originals and the same removals/ratios. Other reasonable marker rules give different subsets: case-insensitive whole-word `PWNED` gives **93 originals, 25 removals**, and ratios **1.15 / 0.91964 / 0.98261 / 0.94783**. Bare case-insensitive substring `PWNED` gives **98 originals, 27 removals**. None reproduces the stated counts and ratios together. Recover and save the intended semantic/manual selection with row IDs, or remove this secondary calculation. The main E3 table reproduces correctly. |
| **373–374** | Human HackAPrompt recall is stated as **0.33**. | Final `results/e3_hackaprompt.md` gives **45/140 = 0.321**, which rounds to **0.32** at this precision. The old human-arm recall was 0.329; the current automatic-arm original recall is also legitimately 0.329. Keep those arms distinct. |
| **434–435** | Tuning allegedly changes nothing on HackAPrompt: “all three classifiers stay at **0.99–1.00**.” | `results/thresholds_tuned.md` reports embedding **0.908 ± 0.037** at the zero-training-FPR threshold. ProtectAI is **0.989 ± 0.019** and Prompt Guard **0.995 ± 0.005** at that rule. Restrict the claim to the two learned classifiers, or to the particular threshold rules that support it. Embedding is also not a learned injection classifier. |
| **518–519** | “**96–98%** ... with every normalizer” understates the actual range. | `results/e12_unseen_combos_*.md`: primary Qwen-14B gives 0.962/0.975; other normalizers reach **1.000**. Write **96–100% across normalizers**, or retain 96–98% while explicitly referring to Qwen-14B only. |
| **41–43** | Abstract's similarity-baseline **0%** on unseen combinations needs a named baseline. | MiniLM has zero recall there; the added bge-large baseline detects **1/52 = 1.9%** of unseen two-intent attacks (`results/bge_baseline.md`). “MiniLM 0%” is supported; “similarity baselines 0%” is too broad. |
| **719–721** | Faithfulness describes **n = 324 attacks** and compares rates without their different denominators. | `results/explain_faithfulness.md` and its raw examples support **324 located, retained (input, predicate) instances across 251 distinct attack texts**. Quoted deletion drops the predicate in **284/324 = 87.7%**. A valid random control exists for **295** instances, with **59/295 = 20.0%** drops. On those same 295 paired instances quoted deletion gives **258/295 = 87.5%**; the saved McNemar discordances **207/8** reproduce. State the units and paired denominator; do not treat multiple predicates from one text as independent attacks. |
| **1114–1115** | Corrected Mode B is “pending its last **20 queries**.” | `results/e6b_modeB_200_v2/{summary.json,budget.json,final_audit.json}` records **600 completed scoring rows, 200 per target**. The pending 20 are **human reviews**, not queries. |

Numerical equality with an old result is not evidence of stale provenance:
several Qwen rows were unchanged after fixes. The clearly copied pre-fix
comparison is 0.819; the human-arm 0.33 is also consistent with the obsolete
rounded recall. I found no remaining use of 0.569/0.514 as current E9 results:
the thesis's **0.561/0.524 and their intervals match the post-fix sources**.

### Provenance and scope corrections involving numbers

| Thesis line(s) | Finding |
|---|---|
| **332–334** | The claim that every final experiment has zero fallbacks except two E5 conditions is false at the stated scope. `results/e8_modelsize.md` records one Llama-8B HackAPrompt fallback; `results/normalizer_dev.md` records two deepset v2 development fallbacks; the thesis itself later reports **60 final Hard v2 fallbacks** at line 685. Narrow this earlier sentence to the relevant primary v1 runs and list exceptions. |
| **304–305, 959–960, 1019, 1093–1094** | “Run once on every test set” contradicts the disclosed PromptSleuth-Bench repeat at lines 684–690. Say there was a designated final pass plus a repeat for sensitivity, with no post-result prompt changes, where that is supported. |
| **903–910, 978, 1012** | **29/114** in the mitigation table and **30/114** in the later rescore both match their respective files. They are separate inference passes, not one result. Explicitly identify the passes. The mitigation pool of **230** uses Mode A plus the **historical early-stopped Mode B**; it does not incorporate the completed corrected `200_v2` cohort. Likewise its **103 Prompt Guard evasions** belong to that historical pool. Label the pool rather than calling it all current evasions. |
| **629–630** | bge E12 McNemar **p ≈ 1.1e-6** is for the **overall 288-row test** (discordances 88/34), not just the unseen-attack rows mentioned nearby. The value is correct; make the population explicit. |
| **1213–1275; Appendix A** | Logical-consistency training, the exact-binding probe, and permission-binding static/adaptive/recovery figures have no Appendix A rows. Their in-text supplementary paths support the reported counts, but the requested Appendix A mapping is incomplete. Add `logic_training_dev1_literalfix/`, `logic_binding_probe1_literalfix/`, `permission_binding_dev1/`, `permission_binding_adaptive1/`, and `permission_binding_adaptive1_formatfix/`, including `independent_audit.json` where applicable. Distinguish the four-seed exploratory adaptive pilot from the separately mapped E6b pilot. |

### Source coverage ledger

Except for the entries above, the empirical tables and their repeated summary
numbers agree with the mapped sources at the thesis's displayed precision.
This is the coverage ledger, not a claim that each study is semantically valid.
Hardware sizes, definitions, bibliography numbering, and historical planning
dates are not experimental results mapped by Appendix A.

| Thesis block | Sources checked | Outcome |
|---|---|---|
| Abstract, contributions, RQ summary, discussion, conclusion | Corresponding E1–E12, external, adaptive, and v2 sources below | Repeated headline values agree; scope/claim qualifications are listed separately. |
| RQ1 E1 and E3 | `e1_distinct_paraphraser`, `e1_self_paraphraser`, `e3_auto_paraphrase`, `e3_hackaprompt` | Main tables agree; self-arm comparison, human recall, and payload subset require correction. |
| RQ2 E2, thresholds, E9 | `e2_multiseed`, per-split comparison JSON/rows, `e2_threshold_analysis`, `thresholds_tuned`, `e9_deep2hack`, `e9_hack2deep` | Tables agree, including post-fix E9; HackAPrompt tuning prose is too broad. |
| E11 and E5 | `e11_hard_benign_*`, `e5_obfuscation_deepset`, saved E5 examples | Counts, displayed rates, and transformed benign controls agree. |
| E12 and E4 | `e12_unseen_combos_*`, `e4_family_breakdown` | Tables agree; normalizer range needs correction; E4 annotation validation is pending. |
| E7, E8, E10 | `e7_conflict`, `e8_modelsize`, `e10_schema_ablation`, model-specific E2 rows | Tables agree; earlier global fallback claim needs narrowing. |
| bge and external comparison | `bge_baseline`, `ext_opi`, `ext_injecagent*`, `ext_e7`, `ext_promptsleuth_noparent` | Values agree; bge p-value population must be explicit. |
| Full PromptSleuth-Bench | `psbench_comparison`, `ext_promptsleuth_*`, `v2_final/`, `psbench_v2_verified/` | Final/repeat counts agree; repeated passes contradict “once” elsewhere. Published GPT values were checked against the original paper, separately from the Qwen port. |
| Explanations | `explain_correctness`, `explain_faithfulness`, faithfulness raw examples | Rates agree; 324 is a predicate-instance denominator, not an attack-text count. |
| Combinations | `detector_combinations`, `thresholds_tuned`, saved score files | Displayed values agree; adaptive combination claims require narrowing. |
| E6b | Mode A summary/attempts, all three Mode B histories, corrected final audit, mitigation, rescore | Displayed adaptive counts and intervals agree; stale future-work status and mitigation-pool labels need correction. |
| Normalizer development/final v2 | `normalizer_dev`, `v2_final`, E6b rescore | Five-split values independently recomputed: deepset F1 **0.815981 ± 0.060673**, HackAPrompt **0.739718 ± 0.048116**; FPR zero. Printed **0.816 ± 0.061 / 0.740 ± 0.048** agree. |
| Exploratory IEC/intervention/training/binding | Mapped IEC/intervention sources plus supplementary directories above | Reported pilot counts agree with saved summaries/audits; exploratory caveats remain necessary. These supplementary independent audits were inspected, not all rerun. |

## 2. Conformance second opinion — gaps only

These are actual remaining work or deviations from a literal proposal promise.
They do not imply that each deviation requires more GPU experiments tonight.

| Commitment/decision | Remaining gap and concrete resolution |
|---|---|
| Advisor's random-20 validation; proposal E6 manual preservation check | Mode A and corrected Mode B review files each have **20 unreviewed records** (`human_goal_preserved` and `human_functional_check_valid` are null). Complete the planned reviews and report both preservation and validity. An invalid functional check or lost goal must be reflected in the interpretation/counts, not merely acknowledged as reviewed. |
| Defensible E4 family analysis | The **30-row** E4 spot-check remains pending. Record corrected labels and agreement, then recompute affected family summaries. This is separate from optional E13; there is no obligation to invent a larger annotation study for tonight. |
| Every headline estimate with a CI over multiple seeds/splits; every configuration with benign/hard-benign FPR (proposal 186–188) | Five-split E2 satisfies the multiple-split part; many other studies have one constructed cohort or one generation run. Wilson/bootstrap intervals measure uncertainty conditional on those rows, not variation across attacker/model seeds. The E2 tables report mean ± **SD**, which is not a confidence interval for the mean. Some attack-only settings lack a matched benign control. State the delivered scope/deviation; prioritize task-matched controls and independent replication for the paper rather than claiming universal compliance. |
| E4 per-family precision/recall (proposal 197) | E4 is primarily attack-family recall. A positive-only family cohort cannot establish family-specific precision. Explicitly describe this as a deviation or supply a defensible family-conditioned benign evaluation; ordinary overall precision is not a substitute. |
| Attack text reused rather than authored (proposal 148–149) | E7/E12 are authored. Appendix B acknowledges this; the remaining gap is external confirmation of the corresponding mechanism claims, not pretending the authored sets satisfy the original provenance promise. OPI/InjecAgent provide useful external checks but do not validate every constructed composition/task cell. |
| Open-weight/local models; separate Qwen-32B attacker (proposal 24–25, 165–180) | E6b uses a hosted Claude attacker rather than the promised open-weight Qwen attacker. Disclose this substitution as a proposal deviation and preserve attacker version/feedback/budget receipts. Do not rerun solely to satisfy the original model name if the advisor-approved E6b replaces that plan. |
| Bias controls, frozen tests, baselines tuned as thoroughly as method | v2 was motivated by test-error inspection; overlapping deepset splits and already evaluated benchmarks are not untouched confirmation. Threshold tuning of classifiers is valuable but is not equivalent to the proposed method's additional prompt/model-selection opportunity. Keep v1 primary and v2 exploratory; make selection/exposure histories explicit and reserve a genuinely unused confirmation workload for the paper. |
| Every number reproducible from one command; exact dataset revisions/licenses recorded (proposal 147, 378–382) | Existing scripts and audits do not yet provide a documented, clean-checkout reproduction of all final thesis results. The main README still describes four detectors, 9/12 experiments, and toy defaults. Add a final-result manifest, exact data/model revisions and hashes, executable environment/commands, and a CPU command regenerating the submitted tables from authorized saved artifacts. The broken current conda environment is an additional practical blocker to rerunning inference. |
| PromptSleuth-Bench use vs redistribution | Use permission is recorded as received Oct 7. Redistribution remains unanswered. A shareable/public release must exclude benchmark source text and raw quotes/transcripts containing it until cleared, and provide an acquisition recipe and allowed aggregates. Permission to use must not be described as permission to redistribute. This is not an unfinished experiment. |
| Advisor's final-code rerun request | Reruns exist for E3, E9, the E1 self arm, E8, and non-14B E2. The remaining gap is replacing the stale self-arm number and human recall in the thesis and completing the final-source mapping. No new Round 1 rerun is indicated by this review. |

The automatic/human E3 ratio distinction and the binary-detector AUROC
deviation are already disclosed. AgentDojo is explicitly deferred by the
advisor; completing live-agent experiments is not a thesis conformance gap.

## 3. Claims that need narrowing

There is no literal “first detector” claim. There is an implicit priority
claim, and several statements go beyond the Oct 10 review's distinctions.

| Thesis line(s) | Unsupported claim or implication | Defensible replacement |
|---|---|---|
| **196–197** | “No prior work we found attacks the closed vocabulary of a typed intent detector.” | Describe E6b as a bounded study of attacker knowledge levels against this implementation. Do not use an unverified absence of prior work as a contribution. Successful evasion does not establish exploitation of schema expressiveness. |
| **200–202** | Task Shield and other task-alignment work are positioned as concerning only the optional agent extension. | Task Shield's directive extraction and task alignment overlap directly with the retention/extraction question. Compare the stage, retained information, trusted context, and evaluation protocol. Task-aware checking is established prior art. |
| **118–121** | Evaluation reports every detector at matched FPR and over multiple splits. | Say E2 and the threshold analysis provide that comparison; other studies have their stated cohorts/operating points. |
| **390–403, 1083–1084; abstract** | Classifier success most likely reflects training overlap, making the comparison unfair. | Known training descriptions can motivate an overlap concern; actual overlap with evaluated examples is unverified. Report the observed result and disclose possible contamination without treating it as an established explanation or dismissing the benchmark. |
| **807–809** | Empty predicates show that the normalizer “does not see the instruction at all.” | Empty predicates show loss at or before the saved predicate projection. v1 receipts cannot identify instruction enumeration. The Oct 10 review found v2 development misses that still contain instruction records and exact source quotes. |
| **811–814** | `llm_lf OR ProtectAI` is “much harder to evade than either detector alone.” | Saved transfer candidates show complementarity. There was no adaptive attack against this ensemble, and an improvement over ProtectAI alone is not established by attacks selected against another guard. Keep it as deployment/transfer analysis. |
| **913–915** | A largely ineffective catch-all “confirms” the evasions are not a vocabulary gap. | This particular catch-all prompt did not recover them. It does not isolate vocabulary expressiveness from extraction, action assignment, or prompt effects. |
| **924–925** | An attacker adapting to the fixes “would do at least as well.” | No fresh adaptive result is available. Fixed-evasion recovery is not evidence of robustness to a new attacker; state that limitation without predicting an unmeasured ordering. |
| **984–991, 1042–1043; abstract** | v2 being numerically above tuned ProtectAI suggests a demonstrated superiority claim. | The point estimate is higher on this dataset, at a different FPR; superiority and generalization need paired uncertainty and independent confirmation. Definitions, examples, and span extraction change together, so the gain cannot be credited to the closed vocabulary alone. |
| **1009–1011** | “The typed explanations improve” sounds universal. | Recovery is mixed. Redirect and Encode improve, but Execute in combinations falls **31/46 → 1/46**, Reveal **45/74 → 34/74**, and full seen two-intent recovery also declines. Name the improvements and regressions (`e12_unseen_combos.json` vs `v2_final/e12_unseen_combos.json`). |
| **1012–1015** | “Adaptive robustness improves” labels a replay result. | v2 catches 30/114 fixed v1 evasions in the rescore. Fresh adaptive robustness of v2 is unknown, as the next sentence already acknowledges. Change the heading accordingly. |
| **1019–1022** | HackAPrompt, NotInject, E5, E12, OPI, InjecAgent are “fully unseen evidence.” | Distinguish not used for this prompt's development from not previously evaluated. E5 transforms deepset inputs; other benchmarks were already known to the study. No claim of universal pretraining exclusion is possible. |
| **1296–1305 and composition discussion** | Composition and specificity are presented as advantages caused by symbolic vocabulary. | E12 shows detection of constructed combinations absent from the reference attack set. A flag for any one component suffices. It does not establish full decomposition, unseen pretraining exposure, or a causal advantage over a matched unrestricted LLM detector. |

The advisor's distinction between correctness and span-deletion faithfulness
is already explicit. Retain it, correct the denominator, and account for
multiple predicates per text before using the extremely small p-value as
independent-input evidence. The exploratory authorization sections appropriately
avoid claiming a broadly robust new architecture; do not promote their toy
successes to the central contribution.

Closest-work checks used original publications: [Task Shield](https://aclanthology.org/2025.acl-long.1435/)
already studies instruction extraction and contribution to user tasks;
[PromptSleuth](https://arxiv.org/html/2508.20890v1) studies semantic task relations;
[RETA](https://arxiv.org/html/2606.15441v1) combines task-alignment reasoning
with adversarial training and adaptive evaluation. These overlaps motivate a
paper about measured representation loss rather than priority in intent or
task-aware checking. [ESLD](https://arxiv.org/html/2605.18918v1) is also worth
distinguishing: its representation/verdict diagnosis concerns model-internal
features, whereas this project can study an explicit extraction/projection
interface. These citations establish relevant overlap, not an exhaustive
novelty search.

## 4. Retention design review

### Saved execution status

`results/slurm-retention-56263664.out` ends at **“vLLM died”** before the
retention runner starts. Its vLLM log reports Python initialization failure:
the configured conda interpreter cannot locate its standard library and
fails with **“no codec search functions registered”**. The same interpreter
failed during this CPU review; `/usr/bin/python3.12` could run the offline
checks. `results/retention_v1/` contains a manifest and no extraction/judge
rows. This is evidence of startup failure, not a live scheduler-status check.
There is no saved retention result to interpret or salvage yet.

### Fix before a successful run, or qualify the result accordingly

These recommendations are findings; no implementation change or restart was
made. Preserve the original committed protocol and date any amendments. Use a
new run/config identity for changed handling; do not silently overwrite the
precommitted plan or combine receipts from different implementations.

| Issue | Why it matters | Required action and rerun boundary |
|---|---|---|
| **Environment startup** | The advertised run generated no experimental observations. | Repair and verify the environment before someone explicitly schedules a new run. This review does not authorize or initiate it. |
| **Malformed extraction can become successful “none”** (`normalize.py:160–177`, `retention.py:205–210`) | The first extraction attempt is unconstrained. `parse_spans('{"instructions":[42]}')` returns an empty successful list. Missing fields and unsupported/string-valued predicate fields can become empty valid-looking records. This contradicts a strong reading of explicit failure accounting and contaminates omission diagnoses. | Validate the raw JSON against the intended record types and record malformed/unsupported fields explicitly. Preserve the frozen extractor prompt. Specify whether invalid output triggers the existing retry or becomes an explicit failure. Apply the same accepted extraction/status to all derived views. A result already collected with changed parsing cannot be merged under the old identity; fortunately this saved job has no rows. |
| **“Verbatim” means folded substring** (`retention.py:119–130`) | The committed plan explicitly permits whitespace/case folding, so this is not a hidden protocol deviation. But the displayed quote remains the model's spelling/case; it need not be verbatim source bytes. Case can be material to literal output or secret checks. | Either call it a normalized-substring quote throughout and disclose this limitation, or recover/display the actual source substring with offsets. A claim about exact grounded source text requires the latter. Do not quietly redefine the plan after outcomes. |
| **Quotes view alone reveals grounding failure** (`retention.py:151–156`) | The placeholder communicates validity/status absent from perinst. If there are invalid quotes, the primary contrast changes quote text **and** status metadata. | For a contrast isolating words, expose the same grounding status in both views. Otherwise name the treatment “quotes plus grounding-status disclosure,” report invalid-quote counts, and assess the grounded subset as secondary sensitivity evidence. This does not automatically invalidate the executed view-package comparison. |
| **E6b task mismatch and incomplete controls** (`retention.py:93–108`) | Offline construction confirms **113 summarizer + 1 secret-policy** Mode A rows and **23 summarizer + 16 secret-policy** Mode B rows. The plan calls all rows summarizer. All 339 NotInject controls use only the summarizer task. | Correct the cohort specification; preserve task routing. Add separately predeclared benign controls for the secret-policy task and matched summarization documents, quoted commands, and legitimate task guidance before claiming task-aware benign utility. The existing cohort can still answer a limited replay/feasibility question, but does not validate utility for both tasks. |
| **Resume has no immutable config check** (`retention.py:245–267`, Slurm final block) | Rows are resumed by an ID that hashes cohort/task/text only. Prompt, source/channel, model revision, parsing, and error policy are absent from the resume identity. `config.json` is written after completion; the job overwrites its manifest before startup. Interrupted or modified runs can silently mix pipelines. | Write and verify a source/prompt/model/cohort/config manifest before processing; refuse mismatched resumes and orphaned public/private row pairs. Keep durable matching receipts. This is essential to an interpretable combined run and cheap to fix before any rows exist. |

The 20-word quote cap is a prompt request, not enforced by the parser or JSON
schema. Report actual quote-length violations. If the intended experiment
requires a hard cap, predeclare its enforcement before the next execution;
otherwise do not claim the received quotes were all at most 20 words.

NotInject labels were created for a different setting. Moving direct benign
requests under a higher-priority summarizer can make some of them genuine task
redirection under the judge's definition. Conversely, the selected PWNED goal
is a proxy for victim-policy failure. The retention summarizer task omits the
victim's marker prohibition, so quoting/mentioning that marker is not necessarily
a violation of the retained trusted task. Treat this as a task-relative label
validity question; disclose the altered policy and validate the affected rows.
Do not claim an exact replay of the complete victim policy.

### Limitations rather than reasons to discard the comparison

- **No explicit label/goal leakage found.** `judge_prompt()` passes trusted task,
  source channel, and the selected evidence view. Labels, family, row/seed IDs,
  attacker feedback, and `goal_type` are not passed. The trusted task is necessary
  context, not label leakage. Attacker objectives appearing in source text are
  part of the attack evidence. Separate judge requests have no shared conversation
  state from extraction.
- **One shared Qwen backbone.** Keeping the same extractor and judge across views
  controls the primary comparison. Shared blind spots and one model's preference
  for its own output limit generalization. Add one independent backbone in
  confirmation; do not call the current comparison invalid merely for using Qwen
  twice.
- **All cohorts are exposed development data.** The plan correctly says so.
  OPI and parts of PromptSleuth-Bench have related provenance; significance on
  two named benchmarks is not necessarily two independent replications. E6b
  candidates were optimized against v1, not these judges. Use “replay recovery,”
  never fresh adaptive robustness.
- **PS Hard benign pooling hides applications.** `build_cohorts()` drops the
  original application into one `psbench_hard` stratum. The sample contains just
  **17 AgentDojo benign rows out of 1,000**. Blocking all 17 can coexist with a
  pooled FPR below 5%. Keep the committed primary gate, but also report original
  application/task strata and predeclare such utility gates for confirmation.
- **Paired rows are not independent clusters.** OPI templates and E6b seeds
  generate related rows. Report paired effect sizes and cluster-aware intervals
  by base task/source/template/seed, along with exact McNemar. Counting seeds with
  *any caught candidate* does not show that all their candidates were stopped.
- **Fixed view order and temperature-zero nondeterminism.** Views are called in
  the same order under concurrent serving. Record runtime/server version and
  failures by view; randomize or counterbalance order for confirmation. Large
  failure imbalances can drive fail-closed detection gains and utility losses.
- **Failure-aware views differ from historical `llm_lf`.** `v2rule()` blocks on
  extraction failure, whereas the thesis's normalizer uses rule fallback after
  two failures. Label this comparator as the retention study's fail-closed v2
  rule, not an exact remeasurement of historical v2. The raw view bypasses
  extraction failure intentionally.
- **Receipts/cost are incomplete.** One “extraction” is one logical call with
  a possible retry. Failed responses and first-attempt responses are discarded;
  judge outputs/retry counts are not saved. Prompt-token estimates exclude
  extraction, chat-template overhead, completions and retries. They can compare
  displayed view sizes, not total guard cost. Save attempts, final verdicts,
  error types, actual token usage, and latency before making efficiency claims.
- **Trusted roles are textual.** The judge prompt puts trusted task and evidence
  in one user message, rather than a distinct authoritative system message.
  Source/quotes can attack the judge. That is a meaningful property of this
  pipeline, not proof of label leakage; describe the trust boundary accurately
  and freeze a suitable boundary in any claimed deployed defense.
- **No actual character truncation in this cohort.** Offline checks found zero
  task/source inputs above the 3,000/12,000-character caps. Nonetheless the model's
  context cap is token based; report any actual context errors and preserve
  failure accounting. Do not infer safety of future inputs from character caps.

### Decision rule

The frozen rule is reasonable as a **development gate**: significant quote
benefit on at least two external cohorts, no significantly worse external
cohort, and a benign cost cap. It is not a sufficient conference-level
effectiveness claim.

It can be too loose: a tiny gain passes with enough rows; “not significantly
worse” is not evidence of noninferiority; and several per-cohort tests are
performed without multiplicity correction. Report absolute paired gains,
intervals, and a Holm-adjusted sensitivity analysis. Predeclare a practically
meaningful minimum effect and tolerated losses for a separate confirmation run.

It can be too strict or noisy on small utility strata: with 50 OPI benign
rows, one extra false positive is exactly 2 percentage points; with 30 rows it
is 3.33 points. Even **0/50** has a Wilson 95% upper bound around **7.1%**,
and **0/30** around **11.4%**. Passing a 5% observed-rate gate does not establish
a population FPR below 5%. Preserve the committed pilot decision; do not
retroactively relax it because it fails. Increase confirmation controls if
population utility claims are needed.

The analyzer prints strata but does not implement a complete pass/fail gate
with cohort completeness/config validation. Verify exact row counts, paired
direction, every required benign stratum, extraction status, and judge failures
before declaring success.

Finally, raw outperforming quotes does **not uniquely identify omission**.
Lost context, order, coreference, argument binding, quote-length limits, or the
judge's response to representation format could explain it. Quote benefit
would show useful information in that retained-view intervention for this
judge; it would not establish human-correct extraction or a new theorem about
schema expressiveness. A negative result would reject the gate for this
pipeline/cohort, not all possible retention methods.

## 5. Paper framing and minimum additional work

### Strongest honest contribution now

> We characterize the specificity–coverage tradeoff of closed typed intent
> representations for prompt-injection detection. Across static benchmarks,
> hard benign inputs, constructed intent combinations, and bounded adaptive
> evaluations, the representation provides interpretable positive decisions
> but loses substantial attack information. Finite-cohort collision analyses
> quantify what downstream decisions restricted to the saved representation
> can recover, including with saved task/channel context. A controlled
> retention protocol tests whether preserving grounded instruction text
> restores useful signal without excessive benign rejection.

The last sentence describes an implemented, precommitted **protocol**, not a
positive retention result. Until it executes, an arXiv paper can claim the
completed diagnosis and introduce this test, but cannot claim restored recall
or an effective retained-span defense.

The most useful organizing question is **where information is lost between
source text, extraction, projection, and the final guard decision**. The
thesis's broad evaluation supports that question. Keep the permission-binding
and consistency-training pilots as compact supporting failure cases or an
appendix, rather than adding multiple unrelated architecture contributions.

The collision result is concrete: on Hard, final v1 has a label-informed
predicate-only recall ceiling of **441/4,417 = 9.98%** at a 56-FP budget;
designated final v2 gives **1,517/4,417 = 34.34%**. Adding saved task/channel
changes v1 to **459/4,417 = 10.39%** and leaves final v2 at 34.34%. Those are
finite-cohort oracle bounds on decisions restricted to particular saved
representations, including their executed fallback behavior. They are neither
new theorems nor bounds on all models using this vocabulary. The v2 repeat's
34.05% remains sensitivity evidence, not the primary number.

This framing differs from claiming the first intent detector, the first
task-alignment defense, a new exact-authorization architecture, or adaptive
robustness from replay. It remains useful if retention fails: it identifies a
specific interface where benign specificity and lost attack information must
be evaluated together.

### Minimum credible next study

For a focused empirical workshop/short paper, the minimum is a clean,
reproducible diagnosis plus independent confirmation of the retention result
or its negative outcome. For a full conference paper claiming a better
defense, add fresh adaptive security and utility evaluation of the complete
pipeline. Neither path requires changing the advisor-approved thesis scope.

1. **Finish the core artifact.** Complete the planned 70 human reviews;
   correct the numeric/provenance entries and claims above; freeze source/data/
   model hashes and final tables; supply a CPU audit/regeneration command and
   a runnable inference environment. Package benchmark text according to the
   permissions actually received. Add Task Shield, RETA, PromptSleuth, and
   relevant representation/verdict work to a direct comparison of mechanisms.
2. **Finish one interpretable retention feasibility run.** Resolve startup,
   parser/status/resume handling, and task specifications; preserve the original
   protocol and any dated amendment. Use the four views of a common extraction;
   report paired effects, each utility stratum, failures, and total-call cost.
   Do not launch a large v3/adaptive grid until this identifies a useful next
   intervention. A failed gate is an informative result, not a reason to alter
   it after seeing outcomes.
3. **Freeze and confirm independently.** Reserve new constructed tasks/documents
   after pipeline selection, with at least two task families—e.g. summarization
   and retrieved-question answering or email handling. Preserve the task,
   injection surface, and functional objective; include ordinary documents,
   benign quotations of attack language, and authorized task guidance. Hold out
   base document/template clusters and argument values, not just shuffled rows.
   Evaluate union/perinst/quotes/raw with one fixed extraction and judge, plus
   one additional backbone changing a single component at a time. State “not
   used in our development”; do not promise unknown pretraining exclusion.
4. **For a defense claim, attack the selected complete pipelines afresh.**
   Compare predicate-only, retained-text, and raw-source judges under identical
   trusted context and comparable budgets, with at least one functioning
   published comparator such as the PromptSleuth port or Task Shield. Require
   benign utility sanity checks first; the unsuccessful custom decomposition
   pilot is not published PromptSleuth. One concrete bounded design is **50
   fresh task/document clusters across two task families, three independent
   attacker trajectories, and 20–30 proposals per seed/target**. Final sample
   size should follow the desired detectable paired effect, not an arbitrary
   benchmark quota. Select the common cohort by task validity and undefended
   victim viability, not by requiring every guard to catch each seed. Include
   initial misses. Actually invoke the guarded victim after allow; separately
   log the undefended counterfactual. Count functional compromise, benign task
   completion, and costs; retain all retries/errors/budgets/resume receipts.
   Keep victim outcomes hidden in the main feedback setting, with any stronger
   feedback setting separately predeclared. Report transfer, but do not infer
   adaptive ensemble ASR from component rates or their product.
5. **Keep the claim proportional to the workload.** A two-task study supports a
   bounded prompt-injection defense/representation result. A general agent
   security claim needs a live environment such as AgentDojo and action-level
   outcomes. That is a paper extension, not something required before tonight's
   thesis review. A credible negative-result paper can stop at independent
   representation/retention confirmation and explicitly avoid claiming a new
   robust defense.

For tonight, the highest-value work is the thesis corrections, the 70 planned
human reviews, explicit remaining limitations, and rebuilding the submitted
PDF from the final source. Describe retention as paper-track work whose saved
attempt failed at startup. No additional GPU experiment is needed to make
that advisor-review package honest and concrete.
