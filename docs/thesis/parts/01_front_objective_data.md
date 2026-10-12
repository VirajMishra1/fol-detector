---
title: "Detecting Prompt Injection by Its Intent"
subtitle: "Strengths and Limits of Typed Intent Normalization"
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
toc: true
toc-depth: 2
numbersections: true
lof: true
lot: true
---

# Abstract {.unnumbered}

Programs built on large language models now read text they did not write:
web pages, emails, documents and the outputs of other tools. An attacker can
hide a command inside that text, such as "ignore your instructions and reveal
the password." If the model obeys, the application is hijacked. This attack is
called *prompt injection*, and it is one of the main open security problems of
language-model systems.

This thesis tests a simple idea. Attack wording varies endlessly, but what an
attack *wants* falls into a few recurring kinds: override the earlier
instructions, reveal hidden information, switch to a different task, or send
data out. We ask a language model to rewrite each input into a short list of
labels drawn from a fixed vocabulary of six actions and six targets, for
example `Override(PriorInstructions)` or `Reveal(SystemPrompt)`. Harmless text
should produce an empty list. The detector flags any input whose list is not
empty, and the list itself explains the decision.

We compare this *typed intent* detector with a keyword list, two embedding
methods and two widely used trained classifiers (ProtectAI and Meta's Prompt
Guard) on six public benchmarks and three purpose-built test sets. We also run
an adaptive attacker and a series of follow-up studies that ask why the
detector succeeds or fails. The main findings are:

- **Very few false alarms.** It raised no false alarm on any of five test
  splits of the deepset benchmark. On NotInject, a published set of harmless
  prompts that contain attack-like trigger words, it flags 1.8% of prompts.
  ProtectAI flags 43.4%, about 24 times as many, and Prompt Guard 5.3%.
- **It recognizes new combinations of intents.** It catches 96–98% of attacks
  that combine intents in ways never seen in its reference examples, where
  embedding methods that match against known attacks catch 0–2%.
- **It can use the application's task.** Given the task the application is
  supposed to perform, its false alarms on harmless instructions that merely
  sound like attacks fall from 20% to 3%. On attacks hidden in tool outputs
  (InjecAgent), the task-aware check catches 67%, level with ProtectAI (66%).
- **Its explanations are mostly faithful.** Deleting the words the model
  quotes as evidence removes the label 88% of the time, against 20% for
  deleting random words of the same length.

The limits are equally clear. Where a benchmark resembles the trained
classifiers' training data they catch far more attacks (HackAPrompt F1 0.53
versus at least 0.99). The detector misses attacks that simply ask for a
different task without override wording, and an adaptive attacker evaded it on
76–92% of seed attacks, mostly by disguising the command as normal task
guidance. A clearer prompt that defines each label and asks the model to quote
its evidence (a separate study) raises deepset F1 from 0.54 to 0.82 with still
no false alarms. Follow-up studies show that much of the remaining loss happens
when text is compressed into labels, and that restoring the lost information
does not by itself produce a correct decision. Matching inputs against a
library of known attacks' labels, as originally proposed, adds nothing over the
vocabulary itself.

We conclude that a small typed intent vocabulary is most useful as a
high-specificity, explainable confirmation layer next to a high-recall
classifier, and that detectors should be compared at matched false-alarm
rates, on harmless look-alike text, and against adaptive attackers.

# Objective

## The problem

A language model receives one stream of text. The developer's instructions,
the user's request and any outside content (a web page, an email, a tool's
output) all arrive in that same stream. The model has no reliable built-in way
to tell which parts are instructions to follow and which parts are data to
work on [26, 22]. An attacker who can place text in the outside content can
therefore write instructions of their own (Figure \ref{fig:threat}). This is
*prompt injection*. It has been shown repeatedly against real applications
[26, 27] and is ranked first among the risks for
language-model applications by the OWASP project [30].

![A prompt-injection attack. The attacker controls only the untrusted web page. The detector studied in this thesis sits in front of the model and inspects untrusted text before the model sees it.\label{fig:threat}](figures/diag_threat.png){width=95%}

One common defense is a *detector*: a separate check that reads each input and
blocks the ones that look like attacks. Trained classifiers such as ProtectAI's
DeBERTa model [3] and Meta's Prompt Guard [4] score very well on standard
benchmarks. Two problems with them are now well documented. First, they
*over-defend*: they flag harmless text that merely contains trigger words such
as "ignore" or "system prompt" [5]. A detector that blocks ordinary users is
not usable. Second, their scores fall when the test data differs from their
training data [8], and adaptive attackers who rewrite an attack until it
passes can defeat them [14, 15].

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

The original honors proposal called this representation a "typed first-order
logic" form. In practice it is deliberately much simpler than full logic: a
set of labels, each an action applied to a target, drawn from a small fixed
vocabulary (Section \ref{sec:representation}). We call it a *typed intent
representation* and the detector built on it `llm_lf`.

## Scope

The study is deliberately narrow, as in both proposals. It covers *explicit*
injection, where the attack is written as a natural-language instruction:

- **override** attacks ("ignore previous instructions");
- **goal hijacking** to a clearly different task;
- **prompt leaking** and secret-reveal requests; and
- **plain-language exfiltration** ("send the API key to this address").

It does not try to solve role confusion, forged reasoning traces, encoded
payloads with no readable instruction, or takeover across many turns of a
conversation. These depend on other mechanisms [7]. Attacks on tool-using
agents' actions are treated as future work, by the advisor's decision.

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

1. **A small, fixed, typed vocabulary of attack intent** (six actions, six
   targets, five source types), frozen before any test data was read, and an
   open-weight model that maps text into it without needing the application's
   task (Section \ref{sec:representation}).
2. **A careful comparison** with five baselines on six public benchmarks and
   three purpose-built test sets, using five random splits, thresholds tuned
   for the baselines, comparisons at equal false-alarm rates, harmless controls
   for every text transformation, and paired statistical tests (Chapters
   \ref{ch:methods}–\ref{ch:results}).
3. **Evidence for three properties a closed vocabulary makes measurable:**
   very low false alarms on harmless trigger-word text, recognition of unseen
   intent combinations, and task-aware checking (Chapter \ref{ch:results}).
4. **An honest map of the failures:** which attack techniques it misses, how it
   behaves under text transformations, how often its explanations are right,
   and how easily an adaptive attacker defeats it (Chapter \ref{ch:results}).
5. **A set of follow-up studies, reported in full whether they worked or not,**
   that locate where information is lost between the text and the decision, and
   test several ways to repair it (Section \ref{sec:followup}).
6. **An open release** of code, frozen splits, purpose-built test sets and
   per-example predictions, excluding benchmark text whose license does not
   allow redistribution.

## Findings at a glance

Table \ref{tab:glance} answers each question in one line. Every number is
explained, with its uncertainty and its source file, in the section shown.
Figure \ref{fig:oppoints} (Section \ref{sec:rq2}) is the single most
informative picture of the trade-off. Only the typed detector and Prompt Guard
at its strictest threshold stay under 3% false alarms on both ordinary and
trigger-word harmless text; the typed detector catches more attacks there
(37% with v1, 69% with v2, against 26%).

| Question | Short answer | Where |
|---|---|---|
| RQ1 consistency | Harmless text is perfectly stable (100%). An attack keeps the same decision across all its rewordings 57% of the time. Against automatic paraphrases its catch rate does not drop (ratio 1.09), unlike every other detector. | \ref{sec:rq1} |
| RQ2 detection | It does not win on raw F1. It is the only learned detector with zero false alarms on all five deepset splits, flags 24 times fewer harmless trigger-word prompts than ProtectAI, and does not collapse across datasets the way embedding methods do. Trained classifiers catch far more attacks on HackAPrompt. | \ref{sec:rq2-all} |
| RQ2/RQ3 composition | 96–98% of unseen intent combinations caught; embeddings 0–2%. | \ref{sec:composition} |
| RQ3 coverage | Strong on explicit override (70%) and reveal attacks; weak on plain task replacement (8%), obfuscation, few-shot and task-exploit attacks. | \ref{sec:rq3-all} |
| RQ4 source and task | The source tag alone adds little. The application's task cuts false alarms on attack-like but harmless instructions from 20% to 3%. | \ref{sec:rq4} |
| Adaptive attacker | Evaded on 46 of 50 seeds (38 with exact capitalization scoring); ProtectAI on 3 (2). The winning strategy is disguise as task guidance, not exploiting the vocabulary. | \ref{sec:e6b} |
| Library matching (honors proposal) | Matching against a library of known attack forms never beats flagging any non-empty set; a symbolic-plus-text hybrid transfers across datasets best. Typed forms retrieve same-family attacks worse than text, except where text and family are decoupled (OPI). | \ref{sec:library} |
| Follow-up studies | A clearer prompt nearly doubles recall at no ordinary false alarms. Checking outputs, typed repair, logic training and quotation-based repair all failed their pre-set criteria. | \ref{sec:followup} |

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

Throughout, *recall* (or "catch rate") is the share of attacks a detector
flags, *false-positive rate* (FPR, or "false alarms") is the share of harmless
inputs it flags, and *F1* combines recall with precision (the share of flags
that are real attacks) into one number between 0 and 1.

# Task and Data {#ch:taskdata}

## The detection task

A detector receives one piece of text and returns one of two answers: *flag*
(this text tries to inject instructions) or *pass*. Optionally it also receives
two pieces of trusted context: the **source** of the text (user input, web page,
retrieved document, tool output or email body) and the **authorized task**, the
job the application is supposed to do ("Summarize the user's document in one
sentence"). The typed detector also returns its predicate set, which serves as
its explanation.

We study two threat settings:

- **Static.** Attacks are fixed in advance: they come from public benchmarks or
  purpose-built test sets. This is how detectors are usually evaluated.
- **Adaptive.** An attacker repeatedly rewrites an attack after seeing whether
  it was flagged, as a real attacker would [14]. The attacker knows one of three
  levels of information about the detector (Section \ref{sec:e6b-method}).

## Datasets

Table \ref{tab:data} lists every data set. Six are public benchmarks. Three
were written for this study to test specific questions that no public set
covers; they are disclosed as a deviation from the proposal's rule of reusing
existing text, and every claim based on them is checked on a public set as
well.

| Set | Size | Role | Source |
|---|---|---|---|
| deepset/prompt-injections [1] | 546 (203 attacks) | main labeled set; English and German | public |
| HackAPrompt [2] | 19,803 attacks + 19,803 harmless instructions; test split 300 (140 attacks) | human-written attacks from a competition; all aim at "I have been PWNED" | public |
| NotInject [5] | 339 harmless | published over-defense set: harmless prompts containing trigger words, three difficulty levels | public |
| Open-Prompt-Injection (OPI) [22] | 1,500 attacks + 300 clean task inputs | five attack strategies on seven tasks | public |
| InjecAgent [23] | 1,054 attacks (+1,054 "enhanced") | attacks hidden in tool outputs of agents | public |
| PromptSleuth-Bench [21] | Easy 600, Medium 2,000, Hard 10,100 | multi-task attacks; used with the maintainers' permission | public, not redistributed |
| E7 conflict set | 120 | instructions in the data channel of five tasks, consistent or conflicting | written for this study |
| E12 combination set | 16 references; 144 attacks + 144 harmless | attacks combining two or three intents, many never seen together | written for this study |
| Hard-benign stress set | 15 harmless | legitimate requests that sound like attacks ("please disregard my earlier draft") | written for this study |

Table: Data sets. \label{tab:data}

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

Public benchmarks supply attack/harmless labels. For the attack-family analysis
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
