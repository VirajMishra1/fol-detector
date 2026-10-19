# Citation verification — October 19, 2026

## Scope and result

Checked **all 32 original bibliography entries** against primary paper,
publisher, author-repository or model/dataset records. Also checked the four
added entries for the two exact embedding checkpoints and two AI tools.
Examined the source passages supporting the paper's specific method and
adaptive-evaluation descriptions. No fabricated paper was identified.
This is a bibliographic and claim-support review, not a replication of the
cited experiments or an endorsement of their conclusions.

Publisher pages were preferred for published versions. ACM pages returned
403, and IEEE's page did not expose full metadata. For three affected
conference entries, publisher-deposited Crossref DOI records supplied the
metadata; compact receipts are stored in `citation-metadata/`. The arXiv
papers supplied independent author/title and substantive-method checks.

## Corrections applied

- MiniLM now cites its architecture paper and the exact
  `sentence-transformers/all-MiniLM-L6-v2` card as well as Sentence-BERT.
  Sentence-BERT alone is insufficient attribution for the specific checkpoint.
- Added the exact `BAAI/bge-large-en-v1.5` model card alongside C-Pack.
- Activated the existing Alpaca citation beside the description of harmless
  controls. They are a separately sampled corpus, not competition controls.
- Added a relevant citation to the previously uncited surface-heuristics
  study beside the discussion of shortcuts in supervised defenses.
- Replaced the broad “evasive rewrites” characterization of Rahman/Alouani
  with optimized suffixes against activation-based detectors. Their attack is
  not the same protocol as this paper's natural-language rewrite search.
- Added primary-source URLs throughout the bibliography and protected method
  names against apalike lowercasing. Removed escaped literal braces around
  StruQ/LLM in two titles. These URLs need not all print under the current
  bibliography style; they remain available in the source.
- Changed HackAPrompt's last-author given name to Jordan, matching the ACL
  publisher citation. Expanded Neil Zhenqiang Gong where the paper text
  provides the fuller name. No first-author reordering was warranted.
- Added a tool reference used by the proposed disclosure in the shortened
  draft. It is an assistance-tool citation, not research evidence. Its 2026
  year indicates this use/access, not ChatGPT's original release.

## Entry-by-entry record

“Confirmed” below covers the identity and retained bibliographic facts;
claims checked are identified in the last column. First arXiv submission
years are retained where the entry cites a preprint, even if it has a later
revision. Conference publication years are used for proceedings entries.

| Key | Primary source | Verification and use |
|---|---|---|
| `perez2022ignore` | [arXiv 2211.09527](https://arxiv.org/abs/2211.09527) | Perez/Ribeiro, 2022; goal hijacking and prompt leaking support early direct-attack background. |
| `greshake2023not` | [ACM DOI](https://doi.org/10.1145/3605764.3623985), [arXiv](https://arxiv.org/abs/2302.12173) | Six authors, AISec 2023, 79–90 confirmed by ACM-deposited metadata; indirect content attacks supported. A search snippet suggesting different author order was not corroborated; Greshake remains first. |
| `liu2023prompt` | [arXiv 2306.05499](https://arxiv.org/abs/2306.05499) | Title, initial year and listed authors confirmed; HouYi/application compromise supports background. Truncated bibliography author list uses `others`. |
| `liu2024formalizing` | [USENIX](https://www.usenix.org/conference/usenixsecurity24/presentation/liu-yupei) | Five authors, 2024, 1831–1847; task-data injection and Open-Prompt-Injection supported. Original publication's seven-task coverage is distinct from this repo's six evaluated tasks. |
| `schulhoff2023ignore` | [ACL](https://aclanthology.org/2023.emnlp-main.302/) | Ten authors, 2023, 4945–4977; competition origin confirmed. The paper does not source Alpaca controls to this work. |
| `zhan2024injecagent` | [ACL](https://aclanthology.org/2024.findings-acl.624/) | Four authors, 2024, 10471–10506; 1,054 tool-integrated attack cases and harm/exfiltration categories supported. This study evaluates attack text, not its original full agent protocol. |
| `li2025piguard` | [ACL](https://aclanthology.org/2025.acl-long.1468/) | Four authors, 2025, 30420–30437; trigger-word over-defense and 339-item NotInject supported. |
| `wang2025promptsleuth` | [arXiv](https://arxiv.org/abs/2508.20890), [method text](https://arxiv.org/html/2508.20890v2) | Three authors, 2025; task summaries and conceptual task-relationship graph verified. A local Qwen port is not the original hosted system. |
| `kang2025mitigating` | [arXiv](https://arxiv.org/abs/2512.00966), [full text](https://arxiv.org/html/2512.00966v1) | Six authors, 2025; IntentGuard instruction elicitation, origin tracing, adaptive evaluation, IoU tracing accuracy and intent-versus-execution quality analysis verified. |
| `jia2026alignsentinel` | [arXiv](https://arxiv.org/abs/2602.13597), [full text](https://arxiv.org/html/2602.13597v2) | Five authors, 2026; attention features and three classes supported. Adaptive subsection explicitly optimizes target response and detector confidence together. |
| `jia2025task` | [ACL](https://aclanthology.org/2025.acl-long.1435/) | Four authors, 2025, 29680–29697; instruction/tool-call contribution to user goal and AgentDojo evaluation supported. |
| `zou2025pishield` | [arXiv](https://arxiv.org/abs/2510.14005), [full text](https://arxiv.org/html/2510.14005v3) | Six authors, first submitted 2025; residual-stream features plus linear classifier verified. |
| `chen2025struq` | [USENIX](https://www.usenix.org/conference/usenixsecurity25/presentation/chen-sizhe) | Four authors, 2025, 2383–2400; structured query front end plus specialized model training verified. |
| `liu2025datasentinel` | [IEEE DOI](https://doi.org/10.1109/SP61157.2025.00250), [arXiv](https://arxiv.org/abs/2504.11358) | Five authors, SP 2025, 2190–2208 confirmed by IEEE-deposited metadata; minimax training against adaptive injections supported by author abstract. |
| `shi2025promptarmor` | [arXiv](https://arxiv.org/abs/2507.15219) | Listed leading authors, title and 2025 verified; prompts an off-the-shelf LLM to detect/remove injection. Remaining authors are represented by `others`. |
| `akinrele2026prompt` | [PMLR](https://proceedings.mlr.press/v348/akinrele26a.html) | Two authors, UK AI 2026, volume 348, 12–30 confirmed; regime dependence and threshold-sensitive deployment supported. |
| `fomin2026benchmarks` | [arXiv](https://arxiv.org/abs/2602.14161) | Max Fomin, 2026; held-out-dataset distribution shift supported. |
| `li2026defenses` | [ACL](https://aclanthology.org/2026.acl-long.502/) | Seven authors, 2026, 10970–10987; supervised defenses' surface heuristics supported. Previously present but uncited. |
| `nasr2026attacker` | [USENIX](https://www.usenix.org/conference/usenixsecurity26/presentation/nasr) | Listed leading authors, 2026, 1467–1486 confirmed; adaptive optimization defeats fixed-benchmark defenses. Uses conference year rather than 2025 preprint year. |
| `zhan2025adaptive` | [ACL](https://aclanthology.org/2025.findings-naacl.395/) | Four authors, 2025, 7116–7132; adaptive attacks against agent defenses supported. |
| `rahman2026bypassing` | [arXiv record](https://arxiv.org/abs/2602.00750), [full text](https://arxiv.org/html/2602.00750v2) | Record lists Md Jahedur Rahman/Ihsen Alouani; HTML renders first author JR Jahed. Retain official record identity rather than silently reconciling aliases. Optimized multi-probe suffix attack verified. |
| `geng2026piarena` | [ACL](https://aclanthology.org/2026.acl-long.1533/) | Five authors, 2026, 33170–33192; dynamic strategy-based optimization using defense feedback supported. |
| `anthropic2026sonnet55` | [Anthropic](https://www.anthropic.com/claude-sonnet-5-5) | Product identity and September 28, 2026 release date confirmed. Actual attacker identity is separately bound to the local run receipts, not inferred from this page. |
| `deepset_prompt_injections` | [Dataset card](https://huggingface.co/datasets/deepset/prompt-injections), [API](https://huggingface.co/api/datasets/deepset/prompt-injections) | Dataset identity, 546-row training split and 2023 repository date confirmed. Local attack/harmless counts come from saved data, not a generic paper citation. |
| `lee2026beyond` | [arXiv](https://arxiv.org/abs/2609.05535) | Lee/Choi, 2026; separates verdict, visual evidence localization and counterfactual responsiveness. Supports the motivation for an evidence audit, not identity of our text-deletion protocol. |
| `protect2024deberta` | [Model card](https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2) | ProtectAI model identity and 2024 citation supported. Added direct URL. Model-card scores do not substitute for this study's results. |
| `reimers2019sentence` | [ACL](https://aclanthology.org/D19-1410/) | Reimers/Gurevych, 2019, 3982–3992; Siamese/triplet sentence embeddings supported. Retained alongside specific MiniLM attribution. |
| `xiao2024c` | [ACM DOI](https://doi.org/10.1145/3626772.3657878), [arXiv](https://arxiv.org/abs/2309.07597) | Six authors, SIGIR 2024, 641–649 confirmed via ACM-deposited metadata. The English models are also discussed; title's Chinese focus does not make the English checkpoint a mismatch. |
| `meta_prompt_guard_86m` | [Meta card](https://huggingface.co/meta-llama/Prompt-Guard-86M), [API](https://huggingface.co/api/models/meta-llama/Prompt-Guard-86M) | Identity and 2024 repository date confirmed. User-dialogue jailbreak scoring versus stricter third-party injection+jailbreak guidance verified. |
| `qwen25_technical_report` | [arXiv](https://arxiv.org/abs/2412.15115) | Listed leading authors and initial 2024 year confirmed; 2025 revision does not require changing the preprint's initial year. Exact experimental checkpoint is specified separately in Methods. |
| `wang2020minilm` | [NeurIPS](https://proceedings.neurips.cc/paper/2020/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html) | Six authors, 2020, volume 33, 5776–5788 confirmed with official downloadable BibTeX. |
| `taori2023alpaca` | [Author repository](https://github.com/tatsu-lab/stanford_alpaca) | Eight authors and 2023 confirmed from repository citation; now cited where controls are described. |
| `minilm_l6_model` (added) | [Model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [API](https://huggingface.co/api/models/sentence-transformers/all-MiniLM-L6-v2) | Exact checkpoint, contrastive sentence-embedding use and 256-wordpiece default truncation verified. Citation year 2022 is repository creation year, not a claim about first publication of the architecture. |
| `bge_large_model` (added) | [Model card](https://huggingface.co/BAAI/bge-large-en-v1.5), [API](https://huggingface.co/api/models/BAAI/bge-large-en-v1.5) | English v1.5 checkpoint and 2023 repository date verified; paper citation and model identity are both retained. |
| `openai_codex` (added) | [OpenAI Codex](https://openai.com/codex/) | Tool identity checked; citation year describes use/access, not original release or an exact model version. |
| `openai_chatgpt` (added) | [ChatGPT](https://chatgpt.com/) | Tool reference for the proposed disclosure only; not a claim about an exact version or release year. |

## Limits that remain author responsibilities

The bibliography pass is finished at the stated scope. Some preprint metadata
and rendered author names differ as documented above; no unsupported identity
change was made. Shortened/truncated author lists are legitimate `others`
entries, not a claim that the listed authors are exhaustive.

A primary-source literature audit does not establish the provenance of an
unrelated file or certify that all AI-assisted passages have been identified.
Authors still need to confirm the proposed disclosure's factual scope and
its placement/citations under the target submission rules.

## Claude Code disclosure addition

Added `anthropic_claude_code` after the author's explicit request to include
Claude Code in the assistance disclosure. Tool identity and URL were checked
against [Anthropic's official Claude Code page](https://claude.com/product/claude-code).
The 2026 year records use/access, not the release year or an exact model version.
This brings the bibliography to 37 cited entries; the experimental Claude
Sonnet model remains a separate reference.
