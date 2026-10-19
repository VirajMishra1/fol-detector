# ICAART typed-intent paper

The complete `ICAART_TINT.zip` supplied by the student was imported on
October 19, 2026. All 26 exported files are present. The original ZIP remains
at the repository root; [import-manifest.json](import-manifest.json) records
its SHA-256. The entry point exported in the ZIP differed from the earlier
pasted version only in trailing blank lines.

The citation follow-up is complete: see [the citation verification ledger](citation-verification-oct19.md).
A separate [shortened draft](main-shortened.pdf) is available, with
[proposed cuts and disclosure](shortening-and-disclosure-oct19.md).
The long paper remains `main.tex`; the proposal is `main-shortened.tex`.
[Download its Overleaf bundle](ICAART_TINT_shortened.zip). The shorter draft is 13 pages and approximately 47,827 non-whitespace PDF
characters, including references and the proposed disclosure. Authors must
confirm the disclosure before treating it as final.

Start with [the full review and clarification answers](full-review-oct19.md)
and the [submission follow-up](submission-checklist-oct19.md), including the
newly checked character limit and AI-disclosure requirements.
The earlier [research explanation](review-oct19.md) is retained as the
pre-import walkthrough and is superseded where the full review says otherwise.

- [ICAART_TINT_reviewed.zip](ICAART_TINT_reviewed.zip): corrected source bundle for Overleaf.
- [validation receipt](validation-oct19.md): checks performed and their limits.
- [main.tex](main.tex): paper entry point.
- [main.pdf](main.pdf): locally compiled paper with the documented corrections.
- [prompts.md](prompts.md): exact same-model prompts extracted from source.
- [prompts.tex](prompts.tex) and [prompts.pdf](prompts.pdf): standalone prompt supplement.

Three red author-clarification notes in `paper-content/TINT.tex` have been
replaced by evidence-backed answers. Additional reporting corrections are
listed in the review. The original ZIP preserves the professor's source.
No saved research results, human judgments or experiment implementations
were changed. No new model inference was performed.

## Build

From this directory on the cluster:

```bash
module load texlive/2024
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error prompts.tex
```

`SCITEPRESS.sty` restores two-column layout inside `maketitle`; the wrapper's
`onecolumn` does not leave the body in one column. The abstract-before-title
arrangement matches this style's definition. Current submission limits and disclosure requirements are summarized in the
submission follow-up; the manuscript still needs the listed author edits.

`paper-content/experimental-design.tex` is an unused file describing an
unrelated denial-reason/AgentDojo study. It is preserved exactly as exported
and is not loaded by the entry point. Do not add it to this paper.
