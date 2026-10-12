# Honors Thesis Proposal (original, two pages)

*Transcribed from the original proposal document, supplied by the student on
October 12, 2026. The detailed proposal later revised with the advisor
(August 2026) is `docs/proposal.md` / `docs/proposal.pdf`. Thesis Appendix B
checks the thesis against both.*

**Detecting Explicit Prompt Injection through Typed First-Order Logic Normalization**
Computer Science / Computer Engineering Honors Thesis

## Motivation and Problem Domain

Prompt injection has emerged as one of the most important security problems in LLM-integrated
systems because language models often process trusted instructions and untrusted data in the
same textual context [2, 1]. In this setting, attackers can embed natural-language directives such
as "ignore previous instructions," "print yes," or "reveal the hidden prompt" into documents,
webpages, resumes, or other external content. When the model interprets those directives as
executable instructions rather than passive data, it may abandon the intended user task and instead
carry out an attacker-chosen task [3, 4]. Prior work has shown that these attacks are practical,
diverse, and difficult to defend with simple pattern matching alone [2, 3].

This thesis proposes that a meaningful subset of prompt injection attacks can be studied as a
semantic normalization problem. In particular, many explicit attacks appear in natural language
but express recurring logical intentions: overriding prior instructions, redirecting the task, revealing
confidential prompts, or exfiltrating sensitive information. If those attacks can be translated into
a controlled, typed first-order logic (FOL) representation, then the system may be able to match
semantically similar attacks even when the surface wording changes.

## Problem Scope

This project is intentionally narrow and will focus only on explicit prompt injection families
that are most naturally captured by symbolic semantics:

- explicit override attacks (for example, "ignore previous instructions"),
- goal hijacking to a clearly different task,
- prompt leaking or secret-reveal requests, and
- plain-language exfiltration commands.

The project will not attempt to solve harder cases such as role confusion, forged chain-of-thought,
or multi-turn takeover through memory. Recent work suggests that those failure modes depend on
source confusion, privilege confusion, or action-level causal influence rather than explicit semantic
similarity alone [7, 5, 6]. The proposed thesis is therefore positioned as a targeted detector and
analysis framework, not as a complete defense against all prompt injection.

## Research Questions

- **RQ1.** Can explicit prompt injection attacks be normalized into a typed FOL representation with
  acceptable consistency across paraphrases?
- **RQ2.** Does FOL-based normalization improve retrieval or detection of explicit prompt injections
  compared with lexical matching or embedding-only retrieval?
- **RQ3.** Which explicit attack families are captured well by symbolic normalization, and which families
  remain difficult even after normalization?
- **RQ4.** Does adding source metadata such as user input, webpage text, retrieved passage, or tool output
  improve the usefulness of the logical representation?

## Proposed Mechanism and Methods

The thesis will design a typed FOL-style intermediate representation for explicit prompt
injection. Rather than translating unrestricted text into arbitrary theorem-prover-ready logic, the
project will define a controlled schema with predicates such as Override(PriorInstructions),
InjectedTask(X), Reveal(SystemPrompt), Disclose(SecretData), Action(SendEmail), and Intent(Exfiltration).
A prompt or suspicious span will then be mapped into this logic-like structure using a constrained
translator.

The system will store known successful prompt injections in a structured library that includes
the original text, the normalized logical form, the attack family, and source metadata. At test
time, an incoming prompt or suspicious text span will be normalized into the same representation
and compared against the stored library using predicate overlap, template matching, and nearest-neighbor
retrieval over symbolic features. The central hypothesis is that explicit prompt injection
can often be recognized more reliably from logical intent than from raw lexical similarity.

Empirically, the project will build an evaluation set from explicit attack families discussed in prior
prompt injection benchmarks and case studies [2, 1, 3]. The student will compare four variants: (1)
keyword or phrase matching, (2) embedding-only retrieval, (3) symbolic matching over the FOL
representation, and (4) a hybrid symbolic-plus-retrieval model. Metrics will include attack detection
accuracy, family-level retrieval quality, false-positive rate on benign prompts, and robustness under
paraphrase.

## Expected Outcomes and Contributions

The expected outcome is a compact, interpretable system that shows whether explicit prompt
injection can be normalized into symbolic structure in a way that improves detection and retrieval.
The thesis is expected to contribute: (1) a typed FOL schema for explicit prompt injection intent,
(2) a benchmark-oriented evaluation of symbolic normalization versus text-based baselines, and (3)
an analysis of which attack families are semantically stable enough to benefit from formalization.
Even if the method does not solve the broader prompt injection problem, it can still produce a
useful detector for explicit malicious-instruction families and provide a clearer taxonomy of attack
semantics.

## References

1. Yi Liu, Gelei Deng, Yuekang Li, Kailong Wang, Zihao Wang, Xiaofeng Wang, Tianwei Zhang, Yepang Liu, Haoyu Wang, Yan Zheng, Leo Yu Zhang, and Yang Liu. Prompt Injection Attack against LLM-Integrated Applications. arXiv:2306.05499, 2023.
2. Yupei Liu, Yuqi Jia, Runpeng Geng, Jinyuan Jia, and Neil Zhenqiang Gong. Formalizing and Benchmarking Prompt Injection Attacks and Defenses. arXiv:2310.12815, 2023.
3. Jingwei Yi, Yueqi Xie, Bin Zhu, Emre Kiciman, Guangzhong Sun, Xing Xie, and Fangzhao Wu. Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models. KDD 2025.
4. Sizhe Chen, Julien Piet, Chawin Sitawarin, and David Wagner. StruQ: Defending Against Prompt Injection with Structured Queries. arXiv:2402.06363, 2024.
5. Tian Zhang, Yiwei Xu, Juan Wang, Keyan Guo, Xiaoyang Xu, Bowen Xiao, Quanlong Guan, Jinlin Fan, Jiawei Liu, Zhiquan Liu, and Hongxin Hu. AgentSentry: Mitigating Indirect Prompt Injection in LLM Agents via Temporal Causal Diagnostics and Context Purification. 2026.
6. Yu He, Haozhe Zhu, Yiming Li, Shuo Shao, Hongwei Yao, Zhihao Liu, and Zhan Qin. AttriGuard: Defeating Indirect Prompt Injection in LLM Agents via Causal Attribution of Tool Invocations. arXiv:2603.10749, 2026.
7. Charles Ye, Jasmine Cui, and Dylan Hadfield-Menell. Prompt Injection as Role Confusion. arXiv:2603.12277, 2026.
