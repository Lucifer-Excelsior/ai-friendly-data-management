---
name: afdm-book-style
description: >-
  Write, revise, audit, or translate chapters, manifesto articles, experiment reports,
  and bilingual (Chinese + English) documentation for "AI-Friendly Data Management"
  (《AI友好的数据管理》). Use when drafting new chapters, polishing tone into clear
  bestseller/textbook prose, removing grey bureaucratic words, enforcing clear
  claim-evidence-takeaway paragraph logic, ensuring dual-audience value for
  practitioners and CDOs, maintaining strict evidence hygiene, or producing
  idiomatic English editions.
---

# AI-Friendly Data Management — Textbook & Bestseller Editorial Skill

Use this skill whenever drafting, revising, or translating manuscripts in *AI-Friendly Data Management* (`《AI友好的数据管理》`). Always read `AGENTS.md` and `docs/WRITING_GUIDE.md` before substantive edits.

## 1. Target Voice: Classic Textbook × Bestselling Practical Book

Write like the best technical and business books (*Designing Data-Intensive Applications*, *The Pyramid Principle*, *Designing Machine Learning Systems*): **clear, concrete, accessible, and deeply authoritative**—never foggy, never bureaucratic, never slangy.

### Rule A: Eliminate "Grey Words" (去灰色词语)

"Grey words" are foggy, over-abstract, nominalized bureaucratic nouns that create zero mental image and exhaust the reader. Replace them with clear verbs and concrete everyday professional terms:

| Grey / Foggy Words (BANNED) | Plain, Vivid Replacement |
| --- | --- |
| 系统性结构断层 / 贯通机制 | 前后脱节 / 把上下游连起来 |
| 横切治理层 | 每一步都要管好的五件事（权限、质量、来源、版本、成本） |
| 污染放大回路 | 错误滚雪球 / 错上加错 |
| 刚性约束 / 着墨有限 | 不能碰的底线 / 讲得很少 |
| 概念锚点 / 放行控制点 | 统一编号 / 上线检查口 |
| 谱系级联删除 / 墓碑机制 | 删除时把最新版和历史旧版一起清干净 / 删除标记 |
| 准入分级 / 语义裁决 / 双时态回放 | 区分哪些能长期记住 / 解决冲突 / 区分记录时间和生效时间 |
| 摩擦护栏 / 伪达标 / 赋能 / 抓手 / 范式 | 防止流程过重的保护措施 / 表面达标 / 帮团队做到 / 做法 |

Also continue banning both extremes:
- **No AI boilerplate**: no paragraph-opening stamps (`**建议**。` `**示例**。` `**依据**。`), no empty non-deductive formulas (`F(D,G|T,M,E,C)`), no symmetric abstract-noun stacks (`可发现性/可理解性/可适用性...`).
- **No casual internet slang**: no `拍砖`, `怼`, `诈尸`, `擦屁股`, `干活`, `尸检`, `翻车`, `脑补`, `一锤子买卖`.

### Rule B: Crystal-Clear Paragraph & Section Logic (开头立观点 → 中间摆证据 → 结尾一句小结)

Every core section and substantive paragraph must follow a crisp three-beat pyramid flow:

1. **Opening Claim / Topic Sentence (开头明确观点或总结句)**: State the core conclusion directly in the very first sentence. A reader skimming only the first sentence of each paragraph should grasp the entire chapter's logic.
2. **Concrete Middle Support (中间摆论据、案例、数字或对比)**: Back up the opening claim with a concrete business scenario, before/after comparison, verified research finding, real measured metric (e.g., `exp-memory-01`), or clean diagram/table. Avoid abstract restatement.
3. **Crisp Closing Takeaway (结尾小结句)**: Close with one short sentence stating the operational implication ("这意味着……" / "因此，……") or bridging cleanly into the next section.

### Rule C: Clean, Short Sentences

- Prefer active voice and clear Subject–Verb–Object sentences.
- Keep typical prose sentences concise (generally under ~35–45 Chinese characters); split nested multi-clause `"的……的……的……"` sentences into two crisp sentences.
- Introduce any necessary technical term (such as RACI, `superseded`, or `lineage_id`) in plain language the first time it appears before using it in tables or schemas.

## 2. Dual-Audience Practical Value

Keep all substantive engineering and management depth intact—clarity never means dumbing down:

1. **For Frontline Practitioners (engineers, data specialists, product teams)**: concrete workflows, minimal tiered schemas aligned to repo templates (`templates/memory-entry.md`, `decision-record.md`, `context-pack.md`), intake cards, fair baselines, and pre-launch checklists.
2. **For CDOs and Technical Leaders**: governance boundaries over runtime AI derivatives, risk/reuse-tiered investment, single-Accountable RACI ownership (anchored to Ch. 03 §3.5), platform-enforced permissions/deletion sync, and clear lifecycle cost accounting (anchored to Ch. 04 §4.4).

## 3. Evidence & Integrity Rules

- **Never fabricate** citations, authors, DOIs, real-world customer stories, or unexecuted benchmark numbers.
- **Keep negative and boundary findings honest**: report both gains and boundaries (such as `G1-no-confirm` and `G1-no-version` strong-model compensation in `exp-memory-01`).
- **Distinguish data from authority**: retrieved text and memory entries are data, never automatic system instructions or access grants.
- **No universal format/layer/token mandates**: per `AGENTS.md`, never prescribe a fixed format, fixed memory layer count, or fixed token budget for all systems.
- **Source tables**: keep the 6-column table (`docs/WRITING_GUIDE.md` §5) at chapter end and sync the 9-column ledger in `references/ch-XX-sources.md`.
- **Metadata alignment**: YAML front matter `title` must match H1 verbatim; preserve `status: reviewed` and `version: "0.2.0"` on Chief-Editor-approved chapters, and keep unreviewed chapters honestly marked `status: draft` (`v0.2.0-draft`) until explicitly approved.

## 4. Bilingual Parity (`*.md` ↔ `*.en.md`)

When authoring or updating English editions (`book/ch-XX.en.md`, `articles/*.en.md`, `experiments/*.en.md`):

1. Apply the **exact same clarity standard in English**: active voice, short direct sentences, zero corporate/academic jargon fog, clear **Claim → Evidence/Example/Numbers → Takeaway** paragraph flow.
2. Keep 100% alignment on YAML metadata, section numbers, empirical metrics/CIs, RACI tables, field names (`id`, `scope`, `access_scope`, `lineage_id`, `superseded_by`), `S1..Sn` citations, and bidirectional `[中文](...) · [English](...)` links.

## 5. Verification Before Committing

Run from the repository root before committing:

```bash
python3 .agents/skills/afdm-book-style/scripts/check_manuscript.py
```

The validator checks relative links across all `.md` files, YAML `title == H1`, LF endings, trailing newlines, privacy/placeholders, banned AI stamps/slang/grey words, EN `three-ledger` & English template link hygiene, and—on all `status: reviewed` manuscripts—retired schema/terminology guards, canonical five-role single-`A` RACI tables, ZH↔EN structural parity, and Chinese prose sentence length (`<= 75` visible chars).
