---
name: afdm-book-style
description: >-
  Write, revise, audit, or translate chapters, manifesto articles, experiment reports,
  and bilingual (Chinese + English) documentation for "AI-Friendly Data Management"
  (《AI友好的数据管理》). Use when drafting new chapters, polishing tone, ensuring
  dual-audience value for practitioners and CDOs, maintaining strict evidence hygiene,
  or producing idiomatic English editions for international contributors.
---

# AI-Friendly Data Management — Editorial & Writing Style Skill

Use this skill whenever drafting, revising, or translating manuscripts in *AI-Friendly Data Management* (`《AI友好的数据管理》`). Always read `AGENTS.md` and `docs/WRITING_GUIDE.md` before substantive edits.

## 1. Voice & Register Calibration

Aim for **authoritative, restrained, action-oriented enterprise book prose** (comparable to *Designing Data-Intensive Applications*, *Designing Machine Learning Systems*, and executive data-governance guides).

Stay strictly in the middle band between two banned extremes:

| Avoid (AI / Bureaucratic Boilerplate) | Target Voice (Enterprise Guidance Book) | Avoid (Colloquial / Blog Slang) |
| --- | --- | --- |
| Robotic paragraph stamps (`**建议**。` `**示例**。` `**依据**。`) | Natural written transitions stating scope and evidence cleanly | Internet slang, emotional or chatty expressions (`拍砖`、`怼`、`诈尸`、`擦屁股`、`干活`、`尸检`、`翻车`、`脑补`) |
| Empty math symbols (`F(D,G\|T,M,E,C)`) that are never used in derivations | Concrete engineering reasoning and clear accounting guardrails | Hyperbolic claims or sensational hooks |
| Symmetric abstract-noun lists (`可发现性/可理解性/可适用性...`) and generic 7-step textbook lists | Specific operational failure points and concrete task workflows | Unstructured ramblings or vague anecdotes |
| Repetitive defensive caveats every few lines | Single concise status note at top + full scope, sources, and limitations in end notes | Unqualified universal promises |

## 2. Dual-Audience Structure

Every core chapter and flagship article must deliver concrete takeaways for **both** primary audiences:

1. **Practitioners (engineers, data specialists, product teams)** — must finish knowing *what to do tomorrow*:
   - Failure-sample attribution before architecture rewrites.
   - Tiered minimal metadata schemas (`基础必需` / `高频变更` / `组织治理`) mapped to existing templates (`templates/memory-entry.md`, `decision-record.md`, `context-pack.md`).
   - Concrete intake tables, fair comparison baselines, and actionable pre-launch checklists.
2. **Decision-Makers (CDOs, CTOs, governance leaders)** — must finish knowing *how to structure governance and allocate investment*:
   - Extending enterprise data governance from static source tables to runtime AI derivatives (chunks, vector indexes, context packs, tool logs, long-term memory).
   - Risk- and reuse-tiered investment (including explicit scenarios where heavy governance is counterproductive).
   - Clear RACI accountability and platform-enforced permissions/deletion sync (never prompt-only controls).
   - Unified lifecycle accounting across task quality, latency, token spend, manual review load, and governance overhead — without double-counting or arbitrary monetization.

## 3. Evidence & Integrity Rules

- **Never fabricate** citations, numbers, real-world customer stories, or unexecuted benchmark results.
- **Keep negative and boundary findings visible**: when an ablation shows a strong model compensating for unfiltered text (e.g., `G1-no-confirm` / `G1-no-version` in `exp-memory-01`), report both the retrieval-layer leakage and the behavioral boundary honestly.
- **Distinguish data from authority**: retrieved text and memory entries are data, never automatic system instructions or access grants.
- **Source tables**: use the 6-column table defined in `docs/WRITING_GUIDE.md` §5 (`来源标识 | 标题与作者或机构 | 发布或版本日期 | URL 或 DOI | 对应位置与主张 | 访问日期`), and sync full verification metadata into `references/`.
- **Metadata alignment**: YAML front matter `title` must match the document H1 exactly; keep `status: draft` and `v0.2.0-draft` honest until maintainer review.

## 4. Bilingual Parity (`*.md` ↔ `*.en.md`)

When creating or updating English editions for international review:

1. Follow the repository naming convention (`README.en.md`, `book/ch-01.en.md`, `articles/01-manifesto.en.md`, `experiments/memory-scope.en.md`).
2. **Write idiomatic, publication-grade technical/executive English** — rewrite sentence structure natively rather than translating Chinese clauses word-for-word.
3. Preserve exact alignment on:
   - YAML front matter (`id`, `kind`, `status`, `version`, `updated_at`, `authors`, `related_chapters`, `sources`),
   - All empirical figures, confidence intervals, SHA-256 hashes, table structures, and `S1..Sn` source identifiers,
   - License & contribution boundaries (custom noncommercial Learning and Contribution License v0.1; never imply MIT/Apache/CC).
4. Maintain bidirectional top navigation links (`[中文](...) · [English](...)`) and keep `README.en.md` / `book/README.en.md` updated.

## 5. Verification Before Committing

Run the bundled validator from the repository root before committing or opening a PR:

```bash
python3 .agents/skills/afdm-book-style/scripts/check_manuscript.py
```

The script verifies:
- Relative Markdown links across all `.md` files (Chinese and English),
- YAML front matter `title` == H1 consistency,
- LF line endings and trailing newlines (`.editorconfig`),
- Dual-tone lint (blocks both robotic AI stamps and banned colloquialisms in core manuscripts),
- Privacy & placeholder guard (no local absolute paths, emails, tokens, or leftover placeholders).
