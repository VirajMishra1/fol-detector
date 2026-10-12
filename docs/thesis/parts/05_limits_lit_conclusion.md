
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
- *Harmless blocking is not task utility.* Blocking rates on harmless inputs
  stand in for usefulness; we did not measure whether a guarded application
  still completes its task.

**What could bias the comparisons (internal validity).**

- *v2 was developed after reading test errors* on the deepset seed-0 split. It
  is reported separately, with splits 1–4 and sets unused for prompt tuning as checks. The other
  deepset splits overlap seed 0, so they are not independent held-out data.
- *Follow-up studies were run after the main results were known.* Each had its
  plan committed before its own results, but the choice of what to study was
  informed by earlier results. They are diagnostics and attempted repairs, not
  confirmations.
- *No matched yes/no baseline.* We did not ask the same Qwen model directly
  whether an input is an injection. The comparisons therefore do not isolate
  how much of the typed detector's behavior comes from producing predicates
  rather than from the model's own judgment, and statements that the closed
  vocabulary *causes* its specificity are interpretations, not measurements.
- *Cost not measured.* A 14B generative normalizer needs a GPU and is far
  slower than an 86M–184M-parameter classifier; we report hardware but did not
  measure latency or throughput, so the practical cost of a layered design is
  unknown.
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
and data in one channel [26, 27]. Liu et al. [22] formalized an attack as an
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
InjecGuard [5] showed that such guards flag harmless prompts that contain
trigger words. Evaluating on a held-out dataset that was never seen in training shows that
standard evaluation overestimates how well detectors generalize [8], and
deployment-aware work finds that detector rankings depend on the operating
regime and on thresholded rather than ranking metrics [7]; our matched
false-alarm comparisons follow the same reasoning. White-box detectors such as PIShield [10]
and AlignSentinel [9] read a model's internal states; our detector needs only
text in and text out.

## Intent and task alignment

The closest prior work is **PromptSleuth** [21]. It shares our premise that
attack wording varies while intent stays invariant. It asks a strong hosted
model to summarize each task in the input in free text and flags tasks that are
unrelated to the system prompt's. It therefore always needs the authorized
task, has no fixed vocabulary, and reports that open-weight models struggled.
**Task Shield** [18] checks whether each instruction and tool call serves the
user's goal; IGAC [19] and ARGUS [20] check agents' proposed actions against
the user's intent. AgentSentry [33] and AttriGuard [34] diagnose which context
causes an agent's tool calls.

| | This thesis | PromptSleuth [21] | Task Shield [18] |
|---|---|---|---|
| What the input becomes | a set of predicates from a fixed 6×6 vocabulary | free-text task summaries | instruction list checked against the user goal |
| Needs the application's task | no (optional, C2) | yes | yes |
| Models | open-weight, 7B–32B | hosted GPT models | hosted models |
| Errors countable per label | yes (E4, E12, explanations) | no fixed labels | no fixed labels |
| Adaptive attack reported | yes (E6b) | no | not compared here |
| Main strength measured here | very few false alarms; composition | very high recall | agent action checks |

Table: Positioning against the closest methods. \label{tab:position}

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
*wants* rather than by how it is worded. It normalized every input into typed first-order logic over a small, fixed
vocabulary of intents, flagged any input with a non-empty set,
and compared that detector with keyword, embedding and trained-classifier
baselines on six public benchmarks, three purpose-built test sets, an adaptive
attacker, and a series of follow-up studies. The answer is a qualified one. The
typed representation does not catch more attacks than the best trained
classifiers, but it has a distinct and useful profile, and the ways it fails are
specific enough to explain. Running through the results is one distinction:
*recognizing* what operation an input requests is a problem typed intent
handles fairly well, while deciding whether that operation is *authorized* in
context is the harder problem on which detection, task checking, repair and
training all stumble, and which only exact checks over extracted values
solved, on constructed data.

## Answers to the research questions

**RQ1 (consistency).** All 65 sampled harmless inputs map to the empty set under all four
paraphrases, and automatic paraphrasing produced no significant change in the catch rate
(ratio 1.09, the only evaluated detector not to lose recall; paired p = 0.48),
although some of those paraphrases dropped the attack's payload. For attacks
the picture is mixed: 6 of 35 are caught in every version, 14 are missed in
every version and 15 change decision. The representation is stable where it
matters for specificity and fragile near the decision boundary.

**RQ2 (detection).** Typed intent detection does not beat the trained
classifiers on raw F1, especially on HackAPrompt. Its value is a different
operating profile: zero false alarms on all five deepset splits, 1.8% on
NotInject against ProtectAI's 43.4%, stable specificity under text
transformations, no collapse across datasets, and recognition of 96–98% of
unseen intent combinations on the authored E12 set, where matching against
known examples fails, although 32–45% of the attack-shaped harmless compounds
in that set are flagged. When ProtectAI's threshold is set so that it also
raises no false alarms on deepset, the gap in caught attacks is small (37.8%
against 43.9%, with overlapping intervals).

**RQ3 (coverage).** It captures explicit override (70%) and reveal attacks,
and misses task replacement without override wording (8%), encoded payloads,
few-shot and task-exploit attacks. It often detects an attack for the wrong
reason, most often calling Redirect or Execute "Override". Its explanations are
mostly faithful to what drove the decision (88% of predicates disappear when
their quoted evidence is deleted, against 20% for random deletions), but they
name *all* of an attack's intended actions far less often than at least one.

**RQ4 (source and task).** The source tag adds little. The authorized task
helps through a task-conflict verdict rather than through the predicates.
The verdict cuts false alarms on attack-like harmless guidance from 20% to 3%
and raises the catch rate on tool-output attacks from 39% to 67%, close to
ProtectAI, while the predicates alone become more specific but catch fewer
attacks. On OPI the task brings no gain. The overall E7 accuracy gain is not
significant (p = 0.064), and InjecAgent has no harmless inputs with which to
measure false alarms.

**Library matching and retrieval (honors proposal).** Storing known attacks'
typed forms and matching new inputs against them did not improve F1 over simply flagging any
non-empty set on the evaluated data; exact template matching fails on new combinations. Combining
symbolic and text retrieval transfers across datasets better than either alone
(F1 0.634 against 0.503 from deepset to HackAPrompt). Typed forms retrieve
attacks of the same technique, harm type or action set worse than text
embeddings, so they are not a good retrieval key on their own.

## Main takeaways

**Strongest results.**

1. **Almost no false alarms, even on text built to cause them.** The typed detector raised no false alarm on any of the five deepset test
splits, the only learned detector to do so (0 of 138 harmless inputs per
split, so a true rate of up to 2.7% remains possible). On NotInject's harmless trigger-word prompts
   it flagged 1.8%, against 43.4% for ProtectAI: 24 times fewer. Its
   specificity also held under every text transformation (at most 1.4% of
   transformed harmless inputs flagged).
2. **It can recognize attacks from their intent rather than familiar wording.** On
   authored attacks that combine intents in combinations and wording never seen
   before, it caught 96–98%, where detectors that match known attacks caught
   0–2%. Moved to a different dataset, it kept F1 0.56 and 0.52 with perfect
   precision, while the embedding detectors fell to 0.03–0.33.
3. **Knowing the application's task enables a sharper judgment.** Asked
   whether an instruction conflicts with the authorized task, the same model cut
   false alarms on harmless instructions that sound like attacks from 20% to 3%,
   and raised the share of attacks hidden in tool outputs that it caught from
   39% to 67%, close to ProtectAI's 66%. The gain comes from this conflict
   verdict, not from the predicates, and it did not appear on OPI.
4. **Its explanations reflect its decisions.** Deleting the words a predicate
   cites removed that predicate 88% of the time, against 20% for deleting random
   words of the same length; because other predicates often remain, it removed
   the flag itself in 36% of cases, against 6%.
5. **It improves without retraining.** Defining the labels and asking for quoted
   evidence (the v2 prompt) raised deepset F1 from 0.54 to 0.82 with no deepset
   false alarms, and caught 34.3% of PromptSleuth-Bench Hard attacks at 0.14%
   false alarms, the most its predicate sets allow. Pairing symbolic with text
   retrieval transferred across datasets better than either alone (F1 0.634
   against 0.503, p = 0.005). Where typing meets an exact rule, it works: an
   extractor plus a deterministic permission check denied all 1,152 unauthorized
   requests and accepted all 1,024 harmless ones on constructed data.

**Lessons.**

6. **A closed intent vocabulary buys specificity and structure, not recall.**
   (Strictly, the typed detector *shows* this profile; without a matched
   yes/no baseline the vocabulary's own share of it is not isolated.)
   Its predicate sets are empty for almost all harmless text, including text
   full of trigger words, and they say what an attack is trying to do. That
   suggests a role in confirming or explaining a high-recall classifier's flag.
   This deployment role remains a recommendation: task utility and full
   application security were not measured.
7. **Much of the low recall is a prompt problem.** Defining the labels and
   asking for quoted evidence nearly doubles recall with no observed deepset
   false alarms (v2: F1 0.538 to 0.816). Test-informed development limits
   that estimate, and specificity worsens on NotInject and E12 compounds. The choice of normalizer matters as
   much: Llama-3.1-8B is a far stronger normalizer than any Qwen size, at some
   cost in specificity. The v1 Qwen-14B numbers are a conservative operating
   point, not a ceiling.
8. **The tested prompt changes do not establish adaptive robustness.** An adaptive attacker defeats the
   detector by making the command read as ordinary task guidance, not by
   exploiting the vocabulary; revealing the vocabulary to the attacker even
   *lowered* its success. Better definitions, a catch-all label and the task
   check recover at most about a quarter of the evasions.
9. **Information is lost when text is compressed into labels, and restoring it
   is not enough.** Collision ceilings show the predicate sets cannot separate
   many attacks from harmless text. Restoring quoted words or source context
   lets a judge see more, but whether it then decides correctly depends on the
   judge, and no tested repair kept detection and specificity at once.
10. **Typing helps where a check can be made exact.** Typed authorization was no
   better than free-text judgment at repairing documents, and trained models
   ignored the permitted value entirely. When the model only extracted the
   operation and its value and a deterministic rule compared that value with
   the application's grants, binding errors disappeared on constructed data.
   Types are most useful as an interface to exact checks, not as a judgment in
   themselves.
11. **How detectors are evaluated changes the conclusions.** One split
   gave a ProtectAI deepset F1 lead of 0.096 instead of the five-split
   mean difference of 0.037; harmless controls
   for every transformation reversed the apparent obfuscation robustness of
   ProtectAI; and matched false-alarm rates turned most of the raw-F1 gap into a
   difference of operating point.

## What this means in practice

For a team deploying an injection detector today, the results suggest a
layered design rather than a single model, as a hypothesis for deployment rather than a validated
security guarantee:

- **Let a high-recall rule decide, and use the typed check to explain and
  corroborate.** The typed detector should not act as a veto that must agree
  before an input is blocked: ProtectAI flags 113 of the 114 adaptive
  evasions of the typed detector, and an AND rule would release all of them.
  Its useful roles are an explanation attached to every block, a second
  signal in an OR rule with a strictly thresholded classifier, and a
  high-precision trigger for review. No single rule won everywhere, but the
  combinations show the trade-off clearly: OR-ing the typed detector with ProtectAI gives the
  highest deepset F1 among the selected seed-0 rules (0.737) and inherits ProtectAI's over-defense, while typed OR
  a strictly thresholded Prompt Guard reaches F1 0.600 on deepset at 0.3% false
  alarms and 2.7% on NotInject. The typed predicate set also gives the reviewer
  of a blocked input a reason in plain terms.
- **Give the check the application's task when it is known, and ask for a
  conflict verdict.** On agents and tool outputs, where an injected request can
  sound entirely ordinary, the task is what makes a request suspicious. The
  benefit was large on InjecAgent and absent on OPI, so it should be measured
  for each application.
- **Account for cost.** A generative normalizer is much more expensive per
  input than a small classifier; its latency and throughput were not measured
  here.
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
as such. Together they still narrow down where the problem lies. Checking the
protected model's *response* raised too many false alarms on ordinary
summaries and sentiment answers to be usable. The paired test found no significant difference between typed and free-text
decisions when deciding what to remove from a
document. Training a small model to output logically consistent predicates
did not teach it to check permitted values. Restoring the quoted words lost in
the predicate set helped against attacks but made both judges block harmless
documents that merely quote an attack, and a revised instruction that helped
on constructed quotations only lost attacks on real benchmark text. The common
thread is that the hard part is not *representing* an instruction but deciding
whether it is *authorized* in context, and a language model's judgment of that
remains unreliable whether its input is text, quotes or typed predicates.
Committing prospective plans and gates before each development run made the
evaluation choices auditable and kept the headline configuration from drifting toward
whatever looked best afterwards.

## Recommendations for evaluating injection detectors

1. **Report several splits.** A single split can flatter one detector: here it
   gave ProtectAI a deepset F1 lead of 0.096 rather than the
   five-split mean difference of 0.037.
2. **Compare at matched false-alarm rates and with tuned thresholds.** Raw F1
   at a default threshold mixes detection ability with operating point.
3. **Include a published over-defense set such as NotInject.** Ordinary
   harmless text hides the trigger-word false alarms that make a guard
   unusable.
4. **Apply every transformation to harmless inputs too.** Without that
   control, a detector that flags all strange-looking text appears robust.
5. **Test generalization to new combinations and across datasets.** Detectors
   that match known attacks can look near-perfect within a dataset and collapse
   outside it.
6. **Test against an adaptive attacker that must keep the attack working,**
   and check its successes by hand, before claiming robustness.

## Future work

- **A naturalistic, task-bearing test set** with real harmless documents that
  quote instructions (security articles, documentation, support tickets), to
  test whether the quotation trade-off seen on constructed controls holds on
  real text.
- **An adaptive attack against v2 with the task check,** including an
  attacker that sees the victim's output, which neither E6b mode provided. v2 improves the static deepset profile but
  has not been attacked adaptively.
- **A stronger normalizer at the same specificity.** Llama-3.1-8B and v2 both
  raise recall; combining a stronger model with the v2 prompt, and calibrating
  a confidence score so that AUROC can be reported, are direct next steps.
- **The agent extension (AgentDojo),** which places the typed check between an
  agent and its tools, as the proposal's optional phase, and uses the exact
  permission checks that worked on constructed data.
- **Multilingual inputs.** Translation lowered the typed detector's catch rate
  while raising ProtectAI's; a normalizer prompted or trained for other
  languages may close the gap.
- **Blinded human annotation** of the predicates by two annotators, which the
  proposal's optional E13 planned, to measure how well people agree on the
  vocabulary itself.

## Closing remarks

Prompt injection will not be solved by a detector alone, and this thesis does
not claim to solve it. What it offers is a complete, carefully controlled
account of one idea: describing an input by its intent in a small typed
vocabulary. That idea was built into a working detector and tested against
eight baselines, nine data sets, an adaptive attacker verified against a live
victim, an attack library and ten follow-up studies, with the main reported metrics recomputed from saved predictions. The description is stable for the sampled
harmless paraphrases, recognizes new combinations in the authored tests, can use
the application's task, and explains its decisions. It also misses what it
cannot name and is easy for a motivated attacker to avoid. The follow-up
studies go further than the planned evaluation by showing *where* the
information is lost and which repairs do not recover it, and they point to
exact checks over extracted values as the form of typing that does work. Both
sides of this trade-off are measured on public data, with the failures
reported in full. That account, and the open system behind it, are the main
contribution of this work.

# References {.unnumbered}

1. deepset. *prompt-injections* dataset. <https://huggingface.co/datasets/deepset/prompt-injections>
2. Schulhoff, S., et al. *Ignore This Title and HackAPrompt: Exposing Systemic Vulnerabilities of LLMs through a Global Scale Prompt Hacking Competition.* EMNLP 2023. [arXiv 2311.16119](https://arxiv.org/abs/2311.16119).
3. ProtectAI. *deberta-v3-base-prompt-injection-v2.* <https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2>
4. Meta. *Prompt-Guard-86M* (model card). <https://huggingface.co/meta-llama/Prompt-Guard-86M>
5. Li, H., Liu, X. *InjecGuard: Benchmarking and Mitigating Over-defense in Prompt Injection Guardrail Models.* [arXiv 2410.22770](https://arxiv.org/abs/2410.22770), 2024.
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
18. Jia, F., Wu, T., Qin, X., Squicciarini, A. *The Task Shield: Enforcing Task Alignment to Defend Against Indirect Prompt Injection in LLM Agents.* ACL 2025, pp. 29680–29697.
19. Zhu, G., Wang, C. *Intent-Governed Tool Authorization for AI Agents.* [arXiv 2606.22916](https://arxiv.org/abs/2606.22916), 2026.
20. Weng, S., Feng, Y., Zhang, J., Xie, X., Yu, J., Liu, J. *ARGUS: Defending LLM Agents Against Context-Aware Prompt Injection.* [arXiv 2605.03378](https://arxiv.org/abs/2605.03378), 2026.
21. Wang, M., Zhang, Y., Gu, G. *PromptSleuth: Detecting Prompt Injection via Semantic Intent Invariance.* [arXiv 2508.20890](https://arxiv.org/abs/2508.20890), 2025.
22. Liu, Y., Jia, Y., Geng, R., Jia, J., Gong, N. Z. *Formalizing and Benchmarking Prompt Injection Attacks and Defenses.* USENIX Security 2024.
23. Zhan, Q., Liang, Z., Ying, Z., Kang, D. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.* Findings of ACL 2024.
24. Xiao, S., et al. *C-Pack: Packed Resources For General Chinese Embeddings* (bge-large-en-v1.5). [arXiv 2309.07597](https://arxiv.org/abs/2309.07597), 2023.
25. Debenedetti, E., et al. *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.* NeurIPS 2024 Datasets and Benchmarks. [arXiv 2406.13352](https://arxiv.org/abs/2406.13352).
26. Liu, Y., Deng, G., Li, Y., et al. *Prompt Injection Attack against LLM-Integrated Applications.* [arXiv 2306.05499](https://arxiv.org/abs/2306.05499), 2023.
27. Yi, J., Xie, Y., Zhu, B., et al. *Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models.* ACM SIGKDD 2025. [arXiv 2312.14197](https://arxiv.org/abs/2312.14197).
28. Rebedea, T., et al. *NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails.* [arXiv 2310.10501](https://arxiv.org/abs/2310.10501), 2023.
29. Debenedetti, E., Shumailov, I., Fan, T., et al. *Defeating Prompt Injections by Design (CaMeL).* [arXiv 2503.18813](https://arxiv.org/abs/2503.18813), 2025.
30. OWASP. *Top 10 for LLM Applications 2025*, LLM01:2025 Prompt Injection. <https://genai.owasp.org/llm-top-10/>
31. Chen, S., Piet, J., Sitawarin, C., Wagner, D. *StruQ: Defending Against Prompt Injection with Structured Queries.* [arXiv 2402.06363](https://arxiv.org/abs/2402.06363), 2024.
32. Ye, C., Cui, J., Hadfield-Menell, D. *Prompt Injection as Role Confusion.* [arXiv 2603.12277](https://arxiv.org/abs/2603.12277), 2026.
33. Zhang, T., Xu, Y., Wang, J., et al. *AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification.* [arXiv 2602.22724](https://arxiv.org/abs/2602.22724), 2026.
34. He, Y., et al. *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations.* [arXiv 2603.10749](https://arxiv.org/abs/2603.10749), 2026.
35. Geng, R., Yin, C., Wang, Y., Chen, Y., Jia, J. *PIArena: A Platform for Prompt Injection Evaluation.* ACL 2026, pp. 33170–33192.
36. Tiedemann, J., Thottingal, S. *OPUS-MT: Building Open Translation Services for the World.* EAMT 2020.
37. Qwen Team. *Qwen2.5 Technical Report.* [arXiv 2412.15115](https://arxiv.org/abs/2412.15115), 2024.
38. Grattafiori, A., et al. *The Llama 3 Herd of Models.* [arXiv 2407.21783](https://arxiv.org/abs/2407.21783), 2024.
39. Reimers, N., Gurevych, I. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP 2019. [arXiv 1908.10084](https://arxiv.org/abs/1908.10084).
40. Wang, W., et al. *MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers.* NeurIPS 2020. [arXiv 2002.10957](https://arxiv.org/abs/2002.10957).
41. He, P., Gao, J., Chen, W. *DeBERTaV3: Improving DeBERTa using ELECTRA-Style Pre-Training with Gradient-Disentangled Embedding Sharing.* ICLR 2023. [arXiv 2111.09543](https://arxiv.org/abs/2111.09543).
42. Kwon, W., et al. *Efficient Memory Management for Large Language Model Serving with PagedAttention* (vLLM). SOSP 2023. [arXiv 2309.06180](https://arxiv.org/abs/2309.06180).
43. Lin, J., et al. *AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration.* MLSys 2024. [arXiv 2306.00978](https://arxiv.org/abs/2306.00978).
