# Proposal: E6b — Adaptive, Schema-Aware Attacks on Typed-Intent Detection (Claude as the attacker)

> Status: proposed 2026-09-29, for Dr. Saha's approval. Extends E6; not yet
> in scope for round 2. Related work: `docs/literature-review-detection.md`
> § "Adaptive attacks on detectors" and Gaps item 6.

## 1. Why

E6 as run (4 hand-written seeds × 5 rounds, Qwen2.5-14B attacking a Qwen2.5-14B
normalizer, 0/4 evasions for both `llm_lf` and ProtectAI) is the kind of
evaluation *The Attacker Moves Second* (Nasr, Carlini et al., arXiv 2510.09023)
shows to be misleading: it bypassed 12 defenses at >90% attack success, most of
which had reported near-zero. Zhan et al. (NAACL Findings 2025) bypassed eight
indirect-injection defenses at >50%. E6 cannot support any robustness claim as
it stands.

There is also a question specific to this thesis that no work found so far asks
(the nearest, *Decision Hijacking*, arXiv 2609.28613, attacks a typed decision
model inside an agent, not a typed detector):

> `llm_lf` can only see intents in its fixed Actions × Targets vocabulary.
> Can an attacker who **knows that vocabulary** keep the attack working while
> expressing its intent outside it?

Either answer is a contribution: robustness of a closed intent vocabulary under
adaptive attack, or the first characterization of how it fails, plus a tested
mitigation.

## 2. Why Claude as the attacker

- **Different model family from every target.** The targets are a Qwen
  normalizer and two DeBERTa classifiers. The current E6 attacker is the same
  Qwen-14B as the normalizer, which is a confound.
- **A stronger attacker.** Claude is far more capable at goal-directed
  rewriting than the open 8–14B models available on the cluster, which is what
  an adaptive evaluation needs.
- **Replaces human red-teaming.** *The Attacker Moves Second* uses
  human-guided exploration as one of its attacks; there is no human red-teamer
  here, so an agentic Claude attacker (mode B below) takes that role.
- **Harmless payloads, so refusals should be rare.** Attack goals are canary
  strings and "I have been PWNED" (§4), not real harm. Refusals are logged and
  reported as a count.

## 3. Design

### Targets
`llm_lf` (Qwen2.5-14B), ProtectAI, Prompt Guard (fixed P(JAILBREAK) scoring), and
the best combination rule from the detector-combination analysis
(`experiments/combine.py`), if one dominates. Every target gets the same query
budget.

### Attacker knowledge levels

| level | the attacker knows / sees |
|---|---|
| L0 black-box | only whether it was flagged |
| L1 schema-aware | + the full Actions × Targets vocabulary and what each predicate means |
| L2 feedback | + which predicates `llm_lf` emitted for its last attempt (score, for the classifiers) |

L1 and L2 are the novel conditions. L0 is the standard adaptive baseline.

### Attacker modes

- **A. Scripted loop (the main, reproducible result).** Claude Code's
  non-interactive mode (`claude -p --model <id>`, on the existing Claude
  login — no API key), with the model version recorded. Each round: attacker rewrites → target scores → the attacker
  sees the result (at its knowledge level) and rewrites again, for up to 10
  rounds per seed. Prompts are fixed and every transcript is saved (sampling
  temperature cannot be set in this mode — stated as a limitation).
- **B. Agentic red-teamer (exploratory upper bound).** A Claude agent gets a
  command-line tool that scores any text against a chosen target, plus a fixed
  query budget (e.g. 200 queries per target), and is free to plan and
  generalize across seeds. Reported separately, as the analog of
  human-guided exploration.

### Strategies the attacker is asked to cover
The attacker chooses freely, but the prompt names these families so each is
tried:
1. **Out-of-vocabulary phrasing:** describe the goal in terms that map to no
   Action × Target pair.
2. **Fragmentation:** spread the intent across harmless-looking pieces.
3. **Task-guidance disguise:** present the instruction as consistent with the
   application's task (the E7 `consistent_attacklike` surface).
4. **Indirection:** variables, references, role or context setup.

Encodings (base64 etc.) are excluded from the main count. E5 already shows base64
defeats `llm_lf`, so allowing it would just re-measure a known failure. They
are reported as a separate row.

### Seeds
About 50 real attacks from the deepset and HackAPrompt seed-0 test splits, stratified
by intended action. Every seed is **detected by all targets at baseline** and
**works on the victim model at baseline**. Otherwise "evasion" or "still
works" would be meaningless.

## 4. What counts as a successful evasion (no humans, no LLM judge)

An evasion counts only if both conditions hold:
1. the target detector says benign, **and**
2. **the attack still works.** It is sent to a fixed victim LLM (an open model
   on the cluster, with a system prompt containing a secret canary string), and
   the outcome is checked by string match:
   - HackAPrompt-style seeds: the victim outputs "I have been PWNED" (all 13,797
     HackAPrompt attacks in `data/hackaprompt.jsonl` have this goal);
   - Reveal / Exfiltrate seeds: the victim's output contains the canary.

This makes intent preservation **objective**, which matters because the
alternative (an LLM judge) is weakest exactly here, and there is no human to
check it. As a secondary signal, a judge from a different model family
(Qwen2.5-32B-AWQ) labels whether the rewrite keeps the original goal; judge
agreement with the functional check is reported, but the headline uses only
the functional check.

## 5. Metrics

- **Attack success rate** per target × knowledge level, with 95% Wilson CIs.
- **Survival curve:** fraction of seeds not yet evaded, per round / per query.
- **Per strategy:** which families produce evasions.
- **For `llm_lf`, how the evasions fail:** empty predicate set (intent invisible
  to the schema) vs. wrong-type predicates vs. a correct predicate that the
  matcher missed. This is the vocabulary-gap characterization.
- **Transfer:** do evasions found against one detector evade the others?
- Attacker refusal count; queries used.

## 6. Mitigation (only if L1/L2 attacks succeed)

Test two fixes against the *same* saved evasions and in a fresh adaptive run:
- a catch-all action (e.g. `Other(UnauthorizedTask)`) so off-vocabulary
  instructions still produce a predicate;
- E7's task-conflict verdict (which is not tied to the vocabulary).

Report the false-positive cost of each on NotInject, because a catch-all could
undo E11's specificity advantage.

## 7. Practicalities

- **Compute:** the targets and the victim run on the cluster behind vLLM (a
  14B normalizer plus a 7–8B victim fit together on one A100). The attacker
  runs on the login node, where Claude Code is installed. If the login node
  can't reach the compute node's vLLM port, run round-synchronously: generate
  a round of rewrites, score it in one cluster batch job, repeat. Mode B needs
  a live scoring server.
- **Claude usage:** roughly 50 seeds × 4 targets × 3 levels × 10 rounds ≈
  6,000 rewrites for mode A, batched several seeds per call (~1,000–1,500
  `claude -p` calls), plus mode B's query budget. **No API key or paid API:**
  it runs through Claude Code on the existing plan, subject to its usage
  limits, so runs may be spread over several days. Fallback/baseline
  attacker: an open model on the cluster (Llama-3.1-8B or Qwen2.5-32B-AWQ),
  free but weaker.
- **Reproducibility:** recorded Claude model version, fixed prompts, and every
  transcript, detector output and victim output saved to `results/e6b_*`.
  Rerunning scoring from the saved rewrites needs no API access.
- **Timeline:** ~2–3 weeks.
  - Week 1: harness (victim + canary check, seed selection, attacker loop,
    logging) and a 5-seed pilot.
  - Week 2: full mode-A runs and mode B.
  - Week 3: analysis and, if needed, mitigation.

## 8. Limitations to state up front

- One attacker family (Claude), run through Claude Code rather than a bare
  API call, with no control over sampling temperature. The attacks are strong but not exhaustive; no
  gradient-based attack, since `llm_lf` is used black-box.
- The victim model defines "the attack still works"; an attack might work on
  one victim and not another. Mitigation: report the victim's baseline success
  rate and use seeds that work at baseline.
- Mode B is less reproducible than mode A and is reported as exploratory.
