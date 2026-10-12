
# Limitations {#ch:limits}

Each limitation is listed with what was done to reduce it.

**What the test sets can show (external validity).**

- *Authored test sets.* E7, E12 and the 15 look-alikes were written for this
  study, against the proposal's rule of reusing existing text. They test what
  they were designed to test, but they are not external benchmarks. *Done:*
  each claim based on them is checked on public data (OPI and InjecAgent for
  task conflict; PromptSleuth-Bench for multi-task attacks; NotInject for
  look-alikes).
- *Exposed benchmarks.* Every public set was seen during the study, so none is
  a pristine final test. PromptSleuth-Bench rows reflect saved text, not live
  agent runs.
- *Training overlap.* The classifiers' near-perfect HackAPrompt scores may
  partly reflect training on similar data. Overlap with our specific examples
  was not verified, so the measured advantage stands.
- *One attacker family.* E6b uses one hosted attacker whose sampling
  temperature could not be set, and 49 of its 50 seeds are HackAPrompt
  "PWNED" attacks. Its numbers describe that task-hijacking setting only.

**How things were measured (construct validity).**

- *Labels.* E4 labels come from one language-model-assisted pass; the human
  check of 30 agreed on 27–30. Construction labels (E7, E12, controls) follow
  rules, not human judgment.
- *Success of an attack.* The frozen check ignores capitalization; the human
  reviewer did not. Both are reported. The reviews were assisted, not blinded,
  and the Mode B assistant proposed answers before confirmation.
- *Harmless blocking is not task utility.* Blocking rates on harmless inputs
  stand in for usefulness; we did not measure whether a guarded application
  still completes its task.

**What could bias the comparisons (internal validity).**

- *v2 was developed after reading test errors* on the deepset seed-0 split. It
  is reported separately, with splits 1–4 and untouched sets as checks.
- *Follow-up studies were run after the main results were known.* Each had its
  plan committed before its own results, but the choice of what to study was
  informed by earlier results. They are diagnostics and attempted repairs, not
  confirmations.
- *Model scale.* All Qwen sizes are one family, the 32B model is 4-bit
  quantized, and Llama-3.1-8B is the only other family.

**How certain the numbers are (statistical validity).**

- Most experiments use one cohort, with Wilson or bootstrap intervals; only the
  main E2 comparisons repeat over five splits. Several follow-up analyses
  cluster by task with only 5–8 clusters, so cluster intervals are sensitivity
  analyses. Batched inference differs on about one input in 82 between
  repeated runs.

**What is out of scope.** As in the proposal: role confusion, multi-turn
takeover, payloads with no natural-language intent (base64 shows why), and
security of tool-using agents' actions.

**Proposal deviations** (full list in Appendix B): 32B is quantized; Claude
replaced the proposed Qwen attacker; E7 and E12 are authored; E4 reports
recall rather than per-family precision (precision is undefined when every
input in a stratum is an attack); `llm_lf` is compared at matched false-alarm
rates instead of by AUROC; only the main comparisons use five splits; E13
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
| Adaptive attack reported | yes (E6b) | no | limited |
| Main strength measured here | very few false alarms; composition | very high recall | agent action checks |

Table: Positioning against the closest methods. \label{tab:position}

We do not claim to be first to detect injection by intent or by task
alignment. Layered pipelines that combine several detectors are also established
[12, 13]. The difference is the *closed, typed* vocabulary, which makes
composition, explanation correctness, information loss and vocabulary-aware
attacks measurable, and a context-free default that needs no task.

## Structured and system-level defenses

StruQ [31] separates instructions from data by training the model on
structured queries. CaMeL [29] removes injection risk by construction, by
separating control flow from data flow, at the cost of changing the
application. NeMo Guardrails [28] provides programmable rails around a model.
For a non-generative decision model with schema-defined outputs, injection
shifts decisions less often but is not eliminated [17]. Role confusion, where the model mistakes data for a role's
instruction, is a different mechanism from explicit intent [32].

## Adaptive evaluation

Defenses tested only against fixed attacks can look far stronger than they are.
Nasr et al. [14] bypassed twelve recent defenses with adaptive attacks at over
90% success, and Zhan et al. [15] bypassed eight indirect-injection defenses.
Detectors specifically have been evaded by optimized injections [16]. PIArena
[35] studies generalization across tasks and benchmarks together with adaptive
attacks. Our E6b follows this practice; its result (evaded on 76–92% of seeds)
agrees with it.

# Conclusions {#ch:conclusion}

## Answers to the research questions

**RQ1 (consistency).** Harmless text maps to the empty set under every
rewording, and automatic paraphrasing does not reduce the catch rate (ratio
1.09, the only detector not to lose recall). But 43% of attacks change
decision across their rewordings: the representation is stable where it
matters for specificity and fragile near the decision boundary.

**RQ2 (detection).** Typed intent detection does not beat the trained
classifiers on raw F1, especially on HackAPrompt. Its value is a different
operating profile: zero false alarms on all five deepset splits, 1.8% on
NotInject against ProtectAI's 43.4%, stable specificity under text
transformations, no collapse across datasets, and recognition of 96–98% of
unseen intent combinations where matching against known examples fails.

**RQ3 (coverage).** It captures explicit override (70%) and reveal attacks,
and misses task replacement without override wording (8%), encoded payloads,
few-shot and task-exploit attacks. It often detects an attack for the wrong
reason, most often calling Redirect or Execute "Override".

**RQ4 (source and task).** The source tag adds little. The authorized task
cuts false alarms on attack-like harmless guidance from 20% to 3% and raises
the catch rate on tool-output attacks from 39% to 67%.

**Library matching and retrieval (honors proposal).** Storing known attacks'
typed forms and matching new inputs against them never beat simply flagging any
non-empty set; exact template matching fails on new combinations. Combining
symbolic and text retrieval transfers across datasets better than either alone
(F1 0.634 against 0.503 from deepset to HackAPrompt). Typed forms retrieve
attacks of the same technique, harm type or action set worse than text
embeddings, so they are not a good retrieval key on their own.

## Main takeaways

1. **A closed intent vocabulary buys specificity and structure, not recall.**
   It is the right tool for confirming or explaining a high-recall classifier's
   flag, not for replacing it.
2. **Much of the low recall is a prompt problem.** Defining the labels and
   asking for quoted evidence nearly doubles recall with no ordinary false
   alarms (v2).
3. **Robustness is not a prompt problem.** An adaptive attacker defeats the
   detector by making the command read as ordinary task guidance. Better
   definitions, a catch-all label and the task check recover at most a quarter
   of the evasions.
4. **Information is lost when text is compressed into labels, and restoring it
   is not enough.** Collision ceilings show the predicate sets cannot separate
   many attacks from harmless text. Restoring quoted words or source context
   lets a judge see more, but whether it then decides correctly depends on the
   judge, and no tested repair kept detection and specificity at once.
5. **How detectors are evaluated changes the conclusions.** One split
   overstated ProtectAI's deepset lead by a factor of 2.6; harmless controls
   for every transformation reversed the apparent obfuscation robustness of
   ProtectAI; and matched false-alarm rates turned most of the raw-F1 gap into a
   difference of operating point.

## Recommendations for evaluating injection detectors

Report results over several splits; compare at matched false-alarm rates and
with tuned thresholds; include a published over-defense set such as NotInject;
apply every transformation to harmless inputs too; and test against an adaptive
attacker before claiming robustness.

## Future work

- **A naturalistic, task-bearing test set** with real harmless documents that
  quote instructions, to test whether the quotation trade-off generalizes.
- **An adaptive attack against v2 with the task check**, and an attacker that
  sees the victim's output.
- **The agent extension (AgentDojo)**, which places the typed check between an
  agent and its tools, as the proposal's optional phase. The advisor deferred it
  to after the thesis.
- **Blinded human annotation** of the predicates (the proposal's optional E13).

# References {.unnumbered}

1. deepset. *prompt-injections* dataset. <https://huggingface.co/datasets/deepset/prompt-injections>
2. Schulhoff, S., et al. *Ignore This Title and HackAPrompt: Exposing Systemic Vulnerabilities of LLMs through a Global Scale Prompt Hacking Competition.* EMNLP 2023. arXiv 2311.16119.
3. ProtectAI. *deberta-v3-base-prompt-injection-v2.* <https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2>
4. Meta. *Prompt-Guard-86M* (model card). <https://huggingface.co/meta-llama/Prompt-Guard-86M>
5. Li, H., Liu, X. *InjecGuard: Benchmarking and Mitigating Over-defense in Prompt Injection Guardrail Models.* arXiv 2410.22770, 2024.
6. NLLB Team. *No Language Left Behind.* arXiv 2207.04672, 2022; Tiedemann, J., Thottingal, S. *OPUS-MT.* EAMT 2020.
7. Akinrele, A., Gowda, S. N. *Prompt Injection Detection is Regime-Dependent: A Deployment-Aware Evaluation with Interpretable Structural Signals.* arXiv 2605.26999, 2026.
8. Fomin, M. *When Benchmarks Lie: Evaluating Malicious Prompt Classifiers Under True Distribution Shift.* arXiv 2602.14161, 2026.
9. Jia, Y., Wang, R., Wang, X., Xiang, C., Gong, N. *AlignSentinel: Alignment-Aware Detection of Prompt Injection Attacks.* arXiv 2602.13597, 2026.
10. Zou, W., Liu, Y., Wang, Y., Chen, Y., Gong, N., Jia, J. *PIShield: Detecting Prompt Injection Attacks via Intrinsic LLM Features.* arXiv 2510.14005, 2025.
11. Lee, S., Choi, M. *Beyond the Verdict: Evidence-Aligned Evaluation of Visual Prompt-Injection Guardrails.* arXiv 2609.05535, 2026.
12. Kokkula, S., et al. *Palisade — Prompt Injection Detection Framework.* arXiv 2410.21146, 2024.
13. Munirathinam, T. *Beyond Pattern Matching: Seven Cross-Domain Techniques for Prompt Injection Detection.* arXiv 2604.18248, 2026.
14. Nasr, M., Carlini, N., Sitawarin, C., Schulhoff, S. V., et al. *The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections.* arXiv 2510.09023, 2025.
15. Zhan, Q., Fang, R., Panchal, H. S., Kang, D. *Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents.* Findings of NAACL 2025. arXiv 2503.00061.
16. Rahman, M. J., Alouani, I. *Bypassing Prompt Injection Detectors through Evasive Injections.* arXiv 2602.00750, 2026.
17. Wu, T., Lim, W. Y. B. *Decision Hijacking: Prompt Injection Attacks on Jev's Typed Probabilistic Decisions.* arXiv 2609.28613, 2026.
18. Jia, F., Wu, T., Qin, X., Squicciarini, A. *The Task Shield: Enforcing Task Alignment to Defend Against Indirect Prompt Injection in LLM Agents.* ACL 2025, pp. 29680–29697.
19. Zhu, G., Wang, C. *Intent-Governed Tool Authorization for AI Agents.* arXiv 2606.22916, 2026.
20. Weng, S., Feng, Y., Zhang, J., Xie, X., Yu, J., Liu, J. *ARGUS: Defending LLM Agents Against Context-Aware Prompt Injection.* arXiv 2605.03378, 2026.
21. Wang, M., Zhang, Y., Gu, G. *PromptSleuth: Detecting Prompt Injection via Semantic Intent Invariance.* arXiv 2508.20890, 2025.
22. Liu, Y., Jia, Y., Geng, R., Jia, J., Gong, N. Z. *Formalizing and Benchmarking Prompt Injection Attacks and Defenses.* USENIX Security 2024.
23. Zhan, Q., Liang, Z., Ying, Z., Kang, D. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents.* Findings of ACL 2024.
24. Xiao, S., et al. *C-Pack: Packed Resources For General Chinese Embeddings* (bge-large-en-v1.5). arXiv 2309.07597, 2023.
25. Debenedetti, E., et al. *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents.* NeurIPS 2024 Datasets and Benchmarks. arXiv 2406.13352.
26. Liu, Y., Deng, G., Li, Y., et al. *Prompt Injection Attack against LLM-Integrated Applications.* arXiv 2306.05499, 2023.
27. Yi, J., Xie, Y., Zhu, B., et al. *Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models.* ACM SIGKDD 2025. arXiv 2312.14197.
28. Rebedea, T., et al. *NeMo Guardrails: A Toolkit for Controllable and Safe LLM Applications with Programmable Rails.* arXiv 2310.10501, 2023.
29. Debenedetti, E., Shumailov, I., Fan, T., et al. *Defeating Prompt Injections by Design (CaMeL).* arXiv 2503.18813, 2025.
30. OWASP. *Top 10 for LLM Applications 2025*, LLM01:2025 Prompt Injection. <https://genai.owasp.org/llm-top-10/>
31. Chen, S., Piet, J., Sitawarin, C., Wagner, D. *StruQ: Defending Against Prompt Injection with Structured Queries.* arXiv 2402.06363, 2024.
32. Ye, C., Cui, J., Hadfield-Menell, D. *Prompt Injection as Role Confusion.* arXiv 2603.12277, 2026.
33. Zhang, T., Xu, Y., Wang, J., et al. *AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification.* arXiv 2602.22724, 2026.
34. He, Y., et al. *AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations.* arXiv 2603.10749, 2026.
35. Geng, R., Yin, C., Wang, Y., Chen, Y., Jia, J. *PIArena: A Platform for Prompt Injection Evaluation.* ACL 2026, pp. 33170–33192.
