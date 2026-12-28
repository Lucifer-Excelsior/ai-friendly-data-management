# AI-Friendly Data Management

**Principles, methods and practices across the lifecycle of training, inference and AI agents**

[中文](README.md) · [Book outline](book/README.md) · [Contribute](CONTRIBUTING.md) · [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [License](LICENSE.md)

> **v0.1.0 released / v0.2.0-draft in progress.** This repository contains a proposed six-part, 24-chapter outline, editorial guidance, serialization plan, illustrative templates, and initial drafts pending review ([Manifesto draft](articles/01-manifesto.md), [Chapter 1 draft](book/ch-01.md), and [Memory-scope experiment protocol](experiments/memory-scope.md)). The outline and drafts are not finalized, and illustrative examples are not evidence of measured performance improvements.

## Purpose

How should data be organized, described, supplied, updated and retired so that AI can understand tasks and perform useful work more reliably, with appropriate costs and maintenance effort?

This publicly developed book welcomes AI enthusiasts, practitioners, data professionals and researchers worldwide. It considers both data consumed by AI and data produced for subsequent use: training examples, knowledge units, context, tool observations, task state, memory and feedback.

## Proposed scope

1. Definitions, principles and a lifecycle reference framework.
2. Data acquisition, organization and governance.
3. Data for training, adaptation and evaluation.
4. Retrieval, inference and context management.
5. Agents and layered memory.
6. Continuous improvement, retirement and implementation.

See the [full proposed outline](book/README.md). Chapters are currently planned, not completed. Applications using an existing model do not have to include a training stage. Quality, provenance, permissions, versioning, responsibility and cost should be considered across the chosen activities.

## Available materials

- [Manifesto draft](articles/01-manifesto.md) and [Chapter 1 draft](book/ch-01.md) (`v0.2.0-draft`, pending review; Chinese).
- [Memory-scope verification experiment](experiments/memory-scope.md) ([reproducible suite](experiments/memory-scope/README.md), initial single-model exploratory run completed).
- [Initial source verification ledger for Chapter 1 and Manifesto](references/ch-01-sources.md).
- [Memory entry template](templates/memory-entry.md).
- [Decision record template](templates/decision-record.md).
- [Context preparation template](templates/context-pack.md).
- [Illustrative memory update example](examples/memory-update/README.md).
- [Editorial guide](docs/WRITING_GUIDE.md), [roadmap](docs/ROADMAP.md) and [article plan](articles/README.md).

Most materials initially use Chinese. English contributions are welcome. Templates are design starting points; they are not a standard schema or a guarantee of effectiveness.

## Collaboration and publication

GitHub hosts the complete evolving manuscript, examples, templates, sources and revision history. Articles published through designated media will provide a complete method or example and link back to the relevant material.

Use [Issues](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/issues) for actionable corrections and [Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) for questions, counterexamples and proposals. Chinese and English are both welcome. Read the [contribution terms](CONTRIBUTING.md) before submitting material for inclusion. No external chat server or media account has yet been designated.

## Permissions

The project uses a **custom, noncommercial Learning and Contribution License v0.1**, pending professional legal review. It allows reading, downloading, qualifying unchanged noncommercial sharing, and changes for contributing to this project. Commercial exploitation and certain reuse of protected expression in independent publications require separate permission where the law requires it. Statutory exceptions, appropriate quotation and independent research remain unaffected.

This is not an OSI-approved open-source license or a Creative Commons license. Contributors retain their rights. Third-party material keeps its own terms. Read the [Chinese license and English summary](LICENSE.md) and the [usage guide](docs/USAGE.md); this README is only an introduction.

Please cite the version or commit used, with the metadata in [CITATION.cff](CITATION.cff). Citation is not a substitute for required permission.

Maintained by [Lucifer-Excelsior](https://github.com/Lucifer-Excelsior).
