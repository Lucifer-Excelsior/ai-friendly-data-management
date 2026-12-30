# AI-Friendly Data Management

**Engineering, governance, and organizational guidance across the lifecycle of training, inference, and AI agents**

[中文](README.md) · [Book outline](book/README.en.md) · [Manifesto (v0.2.0 reviewed)](articles/01-manifesto.en.md) · [Chapter 1](book/ch-01.en.md) · [Experiment](experiments/memory-scope.en.md) · [Contribute](CONTRIBUTING.md) · [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [License](LICENSE.md)

> **v0.3.0 released (32 core bilingual documents Chief-Editor reviewed: Manifesto, Parts I/II/IV, Ch. 19–20, and `exp-memory-01`; all 24/24 chapters available in English & Chinese).** In `v0.3.0`, **Part II (Chapters 05–08)** and **Part IV (Chapters 13–16)** join the previously reviewed [Manifesto](articles/01-manifesto.en.md), **Part I (Chapters 01–04)**, **flagship agent-memory pair (Chapters 19–20)**, and [exp-memory-01](experiments/memory-scope.en.md) at `status: reviewed` (14/24 chapters reviewed), backed by bilingual starter templates, 24 verified primary-source ledgers (119 references), and upgraded automated regression guards. The remaining 10 chapters (Ch. 09–12, 17–18, 21–24) remain openly marked `status: draft` pending the final review pass.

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

See the [full proposed outline](book/README.en.md). Organizations using off-the-shelf models may skip the training stage; quality, provenance, permissions, versioning, accountability, and cost apply across every active stage.

## Available materials

- **Bilingual Manuscript (`v0.3.0`, 32 reviewed core files + 10 open bilingual draft chapters)**:
  - [Book Outline (English)](book/README.en.md) · [中文目录](book/README.md)
  - [Manifesto (English, v0.2.0 reviewed)](articles/01-manifesto.en.md) · [中文宣言](articles/01-manifesto.md)
  - **Part I — Reviewed (`v0.2.0`)**: [Ch. 01](book/ch-01.en.md) · [Ch. 02](book/ch-02.en.md) · [Ch. 03](book/ch-03.en.md) · [Ch. 04](book/ch-04.en.md)
  - **Part II — Reviewed (`v0.3.0`)**: [Ch. 05](book/ch-05.en.md) · [Ch. 06](book/ch-06.en.md) · [Ch. 07](book/ch-07.en.md) · [Ch. 08](book/ch-08.en.md)
  - **Part III — Working Draft**: [Ch. 09](book/ch-09.en.md) · [Ch. 10](book/ch-10.en.md) · [Ch. 11](book/ch-11.en.md) · [Ch. 12](book/ch-12.en.md)
  - **Part IV — Reviewed (`v0.3.0`)**: [Ch. 13](book/ch-13.en.md) · [Ch. 14](book/ch-14.en.md) · [Ch. 15](book/ch-15.en.md) · [Ch. 16](book/ch-16.en.md)
  - **Part V — Flagship Memory Pair Reviewed (`v0.2.0`)**: [Ch. 17](book/ch-17.en.md) *(draft)* · [Ch. 18](book/ch-18.en.md) *(draft)* · [Ch. 19](book/ch-19.en.md) *(reviewed)* · [Ch. 20](book/ch-20.en.md) *(reviewed)*
  - **Part VI — Working Draft**: [Ch. 21](book/ch-21.en.md) · [Ch. 22](book/ch-22.en.md) · [Ch. 23](book/ch-23.en.md) · [Ch. 24](book/ch-24.en.md)
  - [Memory-Scope Verification Experiment (English, v0.2.0 reviewed)](experiments/memory-scope.en.md) · [中文实验报告](experiments/memory-scope.md) · [Reproducible Code & Logs](experiments/memory-scope/README.en.md)
- [Verified chapter source ledgers](references/README.md) (`ch-01`–`ch-24`, 119 verified primary references).
- Bilingual starter templates ([Index](templates/README.md)): [Memory Entry](templates/memory-entry.en.md) ([中文](templates/memory-entry.md)), [Decision Record](templates/decision-record.en.md) ([中文](templates/decision-record.md)), [Context Pack](templates/context-pack.en.md) ([中文](templates/context-pack.md)).
- [Illustrative memory update example](examples/memory-update/README.md).
- [Editorial guide](docs/WRITING_GUIDE.md), [roadmap](docs/ROADMAP.md), [changelog](CHANGELOG.md), and [serialization plan](articles/README.md).

## Collaboration and publication

GitHub maintains the complete manuscript, templates, reproducible experiments, source ledgers, and revision history. Use [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues) for concrete corrections and [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) for architecture questions, counterexamples, and governance practices (Chinese and English both welcome). Review [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## Permissions

This repository uses a **custom, noncommercial Learning and Contribution License v0.1**, pending professional legal review. It permits reading, downloading, qualifying unchanged noncommercial sharing, and contributions to this project. Commercial exploitation and certain reuse of protected expression in independent publications require separate permission where the law requires it. Statutory exceptions, appropriate quotation, and independent research remain unaffected.

This is not an OSI-approved open-source license or a Creative Commons license. Contributors retain their rights, and third-party materials keep their own terms. See [LICENSE.md](LICENSE.md) and [docs/USAGE.md](docs/USAGE.md). Citation metadata is in [CITATION.cff](CITATION.cff).

Current release: **`v0.3.0`** ([CHANGELOG.md](CHANGELOG.md) · [CITATION.cff](CITATION.cff)). Maintained by [Lucifer-Excelsior](https://github.com/Lucifer-Excelsior).
