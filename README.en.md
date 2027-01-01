# AI-Friendly Data Management

**Engineering, governance, and organizational guidance across the lifecycle of training, inference, and AI agents**

[中文](README.md) · [Book outline](book/README.en.md) · [Manifesto (reviewed)](articles/01-manifesto.en.md) · [Chapter 1](book/ch-01.en.md) · [Appendices A/B/C](book/appendix-a-glossary.en.md) · [18 Templates](templates/README.md) · [Empirical Suite](experiments/BENCHMARK_SUITE.en.md) · [Contribute](CONTRIBUTING.md) · [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [License](LICENSE.md)

> **v2.0.0-rc1 Bilingual Bestseller Book-Edition Release Candidate (100% ZH + EN parity across the Manifesto and all 24 chapters — 50 v2.0 book-edition manuscripts + 18 reviewed appendices & empirical reports = 68 reviewed docs).** Upgraded both the Chinese (~164k CJK chars) and English (~115k words) editions of the [Manifesto](articles/01-manifesto.en.md) and all **24 / 24 chapters** from technical-documentation format into narrative bestseller prose (*Agile-Manifesto-grade opening plaque + single running scenario per chapter + causal spine + dual-audience `[Engineering Note]` / `[Decision Notes for Leaders]` boxes + executive fast-track cues + `[1]..[n]` print-style endnotes*), passing all `v2.0` bilingual automated gates (0 errors, 0 EN docs pending sync) and full Python/SQL/JSON code verification. Backed by the clean five-experiment empirical suite (**6,597 real local calls** / **6,891 archived JSONL evaluation rows** + **42 archived online LLM summaries** across `qwen3.6:35b-a3b`, `qwen2.5:7b`, and `bge-m3`), three canonical Appendices (A/B/C, 0 unread paid ISO/IEC standards), **18 `v1.0` production starter templates**, 24 primary-source ledgers, and Dual-Track Legal Boundary planning drafts (`LICENSE.md` v0.1 remains unchanged pending maintainer and publisher legal sign-off).

## Purpose and audience

Across enterprise RAG and agent deployments, accurate source records do not automatically guarantee reliable AI execution. Unpropagated policy revisions, chunked documents stripped of metric scope, cross-project rule leakage, and unpurged vector indexes are recurring failure points.

In our controlled local experiment ([exp-memory-01](experiments/memory-scope.en.md)), flat vector retrieval (`B1`) actually increased cross-project rule contamination from 35.0% (raw history) to 75.0% on a 35B model under the exact same system prompt; enforcing scope, confirmation, versioning, and lineage-deletion filters prior to retrieval (`G1`) reduced contamination and deletion residuals to 0.0% while cutting total tokens by 33.6% compared to raw history.

This book is written as a practical guide for two complementary audiences:

- **Practitioners (engineers, data specialists, product teams):** concrete metadata schemas, failure-attribution workflows, fair evaluation baselines, and pre-launch checklists.
- **Data and AI leaders (CDOs, CTOs, governance owners):** how to extend enterprise data governance to runtime AI derivatives (chunks, indexes, context packs, long-term memory), prioritize investment by reuse and risk, enforce permissions at the platform layer, and evaluate lifecycle cost alongside quality.

## Proposed scope

1. Definitions, principles, and a lifecycle reference framework.
2. Data acquisition, organization, and governance.
3. Data for training, adaptation, and evaluation.
4. Retrieval, inference, and context management.
5. Agents and layered memory.
6. Continuous improvement, retirement, and organizational implementation.
7. Canonical Appendices (A: Glossary, B: `BaseEnvelope` & 18 Templates, C: GB/T 7714-2015 Bibliography & Open Standards).

See the [full proposed outline](book/README.en.md). Organizations using off-the-shelf models may skip the training and adaptation chapters in Part III (Chapters 09–11) while still completing Chapter 12 on evaluation datasets; quality, provenance, permissions, versioning, accountability, and cost apply across every active stage.

## Available materials

- **Complete Reviewed Bilingual Manuscript (`v2.0.0-rc1`, 68/68 core files `status: reviewed` — 50 ZH+EN bestseller book-edition manuscripts + 18 appendices & empirical reports)**:
  - [Book Outline (English)](book/README.en.md) · [中文目录](book/README.md)
  - [Manifesto (English, v2.0.0-rc1 Bestseller Edition)](articles/01-manifesto.en.md) · [中文宣言](articles/01-manifesto.md)
  - **Part I — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 01](book/ch-01.en.md) · [Ch. 02](book/ch-02.en.md) · [Ch. 03](book/ch-03.en.md) · [Ch. 04](book/ch-04.en.md)
  - **Part II — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 05](book/ch-05.en.md) · [Ch. 06](book/ch-06.en.md) · [Ch. 07](book/ch-07.en.md) · [Ch. 08](book/ch-08.en.md)
  - **Part III — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 09](book/ch-09.en.md) · [Ch. 10](book/ch-10.en.md) · [Ch. 11](book/ch-11.en.md) · [Ch. 12](book/ch-12.en.md)
  - **Part IV — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 13](book/ch-13.en.md) · [Ch. 14](book/ch-14.en.md) · [Ch. 15](book/ch-15.en.md) · [Ch. 16](book/ch-16.en.md)
  - **Part V — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 17](book/ch-17.en.md) · [Ch. 18](book/ch-18.en.md) · [Ch. 19](book/ch-19.en.md) · [Ch. 20](book/ch-20.en.md)
  - **Part VI — Bestseller Edition (`v2.0.0-rc1`)**: [Ch. 21](book/ch-21.en.md) · [Ch. 22](book/ch-22.en.md) · [Ch. 23](book/ch-23.en.md) · [Ch. 24](book/ch-24.en.md)
  - **Canonical Appendices — Reviewed**: [Appendix A: Glossary](book/appendix-a-glossary.en.md) · [Appendix B: `BaseEnvelope` Metadata Contract](book/appendix-b-metadata-contract.en.md) · [Appendix C: GB/T 7714-2015 Bibliography & Open Standards](book/appendix-c-references.en.md)
  - **Clean Companion Empirical Benchmark Suite (5 Reviewed Zero-Dependency Suites, 6,597 Real Local Calls / 6,891 Archived JSONL Rows + 42 Online LLM Summaries across `qwen3.6:35b-a3b`, `qwen2.5:7b` & `bge-m3`)**:
    - [Suite Overview (English)](experiments/BENCHMARK_SUITE.en.md) · [中文总纲](experiments/BENCHMARK_SUITE.md)
    - [`exp-memory-01` (v1 + v2 Cross-Model/ZH/Dense)](experiments/memory-scope.en.md) · [`exp-rag-02` (Structure & Hybrid RAG)](experiments/rag-structure.en.md) · [`exp-contract-03` (I/O Contracts & Security)](experiments/io-contract-security.en.md) · [`exp-context-04 v2` (Zero-Cheat-Sheet 5-Slot Context & Live Summaries)](experiments/context-budget.en.md) · [`exp-eval-05 v2` (80-KU Fair Hybrid Eval Decontamination & Gate-First Release)](experiments/eval-gate-leakage.en.md)
- [Verified chapter source ledgers](references/README.md) (`ch-01`–`ch-24`, zero unread paid ISO/IEC standards; unified in Appendix C).
- **18 `v1.0` Production Starter Templates** ([Full Index](templates/README.md), aligned to Appendix B `BaseEnvelope`): Draft 2020-12 [`inference-output.schema.json`](templates/inference-output.schema.json), [Memory Entry](templates/memory-entry.en.md) ([中文](templates/memory-entry.md)), [Decision Record](templates/decision-record.en.md) ([中文](templates/decision-record.md)), [Context Pack](templates/context-pack.en.md) ([中文](templates/context-pack.md)), and 14 additional operational schemas.
- **Dual-Track Legal Boundary Planning Drafts** *(planning drafts only — `LICENSE.md` unchanged)*: [Publishing Bifurcation Plan](docs/PUBLISHING_BIFURCATION_PLAN.md) · [CLA Draft](docs/CLA_DRAFT.md) · [Copyright Cleanroom Checklist](docs/COPYRIGHT_CLEANROOM_CHECKLIST.md).
- [Illustrative memory update example](examples/memory-update/README.md).
- [Editorial guide](docs/WRITING_GUIDE.md), [roadmap](docs/ROADMAP.md), [changelog](CHANGELOG.md), and [serialization plan](articles/README.md).

## Collaboration and publication

GitHub maintains the complete manuscript, templates, reproducible experiments, source ledgers, and revision history. Use [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues) for concrete corrections and [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) for architecture questions, counterexamples, and governance practices (Chinese and English both welcome). Review [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## Permissions and Dual-Track Planning

This repository currently uses a **custom, noncommercial Learning and Contribution License v0.1**, pending professional legal review. It permits reading, downloading, qualifying unchanged noncommercial sharing, and contributions to this project. Commercial exploitation and certain reuse of protected expression in independent publications require separate permission where the law requires it. Statutory exceptions, appropriate quotation, and independent research remain unaffected.

This is not an OSI-approved open-source license or a Creative Commons license. Contributors retain their rights, and third-party materials keep their own terms. Planning drafts prepared for future commercial print publication ([Publishing Bifurcation Plan](docs/PUBLISHING_BIFURCATION_PLAN.md), [CLA Draft](docs/CLA_DRAFT.md), [Cleanroom Checklist](docs/COPYRIGHT_CLEANROOM_CHECKLIST.md)) are **not yet active**—`LICENSE.md` and `CONTRIBUTING.md` remain completely unchanged pending maintainer and publisher legal sign-off. See [LICENSE.md](LICENSE.md) and [docs/USAGE.md](docs/USAGE.md). Citation metadata is in [CITATION.cff](CITATION.cff).

Current release: **`v2.0.0-rc1`** ([CHANGELOG.md](CHANGELOG.md) · [CITATION.cff](CITATION.cff)). Maintained by [Lucifer-Excelsior](https://github.com/Lucifer-Excelsior).
