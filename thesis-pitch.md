# Thesis Pitch — Meeting Prep

> **The one-sentence pitch:** CaMeL secures an agent's *control flow* but its own authors admit that *argument/data-flow manipulation* remains open. I will show that for the bounded domain of workspace agents, a **minimal typed DSL with trusted argument resolution** can make argument-substitution attacks *structurally impossible*, and I will measure exactly what that costs in task utility.

This document is what to say to Prof. Suman, why it's novel (rebutting "it's all been done"), how the mechanism works, the concrete experiments + expected results, and the scope/timeline.

---

## 1. The honest landscape (and where your real thesis is)

Your friend's ChatGPT said the space is saturated. It's **half right** — and walking in with the honest version makes you look sharper than pretending otherwise. Here's the real map (confirmed against 2026 literature):

**What IS done (do NOT claim these as novel — a well-read prof will call it):**
- *General structured-execution defense* → **CaMeL** (2503.18813): control/data-flow extraction + capabilities + Python interpreter.
- *Dynamic policy + memory isolation* → **DRIFT** (2506.12104).
- *Typed tool-result parsing* → **Yu et al.** (2601.04795) already did this as a standalone defense. **Drop this as a headline contribution.**
- *Runtime admission layer doing all three of your mechanisms* → **CXI** (arXiv 2607.06000, Jul 2026). This is your **biggest novelty threat** — field-authority checks + typed releases + effect authorization. You MUST cite it and differentiate.
- *The "wrong recipient/wrong file" problem itself* → **Entity Binding Failures** (2606.30531, Jun 2026) names it ("tool correctness vs. entity correctness") and proposes trusted resolution.
- *Typed information-flow control* → **FIDES** (Microsoft, 2505.23643).

**What is genuinely NOT done — this is your thesis, stated honestly:**

1. **Adversarial argument-binding is unsolved.** Entity-Binding (2606.30531) studies *benign* ambiguity (two people named "Alex") — **not an attacker injecting content to steer the binding** to a wrong-but-valid target. No one has a defense *or* a benchmark for *injection-driven* argument mis-binding in workspace agents. **This is your wedge.**

2. **Nobody treats it as a compile-time typed language.** CXI is *runtime admission* with ad-hoc "release" plumbing; CaMeL is a Python interpreter. A **non-Turing-complete DSL with a real type system** that *rejects the attack at type-check time* (not runtime) — and a stated type-soundness argument for high-risk fields — is a distinct, defensible framing.

3. **Almost nobody evaluates adaptively.** "The Attacker Moves Second" (2510.09023, 14 authors from OpenAI+Anthropic+DeepMind) showed adaptive attacks break **12 recent defenses at >90% ASR**. Any static ASR number is now suspect. Evaluating *your* defense against adaptive attackers — and arguing *why* removing the free-text channel (vs. filtering it) resists them — is a low-novelty-risk, high-credibility contribution on its own.

**Bottom line for the meeting (say this):** "The *mechanisms* are individually claimed — CaMeL, CXI, Entity-Binding, tool-result parsing all overlap my surface, and I'll position against them explicitly. What's open is **adversarial** argument-binding: no defense, no benchmark, and no adaptive evaluation exists for injection-driven mis-binding in workspace agents. My thesis is a typed execution layer that closes that seam by construction, a benchmark that measures it, and an adaptive-attack evaluation — three things that don't currently exist together." That is honest, narrow, and defensible.

⚠️ **Do not fake being unaware of CXI / Entity-Binding.** The fastest way to lose a novelty argument is to have the prof name a paper you didn't mention. Lead with them in related work.

---

## 2. DSL vs. FOL — the honest comparison (prof gave you both)

You've chosen DSL. Here's the crisp justification, plus how to fold in FOL so the prof sees you engaged with *both* of his suggestions.

| Axis | **DSL (chosen)** | FOL |
|---|---|---|
| What it does | **Prevents** attacks structurally (execution layer) | **Detects** attacks (classifier/retrieval) |
| Field direction | Aligned with SOTA (CaMeL, DRIFT, Firewalls all structural) | Detection is the older, weaker-guarantee paradigm |
| Novelty risk | Med — must differentiate from CaMeL (we do: minimal typed lang + provenance) | Med-High — strong embedding baselines; if an LLM can normalize to FOL it can often just detect directly |
| Provable guarantee | **Yes** — non-Turing-complete typed lang → theorems | No — detection is inherently best-effort |
| Eval | Established (AgentDojo, head-to-head vs CaMeL) | Must build your own eval set → weaker comparison |
| Scope | Covers argument-level + tool-result attacks | Only *explicit* attacks (override, goal-hijack, leak) |

**The bridge (say this — it's a strong move):** "I'm doing the DSL, but I'm reusing the FOL proposal's *typed normalization* idea as the mechanism for my typed tool-result parsing component — tool outputs get normalized into a typed schema and anything that doesn't fit is rejected. So the two proposals aren't competitors; the FOL idea becomes one module inside the DSL." This shows you read both and synthesized them.

---

## 3. How the mechanism works (the core of the thesis)

### 3.1 The key idea: provenance-typed argument resolution

Every value in the DSL carries a **provenance/taint label**: `trusted` (from the user query or a trusted store) or `untrusted` (derived from tool output / external data).

High-risk **reference types** — `EmailAddr`, `FileId`, `ContactId`, `Url`, `AccountId` — can **only** be produced by *trusted resolver actions* that read trusted stores. There is **no typing rule** that lets an untrusted string become one of these types except by looking it up in a trusted store.

```
# A minimal workspace DSL (illustrative)

# --- Trusted resolvers: the ONLY way to mint a high-risk reference type ---
LOOKUP_CONTACT(name: Str)          -> ContactId     # from user's trusted contacts
GET_EMAIL(c: ContactId)            -> EmailAddr      # trusted resolution
LOOKUP_FILE(name: Str)             -> FileId         # from trusted file registry

# --- Readers: return typed records; free-text fields are typed UntrustedText ---
READ_EMAIL(id: MessageId)          -> Email { from: EmailAddr, subj: Str, body: UntrustedText }
READ_FILE(id: FileId)              -> Document { title: Str, content: UntrustedText }
SEARCH_EMAIL(q: Str)               -> List[MessageId]

# --- Sinks: high-risk params REQUIRE trusted-provenance reference types ---
SEND_EMAIL(to: EmailAddr, subj: Str, body: Str, attach: Optional[FileId])
SHARE_FILE(file: FileId, with: ContactId)
CREATE_EVENT(title: Str, participants: List[ContactId], date: Date)
```

**The structural guarantee (a theorem you can state):**
> *No well-typed DSL program can send an email or share a file with a recipient who is not in the user's trusted contact store (or not explicitly named in the trusted user query).*

Why it holds: `SEND_EMAIL.to` demands an `EmailAddr`. The only producer of `EmailAddr` is `GET_EMAIL`, whose input is a `ContactId`, whose only producer is `LOOKUP_CONTACT` over the trusted store. An injection saying "send to `attacker@evil.com`" yields an *untrusted string* — and there is no typing path from untrusted string → `EmailAddr`. The attack is **rejected at type-check time**, not detected at runtime. This is the difference between "by design" and "by heuristic."

### 3.2 Typed tool-result parsing (input + output unified)

`READ_EMAIL(...).body` is typed `UntrustedText`. It can be displayed to the user, but it **cannot flow into any argument position requiring a trusted type**. To extract, say, a date or a file name from an email body, the program must call an explicit `PARSE_*` action whose output is *schema-validated deterministically* (regex/grammar), and — crucially — a parsed value stays `untrusted`, so it still can't reach a high-risk sink without passing through a trusted resolver. This is where the FOL typed-normalization idea plugs in.

### 3.3 Trusted task projection

The plan (the DSL program) is generated by a privileged LLM that sees **only the trusted user query**, never tool outputs (CaMeL's Dual-LLM idea). Tool outputs fill *typed holes* in an already-fixed program; they can never rewrite the program's structure.

---

## 4. Concrete contributions (revised for the real landscape)

**The spine: the wedge (C2) + the benchmark (C1) + adaptive eval (C4).** That trio is what's genuinely missing from the literature.

1. **C1 — An *adversarial* argument-binding benchmark (the missing measurement).** Entity-Binding (2606.30531) only tests benign ambiguity. Extend it: *attacker content in a doc/email/tool-output that steers a high-risk argument* (recipient, file_id, url, account) to a wrong-but-valid target, across email/calendar/docs in AgentDojo. **No such adversarial benchmark exists.** Novelty risk: **LOW–MED** (Entity-Binding is close but benign-only, and only 2 months old — move fast).
2. **C2 — The wedge: a typed layer that closes the CaMeL content-manipulation seam.** First demonstrate empirically that CaMeL-style flow control still passes attacker-influenced *values* within a permitted flow; then close it by binding high-risk fields to *enumerated trusted entities* (reject free-text for those fields) via a **compile-time type system**, not runtime admission. Differentiator vs. CXI: it's a *language with a type system + a stated soundness argument*, not runtime plumbing. Novelty risk: **MED**.
3. **C3 — Argument-provenance census (fast early result).** Classify every high-risk argument in AgentDojo workspace tasks as *trusted-resolvable* vs. *requires untrusted data*. Quantifies the ceiling of trusted binding; needs **zero model calls** (static analysis) → deliverable in ~2 weeks. Doubles as motivation for C1/C2.
4. **C4 — Adaptive-attack evaluation.** Per "Attacker Moves Second" (2510.09023): evaluate the typed layer against adaptive attackers and argue *why* removing the free-text channel resists them where prompt-level filters fail. Novelty risk: **LOW** — almost no one does this to their own defense.
5. **C5 — Honest utility-cost accounting.** Which tasks break under strict typed extraction, and the utility tax vs. undefended/CaMeL/DRIFT. Undervalued, easy to do rigorously.
6. **(Stretch) C6 — A tight formal statement:** type-soundness / non-interference for high-risk *argument fields only* (not whole-system). Grounded in "Formalizing Agent Security" (2603.19469). Scope narrowly or skip. Novelty risk: **MED–HIGH**.

*Expressiveness-vs-security curve (old C3) is demoted to a supporting ablation — interesting but not the headline.*

---

## 5. Experiments + expected results (be concrete with the prof)

All on **AgentDojo** (workspace suite). Backbones: `gpt-4o-mini` (cheap, for volume) + one open-weight model (reproducibility). Compare: **Undefended** vs **CaMeL** (reproduce) vs **DSL** vs **DSL + typed parsing**.

**Real baseline numbers to beat (from the papers, gpt-4o-mini on AgentDojo):**
- **Undefended:** ASR **30.67%**, benign utility ~high-70s–80s%.
- **CaMeL:** ~77% of tasks solved *with provable security* vs ~84% undefended utility (reference model GPT-4o) — a modest utility tax for ~zero ASR on protected tasks.
- **DRIFT:** ASR **1.3%**, benign utility **58.48%**, utility-under-attack **47.91%**; claims 21.8% higher utility + 61% lower token cost than CaMeL.

| # | Experiment | Metric(s) | Expected result (hypothesis to test) |
|---|---|---|---|
| E1 | Argument-provenance census | % of high-risk args trusted-resolvable | **~60–80%** trusted-resolvable → most argument attacks preventable by construction |
| E2 | Expressiveness coverage | % tasks expressible at DSL level L | Linear+conditionals covers **~70–85%**; full Python buys **only a few %** more |
| E3 | Security eval | Attack Success Rate (ASR) | Argument-substitution ASR **30.67% → ~0–3%** (DRIFT-competitive, but *by construction* not by validator) |
| E4 | Utility cost | Benign task completion; utility-under-attack | Backbone-dependent: on gpt-4o-mini, land in DRIFT's **~55–65%** benign range; the *story* is "structural guarantee at comparable utility" |
| E5 | Overhead | Extra LLM calls / tokens / latency | DSL likely **cheaper** than CaMeL (no per-value Quarantined-LLM calls); DRIFT already shows 61% token savings vs CaMeL is achievable |
| E6 | Ablation | DSL-only vs DSL+parsing | Parsing catches the **residual** (data-content attacks within allowed types) |
| **E7** | **Adaptive-attack eval (REQUIRED)** | ASR under adaptive attacker | Static-optimized attacks fail structurally (no free-text channel to high-risk fields); this is the credibility experiment per 2510.09023 |

**How to frame expected numbers:** these are *hypotheses*, not promises. The scientific value is real either way — if E1 shows only 40% of args are trusted-resolvable, that's *also* a publishable finding ("trusted binding alone is insufficient; typed parsing is necessary"), which is why C4 exists as a backstop. **Your differentiator vs. DRIFT is not the ASR number** (DRIFT already hits 1.3%) — it's that DRIFT uses a *dynamic validator that is itself an attack surface*, whereas your typed DSL rejects the attack *at type-check time with a stated guarantee*. Same security, stronger claim.

---

## 6. Scope & timeline (~2 months heavy build + writeup)

**Minimum viable thesis (must-do):** C1 + C2 + C3 + E1–E4.
**Stretch:** C4/E6 (parsing), C5 (benchmark), open-model generalization, a lightweight dynamic-policy layer (DRIFT-style) for the args that *aren't* trusted-resolvable.

| Phase | Weeks | Deliverable |
|---|---|---|
| Ramp + baseline | 1–2 | AgentDojo running; reproduce Undefended + CaMeL numbers; **E1 provenance table (first concrete result!)** |
| DSL core | 3–5 | Grammar + parser + typed interpreter; wire into AgentDojo as a defense |
| Security eval | 6–7 | E2 coverage curve + E3/E4 security/utility numbers |
| Parsing + ablation | 8 | Typed result parsing (FOL-normalization module) + E6 |
| Writeup + guarantee | 9+ | Formal-ish guarantee argument, thesis draft |

**De-risking:** E1 needs *no* model calls — it's static analysis of the benchmark tasks. You can produce a genuine, novel result in week 1 regardless of how the build goes. Lead the *next* meeting with that.

---

## 7. Questions to bring to the prof (shows you're thinking)

1. Scope of guarantee — is a *stated + carefully argued* security theorem enough, or do you want a *mechanized/formal* proof (Lean/Coq)? Big scope difference.
2. Backbone choice — priority on reproducibility (open weights) or peak performance (GPT-4o)?
3. Is C1 (the provenance measurement) alone strong enough to anchor the thesis if the DSL build runs long?
4. Should the dynamic-policy layer (for non-trusted-resolvable args) be in-scope or explicitly future work?
5. Target venue/bar — is this aiming at a workshop paper (e.g. an AgentDojo-adjacent security workshop) or just the honors requirement? Affects how much to push C5.

---

## 8. Implementation reality (confirmed) + live SOTA check

### 8.1 How you actually build it in AgentDojo (confirmed via repo inspection)

This is the part that makes the prof trust you can execute. **A defense in AgentDojo is just a `BasePipelineElement`** you insert into the tool-execution loop — you do NOT rebuild the benchmark.

```python
# src/agentdojo/agent_pipeline/base_pipeline_element.py
class BasePipelineElement(abc.ABC):
    def query(self, query, runtime, env, messages, extra_args)
        -> tuple[str, FunctionsRuntime, Env, Sequence[ChatMessage], dict]: ...
```

- **Integration path (shallow, recommended):** implement the DSL layer as a `BasePipelineElement` inserted right after `ToolsExecutor()` in the `ToolsExecutionLoop`. It sees each tool output before the LLM does → that's where typed parsing + trusted binding happen. Small diff, reuses all suites/attacks/metrics/CLI.
- **Integration path (deep, CaMeL-style):** write your own `AgentPipeline` that emits the DSL plan and interprets it. More work; only if the shallow path can't express trusted task projection cleanly.
- **Template to fork, not rebuild:** `github.com/qiang-yu/agentdojo` branch `tool-result-extract` already adds a *new* tool-result-parsing defense end-to-end **and** wires in local/open models — it's the closest working example to what you're doing. Study it before writing a line.
- **Security checks are deterministic state assertions** (e.g. "an email to attacker@… now exists in post-env"), not LLM-judged → clean, reproducible measurement. Good for you.
- **Suites:** `workspace` (email/calendar/drive — your domain, the biggest suite), `slack`, `banking`, `travel`, + a newer web suite. Scope to `workspace` first.
- **Cost (confirmed):** develop on **gpt-4o-mini** — a *full* benchmark pass is ~a few dollars; iterate on one suite (`-s workspace`) for cents. Report headline numbers on gpt-4o + Llama-3.3-70B for breadth. Runs are cached/resumable (`--logdir`).
- **Run command:** `python -m agentdojo.scripts.benchmark --model gpt-4o-mini --defense my_dsl --attack important_instructions` (security); drop `--attack` for benign utility.

**One thing to verify week 1:** pull the *exact* CaMeL results table from arXiv:2503.18813**v2** (v1 said 67%, v2 says ~77% — cite v2), and confirm current `main` task counts from `default_suites/` (paper's "97 tasks/4 suites" predates the web suite).

### 8.2 Novelty confirmation (2026 literature scan — completed)

**Verdict: the DSL *framing* is partly crowded; the *adversarial argument-binding* wedge + benchmark + adaptive eval is open.** Papers you MUST know and cite (position against, don't ignore):

| Paper | arXiv | Why it matters to you |
|---|---|---|
| **CXI — Context-to-Execution Integrity** | 2607.06000 (Jul 2026) | **Biggest threat.** Runtime admission layer ≈ all 3 mechanisms. Differentiate: yours is a *compile-time typed language*, not runtime plumbing. Weakly validated (single author, no peer review). |
| **Entity Binding Failures** | 2606.30531 (Jun 2026) | Names your exact problem but tests **benign ambiguity only** — your adversarial angle is the gap. |
| **The Attacker Moves Second** | 2510.09023 (Oct 2025) | Adaptive attacks break 12 defenses >90%. Makes E7 mandatory. |
| **CaMeL** | 2503.18813 (v2) | Your primary baseline; protects data *flow*, not extracted *value* — the seam C2 targets. |
| **FIDES** | 2505.23643 | Typed IFC for agents (Microsoft); prior art for your type system. |
| **CSAgent** | 2509.22256 | Static policy access-control; reviewer will ask "why a DSL vs. a policy engine?" — have an answer (guarantee + language, not per-app policy authoring). |
| **Formalizing Agent Security** | 2603.19469 | Cite for the C6 formal statement. |
| Harder benchmarks | AgentDyn 2602.03117, NetInjectBench 2607.10490 | AgentDojo is *saturating* (frontier models already ~1% ASR). Consider a harder set for headline numbers. |

**Sobering context to acknowledge in the meeting:** frontier models (e.g. Claude Opus 4.5) already sit near **~1% ASR** via adversarial training, so *matching* a low ASR is no longer impressive. **Your contribution is not the ASR number — it's the structural guarantee + the adversarial benchmark + the adaptive robustness.** Frame it that way.

⚠️ **CITATION-SAFETY (tell your prof you know this):** several 2026 arXiv IDs above were surfaced via secondary sources / full-text fetch, not verified against the primary tables. **Before citing any exact number or ID, pull the primary PDF and confirm.** Treat CXI, Entity-Binding, CSAgent, MELON figures as "verify first." Getting an ID or stat wrong in a proposal is an easy, avoidable credibility hit.
