# AI-Friendly Data Management

**Engineering, governance, and organizational guidance across the lifecycle of training, inference, and AI agents**

[中文](README.md) · [Book outline](book/README.en.md) · [Manifesto draft](articles/01-manifesto.en.md) · [Chapter 1](book/ch-01.en.md) · [Experiment](experiments/memory-scope.en.md) · [Contribute](CONTRIBUTING.md) · [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [License](LICENSE.md)

> **v0.1.0 released / v0.2.0-draft in progress.** This repository hosts a proposed six-part, 24-chapter book outline, editorial guidelines, starter templates, and first-round drafts open for international review ([Manifesto](articles/01-manifesto.en.md), [Chapter 1](book/ch-01.en.md), and the reproducible [memory-scope experiment](experiments/memory-scope.en.md), available in both English and Chinese). Remaining chapters are planned, and single-model exploratory findings are not universal performance guarantees.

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

- **Full English & Chinese drafts (`v0.2.0-draft`, open for review)**:
  - [Book Outline (English)](book/README.en.md) · [中文目录](book/README.md)
  - [Manifesto (English)](articles/01-manifesto.en.md) · [中文宣言](articles/01-manifesto.md)
  - [Chapter 1: Start from the Task (English)](book/ch-01.en.md) · [中文第 01 章](book/ch-01.md)
  - [Memory-Scope Verification Experiment (English)](experiments/memory-scope.en.md) · [中文实验报告](experiments/memory-scope.md) · [Reproducible Code & Logs](experiments/memory-scope/README.en.md)
- [Initial source verification ledger](references/ch-01-sources.md).
- Starter templates (Chinese; English contributions welcome): [memory entry](templates/memory-entry.md), [decision record](templates/decision-record.md), [context pack](templates/context-pack.md).
- [Illustrative memory update example](examples/memory-update/README.md).
- [Editorial guide](docs/WRITING_GUIDE.md), [roadmap](docs/ROADMAP.md), and [serialization plan](articles/README.md).

## Collaboration and publication

GitHub maintains the complete manuscript, templates, reproducible experiments, source ledgers, and revision history. Use [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues) for concrete corrections and [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) for architecture questions, counterexamples, and governance practices (Chinese and English both welcome). Review [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.

## Permissions

This repository uses a **custom, noncommercial Learning and Contribution License v0.1**, pending professional legal review. It permits reading, downloading, qualifying unchanged noncommercial sharing, and contributions to this project. Commercial exploitation and certain reuse of protected expression in independent publications require separate permission where the law requires it. Statutory exceptions, appropriate quotation, and independent research remain unaffected.

This is not an OSI-approved open-source license or a Creative Commons license. Contributors retain their rights, and third-party materials keep their own terms. See [LICENSE.md](LICENSE.md) and [docs/USAGE.md](docs/USAGE.md). Citation metadata is in [CITATION.cff](CITATION.cff).

Maintained by [Lucifer-Excelsior](https://github.com/Lucifer-Excelsior).
