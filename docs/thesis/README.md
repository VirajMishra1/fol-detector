# Honors thesis

The current thesis is [thesis.pdf](thesis.pdf), with the assembled Markdown
source in [thesis.md](thesis.md). Chapter sources live in [parts/](parts/),
figures in [figures/](figures/), and diagram definitions in [diagrams/](diagrams/).
Appendix A maps empirical tables to saved result artifacts.

The versioned review snapshot is
[`thesis-2026-10-19`](https://github.com/VirajMishra1/fol-detector/tree/thesis-2026-10-19).

## Build

From the repository root, with Pandoc and XeLaTeX available:

```bash
bash scripts/build_thesis_pdf.sh
```

The builder concatenates `parts/*.md` into `thesis.md` before compiling. Make
content edits in the chapter sources so a subsequent build preserves them.
The recorded environment uses TeX Live 2024 and the fonts specified in the
build script.

## Historical validation inputs

`thesis-draft.md`, `thesis-draft.pdf`, and `oct11-corrections.patch` are historical
inputs retained for the correction and package-validation scripts. They are not
the current manuscript. Their original content is preserved so regression tests
can verify the historical corrections without silently changing the source.

The optional historical package builder is `scripts/build_advisor_package.py`;
it generates a separate review package from those inputs and saved results.
The current thesis and focused [paper](../paper/README.md) are the reading
entry points for this repository.
