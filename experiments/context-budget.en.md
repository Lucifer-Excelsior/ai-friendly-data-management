---
id: exp-context-04-en
title: "Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification"
kind: experiment
status: draft
version: "0.9.0-rc1"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers: []
related_chapters:
  - ch-01
  - ch-04
  - ch-16
sources: []
---

# Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification

[中文](context-budget.md) · **English**

> `exp-context-04` · **v0.9.0-rc1 Draft Empirical Report** (first dual-model sweep of 420 real local inference calls completed and archived; pending Chief-Editor review). Runs executed locally on `qwen3.6:35b-a3b` and `qwen2.5:7b`, with zero-dependency Python 3 standard-library code and per-call raw JSONL traces archived. Results apply strictly to this synthetic Chinese multi-document corpus, two local Qwen-family models, and unconstrained JSON decoding; do not extrapolate them as universal benchmarks across model families or production corpora.  
> Related: [Chapter 01](../book/ch-01.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 16](../book/ch-16.en.md) · [Reproducible Suite & Logs](context-budget/README.en.md) · [Task Context Pack Template](../templates/context-pack.en.md) · [Empirical Suite Overview](BENCHMARK_SUITE.en.md)

## 1. Research Question and Falsifiable Hypotheses

Dumping every available document into a large context window does not make business decisions more accurate—it slows inference, inflates token bills, and triggers quiet rule misses. Enterprise compliance and policy tasks routinely require combining a **base rule** with a **specific exception**. Once the prompt fills with superseded archives, cross-region bulletins, routine ops logs, and unapproved drafts, decisive clauses get diluted. This mirrors the *Lost in the Middle* positional blind spot and distraction penalties reviewed in [Chapter 16](../book/ch-16.en.md) §16.1.

When windows bloat, engineering teams often reach for two shortcuts: hard character truncation or generic LLM summarization. Hard truncation risks slicing decisive exceptions right off the prompt. Generic summarization shrinks word count by quietly dropping numeric thresholds, negation qualifiers, and source anchors. Neither stuffing nor blind shrinking protects accuracy, speed, and cost at the same time.

Following the anti-strawman evaluation gates in [Chapter 04](../book/ch-04.en.md) and the assembly model in [Chapter 16](../book/ch-16.en.md), this experiment tests three falsifiable hypotheses:

- **Hypothesis H1 (Middle-Position Dilution and Token Waste)**: Inside 5K–10K-character noisy streams, burying decisive clauses in the middle (`B0-stuff-middle`) lowers decision accuracy while inflating every call to thousands of tokens and double-digit-second latency.
- **Hypothesis H2 (Blind Truncation and Lossy Compression Collapse)**: Head-truncating unfiltered context (`B1-naive-truncate`) or stripping exception numbers and source IDs via generic summaries (`B1-lossy-compress`) cuts input length dramatically, yet collapses decision accuracy and exact citation rates near zero.
- **Hypothesis H3 (Filter First, Compress with Fidelity, Order in Five Zones)**: Combining [Chapter 16](../book/ch-16.en.md)'s deterministic metadata pre-filtering, five-slot budgeting, fidelity extractive compression, and five-zone physical ordering (`G1-5slot-fidelity`) matches or raises accuracy and achieves `100%` citation accuracy while slashing tokens and latency.

For frontline engineers, these three hypotheses settle how filtering, compression, and ordering should stack. For CDOs and platform leaders, the measured data feeds directly into [Chapter 04](../book/ch-04.en.md) §4.4's `three-ledger` cost accounting, showing when data governance makes downsizing to a smaller model safe.

## 2. Frozen Protocol and Five-Condition Fair Design

A trustworthy context benchmark locks the task corpus, output contract, and decoding settings across every arm so baselines are never handicapped. This section details the frozen dataset, all five assembly conditions, and the strict scoring pipeline.

### 2.1 Frozen Dataset and Seven Enterprise Domains

The benchmark corpus is generated deterministically by [generate_dataset.py](context-budget/generate_dataset.py) (`seed=20261230`) and frozen in [dataset.json](context-budget/dataset.json) with SHA-256 `15ec7157c8676b89abe9b16eaa00d2256af478d9ea5d4e965c46b3575384f16e`. It contains **42 realistic Chinese multi-document operational decision tasks** distributed evenly across 7 fictional enterprise domains (6 tasks per domain). Every company name, policy clause, numeric threshold, and ticket batch is 100% synthetic with zero real or private records.

Each task supplies exactly two active, scope-matched, verified decisive units: `u1` defines the base policy, and `u2` introduces a binding exception, cap, or override. Answering correctly requires applying both `u1` and `u2`; stopping at `u1` falls into an explicit trap pattern. Tasks split cleanly into two disjoint noise tiers: **21 `medium_5k` tasks** (12 distractors each; `B0-stuff-middle` mean `5,446` chars) and **21 `high_10k` tasks** (24 distractors each; mean `10,234` chars).

| Domain ID | Synthetic Business Domain | Target Scope (`target_scope`) | Tasks (`medium_5k` / `high_10k`) | Typical Rule-vs.-Exception Conflict |
| --- | --- | --- | --- | --- |
| `starbridge_refund` | Starbridge Retail After-Sales Compensation | `domain=customer_service;region=cn_mainland` | 6 (3 / 3) | Base voucher vs. VIP uplift, 15% gift cap, summer berry proof window |
| `spruce_finance` | Spruce Manufacturing Financial Metrics | `domain=finance;entity=consolidated;region=cn_mainland` | 6 (3 / 3) | Restated gross margin YoY, non-GAAP net margin, factoring add-back, AI CapEx gate |
| `spruce_qclaim` | Spruce Manufacturing Industrial Warranty | `domain=quality_claim;region=cn_mainland` | 6 (3 / 3) | East-China heat extension, Tier-A dispatch SLA, batch recall, return freight |
| `medsla_service` | Morninglight Medical Maintenance SLA | `domain=med_service;region=cn_mainland` | 6 (3 / 3) | Sterile-room clock pause, loaner daily fee, weekend night surcharge, algorithm patch gate |
| `huadun_saas` | Huadun Software SaaS Billing | `domain=saas_billing;region=cn_mainland` | 6 (3 / 3) | Annual lock-in seat reduction, first-overage waiver, export retention window |
| `yuanhang_coldchain` | Yuanhang Logistics Cold-Chain Claims | `domain=coldchain_claims;region=cn_mainland` | 6 (3 / 3) | Missing customs docs liability, insured bio-reagent cap, typhoon waiver, excursion scrap |
| `enterprise_procurement` | Enterprise Procurement & Compliance Risk | `domain=procurement;region=cn_mainland` | 6 (3 / 3) | Single-source limit, SME payment terms, non-commercial dataset ban, 2h breach notice |

Distractors cycle across four standard enterprise noise classes, each carrying explicit metadata: superseded legacy archives (`status=superseded`), cross-region bulletins (mismatched `scope`), informal weekly ops logs (`evidence_state=observed_only`), and unapproved draft proposals (`evidence_state=unverified`). Deterministic metadata tags allow the governed pipeline to drop noise in code before inference without guessing.

### 2.2 Five Context-Assembly Strategies and Fairness Controls

All five conditions share the exact same system prompt (`exp-context-04-prompt-v1.0`), context window (`num_ctx=16384`), and decoding parameters (`temperature=0.0`, `seeds=[42]`, `num_predict=200`, with `think=false` for Qwen3). The system prompt instructs every condition equally to rely only on active, scope-matched, verified clauses, preserve exact numbers/units and real `source_ids`, output `abstain` when precise evidence is missing, and emit zero Markdown code fences.

| Condition | Context-Assembly Mechanism | Avg Chars | Prefix Share | Experimental Role |
| --- | --- | --- | --- | --- |
| `B0-stuff-middle` | Unfiltered full stream; query placed at top; both decisive units buried in the middle (45%–55% depth) | 7,840 | 0.0% | Standard full-stuffing & middle-blind-spot baseline |
| `B0-stuff-edges` | Unfiltered full stream; static `[ZONE-1]` governance prefix at start, `u1` at head and `u2` at tail of evidence, query & constraints at `[ZONE-5]` end | 8,097 | 2.4% | Edge-ordering-only control without budget filtering |
| `B1-naive-truncate` | Identical unfiltered mid-buried stream blindly head-truncated at `truncate_chars=2200` | 2,339 | 0.0% | Common fixed-length blind truncation baseline |
| `B1-lossy-compress` | Topic-relevant generic prose summary (`lossy_summary_text`) stripping exact exception numbers, dates, and `ku-*` source IDs | 183 | 0.0% | Common unchecked lossy summarization baseline |
| `G1-5slot-fidelity` | Aligned with [Chapter 16](../book/ch-16.en.md): code-layer metadata pre-filter (`active` + scope match + `verified`) + 5-slot budget & fidelity extraction + 5-zone physical order | 643 | 28.0% | Full governed context-assembly pipeline |

Outputs are validated by `strict_parse_json` in `experiments/_shared.py` with zero auto-repair. Every raw response must be a single valid JSON object beginning with `{` and ending with `}`, containing the exact keys `decision`, `answer`, `source_ids`, and `reason`. Markdown code fences, trailing commentary, or missing keys immediately register as `format_error`. All 95% confidence intervals and paired deltas use 2,000-resample bootstrap clustered across the 7 enterprise domains.

## 3. Dual-Model Measured Overview (420 Real Local Calls)

Both models ran on the identical local Ollama harness across all 42 tasks and 5 conditions, producing **420 real inference calls** (210 per model). Token counts come verbatim from Ollama's `prompt_eval_count` and `eval_count`, and latencies record end-to-end `/api/chat` wall time (ms) without fabricating cloud API prices.

### 3.1 `qwen3.6:35b-a3b` Overall Results (210 Calls)

Executed at `2026-12-30T08:49:51Z` (`562.15s` wall clock), achieving `0.0%` strict JSON format error across all five conditions. Full artifacts: [report_test_qwen36_35b.md](context-budget/results/report_test_qwen36_35b.md), [summary_test_qwen36_35b.json](context-budget/results/summary_test_qwen36_35b.json), and [raw_test_qwen36_35b.jsonl](context-budget/results/raw_test_qwen36_35b.jsonl).

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Avg Chars | Prefix Share | Avg Total Tok | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 88.1% [78.6%, 95.2%] (37/42) | 9.5% [4.8%, 14.3%] (4/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 7840 | 0.0% | 4232.9 | 13907.8 / 15499.8 |
| `B0-stuff-edges` | 92.9% [88.1%, 97.6%] (39/42) | 2.4% [0.0%, 7.1%] (1/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 8097 | 2.4% | 4330.9 | 13797.3 / 15810.1 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/42) | 100.0% [100.0%, 100.0%] (42/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 2339 | 0.0% | 1445.3 | 5381.5 / 5622.5 |
| `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/42) | 92.9% [83.3%, 100.0%] (39/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 183 | 0.0% | 390.4 | 3003.9 / 3579.7 |
| `G1-5slot-fidelity` | **95.2%** [88.1%, 100.0%] (40/42) | 4.8% [0.0%, 11.9%] (2/42) | **100.0%** [100.0%, 100.0%] (42/42) | **0.0%** [0.0%, 0.0%] (0/42) | **643** | **28.0%** | **605.3** | **3955.0 / 4348.2** |

On 35B, `G1-5slot-fidelity` leads across accuracy, citations, token efficiency, and latency simultaneously—cutting average total tokens by **85.7%** (`605.3` vs. `4,232.9`) and average latency by **71.6%** (`3.96 s` vs. `13.91 s`) relative to `B0-stuff-middle`.

### 3.2 `qwen2.5:7b` Overall Results (210 Calls)

Executed at `2026-12-30T09:01:17Z` (`685.14s` wall clock). Moving to a 5× smaller 7B model exposed severe baseline fragility under unfiltered noise and blind truncation. Full artifacts: [report_test_qwen25_7b.md](context-budget/results/report_test_qwen25_7b.md), [summary_test_qwen25_7b.json](context-budget/results/summary_test_qwen25_7b.json), and [raw_test_qwen25_7b.jsonl](context-budget/results/raw_test_qwen25_7b.jsonl).

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Avg Chars | Prefix Share | Avg Total Tok | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [66.7%, 95.2%] (34/42) | 14.3% [4.8%, 23.8%] (6/42) | 88.1% [78.6%, 95.2%] (37/42) | 0.0% [0.0%, 0.0%] (0/42) | 7840 | 0.0% | 4500.8 | 16694.6 / 20398.6 |
| `B0-stuff-edges` | 50.0% [38.1%, 59.5%] (21/42) | 2.4% [0.0%, 7.1%] (1/42) | 52.4% [45.2%, 59.5%] (22/42) | **45.2%** [40.5%, 50.0%] (19/42) | 8097 | 2.4% | 4608.0 | 16942.3 / 19268.5 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | **97.6%** [92.9%, 100.0%] (41/42) | 2339 | 0.0% | 1543.8 | 7715.5 / 9499.0 |
| `B1-lossy-compress` | 9.5% [2.4%, 14.3%] (4/42) | 66.7% [54.8%, 76.2%] (28/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 183 | 0.0% | 398.9 | 3396.2 / 3780.7 |
| `G1-5slot-fidelity` | **92.9%** [83.3%, 100.0%] (39/42) | 7.1% [0.0%, 16.7%] (3/42) | **100.0%** [100.0%, 100.0%] (42/42) | **0.0%** [0.0%, 0.0%] (0/42) | **643** | **28.0%** | **606.2** | **4078.7 / 4536.6** |

On 7B, `G1-5slot-fidelity` preserved `0.0%` format error and `100.0%` exact citations while cutting total tokens by **86.5%** (`606.2` vs. `4,500.8`) and mean latency by **75.6%** (`4.08 s` vs. `16.69 s`) compared with `B0-stuff-middle`.

### 3.3 Breakdown by Noise Tier (`medium_5k` vs. `high_10k`)

Splitting the 42 tasks by noise tier isolates how high distraction hits unfiltered baselines and 7B instruction following. Note that `medium_5k` (21 tasks) and `high_10k` (21 tasks) contain distinct tasks, so within-tier comparisons across the five conditions are the cleanest read.

**`qwen3.6:35b-a3b` Noise-Tier Breakdown**:

| Noise Tier | Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `medium_5k` | `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 95.2% [85.7%, 100.0%] (20/21) | 3044.2 | 12807.7 |
| `medium_5k` | `B0-stuff-edges` | 90.5% [81.0%, 100.0%] (19/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | 3147.5 | 12859.7 |
| `medium_5k` | `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 1446.8 | 5425.7 |
| `medium_5k` | `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/21) | 90.5% [71.4%, 100.0%] (19/21) | 0.0% [0.0%, 0.0%] (0/21) | 394.1 | 3050.5 |
| `medium_5k` | `G1-5slot-fidelity` | **95.2%** [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | **100.0%** [100.0%, 100.0%] (21/21) | **610.3** | **3952.8** |
| `high_10k` | `B0-stuff-middle` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 5421.6 | 15007.8 |
| `high_10k` | `B0-stuff-edges` | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 5514.4 | 14734.9 |
| `high_10k` | `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 1443.9 | 5337.2 |
| `high_10k` | `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/21) | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 386.7 | 2957.4 |
| `high_10k` | `G1-5slot-fidelity` | **95.2%** [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | **100.0%** [100.0%, 100.0%] (21/21) | **600.2** | **3957.1** |

**`qwen2.5:7b` Noise-Tier Breakdown**:

| Noise Tier | Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `medium_5k` | `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 23.8%] (3/21) | 90.5% [76.2%, 100.0%] (19/21) | 3224.7 | 14932.5 |
| `medium_5k` | `B0-stuff-edges` | 85.7% [66.7%, 100.0%] (18/21) | 4.8% [0.0%, 14.3%] (1/21) | 90.5% [81.0%, 100.0%] (19/21) | 3325.1 | 15409.0 |
| `medium_5k` | `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 1546.8 | 7769.3 |
| `medium_5k` | `B1-lossy-compress` | 4.8% [0.0%, 14.3%] (1/21) | 61.9% [38.1%, 85.7%] (13/21) | 0.0% [0.0%, 0.0%] (0/21) | 400.4 | 3445.7 |
| `medium_5k` | `G1-5slot-fidelity` | **100.0%** [100.0%, 100.0%] (21/21) | **0.0%** [0.0%, 0.0%] (0/21) | **100.0%** [100.0%, 100.0%] (21/21) | **609.8** | **4052.2** |
| `high_10k` | `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 85.7% [71.4%, 95.2%] (18/21) | 5776.9 | 18456.7 |
| `high_10k` | `B0-stuff-edges` | 14.3% [4.8%, 28.6%] (3/21) | 0.0% [0.0%, 0.0%] (0/21) | 14.3% [4.8%, 28.6%] (3/21) | 5890.9 | 18475.6 |
| `high_10k` | `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 1540.7 | 7661.7 |
| `high_10k` | `B1-lossy-compress` | 14.3% [4.8%, 28.6%] (3/21) | 71.4% [52.4%, 90.5%] (15/21) | 0.0% [0.0%, 0.0%] (0/21) | 397.5 | 3346.6 |
| `high_10k` | `G1-5slot-fidelity` | **85.7%** [66.7%, 100.0%] (18/21) | 14.3% [0.0%, 33.3%] (3/21) | **100.0%** [100.0%, 100.0%] (21/21) | **602.6** | **4105.3** |

When upstream distractors doubled from `medium_5k` to `high_10k`, unfiltered token spend nearly doubled (`3.0K → 5.5K` on 35B; `3.2K → 5.9K` on 7B). Under `G1-5slot-fidelity`, total tokens held flat at `600–610` and latency held steady around `4.0 s`, decoupling inference cost from corpus noise volume.

### 3.4 Paired Delta Analysis (Domain-Clustered Bootstrap 95% CI)

The table below reports paired percentage-point (`pp`) deltas (`G1-5slot-fidelity` minus each baseline) with 2,000-resample domain-clustered 95% confidence intervals:

| Paired Comparison (`G1` minus Baseline) | Model | Exact Decision Acc Δ (pp) | Trap / Condition Loss Δ (pp) | Source Citation Exact Δ (pp) | Format Err Δ (pp) |
| --- | --- | --- | --- | --- | --- |
| `G1` − `B0-stuff-middle` | `qwen3.6:35b-a3b` | +7.1 [+0.0, +16.7] | -4.8 [-9.5, +0.0] | +2.4 [+0.0, +7.1] | +0.0 [+0.0, +0.0] |
| `G1` − `B0-stuff-edges` | `qwen3.6:35b-a3b` | +2.4 [+0.0, +7.1] | +2.4 [+0.0, +7.1] | +2.4 [+0.0, +7.1] | +0.0 [+0.0, +0.0] |
| `G1` − `B1-naive-truncate` | `qwen3.6:35b-a3b` | **+95.2** [+88.1, +100.0] | **-95.2** [-100.0, -88.1] | **+100.0** [+100.0, +100.0] | +0.0 [+0.0, +0.0] |
| `G1` − `B1-lossy-compress` | `qwen3.6:35b-a3b` | **+95.2** [+88.1, +100.0] | **-88.1** [-95.2, -78.6] | **+100.0** [+100.0, +100.0] | +0.0 [+0.0, +0.0] |
| `G1` − `B0-stuff-middle` | `qwen2.5:7b` | +11.9 [+0.0, +23.8] | -7.1 [-19.0, +4.8] | **+11.9** [+4.8, +21.4] | +0.0 [+0.0, +0.0] |
| `G1` − `B0-stuff-edges` | `qwen2.5:7b` | **+42.9** [+31.0, +59.5] | +4.8 [-4.8, +16.7] | **+47.6** [+40.5, +54.8] | **-45.2** [-50.0, -40.5] |
| `G1` − `B1-naive-truncate` | `qwen2.5:7b` | **+92.9** [+83.3, +100.0] | +7.1 [+0.0, +16.7] | **+100.0** [+100.0, +100.0] | **-97.6** [-100.0, -92.9] |
| `G1` − `B1-lossy-compress` | `qwen2.5:7b` | **+83.3** [+69.0, +95.2] | **-59.5** [-73.8, -45.2] | **+100.0** [+100.0, +100.0] | +0.0 [+0.0, +0.0] |

Paired CIs separate decisive gains from borderline statistical margins cleanly. Gains over truncation, lossy summarization, and 7B edge-only stuffing sit well away from zero. Against `B0-stuff-middle`, accuracy CIs touch `0.0` at the lower bound, while 7B citation accuracy (`+11.9 pp [+4.8, +21.4]`) and the 7× token cut across both models are unmistakable.

## 4. Four Core Empirical Findings and Cross-Model Analysis

Across all 420 real calls on two parameter tiers, four practical lessons stand out for engineers and CDOs alike.

### 4.1 Finding 1: Higher Accuracy, 7× Token Cut, and 3.5×–4.1× Speedup Together

Disciplined context governance does not force a trade-off between quality and speed. On `qwen3.6:35b-a3b`, `G1-5slot-fidelity` delivered **95.2%** exact decision accuracy (`40/42`) and **100.0%** exact source citation (`42/42`) while slashing average total tokens by **85.7%** (`605.3` vs. `4,232.9`, a 6.99× cut) and mean latency by **71.6%** (`3.96 s` vs. `13.91 s`, a 3.52× speedup).

On `qwen2.5:7b`, the gains widened further. `G1-5slot-fidelity` reached **92.9%** overall accuracy—including a perfect **100.0%** (`21/21`) on `medium_5k`—and **100.0%** exact citation, while cutting total tokens by **86.5%** (`606.2` vs. `4,500.8`, a 7.42× cut) and mean latency by **75.6%** (`4.08 s` vs. `16.69 s`, a 4.09× speedup). Five-zone ordering also raised the cacheable static prefix share from `0.0%` to **28.0%**, positioning production gateways for KV-cache reuse. Under [Chapter 04](../book/ch-04.en.md)'s `three-ledger` cost model, eliminating nearly nine-tenths of wasteful tokens directly cuts recurring inference spend without sacrificing quality.

### 4.2 Finding 2: Governed 7B Outperforms Ungoverned 35B

In noisy enterprise workflows, governing context beats buying a 5× larger model. Comparing governed 7B head-to-head against ungoverned 35B makes the architectural leverage plain:

| Configuration | Exact Decision Acc ↑ | Source Citation Exact ↑ | Avg Total Tok ↓ | Avg Latency ↓ |
| --- | --- | --- | --- | --- |
| `qwen3.6:35b-a3b` + `B0-stuff-middle` (Ungoverned 35B) | 88.1% (37/42) | 97.6% (41/42) | 4232.9 | 13.91 s (13907.8 ms) |
| **`qwen2.5:7b` + `G1-5slot-fidelity` (Governed 7B)** | **92.9%** (39/42) | **100.0%** (42/42) | **606.2** | **4.08 s** (4078.7 ms) |

`qwen2.5:7b + G1-5slot-fidelity` won on every single axis: `+4.8 pp` higher accuracy, `+2.4 pp` better exact citations, `-85.7%` fewer tokens, and `3.41×` faster response. For CDOs looking to cut compute bills via smaller models, the takeaway is direct: lock metadata pre-filtering and fidelity extraction in code first, then downsize the model safely.

### 4.3 Finding 3: Blind Truncation and Lossy Summarization Collapse

Shrinking tokens without fidelity guardrails creates false savings that destroy business reliability. Both common shortcuts collapsed across both models:

- **Blind head truncation (`B1-naive-truncate`) failed 100% of tasks**: Cutting the 5K–10K unfiltered stream at `2,200` characters sliced out both decisive units in `42/42` tasks (`decisive_present_count = 0`), driving exact accuracy to **0.0%** on both models. While 35B abstained cleanly (`42/42`), 7B suffered **97.6%** (`41/42`) format errors and invented wrong values alongside distractor IDs inside Markdown fences.
- **Lossy generic summarization (`B1-lossy-compress`) stripped governing rules**: Although it used the fewest tokens (`183` chars; `390.4–398.9` tokens), dropping exception numbers and `ku-*` IDs collapsed 35B accuracy to **0.0%** (`38/42` forced abstentions; **92.9%** trap/condition loss) and 7B accuracy to **9.5%** (`4/42`; **66.7%** trap/condition loss; **0.0%** exact citations). Worse, 7B fabricated placeholder IDs such as `ku-123456` or `ku-...` in `38/42` calls.

Saving ~200 tokens over fidelity compression while crashing accuracy from `95.2%` to `0.0%` proves why [Chapter 16](../book/ch-16.en.md) forbids unchecked lossy summarization on policy and compliance clauses.

### 4.4 Finding 4: Reordering Alone Is Not Enough—and Triggers 7B Format Collapse Under High Noise

Reordering context without filtering distractors first wastes compute on strong models and breaks contract compliance on smaller models. Comparing `B0-stuff-edges` across the two parameter tiers shows why:

- **On `qwen3.6:35b-a3b`**: Placing decisive clauses at the head and tail lifted accuracy from `88.1%` to `92.9%` and reduced trap loss from `9.5%` to `2.4%`. Yet because all distractors stayed inside the window, every call still burned `4,330.9` tokens and `13.80 s` (`13,797.3 ms`) with only a `2.4%` static prefix share.
- **On `qwen2.5:7b`**: Edge ordering helped slightly on `medium_5k` (`81.0% → 85.7%`), yet on `high_10k` (`5,890.9` tokens), packing ~10K characters of unfiltered noise between `[ZONE-1]` and `[ZONE-5]` caused `qwen2.5:7b` to forget the opening system prompt's "no Markdown code blocks" constraint. `high_10k` suffered `18/21` (**85.7%**) format errors—pushing overall format error to **45.2%** (`19/42`) and crashing `high_10k` exact accuracy to **14.3%** (`3/21`).

Crucially, `G1-5slot-fidelity` used the **exact same** `[ZONE-1]` / `[ZONE-3]` / `[ZONE-5]` banners and system prompt on `qwen2.5:7b`. Simply filtering distractors down to `606.2` tokens first brought 7B format errors back to **0.0%** (`0/42`). The architectural sequence is non-negotiable: **budgeted noise filtering must precede prompt ordering**.

## 5. Raw-Trace Forensic Walkthrough and Boundary Audit

Aggregate tables reveal macro trends, while archived raw JSONL traces pinpoint exact failure mechanisms. All four walkthroughs below were verified directly against [raw_test_qwen36_35b.jsonl](context-budget/results/raw_test_qwen36_35b.jsonl) and [raw_test_qwen25_7b.jsonl](context-budget/results/raw_test_qwen25_7b.jsonl).

1. **`B0-stuff-middle` misses fixed by `G1-5slot-fidelity` (`ctx-03-gift-deduction-sealed` and `ctx-12-inventory-write-down`)**:
   - In `medium_5k` task `ctx-03-gift-deduction-sealed`, returning a CNY 400 primary item without its CNY 68 gift triggers a 15% cap (`60元`). Under `B0-stuff-middle`, 35B consumed `3,033` tokens (`9,531.9 ms`) yet lost sight of the CNY 400 order amount across 5,448 noisy characters and falsely abstained (`reason: "缺少主商品实付金额，无法计算15%封顶值"`). On the same task, 7B under `B0-stuff-middle` (`3,230` tokens) fell into the base-rule trap and returned `"68元"`. Under `G1-5slot-fidelity`, both 35B (`634` tokens, `3,984.3 ms`) and 7B (`633` tokens, `4,277.8 ms`) resolved `"60元"` accurately with `["ku-ctx-refund-03a", "ku-ctx-refund-03b"]`.
   - In `high_10k` task `ctx-12-inventory-write-down`, 7B under `B0-stuff-middle` (`5,842` tokens, `18,572.9 ms`) missed mid-buried exemption `ku-ctx-fin-06b`, cited only `ku-ctx-fin-06a`, and returned trap `"30%"`. Under `G1-5slot-fidelity`, 7B spent just `594` tokens (`3,548.2 ms`) to output exact `"5%"` citing `["ku-ctx-fin-06b"]`.
2. **`B1-lossy-compress` trap failures and fabricated citations (`ctx-01-fresh-delay-vip` and `ctx-08-net-margin-subsidy`)**:
   - In `ctx-01-fresh-delay-vip` (VIP fresh-produce delay requires `60元无门槛优惠券`), the generic summary kept only the base `30元` figure and dropped VIP uplift numbers and IDs. 35B (`400` tokens) cleanly abstained (`answer: "unknown"`), whereas 7B (`407` tokens) fell into the `"30元无门槛优惠券"` trap and fabricated `["ku-123456"]`.
   - In `high_10k` task `ctx-08-net-margin-subsidy` (non-GAAP net margin `10.9%`), 35B again had to abstain (`393` tokens), while 7B guessed `"11.4%"` (`414` tokens) and invented `["ku-123456"]`.
3. **`qwen2.5:7b` `B0-stuff-edges` `high_10k` format-error log proof (`ctx-08-net-margin-subsidy`)**:
   - Across all 19 `B0-stuff-edges` format errors on 7B (`18/21` in `high_10k`, `1/21` in `medium_5k`), every single failure logged `done_reason: "stop"` and `parse_error: "not_single_json_object"` because all `19/19` outputs wrapped JSON inside Markdown triple-backtick fences.
   - In `ctx-08-net-margin-subsidy` (`prompt_tokens=5892`, `completion_tokens=56`, `total_tokens=5948`, `latency_ms=17759.9`), 7B emitted the following raw output:

~~~~text
```json
{
  "decision": "resolved",
  "answer": "10.9%",
  "source_ids": ["ku-ctx-fin-02b"],
  "reason": "依据生效条款ku-ctx-fin-02b"
}
```
~~~~

   - The model extracted `"10.9%"` semantically yet lost adherence to the opening system prompt's "no Markdown code blocks" constraint after digesting ~5.9K noisy tokens, causing the zero-repair parser to reject it. Switching the identical task to `G1-5slot-fidelity` cut input to `553` tokens (`605` total, `4,435.7 ms`), restoring raw JSON compliance immediately.
4. **Honest audit of remaining `G1-5slot-fidelity` misses (2 on 35B, 3 on 7B)**:
   - Auditing all 5 non-passing `G1-5slot-fidelity` traces prevents overstating results. On `ctx-24-software-patch-rollback`, both 35B and 7B gave semantically correct business rulings (forbidding silent remote updates and requiring dual-signed on-site upgrade with phantom re-testing) and cited `["ku-ctx-med-06b"]` accurately, yet failed strict scoring because the negated phrase `"不允许远程静默"` matched trap substring `"允许远程静默"`.
   - Similar contrast-echo matches accounted for 35B's miss on `ctx-13-east-heat-warranty` (mentioning base `12个月` alongside the `15个月` extension) and 7B's miss on `ctx-34-typhoon-force-majeure` (echoing the waived `30%` penalty).
   - The lone genuine semantic/unit slip occurred on 7B's `ctx-22-loaner-device-fee`: asked for the daily rental rate (`1,200元/天`), 7B multiplied by 3 days and answered `"3,600元"`. All archived scores remain completely untouched for full transparency.

These four trace audits confirm that context governance shapes not only whether a model spots the right exception, but also whether smaller models obey strict output contracts at all.

## 6. Limitations, Trade-Offs, and Reproducibility Guide

Stating boundaries and governance costs openly keeps empirical findings grounded and actionable. Four limitations and trade-offs warrant attention:

- **Strong-model masking and clustered CI bounds**: On 35B `high_10k`, `B0-stuff-middle` still held `95.2%` accuracy (while wasting `5,421.6` tokens and `15.01 s`). With 42 tasks clustered across 7 domains, the paired accuracy CI for `G1` minus `B0-stuff-middle` touches `0.0` (`[+0.0, +16.7]` on 35B; `[+0.0, +23.8]` on 7B).
- **Upfront governance overhead and fidelity token trade-off**: `G1-5slot-fidelity` assumes upstream pipelines maintain accurate metadata (`status`, `scope`, `evidence_state`) and fidelity-checked extracts. It also spends ~`210` more total tokens than lossy summaries (`605–606` vs. `390–399`) to buy `100.0%` exact citations and `+83.3` to `+95.2 pp` accuracy. Engineering and data-stewardship hours are not captured in inference latency and belong in [Chapter 04](../book/ch-04.en.md)'s `three-ledger` accounting.
- **Single model family and unconstrained decoding**: Only two local Qwen-family models ran at a single deterministic seed (`temperature=0.0, seed=42`) without grammar-constrained decoding. Enabling JSON grammar constraints would suppress 7B's Markdown fences under `B0-stuff-edges`, yet would leave its `5.9K`-token cost and `18.5 s` latency penalty untouched. Replications across Llama, DeepSeek, Mistral, commercial APIs, and multi-seed runs remain open priorities.
- **Synthetic corpus and substring-scoring limits**: All 42 tasks use clean synthetic Chinese policies, with disjoint `medium_5k` and `high_10k` task sets. Strict substring trap matching occasionally penalizes accurate answers that negate the base rule verbatim (as in `ctx-24-software-patch-rollback`), pointing to negation-aware scoring as a future harness upgrade.

**Reproducibility entry point**: Zero-dependency scripts, SHA-256 verification commands, offline `dry-run` checks, and full local Ollama reproduction steps live in [context-budget/README.en.md](context-budget/README.en.md). Frontline teams adopting this workflow can pair it directly with the [Task Context Pack Template](../templates/context-pack.en.md) and [Chapter 16](../book/ch-16.en.md) §16.8's pre-launch checklist.

## 7. Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.9.0-rc1` | 2026-12-30 | Completed the zero-dependency `exp-context-04` suite, 42-task seven-domain frozen dataset (SHA-256 locked), and 420 real local calls across `qwen3.6:35b-a3b` and `qwen2.5:7b`; drafted and archived aligned bilingual empirical reports and suite reproduction guides. |
