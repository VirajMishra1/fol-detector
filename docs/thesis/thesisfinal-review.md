# Final thesis review — October 23, 2026

Reviewed files: [PDF](thesisfinal.pdf) and [DOCX](thesisfinal.docx).
The PDF has 124 pages: an unnumbered title page, nine front-matter pages
numbered i–ix, and 114 body/bibliography/appendix pages numbered 1–114.
Detailed checks and final file hashes are in [the validation record](thesisfinal-review.json).

## Corrections

- Centered the complete title-page approval block, including both faculty
  names, professional titles and thesis roles. Removed the honorific “Dr.”
  from the title-page names. Checked the professional titles against Penn
  State's directories for [Suman Saha](https://www.eecs.psu.edu/departments/directory-detail-g.aspx?q=szs339)
  and [John (Jack) Sampson](https://www.eecs.psu.edu/departments/directory-detail-g.aspx?q=jms1257).
- Fixed section numbering where Results reused titles from Methods. The
  builder now matches unique source anchors instead of title text; Results
  sections 4.6, 4.7 and 4.7.1–4.7.10 now have their correct numbers.
- Removed the abstract from the contents and set its heading to ABSTRACT.
  Made the contents heading match the other front-matter headings in font,
  color and alignment.
- Added the missing caption for the proposal-conformance table. All 44 tables
  and 22 figures now have consecutive captions and numbered references in the
  text. Updated both lists and their page references.
- Added the gray method-row shading described in the manuscript. Prevented
  table rows from splitting across pages and kept table headers with data.
- Replaced several descriptions of E15's “same prompt” with “closely matched
  wording,” consistent with the documented prompt differences. No research
  result or table-cell value was changed.

## Content and evidence checks

Read the abstract, chapters, conclusions, bibliography and appendices for
agreement among claims, cohorts, configurations, scoring rules and limitations.
Preserved the distinctions between detection and explanation correctness,
task consistency and authorization, frozen and exact-capitalization scoring,
v1 and exploratory v2, and assisted review and independent annotation.

The full numerical audit, including bootstrap recomputation, passed **10,305
checks over 74,560 saved prediction rows with zero mismatches**. The six
retention/quotation receipt audits passed **500,651 checks over 13,932 cohort
rows**. Quotation audits were replayed against their hash-verified frozen
source copies: some protocol documents in the current tree were edited after
the runs. Experimental outputs and their frozen manifests were not changed.

All 43 bibliography entries have live source URLs returning HTTP 200 and
matching work titles. All original DOCX table-cell contents, 22 figure
drawings and 10 editable math expressions are preserved.

## Formatting and export checks

Compared the document with [the supplied template](../thesis_template.docx)
and the current [Schreyer template and formatting requirements](https://www.shc.psu.edu/academics/honors-thesis/template-format).
Verified US Letter pages, one-inch margins, front-matter order, an unnumbered
title, Roman/Arabic page-number sequences, and a one-page abstract and AI
disclosure. Saved the DOCX and exported it directly with LibreOffice Writer
25.8.2.2 after refreshing fields and indexes, using Times New Roman.

Inspected rendered overviews of every page and larger views of the title,
contents and selected tables. The 26 document checks passed. All **89 contents
entries** and **66 figure/table list entries** agree with the actual PDF pages.
There are no blank pages, broken reference fields, leftover template
placeholders, tracked revisions/comments, or text outside the margins. All
PDF fonts are embedded.

## Scope

No unresolved defect was identified by this review. The checks verify the
document and saved evidence; they do not independently certify human labels,
scientific generalization or institutional approval. The AI disclosure and
acknowledgements remain personal author statements. Any later editing or
re-export requires another pagination and page-reference check. Submission
has not been performed.
