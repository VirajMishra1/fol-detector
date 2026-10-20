# Paper: typed intent for prompt-injection detection

**Evaluating the Value and Adaptive Limits of Typed Intent for Prompt-Injection Detection**

Current manuscript: **[v2main.pdf](v2main.pdf)**. This is the fuller professor-review
draft, with the original Introduction and expanded Discussion and Conclusion.
It has 15 pages; publication formatting and final submission length remain
separate author decisions.

## Use in Overleaf

Upload **[v2main.tex](v2main.tex)** into the existing project and select it as the
**Main document**, then recompile. It embeds all paper sections, tables, the
TikZ diagram, the three exact prompts, and the formatted bibliography.

Keep the existing template files and four graph PDFs under
`paper-content/figures/`. Standard packages such as `fvextra` and `needspace`
are loaded by the entry point. No graph replacements are required.

Alternatively, import [ICAART_TINT_reviewed.zip](ICAART_TINT_reviewed.zip) as a
complete source project. Both `main.tex` and `v2main.tex` are included.

## Source organization

| File / directory | Role |
|---|---|
| [main.tex](main.tex) | Entry point for the modular source |
| [paper-content/](paper-content/) | Sections, tables, diagram, and graph PDFs |
| [references.bib](references.bib) | Bibliography for the modular version |
| [v2main.tex](v2main.tex) | Consolidated source for one-file manuscript editing |
| [prompts.md](prompts.md) | Exact implemented same-model prompt templates |
| [citations.md](citations.md) | Primary bibliographic sources and verification scope |
| [validation.json](validation.json) | Build, reference, prompt-identity, and artifact checks |
| [original-source.zip](original-source.zip) | Unmodified supplied Overleaf export, retained for provenance |
| [import-manifest.json](import-manifest.json) | Original export checksum and import record |

The consolidated file includes a `thebibliography` environment. Edits to
`references.bib` do not automatically update that embedded bibliography.
Make changes in the modular sources, rebuild, and regenerate the consolidated
file when both versions need to remain synchronized.

## Build

From this directory, with TeX Live and `latexmk` available:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Then, from the repository root:

```bash
python3 scripts/consolidate_paper.py
latexmk -cd -pdf -interaction=nonstopmode -halt-on-error docs/paper/v2main.tex
```

The current PDFs have identical extracted text. The model revision and exact
prompts are included in Methods. All graph PDFs and figure source snippets
remain unchanged from the original supplied export. Experimental model roles
and study limitations are specified in Methods.

## Sharing with reviewers

The parent repository identifies the author through its account, README,
thesis, and history. It is suitable for advisor review, but its URL is not
an anonymous artifact link. ICAART's [submission guidelines](https://icaart.scitevents.org/Guidelines.aspx)
require anonymous review. Before linking artifacts in a submission, agree
with the coauthors on a paper-specific package and confirm the venue's rules
for artifact links and manuscript posting. Retain the methods, relevant frozen
protocols, reproducible configurations, permitted results/data, and accurate
assistance disclosure; unrelated exploratory plans are not needed for that package.
