---
name: afdm-book-style
description: >-
  Write, revise, audit, or translate chapters, manifesto articles, experiment reports,
  and bilingual (Chinese + English) documentation for "AI-Friendly Data Management"
  (《AI友好的数据管理》). Use when drafting or rewriting chapters into bestseller-grade
  narrative prose with steel causal logic, dual-audience layering (【工程手记】 +
  【给管理者的决策笔记】), zero technical-documentation chrome, strict evidence hygiene,
  and verified runnable engineering code.
---

# AI-Friendly Data Management — Bestseller Book Editorial Skill (v2.0)

Use this skill whenever writing, revising, or auditing manuscripts in *AI-Friendly Data Management* (`《AI友好的数据管理》`). Always read `AGENTS.md` and `docs/WRITING_GUIDE.md` before substantive edits.

## 1. Target Voice: Bestselling Practical Book × Steel Causal Logic

Write like the best published tech-and-management books (*Designing Data-Intensive Applications* × *The Phoenix Project* × *The Pyramid Principle* × 吴军《数学之美》): **vivid, story-grounded, logically airtight, and effortlessly readable by BOTH CDOs/executives AND frontline engineers.**

### Rule A: Steel Causal Spine + Single Running Story (一根主线 + 单一贯穿场景)

- **One running scenario per chapter**: Anchor each chapter in ONE concrete, memorable scenario (either a verified public case or an explicitly labeled fictional teaching scenario like 星桥零售 / 周一复盘会). Never stack 3–4 unrelated competing metaphors in one chapter.
- **Deductive section progression**: Sections must interlock causally (`现象与谜题 → 本质根因 → 工程推演 / 关口设计 → 反噬冲突与破局 → 实证检验与诚实边界 → 落地动作与管理者决策`), NEVER read like a flat encyclopedia or RFC checklist.
- **Claim → Evidence/Story → Takeaway (观点先行三拍法)**: Open core sections and substantive paragraphs with a crisp, bold or unmistakable judgment sentence; prove it with a concrete story, verified metric, or sharp contrast; close with a takeaway bridging into the next section.
- **Concise sentences (`<= 95` Chinese chars)**: Break long semicolon-chained sentences into crisp, natural short sentences.

### Rule B: Zero "Technical Documentation Chrome" in Book Prose (彻底去文档化)

Book manuscripts (`articles/01-manifesto.md`, `book/ch-01..ch-24.md`) must read like a real published print book, NOT a GitHub wiki or RFC spec:

1. **No wiki status banners**: Replace `> 第 XX 章 · v1.0.0-rc1 主编审定版……` with a single sharp **book epigraph** (`> “……”`).
2. **No editorial boundary-policing**: Never open a section with `先明确相邻章节分工。第 X 章做……本章做……`.
3. **No inline code-pill pollution in narrative prose**: Keep raw machine codes (`B0`, `B1`, `G1`, `seq-test-11-CP7`, `exp-memory-01`, `access_scope`, `valid_from`, `evidence_state`, `hnsw.iterative_scan`) OUT of narrative paragraphs. Translate them into clear, natural Chinese in prose ("原始历史"、"无过滤平铺相似度检索"、"访问权限"、"生效时间") and house exact field names, parameters, SQL, YAML, and Python cleanly inside **`> **【工程手记】...**`** callout boxes or chapter-end **`### 注释与延伸阅读`**.
4. **No `(S1)` parenthetical citation clutter & no per-chapter Revision History / 6-column URL tables / checkbox walls**: Use clean superscript-ready endnotes `[1]` `[2]` ... `[n]` matched 1-to-1 with a concise **`### 注释与延伸阅读`** block at chapter end (pointing to `references/ch-XX-sources.md` and `appendix-c-references.md` for full archival ledgers).
5. **Restraint on tables (2–4 crisp tables max per chapter)**: Convert verbose spec tables back into flowing deductive prose; keep only the 2–4 sharpest 3–4 column reference/comparison tables (plus the 3 canonical five-role single-`**A**` RACI tables in Ch. 03, Ch. 23, and Ch. 24).
6. **Manifesto rule**: The Manifesto (`articles/01-manifesto.md`) must lead on screen 1 with a monumental **Agile-Manifesto-grade plaque** where **every right-hand side is a genuinely valuable, neutral principle** (zero straw men!), followed by crisp justification and an executive 5-point veto card.

### Rule C: Dual-Audience Layering Without Repetition (双受众无缝分层)

- **For non-technical CDOs & business leaders**:
  - Spell out key abbreviations on first use per chapter (`350 亿参数模型（35B）`、`70 亿参数轻量模型（7B）`、`词元（token）`、`检索增强生成（RAG）`、`首席数据官（CDO）`).
  - Add a 1-line `> *管理者速读提示：……*` before deeply technical algorithm/engine sections so executives know what they can skim without losing the strategic thread.
  - End every chapter with **`> **【给管理者的决策笔记】**`** containing **chapter-specific, sharp executive levers** (procurement interrogation questions, FinOps metrics, SLA circuit-breakers, 90-day sunset rules) — NEVER repeat generic "建台账 + 分级 + DRI + 三本账" boilerplate across chapters!
- **For frontline engineers & architects**:
  - Preserve 100% of verified production depth, parameters, and runnable code inside cleanly separated **`> **【工程手记】...**`** boxes!
  - Every SQL, Python, Rego, Bash, or YAML snippet must be production-honest, syntactically verified, aligned to `appendix-b-metadata-contract.md` (`BaseEnvelope`), and behaviorally consistent with the chapter's own prose examples.

### Rule D: Eliminate Both Grey Bureaucratic Words and Crude Slang

- **Banned grey words**: `抓手`, `赋能`, `范式`, `结构断层`, `横切治理层`, `污染放大回路`, `贯通机制`, `着墨有限`, `概念锚点`, `放行控制点`, `摩擦护栏`, `伪达标`, `边界侵蚀`, `语义裁决`, `谱系级联`, `双防线同步`, `刚性约束`.
- **Banned AI stamps & slang**: no `**建议**。`/`**示例**。` stamps, no `拍砖`/`撞墙`/`翻车`/`诈尸`/`脑补`/`瞎猜`/`人话`/`赔多少`/`裸奔`.
- **Exact title spelling**: always `AI友好的数据管理` (zero space between `AI` and `友好`), `AI友好性`, `AI友好的数据`.

## 2. Evidence, Honesty & Fictional Boundary Rules

- **Never fabricate** citations, real customer cases, survey endorsements ("大量企业调研"), or unexecuted benchmark numbers.
- **Explicitly mark every fictional teaching scenario** (e.g., `星桥零售（本书虚构教学企业）`、`教学示例`、`典型情境缩影`) — NEVER use journalistic past tense ("曾有企业……险些引发纠纷") for invented teaching examples!
- **Preserve exact experimental baselines & small denominators**: always state what a delta compares against (e.g., `-39.7%` vs. raw history `B0`, `近 7 倍` vs. 5-slot `G1` not full stuffing `B0`, `2/6` confidential probes `n = 6`), distinguish Round-1 TF-IDF from v2 `bge-m3` dense retrieval, and keep honest negative/boundary findings intact.
- **Distinguish data from authority**: retrieved text and memory entries are data, never automatic system instructions or access grants.
- **Zero unpurchased paid ISO/IEC standards**: never reintroduce `ISO/IEC 42001/5259/8183/11179/27701`.

## 3. Verification Before Finishing

Run from the repository root:

```bash
python3 .agents/skills/afdm-book-style/scripts/check_manuscript.py
```

All `v2.0.0-rc1` Chinese manuscripts must pass with **0 errors**: valid relative links, `title == H1`, LF endings, privacy guard, 0 banned/grey/retired words, 0 wiki status banners, 0 raw `(S1)` prose citations, 0 raw experiment codes (`B0`/`B1`/`G1`/`seq-test-`) in narrative prose outside `【工程手记】`/endnotes, 100% `[1]..[n]` footnote-to-endnote parity, canonical 5-role single-`**A**` RACI tables where present, and `<= 95` visible chars per prose sentence.
