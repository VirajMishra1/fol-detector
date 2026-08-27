# Honors Thesis Reading Notes — LLM Agent Security & DSL-Based Defenses

> Research area: Securing tool-using LLM agents against prompt injection attacks
> Thesis direction: DSL for safe action and argument binding in workspace-style agents
> Advisors: Prof. Suman + Keshav
> Last updated: 2026-07-22

---

## Table of Contents

1. [Thesis Proposals](#thesis-proposals)
2. [Paper Summaries](#paper-summaries)
3. [Paper Relationship Map](#paper-relationship-map)
4. [Research Gaps & Potential Tracks](#research-gaps--potential-tracks)
5. [Open Questions for Advisor Discussion](#open-questions-for-advisor-discussion)

---

## Thesis Proposals

### Chosen Direction: DSL for Safe Action and Argument Binding

**Core idea:** Build a domain-specific language that acts as a safe intermediate layer between natural-language planning and tool execution. The LLM may propose a plan, but execution must pass through a restricted action language with typed arguments and trusted resolution.

**Three key mechanisms:**
1. **Trusted task projection** — Convert user request into DSL plan using trusted input only; untrusted tool outputs cannot rewrite control flow.
2. **Typed tool-result parsing** — Parse and validate only needed fields from tool outputs rather than feeding raw text back to the agent.
3. **Trusted argument binding** — Resolve high-risk values (recipients, file IDs, URLs) through trusted stores/metadata, not free text from mixed-trust context.

**Research questions:**
- RQ1: Can a workspace-specific DSL reduce argument-level prompt injection attacks?
- RQ2: Which attack classes benefit most from DSL enforcement?
- RQ3: How much benign task utility is preserved under DSL constraints?
- RQ4: Does DSL + typed parsing outperform prompt-only defenses?

**Evaluation domain:** Email, calendar, cloud-document workflows (AgentDojo-style).

### Alternative (Not Chosen): FOL-Based Prompt Injection Detection

Typed first-order logic normalization for detecting explicit prompt injection. Focused on override attacks, goal hijacking, prompt leaking, exfiltration commands. Would produce a semantic detection/retrieval system rather than an execution-layer defense.

---

## Paper Summaries

### 1. CaMeL: Defeating Prompt Injections by Design
**Authors:** Debenedetti, Shumailov, Fan, Hayes, Carlini, Fabian, Kern, Shi, Terzis, Tramer (Google / ETH Zurich)
**Venue:** arXiv 2503.18813, June 2025
**PDF:** `2503.18813v2.pdf`

**Summary:**
CaMeL is a system-level defense that extracts control flow and data flow from a trusted user query, then enforces capability-based security policies during execution. It uses a Privileged LLM (sees only the trusted query) to generate a plan as pseudo-Python code, and a Quarantined LLM (no tool access) to process untrusted data. A custom Python interpreter tracks data provenance and enforces policies when tools are called.

**Key contributions:**
- Separates control flow (from trusted query) and data flow (may touch untrusted data)
- Capability metadata on every value — tracks sources, allowed recipients
- Custom interpreter enforces policies at tool-call time
- Solves 77% of AgentDojo tasks with provable security (vs. 84% undefended)

**Limitations the DSL thesis can address:**
- Static policies — CaMeL cannot update rules dynamically; everything must be known upfront
- Uses full Python as the plan language — overly expressive for a security-critical layer
- Utility degradation (7% drop) from overly conservative policy enforcement
- The Quarantined LLM can still be manipulated to return wrong data (data flow attacks)

**Relevance to thesis:** *Highest.* CaMeL is the closest existing system to the proposed DSL. The thesis can argue that a narrower, purpose-built DSL (vs. Python) provides tighter guarantees with less overhead. The DSL can also integrate typed tool-result parsing (which CaMeL doesn't do) and explore dynamic policy updates.

---

### 2. DRIFT: Dynamic Rule-Based Defense with Injection Isolation
**Authors:** Li, Liu, Chiu, Li, Zhang, Xiao (WashU / Johns Hopkins)
**Venue:** arXiv 2506.12104, March 2026
**PDF:** `2506.12104v3.pdf`

**Summary:**
DRIFT addresses CaMeL's static-policy limitation with three components: (1) **Secure Planner** constructs a function trajectory + JSON-schema parameter checklists from the user query; (2) **Dynamic Validator** monitors deviations during execution, evaluating alignment with user intent and applying privilege-aware control (Read/Write/Execute); (3) **Injection Isolator** continuously sanitizes the agent's memory stream after each interaction.

**Key contributions:**
- Dynamic security policy that can adapt during execution
- Privilege-aware control distinguishing read vs. write vs. execute operations
- Memory isolation to prevent long-term injection persistence
- Reduces ASR from 30.7% to 1.4% on GPT-4o-mini while outperforming CaMeL's utility by 15-19%

**Limitations:**
- Dynamic policy mechanism is itself an attack surface (policy validator sees some context)
- JSON-schema checklists are less formally constrained than a typed DSL
- No formal proof of security guarantees (empirical only)

**Relevance to thesis:** *High.* DRIFT's dynamic validation and memory isolation are complementary to the DSL approach. The thesis could integrate DRIFT-style dynamic validation as a runtime component atop the DSL, or argue that the DSL's type system subsumes the need for dynamic policy checking.

---

### 3. Design Patterns for Securing LLM Agents against Prompt Injections
**Authors:** Beurer-Kellner, Dobos, Grosse, Buesser, Cretu, Debenedetti, Fabian, Fischer, Naeff, Ozoani, Paverd, Tramer, Volhejn (multi-institution)
**Venue:** arXiv 2506.08837, June 2025
**PDF:** `2506.08837v3.pdf`

**Summary:**
Proposes six principled design patterns for LLM agents that trade generality for security. The guiding principle: once an agent ingests untrusted input, it must be constrained so that input cannot trigger consequential actions.

**Six patterns:**
1. **Action-Selector** — Agent acts as a "switch" selecting from predefined actions (no feedback loop)
2. **Data-over-the-wall** — Agent processes untrusted data but cannot take actions; results passed to a separate secure module
3. **Structured Output** — Agent outputs structured data (JSON/enum) validated by deterministic code before execution
4. **Dual LLM** — Privileged LLM plans, Quarantined LLM processes untrusted data
5. **Capability-Based** — Values tagged with capabilities restricting their use (= CaMeL)
6. **Human-in-the-Loop** — Agent proposes, human approves

**Key insight for thesis:** Patterns 1-3 are the most directly relevant to DSL design. The Action-Selector pattern maps to a DSL with a fixed action vocabulary. Structured Output maps to typed arguments. The DSL essentially combines patterns 1, 3, and 4 into a single coherent framework.

**Relevance to thesis:** *High.* Provides the conceptual taxonomy for positioning the DSL. The thesis can frame the DSL as a principled composition of multiple design patterns.

---

### 4. Defense Against Indirect Prompt Injection via Tool Result Parsing
**Authors:** Yu, Cheng, Liu (Harbin Institute of Technology)
**Venue:** arXiv 2601.04795, January 2026
**PDF:** `2601.04795v1.pdf`

**Summary:**
Observes that tool outputs often contain far more data than the agent needs, and injections hide in this excess. Proposes parsing tool results to extract only the required fields, filtering out potential injections. Uses format validation (e.g., email must match regex) and content sanitization for large text chunks.

**Key insights:**
- Tool results return more data than needed → bigger attack surface
- Required data conforms to specific formats → can be validated
- Prompt-based approach: no training needed, model-agnostic, easy to deploy
- Achieves lowest ASR to date on AgentDojo while maintaining competitive utility

**Relevance to thesis:** *Very high — directly feeds into DSL mechanism #2 (typed tool-result parsing).* The DSL can formalize this as part of its type system: each action's return type is declared in the DSL, and only typed fields are extracted from raw tool output.

---

### 5. Firewalls to Secure Dynamic LLM Agentic Networks
**Authors:** Abdelnabi, Gomaa, Bagdasarian, Kristensson, Shokri (multi-institution)
**Venue:** arXiv 2502.01822, March 2026
**PDF:** `2502.01822v6.pdf`

**Summary:**
Addresses agent-to-agent communication security with a dual-firewall architecture. The **Language Converter Firewall** converts incoming natural language into a closed, domain-specific structured protocol (validated fields, no free-form text). The **Data Abstraction Firewall** transforms outgoing data to the minimum granularity needed for the task (e.g., full address → "Paris area").

**Key contributions:**
- Context projection as unifying principle: each task defines a context, firewalls project onto it
- Structural elimination of manipulation (no channel for persuasion/injection to arrive)
- Rules learned automatically from demonstration corpora
- 80-90% reduction in privacy attack success, security attacks down to <4%

**Key insight for thesis:** The Language Converter Firewall is conceptually very close to a DSL — it converts arbitrary NL into a constrained structured protocol. The difference is scope: firewalls target inter-agent communication, while the DSL targets intra-agent tool execution. But the shared principle (constrained vocabulary eliminates attack surface) is the same.

**Relevance to thesis:** *High.* The thesis can cite this as evidence that structured protocols defeat prompt injection by design. Could also borrow the idea of learning rules from demonstrations for DSL policy specification.

---

### 6. NeMo Guardrails: Programmable Rails for LLM Applications
**Authors:** Rebedea, Dinu, Sreedhar, Parisien, Cohen (NVIDIA)
**Venue:** arXiv 2310.10501, October 2023
**PDF:** `2310.10501v1.pdf`

**Summary:**
Open-source toolkit for adding programmable guardrails to LLM-based conversational systems. Uses **Colang**, a custom modeling language for defining dialogue flows. A runtime engine acts as a proxy between user and LLM, interpreting Colang rules. Uses canonical forms (intent-like but LLM-generated) and chain-of-thought prompting.

**Key contributions:**
- Colang as a DSL for dialogue control (topical rails + execution rails)
- Runtime dialogue manager that interprets and enforces rules
- Model-agnostic, interpretable, deployable without retraining

**Relevance to thesis:** *Medium-High.* NeMo Guardrails is a precedent for using a DSL to constrain LLM behavior. However, Colang targets dialogue flows (conversational control), not tool-execution security. The thesis DSL is narrower and security-focused. Good related work to cite as prior art in DSL-for-LLM space.

---

### 7. LMQL: Prompting Is Programming — A Query Language for LLMs
**Authors:** Beurer-Kellner, Fischer, Vechev (ETH Zurich)
**Venue:** PLDI 2023 (ACM 3591300)
**PDF:** `3591300.pdf`

**Summary:**
Introduces Language Model Programming (LMP) — extending prompting with scripting and output constraints. LMQL is a query language with SQL-like declarative elements and imperative scripting. Supports constrained decoding (token masking based on constraints), scripted prompts with control flow, and backend-agnostic execution. Achieves 26-85% cost savings.

**Key contributions:**
- Constraints over LLM output (type restrictions, length limits, vocab restrictions)
- Eager partial evaluation semantics for efficient constrained decoding
- Separation of front-end (user intent) from back-end (model internals)

**Relevance to thesis:** *Medium.* LMQL constrains LLM *output generation*, not *tool execution*. Different layer of the stack. But the idea of declarative constraints over LLM behavior is related. The thesis DSL operates post-generation (constraining what actions can execute), while LMQL operates during generation. Could cite as related work in the "programming languages for LLMs" space.

---

### 8. AgentDojo: Dynamic Environment for Evaluating Prompt Injection in LLM Agents
**Authors:** Debenedetti, Zhang, Balunovic, Beurer-Kellner, Fischer, Tramer (ETH Zurich / Invariant Labs)
**Venue:** NeurIPS 2024 Datasets & Benchmarks
**PDF:** `2406.13352v3.pdf`

**Summary:**
Evaluation framework for agents executing tools over untrusted data. Contains 97 realistic tasks (email, e-banking, travel), 629 security test cases, and various attack/defense paradigms. Not a static test suite — extensible for new tasks, attacks, defenses. Evaluates utility and security via formal state-based checks.

**Key findings:**
- Best LLMs solve <66% of tasks even without attacks
- Best attacks succeed <25% of the time against top agents
- With a secondary detector, attack success drops to 8%
- Attacks benefit only marginally from side information

**Relevance to thesis:** *Very high — primary evaluation platform.* The thesis will likely implement the DSL-constrained agent within AgentDojo and compare against baseline (undefended) and CaMeL (defended) agents. The workspace-style tasks (email, calendar, cloud docs) map directly to the DSL's target domain.

---

### 9. InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents
**Authors:** Zhan, Liang, Ying, Kang (UIUC)
**Venue:** arXiv 2403.02691, August 2024
**PDF:** `2403.02691v3.pdf`

**Summary:**
Benchmark with 1,054 test cases covering 17 user tools and 62 attacker tools. Categorizes attacks into direct harm (financial, device manipulation) and data exfiltration. Evaluates 30 different LLM agents. ReAct-prompted GPT-4 vulnerable 24% of the time; with "hacking prompt" reinforcement, 47%. Fine-tuned agents more resilient (GPT-4 fine-tuned: 7.1%).

**Key findings:**
- Prompted agents >> more vulnerable than fine-tuned agents
- "Hacking prompt" augmentation nearly doubles attack success
- Data stealing attacks generally easier than direct harm attacks

**Relevance to thesis:** *Medium.* Secondary benchmark. InjecAgent is broader (17 tools across many domains) while the thesis is scoped to workspace tasks. Could use selectively for cross-benchmark validation.

---

### 10. Agent Security Bench (ASB): Formalizing and Benchmarking Attacks and Defenses
**Authors:** Zhang, Huang, Mei, Yao, Wang, Zhan, Wang, Zhang (Zhejiang U / Rutgers)
**Venue:** ICLR 2025
**PDF:** `2410.02644v4.pdf`

**Summary:**
Comprehensive framework: 10 scenarios (e-commerce, autonomous driving, finance...), 10 agents, 400+ tools, 27 attack/defense methods, 7 metrics. Covers DPI, IPI, memory poisoning, Plan-of-Thought backdoor attacks, and mixed attacks. Highest average attack success rate: 84.30%. Introduces Net Resilient Performance (NRP) metric for utility-security balance.

**Key contributions:**
- First holistic assessment covering all agent attack surfaces
- Novel PoT Backdoor Attack (training-free, targets system prompt)
- NRP metric balancing utility and security
- Shows existing defenses are often ineffective

**Relevance to thesis:** *Medium.* ASB is broader than the thesis scope but provides context for the threat landscape. The NRP metric could be useful for evaluation. The thesis should acknowledge attack types ASB covers that the DSL does not address (e.g., memory poisoning, PoT backdoor).

---

## Paper Relationship Map

```
                        EVALUATION BENCHMARKS
                    ┌──────────┬──────────────┐
                    │ AgentDojo│  InjecAgent   │
                    │ (2024)   │  (2024)       │
                    │ 97 tasks │  1054 cases   │
                    └────┬─────┴──────┬────────┘
                         │            │
                    ┌────┴────────────┴────┐
                    │   ASB (ICLR 2025)    │
                    │   10 scenarios, 400+ │
                    │   tools, 27 methods  │
                    └──────────┬───────────┘
                               │
            ┌──────────────────┼──────────────────┐
            │                  │                   │
    SYSTEM-LEVEL DEFENSES      │          DSL/LANGUAGE APPROACHES
    ┌───────────────────┐      │          ┌───────────────────┐
    │ CaMeL (2025)      │      │          │ NeMo Guardrails   │
    │ Control/data flow │◄─────┤          │ Colang DSL (2023) │
    │ + capabilities    │      │          └───────────────────┘
    └────────┬──────────┘      │          ┌───────────────────┐
             │                 │          │ LMQL (PLDI 2023)  │
    ┌────────▼──────────┐      │          │ Query language    │
    │ DRIFT (2026)      │      │          └───────────────────┘
    │ Dynamic policies  │      │
    │ + memory isolation│      │
    └───────────────────┘      │
                               │
    ┌───────────────────┐      │
    │ Tool Result        │      │
    │ Parsing (2026)    │◄─────┤
    └───────────────────┘      │
                               │
    ┌───────────────────┐      │
    │ Firewalls (2026)  │◄─────┘
    │ Dual firewall for │
    │ agent-to-agent    │
    └───────────────────┘

    ┌───────────────────────────────────┐
    │ Design Patterns (2025)            │
    │ Taxonomy: action-selector,        │
    │ structured output, dual LLM,      │
    │ capability-based, data-over-wall  │
    └───────────────────────────────────┘
                    │
                    ▼
    ┌───────────────────────────────────┐
    │    ★ PROPOSED DSL THESIS ★        │
    │ Combines: action-selector +       │
    │ structured output + trusted       │
    │ binding + typed result parsing    │
    └───────────────────────────────────┘
```

---

## Research Gaps & Potential Tracks

### Gap 1: No Existing DSL Purpose-Built for Secure Tool Execution

**What exists:** CaMeL uses full Python as its plan language. DRIFT uses JSON-schema checklists. NeMo Guardrails uses Colang for dialogue flows. LMQL constrains generation, not execution.

**The gap:** Nobody has designed a *minimal, typed, security-focused* DSL specifically for constraining tool-calling agent execution. Python is too expressive for a security layer (arbitrary code execution risk). JSON-schema is too loose (no formal semantics). Colang targets conversation, not security.

**Thesis track:** Design a DSL with a small, formally specified grammar. Actions are typed. Arguments are resolved from trusted stores. The DSL is deliberately *not* Turing-complete — you can enumerate all possible execution paths.

**Why it matters:** A non-Turing-complete DSL with formal semantics can provide *provable* guarantees that CaMeL's Python-based approach cannot.

---

### Gap 2: Typed Tool-Result Parsing Is Not Integrated with Execution Constraints

**What exists:** Yu et al. (2026) propose tool result parsing as a standalone defense. CaMeL/DRIFT handle control flow but feed raw tool outputs back.

**The gap:** Parsing and execution constraints are studied separately. No system combines a typed action language with typed tool-result schemas in a single coherent framework.

**Thesis track:** Each DSL action declares its return type schema. When a tool returns data, the runtime automatically parses and validates against the declared schema. Only typed, validated data flows into subsequent actions. This unifies the defense at both the input (argument binding) and output (result parsing) boundaries.

---

### Gap 3: Dynamic vs. Static Policy Is a False Dichotomy

**What exists:** CaMeL = static policies (safe but inflexible). DRIFT = dynamic policies (flexible but the validator becomes an attack surface).

**The gap:** Neither approach explores a *graduated* model where the DSL type system handles static invariants (argument types, capability constraints) while a lightweight runtime validator handles dynamic conditions (permission escalation, session context).

**Thesis track:** Layer the defense — the DSL provides compile-time (static) guarantees about what actions are expressible, while a runtime validator handles dynamic context. Static layer catches structural attacks; dynamic layer catches semantic attacks. This gives provable guarantees for the structural layer without sacrificing flexibility.

---

### Gap 4: Argument-Level Attack Taxonomy Is Underdeveloped

**What exists:** Benchmarks categorize attacks by goal (data exfiltration, direct harm) or method (IPI, DPI, memory poisoning). ASB is the most comprehensive.

**The gap:** No benchmark specifically categorizes and measures *argument-level* attacks: same tool, wrong recipient; same tool, wrong file ID; same tool, wrong URL. These are the attacks the DSL is most suited to prevent, but there's no systematic evaluation of how prevalent they are or which are hardest to defend.

**Thesis track:** Build an argument-level attack taxonomy and evaluation set within AgentDojo. Categorize by argument type (recipient, file ID, URL, date, account) and attack vector (direct injection, tool-result injection, cross-action contamination). This would be a contribution independent of the DSL itself.

---

### Gap 5: Agent-to-Agent Communication + DSL

**What exists:** Firewalls paper (Abdelnabi et al. 2026) proposes structured protocols for inter-agent communication. CaMeL/DRIFT focus on single-agent tool execution.

**The gap:** When agents delegate to other agents, the DSL could serve as both the internal execution constraint *and* the inter-agent communication protocol. No work unifies these.

**Thesis track (stretch goal):** Extend the DSL so that agent-to-agent delegation is expressed as DSL actions with typed parameters, subject to the same capability constraints. This would connect the "firewalls" line of work with the "secure execution" line.

---

### Gap 6: Cost of Security — Quantifying the Utility-Security Tradeoff

**What exists:** CaMeL reports 77% vs 84% utility. DRIFT claims better utility. ASB proposes NRP metric. But comparisons are inconsistent.

**The gap:** No apples-to-apples comparison of DSL enforcement, CaMeL capabilities, DRIFT dynamic rules, and tool-result parsing — all on the same benchmark, same models, same tasks.

**Thesis track:** Run all defenses (including the proposed DSL) on AgentDojo with the same LLM backbone. Report utility, ASR, argument error rate, and runtime overhead. This head-to-head comparison would be valuable to the community regardless of which defense "wins."

---

## Open Questions for Advisor Discussion

1. **Scope of the DSL domain:** The proposal says "email, calendar, cloud-document workflows." Should we also include messaging (Slack-style) and file sharing? How many actions is "small enough" for the DSL while still being interesting?

2. **Formal verification angle:** Should the thesis include formal proofs about the DSL (e.g., "no well-typed DSL program can send a file to an unauthorized recipient")? This would strengthen the contribution but add significant work.

3. **LLM backbone choice:** CaMeL uses Google models, DRIFT uses GPT-4o-mini. What should we use? Open-source (Llama) for reproducibility, or closed (GPT-4o) for best performance?

4. **Relationship to CaMeL:** The DSL thesis is closely related to CaMeL. Should we frame it as an extension/improvement of CaMeL, or as an independent alternative? The "typed DSL instead of Python" argument is clean, but we need to be clear about what's novel.

5. **Tool-result parsing integration:** Should typed parsing be a core part of the DSL (every action must declare a return schema), or an optional module? Making it mandatory is cleaner but may reduce utility on tasks with free-form text outputs.

6. **Dynamic policy component:** DRIFT shows static-only policies hurt utility. Should the DSL include a dynamic validation layer, or should we explicitly scope the thesis to static guarantees and leave dynamic for future work?

7. **Evaluation scope:** AgentDojo only? AgentDojo + InjecAgent subset? AgentDojo + custom argument-level attack suite?

8. **Timeline:** How much of this is achievable in one honors thesis? Minimum viable: DSL design + implementation + AgentDojo evaluation. Stretch: + formal verification + argument-level taxonomy + comparison against CaMeL/DRIFT.

---

## Reading Priority for Next Steps

| Priority | Paper | Why |
|----------|-------|-----|
| 1 | CaMeL (2503.18813) | Most closely related work — need to understand every detail |
| 2 | DRIFT (2506.12104) | Main competitor, addresses CaMeL's limitations |
| 3 | Tool Result Parsing (2601.04795) | Directly feeds into DSL mechanism #2 |
| 4 | Design Patterns (2506.08837) | Provides the conceptual framework for positioning |
| 5 | AgentDojo (2406.13352) | Evaluation platform — need to understand the API |
| 6 | Firewalls (2502.01822) | Related structured-protocol approach |
| 7 | NeMo Guardrails (2310.10501) | Prior art for DSL-for-LLM |
| 8 | LMQL (3591300) | Prior art for programming-language-for-LLM |
| 9 | ASB (2410.02644) | Broader benchmark context |
| 10 | InjecAgent (2403.02691) | Secondary benchmark |
