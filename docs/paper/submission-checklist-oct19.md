# Submission follow-up — checked October 19, 2026

> Current update: all three exact prompts are now embedded in the Methods
> section of `paper-content/TINT.tex`; no separate supplement is needed.
> Layout update: the shortened text now uses the original `main.tex` and
> `paper-content/` filenames. Earlier references below to a separate short
> entry point describe the prior layout; use the current README for copying.

The professor's narrower paper structure is coherent: same-model comparison,
semantic-output quality, and static-versus-adaptive behavior form one focused
empirical argument. No structural rewrite or new experiment is required by the
specific corrections identified in this review. This is not a guarantee of
acceptance or a complete independent validation of every claim.

## Changes to make before submission

1. **Shorten for the actual submission limit.** Current official ICAART 2027
   [guidelines](https://icaart.scitevents.org/Guidelines.aspx) specify
   10,000–50,000 characters excluding whitespace for regular submissions,
   including references, tables, graphs and appendices. PDF extraction of the
   revised 14-page `main.pdf` using pypdf counted **53,230 non-whitespace
   characters**. Extraction is an estimate, not the conference's official
   counting implementation; target comfortably below 50,000. Cut repeated
   interpretation across Results/Discussion/Conclusion before cutting methods,
   limitations or the three requested clarification answers. The separate
   prompt supplement is not included in this count. Confirm whether this is
   the intended edition and submission category.
2. **Finalize the assistance disclosure.** The current text mentions wording
   and organization only. Repository history also records implementation,
   analysis checking and guided review assistance. Authors should establish
   the actual scope and identify affected material accurately. The official
   [AI-tools policy](https://icaart.scitevents.org/AiTools.aspx) requests the
   tool name, affected parts, and a brief account of its use. The submission
   guidelines additionally call for citations to the AI system in sections
   using generated text. Check how the venue wants these combined in an
   anonymous submission; do not invent a model/version or assistance history.
3. **Finish primary-source citation verification.** The prior pass checked
   three primary abstracts and all active citation keys, not every related-work
   comparison, bibliographic author list, page range or model-release claim.
   Citation-key resolution is not factual verification of the cited paper.
4. **Provide the exact prompts in an accepted form.** `prompts.pdf` and
   `prompts.tex` are prepared, but the venue's acceptance of a separate
   supplement has not been established. If material must move into the main
   paper, include it in the character budget. Define TINT on first use if the
   authors intend a formal acronym expansion.
5. **Clean the Overleaf project.** Remove the unused
   `paper-content/experimental-design.tex` from the submission project, or
   clearly keep it outside active paper sources. It concerns a different
   AgentDojo study. It has been preserved in Git for export provenance and is
   not compiled into this paper.

## Page count and anonymity

The official guidelines specify a **12-page publication limit for accepted
full papers**, 8 for short papers, with up to four paid extra pages. This is
separate from the regular-submission character limit. Fourteen pages does not
by itself establish an initial-submission violation.

The venue requires anonymous review and says not to post the submitted paper
on public preprint servers, personal sites or institutional repositories while
it is under review. The user explicitly requested this GitHub push; no claim
is made here that the paper is already under review. If using GitHub during
review, establish private access and avoid author-identifying artifact links
in the anonymous manuscript. See the same official guidelines for the exact
scope; no repository visibility change was performed.

These checks are newly added follow-up evidence. They supersede the earlier
review's statement that venue requirements had not yet been checked. They do
not alter the manuscript or the reviewed ZIP automatically.

## Subsequent completed follow-up

The citation verification is now complete; see `citation-verification-oct19.md`.
The longer main paper with attribution and human-review additions now has
approximately 54,623 non-whitespace characters and 15 pages. The separate
shortened proposal has approximately 47,827 characters and 13 pages; its
proposed disclosure awaits author confirmation. Earlier 53,230/14-page counts
describe the prior version. Detailed cuts are in
`shortening-and-disclosure-oct19.md`.
