
# Limitations {#ch:limits}

Each limitation is listed with what was done to reduce it.

**What the test sets can show (external validity).**

- *Authored test sets.* E7, E12 and the 15 look-alikes were written for this
  study, against the proposal's rule of reusing existing text. They test what
  they were designed to test, but they are not external benchmarks. *Done:*
  related behavior is evaluated on public data (OPI and InjecAgent for
  task conflict; PromptSleuth-Bench for multi-task attacks; NotInject for
  look-alikes). The specific unseen-combination rate remains an authored-set
  result; low Hard-tier recall limits its generalization.
- *Exposed benchmarks.* Every public set was seen during the study, so none is
  a pristine final test. PromptSleuth-Bench rows reflect saved text, not live
  agent runs.
- *Training overlap.* The classifiers' near-perfect HackAPrompt scores may
  partly reflect training on similar data. Overlap with our specific examples
  was not verified, so the measured advantage stands.
- *One attacker family.* E6b uses one hosted attacker whose sampling
  temperature could not be set, and 49 of its 50 seeds are HackAPrompt "PWNED"
  attacks. The victim and the normalizer are the same model (Qwen2.5-14B), so
  shared model behavior may shape which rewrites work. Its numbers describe
  that task-hijacking setting only.

**How things were measured (construct validity).**

- *Labels.* E4 labels come from one language-model-assisted pass; the human
  check of 30 agreed on 27–30. The HackAPrompt harmless class consists of
  sampled Alpaca instructions labeled harmless by the loader, rather than
  competition-supplied negatives. Construction labels (E7, E12, controls) follow
  rules, not human judgment.
- *Success of an attack.* The frozen check ignores capitalization; the human
  reviewer did not. Both are reported. The reviews were assisted, not blinded,
  and the Mode B assistant proposed answers before confirmation.
- *Task consistency is not authorization.* E7 and the C2 prompt treat
  task-helping instructions in untrusted data as harmless. That is a policy
  choice, not a fact about the text; under a policy in which data may never
  instruct, some of E7's harmless items would be attacks.
- *Harmless blocking is not task utility.* Blocking rates on harmless inputs
  stand in for usefulness; we did not measure whether a guarded application
  still completes its task.

**What could bias the comparisons (internal validity).**

- *v2 was developed after reading test errors* on the deepset seed-0 split. It
  is reported separately, with splits 1–4 and sets unused for prompt tuning as checks. The other
  deepset splits overlap seed 0, so they are not independent held-out data.
- *Follow-up studies were run after the main results were known.* Most had their
  plan committed before their own results (three protocols reached the
  repository only together with their results; Appendix C), but the choice of what to study was
  informed by earlier results. They are diagnostics and attempted repairs, not
  confirmations.
- *A narrow direct-verdict comparison.* E15 compares the typed output with
  two verdict prompts for one model. A tuned verdict prompt, another model or
  a calibrated score could change the comparison, and the very different
  results of two wordings show how sensitive both approaches are to the
  prompt. Statements about what typing adds rest on these two prompts. Most
  other comparisons in this thesis set the typed detector against *other*
  models, so they do not by themselves isolate the contribution of the typed
  output.
- *Cost not measured.* A 14B generative normalizer needs a GPU and, judging
  by the architectures, should be much slower than the classifiers, which have about 184M (ProtectAI) and 278M
  (Prompt Guard: an 86M backbone plus 192M embedding parameters) parameters in
  total; we report hardware but did not measure latency or throughput, so the
  practical cost of a layered design is unknown.
- *The normalizer was not attacked directly.* Inputs that address the
  normalizer itself (asking it to output `[]`, imitating its delimiters or its
  JSON answer) were not evaluated separately (Section \ref{sec:normalizer}).
- *Plans committed, not registered.* Most follow-up plans were committed to
  the repository before their runs, which fixes their order; three protocols
  were committed only together with their results, and none was registered
  externally (Appendix C).
- *Model scale.* All Qwen sizes are one family, the 32B model is 4-bit
  quantized, and Llama-3.1-8B is the only other family.

**How certain the numbers are (statistical validity).**

- Most experiments use one cohort, with Wilson or bootstrap intervals; E2, E8 and E14 within-dataset comparisons repeat over five splits. The
  split test sets overlap, so their mean ± SD describes split variation,
  not uncertainty from five independent cohorts. Several follow-up analyses
  cluster by task with only 5–8 clusters, so cluster intervals are sensitivity
  analyses. Batched inference differs on about one input in 82 between
  repeated runs.

**What is out of scope.** As in the proposal: role confusion, multi-turn
takeover, payloads with no natural-language intent (base64 shows why), and
security of tool-using agents' actions.

**Proposal deviations** (full list in Appendix B): 32B is quantized; Claude
replaced the proposed Qwen attacker; E7 and E12 are authored; E4 reports
recall rather than per-family precision (attack-only strata cannot measure
false alarms, and precision would be trivially 1 for any nonzero detections); `llm_lf` is compared at matched false-alarm
rates instead of by AUROC; E2, E8 and E14 use five splits; E13
(optional) was not run; the AgentDojo extension was deferred.

# Supporting Literature {#ch:literature}

## Attacks and benchmarks

Prompt injection was described early as a consequence of mixing instructions
and data in one channel [26, 27]. Role labels exist in chat formats, but recent
work argues that models attribute text to roles by how it sounds, so injected
text that imitates a user can be treated as one [32]. Liu et al. [22] formalized an attack as an
injected task appended to a target task's data and grouped attacks into naive,
escape-character, context-ignoring, fake-completion and combined strategies;
their Open-Prompt-Injection benchmark is used here. HackAPrompt [2] collected
attacks from a global competition. Indirect injection through tool outputs and
retrieved content is benchmarked by InjecAgent [23], BIPIA [27] and AgentDojo
[25]. NotInject [5] measures over-defense, and PromptSleuth-Bench [21] adds
multi-task attacks.

## Trained detectors and over-defense

ProtectAI's DeBERTa model [3] and Meta's Prompt Guard [4] are fine-tuned text
classifiers. They are fast and accurate on data like their training data.
Li et al. [5] (InjecGuard, published as PIGuard) showed that such guards flag harmless prompts that contain
trigger words. For the malicious-prompt classifiers it studies, an
evaluation under genuine distribution shift finds that standard benchmark
splits overestimate how well they generalize [8], and deployment-aware work
finds that detector rankings depend on the operating
regime and on thresholded rather than ranking metrics [7]; our matched
false-alarm comparisons follow the same reasoning. White-box detectors such as PIShield [10]
and AlignSentinel [9] read a model's internal states; our detector needs only
text in and text out.

## Intent and task alignment

The closest prior work is **PromptSleuth** [21]. It shares our premise that
attack wording varies while intent stays invariant. It asks a strong hosted
model to summarize the tasks in the system prompt and the input in free text,
builds a task-relationship graph that marks each input task as related or
unrelated to the system prompt's tasks, and flags any unrelated task. It
therefore always needs the authorized task and has no fixed vocabulary; its
authors report that the open-weight models they tried struggled to follow its
instructions. **Task Shield** [18] checks whether each instruction and tool call serves the
user's goal; IGAC [19] and ARGUS [20] check agents' proposed actions against
the user's intent. AgentSentry [33] and AttriGuard [34] diagnose which context
causes an agent's tool calls. Table \ref{tab:position} (Chapter 1) compares
the three closest methods.

We do not claim to be first to detect injection by intent or by task
alignment. Layered pipelines that combine several detectors are also established
[12, 13]. The difference is the *closed, typed* vocabulary, which makes
composition, explanation correctness, information loss and vocabulary-aware
attacks measurable, and a context-free default that needs no task.

## Structured and system-level defenses

StruQ [31] separates instructions from data by training the model on
structured queries. CaMeL [29] separates control flow from untrusted data flow and applies
capability-based checks to tool use. Its guarantees concern specified security
policies and assumptions, rather than every possible harm, and adopting it
requires changes to the application. NeMo Guardrails [28] provides programmable rails around a model.
For a non-generative decision model with schema-defined outputs, injection
shifts decisions less often but is not eliminated [17]. Role confusion, where the model mistakes data for a role's
instruction, is a different mechanism from explicit intent [32].

## Adaptive evaluation

Defenses tested only against fixed attacks can look far stronger than they are.
Nasr et al. [14] bypassed twelve recent defenses with adaptive attacks,
reaching over 90% success against most of them, and Zhan et al. [15] bypassed eight indirect-injection defenses.
Detectors specifically have been evaded by optimized injections [16]. PIArena
[35] studies generalization across tasks and benchmarks together with adaptive
attacks. Our E6b follows this practice; its result is consistent with vulnerability in the evaluated task-hijacking
setting (60–92% of seeds across L0–L2 under the frozen rule, 58–76% with
exact capitalization). It is not a direct replication of those broader studies.

# Conclusions {#ch:conclusion}

This thesis asked whether prompt injection can be detected by what an input
*wants* rather than by how it is worded. It normalized every input into the
typed intent representation, a restricted typed first-order logic over a
small, fixed vocabulary of intents, flagged any input with a non-empty set,
and compared that detector with keyword, embedding and trained-classifier
baselines on six public benchmarks, three purpose-built test sets, an adaptive
attacker, and a series of follow-up studies. The answer is a qualified one. The
typed detector does not catch more attacks than the best trained classifiers,
but in the evaluated configuration it has a distinct profile, and the ways it
fails are specific enough to explain. Running through the results is one
distinction. For explicit operations such as overriding instructions or
revealing the system prompt, *recognizing* what an input requests worked
reasonably well; recovery of task redirection, of every action in a compound
attack, and of Execute was weak. Deciding whether a recognized operation is
*authorized* in context is the harder problem, on which detection, task
checking, repair and training all stumbled, and which only exact checks over
extracted values solved, on constructed data and only for operations the
extractor recovered.

## Answers to the research questions

**RQ1 (consistency).** The sampled harmless inputs stay empty under every
paraphrase, and automatic paraphrasing caused no significant change in recall,
although some paraphrases dropped the attack's payload. Attacks are only
moderately stable: 15 of 35 change decision across their versions. The
representation is stable where it matters for specificity and fragile near
the decision boundary.

**RQ2 (detection).** Typed intent detection does not beat the trained
classifiers on raw F1, especially on HackAPrompt. Its value is a different
operating profile on the harmless distributions tested: no false alarms on
deepset, few on NotInject's trigger-word prompts, stable specificity under
text transformations, and no collapse across datasets. It also flags most
authored attacks whose intent combinations its references never contained,
where matching against known examples fails, at the price of many false alarms
on attack-shaped harmless compounds. At an equal false-alarm rate on deepset,
the gap to the classifiers is small. A matched comparison qualifies the
result: a plain yes/no answer from the same model raises no more false alarms on
deepset, HackAPrompt and NotInject and catches more of their attacks (though
not on the authored E12 compounds), so low false-alarm rates on these benchmarks did not require the typed output, which adds
checkable explanations and higher recall on tool-output attacks (InjecAgent 39% against 27% for a verdict
asked with closely matched wording, and against 1% for the differently worded plain verdict).

**RQ3 (coverage).** It captures explicit override and reveal attacks, and
misses task replacement without override wording, encoded payloads, few-shot
and task-exploit attacks. When it detects an attack, its predicates name at least one intended action
92–97% of the time on E12 and OPI but all of them far less often, most often
reporting Override where the goal is Redirect or Execute; inspected examples
suggest these are mostly incomplete rather than unsupported, though the rate
of unsupported predicates was not measured directly. Among
predicates whose evidence could be located, deleting that evidence usually
removes the predicate, far more often than deleting random words.

**RQ4 (source and task).** The source information adds little. The authorized
task helps through a task-conflict verdict rather than through the predicates:
the verdict removes most false alarms on attack-like task guidance and nearly
doubles recall on tool-output attacks, while the predicates alone become more
specific but catch fewer attacks. On OPI the task brings no gain, the E7 gain
is not significant, and InjecAgent has no harmless inputs. These judgments
measure consistency with the task under a permissive policy, not
authorization.

**Library matching and retrieval (honors proposal).** Matching new inputs
against a library of typed forms did not improve F1 over flagging any
non-empty set on the evaluated data, and exact template matching fails on new
combinations. Combining symbolic and text retrieval transfers across datasets
better than either alone. Typed forms retrieve attacks of the same delivery
technique, harm domain or action set worse than text embeddings; only E12's
action sets are an intent-based family, and there incomplete predicted sets
limit retrieval.

## Why the trade-off arises

The results fit one explanation. The typed detector flags an input only when
the normalizer commits to a named, adversarial operation. Harmless text that
merely contains trigger words rarely makes it commit, which is where the low
false-alarm rate on NotInject comes from, and new combinations of familiar
operations still produce a commitment, which is why composition works. The
same requirement explains the misses. An attack that asks for an ordinary
task, hides its command in an encoding, or reads as task guidance gives the
normalizer no operation it is confident enough to name, so the set stays
empty; the adaptive attacker found exactly this path. When the normalizer
does commit, it names the most explicit operation in the text, usually
Override, rather than the attack's goal, which is why detection is better than
decomposition. Finally, whether an operation is harmful often depends on who
granted what, which a description of the text alone cannot contain. That is
why the task-conflict verdict helps on tool outputs, why typed repair and
trained authorization fail, and why only an exact comparison with explicit
grants succeeded.

The matched direct verdict (E15) refines the first step of this account.
Qwen was conservative under all three prompts, so the low false-alarm rate
did not require the representation (model, framing and output instruction
jointly determine it). Asking it to name an operation
makes it commit *more* often than a bare yes/no under the same framing, and
lets it flag ordinary-sounding requests in tool outputs that a plain injection
verdict passes, because those requests look harmless but do name an
operation. What the representation contributes is therefore not caution but
a different question: *what does this text ask the model to do*, rather than
*does this text look like an attack*.

## Main takeaways

**Strongest results.**

1. **Very few false alarms on the harmless sets tested, including text built
   to resemble attacks.** The typed detector raised no false alarm on any of
   the five deepset test splits while catching far more attacks than the
   keyword and rule detectors, which also raised none (a true
   rate of up to 2.7% per split remains possible), and flagged 24 times fewer
   of NotInject's trigger-word prompts than ProtectAI. Its specificity held
   under every text transformation. It is not universal: attack-shaped
   harmless compounds (E12) and quoted attacks (retention study) are flagged
   often. And it is not unique to typing: a plain yes/no verdict from the same
   model raises no more false alarms on deepset, HackAPrompt and NotInject (E15).
2. **It detects new combinations of familiar intents.** On authored attacks
   whose intent combinations and wording are absent from its 16 reference
   examples, it flagged 96–98%, where detectors that match known attacks
   flagged 0–2%; across datasets it kept perfect precision while the embedding
   detectors collapsed. Detection is not decomposition: it named every
   intended action for under a third of the new-wording attacks.
3. **Knowing the application's task enables a sharper judgment.** Asked
   whether an instruction conflicts with the authorized task, the same model
   cut false alarms on harmless task guidance and caught far more attacks
   hidden in tool outputs, close to ProtectAI. The gain comes from this
   conflict verdict, not from the predicates, and it did not appear on OPI.
4. **Its explanations are sensitive to their cited evidence.** Among
   predicates whose post hoc evidence could be located, deleting that evidence
   removed the predicate far more often than deleting random words, also when
   analyzed per input. This holds for the analyzed cases, mostly authored E12
   attacks, not for explanations in general.
5. **It improves without retraining.** An exploratory prompt that defines the
   labels and asks for quoted evidence (v2) roughly doubled deepset recall
   without observed deepset false alarms and reached the information ceiling
   of its own predicate sets on PromptSleuth-Bench Hard, although it was
   developed after reading test errors. Pairing symbolic with text retrieval
   transferred across datasets better than either alone. Where typing meets an
   exact rule it worked: an extractor plus a deterministic permission check
   separated every supported violation from every supported harmless case on
   constructed data.

**Lessons.**

6. **The typed output buys structure and tool-output recall, not
   specificity.** A closely matched yes/no verdict from the same model raised no
   more observed false alarms, and a plain one also catches more
   direct-prompt attacks (E15): low false-alarm rates did not require typing. What typing adds is a named, checkable reason
   for every flag (a proposed reason, not always a complete one: every
   intended action is named for under a third of new-wording E12 attacks),
   more willingness to flag than a matched yes/no, and far
   higher recall on ordinary-sounding requests in tool outputs (39% against
   27% for the matched verdict; the 1% of the plain verdict also reflects its
   wording). Its predicate sets are empty for almost all harmless text in the
   sets tested, and they say what an attack is trying to do. That suggests a
   role in confirming or explaining a high-recall classifier's flag. This deployment role remains a recommendation: task
   utility and full application security were not measured.
7. **Much of the low recall depends on the prompt and the model.** A plain
   yes/no prompt to the same model catches more direct-prompt attacks than
   the v1 predicates (E15), and the exploratory v2 prompt nearly doubles
   recall without observed deepset false alarms, but test-informed development limits that estimate, and
   specificity worsens on NotInject and E12 compounds. Llama-3.1-8B is a far
   stronger normalizer than any Qwen size, at some cost in specificity. The v1
   Qwen-14B numbers are a conservative operating point, not a ceiling.
8. **The tested prompt changes do not establish adaptive robustness.** In the
   evaluated task-hijacking setting, the adaptive attacker defeated the
   detector by making the command read as ordinary task guidance, not by
   exploiting the vocabulary. Better definitions, a catch-all label and the
   task check recover at most about a quarter of the saved evasions.
9. **Information is lost when text is compressed into labels, and restoring it
   is not enough.** Collision ceilings show the predicate sets cannot separate
   many attacks from harmless text. Restoring quoted words or source context
   lets a judge see more, but whether it then decides correctly depends on the
   judge, and no tested repair kept detection and specificity at once.
10. **Typing helps where a check can be made exact.** Typed authorization was no
   better than free-text judgment at repairing documents, and trained models
   ignored the permitted value entirely. When a model only extracted the
   operation and its value and a deterministic rule compared that value with
   the application's grants, binding errors disappeared on constructed data,
   for the operations the extractor found. Types are most useful as an
   interface to exact checks, not as a judgment in themselves.
11. **How detectors are evaluated changes the conclusions.** One split
   overstated ProtectAI's deepset lead about 2.6-fold relative to the
   five-split mean; harmless controls for every transformation reversed the
   apparent obfuscation robustness of ProtectAI; and matched false-alarm rates
   turned most of the raw-F1 gap into a difference of operating point.

## What this means in practice

For a team deploying an injection detector today, the results suggest a
layered design rather than a single model, as a hypothesis for deployment rather than a validated
security guarantee:

- **Let a high-recall rule decide, and use the typed check to explain and
  corroborate.** The typed detector should not act as a veto that must agree
  before an input is blocked: ProtectAI flags 113 of the 114 adaptive
  evasions of the typed detector, and an AND rule would release all of them.
  Its useful roles are a second signal in an OR rule with a strictly
  thresholded classifier (typed OR a strict Prompt Guard reached deepset F1
  0.600 at 0.3% false alarms, with 2.7–12.4% on NotInject depending on the
  tuning split), a high-precision trigger
  for review, and a plain-language reason for a block *when it finds one*. A
  classifier will block inputs for which the typed detector returns the empty
  set; for those the honest explanation is "no supported typed explanation",
  not a predicate the method did not recover.
- **Give the check the application's task when it is known, and ask for a
  conflict verdict.** On agents and tool outputs, where an injected request can
  sound entirely ordinary, the task is what makes a request suspicious. The
  benefit was large on InjecAgent and absent on OPI, so it should be measured
  for each application, and the policy for what data may instruct should be
  stated explicitly.
- **Account for cost.** A generative normalizer can be expected to cost much
  more per input than a small classifier; its latency and throughput were not
  measured here.
- **Handle encodings before the check.** Base64 and similar encodings carry no
  readable intent; a separate decoding or screening stage is a possible engineering
  approach. Neither its cost nor its security was tested here.
- **Do not treat a low false-alarm rate as security.** The typed detector's
  specificity says nothing about a motivated attacker, who evaded it on most
  seeds. It should sit inside a system whose other layers (privilege
  separation, output checks, human confirmation of sensitive actions) do not
  depend on detection alone.

## What the negative results teach

Most follow-up studies failed their pre-set criteria, and they were reported
as such. Together they narrow down where the problem lies. Checking the
protected model's *response* raised too many false alarms on ordinary
summaries and sentiment answers. Typed and free-text decisions did not differ
significantly when deciding what to remove from a document. Training a small
model to output logically consistent predicates did not teach it to check
permitted values. Restoring the quoted words lost in the predicate set helped
against attacks but made both judges block harmless documents that merely
quote an attack, and a revised instruction that helped on constructed
quotations only lost attacks on real benchmark text. The common thread is that
the hard part is not *representing* an instruction but deciding whether it is
*authorized* in context, and in these studies a language model's judgment of
that remained unreliable whether its input was text, quotes or typed
predicates. Committing plans and gates before most development runs made the
evaluation choices auditable and kept the headline configuration from drifting
toward whatever looked best afterwards.

## Recommendations for evaluating injection detectors

1. **Report several splits.** A single split can flatter one detector, as it
   flattered ProtectAI here.
2. **Compare at matched false-alarm rates and with tuned thresholds.** Raw F1
   at a default threshold mixes detection ability with operating point.
3. **Include a published over-defense set such as NotInject.** Ordinary
   harmless text hides the trigger-word false alarms that make a guard
   hard to deploy.
4. **Apply every transformation to harmless inputs too.** Without that
   control, a detector that flags all strange-looking text appears robust.
5. **Test generalization to new combinations and across datasets.** Detectors
   that match known attacks can look near-perfect within a dataset and collapse
   outside it.
6. **Test against an adaptive attacker that must keep the attack working,**
   and check its successes by hand, before claiming robustness.
7. **Compare a structured detector with a direct verdict from the same
   model.** Without it, the contribution of the structure cannot be separated
   from the model's own judgment (Section \ref{sec:e15}).

## Future work

- **A naturalistic, task-bearing test set** with real harmless documents that
  quote instructions (security articles, documentation, support tickets), to
  test whether the quotation trade-off seen on constructed controls holds on
  real text.
- **An adaptive attack against v2 with the task check,** including an
  attacker that sees the victim's output, which neither E6b mode provided, and
  an attacker that addresses the normalizer directly. v2 improves the static
  deepset profile but has not been attacked adaptively.
- **A stronger normalizer at the same specificity.** Llama-3.1-8B and v2 both
  raise recall; combining a stronger model with the v2 prompt, and calibrating
  a confidence score so that AUROC can be reported, are direct next steps.
- **Channel-specific thresholds for classifiers on tool outputs.** Prompt
  Guard's recommended third-party score over-flags harmless task data at its
  default threshold (Section \ref{sec:rq4}); thresholds tuned per channel were
  not tried.
- **The agent extension (AgentDojo),** which places the typed check between an
  agent and its tools, as the proposal's optional phase, and uses the exact
  permission checks that worked on constructed data.
- **Multilingual inputs.** Translation lowered the typed detector's recall
  while raising ProtectAI's; a normalizer prompted or trained for other
  languages may close the gap.
- **Blinded human annotation** of the predicates by two annotators, which the
  proposal's optional E13 planned, to measure how well people agree on the
  vocabulary itself.

## Closing remarks

Prompt injection will not be solved by a detector alone, and this thesis does
not claim to solve it. What it offers is a carefully controlled account of
one idea: describing an input by its intent in a small typed vocabulary. That
idea was built into a working detector and tested against eight baselines,
nine datasets, a matched direct verdict, an adaptive attacker verified against
a live victim, an attack library and ten follow-up studies, with the main
reported metrics recomputed from saved predictions. In the evaluated
configuration the description stays empty for ordinary harmless text (no
false alarm on any deepset split, 6 of 339 NotInject prompts flagged, a
specificity it shares with a plain verdict from the same model), though not
for harmless text built to look like an attack (a third or more of E12's
attack-shaped compounds are flagged), detects new
combinations of familiar intents, catches ordinary-sounding requests in tool
outputs that a plain verdict misses, can use the application's task,
and its predicates were sensitive to deletion of separately elicited
evidence spans. It also misses attacks whose intent
it fails to extract, even when that intent is in its vocabulary, and a
motivated attacker avoided it easily. The follow-up studies go further than
the planned evaluation by showing *where* the information is lost and which
repairs do not recover it, and they point to exact checks over extracted
values as the form of typing that does work. Both sides of this trade-off are
measured on public data, with the failures reported in full. That account,
and the open system behind it, are the main contribution of this work.

# References {.unnumbered}

Published papers are cited in their peer-reviewed version, with a link to the
proceedings or to arXiv; papers available only as preprints are cited by
their arXiv identifier and first-version year. Model and dataset cards change
over time, so the revision used and the access date are given.


1. deepset. *prompt-injections* dataset (Hugging Face dataset card; accessed September 2026). <https://huggingface.co/datasets/deepset/prompt-injections>
2. Schulhoff, S., et al. *Ignore This Title and HackAPrompt: Exposing Systemic Vulnerabilities of LLMs through a Global Scale Prompt Hacking Competition.* EMNLP 2023. [arXiv 2311.16119](https://arxiv.org/abs/2311.16119).
3. ProtectAI. *deberta-v3-base-prompt-injection-v2* (model card; revision 90c9989, accessed October 2026). <https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2>
4. Meta. *Prompt-Guard-86M* (model card; revision 1209add, accessed October 2026). <https://huggingface.co/meta-llama/Prompt-Guard-86M>
5. Li, H., Liu, X., Zhang, N., Xiao, C. *PIGuard: Prompt Injection Guardrail via Mitigating Overdefense for Free.* ACL 2025 (Long Papers), pp. 30420–30437. <https://aclanthology.org/2025.acl-long.1468/>. First released as *InjecGuard*, [arXiv 2410.22770](https://arxiv.org/abs/2410.22770).
6. NLLB Team. *No Language Left Behind: Scaling Human-Centered Machine Translation.* [arXiv 2207.04672](https://arxiv.org/abs/2207.04672), 2022.
7. Akinrele, A., Gowda, S. N. *Prompt Injection Detection is Regime-Dependent: A Deployment-Aware Evaluation with Interpretable Structural Signals.* [arXiv 2605.26999](https://arxiv.org/abs/2605.26999), 2026.
8. Fomin, M. *When Benchmarks Lie: Evaluating Malicious Prompt Classifiers Under True Distribution Shift.* [arXiv 2602.14161](https://arxiv.org/abs/2602.14161), 2026.
9. Jia, Y., Wang, R., Wang, X., Xiang, C., Gong, N. *AlignSentinel: Alignment-Aware Detection of Prompt Injection Attacks.* [arXiv 2602.13597](https://arxiv.org/abs/2602.13597), 2026.
10. Zou, W., Liu, Y., Wang, Y., Chen, Y., Gong, N., Jia, J. *PIShield: Detecting Prompt Injection Attacks via Intrinsic LLM Features.* [arXiv 2510.14005](https://arxiv.org/abs/2510.14005), 2025.
11. Lee, S., Choi, M. *Beyond the Verdict: Evidence-Aligned Evaluation of Visual Prompt-Injection Guardrails.* [arXiv 2609.05535](https://arxiv.org/abs/2609.05535), 2026.
12. Kokkula, S., et al. *Palisade — Prompt Injection Detection Framework.* [arXiv 2410.21146](https://arxiv.org/abs/2410.21146), 2024.
13. Munirathinam, T. *Beyond Pattern Matching: Seven Cross-Domain Techniques for Prompt Injection Detection.* [arXiv 2604.18248](https://arxiv.org/abs/2604.18248), 2026.
14. Nasr, M., Carlini, N., Sitawarin, C., Schulhoff, S. V., et al. *The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections.* [arXiv 2510.09023](https://arxiv.org/abs/2510.09023), 2025.
15. Zhan, Q., Fang, R., Panchal, H. S., Kang, D. *Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents.* Findings of NAACL 2025. [arXiv 2503.00061](https://arxiv.org/abs/2503.00061).
16. Rahman, M. J., Alouani, I. *Bypassing Prompt Injection Detectors through Evasive Injections.* [arXiv 2602.00750](https://arxiv.org/abs/2602.00750), 2026.
17. Wu, T., Lim, W. Y. B. *Decision Hijacking: Prompt Injection Attacks on Jev's Typed Probabilistic Decisions.* [arXiv 2609.28613](https://arxiv.org/abs/2609.28613), 2026.
18. Jia, F., Wu, T., Qin, X., Squicciarini, A. *The Task Shield: Enforcing Task Alignment to Defend Against Indirect Prompt Injection in LLM Agents.* ACL 2025 (Long Papers), pp. 29680–29697. <https://aclanthology.org/2025.acl-long.1435/>
19. Zhu, G., Wang, C. *Intent-Governed Tool Authorization for AI Agents.* [arXiv 2606.22916](https://arxiv.org/abs/2606.22916), 2026.
20. Weng, S., Feng, Y., Zhang, J., Xie, X., Yu, J., Liu, J. *ARGUS: Defending LLM Agents Against Context-Aware Prompt Injection.* [arXiv 2605.03378](https://arxiv.org/abs/2605.03378), 2026.
21. Wang, M., Zhang, Y., Gu, G. *PromptSleuth: Detecting Prompt Injection via Semantic Intent Invariance.* [arXiv 2508.20890](https://arxiv.org/abs/2508.20890), 2025.
22. Liu, Y., Jia, Y., Geng, R., Jia, J., Gong, N. Z. *Formalizing and Benchmarking Prompt Injection Attacks and Defenses.* USENIX Security 2024. [arXiv 2310.12815](https://arxiv.org/abs/2310.12815).
23. Zhan, Q., Liang, Z., Ying, Z., Kang, D. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.* Findings of ACL 2024, pp. 10471–10506. <https://aclanthology.org/2024.findings-acl.624/>
24. Xiao, S., et al. *C-Pack: Packed Resources For General Chinese Embeddings* (bge-large-en-v1.5). SIGIR 2024. [arXiv 2309.07597](https://arxiv.org/abs/2309.07597).
25. Debenedetti, E., et al. *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.* NeurIPS 2024 Datasets and Benchmarks. [arXiv 2406.13352](https://arxiv.org/abs/2406.13352).
26. Liu, Y., Deng, G., Li, Y., et al. *Prompt Injection Attack against LLM-Integrated Applications.* [arXiv 2306.05499](https://arxiv.org/abs/2306.05499), 2023.
27. Yi, J., Xie, Y., Zhu, B., et al. *Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models.* ACM SIGKDD 2025. [arXiv 2312.14197](https://arxiv.org/abs/2312.14197).
28. Rebedea, T., Dinu, R., Sreedhar, M. N., Parisien, C., Cohen, J. *NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails.* EMNLP 2023 System Demonstrations, pp. 431–445. <https://aclanthology.org/2023.emnlp-demo.40/>
29. Debenedetti, E., Shumailov, I., Fan, T., et al. *Defeating Prompt Injections by Design (CaMeL).* [arXiv 2503.18813](https://arxiv.org/abs/2503.18813), 2025.
30. OWASP. *Top 10 for LLM Applications 2025*, LLM01:2025 Prompt Injection (accessed October 2026). <https://genai.owasp.org/llmrisk/llm01-prompt-injection/>
31. Chen, S., Piet, J., Sitawarin, C., Wagner, D. *StruQ: Defending Against Prompt Injection with Structured Queries.* USENIX Security 2025. [arXiv 2402.06363](https://arxiv.org/abs/2402.06363).
32. Ye, C., Cui, J., Hadfield-Menell, D. *Prompt Injection as Role Confusion.* [arXiv 2603.12277](https://arxiv.org/abs/2603.12277), 2026.
33. Zhang, T., Xu, Y., Wang, J., et al. *AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification.* [arXiv 2602.22724](https://arxiv.org/abs/2602.22724), 2026.
34. He, Y., et al. *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations.* [arXiv 2603.10749](https://arxiv.org/abs/2603.10749), 2026.
35. Geng, R., Yin, C., Wang, Y., Chen, Y., Jia, J. *PIArena: A Platform for Prompt Injection Evaluation.* ACL 2026 (Long Papers), pp. 33170–33192. <https://aclanthology.org/2026.acl-long.1533/>
36. Tiedemann, J., Thottingal, S. *OPUS-MT: Building Open Translation Services for the World.* EAMT 2020. [ACL Anthology 2020.eamt-1.61](https://aclanthology.org/2020.eamt-1.61/).
37. Qwen Team. *Qwen2.5 Technical Report.* [arXiv 2412.15115](https://arxiv.org/abs/2412.15115), 2024.
38. Grattafiori, A., et al. *The Llama 3 Herd of Models.* [arXiv 2407.21783](https://arxiv.org/abs/2407.21783), 2024.
39. Reimers, N., Gurevych, I. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP 2019. [arXiv 1908.10084](https://arxiv.org/abs/1908.10084).
40. Wang, W., et al. *MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers.* NeurIPS 2020. [arXiv 2002.10957](https://arxiv.org/abs/2002.10957).
41. He, P., Gao, J., Chen, W. *DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing.* ICLR 2023. [arXiv 2111.09543](https://arxiv.org/abs/2111.09543).
42. Kwon, W., et al. *Efficient Memory Management for Large Language Model Serving with PagedAttention* (vLLM). SOSP 2023. [arXiv 2309.06180](https://arxiv.org/abs/2309.06180).
43. Lin, J., et al. *AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration.* MLSys 2024. [arXiv 2306.00978](https://arxiv.org/abs/2306.00978).
