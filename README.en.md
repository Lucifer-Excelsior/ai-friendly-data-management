# AI-Friendly Data Management

**Engineering, governance, and empirical verification across the lifecycle of training, inference, and AI agents**

[中文](README.md) · [Book outline](book/README.md) · [Manifesto draft](articles/01-manifesto.md) · [Chapter 1](book/ch-01.md) · [Contribute](CONTRIBUTING.md) · [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [License](LICENSE.md)

> **v0.1.0 released / v0.2.0-draft in progress.** This repository hosts a proposed six-part, 24-chapter book outline, editorial guidelines, starter templates, and first-round drafts pending review ([Manifesto](articles/01-manifesto.md), [Chapter 1](book/ch-01.md), and the reproducible [memory-scope experiment](experiments/memory-scope.md)). Remaining chapters are planned, and single-model exploratory results are not universal performance guarantees.

## Why this book exists

Anyone who has built a RAG pipeline or a long-running agent has hit the same failure mode: the underlying records are factually accurate and the model is capable, yet the system applies an outdated policy, leaks Project A's rules into Project B, or resurrects deleted memories from a vector index.

In our first controlled local experiment ([exp-memory-01](experiments/memory-scope.md)), putting conversation events into a flat vector store (`B1`) actually *increased* cross-project rule contamination from 35% (raw chat history) to 75% on a 35B model under the exact same system prompt—while adding scope, confirmation, version, and lineage-deletion filters before retrieval (`G1`) dropped contamination and deletion residuals to 0% and cut total tokens by 33.6% vs raw history.

This project explores how to organize, supply, update, and retire data—and its runtime derivatives (chunks, vector indexes, context packs, tool observations, task state, and long-term memory)—so AI systems act reliably within authorization boundaries and remain worth their maintenance cost.

## Proposed scope

1. Definitions, principles, and a lifecycle reference framework.
2. Data acquisition, organization, and governance.
3. Data for training, adaptation, and evaluation.
4. Retrieval, inference, and context management.
5. Agents and layered memory.
6. Continuous improvement, retirement, and implementation.

See the [full proposed outline](book/README.md). Teams using off-the-shelf models can skip training; quality, provenance, permissions, versioning, accountability, and cost cut across every stage.

## Available materials

- [Manifesto draft](articles/01-manifesto.md) and [Chapter 1 draft](book/ch-01.md) (`v0.2.0-draft`, Chinese, pending review).
- [Memory-scope verification experiment](experiments/memory-scope.md) ([zero-dependency code and raw logs](experiments/memory-scope/README.md), initial single-model exploratory run completed).
- [Initial source verification ledger](references/ch-01-sources.md).
- Starter templates: [memory entry](templates/memory-entry.md), [decision record](templates/decision-record.md), [context pack](templates/context-pack.md).
- [Illustrative memory update example](examples/memory-update/README.md).
- [Editorial guide](docs/WRITING_GUIDE.md), [roadmap](docs/ROADMAP.md), and [serialization plan](articles/README.md).

## Collaboration and publication

GitHub hosts the full manuscript, templates, reproducible experiments, source ledgers, and revision history. Use [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues) for concrete fixes and [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) for counterexamples, failure stories, and design debates (Chinese and English both welcome). Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

## Permissions

This repository uses a **custom, noncommercial Learning and Contribution License v0.1**, pending professional legal review. It permits reading, downloading, qualifying unchanged noncommercial sharing, and contributions to this project. Commercial exploitation and certain reuse of protected expression in independent publications require separate permission where the law requires it. Statutory exceptions, appropriate quotation, and independent research remain unaffected.

This is not an OSI-approved open-source license or a Creative Commons license. Contributors retain their rights, and third-party materials keep their own terms. See [LICENSE.md](LICENSE.md) and [docs/USAGE.md](docs/USAGE.md). Citation metadata is in [CITATION.cff](CITATION.cff).

Maintained by [Lucifer-Excelsior](https://github.com/Lucifer-Excelsior).
