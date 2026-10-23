# Honors thesis

The final thesis files are [thesisfinal.pdf](thesisfinal.pdf) and
[thesisfinal.docx](thesisfinal.docx), reviewed on October 23, 2026 against the
supplied Schreyer template. See the [final review record](thesisfinal-review.md)
for corrections, validation and scope. The assembled Markdown source is
[thesis.md](thesis.md). Chapter sources live in [parts/](parts/),
figures in [figures/](figures/), and diagram definitions in [diagrams/](diagrams/).
Appendix C maps empirical tables to saved result artifacts.

The versioned review snapshot is
[`thesis-2026-10-19`](https://github.com/VirajMishra1/fol-detector/tree/thesis-2026-10-19).

## Build

Build the editable final Word document using the supplied template:

```bash
.venv-oct11/bin/python scripts/build_thesisfinal.py
```

After building, refresh the contents and all page-reference fields in a word
processor, save the DOCX, and export that same document to `thesisfinal.pdf`.
The reviewed files were saved and exported with LibreOffice Writer 25.8.2.2,
using Times New Roman. Validate pagination after any further edits or export.
Title-page metadata is in `thesisfinal-metadata.json`.

The separate `thesis.pdf` is the earlier LaTeX export, retained as a reference;
it is not the final template-formatted submission file. Rebuild that export
from the chapter sources as follows.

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
