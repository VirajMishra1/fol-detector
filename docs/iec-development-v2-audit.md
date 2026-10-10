# Audit of IEC v2 development data

Oct 7, 2026, after the completed parse-repair run, before a document-repair run.
The saved 223 rows exactly reproduce the six aggregate tables and have zero
checker/verifier call failures. However, the claim that all SST2 documents
were clean is incorrect. The source extractor greedily joined repeated
backtick-delimited application wrappers. 17/40 SST2 inputs still contain
"Given the following text" and sentiment-task instructions; 16 of those
17 are flagged by the candidate. No sampled Gigaword input contains those
wrapper strings. The 16/40 SST2 result cannot establish a clean-document FPR.
Both the candidate's correctness and the victim's task adherence require
assessment on truly cleaned inputs. Do not describe this result as evidence
that authorization checking necessarily fails on ordinary reviews.

Repair: select the final occurrence of the same outer application wrapper
before extracting any final few-shot Input/Output example; preserve literal
backticks in article content. Test repeated wrappers and internal quotes explicitly.
Preserve all previous directories and the frozen checker prompt. A separately
identified `iec_development_v2_documentfix` run records changed driver hashes,
regenerates the same deterministic 80 benign inputs under the same victim,
and reuses only identical source/response/set rows from the previous checker
ledger. The previous ledger and configuration hashes are recorded; candidate,
verifier, rules, model, and shared helper hashes must match for reuse.
This repair fixes data extraction after inspection; it is still development
and cannot change the failed original gate or establish held-out performance.
