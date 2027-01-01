# Book Outline and Writing Scope

[中文](README.md) · **English**

> Status: **`v2.0.0-rc1` Bilingual Bestseller Book-Edition Release Candidate.** **All 24 of 24 chapters across all six parts**, together with the Manifesto, in **both Chinese and English (50 / 50 book-edition files)** have been transformed into narrative bestseller book prose with 100% ZH↔EN structural parity, zero technical-documentation chrome, dual-audience `[Engineering Note]` / `[Decision Notes for Leaders]` layering, executive fast-track cues, `[1]..[n]` print-style endnotes, and live-verified Python/SQL/JSON engineering blocks. Together with three canonical Appendices (A / B / C), Benchmark Suite Overview, and 5 clean dual-model experiments (**68 bilingual core documents**, `status: reviewed`), the edition is backed by **18 `v1.0` production starter templates**, **6,597 real local calls** (6,891 archived JSONL rows + 42 archived online LLM summaries), 24 verified primary-source ledgers (0 unread paid ISO/IEC standards), and Dual-Track Legal Boundary planning drafts (`LICENSE.md` v0.1 remains unchanged pending maintainer and publisher legal sign-off).

This book addresses one central question for practitioners and data leaders alike: **How should organizations organize, supply, update, and retire data and its runtime derivatives so AI systems deliver verifiable task performance, controlled risk, and reasonable lifecycle cost?**

The outline serves both frontline practitioners (model developers, AI application engineers, data specialists, product teams) and executive decision-makers (CDOs, CTOs, governance owners). Teams building on off-the-shelf foundation models can skip the training and adaptation chapters in Part III (Chapters 09–11)—while still completing Chapter 12 on evaluation datasets—and follow a complete operational path across retrieval, reasoning, agents, memory, and retirement.

## Part I: Definitions, Principles, and Reference Framework

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 01 | [Start from the Task: What Is AI-Friendly Data Management?](ch-01.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-01.md))* | Who is "friendliness" for, under what task and constraints, and how does it connect to existing governance? | Working definition, conceptual boundaries, task & data requirements sheet, practitioner/CDO rollout guide |
| 02 | [Manifesto and Core Operating Principles](ch-02.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-02.md))* | How do value priorities translate into actionable, inspectable engineering and governance rules? | Inspectable P1–P6 rules, conflict adjudication tree, CI/CD waiver gate, counterexamples |
| 03 | [Full-Lifecycle Reference Framework](ch-03.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-03.md))* | How does data flow across training, inference, and agent loops—and get updated and retired afterward? | 7-stage lifecycle model, cross-stage state transitions, Master 5-role enterprise RACI matrix |
| 04 | [Evaluating AI-Friendliness](ch-04.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-04.md))* | How do we jointly measure task quality, latency, total cost, risk, and maintenance burden? | 5-dimensional metric catalog, fair baseline rules, runnable bootstrap code, three-ledger scorecard |

## Part II: Data Acquisition, Organization, and Governance

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 05 | [Data Acquisition and Provenance Registration](ch-05.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-05.md))* | How do business, public, and human-curated inputs preserve source, usage terms, and applicability? | Provenance registry template, ingestion log, onboarding checklist |
| 06 | [Semantics and Structure for Comprehension and Use](ch-06.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-06.md))* | How should entities, relations, terminology, scopes, rules, and exceptions be represented for reliable citation? | Document vs. structured comparisons, semantic spec template, structuring principles |
| 07 | [Multimodal Linking and Alignment](ch-07.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-07.md))* | How do text, images, audio, video, and time-series data retain shared identifiers, spatial coordinates, and timestamps? | Multimodal linkage examples, alignment records, quality checks |
| 08 | [Runtime Data Governance](ch-08.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-08.md))* | How do quality, permissions, lineage, and versions stay synchronized across source data and derivatives? | Governance checklist, change-impact log, permission & ownership patterns |

## Part III: Training, Adaptation, and Evaluation Data

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 09 | [Data Preparation for Pre-Training and Continued Pre-Training](ch-09.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-09.md))* | How do teams govern corpus composition, deduplication, quality filtering, and auditable data recipes? | Corpus recipe spec, filtering/dedup workflow, dataset version log |
| 10 | [Data Design for SFT and Task Adaptation](ch-10.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-10.md))* | How are real business workflows turned into stable, inspectable training examples? | Task sample templates, annotation guidelines, positive/negative checks |
| 11 | [Preference, Feedback, and Synthetic Training Data](ch-11.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-11.md))* | How do we govern preference criteria and synthesis pipelines so errors and biases are not amplified? | Preference log template, synthesis acceptance record, human review design |
| 12 | [Building and Maintaining Evaluation Datasets](ch-12.en.md) *(v2.0.0-rc1 bestseller · mandatory for all paths · [中文](ch-12.md))* | How do we cover real tasks, prevent train/eval leakage, and keep benchmarks valid over time? | Eval set spec, 4-layer decontamination & `split_lock_group`, lineage sync & freeze rules |

Chapter 12 focuses on building and governing evaluation datasets as assets; Chapter 04 covers general metrics and comparison methodology; Chapter 22 covers rollout validation and regression decisions.

## Part IV: Retrieval, Reasoning, and Context Management

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 13 | [Knowledge Preparation for Retrieval](ch-13.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-13.md))* | How do raw materials become searchable, locatable, updatable knowledge units? | Parsing/chunking examples, knowledge-unit schema, source-anchor & update patterns |
| 14 | [Task-Oriented Retrieval and Evidence Supply](ch-14.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-14.md))* | How should query formulation, deterministic filtering, ranking, and evidence packaging serve the active task? | Retrieval diagnostic checklist, evidence pack examples, coverage & relevance checks |
| 15 | [Inference Inputs, Outputs, and Data Contracts](ch-15.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-15.md))* | How do we specify input semantics, hard constraints, and strict output schemas—and catch conflicts or missing data? | 4-zone envelope, Draft 2020-12 output schema, two-stage validation & exception checklist |
| 16 | [Context Selection, Assembly, and Compression](ch-16.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-16.md))* | Within a bounded budget, what belongs in context, in what order, and how should it be updated or compressed? | Context pack checklist, 5-slot budget patterns, runtime extraction & fidelity checks |

## Part V: Agents and Layered Memory

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 17 | [Agent Task State and Collaboration Data](ch-17.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-17.md))* | How should goals, plans, progress, dependencies, and handoffs be structured for sustained execution? | Task state schema, handoff records, multi-agent boundary & conflict examples |
| 18 | [Tool Calls, Observations, and Execution Logs](ch-18.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-18.md))* | How are tool inputs, outputs, side effects, and failures recorded and verified? | Tool data contracts, deterministic calculation & auditable execution logs, anomaly checklist |
| 19 | [Memory Content and Layered Organization](ch-19.en.md) *(v2.0.0-rc1 flagship · [中文](ch-19.md))* | What merits retention, and how should facts, preferences, events, lessons, and working state be separated? | Memory taxonomy & flexible layering patterns, Markdown/structured schemas, access scoping |
| 20 | [Memory Writing, Updating, Conflict Resolution, and Forgetting](ch-20.en.md) *(v2.0.0-rc1 flagship · [中文](ch-20.md))* | How does new information enter memory, and how are outdated entries superseded, resolved, or removed? | Lifecycle state machine, deterministic conflict arbitration, lineage-aware deletion & `exp-memory-01` forensics |

Layered memory is studied as an architectural pattern without prescribing a fixed number of layers or a single storage format. Authority and access rules must always remain separated from ordinary memory content.

## Part VI: Continuous Improvement, Retirement, and Organizational Rollout

| Ch. | Proposed Chapter Title | Core Question Addressed | Planned Deliverables |
| --- | --- | --- | --- |
| 21 | [From Runtime Logs to Improvement Feedback](ch-21.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-21.md))* | How do teams trace failures, user feedback, and execution logs back to fixable data defects? | Failure taxonomy, feedback records, root-cause attribution & review workflow |
| 22 | [Continuous Improvement and Change Verification](ch-22.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-22.md))* | How do teams prioritize changes, verify net gains fairly, and roll back regressions? | Experiment logs, Gate-First adjudication, version comparisons, release & rollback checklists |
| 23 | [Data Updating, Archival, and Retirement](ch-23.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-23.md))* | When data or policies expire, how are originals, indexes, caches, memories, and other derivatives handled and verified? | 7-layer dependency inventory, 5-step purge, KMS certificates, DR replay & 5-role RACI |
| 24 | [From Individual Practice to Enterprise Rollout](ch-24.en.md) *(v2.0.0-rc1 bestseller · [中文](ch-24.md))* | How do organizations prioritize pilots, assign ownership, and embed AI-friendly data management into daily operations? | 3-stage rollout staircase, 3-scale 5-role RACI, 4-level rubric, 12-month three-ledger ROI model |

Chapter 20 covers day-to-day maintenance of memory entries; Chapter 23 covers cross-system retirement and removal verification across all derivatives. For data already incorporated into model weights, Chapter 23 addresses practical governance boundaries explicitly—deleting source files must never be conflated with model unlearning.

## Canonical Appendices (Appendices A / B / C)

| Appendix | Title & Review Status | Core Scope & Purpose |
| --- | --- | --- |
| Appendix A | [Core Glossary and Acronym Reference](appendix-a-glossary.en.md) *(v1.0.0-rc1 reviewed · [中文](appendix-a-glossary.md))* | Unified definitions, bilingual canonical terms, acronyms, and retired-alias guards |
| Appendix B | [Canonical Metadata Contract and Reusable Template Index](appendix-b-metadata-contract.en.md) *(v1.0.0-rc1 reviewed · [中文](appendix-b-metadata-contract.md))* | 18-field `BaseEnvelope` shared contract and catalog of all [18 `v1.0` starter templates](../templates/README.md) |
| Appendix C | [Unified Bibliography and Regulatory Standards Index (GB/T 7714-2015)](appendix-c-references.en.md) *(v1.0.0-rc1 reviewed · [中文](appendix-c-references.md))* | GB/T 7714-2015 bibliography covering public papers, China's 4 core data/AI statutes, GB/T 35273-2020, and NIST/OWASP/W3C/OpenLineage/OpenTelemetry open standards (0 unread paid ISO/IEC standards) |

## Suggested Reading Paths & Feedback

- **Executive / Full Overview**: Start with Part I ([Chapters 01](ch-01.en.md)–[04](ch-04.en.md) and the [Manifesto](../articles/01-manifesto.en.md)), then review [Chapter 24](ch-24.en.md) and Appendices A/B/C.
- **Enterprise QA & RAG Systems**: Focus on Part II ([Ch. 05](ch-05.en.md)–[08](ch-08.en.md)) and Part IV ([Ch. 13](ch-13.en.md)–[16](ch-16.en.md)), paired with [Chapter 04](ch-04.en.md), [21](ch-21.en.md), and [22](ch-22.en.md).
- **Long-Running Agents**: Focus on Part IV ([Ch. 13](ch-13.en.md)–[16](ch-16.en.md)), Part V ([Ch. 17](ch-17.en.md)–[20](ch-20.en.md)), Part VI ([Ch. 21](ch-21.en.md)–[24](ch-24.en.md)), plus [exp-memory-01](../experiments/memory-scope.en.md).
- **Training & Evaluation Pipelines**: Focus on Part II ([Ch. 05](ch-05.en.md)–[08](ch-08.en.md)) and Part III ([Ch. 09](ch-09.en.md)–[12](ch-12.en.md)), paired with [Chapter 04](ch-04.en.md), [22](ch-22.en.md), and [23](ch-23.en.md).

Suggestions on chapter ordering, missing enterprise topics, or counterexamples are very welcome in [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) or via [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues). For the Dual-Track Legal Boundary planning drafts ahead of print publication, see [docs/PUBLISHING_BIFURCATION_PLAN.md](../docs/PUBLISHING_BIFURCATION_PLAN.md) (`LICENSE.md` v0.1 remains unchanged).
