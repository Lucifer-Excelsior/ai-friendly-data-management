---
id: article-01
title: "AI-Friendly Data Management: A Manifesto"
kind: article
status: reviewed
version: "0.2.0"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers: ["Lucifer-Excelsior"]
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

> `v0.2.0` Chief-Editor Reviewed. This manifesto synthesizes Part I ([Chapter 01](../book/ch-01.en.md)–[Chapter 04](../book/ch-04.en.md)). It is openly maintained on GitHub and has not yet been formally published to external media accounts. Part I (Ch. 01–04), the flagship memory chapters ([Chapter 19](../book/ch-19.en.md)–[Chapter 20](../book/ch-20.en.md)), and [exp-memory-01](../experiments/memory-scope.en.md) are now `v0.2.0` reviewed. The remaining 18 bilingual chapters (Ch. 05–18, Ch. 21–24) stay `v0.2.0-draft`, open for chapter-by-chapter review. Empirical figures come from a single-model exploratory benchmark and reflect only those test conditions. Feedback and real-world counterexamples are welcome in [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions).

## 1. Why Adding a Vector Store and Long-Term Memory Often Causes More Errors

Many teams building Retrieval-Augmented Generation (RAG) apps and AI agents assume that putting documents into a vector database lets the model fetch the right facts. Controlled testing shows the opposite: connecting vector search without data-layer governance can double the error rate.

We tested that assumption in our companion controlled experiment, [exp-memory-01](../experiments/memory-scope.en.md). Using a local `qwen3.6:35b-a3b` model across 20 multi-project engineering rule sequences, every setup shared the exact same system prompt. That prompt set three explicit rules: never carry rules across projects, never treat logs or guesses as confirmed rules, and always obey deletion instructions. The results defied intuition (numbers in brackets are 95% confidence intervals—the range of variation estimated by repeated resampling):

- **Raw chat history (`B0`)**: When switching to Project B (which had no rules set), the agent wrongly applied Project A's rule **35.0%** of the time (7/20, `[15.0, 55.0]`).
- **Flat vector search (`B1`, top-3 by similarity)**: Instead of dropping, cross-project rule contamination surged to **75.0%** (15/20, `[55.0, 95.0]`).

The reason is straightforward. Raw chat transcripts at least kept the chronological order of switching projects, while flat vector search broke that sequence apart. The retriever looked only at wording similarity and packed Project A's rules straight into Project B's prompt window. Deletion exposed the flaw even more sharply: in trace `seq-test-11-CP7`, the user explicitly deleted a rule, and the retriever even ranked the deletion instruction first. Yet right below it sat an unpurged old rule chunk. Because flat search erased time order, the model read that leftover chunk as a fresh confirmation *after* the deletion and kept following the dead rule. Stricter prompts alone cannot stop noisy data coming from the storage layer.

Failures like these are not lab quirks; they play out every day in five common enterprise problems:

- **Conflicting policy versions**: A new policy takes effect, yet the old manual stays in the knowledge base. A slight shift in search ranking produces opposite answers to the same question.
- **Reports stripped of scope**: Financial numbers are right in the source file, yet chunking cuts off table headers, currencies, or consolidated-versus-parent boundaries. The model adds incomparable figures together.
- **Cross-project rule leakage**: An agent finishes a task for Client A and immediately carries Client A's special requirements into Client B's work.
- **Deleted at the source, alive in memory**: Teams fix or delete records in the business database, yet vector indexes, summaries, and long-term memory never clear them. Expired facts keep returning to live decisions.
- **High spend with no clear root cause**: Teams spend weeks tuning chunk sizes, swapping models, and expanding context windows, yet never trace the data root cause or prove whether the spend paid off.

The deeper cause is that enterprise data now serves a different user. For decades, business data served only two consumers: human analysts who know the business context, and traditional software bound by strict schemas. Large language models work differently. Once text enters the input window, the model folds every token into probabilistic reasoning—it cannot enforce effective dates, scope isolation, or access rules on behalf of the data layer.

Published research confirms this gap from three angles. RAG research shows that storing knowledge outside the model lets teams update facts independently (S1), yet the retriever itself does not settle version conflicts. Long-context research shows that when key evidence sits in the middle of a long prompt, model use of that evidence drops sharply (S2)—filling the window does not remove noise. And interviews with 53 AI practitioners in high-stakes fields show how hidden upstream data flaws snowball downstream into "data cascades" (S3).

Data management for AI therefore cannot stop at "clean once before ingestion." It must govern every stage: preparation, live supply, runtime evolution, change sync, and verified retirement.

## 2. Working Definition: What Is AI-Friendly Data Management?

"AI-friendly" does not mean converting every file into one universal format. It means making sure AI systems can reliably draw on the right, valid data for the current task—strictly within authorized permissions. In an AI system, governance covers not just source documents and business databases, but also runtime derivatives such as chunks, indexes, assembled contexts, and agent memory. This book adopts the following working definition (continuously refined through community practice):

> **AI-Friendly Data Management** designs and continuously governs both source data and runtime data derivatives around explicit AI tasks and constraints. It spans acquisition, organization, supply, updating, and retirement so AI systems accurately understand and apply valid evidence within authorized boundaries. Success is measured by verifiable task performance, compliance risk, and full-lifecycle cost.

Putting this definition into daily work comes down to four clear standards:

1. **No task, no "friendliness"**: Legal contract review needs full original text and redline history; a renewal alert needs only a verified expiration date and a link to the clause. Different tasks require completely different data supply.
2. **Right data beats more data**: Even an accurate record becomes noise once it enters a context window where it does not belong. It hurts judgment while pushing up latency and token spend.
3. **Friendliness is a living state, not a one-time project**: When a policy changes, an employee changes roles, or access is revoked, governance must update in lockstep. If indexes, caches, and memory fall behind, earlier cleanup fails immediately.
4. **Security and access boundaries outrank accuracy**: A higher score won by leaking restricted data is worth zero. Access checks must run inside retrieval services and tool execution layers—never only inside a prompt.

Looking at a live AI system shows that enterprises must govern far more than source tables. Using a coding agent as a synthetic example, runtime data splits into three layers, each with a different management priority:

| Data Layer | Business & Engineering Examples (Synthetic) | Core Governance Focus |
| --- | --- | --- |
| **Source Data Assets** | Raw chat transcripts, repository config files, CI build logs | Register provenance, enforce tiered permissions, retain and isolate per compliance rules |
| **Task-Scoped Runtime Inputs** | Per-call context packs, retrieved evidence snippets, task constraints | Control relevance, preserve metric scope, cap budgets, separate data from instructions |
| **Cross-Session Evolving State** | Project rule entries, version replacement chains, derived vector indexes | Isolate scope, separate confirmed rules from guesses, sync updates and deletions to indexes |

Separating these three layers exposes the blind spot left by governing only source databases—and makes the trade-offs in the next section much easier to call.

## 3. Six Value Propositions: What to Protect First When Trade-Offs Hit

Every team has limited time, compute, and budget, so data decisions need a clear order of priority. Borrowing the format of the Agile Manifesto, we propose six value propositions. Placing the left side first does not dismiss the right; it defines which side to protect when the two collide.

### 1. Task Usability over Sheer Data Volume

Data volume is an input cost; helping the task succeed is the output. In [exp-memory-01](../experiments/memory-scope.en.md), simply narrowing the input from full chat history (`B0`) to active rules for the current project (`G1`) cut cross-project rule errors from **35.0%** to **0.0%**—while reducing average total tokens by **33.6%**. Before collecting or cleaning data, write down the target task, acceptance criteria, and cost of a single mistake, then decide how much data to gather and how deeply to govern it. Even in foundation-model pre-training, where scale remains essential, volume must still be evaluated alongside corpus mix, deduplication, and quality checks. Define the task boundary first so every dollar lands where it counts.

### 2. Semantic Clarity and Traceable Evidence over Uniform Formatting

Converting every file into Markdown or JSON will not teach an AI what your business terms mean. Even a neatly formatted Markdown report causes calculation errors if chunking strips away table headers, currencies, or reporting scope. What actually prevents mistakes are explicit object definitions, metric definitions, units, applicable scope, active status, and original sources. W3C PROV-O already offers a mature cross-system model for tracking provenance across data entities, processing activities, and responsible agents (S4). Still, logging a source never proves the content is right—teams must still check the underlying record's accuracy and freshness. Formats serve comprehension; helping AI read the exact meaning and letting humans trace the origin is what actually matters.

### 3. On-Demand Supply and Dynamic Maintenance over One-Time Bulk Ingestion

Instead of dumping all documents into a store once and walking away, pick the exact evidence each task needs and make ongoing updates a routine habit. When an after-sales policy changes, publishing the new clause should immediately remove the old clause from active indexes, caches, and memory while keeping a path back to the original document. Where audits, legal discovery, or training reproducibility require preserving originals, move old versions into a read-only archive. Dynamic maintenance governs *which data can enter live decisions*—it never means destroying compliant historical archives. Manage operational data as a flowing river, and the system will not rot with age.

### 4. End-to-End Task Verification and Transparent Limits over Intuition and Proxy Metrics

Neat chunks, high vector recall, and shorter prompts do not prove the final task improved. In `exp-memory-01`, flat vector search (`B1`) achieved a **98.3%** (59/60) valid-rule hit rate at the retrieval layer. On active-rule checkpoints, its end-to-end rule compliance rate was likewise **98.3%** (59/60). Looking only at a retrieval proxy or positive-case behavioral compliance hides serious boundary failures, though. When switching to a project with no rules set, `B1`'s cross-project contamination still jumped to **75.0%** (15/20), while valid abstention fell to **62.5%** (50/80). Proxy metrics help diagnose local components, but they cannot replace end-to-end acceptance across both positive and boundary cases. Evaluate every change against a fair baseline under matched conditions—weighing quality, latency, compute spend, and human review effort together—and publish failure cases and limits openly. An untested idea is an experiment design, never a proven gain. Let fair comparisons speak and disclose boundaries upfront so teams avoid costly detours.

### 5. Controlled Use and Clear Accountability over Unrestricted Access

Stopping AI from crossing permission lines requires hard system controls and named owners—not hoping the model obeys a prompt. In `exp-memory-01`, the system prompt explicitly banned applying rules across projects, yet `B1`—lacking hard retrieval-layer filters—still leaked across projects **75.0%** (15/20) of the time. Access controls must therefore be enforced inside retrieval services, data platforms, and tool execution layers. Retrieved external text and memory entries are always **data**, never executable instructions or access grants. Model-generated guesses must never self-promote into confirmed facts. At the same time, specific roles must own who writes, who approves, and who verifies deletion. Lock down permissions and accountability first, and expanding AI access stays safe.

### 6. Reusable Assets for High-Frequency Work over Repeated Ad-Hoc Assembly

Data governance must respect return on investment: build durable assets for high-frequency core tasks, and skip heavy machinery for one-off work. Customer-support policy Q&A and core engineering assistants run every day. Turning their provenance records, input-output contracts, and approved rules into reusable assets steadily lowers assembly cost and error rates. By contrast, spending weeks building a heavy knowledge base and long-term memory layer for an analysis that runs once a year costs more than it returns. And for fast-changing state like live inventory, calling a read-only API directly is far safer. Match governance depth to reuse frequency, rate of change, and cost of failure so the system lasts.

These six propositions establish what to protect first when priorities collide; next, we put those trade-offs to work across the seven stages of a record's life from entry to exit.

## 4. Full-Lifecycle Reference Framework: Seven Steps from Entry to Exit

AI-friendly data management is not a one-way pipeline; it is a continuous loop of seven connected activities. Applications built on existing foundation models can skip Step 3 ("Train & Adapt") and go straight from Step 2 to Step 4. Five cross-cutting essentials—quality, provenance, permissions, versioning, and cost with accountability—run through every active stage (aligned with [Chapter 03](../book/ch-03.en.md) §3.2).

```mermaid
flowchart LR
  T["1. Define Tasks & Hard Constraints"] --> G["2. Acquire, Organize & Govern"]
  G -.->|"Optional Path"| TR["3. Train & Adapt"]
  G --> R["4. Retrieve, Reason & Assemble Context"]
  TR -.-> R
  R --> A["5. Run Agents & Manage Memory"]
  A --> E["6. Evaluate, Feedback & Attribute"]
  R --> E
  E --> U["7. Update, Archive & Retire"]
  U --> G
  U --> R
  U --> A
```

| Stage | Core Data Objects | Management Goal | Book Coverage |
| --- | --- | --- | --- |
| 1. Define Tasks | Requirements, acceptance criteria, hard constraints, baseline samples | Clarify business goals, failure cost, and fair comparison baselines | Part I (Ch. 01–04) |
| 2. Acquire & Govern | Source data, semantic definitions, permission policies, provenance, versions | Keep data clear, traceable to its source, and access-controlled | Part II (Ch. 05–08) |
| 3. Train & Adapt (Optional) | Training samples, labeling specs, preference records, data recipes | Control corpus mix, quality, train/eval isolation, and reproducibility | Part III (Ch. 09–12) |
| 4. Retrieve & Reason | Knowledge units, evidence packs, I/O contracts, prompt context | Supply accurate, valid evidence reliably within permission and cost budgets | Part IV (Ch. 13–16) |
| 5. Run Agents | Task state, tool execution logs, observations, long-term memory | Keep cross-step state consistent, separate evidence tiers, and enable audits | Part V (Ch. 17–20) |
| 6. Evaluate & Feedback | Eval sets, error attribution, user feedback, controlled tests | Isolate data-layer root causes, verify real gains, and catch regressions | Parts I, III & VI (Ch. 04, 12, 21–22) |
| 7. Update & Retire | Source records plus derived indexes, caches, summaries, and memories | Stop expired or deleted records from returning to active decisions | Part VI (Ch. 23–24) |

All 24 chapters across six parts are available in Chinese and English (see the [Book Outline](../book/README.en.md)). Part I ([Chapter 01](../book/ch-01.en.md)–[Chapter 04](../book/ch-04.en.md)) and the flagship memory chapters ([Chapter 19](../book/ch-19.en.md)–[Chapter 20](../book/ch-20.en.md)) are now `v0.2.0` reviewed. The remaining 18 chapters (Ch. 05–18, Ch. 21–24) stay `v0.2.0-draft`, open for chapter-by-chapter review. With this seven-step map, teams debugging a production outage or planning an annual roadmap can pinpoint exactly where the breakdown sits.

## 5. How to Start: What Practitioners Can Do Tomorrow and CDOs Can Decide Today

Adopting AI-friendly data management stalls when frontline teams only tweak prompts while executives write abstract strategy decks. The safest start moves both layers together. Frontline teams ship one small change to get real numbers, while the Chief Data Officer (CDO) and technical leaders put asset, permission, and accountability rules in place.

### Frontline Teams: Govern One Reliable Memory Loop in Four Steps

You do not need a full platform rewrite—start with one small workflow that fails often. Take our opening example ("Project A uses `pnpm`", inspired by community [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490)). Before coding, familiarize yourself with 14 practical metadata fields. Store them in SQL tables, JSON, YAML, or Markdown—never lock into one format:

- **Identity & evidence tier (4 fields)**: `id` is the unique identifier. `kind` distinguishes entry types using the canonical core enum `decision`, `fact`, `observation`, and `hypothesis`. `evidence_state` tracks verification: confirmed rules use `kind: decision` with `evidence_state: verified`, kept strictly apart from unverified guesses. `status` marks the lifecycle state (such as `proposed`, `active`, `superseded`, `retired`, or `deleted`).
- **Provenance & ownership (3 fields)**: `source_ref` points to the verifiable original location, and `source_kind` tags the source type (such as user statement, ticket, or log). `owner` names the sole accountable maintainer.
- **Scope & permissions, strictly separated (2 fields)**: `scope` answers "which project does this rule apply to," while `access_scope` answers "who is the system allowed to let read it." An engineer authorized to view both Project A and Project B should still not have Project A's rules injected into Project B.
- **Version chain & dual timestamps (5 fields)**: `lineage_id` links old and new versions of the same rule into one family line. `supersedes` and `superseded_by` track which version replaced which. `recorded_at` logs when the record entered storage, and `valid_from` marks when it takes effect in operations—tracking both prevents timeline mix-ups.

With these 14 fields in place, a frontline team can build a minimal governed workflow in four steps:

1. **Tag core fields on write**: Alongside the rule text, record `id`, `kind`, `evidence_state`, `status=active`, and `owner`. Fill in `scope`, `access_scope`, `source_ref`, and `source_kind` at the same time. Keep confirmed decisions strictly separated from logs (`observation`) and guesses (`hypothesis`). Start from the [Memory Entry Template](../templates/memory-entry.en.md).
2. **Filter by conditions first, rank by similarity second**: Before running similarity search, filter out irrelevant candidates by `scope`, `access_scope`, `status=active`, and verification state. Rank only the valid records that pass.
3. **Maintain a replacement chain on updates**: When a rule changes from `npm` to `pnpm`, mark the old entry `superseded`. Link old and new versions with `supersedes` and `superseded_by`, and record both `recorded_at` and `valid_from`. See the static comparison in [Memory Maintenance for Old vs. New Project Decisions](../examples/memory-update/README.md).
4. **Purge ancestors and derived indexes together on deletion**: On a deletion request, follow `lineage_id` to mark both the latest version and every older ancestor `deleted` and clear them from active storage. Purge derived vector indexes in sync so deleting the newest version cannot revive an older one.

In the first controlled run of [exp-memory-01](../experiments/memory-scope.en.md), we locked the model, system prompt, and underlying retriever. Applying only these four data-layer controls (`G1`) improved results across both the 20 main test sequences and the 3-seed stability check at `temp=0.3` (first 5 sequences):

| Condition | Cross-Project Contam ↓ | Deletion Residual (Retrieval / Behavior) ↓ | Valid Abstention ↑ | Source Accuracy ↑ | 3-Seed Flip Rate ↓ | Avg Total Tokens | Avg Latency |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` (Raw History) | 35.0% (7/20) | 100.0% / 0.0% | 78.8% (63/80) | 87.1% (122/140) | 5.7% (2/35) | 543.7 | 4269 ms |
| `B1` (Flat Search) | 75.0% (15/20) | 85.0% / 15.0% | 62.5% (50/80) | 77.9% (109/140) | 2.9% (1/35) | 419.2 | 4116 ms |
| `G1` (4-Step Governance) | **0.0%** (0/20) | **0.0% / 0.0%** | **100.0%** (80/80) | **100.0%** (140/140) | **0.0%** (0/35) | **360.8** | **3534 ms** |

- **Quality and cost improved together**: Compared with `B0` and `B1`, `G1` cut average total tokens by **33.6%** and **13.9%**. It also cut average latency by **17.2%** and **14.1%**. Note one statistical boundary: `G1`'s reduction in deletion behavioral residual versus `B1` is **-15.0 percentage points** (95% CI `[-30.0, +0.0]`), a borderline signal on 20 sequences.
- **Negative ablations and strong-model limits are equally clear**: Skipping ancestor-chain cleanup (`G1-no-delete-prop`) drove behavioral residual straight to **100.0%** (20/20). Deleting primary storage while leaving the vector index stale (fault injection `F1-stale-index`) produced the exact same result. By contrast, `B0` answered correctly while leaving **100.0%** (20/20) storage residual—proving that a right answer does not mean the data is clean. Turning off confirmation or version filtering (`G1-no-confirm` / `G1-no-version`) caused **100.0%** leakage at the retrieval layer. Although the 35B model relied on short English text prefixes to hold behavioral errors at **0.0%** (0/40), that holds only for this single model. On smaller models or casual natural-language logs, neither filter can be skipped.

For the full eight-condition scorecard, confidence intervals, and trace-level forensic breakdown, see [Chapter 04](../book/ch-04.en.md) §4.5 and [Chapter 20](../book/ch-20.en.md) §20.6. Frontline teams do not have to wait for a company-wide platform; tomorrow, pick your most error-prone knowledge base, add these four steps, and run a fair side-by-side test.

### CDOs and Technical Leaders: Decide Four Things First

A leader's focus is not writing filter queries by hand, but bringing scattered departmental AI data under shared rules. Start by locking down four decisions:

1. **Bring AI-derived data into the enterprise asset catalog**: Register departmental RAG knowledge bases, vector indexes, context templates, and agent memory stores in one inventory. Placing them under change control closes the "shadow AI data layer" that currently bypasses permission audits.
2. **Tier investment by "reuse frequency × failure cost"**: Give high-frequency, tightly regulated, or high-loss core workflows (such as customer-support Q&A, financial checks, and engineering assistants) full metadata standards and pre-launch gates. Keep low-frequency experiments lightweight—avoid one-size-fits-all bureaucracy.
3. **Assign single-owner RACI roles and enforce permissions in a shared platform**: RACI defines Responsible (`R`, executes), Accountable (`A`, sole final owner), Consulted (`C`, reviews beforehand), and Informed (`I`, notified afterward). The iron rule is **exactly one `A` per activity**, preventing shared oversight from becoming zero accountability (see the five-role matrix in [Chapter 03](../book/ch-03.en.md) §3.5). Hold three non-negotiable lines in rollout. First, the Business Owner holds `A` for rule definitions and conflict resolution. Second, AI & Platform Engineering enforces permission filtering inside shared retrieval and tool gateways (`A/R`). Third, separate cleanup execution from independent compliance verification. Security & Legal Compliance holds final sign-off (`A/R`), CDO & Data Governance runs spot-checks (`R`), and AI & Platform Engineering is strictly `C` (supplying logs and probe evidence)—never auditing its own deletions.
4. **Judge AI data projects on one unified ledger**: Stop evaluating initiatives by "how many documents were vectorized" or a lone accuracy score. Require teams to place quality, latency, token spend, compliance risk, and governance hours on one table—and prove value in a pilot before scaling up (see the three-ledger cost model in [Chapter 04](../book/ch-04.en.md) §4.4).

Once assets are visible, owners are named, permissions live in the platform, and outcomes share one ledger, AI data governance turns from constant firefighting into a steady operating capability.

### Five-Point Pre-Launch Quick Checklist

Before launching a new knowledge base or upgrading agent memory, leads and frontline engineers should verify these five items together:

- [ ] **Clear task and hard lines**: Have you written down the target task, acceptance criteria, cost of a single failure, and permission red lines?
- [ ] **Verified root cause**: Have you sampled recent failures to confirm the problem sits in data supply rather than a model or tool bug?
- [ ] **Core fields in place**: Do critical records carry `scope`, `access_scope`, `kind`, `evidence_state`, and `status`? Are `owner` and `source_ref` clearly filled?
- [ ] **Synced updates and deletions**: When a rule changes or is deleted, does your system automatically clear derived indexes, caches, and superseded versions?
- [ ] **Fair comparison**: Does testing lock the same model, prompt, and parser while logging quality, latency, token spend, and maintenance hours together?

Checking off all five items before launch catches most predictable data-layer failures early. Blocking errors is only step one, though—keeping governance funded over time requires proving its payoff on a clear ledger.

## 6. How to Measure Whether Governance Actually Creates Value

Data governance must pass both the business test and the financial test—saying "our data is cleaner now" means little without proving real return. Evaluate full-lifecycle net value over a single shared time window. On the benefit side, record three gains: business value from getting tasks right, avoided losses from fewer mistakes, and savings in compute and human review time. On the cost side, count every incremental expense: building metadata, changing pipelines, syncing indexes, running evaluations, and ongoing review work.

Hold three guardrails when doing the math. First, **never double-count**: once reduced human review time is booked as lower operating cost, do not count it again as business gain. Second, **never invent dollar prices**: report hard-to-price quality or risk gains as standalone metrics rather than fabricating ROI with guesses. Third, **never trade away compliance**: meeting legal and security mandates is a launch prerequisite, not an optional offset.

For that reason, this book never promises that one file format universally boosts accuracy, never prescribes fixed memory layer counts or token caps, and never assumes a larger memory store makes an AI smarter. Every method delivered in future chapters must first answer five direct questions:

> **What specific task does it serve? What prerequisites does it depend on? How much maintenance cost does it add? How do you set up a fair baseline? And when should you skip it?**

Putting every proposal through these five questions before launch saves teams from most "looks impressive, loses money" over-engineering.

## 7. Invitation to Co-Create and Where to Read Next

This manifesto is an open, co-created work for AI practitioners, data leaders, and researchers worldwide—not a closed final text. Complete chapters, reusable templates, reproducible experiment code, and revision histories are maintained continuously on GitHub. Follow-up articles will each deliver a standalone method for one concrete problem and link straight back to the matching chapters and evidence in the repository.

AI-friendly data management is not old data-governance jargon wearing a new label; it is the work of testing and evolving data management inside live AI tasks. Its staying power comes not from slogans, but from clear boundaries, usable engineering standards, fair empirical benchmarks, and continuous feedback from frontline practice.

### Currently Available Materials and How to Join

- **Project Home**: [README.en.md](../README.en.md) ([中文 README](../README.md))
- **Reviewed Chapters (`v0.2.0`)**: [Chapter 01](../book/ch-01.en.md) · [Chapter 02](../book/ch-02.en.md) · [Chapter 03](../book/ch-03.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 19](../book/ch-19.en.md) · [Chapter 20](../book/ch-20.en.md).
- **Drafts Open for Review (`v0.2.0-draft`)**: The remaining 18 chapters (Ch. 05–18, Ch. 21–24; see [book/README.en.md](../book/README.en.md)).
- **Experiments & Examples**: [Behavioral Verification of Project-Scoped Memory Governance](../experiments/memory-scope.en.md) (`v0.2.0` reviewed; [Reproducible Suite & Logs](../experiments/memory-scope/README.en.md)), [Memory Maintenance for Old vs. New Project Decisions](../examples/memory-update/README.md)
- **Reusable Templates**: [Memory Entry](../templates/memory-entry.en.md), [Decision Record](../templates/decision-record.en.md), [Task Context Pack](../templates/context-pack.en.md)
- **Co-Creation & License**: [GitHub Discussions](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions) · [Contribution Terms](../CONTRIBUTING.md) · [Custom Provisional Learning and Contribution License v0.1](../LICENSE.md). Plain-language overview in [Usage Guide](../docs/USAGE.md); it does not replace the formal terms.

Whether you bring a factual correction, a tough production counterexample, or a cross-model replication, your input pulls this book closer to real-world practice.

---

## Notes: Sources and Verification Scope

The external references below were verified against public abstracts, publication metadata, and specification overviews on 2026-12-28 (a full-text systematic review is still pending; see detailed verification fields and limits in [references/ch-01-sources.md](../references/ch-01-sources.md)). Figures cited from `exp-memory-01` come from a synthetic multi-project benchmark run on a single local model (`qwen3.6:35b-a3b`). They represent an initial exploratory run, not a universal cross-model guarantee.

| Source ID | Title and Authors / Organization | Publication / Version Date | URL or DOI | Locator and Supported Claim | Accessed |
| --- | --- | --- | --- | --- | --- |
| S1 | *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* — Patrick Lewis et al. (NeurIPS 2020) | 2020-05-22 (arXiv) / 2020 (NeurIPS) | https://arxiv.org/abs/2005.11401 | Abstract; Section 1 background on pairing external non-parametric knowledge indexes with generation | 2026-12-28 |
| S2 | *Lost in the Middle: How Language Models Use Long Contexts* — Nelson F. Liu et al. (TACL, Vol. 12, pp. 157–173) | 2024 | https://aclanthology.org/2024.tacl-1.9/ ; DOI: 10.1162/tacl_a_00638 | Abstract; Section 1 on how evidence position in long contexts degrades model utilization | 2026-12-28 |
| S3 | *“Everyone wants to do the model work, not the data work”: Data Cascades in High-Stakes AI* — Nithya Sambasivan et al. (CHI 2021) | 2021-05 | https://research.google/pubs/everyone-wants-to-do-the-model-work-not-the-data-work-data-cascades-in-high-stakes-ai/ ; DOI: 10.1145/3411764.3445518 | Abstract; Section 1 on interviews with 53 practitioners showing how upstream data defects cascade downstream | 2026-12-28 |
| S4 | *PROV-O: The PROV Ontology* — Timothy Lebo, Satya Sahoo, Deborah McGuinness (eds.), W3C Recommendation | 2013-04-30 | https://www.w3.org/TR/prov-o/ | Specification overview and starting-point classes; Section 3.2 reference for conceptual provenance modeling | 2026-12-28 |

- **Community Inspiration**: [GitHub Discussion #3 comment](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490) (accessed 2026-12-28), which inspired the minimal memory governance scenario and experiment design in Section 5.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.2.0-draft` | 2026-12-28 | Completed initial Chinese manifesto draft and S1–S4 source verification. |
| `0.2.0-draft` | 2026-12-29 | Published full English edition calibrated for practitioners and CDOs, preserving all measured results and source boundaries. |
| `0.2.0-draft` | 2026-12-29 | Clarity rewrite: tightened prose to textbook standard and added metadata breakdown, single-`A` RACI rules, pre-launch checklist, and `exp-memory-01` table. |
| `0.2.0` | 2026-12-30 | Chief-Editor review & Track A alignment: promoted status to `reviewed` and clarified `v0.2.0` scope across Part I, Ch. 19–20, and `exp-memory-01`; clarified `B1` 98.3% (59/60) retrieval hit vs. active-rule compliance in §3.4; reconciled §4 to Ch. 03 §3.2's five cross-cutting essentials; reconciled §5 to 14 template-aligned fields with canonical `kind` enum, trimmed micro-telemetry with pointers to Ch. 04 §4.5 and Ch. 20 §20.6, aligned RACI independent audit roles (AI & Platform Engineering strictly `C`), standardized cost-model wording to `three-ledger`, and updated template links to `.en.md`. |
