# ICAART paper — copy these files into the existing Overleaf project

## Single-file alternative

Upload `v2main.tex` to the existing Overleaf project and select it under
**Settings → Main document**, then recompile. This consolidates the current
paper's sections, tables, TikZ diagram, exact prompts, and formatted bibliography;
the eleven replacements below are unnecessary when using this entry point.
Keep the existing template files and the four PDF figures in
`paper-content/figures/`. The bibliography is embedded as `thebibliography`,
so edits to `references.bib` do not automatically update this version.
`v2main.pdf` is the compiled consolidated version.

## Original multi-file version

The current professor-review draft uses the professor's **original filenames**.
`main.tex` is the entry point and `main.pdf` is the compiled paper. There is
no separate shortened folder; `v2main.tex` above is the consolidated alternative.

Replace the contents of these eleven existing Overleaf files with their current
GitHub contents, keeping each filename and path:

1. [main.tex](main.tex)
2. [references.bib](references.bib)
3. [paper-content/introduction.tex](paper-content/introduction.tex)
4. [paper-content/related-work.tex](paper-content/related-work.tex)
5. [paper-content/TINT.tex](paper-content/TINT.tex)
6. [paper-content/results.tex](paper-content/results.tex)
7. [paper-content/discussion.tex](paper-content/discussion.tex)
8. [paper-content/conclusion.tex](paper-content/conclusion.tex)
9. [paper-content/tables/table2.tex](paper-content/tables/table2.tex)
10. [paper-content/tables/table3.tex](paper-content/tables/table3.tex)
11. [paper-content/tables/table4.tex](paper-content/tables/table4.tex)

Then recompile `main.tex`. No figures, table1, or abstract changes are required; `needspace` is a
standard TeX package loaded by the updated entry point. The AI disclosure is in `main.tex`; its scope
is proposed wording for the authors to confirm.

The three exact prompts are included directly in `paper-content/TINT.tex`
and appear in the main paper's Methods section. No separate prompt PDF or
new Overleaf file is needed. After the final editorial review, use the current `v2main.tex` or replace
all eleven listed sources; earlier partial-copy instructions are superseded.

The [reviewed ZIP](ICAART_TINT_reviewed.zip) contains the same current sources
if a complete bundle is preferred.

## Current review draft and provenance

The current version restores the professor's original Introduction and expands
Discussion and Conclusion with the semantic-interface interpretation and
practical implications. It retains the corrected methods, statistics, exact
prompts, and limitations. ChatGPT, Codex, and Claude Code are named and cited
in the assistance disclosure. All seven original files under
`paper-content/figures/` are byte-for-byte unchanged from the professor's ZIP.
The tables retain their underlying results with reporting clarifications.

The paper builds to 15 pages and approximately 56,176 non-whitespace PDF
characters. Per the author's instruction, this is a fuller professor-review
draft and is not shortened to the submission character limit. Counts from PDF
extraction are estimates. No experiments were rerun or saved results changed.
The original supplied source remains in `ICAART_TINT.zip` at the repository
root, and previous condensed versions remain in Git history.

For details, see [citation verification](citation-verification-oct19.md),
[clarification answers](full-review-oct19.md), and
[the shortening/disclosure explanation](shortening-and-disclosure-oct19.md).
Dated reviews describe earlier versions where explicitly noted.

## Build on the cluster

```bash
module load texlive/2024
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

`paper-content/experimental-design.tex` was an unused file in the original
ZIP about a different AgentDojo denial-message study. It is not loaded by the
paper. Leave it unused or remove it from Overleaf; neither changes this PDF.

## Final editorial and methods review

See [final pre-email review](final-review-before-professor-oct19.md) for the
wording changes, verified statistical details, layout checks, and remaining
author decisions. Both entry points have identical extracted PDF text.
To regenerate the consolidated source after future edits, build `main.tex`
first, run `python3 scripts/consolidate_paper.py` from the repository root,
and build `v2main.tex`. No new model calls are needed for consolidation.
