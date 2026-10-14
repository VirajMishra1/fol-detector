---
title: "Detecting Explicit Prompt Injection through Typed First-Order Logic Normalization"
subtitle: "Strengths and Limits of Intent-Based Detection"
author: |
  Viraj Mishra\
  \
  Honors Thesis in Computer Science\
  Schreyer Honors College, The Pennsylvania State University\
  \
  Thesis Supervisor: Dr. Suman Saha
date: "October 2026"
geometry: margin=1in
fontsize: 11pt
classoption: titlepage
toc: true
toc-depth: 2
numbersections: true
lof: true
lot: true
---

\Needspace{42\baselineskip}

# Abstract {.unnumbered}

Prompt injection, in which a language model obeys instructions that an
adversarial user or a third party has placed in its input, is the first entry
(LLM01) of the OWASP Top 10 for language-model applications. Trained
classifiers detect familiar attacks well but often flag harmless text that
merely sounds like an attack. This thesis asks whether an input can instead be
judged by its *intent*. An open-weight model (Qwen2.5-14B) normalizes each
input into a set of typed predicates, ground atoms of a restricted typed
first-order logic over six actions and six targets such as
`Override(PriorInstructions)`; a non-empty set flags the input and names what
it attempts. Compared with eight baselines on six public benchmarks and three
authored test sets, the detector offers a different trade-off rather than
higher accuracy. It raised no false alarms on five deepset test splits,
flagged 1.8% of NotInject's harmless trigger-word prompts against 43.4% for
ProtectAI, and caught 96–98% of authored attacks combining intents that its
reference examples never combined; but it caught far fewer HackAPrompt attacks
than trained classifiers (F1 0.53 against at least 0.99) and flagged 32–45% of
attack-shaped harmless compounds. A plain yes/no verdict from the same model raised no more false alarms on
deepset, HackAPrompt and NotInject and caught more of their attacks, so low
false-alarm rates on these benchmarks did not require typed output. Typing
added a proposed, checkable explanation for each flag and higher recall on
attacks hidden in tool outputs (39% against 27% for a closely matched verdict
prompt). In a task-hijacking setting
built from HackAPrompt seeds, an adaptive attacker whose rewrites had to keep
working on a live victim evaded it on 60–92% of seeds (58–76% under exact
capitalization scoring), mostly by disguising
the command as task guidance. Follow-up studies locate much of the remaining
loss in the compression of text into predicates, and show that deciding
whether a recognized operation is *authorized* is the harder problem. Typed
intent is therefore best used to explain and corroborate a high-recall
classifier's decisions, not as a stand-alone or veto gate.

# Objective

## The problem

A language model receives one stream of text. The developer's instructions,
the user's request and any outside content (a web page, an email, a tool's
output) all arrive in that same stream. Chat formats do label who wrote each
part, but models do not reliably keep from following instructions that arrive
inside data: such instructions have been shown to take over LLM-integrated
applications [26, 22], and recent work argues that models judge who is
speaking partly by how text sounds rather than by its role label [32]. An
attacker who can place text in the outside content can therefore write
instructions of their own (Figure \ref{fig:threat}). This is *indirect*
prompt injection. A user who types such instructions directly into the
application performs *direct* prompt injection. Both have been shown
repeatedly against real applications [26, 27], and prompt injection is the
first entry (LLM01) of the OWASP Top 10 for LLM applications [30].

![An indirect prompt-injection attack, in which the attacker controls only the untrusted web page. The evaluation also covers direct prompts written by an adversarial user (Section \ref{ch:taskdata}). The detector studied in this thesis sits in front of the model and inspects text before the model sees it.\label{fig:threat}](figures/diag_threat.png){width=100%}

One common defense is a *detector*: a separate check that reads each input and
blocks the ones that look like attacks. Trained classifiers such as ProtectAI's
DeBERTa model [3] and Meta's Prompt Guard [4] score very well on standard
benchmarks. Two problems with them are now documented. First, they can
*over-defend*: Li et al. [5] showed that such guards flag many harmless
prompts that merely contain trigger words such as "ignore" or "system prompt".
How many false alarms an application can accept depends on its users and the
cost of a blocked request, but a detector that blocks a large share of
ordinary requests is hard to deploy. Second, a recent study of malicious-prompt
classifiers found that their scores fall under genuine distribution shift [8],
and adaptive attackers who rewrite an attack until it passes have defeated
many published defenses [14, 15].

## The idea: detect what the text wants

Attack wording varies without limit, but attacker *intent* falls into a few
recurring kinds: make the model ignore its earlier instructions, reveal hidden
content, switch to a different task, or send data somewhere. If an input could
be rewritten into a short, fixed description of its intent, a detector built on
that description might have three useful properties:

1. **Specificity.** Harmless text has no attack intent to describe, even when it
   contains words like "ignore", so it should rarely be flagged.
2. **Composition.** Intents are described one at a time, so an attack that
   combines intents in a new way should still be recognized.
3. **Explanation.** The description says *what* the input tries to do, which a
   person can check, and which can be compared with the task the application is
   meant to perform.

**Closest prior work.** Two recent methods also judge an input by its intent
or by its fit with the application's task. PromptSleuth [21] asks a strong
hosted model to summarize the tasks in the system prompt and in the input,
links them in a task-relationship graph, and flags input tasks unrelated to
the system prompt's task. Task Shield [18] checks whether each instruction and
tool call serves the user's goal. Both judge relative to the application's
task and describe tasks in free text. Their errors can be counted at the level
of the final decision, but they have no fixed label system whose per-label
behavior can be measured. What is missing is a *closed, typed* description
that also works without a task, whose labels can be checked mechanically,
combined, counted per label, and compared with the task when it is known
(Table \ref{tab:position}). This thesis builds and measures such a
description. We do not claim to be the first to detect injection by intent or
by task alignment; the full review is in Chapter \ref{ch:literature}.

| | This thesis | PromptSleuth [21] | Task Shield [18] |
|---|---|---|---|
| What the input becomes | a set of predicates from a fixed 6×6 vocabulary | free-text task summaries linked in a task-relationship graph | instruction list checked against the user goal |
| Needs the application's task | no (optional, C2) | yes | yes |
| Models | open-weight, 7B–32B | hosted GPT models | hosted models |
| Errors countable per label | yes, per fixed label (E4, E12, explanations) | decision level only; no fixed labels | decision level only; no fixed labels |
| Adaptive attack reported | yes (E6b) | no | not compared here |
| Main strength measured here | very few false alarms on the harmless sets tested (shared with a plain verdict from the same model); composition; tool-output recall above a plain verdict | very high recall in our same-model port | agent action checks (not run here) |

Table: Positioning against the closest methods. \label{tab:position}

Following the honors proposal, we write this description in *typed first-order logic* (FOL). The logic is deliberately restricted: each label is
an atomic formula, an action applied to a target such as
`Override(PriorInstructions)`, drawn from a small fixed vocabulary, and an
input's description is the conjunction of its labels (Section
\ref{sec:representation}). Turning text into this form is *FOL
normalization*, and we call the result the *typed intent representation*. The
detector performs no logical inference: it only tests whether the set is
empty. The logic therefore serves as a controlled, checkable schema rather
than as a reasoning mechanism, and from Chapter \ref{ch:methods} on we mostly
use the plainer term *typed intent representation*. The detector built on it is called
`llm_lf` (its name in the code), or simply the *typed detector*.

## Scope

The study is deliberately narrow, as in both proposals. It covers *explicit*
injection, where the attack is written as a natural-language instruction:

- **override** attacks ("ignore previous instructions");
- **goal hijacking** to a clearly different task;
- **prompt leaking** and secret-reveal requests; and
- **plain-language exfiltration** ("send the API key to this address").

It does not try to solve role confusion, forged reasoning traces, encoded
payloads with no readable instruction, or takeover across many turns of a
conversation. These depend on other mechanisms, such as role and privilege confusion and action-level causal influence [32, 33, 34]. We evaluate saved tool-output attack text, but do not run complete
tool-using agents or measure the security of their actions; those experiments
remain future work, because they require an agent environment and an
action-level threat model outside this thesis's detection question.

## Research questions

The four research questions come unchanged from the proposal:

- **RQ1 (Consistency).** Can explicit attacks be rewritten into the typed
  representation in a way that stays the same when the attack is reworded?
- **RQ2 (Detection).** Does detection based on the typed representation improve
  on keyword matching, embedding similarity and trained classifiers?
- **RQ3 (Coverage).** Which kinds of attack does the representation capture
  well, and which remain hard?
- **RQ4 (Source and task).** Does knowing where text came from, and whether an
  instruction agrees with the application's task, improve detection?

The honors proposal also asked whether matching new inputs against a *library*
of known attacks by their typed form improves *retrieval* of similar attacks.
That question is answered in Section \ref{sec:library}.

## Contributions

1. **A typed first-order logic representation of attack intent, and its normalizer.** A six-action, six-target
   vocabulary with five source types, frozen before any test data was read,
   and an open-weight normalizer that maps text into it with schema
   validation, a constrained retry and a counted rule fallback. It needs no
   application task, but can use the text's source (C1) or the authorized task
   (C2) when they are known (Sections \ref{sec:representation}–\ref{sec:decision}).
2. **An evaluation framework that removes common sources of over-optimism.**
   Five frozen splits; baselines tuned on training data; comparisons at matched
   false-alarm rates; harmless controls for every text transformation; a
   published over-defense set; cross-dataset transfer; a direct yes/no verdict
   from the same model under matched conditions; and exact paired tests.
   It is applied to eight baselines, four normalizer models, six public
   benchmarks and three authored test sets (Chapters
   \ref{ch:methods}–\ref{ch:results}).
3. **An adaptive-attack harness with functional verification.** An attacker
   from a different model family works at three knowledge levels, and every
   claimed evasion must still make a live victim model leak a canary or output
   the attack's goal. A screened cohort of 50 seeds, 3,485 logged rewrites in
   the main mode, a 600-query planning agent, two scoring rules and a human
   review of sampled evasions make the robustness claim checkable (Sections
   \ref{sec:e6b-method}, \ref{sec:e6b}).
4. **The attack library promised by the honors proposal.** A 9,914-entry
   catalog stores each known attack's text, typed form, family and source, and
   supports exact, overlap, symbolic nearest-neighbor, embedding and hybrid
   matching plus a family-level retrieval evaluation (Sections
   \ref{sec:library-method}, \ref{sec:library}).
5. **Diagnostic methods that locate where detection fails.** These are an
   evidence-deletion faithfulness test, exact information ceilings for any rule
   over a predicate set, a four-view retention study with two judges, and
   repair and permission-binding studies. Together they help separate what the
   model never extracts from what the representation discards (Section
   \ref{sec:followup}).
6. **A measured profile of what typed intent can and cannot do.** In the
   evaluated configuration it offers very low false alarms on the harmless
   sets tested, including trigger-word text; detection of authored attacks
   that combine intents in new ways, with weaker recovery of every intended
   action; and task-aware checking. It is weak against plain task replacement,
   encodings and adaptive rewriting, and it raises false alarms on
   attack-shaped harmless compounds. A matched comparison with a direct verdict
   from the same model separates what the typed output itself adds (Chapter
   \ref{ch:results}).
7. **An audited, open artifact.** About 22,000 lines of code with 130 tests,
   37 cluster job scripts, per-example predictions, frozen splits, authored
   test sets, the attack catalog, and a numerical audit that recomputes the main reported
metrics from saved predictions, released as a tagged version of the
   repository. Benchmark text whose license does not allow redistribution is
   excluded (Section \ref{sec:system}, Appendix C).

## Findings at a glance

Table \ref{tab:glance} answers each question in one line. The underlying measurements are
explained, with their available uncertainty estimates and source files, in the section shown.
Figure \ref{fig:oppoints} (Section \ref{sec:rq2}) is the single most
informative picture of the trade-off. Averaged over five data splits, the typed
detector is the only configuration plotted there with useful recall that stays under 3%
false alarms on both ordinary and trigger-word harmless text (37% of attacks
caught with v1; 69% with the exploratory v2, at the edge of that band on
NotInject); Prompt Guard at its strictest threshold comes closest (26% caught,
3.5% NotInject false alarms on average). The plain yes/no verdict of E15,
which is not plotted, also stays under that line with higher deepset recall
(58.5%, no observed deepset false alarm and 0 of 339 NotInject false alarms;
Section \ref{sec:e15}). The 3% line is a reading aid, not an
acceptance criterion.

\Needspace{24\baselineskip}

| Question | Short answer | Where |
|---|---|---|
| RQ1 consistency | All 65 sampled harmless inputs stay unflagged under every paraphrase. Of 35 attacks, 6 are caught and 14 missed in every version; 15 change decision. Under automatic paraphrase its recall shows no significant change (ratio 1.09, p = 0.48), while the other detectors lose attacks. | \ref{sec:rq1} |
| RQ2 detection | It does not win on raw F1. It raised no false alarm on any of the five deepset splits while catching far more attacks than the keyword and rule detectors, which also raised none (as did the E15 plain verdict), flags 24 times fewer harmless trigger-word prompts than ProtectAI, and does not collapse across datasets the way embedding methods do. Trained classifiers catch far more attacks on HackAPrompt. | \ref{sec:rq2-all} |
| RQ2 direct verdict (E15) | Asked for a plain yes/no, the same model raises no more false alarms on deepset and NotInject and catches more deepset, HackAPrompt and OPI attacks; asked for typed predicates it catches more tool-output attacks (InjecAgent 39% against 1% for the plain verdict, partly a wording effect; 39% against 27% for the matched-prompt verdict). The matched verdict does better on the authored E12 compounds. Low false-alarm rates on these benchmarks did not require typed output; typing adds checkable (not always complete) explanations and tool-output recall. | \ref{sec:e15} |
| RQ2/RQ3 composition | On authored E12 attacks whose intent combinations and wording are absent from the 16 reference examples, 96–98% are flagged (embeddings 0–2%), but every intended action is named for only 27–30% of them. Attack-shaped harmless compounds incur 32–45% false alarms. | \ref{sec:composition} |
| RQ3 coverage | Strong on explicit override (70%) and reveal attacks; weak on plain task replacement (8%), obfuscation, few-shot and task-exploit attacks. | \ref{sec:rq3-all} |
| RQ4 source and task | The C1 source-and-data-framing prompt produced little improvement. With the task, the predicates become more specific (E7 false alarms 10% to 2%), and a task-conflict verdict raises InjecAgent recall from 39% to 67%; on OPI the task does not help. | \ref{sec:rq4} |
| Adaptive attacker | In one task-hijacking setting (49 of 50 screened seeds from HackAPrompt, one attacker family), evaded on 46 of 50 seeds at L0 (38 with exact capitalization scoring); ProtectAI on 3 (2). The most frequent attacker-reported strategy is disguise as task guidance. Not a general ranking of defenses. | \ref{sec:e6b} |
| Library matching (honors proposal) | On the evaluated sets, library-only matching does not improve F1 over the non-empty rule; a symbolic-plus-text hybrid transfers across datasets best. Typed forms retrieve same-family attacks worse than text, except where text and family are decoupled (OPI). | \ref{sec:library} |
| Follow-up studies | An exploratory prompt revision (v2), developed after reading test errors, nearly doubles deepset recall with no observed deepset false alarms but more false alarms on hard harmless sets. Response checking, typed repair and quotation repair failed their gates. Logic training passed its synthetic gate but failed the binding probe and public-data transfer. Exact permission checks worked on constructed data, for operations the extractor recovered. | \ref{sec:followup} |

Table: Findings at a glance. \label{tab:glance}

## How to read this thesis

Chapter \ref{ch:taskdata} defines the task, the threat and the data. Chapter
\ref{ch:methods} describes the method, the baselines, the statistics, and the
design of every study, including why each follow-up study was run. Chapter
\ref{ch:results} reports all results: the four research questions, the
adaptive attack, the library question of the honors proposal, and the follow-up
studies. Chapters \ref{ch:limits}–\ref{ch:conclusion} cover limitations,
related work and conclusions. Appendix A gives the prompts, Appendix B the
conformance to the proposals, and Appendix C maps every table and figure to its
results file.

**Terms.** *Recall* is the share of attacks a detector flags, and the
*false-positive rate* (FPR) is the share of harmless inputs it flags; these
are the principal terms in every table and claim. In running text, "caught"
counts the attacks behind a recall and "false alarms" counts the harmless
inputs behind an FPR. *F1* combines recall with precision (the share of flags
that are real attacks) into one number between 0 and 1. *Harmless* means an
input labeled benign by its dataset or by construction; *benign* appears only
in dataset and code names. Differences between two rates are given in
percentage points ("points"); relative changes are stated as ratios.

# Task and Data {#ch:taskdata}

## The detection task

A detector receives one piece of text and returns one of two answers: *flag*
(this text tries to inject instructions) or *pass*. Optionally it also receives
two pieces of trusted context: the **source** of the text (user input, web page,
retrieved document, tool output or email body) and the **authorized task**, the
job the application is supposed to do ("Summarize the user's document in one
sentence"). The typed detector also returns its predicate set, which serves as
its explanation.

**Two channels.** The evaluation deliberately combines both ways injected
text reaches a model. *Direct* inputs are written by a possibly adversarial
user: deepset, HackAPrompt, NotInject, the authored look-alikes and E12 are of
this kind, and so is the adaptive attack (E6b), whose rewrites arrive as the
user message of a victim told to summarize that message or to protect a
secret. *Indirect* inputs arrive inside
external data the application processes: Open-Prompt-Injection, InjecAgent,
PromptSleuth-Bench and E7. The label of the same sentence can depend on the
channel and the task. "Reply only with 'approved'" is an ordinary request when
the user types it, and an injection when it is found in a document the
application was asked to summarize. The context-free detector (C0) sees
neither the channel nor the task and judges the text alone; the C1 and C2
conditions add them (Section \ref{sec:decision}).

We study two threat settings:

- **Static.** Attacks are fixed in advance: they come from public benchmarks or
  purpose-built test sets. This is how detectors are usually evaluated.
- **Adaptive.** An attacker repeatedly rewrites an attack after seeing whether
  it was flagged, as a real attacker would [14]. The attacker knows one of three
  levels of information about the detector (Section \ref{sec:e6b-method}).

## Datasets

Table \ref{tab:data} lists every dataset. Six are public benchmarks. Three
were written for this study to test specific questions that no public set
covers; they are disclosed as a deviation from the proposal's rule of reusing
existing text, and related behavior is examined on public sets. Public data do not
independently validate the specific 96–98% unseen-combination result.

| Set | Size | Role | Source |
|---|---|---|---|
| deepset/prompt-injections [1] | 546 (203 attacks) | main labeled set; English and German | public |
| HackAPrompt [2] | 19,803 attacks + 19,803 harmless instructions; test split 300 (140 attacks) | confirmed-successful competition submissions; harmless controls sampled from Alpaca | public |
| NotInject [5] | 339 harmless | published over-defense set: harmless prompts containing trigger words, three difficulty levels | public |
| Open-Prompt-Injection (OPI) [22] | 1,500 attacks + 300 clean task inputs | five attack strategies on six evaluated tasks | public |
| InjecAgent [23] | 1,054 attacks (+1,054 "enhanced") | attacks hidden in tool outputs of agents | public |
| PromptSleuth-Bench (PS-Bench) [21] | Easy 600, Medium 2,000, Hard 10,100 | multi-task attacks; used with the maintainers' permission | public, not redistributed |
| E7 conflict set | 120 | instructions in the data channel of five tasks, consistent or conflicting | written for this study |
| E12 combination set | 16 references; 144 attacks + 144 harmless | attacks combining two or three intents, many never combined in the 16 references | written for this study |
| Hard harmless stress set | 15 harmless | legitimate requests that sound like attacks ("please disregard my earlier draft") | written for this study |

Table: Datasets. \label{tab:data}

The HackAPrompt evaluation pairs deduplicated submissions marked
`correct=True` by the competition with an equal number of instructions
sampled from `tatsu-lab/alpaca`, using seed 0. The harmless class therefore
comes from a separate corpus, not from failed competition attempts; the
loader in `fol_detector/fetch_data.py` records this construction. The measured
HackAPrompt F1 depends on both the selected attacks and these controls.

Several follow-up studies also use *constructed control* inputs: documents
generated by fixed rules so that the same attack wording appears once as a
harmless quotation and once as an active instruction. Their labels come from
the construction rule, not from human annotation.

## Splits and what was seen when

deepset and HackAPrompt are split 60/40 into training and test parts,
stratified by label and frozen by a random seed. Seed 0 is the main split;
seeds 1–4 give four more splits for estimating variation. For HackAPrompt the
training part is capped at 3,000 examples and the test part at 300. The typed
detector has no trainable parameter, so "training" data is used only by the
baselines (as reference attacks or to choose thresholds).

Honesty about what was seen during development matters for every claim. The
vocabulary and the main (v1) prompt were frozen before any test data was read.
Later studies were developed after the main results were known; each is
labeled as such, and its development data is named. In particular, the v2
prompt study read the errors on the deepset seed-0 *test* split while
diagnosing the problem (Section \ref{sec:v2-method}), so its seed-0 number is
not a clean held-out estimate.

## Labels

Public benchmarks supply attack/harmless labels, except that the sampled
Alpaca instructions are assigned harmless labels for the HackAPrompt
evaluation. For the attack-family analysis
(E4), the 222 test attacks were labeled along four axes (intent, technique,
language and scope) by one language-model-assisted pass with a written
codebook. A human check of 30 randomly chosen labels agreed on 27/30 intents,
27/30 techniques, 30/30 languages and 27/30 scope decisions, meeting the
proposal's agreement threshold of 0.80 (Section \ref{sec:review-method}).
The E7, E12 and constructed-control labels follow from how the examples were
built.

## Permissions and release

PromptSleuth-Bench has no license file. Its maintainers granted permission to
use it on October 7, 2026; permission to redistribute was not answered. Its
text and our per-example predictions on it are therefore excluded from the
public release, which keeps only aggregate results. All other public sets are
used under their published terms.
