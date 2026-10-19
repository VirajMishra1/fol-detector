# Proposed shortening and disclosure — October 19, 2026

> Current update: all three exact prompts are now embedded in the Methods
> section of `paper-content/TINT.tex`; no separate supplement is needed.
> Layout update: the shortened text now uses the original `main.tex` and
> `paper-content/` filenames. Earlier references below to a separate short
> entry point describe the prior layout; use the current README for copying.

## Reviewable alternative

`main-shortened.tex` builds a separate proposal using the same Methods,
Results, tables, figures and bibliography as `main.tex`. Only Introduction,
Discussion, Conclusion and the disclosure come from `shortened/`. The longer
version remains available. Choose the intended entry point in Overleaf.

The shortening removes repetition, not evidence:

| Location | Proposed cut | Reason |
|---|---|---|
| Introduction | Replace the long tour of five related methods with a compact statement and citations; leave the detailed comparison in Related Work. | Same methods were introduced twice. |
| Introduction | Remove the paragraph previewing all findings and condense the contribution list after the research questions. | Abstract and Results already state the findings; contributions still remain explicit. |
| Discussion | Remove repeated InjecAgent percentages and the repeated 114-rewrite strategy/mitigation narrative. | The full counts and their qualifiers remain in Results. Discussion now explains their significance. |
| Discussion | Merge repeated “semantic interface, not better classifier” statements. | One developed explanation is sufficient. |
| Conclusion | Replace repeated RQ-by-RQ narrative with two concise paragraphs. | Preserve the takeaway without repeating the abstract and discussion. |

Retained: every result table and figure, exact model revision, invalid-output
policy, all three professor clarification answers, E12 false positives,
normalization-pass differences, attack cohort selection, primary/exact-case
scoring, replay limitations, and task-consistency versus authorization.
The shorter limitations also make the same normalizer/victim, single-search
knowledge conditions, and post hoc capitalization stopping caveat explicit.

No experiment was rerun, no measured result was changed and no margin/font
change was used to reduce length. The separate prompt supplement is not
silently treated as exempt from submission limits; its accepted form remains
to be established with the venue.

## Proposed disclosure

> OpenAI's ChatGPT and Codex assisted with manuscript drafting and revision,
> experiment and analysis code, figure preparation, and guided review of
> sampled examples. The authors reviewed the resulting material and take
> responsibility for the study design, reported results, interpretations, and
> final manuscript. The guided reviews are described in the methods and are
> not independent blinded annotations.

This is a **proposal for author confirmation**, included in the shortened
draft. The long version's disclosure has not been silently replaced. It
covers the assistance documented in the repository rather than limiting it
to prose. It avoids claiming that code, analyses and dataset work had no
assistance. The authors must confirm the “reviewed” statement and the actual
scope, including any additional tools the professor used.

The [venue policy](https://icaart.scitevents.org/AiTools.aspx) asks for named
tools, affected parts and how they were used. The separate
[submission guidelines](https://icaart.scitevents.org/Guidelines.aspx) also
request a citation in sections containing generated text. The draft cites
the tool in the disclosure; authors should identify the affected sections
and apply the venue's placement instructions. No exact model version has
been invented. The experimental Qwen normalizer and Claude attacker are
research instruments already described in Methods, distinct from writing
and implementation assistance.

## What experimental-design.tex is

It is a 271-line section about a different question: whether denied tool
requests reveal hidden resource state through their denial reason, and
whether an injected instruction can transmit a code derived from that reason.
It describes AgentDojo Workspace/Banking/Travel scenarios, several hosted
model families, uniform denial messages, output sinks, quarantine delays,
authorization guards, and a 1,200-episode wording experiment.

That is different from TINT's Qwen predicate extraction and detection study.
No matching experiment implementation or protocol was found in this repository
when searching its distinctive terms. `main.tex` does not input it. Its
citations and cross-references include keys absent from this paper's active
bibliography and table labels; its `table1` input would refer to the wrong
TINT table if included here.

We can establish that it came in the supplied ZIP and is unrelated to the
active TINT manuscript. We cannot establish who authored it, whether it is
another project of the professor or student, or why it was left in the ZIP.
Ask the professor about ownership/origin if needed. It can be removed from
the submission bundle without affecting this paper; it remains preserved in
the original ZIP and repository export history.

## Other improvements made in the citation pass

- Added precise MiniLM/bge checkpoint citations and the existing Alpaca citation.
- Specified Rahman/Alouani's optimized-suffix attack accurately.
- Reported the 20-record Mode A human review, 17 functional acceptances and
  capitalization disagreement, with assisted-review limitations.
- Preserved the existing paper focus; no new experiment or broad rewrite is
  needed to address these findings.
