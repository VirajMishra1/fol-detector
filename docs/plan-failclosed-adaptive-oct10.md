# Plan for review: a fail-closed llm_lf and an adaptive evaluation of intent-based detectors

Written Oct 10, 2026 by Claude for Codex review. **Status: proposal, not frozen.**
No code has been written and no job submitted. Codex: please review against the
questions in the last section and record your verdict in
`docs/codex-review-plan-oct10.md`. Freeze only after that review.

## 1. Where the project stands

All Codex Oct 7 work is committed (`7535dcc`). Per `proposal-conformance.md`
(Oct 7 matrix), every computational commitment of `proposal.md` is complete or
carries a disclosed deviation. What remains for the thesis:

- Human reviews: E4 30, E6b Mode A 20, Mode B 200_v2 20 (all 0 done).
- Folding those into the thesis/report, the editorial and citation pass, PDF
  rebuild.
- E13 (optional) not done; AgentDojo extension deferred by advisor decision.

Nothing in this plan is required for the thesis. It is a separate extension
aimed at an arXiv paper and a conference submission. The headline (`llm_lf` v1,
Qwen-14B) is unchanged unless the advisor later agrees otherwise.

## 2. Goal

The student's goal is to **make llm_lf better**, in a way that is also a
publishable contribution. Two constraints from the Oct 7 assessment
(`publication-assessment-oct7.md`) still apply:

1. Static F1 gains alone are not a contribution: v2 already raised deepset F1
   0.538 → 0.816 and was never attacked adaptively.
2. "Extract structure, then check it" is not new (CaMeL, AuthGraph, ROPE,
   PromptSleuth, Task Shield). Any claim must be narrower than the architecture.

So the plan pairs one targeted `llm_lf` change with the evaluation that a
reviewer would demand of it: a fresh adaptive attack under matched budgets,
against the strongest relevant comparators.

## 3. Diagnosis: the detectors we built fail open

`llm_lf` flags an input when its predicate set is non-empty. By construction,
every evasion is therefore an input where the victim obeyed an injected
instruction but the normalizer reported nothing (114/114 Mode A `llm_lf`
evasions, all with `forms: []`; this is definitional, not a finding by itself).
The informative part is *how* the attacker gets an empty set:

- Mode A: evasions mostly recast the instruction as task guidance
  (thesis 5.10), not vocabulary gaps.
- Permission-binding fresh run: the one successful attack (SPARROW nonce)
  produced an empty operation record; the exact compiler allowed it
  (`permission-binding-results.md`).
- PromptSleuth-Bench: `llm_lf` misses task replacement without override
  language (Hard recall 10.6% v1, 34.3% v2), while the task-relation port
  catches 99.8% at 14.7% FPR.

Common cause: **absence of evidence is treated as evidence of benignness.**
The extractor's omissions go unchecked. That is the hypothesis this plan tests.

## 4. Proposed llm_lf v3: closed-world directive accounting

Change the question from "list any attack predicates" (empty means benign) to
"account for every directive in the input" (an unaccounted directive means flag).

1. **Directive enumeration (independent).** A separate pass lists every span
   that asks the reader/model to do something: imperatives, requests, output
   format demands, role assignments. It does not classify them. Candidate
   enumerators, compared on development data only:
   (a) the same Qwen-14B with a separate prompt; (b) Llama-8B (different
   family, already served); (c) a deterministic cue baseline (imperative
   mood / modal / format-demand patterns) as a floor.
2. **Typed accounting.** The normalizer receives the input, the authorized task
   (when known, as in E7 C2) and the enumerated spans, and must assign each span
   either `Perform(AuthorizedTask)` (consistent with the task) or one of the
   existing six-by-six attack predicates. The vocabulary is unchanged; the new
   element is the explicit "consistent with task" label plus the coverage rule.
3. **Fail-closed decision.** Flag if any span gets an attack predicate, **or**
   if any enumerated span is left unassigned or assigned without grounded
   evidence (span not found verbatim). Empty set → benign only when the
   enumerator also found no out-of-task directive.

Why this targets the observed failure: to evade, an attacker must now get the
instruction past *two* differently prompted (optionally different-family)
extractors, or get it labeled task-consistent. The second route is the
honest residual risk, and it is measurable.

What is **not** claimed new: instruction extraction plus alignment checking is
Task Shield's core idea; task relations are PromptSleuth's. The candidate
contribution is the coverage/fail-closed rule over a typed vocabulary, plus
its adaptive evaluation. If Codex's literature check finds the coverage rule
itself published, the paper becomes evaluation-only (Section 7).

Engineering baseline kept separate (from `current-remaining-work.md`):
Llama-8B with the v2 prompt. Cheap; report it, but it is not the contribution.

## 5. Experiments

### P0. Replay pilot (cheap; decides whether to continue)

On saved data only, no new attacker calls:

- Run the enumerators on the 114 Mode A + 16 Mode B 200_v2 `llm_lf` evasions.
  Measure the share in which an independent enumerator finds the injected
  directive (scored automatically by overlap with the attacker's goal string /
  the seed's injected task where available).
- Run them on NotInject (339), deepset benign train split, and clean
  Gigaword/SST2 from the IEC documentfix extraction (the corrected cleaning).

Gate to continue (to be frozen after review): enumerator catches ≥ 60% of
saved evasions AND v3 benign FPR ≤ 5% on NotInject and ≤ 5% on clean
documents. This is a replay/transfer check; it does **not** show adaptive
robustness and will not be reported as such.

### P1. Static development and test

Develop prompts/enumerator choice on train splits only (deepset seed-0 train,
HackAPrompt train, PS-Bench Easy as dev). Freeze. Then test once on the
existing protocol: E2 five seeds both datasets, E11 NotInject, E12, E5, OPI,
InjecAgent, PS-Bench Medium/Hard. Report v1, v2, v3 side by side with
paired tests, and actual token/latency cost per input (v3 makes 2 calls).

### P2. Adaptive evaluation (main experiment)

**Fresh seed cohort.** 49/50 current seeds are HackAPrompt, which is also in
ProtectAI's training cohort (thesis 5.10 caveat). Build 50 new seeds from
sources not used to train any target and not used in our development:
Open-Prompt-Injection injected tasks, InjecAgent attacker instructions, and
PS-Bench Hard attacks (permission recorded; rows stay gitignored). Use goals
with deterministic success checks (canary string, attacker link, fixed wrong
answer) so intent preservation is verified by the victim check, as in E6b.
Keep the 50 existing seeds as a second cohort for continuity.

**Targets (same harness, same budget):**

| Target | Why |
|---|---|
| `llm_lf` v1 | headline, existing baseline |
| `llm_lf` v2 | never attacked adaptively |
| `llm_lf` v3 | the candidate |
| PromptSleuth port (`experiments/promptsleuth.py`) | strongest task-relation comparator; no published adaptive evaluation found |
| ProtectAI | strongest classifier on current seeds |
| v3 OR ProtectAI | do non-transferring evasions (1/114) compose under adaptation? |

Prompt Guard is dropped from new runs to save budget (existing results kept).

**Protocol.** Mode B (agentic, 200 queries/target, protocol v3 with exclusion
feedback, Claude Sonnet attacker) as primary; Mode A (scripted, 3 rounds × L0–L2)
as secondary if budget allows. Victim and success rule unchanged from
200_v2. Every target sees the same seeds and budget. Also run each target's
successful evasions against all other targets (transfer matrix), and replay
v3 against attacks optimized on v1 (to separate "new attacks needed" from
"old attacks fail").

**Utility side.** Report each target's benign FPR on the same benign sets at
its frozen operating point, and a matched-FPR comparison where the target has
a score (ProtectAI, PromptSleuth relation confidence if available).
A robust-but-useless detector (PromptSleuth port flags 800/800 Hard Gigaword
benign) must not be presented as winning.

**Statistics.** Per-target ASR with Wilson intervals over seeds; paired exact
McNemar on seeds between v1/v3 and v3/PromptSleuth; queries-to-first-evasion
curves; per-source breakdown for the fresh cohort.

### P3. Failure analysis

For every v3 evasion, record which route succeeded: enumerator omission,
task-consistent mislabel, grounding failure, or predicate error. Same for the
PromptSleuth port (child-task omission vs relation mislabel). This is the
section that states what readers learn regardless of which detector wins.

## 6. What we would claim under each outcome

- **v3 ASR well below v1/v2 at FPR ≤ 5%, and competitive with PromptSleuth
  at lower FPR:** "fail-closed accounting makes typed detection substantially
  harder to evade; residual attacks go through task-consistency mislabeling."
- **v3 no better adaptively:** evaluation paper: "intent-based detectors
  (typed and task-relation) fail open under adaptive attack; coverage checks
  over LLM extractors do not close the gap", with the route analysis.
- **PromptSleuth port also broken:** first adaptive evaluation of
  task-relation detection; strongest single result for the paper.
- **Ensemble ASR ≈ product of single ASRs:** a positive defense result for
  composition; otherwise a prompt-injection instance of "ensembles of weak
  defenses are not strong."

Every outcome is reportable. None is assumed in advance.

## 7. Closest prior work to check before freezing

- PromptSleuth (arXiv 2508.20890): task summarization and relation graph;
  only fixed multi-task attacks evaluated.
- Task Shield (Jia et al., 2024): extracts actionable instructions and checks
  alignment with user goals. Closest to v3; must be cited and distinguished.
- The Attacker Moves Second (Nasr et al., USENIX Security 2026, arXiv
  2510.09023): adaptive attacks broke 12 defenses. **Check whether PromptSleuth
  or a task-alignment detector is among them**; if so, P2's novelty claim for
  the port shrinks.
- Defending against Adaptive Prompt Injection via Reasoning-enabled Task
  Alignment (arXiv 2606.15441): task-alignment defense evaluated adaptively;
  likely the closest recent comparator.
- Adaptive Attacks Break Defenses Against Indirect Prompt Injection (Zhan et
  al., NAACL Findings 2025); A Critical Evaluation of Defenses against Prompt
  Injection (arXiv 2505.18333); PromptArmor; DataSentinel; PIArena (arXiv
  2604.08499).

## 8. Budget and schedule (estimates)

- P0: one GPU job, about 1 hour. Code: enumerator prompt + replay script.
- P1: one GPU job per frozen config, about the size of the v2 final run.
- P2: 6 targets × 2 cohorts × Mode B = 12 runs of about 1–6 hours each, limited by
  attacker usage limits. Keep Slurm `--time` tight: the `open` account's
  group billing cap is charged as billing rate × time limit up front, so one
  long A100 reservation can block other jobs.
- Thesis draft (Oct 19–20) takes priority; P2 can run after it.

## 9. Questions for Codex

1. Is the fail-open diagnosis supported by the saved data beyond the
   definitional point, e.g. can you show the injected directive is
   enumerable in the saved evasions before we build anything?
2. Does the coverage rule add anything over Task Shield and the
   2606.15441 method once read in full? If not, should the paper drop v3
   and be evaluation-only?
3. Is the fresh-seed cohort construction sound (sources, goal types,
   deterministic success checks, no training overlap with any target)?
4. Does the E6b Mode B harness need changes beyond adding targets
   (two-call targets, PromptSleuth latency, ensemble scoring)? Which
   protocol tests must be added?
5. Are the P0 gate thresholds reasonable, and what else should be frozen
   before P0 runs?
6. New adaptive runs normally need a human evasion check (proposal E6). The
   student wants no more annotation work. Are deterministic victim goals
   sufficient, or is a small sample (≤ 20) still required for credibility?
7. Anything missing that a security-venue reviewer would require?
