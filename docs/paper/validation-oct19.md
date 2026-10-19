# Validation receipt — October 19, 2026

- Original supplied project: integrity check passed; 26 archive entries;
  no absolute or parent-traversal paths. Imported all entries.
- Original paper built successfully to 14 pages under TeX Live 2024.
- Revised paper built successfully to **14 pages**; exact-prompt supplement
  built successfully to **one page**.
- Final `main.log` and `prompts.log`: no undefined-reference, undefined-citation,
  overfull-box or other warning lines found by the warning scan. Underfull
  boxes remain in the main paper, including narrow related-work table cells;
  these do not prevent compilation.
- Recursive active-source check: 15 TeX files, 33 unique labels, 29 cited keys;
  every active input, reference and citation resolves. No duplicate labels or
  red author-clarification placeholders remain. The unrelated experimental
  design is not in the active input tree.
- Inspected contact sheets covering all 14 rendered pages. No obvious clipped
  tables, missing graphics or overlapping page content at that scale. The PDF
  is two-column as the publisher style defines. This is a layout overview,
  not a full-resolution typography certification or venue-compliance check.
- Raw verdict record check: 5,634 matched records and 5,634 plain records;
  zero unresolved failures in each condition.
- Prompt supplement generated from literal source constants using Python AST,
  with action/target lists expanded in implementation order and candidate text
  replaced by `{text}`. It contains no benchmark text.
- Checked the saved E2/E12/E15, explanation, input-level faithfulness,
  adaptive summary and capitalization-sensitivity evidence named in the review.
  No new inference, numerical-result edits or experiment-code changes.
- Before staging, `git diff --check` passed for tracked edits. The subsequent
  staged check also inspected newly imported files and found seven trailing-
  whitespace lines in the original vendor `article.cls` comments. Preserved
  that template unchanged for import fidelity. Existing untracked cluster
  logs were left untouched.

The reviewed Overleaf ZIP includes the original 26 project paths with the
three documented section edits, plus `prompts.tex` and `prompts.pdf`. It does
not include build intermediates or private benchmark data. Full provenance,
review and exact Markdown prompts remain beside it in the repository.

## Citation and shortening follow-up

After attribution/human-review additions, `main.pdf` builds to 15 pages and
approximately 54,623 non-whitespace characters. `main-shortened.pdf` builds
to 13 pages and approximately 47,827 characters. Both resolve all references
and citations, with no overfull-box, undefined-reference/citation or warning
lines in their final logs. The bibliography has 36 verified entries; the long
paper cites 34 and the short proposal cites 36, including the two AI tools.
All 33 labels are unique and resolve in both entry points. Figure and result
sources are shared. Exact counts are in `shortening-validation.json`.

Rendered and inspected a contact sheet covering all 13 shortened-draft pages;
no obvious clipping, missing graphics or overlapping content at that scale.
Both updated source ZIPs passed integrity checks; the shorter bundle excludes
the unrelated experimental-design source and selects the short entry as main.

## Original-filename simplification

The shortened manuscript is now the sole `main.tex` / `paper-content/`
version. Exactly nine original export files differ. The alternative entry
point and shortened folder were removed; the original ZIP and Git history
preserve prior versions. Rebuilt main.pdf: 13 pages, approximately 47,827
non-whitespace characters, 36 citation keys and 33 resolving unique labels.
The reviewed ZIP contains the same original-path sources and passed integrity
checks. No result tables, figures or numerical findings were removed.

## Prompts integrated into the main manuscript

All three exact user-message templates are now in the Methods section of
`paper-content/TINT.tex`. `main.tex` loads fvextra for wrapped verbatim display.
Extracted verbatim blocks match the implemented literal prompt templates
exactly after vocabulary expansion and candidate-placeholder substitution.
The paper builds to 14 pages and approximately 49,005 non-whitespace
characters, including prompts, figures/tables and references. All 34 labels
and 36 cited keys resolve. No warning/overfull/undefined lines occur in the
final log. Standalone prompt TeX/PDF files were removed; `prompts.md` remains
a text reference. The reviewed source ZIP contains all 26 original paths,
with updated content, and passed integrity validation.

## Final pre-email review and consolidated entry point

The final editorial review supersedes the earlier counts: both `main.pdf`
and `v2main.pdf` now build to **13 pages**, with **49,217 non-whitespace
characters** under pypdf extraction. Their extracted text is identical page
by page. All 34 labels are unique, all references and 36 citation keys
resolve, and all three embedded prompts still match the implemented
literal templates after vocabulary expansion. The checkpoint revision is
present intact in both source and extracted PDF text.

Neither final log contains overfull boxes, undefined controls, or LaTeX/package
warnings; underfull boxes remain. Inspected the entire rendered contact sheet
and larger renders of the checkpoint block and the two revised results tables.
The reviewed source ZIP now contains the 26 original project paths plus
`v2main.tex`; all entries match the current local sources and the ZIP integrity
check passes. Eleven original files now differ, because tables 3 and 4 gained
statistical and scoring details. `shortening-validation.json` records these
checks. No saved experiment results or experiment implementations changed.

See `final-review-before-professor-oct19.md` for the substantive review scope
and decisions that remain with the authors.

## Fuller professor-review draft with Claude Code disclosure

Superseding the preceding condensed counts, the author requested restored
explanatory detail without a length target. The original Introduction is
restored verbatim; Discussion and Conclusion are expanded. The disclosure
now cites ChatGPT, Codex, and Claude Code separately. Both final PDFs have
15 pages and approximately 56,176 non-whitespace characters; all 37 citation
keys and 34 unique labels resolve. Exact prompt identity and matching
extracted text between entry points are rechecked. All seven figure-directory
files remain byte-for-byte identical to the original supplied ZIP. The
reviewed ZIP is regenerated from the current sources. No experiment outputs
or implementations changed. This fuller review draft is not represented as
meeting the submission character limit.
