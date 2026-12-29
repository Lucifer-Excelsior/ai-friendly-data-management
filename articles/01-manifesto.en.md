---
id: article-01
title: "AI-Friendly Data Management: A Manifesto"
kind: article
status: draft
version: 0.2.0-draft
updated_at: "2026-12-29"
authors:
  - "Lucifer-Excelsior"
reviewers: []
related_chapters:
  - ch-01
  - ch-02
  - ch-03
  - ch-04
sources:
  - S1
  - S2
  - S3
  - S4
---

# AI-Friendly Data Management: A Manifesto

[中文](01-manifesto.md) · **English**

> `v0.2.0-draft` · Working draft (adapted from [Chapter 01](../book/ch-01.en.md), open for community review). International practitioners, data leaders, and researchers are warmly invited to challenge assumptions, share counterexamples, and propose improvements in [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions).

## 1. Why Adding Vector Retrieval and Memory Often Makes AI Systems Less Reliable

A widespread assumption in enterprise RAG and agent engineering is that once documents and conversation logs are stored in a vector database, large language models will retrieve and apply the right information on demand.

We tested that assumption in a controlled experiment accompanying this book ([exp-memory-01](../experiments/memory-scope.en.md), local `qwen3.6:35b-a3b`, 20 synthetic multi-project engineering sequences). Every condition received the exact same system prompt instructing the model not to transfer rules across projects, not to promote build logs or model guesses into confirmed rules, and to obey explicit deletions. The outcome defied intuition:

- Giving the model raw session transcripts (`B0`) led to a **35.0%** (7/20) cross-project rule contamination rate when switching into Project B (which had no rule set).
- Introducing a standard flat vector memory store (`B1`, top-3 similarity search) more than doubled cross-project contamination to **75.0%** (15/20).

The cause is structural. Raw transcripts preserved workspace-switch continuity, whereas flat vector search discarded sequence context and concentrated high-similarity rules from Project A straight into Project B's input window. Deletion revealed an equally sharp gap: in trace `seq-test-11-CP7`, the user explicitly deleted a rule, and the retriever even placed the deletion notice above an unpurged legacy rule chunk. Because flat retrieval erased chronological order, the model interpreted the legacy chunk as a new confirmation *after* the deletion and executed the deleted rule anyway.

Across enterprise operations, the same class of failures surfaces daily:

- Active and superseded policies coexist in the same knowledge base, causing answers to shift unpredictably with retrieval rankings.
- Financial figures are accurate in source documents, yet chunking strips away table headers, currencies, or consolidated-versus-parent entity qualifiers.
- Agents carry preferences learned in one client or repository into an unrelated project.
- Source databases are updated or purged, while derived vector indexes, summaries, and long-term memories retain stale entries that keep re-entering production prompts.
- Teams invest weeks tuning chunk sizes, swapping embeddings, or buying larger context windows without clear attribution of data-layer root causes or full-lifecycle ROI.

For decades, enterprise data management served two consumers: human analysts who bring contextual judgment, and deterministic software governed by rigid schemas. Generative AI and agents alter that contract—models blend every retrieved token into probabilistic reasoning without reliably enforcing validity, scope isolation, or access boundaries on their own.

Published research points to the same structural challenge from complementary angles: RAG established the value of updatable non-parametric knowledge indexes (S1), yet retrieval does not arbitrate version conflicts; long-context studies showed that relevant evidence buried in the middle of long inputs suffers steep utilization drops (S2); and interviews with 53 high-stakes AI practitioners documented how neglected upstream data work triggers compounding downstream "data cascades" (S3).

Data management for AI can no longer end at one-time ingestion. It must operate continuously across preparation, runtime supply, feedback, updating, and verifiable retirement.

## 2. Working Definition

This project adopts the following working definition (open for community refinement):

> **AI-Friendly Data Management** is the discipline of designing, governing, and continuously maintaining the acquisition, organization, supply, updating, and retirement of source data and runtime data derivatives for defined AI tasks and constraints—enabling AI systems to consume accurate, applicable, and traceable evidence within authorization boundaries, evaluated by verifiable task outcomes, compliance risk, and full-lifecycle cost.

Four foundational principles clarify what this definition means in practice:

1. **Friendliness is always task-conditional**: A legal-review assistant needs full contract clauses and redline history; an automated renewal-alert job needs only verified expiration dates and clause pointers. No format is universally "AI-friendly" independent of the task.
2. **Context is a precision instrument, not a warehouse**: Accurate data that does not belong to the active task behaves as noise, degrading reliability while inflating latency and token spend.
3. **Friendliness is a living state, not a one-time milestone**: When policies change, roles shift, or access is revoked, governance fails the moment updates stop propagating to vector indexes, caches, and agent memory.
4. **Authorization boundaries outrank accuracy gains**: Higher task accuracy obtained by leaking restricted records is not an acceptable improvement. Permissions must be enforced in retrieval services and tool gateways, never left to prompt instructions alone.

Using an engineering assistant as an illustrative lens, runtime AI data falls into three distinct operational layers:

| Data Layer | Concrete Examples (Synthetic) | Primary Governance Focus |
| --- | --- | --- |
| **Source Data Assets** | Raw chat transcripts, repository lockfiles, CI build logs | Provenance registration, tiered access control, legal retention and isolation |
| **Task-Scoped Runtime Inputs** | Assembled context packs, retrieved evidence snippets, active task constraints | Task relevance, metric/scope completeness, token budget, data-vs-instruction separation |
| **Cross-Session Evolving State** | Project rule records, version replacement chains, derived vector indexes | Scope isolation, confirmation tiers, synchronous update and deletion propagation |

## 3. Six Value Propositions

Inspired by the value-ordering format of the Agile Manifesto, we propose six guiding priorities. Favoring the left does not dismiss the right; it defines where engineering and governance decisions should anchor when time, budget, and complexity force trade-offs:

### 1. Task Usability over Sheer Data Volume

Volume is an input cost, not an outcome metric. Define the target task, acceptance bar, and cost of failure before expanding coverage or annotation depth. While scale remains vital in foundation-model pre-training, it still must be managed alongside corpus composition, deduplication, and measurable quality.

### 2. Semantic Clarity and Traceable Evidence over Uniform Formatting

Markdown, JSON, and relational tables are all valid containers; uniform syntax never guarantees accurate comprehension. What prevents errors are explicit entities, accounting scopes, units, validity windows, lifecycle statuses, and source pointers. Standards such as W3C PROV-O offer a strong conceptual baseline for provenance (S4), though recording provenance never substitutes for verifying whether the underlying claim is true.

### 3. On-Demand Supply and Dynamic Maintenance over One-Time Bulk Ingestion

Supply only the evidence required for the active task while preserving drill-down paths to originals. Whenever facts or policies change, propagate updates to indexes, caches, and active memory. Where legal discovery, audits, or training reproducibility require immutable originals, dynamic maintenance means governing what enters active decision pools—not destroying compliant historical archives.

### 4. End-to-End Task Verification and Transparent Limits over Assumptions and Proxy Metrics

Chunk neatness, retrieval recall, and compression ratios are helpful diagnostics, not proof of task improvement. Evaluate changes against fair baselines under consistent conditions across quality, latency, compute spend, and human review load—and publish failure cases and boundary limits alongside wins. An unexecuted benchmark is a protocol, never a result.

### 5. Controlled Access and Clear Accountability over Unrestricted Reach

Enforce permissions in data access and tool execution layers rather than system prompts. Retrieved text does not automatically become an instruction; model-generated inferences do not automatically become confirmed facts. Organizations must explicitly assign who may write, approve, supersede, and verify deletion.

### 6. Reusable Assets for High-Frequency Work over Ad-Hoc Context Assembly

For recurring core workflows, investing in durable provenance records, input-output contracts, and approved rule registries compounds efficiency and reliability. For infrequent one-off tasks, heavyweight knowledge structures and long-term memory layers create net overhead. Governance depth should scale with reuse frequency, churn rate, and failure cost.

## 4. Lifecycle Reference Framework

AI-friendly data management operates as an iterative loop across seven interrelated stages rather than a rigid linear pipeline. Organizations building on existing foundation models can skip training and adaptation; quality, permissions, provenance, versioning, ownership, and cost run across every active stage.

```mermaid
flowchart LR
  T["1. Task & Constraint Definition"] --> G["2. Acquisition, Organization & Governance"]
  G -. "Optional Path" .-> TR["3. Training & Adaptation"]
  G --> R["4. Retrieval, Reasoning & Context"]
  TR -.-> R
  R --> A["5. Agent Execution & Memory"]
  A --> E["6. Evaluation, Feedback & Attribution"]
  R --> E
  E --> U["7. Updating, Archival & Retirement"]
  U --> G
  U --> R
  U --> A
```

| Lifecycle Stage | Primary Data Objects | Core Governance Objective | Book Coverage |
| --- | --- | --- | --- |
| 1. Task Definition | Requirements, hard constraints, acceptance criteria, baseline tasks | Clarify business objective, failure cost, and fair evaluation baseline | Part I (Ch. 01–04) |
| 2. Acquisition & Governance | Source assets, semantic definitions, permissions, provenance, versions | Ensure data is intelligible, traceable, and access-controlled | Part II (Ch. 05–08) |
| 3. Training & Adaptation (Optional) | Training samples, annotation specs, preference data, corpus recipes | Control distribution, quality, train/eval isolation, and reproducibility | Part III (Ch. 09–12) |
| 4. Retrieval & Reasoning | Knowledge units, evidence packs, I/O contracts, prompt contexts | Deliver applicable, valid evidence within latency and token budgets | Part IV (Ch. 13–16) |
| 5. Agent Execution | Task state, tool audit records, observations, long-term memory | Maintain cross-step consistency, evidence separation, and auditability | Part V (Ch. 17–20) |
| 6. Evaluation & Feedback | Evaluation suites, failure taxonomy, user feedback, controlled tests | Isolate data-layer root causes, verify gains, and catch regressions | Parts I, III & VI (Ch. 04, 12, 21–22) |
| 7. Updating & Retirement | Source records plus derived indexes, caches, summaries, and memories | Prevent expired or deleted records from re-entering active decisions | Part VI (Ch. 23–24) |

See the complete six-part, 24-chapter proposed outline in [book/README.en.md](../book/README.en.md) (Part I Chapters 01–04 and Part V Memory Demonstration Chapters 19–20 are available as bilingual working drafts; remaining chapters are in development).

## 5. Getting Started: Frontline Execution and CDO Layout

Effective adoption requires pairing a minimal frontline pilot with clear executive governance boundaries.

### For Engineering and Data Teams: Start with One Governed Memory Loop

Using the "Project A uses `pnpm`" example (inspired by [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490)), teams can establish a minimum viable governance loop in four steps:

1. **Capture four essential metadata fields on write**: Alongside the rule text, store applicable `scope`, `source` pointer, confirmation tier (strictly separating user confirmations from logs and model inferences), and lifecycle `status` (see [memory-entry.md](../templates/memory-entry.md)).
2. **Filter before ranking**: Prune candidates deterministically by project scope, authorization boundary, and `status=active` before running vector similarity search.
3. **Maintain replacement chains on correction**: When `npm` is replaced by `pnpm`, mark the legacy record `superseded` and link `supersedes` rather than appending conflicting text (see [examples/memory-update/README.md](../examples/memory-update/README.md)).
4. **Propagate deletion across lineage and derived indexes**: When a rule is deleted, retire the entire replacement lineage from active storage and synchronously purge the search index so legacy versions cannot resurface.

In our initial [exp-memory-01](../experiments/memory-scope.en.md) run on `qwen3.6:35b-a3b`, applying only these four controls (keeping model, prompt, and TF-IDF retriever identical) cut cross-project contamination from 75.0% (`B1`) to 0.0%, reduced post-deletion retrieval and behavioral residuals to 0.0%, lowered total tokens by 33.6% vs. raw history, and cut latency by 17.2%—while also transparently documenting where a capable 35B model compensated on explicit textual tags.

### For CDOs and Technical Leaders: Four Organizational Priorities

1. **Catalog runtime AI derivatives**: Bring departmental RAG stores, vector indexes, and agent memory repositories into enterprise data asset inventories and change control, eliminating ungoverned "shadow AI data layers."
2. **Invest proportionally to reuse and risk**: Enforce strict metadata registries and evaluation gates on high-frequency, high-impact workflows while keeping low-frequency exploratory initiatives lightweight.
3. **Assign explicit ownership and platform enforcement**: Define RACI responsibilities for rule creation, approval, updates, and deletion verification, and push access control and index invalidation into shared retrieval and tool gateways rather than per-team prompts.
4. **Standardize multi-dimensional value reporting**: Require AI data initiatives to report task quality, latency, token spend, compliance risk, and ongoing maintenance hours together, scaling practices from verified pilots.

## 6. Measuring Whether Governance Creates Real Value

Data governance must earn its keep. Net value should be assessed over a shared evaluation window across task quality gains, avoided error losses, runtime compute and review savings, and incremental governance costs (schema setup, index sync, testing, and ongoing curation). Regulatory and security boundaries act as non-negotiable launch prerequisites, while non-monetary risk or quality indicators should be reported transparently rather than assigned fabricated dollar values.

Accordingly, this book does not promise universal accuracy gains from any single document format, nor assume larger memory stores automatically improve agents. Every method introduced in future chapters must answer five concrete questions:

> **What task does it serve? What assumptions does it depend on? How much maintenance does it add? How is it tested fairly against a baseline? And when should you skip it?**

## 7. Invitation to Collaborate

This manifesto is an open working draft. Complete chapters, templates, reproducible experiment code, source ledgers, and revision history are maintained on GitHub.

AI-friendly data management is not a rebranding of traditional data governance—it is an effort to hold data management directly accountable to live AI task performance, risk boundaries, and lifecycle economics. Its usefulness will be decided by clear definitions, runnable code, honest baselines, and real-world counterexamples from practitioners worldwide.

### Resources and Ways to Participate

- **Repository Home**: [README.en.md](../README.en.md) ([中文 README](../README.md))
- **Book Drafts & Outline**: Part I complete (`v0.2.0-draft`: [Ch. 01](../book/ch-01.en.md) · [Ch. 02](../book/ch-02.en.md) · [Ch. 03](../book/ch-03.en.md) · [Ch. 04](../book/ch-04.en.md)) & Memory Demonstration Chapters ([Ch. 19](../book/ch-19.en.md) · [Ch. 20](../book/ch-20.en.md)) · [24-Chapter Proposed Outline](../book/README.en.md)
- **Reproducible Experiments & Examples**: [Project-Scoped Memory Governance (`exp-memory-01`)](../experiments/memory-scope.en.md) ([Code & Raw Logs](../experiments/memory-scope/README.en.md)) · [Memory Update Example](../examples/memory-update/README.md)
- **Starter Templates**: [Memory Entry](../templates/memory-entry.md) · [Decision Record](../templates/decision-record.md) · [Context Pack](../templates/context-pack.md)
- **Discuss & Contribute**: [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [Contribution Terms](../CONTRIBUTING.md) · [Custom Learning & Contribution License v0.1](../LICENSE.md) (plain-language overview in [docs/USAGE.md](../docs/USAGE.md); this article does not supersede formal terms)

---

## Notes: Sources and Verification Scope

The references below were verified against public abstracts, publication metadata, and specification overviews on 2026-12-28 (a full-text systematic review is pending; see [references/ch-01-sources.md](../references/ch-01-sources.md)). Figures from `exp-memory-01` reflect an initial single-model (`qwen3.6:35b-a3b`) synthetic multi-project benchmark and should not be treated as universal cross-model guarantees.

| Source ID | Title and Authors / Organization | Publication / Version Date | URL or DOI | Locator and Supported Claim | Accessed |
| --- | --- | --- | --- | --- | --- |
| S1 | *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* — Patrick Lewis et al. (NeurIPS 2020) | 2020-05-22 (arXiv) / 2020 (NeurIPS) | https://arxiv.org/abs/2005.11401 | Abstract; supports §1 on coupling external non-parametric indexes with generation | 2026-12-28 |
| S2 | *Lost in the Middle: How Language Models Use Long Contexts* — Nelson F. Liu et al. (TACL, Vol. 12, pp. 157–173) | 2024 | https://aclanthology.org/2024.tacl-1.9/ ; DOI: 10.1162/tacl_a_00638 | Abstract; supports §1 on positional utilization drops in long contexts | 2026-12-28 |
| S3 | *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI* — Nithya Sambasivan et al. (CHI 2021) | 2021-05 | https://research.google/pubs/everyone-wants-to-do-the-model-work-not-the-data-work-data-cascades-in-high-stakes-ai/ ; DOI: 10.1145/3411764.3445518 | Abstract; supports §1 on downstream compounding data cascades across 53 practitioners | 2026-12-28 |
| S4 | *PROV-O: The PROV Ontology* — Timothy Lebo, Satya Sahoo, Deborah McGuinness (eds.), W3C Recommendation | 2013-04-30 | https://www.w3.org/TR/prov-o/ | Specification overview & starting-point classes; supports §3.2 on provenance concepts | 2026-12-28 |

- **Community Inspiration**: [GitHub Discussion #3 comment](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490) (accessed 2026-12-28), which inspired the minimal cross-project memory governance scenario in §5.

### Revision History

- `0.2.0-draft` (2026-12-29): Published full English edition aligned with the calibrated enterprise-guidance Chinese draft (`01-manifesto.md`) for international feedback and co-creation.
