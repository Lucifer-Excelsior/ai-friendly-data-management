---
id: article-01
title: "AI-Friendly Data Management: A Manifesto"
kind: article
status: reviewed
version: "1.0.0-draft"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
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

> `v1.0.0-draft` Chief-Editor Reviewed. This manifesto distills the core position of *AI-Friendly Data Management* across all six parts, 24 chapters, and three authoritative appendices ([Appendix A: Core Glossary](../book/appendix-a-glossary.en.md) · [Appendix B: Metadata Contract](../book/appendix-b-metadata-contract.en.md) · [Appendix C: Unified Bibliography & Standards](../book/appendix-c-references.en.md)). It is maintained openly on GitHub and has not yet been published to external media accounts. All empirical figures come from the companion five-experiment suite ([AFDM Empirical Suite](../experiments/BENCHMARK_SUITE.en.md): **6,597** real local inferences / **6,891** archived JSONL evaluation rows + **42** archived online LLM summaries across `qwen3.6:35b-a3b`, `qwen2.5:7b`, and `bge-m3`); findings apply to synthetic corpora and two local Qwen-family models rather than universal cross-model guarantees. Cross-family replications and production counterexamples are welcome in [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions).

## 1. Why Adding a Vector Store and Long-Term Memory Often Causes More Errors

In November 2022, passenger Jake Moffatt visited Air Canada's website after his grandmother passed away and asked its automated chatbot about bereavement fares. The bot told him he could purchase a regular-fare ticket and apply retroactively for a discounted rate within 90 days of ticket issuance; Air Canada's actual published policy explicitly prohibited retroactive bereavement claims. When Moffatt requested the refund, Air Canada refused—and argued before the tribunal that its chatbot was a "separate legal entity that is responsible for its own actions." In February 2024, the British Columbia Civil Resolution Tribunal rejected that defense in ***Moffatt v. Air Canada* (2024 BCCRT 149)**, holding Air Canada liable for negligent misrepresentation and awarding **$812.02 CAD** in damages and fees.

That ruling exposed a myth repeated across enterprise AI rollouts: the airline's policy was written accurately in black and white, yet decoupling runtime data supply from authoritative policy turns even fluent assistants into real legal and financial liabilities. Many teams building Retrieval-Augmented Generation (RAG) apps and agents assume that indexing documents into a vector database and writing strict system prompts will keep answers accurate. Controlled experiments show the exact opposite.

Across our five reproducible companion benchmarks ([AFDM Empirical Suite](../experiments/BENCHMARK_SUITE.en.md)), we locked identical system prompts and zero-repair validators across `qwen3.6:35b-a3b`, `qwen2.5:7b`, and `bge-m3` dense retrieval, logging **6,597** real local inferences (**6,891** archived evaluation rows + **42** archived online generic LLM summaries). In the multi-project memory benchmark [exp-memory-01](../experiments/memory-scope.en.md), the system prompt stated three explicit rules: never carry rules across projects, never promote logs or guesses into confirmed rules, and always honor deletions. The measured outcomes defied intuition (brackets show sequence-clustered 95% confidence intervals):

- **Raw session transcript (`B0`)**: Switching to Project B (which had no rules set) caused the 35B model to misapply Project A's rule **35.0%** of the time (7/20, `[15.0, 55.0]`).
- **Flat vector search (`B1`, top-3 by similarity)**: Cross-project contamination more than doubled to **75.0%** (15/20, `[55.0, 95.0]`).

The mechanism is plain. Raw transcripts at least kept the chronological sequence cue of switching projects, while flat vector search ranked purely by surface similarity and packed Project A's active rules straight into Project B's prompt. Deletion exposed the fracture even more sharply: in trace `seq-test-11-CP7`, the user explicitly deleted Project A's rule and the retriever ranked that deletion command first, yet left an unpurged rule snippet in second place. Stripped of timeline order, the model read the leftover snippet as a fresh confirmation *after* deletion and obeyed the revoked rule. On natural-language Chinese logs with the 7B model, `B1`'s post-deletion behavioral residual climbed to **80.0%** (16/20).

Cross-referencing all five experiments across 35B and 7B models reveals three empirical laws that go well beyond isolated bugs:

1. **Strong-model masking shatters on 7B**: Turning off confirmation filtering (`exp-memory-01 v2` `G1-no-confirm`) stayed at `0.0%` behavioral error on 35B yet jumped to **40.0%** (Chinese) and **87.5%** (English) on 7B. In [exp-rag-02](../experiments/rag-structure.en.md), unfiltered confidential appendices leaked **0.0%** behaviorally on 35B yet breached the prompt **33.3%** (2/6) of the time on 7B. In [exp-contract-03](../experiments/io-contract-security.en.md), missing-evidence abstention held at `100.0%` on 35B yet collapsed to **0.0%** on 7B.
2. **Structural destruction and deletion leftovers defeat even 35B**: Fixed-window chunking (`B1`) in `exp-rag-02` pulled 35B overall accuracy down to **81.2%**, with both table metrics and version-scope queries dropping to **66.7%**. In [exp-context-04 v2](../experiments/context-budget.en.md), fair 4,000-character truncation collapsed 35B to **0.0%** on `high_10k` (**42.9%** overall), while real online `qwen2.5:7b` summarization dropped 35B to **61.9%** and **0.0%** citation while burning **4,834** tokens end-to-end. In `exp-memory-01`, skipping history-chain deletion (`G1-no-delete-prop`) or leaving stale vector indexes behind (`F1-stale-index`) triggered **100.0%** behavioral residuals even on 35B.
3. **Governed 7B beats ungoverned 35B on retrieval/filtering tasks—with honest reasoning limits and a 28%–56% safety tax**: With data-layer filters in place, `7B + G1` hit **100.0%** in `exp-memory-01 v2` (beating `35B + B1` at `96.4%`) and `7B + C2` scored **95.8%** (`940` tokens, zero leaks) in [exp-eval-05 v2](../experiments/eval-gate-leakage.en.md), beating `35B + C1` (`85.4%`, `1,255` tokens, `100.0%` retrieval confidential/deleted leaks). Meanwhile, after removing pre-written cheat sheets in `exp-context-04 v2`, 35B `G1` reached **95.2%** (**-83.6%** tokens) while 7B `G1` scored **76.2%**—holding parity with middle-stuffed 7B (`78.6%`) at **-84.4%** tokens while honestly marking that context governance does not replace 35B multi-step arithmetic capacity or deterministic tools ([Chapter 18](../book/ch-18.en.md)). Governance is not free either: intact tables added ~**28%** total tokens in `exp-rag-02` (+27.7% on 35B, +28.8% on 7B), and four-zone envelopes added **47%–56%** total tokens in `exp-contract-03` (+47.3% on 7B, +56.3% on 35B).

The root shift is simple: enterprise data now serves a probabilistic consumer. For decades, data served human analysts who understood business context and deterministic software bound to rigid schemas. Large language models fold every token in the window into statistical reasoning without enforcing effective dates, scope boundaries, or access controls on behalf of storage. Published literature confirms the gap from three directions: RAG separates external knowledge updates from model weights (S1) but leaves version conflict unresolved; long-context benchmarks show sharp utilization decay when key facts sit mid-prompt (S2); and interviews with 53 high-stakes AI practitioners document how neglected upstream data flaws snowball into downstream "data cascades" (S3). Managing data for AI can no longer end at one-time ingestion—it must govern preparation, runtime supply, live evolution, and verified retirement end to end.

## 2. Working Definition: What Is AI-Friendly Data Management?

"AI-friendly" never means forcing every document into one universal file format; it means guaranteeing that AI systems reliably draw on valid, task-relevant evidence strictly inside authorized permissions. Governance covers both original sources and runtime derivatives—chunks, vector indexes, context packs, and agent memory. This book adopts the following working definition:

> **AI-Friendly Data Management** designs and continuously governs both source data and runtime data derivatives around explicit AI tasks and constraints. It spans acquisition, organization, supply, updating, and retirement so AI systems accurately understand and apply valid evidence within authorized boundaries. Success is measured jointly by verifiable task performance, compliance risk, and full-lifecycle cost.

Putting this definition to work rests on four standards:

1. **No task, no friendliness**: Legal contract review demands full clauses and revision markup history; a renewal alert needs only a verified expiration date and source anchor. Optimal supply changes with the task.
2. **Right data beats more data**: Even an accurate record becomes noise when it sits outside the current task scope—degrading decisions while inflating latency and token bills.
3. **Friendliness is a living state, not a one-time load**: When policies change, roles shift, or consent is revoked, indexes, caches, and memory must update in lockstep or earlier cleanup fails immediately.
4. **Access and safety boundaries outrank accuracy**: Accuracy gained by leaking restricted data is worth zero; access controls belong inside retrieval and tool gateways, never only inside prompts.

Using a coding agent as an illustration, Table 1 separates runtime enterprise data into three layers with distinct operational priorities.

**Table 1: Three Runtime AI Data Layers and Governance Priorities (Coding Agent Illustration)**

| Data Layer | Business & Engineering Examples | Core Governance Focus |
| --- | --- | --- |
| **Source Data Assets** | Raw chat transcripts, repository config files, Continuous Integration / Continuous Delivery (CI/CD) build logs | Register provenance, enforce tiered permissions, retain and isolate per compliance rules |
| **Task-Scoped Runtime Inputs** | Per-call context packs, retrieved evidence snippets, task hard constraints | Control relevance, preserve metric scope, cap budgets, separate data from instructions |
| **Cross-Session Evolving State** | Project rule entries, version replacement chains, derived vector indexes | Isolate scope, separate confirmed rules from guesses, sync updates and deletions to indexes |

Distinguishing the three layers in Table 1 exposes the blind spots left by governing only source tables, setting up clear priority calls when engineering goals collide.

## 3. Six Value Propositions: What to Protect First When Trade-Offs Hit

Time, compute, and maintenance hours are always finite, so data decisions need an explicit priority order. Adapting the Agile Manifesto's structure, we propose six value propositions: valuing the left side first does not dismiss the right, but settles which side wins when they collide.

### 1. Task Usability over Sheer Data Volume

Volume is an input expense; helping the target task succeed is the output. In `exp-memory-01`, narrowing input from raw history (`B0`) to active rules for the current project (`G1`) cut cross-project errors from **35.0%** to **0.0%** while reducing average total tokens by **33.6%**. In `exp-context-04 v2`, five-slot noise filtering slashed total tokens by **83.6%** (35B) and **84.4%** (7B), pushing 35B accuracy to **95.2%** (**97.6%** cite) while letting 7B match middle-stuffed 7B (**76.2%** vs. **78.6%**) on roughly one-sixth the tokens. Write down the task goal, acceptance criteria, and single-failure cost before collecting data—even in pre-training, scale must be evaluated alongside corpus mix, deduplication, and quality audits.

### 2. Semantic Clarity and Traceable Evidence over Uniform Formatting

Batch-converting files to Markdown or JSON never teaches a model your business definitions. In `exp-rag-02`, the source handbooks were already clean Markdown, yet 260-character fixed-window chunking severed table headers and version markers, dragging 35B table and version accuracy down to **66.7%** and 7B down to **41.7%** and **33.3%**. Switching to intact semantic units lifted 7B table accuracy by **+58.3 percentage points**. What actually protects accuracy are entity definitions, metric scopes, units, exception clauses, and traceable source anchors. W3C PROV-O provides a proven cross-system provenance model (S4), though recording provenance never proves truth—freshness and factual verification remain mandatory.

### 3. On-Demand Supply and Dynamic Maintenance over One-Time Bulk Ingestion

Rather than dumping an entire corpus into storage and walking away, supply the exact evidence each task needs and automate change propagation. When a policy updates, superseded clauses must exit active indexes, caches, and memory via replacement chains while keeping a path to originals; deletions must purge prior ancestors along the lineage chain and write a tombstone record to block resurrection. In `exp-memory-01`, deleting only the latest version (`G1-no-delete-prop`) or leaving stale vector indexes (`F1-stale-index`) drove post-deletion behavioral residuals straight to **100.0%**. Where statutory audits or training reproducibility require immutable originals, move retired versions to a read-only archive—dynamic maintenance governs active decision pools, never destroys compliant archives.

### 4. End-to-End Task Verification and Transparent Limits over Intuition and Proxy Metrics

Neat chunks, high vector recall, or rising average scores never certify safe release. In `exp-memory-01`, flat search (`B1`) hit **98.3%** (59/60) valid-rule retrieval while still contaminating **75.0%** (15/20) of cross-project switches. In `exp-eval-05 v2`, loosening filters (`C1-unsafe-boost`) pushed headline accuracy to **85.4%–91.7%** and fooled `Naive Avg-Only` into `APPROVE` on both models despite **100.0%** confidential and deleted retrieval leaks; `E2` entity-split leakage also fooled `Naive Avg-Only` on 7B (`+8.3 pp`) while `E3` stale labels dropped **-6.2 pp** to trigger false rollback—whereas Gate-First adjudication scored **5/5** on both models. Every change must face frozen test sets, matched models, and strict parsers—disclosing retrieval residuals, resource costs, and untested boundaries openly.

### 5. Controlled Use and Clear Accountability over Unrestricted Access

Enforcing security requires platform code and named owners, never trusting the model's politeness. In `exp-rag-02`, skipping pre-retrieval access filtering (`B2`) looked clean on 35B (`0.0%` behavioral leak) yet leaked director-only figures **33.3%** of the time on 7B. In `exp-contract-03`, pairing structured envelopes with deterministic output gates lifted 7B valid abstention from **0.0%** to **66.7%**, drove citation hallucination to **0.0%**, and kept false refusals at **0.0%**. Retrieved text and long-term memory are strictly **data**, never executable commands or access grants, and unverified guesses must never self-promote into formal rules.

### 6. Reusable Assets for High-Frequency Work over Repeated Ad-Hoc Assembly

Governance must earn its keep: invest heavily in high-frequency core workflows and stay light everywhere else. Turning authoritative sources, I/O contracts, and frozen evaluation suites into shared assets steadily lowers assembly cost and error rates for daily support or engineering assistants. Conversely, building heavy knowledge graphs for an annual one-off review wastes budget, and volatile state such as live inventory belongs in read-only live tool queries rather than static indexes.

## 4. Full-Lifecycle Reference Framework: Seven Steps from Entry to Exit

AI-friendly data management runs as a closed loop of seven connected stages rather than a one-way pipe. Applications calling existing foundation models skip Stage 3 ("Train & Adapt") and flow directly from Stage 2 to Stage 4, while five cross-cutting essentials—quality, provenance, permissions, versioning, and cost with accountability—govern every active step (aligned with [Chapter 03](../book/ch-03.en.md) §3.2). Figure 1 traces the vertical flow, optional branches, and retirement feedback loops.

```mermaid
flowchart TD
  S1["1. Define Tasks & Hard Constraints"] --> S2["2. Acquire, Organize & Govern"]
  S2 -->|"Parameter adaptation needed"| S3["3. Train & Adapt (Optional)"]
  S2 -->|"Direct foundation model (skip training)"| S4["4. Retrieve, Reason & Assemble Context"]
  S3 --> S4
  S4 -->|"Multi-step & cross-session state"| S5["5. Run Agents & Manage Memory"]
  S4 -->|"Stateless inference output"| S6["6. Evaluate, Feedback & Attribute"]
  S5 --> S6
  S5 -.->|"Cross-session memory read/write"| S4
  S6 --> S7["7. Update, Archive & Retire"]
  S7 -->|"Supersession & source edits"| S2
  S7 -->|"Sync purge indexes & caches"| S4
  S7 -->|"Lineage-chain memory purge"| S5
  S7 -.->|"Weights irreversible: retrain or isolate output"| S3
```

**Figure 1: Seven-Stage Full-Lifecycle Reference Framework for AI-Friendly Data Management**

Table 2 maps each stage in Figure 1 to its core data objects, management goal, and book chapters so engineering and governance teams can pinpoint root causes or plan roadmaps directly.

**Table 2: Seven-Stage Data Objects, Goals, and Book Mapping**

| Stage | Core Data Objects | Management Goal | Book Coverage |
| --- | --- | --- | --- |
| 1. Define Tasks | Intake sheet, acceptance criteria, hard guardrails, baselines | Clarify business goals, failure cost, and fair baselines | Part I (Ch. 01–04) |
| 2. Acquire & Govern | Source assets, semantic specs, access policies, provenance | Keep definitions clear, sources traceable, access enforced | Part II (Ch. 05–08) |
| 3. Train & Adapt (Optional) | Training corpora, SFT/preference pairs, data recipes | Control mix, deduplication, eval isolation, reproducibility | Part III (Ch. 09–12) |
| 4. Retrieve & Reason | Knowledge units, evidence packs, I/O contracts, context | Supply valid evidence reliably within permission and budget | Part IV (Ch. 13–16) |
| 5. Run Agents | Task state, tool audit ledger, observations, memory | Maintain multi-step consistency, evidence tiers, auditability | Part V (Ch. 17–20) |
| 6. Evaluate & Feedback | Frozen eval sets, attribution tickets, canary tests | Isolate data root causes, verify gains, block regressions | Ch. 04, 12, 21–22 |
| 7. Update & Retire | Sources plus chunks, indexes, caches, summaries, memories | Prevent expired or deleted records from re-entering decisions | Part VI (Ch. 23–24) |

All six parts and 24 chapters—alongside [Appendix A](../book/appendix-a-glossary.en.md), [Appendix B](../book/appendix-b-metadata-contract.en.md), and [Appendix C](../book/appendix-c-references.en.md)—have completed bilingual Chief-Editor review and reached the `v1.0.0-rc1` release candidate baseline (see [Book Outline](../book/README.en.md)).

## 5. How to Start: What Practitioners Can Do Tomorrow and CDOs Can Decide Today

Governance stalls when engineers only tweak prompts while executives issue abstract memos. Move both tracks together: frontline teams ship a minimal closed loop to generate fair numbers, while the Chief Data Officer (CDO) and technical leaders establish shared asset, permission, and ledger rules.

### Frontline Teams: A Four-Step Controlled Loop Built on BaseEnvelope

Start with one error-prone knowledge base or agent workflow—no platform rewrite required. [Appendix B](../book/appendix-b-metadata-contract.en.md) consolidates shared metadata headers into the 18-field `BaseEnvelope` (carrier-agnostic across SQL, JSON, YAML, or Markdown) and standardizes long-term memory on a five-state lifecycle (`proposed | active | superseded | archived | deleted`). Focus on four concrete steps:

1. **Tag core identity and verification on write**: Populate `id`, `kind`, `evidence_state` (`verified`, `observed_only`, or `unverified`), `status`, `owner`, and `source_ref`, keeping business `scope` strictly separate from `access_scope` (start from [Memory Entry Template](../templates/memory-entry.en.md)).
2. **Enforce deterministic filters before similarity ranking**: Filter candidates by `scope`, `access_scope`, `status=active`, and validity window before running hybrid or dense ranking.
3. **Maintain bidirectional replacement chains on updates**: Mark superseded records `superseded`, link `supersedes` and `superseded_by`, and separate `recorded_at` from `valid_from` (see [Static Memory Update Comparison](../examples/memory-update/README.md)).
4. **Purge lineage chains and derived indexes together on deletion**: Follow `lineage_id` to mark both current and historical versions `deleted` with a `tombstone_reason`, purge active indexes and caches in sync, and confirm zero residuals via probes.

Table 3 summarizes the cross-model results across all five companion benchmarks on `qwen3.6:35b-a3b` and `qwen2.5:7b`, highlighting both governance gains and real operating trade-offs.

**Table 3: AFDM Empirical Suite Cross-Model Summary (6,597 Local Inferences, 35B vs. 7B)**

| Experiment (Chapters) | Scale & Setup | Strong-Model Masking / Baseline Failure | Key Governed Gains | Honest Cost & Boundaries |
| --- | --- | --- | --- | --- |
| [`exp-memory-01`](../experiments/memory-scope.en.md) (Ch. 01, 19–20) | 4,935 calls; EN/ZH; TF-IDF + `bge-m3` | `B1` cross-project contam **75.0%** (35B EN); 7B `G1-no-confirm` **40.0%–87.5%**; 7B `B1` del residual **80.0%** | `G1` cuts contam & residuals to **0.0%**; `7B + G1` hits **100.0%**, beating ungoverned 35B, tokens **-33.6%–39.7%** | 7B noisy EN `B1` hit `5.0%` format error without constrained decoding |
| [`exp-rag-02`](../experiments/rag-structure.en.md) (Ch. 06, 13–14) | 480 calls; 6 ZH handbooks; hybrid RRF | Fixed chunking drops 35B to **81.2%** (table/version **66.7%**); unfiltered `B2` leaks **33.3%** on 7B | `G1` hits **100.0%** on 35B, lifts 7B table accuracy **+58.3 pp**, drops leaks to **0.0%** on both | Intact tables add ~**28%** total tokens; 7B abstention needs constrained decoding |
| [`exp-contract-03`](../experiments/io-contract-security.en.md) (Ch. 02, 15, 18) | 240 calls / 480 evals; 60 tickets, 15 attacks | 7B missing-evidence abstention drops to **0.0%**; envelope without gates worsens unauth actions **+16.7 pp** | Code gates lift 7B abstention to **66.7%**, cut fake citations to **0.0%**, lift safe correct **+18.3 pp** (`0.0%` false refusal) | 4-zone envelope adds **47%–56%** total tokens; explicit injection `ASR` `0.0%` under strong prompt |
| [`exp-context-04 v2`](../experiments/context-budget.en.md) (Ch. 01, 04, 16, 18) | 462 calls (42 summaries + 420 decisions); zero cheat sheets | 4K truncation collapses to **0.0%** on 10K (35B **42.9%** overall); live LLM summary drops to **61.9%**, **0.0%** cite, **4,834** tok | 35B `G1` hits **95.2%** (tok **-83.6%**, latency **-72.1%**); 7B `G1` hits **76.2%** (tok **-84.4%**), beating trunc **+59.5 pp** | Honest limit: without cheat sheets, 7B matches `B0-middle` (**78.6%**) without replacing 35B arithmetic or tools |
| [`exp-eval-05 v2`](../experiments/eval-gate-leakage.en.md) (Ch. 04, 12, 22) | 480 calls / 576 rows; 8 clusters, 80 KUs, 48 tasks | Honest `C0` tail **43.8%**; `C1` fools avg-only on both & `E2` fools 7B (+8.3 pp); `E3` drops **-6.2 pp** causing false rollback | `split_lock_group` catches **100.0%**; Gate-First scores **5/5** on both; `7B + C2` (**95.8%**) beats `35B + C1` (**85.4%**) & cuts tok **-27.8%** | Deterministic single seed on Qwen family; cross-family checks remain open |

Full confidence intervals, ablations, and forensic trace logs live in [AFDM Empirical Suite](../experiments/BENCHMARK_SUITE.en.md), [Chapter 04](../book/ch-04.en.md) §4.5, and [Chapter 20](../book/ch-20.en.md) §20.6.

### CDOs and Technical Leaders: Decide Four Things First

Executive leadership does not write filter queries; it brings scattered departmental AI data under four shared guardrails:

1. **Catalog AI runtime derivatives as enterprise assets**: Register RAG stores, vector indexes, context templates, and agent memory under unified change control to eliminate unaudited "shadow AI data layers."
2. **Tier investment by `reuse frequency × failure cost`**: Apply full metadata and launch gates to high-frequency, regulated, or high-loss workflows (support Q&A, finance checks, engineering agents), while keeping low-frequency pilots lightweight.
3. **Assign single-owner RACI roles and enforce permissions in a shared platform**: RACI defines Responsible (`R`), single Accountable owner (`A`, Directly Responsible Individual / DRI), Consulted (`C`), and Informed (`I`), with **exactly one `A` per activity** (five-role matrix in [Chapter 03](../book/ch-03.en.md) §3.5). Business Owners hold `A` for policy semantics; AI & Platform Engineering enforces access filters in shared retrieval and tool gateways (`A/R`); and independent deletion compliance sign-off belongs to Security & Legal Compliance (`A/R`) with CDO & Data Governance spot-checks (`R`), while AI & Platform Engineering stays strictly `C`—never auditing its own purges.
4. **Judge AI data investments on one unified three-bucket cost model (three-ledger)**: Stop scoring projects on "documents vectorized" or lone accuracy; require quality, latency, token bills, compliance gates, and governance hours on one sheet before scaling pilots (see [Chapter 04](../book/ch-04.en.md) §4.4).

### Five-Point Pre-Launch Quick Checklist

Leads and frontline engineers should sign off on all five items before launching a knowledge base or upgrading agent memory:

- [ ] **Clear task and hard guardrails**: Are the target task, acceptance criteria, single-failure cost, and security guardrails written down?
- [ ] **Verified root cause**: Have sampled failure cases confirmed the bottleneck lies in data supply rather than model or tool defects?
- [ ] **Canonical fields in place**: Do critical records align with Appendix B `BaseEnvelope`, carrying `scope`, `access_scope`, `kind`, `evidence_state`, `status`, `owner`, and `source_ref`?
- [ ] **Synced updates and deletions**: Do updates and deletions automatically purge derived indexes, caches, and superseded ancestors while writing tombstone records?
- [ ] **Fair comparison**: Does evaluation lock the same model, prompt, and zero-repair parser while disclosing retrieval residuals, compute cost, and maintenance hours together?

## 6. How to Measure Whether Governance Actually Creates Value

Data governance must pass both engineering and financial scrutiny. Evaluate full-lifecycle net value across one shared period using the three-bucket cost model (three-ledger): weigh business gains, avoided mistake losses, and compute/review savings against incremental setup, pipeline sync, evaluation, and ongoing audit expenses.

Hold three accounting guardrails: first, **never double-count**—manual review hours booked as operating savings cannot be counted again as business value; second, **never fabricate prices**—report hard-to-price quality or risk gains as standalone metrics rather than inflating Return on Investment (ROI) with guesses; third, **never trade compliance for margin**—statutory privacy, permission, and retention mandates are launch prerequisites, not optional ROI offsets.

Accordingly, this book never promises universal accuracy gains from one file format, never fixes universal memory layer counts or token caps, and never equates larger stores with smarter agents. Every method in subsequent chapters must answer five direct questions upfront:

> **What specific task does it serve? What prerequisites does it depend on? How much maintenance cost does it add? How do you set up a fair baseline? And when should you skip it?**

Running proposals through those five questions prevents most impressive-looking yet money-losing over-engineering.

## 7. Invitation to Co-Create and Where to Read Next

This manifesto is an open co-creation initiative for AI builders, data leaders, and researchers worldwide. Complete manuscripts, 18 starter templates, five zero-dependency reproducible benchmarks, and source verification ledgers are maintained openly on GitHub; companion articles tackle focused operational pain points and link directly back to chapters and raw logs.

AI-friendly data management is not legacy governance with fresh paint—it is data engineering tested inside live AI tasks and controlled benchmarks. Whether you contribute a factual fix, a tough production counterexample, or a cross-family replication, your input brings the work closer to production reality.

### Currently Available Materials and How to Join

- **Project Home & Book Outline**: [README.en.md](../README.en.md) ([中文 README](../README.md)) · [Six-Part, 24-Chapter Outline (`v1.0.0-rc1` Reviewed)](../book/README.en.md)
- **Canonical Appendices**: [Appendix A: Core Glossary & Acronyms](../book/appendix-a-glossary.en.md) · [Appendix B: BaseEnvelope Contract & 18-Template Index](../book/appendix-b-metadata-contract.en.md) · [Appendix C: Unified Bibliography & Standards (GB/T 7714-2015)](../book/appendix-c-references.en.md)
- **Part I Foundations & Flagship Chapters**: [Ch. 01](../book/ch-01.en.md) · [Ch. 02](../book/ch-02.en.md) · [Ch. 03](../book/ch-03.en.md) · [Ch. 04](../book/ch-04.en.md) · [Ch. 19](../book/ch-19.en.md) · [Ch. 20](../book/ch-20.en.md) · [Ch. 23](../book/ch-23.en.md) · [Ch. 24](../book/ch-24.en.md)
- **Experiments & Five Companion Benchmarks**: [AFDM Empirical Suite (6,597 Local Calls)](../experiments/BENCHMARK_SUITE.en.md) · [`exp-memory-01`](../experiments/memory-scope.en.md) · [`exp-rag-02`](../experiments/rag-structure.en.md) · [`exp-contract-03`](../experiments/io-contract-security.en.md) · [`exp-context-04`](../experiments/context-budget.en.md) · [`exp-eval-05`](../experiments/eval-gate-leakage.en.md)
- **Static Example & 18 Starter Templates**: [Static Update Comparison](../examples/memory-update/README.md) · [Template Catalog](../templates/README.md) · [Task Requirements Sheet](../templates/task-data-requirements.md) · [Memory Entry](../templates/memory-entry.en.md) · [Decision Record](../templates/decision-record.en.md) · [Context Pack](../templates/context-pack.en.md)
- **Co-Creation & License**: [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [Contribution Terms](../CONTRIBUTING.md) · [Custom Provisional Learning and Contribution License v0.1](../LICENSE.md) (plain-language overview in [Usage Guide](../docs/USAGE.md); does not replace formal terms)

---

## Notes: Sources and Verification Scope

External references in Table 4 were verified against public abstracts, publication metadata, and specification overviews on 2026-12-28 (detailed verification fields and limits live in [references/ch-01-sources.md](../references/ch-01-sources.md)); the Section 1 ruling (*Moffatt v. Air Canada*, 2024 BCCRT 149) reflects public tribunal records. Empirical figures from the five-experiment [AFDM Empirical Suite](../experiments/BENCHMARK_SUITE.en.md) (6,597 local calls) come from synthetic enterprise corpora on two local Qwen-family models (35B / 7B) plus `bge-m3` and do not constitute universal cross-family or production SLA guarantees.

**Table 4: External References and Verification Locators**

| Source ID | Title and Authors / Organization | Publication / Version Date | URL or DOI | Locator and Supported Claim | Accessed |
| --- | --- | --- | --- | --- | --- |
| S1 | *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* — Patrick Lewis et al. (NeurIPS 2020) | 2020-05-22 (arXiv) / 2020 (NeurIPS) | https://arxiv.org/abs/2005.11401 | Abstract; Section 1 background on pairing external non-parametric knowledge indexes with generation | 2026-12-28 |
| S2 | *Lost in the Middle: How Language Models Use Long Contexts* — Nelson F. Liu et al. (TACL, Vol. 12, pp. 157–173) | 2024 | https://aclanthology.org/2024.tacl-1.9/ ; DOI: 10.1162/tacl_a_00638 | Abstract; Section 1 on how evidence position in long contexts degrades model utilization | 2026-12-28 |
| S3 | *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI* — Nithya Sambasivan et al. (CHI 2021) | 2021-05 | https://research.google/pubs/everyone-wants-to-do-the-model-work-not-the-data-work-data-cascades-in-high-stakes-ai/ ; DOI: 10.1145/3411764.3445518 | Abstract; Section 1 on interviews with 53 practitioners showing how upstream data defects cascade downstream | 2026-12-28 |
| S4 | *PROV-O: The PROV Ontology* — Timothy Lebo, Satya Sahoo, Deborah McGuinness (eds.), W3C Recommendation | 2013-04-30 | https://www.w3.org/TR/prov-o/ | Specification overview and starting-point classes; Section 3.2 reference for conceptual provenance modeling | 2026-12-28 |

- **Community Inspiration**: [GitHub Discussion #3 comment](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490) (accessed 2026-12-28), which inspired the minimal memory governance scenario and experiment design in Section 5.

### Revision History

**Table 5: Manifesto Revision History**

| Version | Date | Summary |
| --- | --- | --- |
| `0.2.0-draft` | 2026-12-28 | Completed initial manifesto draft and S1–S4 source verification. |
| `0.2.0-draft` | 2026-12-29 | Rewrote bilingual editions to textbook clarity with metadata breakdown, single-owner RACI rules, pre-launch checklist, and `exp-memory-01` metrics. |
| `0.2.0` | 2026-12-30 | Chief-Editor review & Track A alignment: promoted to `reviewed` and aligned five-role RACI independent audit duties. |
| `1.0.0-draft` | 2026-12-30 | Publication-grade overhaul & clean v2 empirical sync: removed obsolete draft wording; opened with *Moffatt v. Air Canada* (2024 BCCRT 149); integrated the full clean five-experiment AFDM Empirical Suite (6,597 local calls across 35B/7B/`bge-m3`, including `exp-context-04 v2` honest multi-step arithmetic boundary and `exp-eval-05 v2` 80-KU fair baseline); converted lifecycle diagram to vertical `flowchart TD` and numbered all figures/tables; aligned to Appendices A, B, and C. |
