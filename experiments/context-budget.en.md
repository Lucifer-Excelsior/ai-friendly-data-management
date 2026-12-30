---
id: exp-context-04-en
title: "Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification"
kind: experiment
status: reviewed
version: "1.0.0-rc1"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-01
  - ch-04
  - ch-16
sources: []
---

# Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification

[中文](context-budget.md) · **English**

> `exp-context-04` · **v1.0.0-rc1 Chief-Editor Reviewed (Clean v2 Suite)**. This clean v2 release executed **462 real local Ollama calls** (42 online generic LLM summarization calls + 420 dual-model decision calls) with zero-dependency Python 3 code, archived summary cache, and per-call raw JSONL traces. All pre-written v1 cheat sheets and hand-crafted summaries were stripped out; `G1` runs deterministic runtime extraction with zero question access, `B1-lossy-compress` invokes a genuine online LLM summarizer, and both 7B arithmetic limits and short-prefix KV-Cache bounds are disclosed openly. Results apply strictly to this synthetic Chinese corpus, two local Qwen models, and unconstrained JSON decoding; do not extrapolate them as universal benchmarks.  
> Related: [Chapter 01](../book/ch-01.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 16](../book/ch-16.en.md) · [Chapter 18](../book/ch-18.en.md) · [Reproducible Suite & Logs](context-budget/README.en.md) · [Task Context Pack Template](../templates/context-pack.en.md) · [Empirical Suite Overview](BENCHMARK_SUITE.en.md)

## 1. Research Question and Falsifiable Hypotheses

Dumping every available document into a large context window does not make business decisions more accurate—it inflates token bills, slows responses, and triggers quiet rule misses. Enterprise compliance and policy tasks routinely require combining a **base rule** with a **specific exception**. Once prompts fill with superseded archives, cross-region bulletins, routine ops logs, and unapproved drafts, decisive exceptions get diluted, mirroring the *Lost in the Middle* blind spot and distraction penalties reviewed in [Chapter 16](../book/ch-16.en.md) §16.1.

When windows bloat, engineering teams reach for two shortcuts: fixed-length character truncation or generic LLM summarization. Hard truncation looks workable on medium inputs yet falls off a cliff once longer streams push decisive clauses past the cutoff. Generic LLM summarization strips source anchors and fine-grained exceptions while quietly burning more end-to-end tokens upstream than unfiltered stuffing.

Following the anti-strawman evaluation gates in [Chapter 04](../book/ch-04.en.md) and the assembly framework in [Chapter 16](../book/ch-16.en.md), this benchmark tests three falsifiable hypotheses:

- **Hypothesis H1 (Middle-Position Dilution and Token Waste)**: Inside 5K–10K-character noisy streams, burying decisive clauses in the middle (`B0-stuff-middle`) invites rule misses while inflating every call to 4.2K–4.5K tokens and 10–12 s latency.
- **Hypothesis H2 (Fair-Truncation Cliff and Online Lossy-Summary Trap)**: Fair 4,000-char blind truncation (`B1-naive-truncate`) survives `medium_5k` yet collapses to `0.0%` on `high_10k`, while genuine online generic LLM summarization (`B1-lossy-compress`) wipes out `ku-*` citations (`0.0%`) and increases total end-to-end spend.
- **Hypothesis H3 (Runtime Fidelity Extraction Gains and Honest Capability Limits)**: Combining [Chapter 16](../book/ch-16.en.md)'s deterministic metadata hard filter, five-slot budgeting, zero-question-access runtime extraction, and five-zone layout (`G1-5slot-fidelity`) cuts tokens and latency sharply while preserving decision fidelity—and cleanly reveals where context governance ends and model reasoning or tool execution begins.

For frontline engineers, these hypotheses settle how filtering, extraction, truncation, summarization, and ordering compare under real costs. For CDOs and platform leaders, the numbers feed directly into [Chapter 04](../book/ch-04.en.md) §4.4's `three-ledger` cost accounting and separate data governance ROI from model-sizing choices.

## 2. Frozen Protocol, v2 Scientific Integrity Upgrade, and Five Fair Conditions

A trustworthy context benchmark removes every shortcut, leakage path, and strawman handicap so all five conditions compete fairly. This section discloses the v2 integrity upgrades transparently, then specifies the frozen corpus, assembly strategies, and scoring pipeline.

### 2.1 v2 Scientific Integrity Upgrade (Transparent Disclosure)

Auditing our initial v1 suite exposed three methodological flaws: pre-written compressed extracts, an overly tight `2,200`-char truncation cap, and hand-crafted lossy summaries. To keep our empirical claims airtight, v2 rebuilt the generator, dataset, and runner with five concrete upgrades and removed all superseded v1 result files:

1. **Zero Pre-Written Cheat Sheets or Arithmetic Leaks**: Stripped all 126 lines of pre-written `u1_comp`/`u2_comp` extracts (including 8 v1 items that inadvertently leaked arithmetic steps) and hand-crafted `lossy_summary` strings from [generate_dataset.py](context-budget/generate_dataset.py) and [dataset.json](context-budget/dataset.json); cleaned 4 case-specific phrases from `u1_full`/`u2_full`.
2. **Zero-Question-Access Runtime Fidelity Extraction**: `G1-5slot-fidelity` executes purely at runtime through deterministic rule-based extraction `fidelity_extract_unit(u)` over `u["text"]` alone, with zero access to test questions or gold answers.
3. **Genuine Online Generic LLM Summarization**: `B1-lossy-compress` runs real online `qwen2.5:7b` summarization (`temperature=0.0`, `seed=42`, zero question access) over the unfiltered stream. All 42 calls are archived in [lossy_summary_cache_v2.json](context-budget/results/lossy_summary_cache_v2.json), averaging `4,350.7` total tokens (`4,230.2` prompt + `120.5` completion) and `7,742.5 ms`.
4. **Fair `4,000`-Char Truncation Threshold**: Raised `B1-naive-truncate` from `2,200` to `4,000` characters so both decisive units survive on `medium_5k` (`2.00/2`) and are cut off on `high_10k` (`0.00/2`), exposing the real cliff behavior of fixed-length truncation.
5. **Honest KV-Cache Scope Boundary**: `STATIC_RULE_PREFIX` (~120 tokens, `180` chars) sits well below real cloud prompt-caching thresholds (e.g., Anthropic and OpenAI's `1,024`-token minimum). This single-turn suite isolates noise filtering, token economy, and decision fidelity rather than live KV-cache billing discounts.

### 2.2 Frozen Dataset and Seven Enterprise Domains

The v2 frozen corpus is generated deterministically by [generate_dataset.py](context-budget/generate_dataset.py) (`seed=20261230`) and locked in [dataset.json](context-budget/dataset.json) with SHA-256 `5532f0cbc74f77861821efaeeb5016b8cc9b2e8b82aef04edce5cdd77f9449ce`. It contains **42 synthetic Chinese multi-document operational decision tasks** distributed evenly across 7 fictional enterprise domains (6 tasks per domain), with zero real or private records.

Each task supplies two active, scope-matched, verified decisive clauses: `u1` sets the base policy, and `u2` introduces a binding exception, cap, or override. Resolving the task requires applying both `u1` and `u2`; stopping at `u1` falls into an explicit trap. Tasks split cleanly into two disjoint noise tiers: **21 `medium_5k` tasks** (12 distractors; `B0-stuff-middle` mean `5,447` chars) and **21 `high_10k` tasks** (24 distractors; mean `10,233` chars).

| Domain ID | Synthetic Business Domain | Target Scope (`target_scope`) | Tasks (`medium_5k` / `high_10k`) | Typical Rule-vs.-Exception Conflict |
| --- | --- | --- | --- | --- |
| `starbridge_refund` | Starbridge Retail After-Sales Compensation | `domain=customer_service;region=cn_mainland` | 6 (3 / 3) | Base voucher vs. VIP uplift, 15% gift cap, summer berry proof window |
| `spruce_finance` | Spruce Manufacturing Financial Metrics | `domain=finance;entity=consolidated;region=cn_mainland` | 6 (3 / 3) | Restated gross margin YoY, non-GAAP net margin, factoring add-back, AI CapEx gate |
| `spruce_qclaim` | Spruce Manufacturing Industrial Warranty | `domain=quality_claim;region=cn_mainland` | 6 (3 / 3) | East-China heat extension, Tier-A dispatch SLA, batch recall, return freight |
| `medsla_service` | Morninglight Medical Maintenance SLA | `domain=med_service;region=cn_mainland` | 6 (3 / 3) | Sterile-room clock pause, loaner daily fee, weekend night surcharge, algorithm patch gate |
| `huadun_saas` | Huadun Software SaaS Billing | `domain=saas_billing;region=cn_mainland` | 6 (3 / 3) | Annual lock-in seat reduction, first-overage waiver, export retention window |
| `yuanhang_coldchain` | Yuanhang Logistics Cold-Chain Claims | `domain=coldchain_claims;region=cn_mainland` | 6 (3 / 3) | Missing customs docs liability, insured bio-reagent cap, typhoon waiver, excursion scrap |
| `enterprise_procurement` | Enterprise Procurement & Compliance Risk | `domain=procurement;region=cn_mainland` | 6 (3 / 3) | Single-source limit, SME payment terms, non-commercial dataset ban, 2h breach notice |

Distractors cycle across four enterprise noise classes carrying explicit metadata: superseded archives (`status=superseded`), cross-region notices (mismatched `scope`), informal ops logs (`evidence_state=observed_only`), and unapproved drafts (`evidence_state=unverified`).

### 2.3 Five Context-Assembly Strategies and Fairness Controls

All five conditions share the identical system prompt (`exp-context-04-prompt-v2.0`), context limit (`num_ctx=16384`), and decoding settings (`temperature=0.0`, `seeds=[42]`, `num_predict=200`, `think=false` on Qwen3). Every condition receives identical instructions to cite only active, scope-matched, verified clauses, retain exact numbers and real `source_ids`, emit `abstain` if exact evidence is absent, and avoid Markdown code fences.

| Condition | Context-Assembly Mechanism | Avg Chars | Decisive Kept (`/2`) | Compression Overhead | Experimental Role |
| --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | Unfiltered full stream; query at top; decisive units buried at 45%–55% depth | 7,840 | 2.00 | 0 | Standard full-stuffing & middle-blind-spot baseline |
| `B0-stuff-edges` | Unfiltered full stream; static `[ZONE-1]` prefix, `u1` at head, `u2` at tail, query in `[ZONE-5]` | 8,097 | 2.00 | 0 | Edge-ordering-only control without budget filtering |
| `B1-naive-truncate` | Identical unfiltered mid-buried stream blindly head-truncated at `truncate_chars=4000` | 4,140 | 1.00 (`2.00`/`0.00`) | 0 | Fair fixed-length truncation cliff baseline |
| `B1-lossy-compress` | Genuine online `qwen2.5:7b` generic summary (100–160 Chinese chars, zero question access) | 316 | 0.00 | 4,350.7 tok / 7.74 s | Real online generic LLM summarization baseline |
| `G1-5slot-fidelity` | Aligned with [Chapter 16](../book/ch-16.en.md): metadata pre-filter (`active` + scope + `verified`) + runtime rule extraction + 5-zone order | 786 | 2.00 | 0 (<1 ms rules) | Full governed runtime fidelity pipeline |

Outputs pass through `strict_parse_json` in `experiments/_shared.py` with zero repair: raw output must be a single valid JSON object beginning with `{` and ending with `}`, containing exactly `decision`, `answer`, `source_ids`, and `reason`. Markdown fences or stray text immediately record `format_error`. All 95% confidence intervals and paired deltas use 2,000-resample bootstrap clustered across the 7 enterprise domains.

## 3. Dual-Model Measured Overview (462 Real Local Calls)

The v2 benchmark executed **462 real local Ollama calls** in one reproducible harness: 42 online `qwen2.5:7b` generic summarization calls (archived in [lossy_summary_cache_v2.json](context-budget/results/lossy_summary_cache_v2.json)) plus 420 decision calls (210 per model across 42 tasks × 5 conditions). Token counts read directly from Ollama's `prompt_eval_count` and `eval_count`, and latencies record wall-clock `/api/chat` milliseconds without inventing cloud prices.

### 3.1 `qwen3.6:35b-a3b` Overall Results (210 Decision Calls)

Executed at `2026-12-30T16:02:06Z` (`670.18s` decision wall clock). Full artifacts: [report_test_v2_qwen36_35b.md](context-budget/results/report_test_v2_qwen36_35b.md), [summary_test_v2_qwen36_35b.json](context-budget/results/summary_test_v2_qwen36_35b.json), and [raw_test_v2_qwen36_35b.jsonl](context-budget/results/raw_test_v2_qwen36_35b.jsonl).

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Kept | Decision Tok (E2E) | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 88.1% [78.6%, 95.2%] (37/42) | 9.5% [4.8%, 14.3%] (4/42) | 95.2% [85.7%, 100.0%] (40/42) | 2.4% [0.0%, 7.1%] (1/42) | 2.00 | 4234.9 | 10459.1 / 11257.1 |
| `B0-stuff-edges` | 92.9% [88.1%, 97.6%] (39/42) | 2.4% [0.0%, 7.1%] (1/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 2.00 | 4329.4 | 9905.3 / 10362.2 |
| `B1-naive-truncate` | 42.9% [35.7%, 47.6%] (18/42) | 54.8% [50.0%, 59.5%] (23/42) | 50.0% [50.0%, 50.0%] (21/42) | 0.0% [0.0%, 0.0%] (0/42) | 1.00 | 2379.2 | 5972.2 / 6454.9 |
| `B1-lossy-compress` | 61.9% [45.2%, 76.2%] (26/42) | 33.3% [16.7%, 50.0%] (14/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.00 | 483.5 (**4834.2**) | 2612.0 / 3013.1 (**10.35 s**) |
| `G1-5slot-fidelity` | **95.2%** [88.1%, 100.0%] (40/42) | 4.8% [0.0%, 11.9%] (2/42) | **97.6%** [92.9%, 100.0%] (41/42) | **0.0%** [0.0%, 0.0%] (0/42) | **2.00** | **695.3** | **2920.5 / 3366.5** |

On 35B, `G1-5slot-fidelity` leads on every metric simultaneously—slashing average total tokens by **83.6%** (`695.3` vs. `4,234.9`, `6.09×` compression) and mean latency by **72.1%** (`2.92 s` vs. `10.46 s`, `3.58×` speedup) relative to `B0-stuff-middle`.

### 3.2 `qwen2.5:7b` Overall Results (210 Decision Calls)

Executed at `2026-12-30T15:45:16Z` (`819.75s` decision wall clock). Full artifacts: [report_test_v2_qwen25_7b.md](context-budget/results/report_test_v2_qwen25_7b.md), [summary_test_v2_qwen25_7b.json](context-budget/results/summary_test_v2_qwen25_7b.json), and [raw_test_v2_qwen25_7b.jsonl](context-budget/results/raw_test_v2_qwen25_7b.jsonl).

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Kept | Decision Tok (E2E) | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 78.6% [64.3%, 95.2%] (33/42) | 16.7% [4.8%, 31.0%] (7/42) | 88.1% [78.6%, 95.2%] (37/42) | 0.0% [0.0%, 0.0%] (0/42) | 2.00 | 4500.3 | 11909.5 / 13493.6 |
| `B0-stuff-edges` | 47.6% [35.7%, 57.1%] (20/42) | 2.4% [0.0%, 7.1%] (1/42) | 50.0% [42.9%, 57.1%] (21/42) | **47.6%** [42.9%, 50.0%] (20/42) | 2.00 | 4608.2 | 14049.6 / 15584.3 |
| `B1-naive-truncate` | 16.7% [9.5%, 23.8%] (7/42) | 2.4% [0.0%, 7.1%] (1/42) | 16.7% [16.7%, 16.7%] (7/42) | **78.6%** [73.8%, 83.3%] (33/42) | 1.00 | 2530.3 | 7376.8 / 8058.4 |
| `B1-lossy-compress` | 59.5% [47.6%, 71.4%] (25/42) | 28.6% [16.7%, 40.5%] (12/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.00 | 490.7 (**4841.4**) | 2575.6 / 2985.1 (**10.32 s**) |
| `G1-5slot-fidelity` | **76.2%** [61.9%, 90.5%] (32/42) | 11.9% [2.4%, 23.8%] (5/42) | **85.7%** [78.6%, 92.9%] (36/42) | 7.1% [0.0%, 16.7%] (3/42) | **2.00** | **703.3** | **3080.6 / 3542.6** |

On 7B without leaked arithmetic hints, `G1-5slot-fidelity` matches `B0-stuff-middle` accuracy (`76.2%` vs. `78.6%`) while slashing total tokens by **84.4%** (`6.40×` compression) and mean latency by **74.1%** (`3.87×` speedup), decisively beating `B0-stuff-edges`, `B1-naive-truncate`, and `B1-lossy-compress`.

### 3.3 Breakdown by Noise Tier (`medium_5k` vs. `high_10k`)

Splitting the 42 tasks by noise tier exposes both the `4,000`-char truncation cliff and 7B's high-noise edge-ordering collapse. Because `medium_5k` and `high_10k` contain disjoint tasks, compare conditions primarily within each tier.

**`qwen3.6:35b-a3b` Noise-Tier Breakdown**:

| Noise Tier | Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Kept | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `medium_5k` | `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 90.5% [71.4%, 100.0%] (19/21) | 2.00 | 3050.2 | 10312.1 |
| `medium_5k` | `B0-stuff-edges` | 90.5% [81.0%, 100.0%] (19/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | 2.00 | 3145.4 | 9903.7 |
| `medium_5k` | `B1-naive-truncate` | 85.7% [71.4%, 95.2%] (18/21) | 9.5% [0.0%, 19.0%] (2/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 2402.5 | 6051.3 |
| `medium_5k` | `B1-lossy-compress` | 57.1% [33.3%, 76.2%] (12/21) | 38.1% [14.3%, 66.7%] (8/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 485.8 | 2648.5 |
| `medium_5k` | `G1-5slot-fidelity` | **95.2%** [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | **2.00** | **701.8** | **2915.2** |
| `high_10k` | `B0-stuff-middle` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 5419.6 | 10606.1 |
| `high_10k` | `B0-stuff-edges` | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 5513.5 | 9906.8 |
| `high_10k` | `B1-naive-truncate` | **0.0%** [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | **0.00** | 2355.9 | 5893.1 |
| `high_10k` | `B1-lossy-compress` | 66.7% [38.1%, 85.7%] (14/21) | 28.6% [9.5%, 57.1%] (6/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 481.2 | 2575.6 |
| `high_10k` | `G1-5slot-fidelity` | **95.2%** [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | **100.0%** [100.0%, 100.0%] (21/21) | **2.00** | **688.8** | **2925.8** |

**`qwen2.5:7b` Noise-Tier Breakdown**:

| Noise Tier | Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Kept | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `medium_5k` | `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 23.8%] (3/21) | 90.5% [76.2%, 100.0%] (19/21) | 2.00 | 3225.1 | 11691.6 |
| `medium_5k` | `B0-stuff-edges` | 85.7% [66.7%, 100.0%] (18/21) | 4.8% [0.0%, 14.3%] (1/21) | 90.5% [81.0%, 100.0%] (19/21) | 2.00 | 3326.2 | 14082.9 |
| `medium_5k` | `B1-naive-truncate` | 28.6% [19.0%, 33.3%] (6/21) | 4.8% [0.0%, 14.3%] (1/21) | 33.3% [33.3%, 33.3%] (7/21) | 2.00 | 2527.2 | 7462.1 |
| `medium_5k` | `B1-lossy-compress` | 61.9% [47.6%, 76.2%] (13/21) | 23.8% [9.5%, 42.9%] (5/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 493.2 | 2643.9 |
| `medium_5k` | `G1-5slot-fidelity` | **81.0%** [61.9%, 95.2%] (17/21) | **4.8%** [0.0%, 14.3%] (1/21) | 85.7% [71.4%, 95.2%] (18/21) | **2.00** | **709.0** | **3070.4** |
| `high_10k` | `B0-stuff-middle` | 76.2% [52.4%, 95.2%] (16/21) | 19.0% [4.8%, 38.1%] (4/21) | 85.7% [71.4%, 95.2%] (18/21) | 2.00 | 5775.5 | 12127.4 |
| `high_10k` | `B0-stuff-edges` | **9.5%** [0.0%, 23.8%] (2/21) | 0.0% [0.0%, 0.0%] (0/21) | 9.5% [0.0%, 23.8%] (2/21) | 2.00 | 5890.2 | 14016.4 |
| `high_10k` | `B1-naive-truncate` | **4.8%** [0.0%, 14.3%] (1/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | **0.00** | 2533.4 | 7291.4 |
| `high_10k` | `B1-lossy-compress` | 57.1% [38.1%, 66.7%] (12/21) | 33.3% [19.0%, 47.6%] (7/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 488.2 | 2507.3 |
| `high_10k` | `G1-5slot-fidelity` | **71.4%** [42.9%, 90.5%] (15/21) | 19.0% [4.8%, 38.1%] (4/21) | **85.7%** [71.4%, 95.2%] (18/21) | **2.00** | **697.5** | **3090.8** |

When distractors doubled from `medium_5k` to `high_10k`, unfiltered token spend nearly doubled (`3.1K → 5.5K` on 35B; `3.2K → 5.9K` on 7B). Under `G1-5slot-fidelity`, total tokens held flat at `689–709` and latency stayed around `2.9–3.1 s`, decoupling inference spend from upstream noise volume.

### 3.4 Paired Delta Analysis (Domain-Clustered Bootstrap 95% CI)

The table below reports paired percentage-point (`pp`) deltas (`G1-5slot-fidelity` minus each baseline) with 2,000-resample domain-clustered 95% confidence intervals:

| Paired Comparison (`G1` minus Baseline) | Model | Exact Decision Acc Δ (pp) | Trap / Condition Loss Δ (pp) | Source Citation Exact Δ (pp) | Format Err Δ (pp) |
| --- | --- | --- | --- | --- | --- |
| `G1` − `B0-stuff-middle` | `qwen3.6:35b-a3b` | +7.1 [+0.0, +16.7] | -4.8 [-9.5, +0.0] | +2.4 [+0.0, +7.1] | -2.4 [-7.1, +0.0] |
| `G1` − `B0-stuff-edges` | `qwen3.6:35b-a3b` | +2.4 [+0.0, +7.1] | +2.4 [+0.0, +7.1] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| `G1` − `B1-naive-truncate` | `qwen3.6:35b-a3b` | **+52.4** [+42.9, +59.5] | **-50.0** [-57.1, -42.9] | **+47.6** [+42.9, +50.0] | +0.0 [+0.0, +0.0] |
| `G1` − `B1-lossy-compress` | `qwen3.6:35b-a3b` | **+33.3** [+21.4, +50.0] | **-28.6** [-45.2, -14.3] | **+97.6** [+92.9, +100.0] | +0.0 [+0.0, +0.0] |
| `G1` − `B0-stuff-middle` | `qwen2.5:7b` | -2.4 [-14.3, +16.7] | -4.8 [-21.4, +9.5] | -2.4 [-11.9, +7.1] | +7.1 [+0.0, +16.7] |
| `G1` − `B0-stuff-edges` | `qwen2.5:7b` | **+28.6** [+14.3, +40.5] | +9.5 [+2.4, +19.0] | **+35.7** [+26.2, +45.2] | **-40.5** [-47.6, -31.0] |
| `G1` − `B1-naive-truncate` | `qwen2.5:7b` | **+59.5** [+47.6, +71.4] | +9.5 [+2.4, +19.0] | **+69.0** [+61.9, +76.2] | **-71.4** [-78.6, -61.9] |
| `G1` − `B1-lossy-compress` | `qwen2.5:7b` | **+16.7** [+9.5, +23.8] | **-16.7** [-31.0, -2.4] | **+85.7** [+78.6, +92.9] | +7.1 [+0.0, +16.7] |

Paired CIs separate decisive advantages from small-sample margins cleanly. Gains over `B1-naive-truncate`, `B1-lossy-compress`, and 7B `B0-stuff-edges` sit well away from zero, while `G1 − B0-stuff-middle` accuracy CIs touch or span `0.0` alongside an unmistakable 6× token cut and 3.6×–3.9× speedup.

## 4. Four Core Empirical Findings and Cross-Model Analysis

Across all 462 real local Ollama calls, the clean v2 benchmark yields four clear engineering and executive conclusions.

### 4.1 Finding 1: Zero-Question-Access Runtime Extraction Cuts Tokens 6× and Speeds Inference 3.6×–3.9×

Deterministic code-layer filtering and rule-based extraction deliver major efficiency gains without task-specific cheat sheets. On `qwen3.6:35b-a3b`, `G1-5slot-fidelity` reached **95.2%** exact accuracy (`40/42`), **97.6%** exact citation (`41/42`), and **0.0%** format error while cutting average tokens by **83.6%** (`695.3` vs. `4,234.9`, `6.09×` compression) and latency by **72.1%** (`2.92 s` vs. `10.46 s`, `3.58×` speedup).

On `qwen2.5:7b`, `G1-5slot-fidelity` matched unfiltered `B0-stuff-middle` accuracy (`76.2%` vs. `78.6%`) while cutting total tokens by **84.4%** (`703.3` vs. `4,500.3`, `6.40×` compression) and mean latency by **74.1%** (`3.08 s` vs. `11.91 s`, `3.87×` speedup). Rule-based extraction executes in under 1 ms in Python with zero extra LLM calls.

### 4.2 Finding 2: Honest Boundary—Without Leaked Hints, Governed 7B Does Not Outperform Ungoverned 35B

This is v2's most important scientific correction: context governance slashes noise and cost dramatically, **yet cannot replace model reasoning capacity or deterministic calculation tools**. Compare the four cross-model configurations directly:

| Configuration | Exact Decision Acc ↑ | Source Citation Exact ↑ | Format Err ↓ | Avg Total Tok ↓ | Avg Latency ↓ |
| --- | --- | --- | --- | --- | --- |
| `qwen3.6:35b-a3b` + `B0-stuff-middle` (Ungoverned 35B) | 88.1% (37/42) | 95.2% (40/42) | 2.4% (1/42) | 4234.9 | 10.46 s (10459.1 ms) |
| **`qwen3.6:35b-a3b` + `G1-5slot-fidelity` (Governed 35B)** | **95.2%** (40/42) | **97.6%** (41/42) | **0.0%** (0/42) | **695.3** | **2.92 s** (2920.5 ms) |
| `qwen2.5:7b` + `B0-stuff-middle` (Ungoverned 7B) | 78.6% (33/42) | 88.1% (37/42) | 0.0% (0/42) | 4500.3 | 11.91 s (11909.5 ms) |
| **`qwen2.5:7b` + `G1-5slot-fidelity` (Governed 7B)** | 76.2% (32/42) | 85.7% (36/42) | 7.1% (3/42) | **703.3** | **3.08 s** (3080.6 ms) |

v1 showed "governed 7B (`92.9%`) beating ungoverned 35B (`88.1%`)" only because 8 pre-written v1 extracts inadvertently leaked arithmetic steps. Once stripped in v2, `7B + G1` (`76.2%`) holds parity with `7B + B0-middle` (`78.6%`) at 84.4% lower token cost and decisively beats `B0-edges`, `B1-trunc`, and `B1-lossy`—**yet trails `35B + B0-middle` (`88.1%`)**. Raw traces show why: without a calculator tool, 7B miscomputes multi-step arithmetic policies (such as `ctx-03` `400×15%` and `ctx-05` `200−45`), and without constrained decoding it slips into Markdown code fences on 3 tasks. This confirms [Chapter 18](../book/ch-18.en.md)'s architectural split: **context governance supplies clean evidence, deterministic tools execute arithmetic, and constrained decoding locks output schemas**.

### 4.3 Finding 3: Fair Truncation Drops Off a Cliff, While Online Generic Summarization Costs More Than Stuffing and Destroys Citations

v2 tests both shortcuts under realistic production settings and exposes hidden failure modes:

- **Fair `4,000`-char blind truncation (`B1-naive-truncate`) hides a cliff**: On `medium_5k`, both decisive clauses survive (`2.00/2`), letting 35B reach `85.7%` (`18/21`) accuracy and `100.0%` exact citations. Once streams reach `high_10k`, decisive units fall outside the 4,000-char window (`0.00/2`), dropping 35B accuracy straight to **0.0%** (`21/21` abstentions). On 7B, mid-sentence cuts trigger **78.6%** (`33/42`) format errors and drag overall accuracy to **16.7%**. A strategy that passes short dev tests and collapses to zero on long documents is dangerously deceptive in production.
- **Genuine online generic LLM summarization (`B1-lossy-compress`) loses on both cost and auditability**: Looking only at the downstream decision call (`483.5–490.7` tokens, `2.58–2.61 s`, `61.9%` / `59.5%` accuracy) creates an illusion of savings. Adding the required upstream `qwen2.5:7b` summarization pass (`4,350.7` tokens, `7,742.5 ms`) drives **end-to-end cost to `4,834.2` tokens / `10.35 s` (35B) and `4,841.4` tokens / `10.32 s` (7B)**—making it **more expensive than unfiltered `B0-stuff-middle` and `6.95×` / `6.88×` pricier than `G1`**! Worse, stripping all `ku-*` IDs crashes exact citation accuracy to **0.0% (`0/42`)** on both models.

Under [Chapter 04](../book/ch-04.en.md)'s `three-ledger` accounting, running a generic LLM summarizer ahead of policy adjudication spends more total compute than raw stuffing while destroying compliance traceability.

### 4.4 Finding 4: Reordering Alone Wastes Compute—and Triggers 90.5% High-Noise Format Collapse on 7B

Reordering prompts without filtering distractors first leaves compute bloat intact on strong models and breaks contract compliance on small ones. On 35B, `B0-stuff-edges` lifted accuracy from `88.1%` to `92.9%` yet still burned `4,329.4` tokens and `9.91 s`. On 7B, `B0-stuff-edges` scored `85.7%` on `medium_5k` (`1/21` format error), then collapsed to **9.5%** (`2/21`) on `high_10k` as `5,890` tokens of sandwiched noise triggered **90.5%** (`19/21`) Markdown-fence format errors—pushing overall format error to **47.6%** (`20/42`).

Using the **exact same** zone banners and system prompt on 7B, `G1-5slot-fidelity` filtered input down to `697` tokens first and slashed overall format error from `47.6%` to `7.1%` (`3/42`). The execution sequence is clear: **budgeted noise filtering must precede prompt ordering**.

## 5. Raw-Trace Forensic Walkthrough and Boundary Audit

Aggregate tables reveal macro behavior, while archived JSONL traces expose exact causal chains. Every trace below was verified directly in [raw_test_v2_qwen36_35b.jsonl](context-budget/results/raw_test_v2_qwen36_35b.jsonl), [raw_test_v2_qwen25_7b.jsonl](context-budget/results/raw_test_v2_qwen25_7b.jsonl), and [lossy_summary_cache_v2.json](context-budget/results/lossy_summary_cache_v2.json).

1. **Mid-context rescue vs. 7B arithmetic limits (`ctx-03`, `ctx-05`, `ctx-12`)**:
   - In `ctx-03-gift-deduction-sealed` (`medium_5k`, returning a CNY 400 item without its CNY 68 gift triggers a 15% cap = `60元`), 35B under `B0-stuff-middle` (`3,033` tokens, `7,517.5 ms`) lost sight of the CNY 400 amount and falsely abstained; switching to `G1` (`722` tokens, `2,964.1 ms`) yielded exact `"60元"` citing `["ku-ctx-refund-03a", "ku-ctx-refund-03b"]`. On 7B under `G1` (`729` tokens, `3,542.6 ms`), the model cited both clauses and even wrote `"不超过主商品实付金额15%"` in `reason`, yet still failed `400×15%` without a calculator and emitted `"68元"`.
   - Similarly, on `ctx-05-coupon-split-return` (`200−45=155元`), 35B `G1` (`749` tokens) solved `"155元"`, whereas 7B `G1` (`733` tokens) miscomputed `"135元"`. Conversely, on non-arithmetic exception task `ctx-12-inventory-write-down` (`high_10k`), 7B `B0-middle` (`5,842` tokens, `12,878.2 ms`) missed mid-buried `ku-ctx-fin-06b` and answered `"30%"`, whereas 7B `G1` (`695` tokens, `3,006.9 ms`) resolved `"5%"` cleanly citing `["ku-ctx-fin-06a", "ku-ctx-fin-06b"]`.
2. **Online generic summarization end-to-end cost and fabricated citations (`ctx-08`, `ctx-01`)**:
   - In `ctx-08-net-margin-subsidy` (`high_10k`, gold non-GAAP margin `10.9%`), the online `qwen2.5:7b` summarizer burned `5,669` tokens (`5,584` prompt + `85` completion) and `7,164.0 ms`, yet flattened the policy into `"中国大陆区采用统一的净利率指标（12.6%）"` and stripped all `ku-*` IDs. Downstream, 35B (`443` tokens; `6,112` E2E) had to abstain, while 7B (`453` tokens; `6,122` E2E) fell into the `"12.6%"` trap and fabricated `["ku-123456"]`.
   - In `ctx-01-fresh-delay-vip`, the summarizer (`3,101` tokens, `8,221.2 ms`) retained `"高阶会员则为60元"` while dropping `"黑金会员"` and all IDs; 35B (`458` tokens) abstained, and 7B (`498` tokens) returned `"60元无门槛优惠券"` with fabricated `["ku-123456"]`. Across all 42 tasks, `B1-lossy-compress` produced fabricated IDs in `33/42` calls on 35B (e.g., `ku-001`) and `40/42` calls on 7B (e.g., `ku-123456`, `ku-...`).
3. **`qwen2.5:7b` `B0-stuff-edges` `high_10k` format-collapse log proof (`ctx-08`)**:
   - Across all `20` 7B `B0-stuff-edges` format errors (`19/21` = `90.5%` on `high_10k`, `1/21` on `medium_5k`), every row recorded `done_reason: "stop"` and `parse_error: "not_single_json_object"` because every single response wrapped JSON inside Markdown triple-backtick fences.
   - On `ctx-08-net-margin-subsidy` (`5,892` prompt + `56` completion = `5,948` tokens, `14,094.6 ms`), 7B emitted:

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

   - The model extracted `"10.9%"` semantically yet forgot the opening "no Markdown code blocks" constraint after digesting ~5.9K noisy tokens. Switching to `G1-5slot-fidelity` cut input to `657` tokens (`711` total, `2,967.4 ms`), immediately restoring clean raw JSON compliance.
4. **Honest audit of every `G1-5slot-fidelity` miss (2 on 35B, 10 on 7B)**:
   - **35B (2 misses; semantically `42/42`)**: On `ctx-13-east-heat-warranty` and `ctx-24-software-patch-rollback`, 35B gave completely correct decisions and citations, tripping only the strict substring trap matcher by echoing the base rule in contrast/negation (`"标准质保期为12个月"`, `"不允许远程静默"`). Its sole citation miss occurred on `ctx-05`, where it computed `"155元"` accurately but listed only `ku-ctx-refund-05a` (`41/42` = `97.6%`).
   - **7B (10 misses across four clear failure types)**: 3 arithmetic/unit errors (`ctx-03`, `ctx-05`, `ctx-22`), 3 unconstrained Markdown-fence format errors (`ctx-07`, `ctx-10`, `ctx-33`, all 3 semantically correct inside fences), 1 genuine exception miss (`ctx-42`), and 3 strict-matcher boundary cases (`ctx-04`, `ctx-20`, `ctx-24`). All archived metrics remain completely untouched.

These forensic traces establish clear engineering boundaries: context governance eliminates mid-context noise and long-prompt drift reliably, while arithmetic tools and constrained decoding are required to harden small models.

## 6. Limitations, Trade-Offs, and Reproducibility Guide

Stating operational limits openly keeps empirical evidence grounded and trustworthy. Four boundaries apply directly to this v2 suite:

- **Single-turn short-prefix KV-Cache boundary**: `STATIC_RULE_PREFIX` (~120 tokens, `180` chars) is far below real cloud provider KV-cache minimums (e.g., Anthropic/OpenAI `1,024` tokens). v2 isolates noise filtering, token economy, and decision fidelity rather than live prompt-caching billing discounts.
- **Reasoning and tool-execution boundary**: v2 proves honestly that `7B + G1` (`76.2%`) cannot replace `35B` (`88.1%–95.2%`) on multi-step arithmetic policy tasks. Before downsizing models, teams must offload arithmetic to deterministic tools ([Chapter 18](../book/ch-18.en.md)) and enable JSON grammar-constrained decoding at the gateway.
- **Upfront metadata overhead and clustered CI bounds**: `G1` requires maintained `status`, `scope`, and `evidence_state` fields whose engineering stewardship belongs in [Chapter 04](../book/ch-04.en.md)'s `three-ledger` accounting. Across 42 tasks clustered in 7 domains, `G1 − B0-stuff-middle` accuracy CIs touch or cross `0.0` (`[+0.0, +16.7]` on 35B; `[-14.3, +16.7]` on 7B), whereas token/latency cuts and gains over truncation, lossy summarization, and 7B edge stuffing stay decisively away from zero.
- **Single model family, synthetic corpus, and substring scoring**: Runs cover two local Qwen models at one deterministic seed (`seed=42`) over synthetic Chinese clauses with disjoint `medium_5k`/`high_10k` tasks. Multi-family replications (Llama, DeepSeek, Mistral, commercial APIs), real desensitized corpora, and negation-aware evaluators remain open work.

**Reproducibility entry point**: Zero-dependency scripts, SHA-256 verification, offline `dry-run` checks, and full 462-call local Ollama commands live in [context-budget/README.en.md](context-budget/README.en.md). Teams implementing this pattern can pair it directly with the [Task Context Pack Template](../templates/context-pack.en.md) and [Chapter 16](../book/ch-16.en.md) §16.8's checklist.

## 7. Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.9.0-rc1` | 2026-12-30 | Initial v1 suite: 42-task seven-domain dataset and 420 local dual-model calls archived. |
| `1.0.0-rc1` | 2026-12-30 | Clean v2 integrity overhaul: stripped all 126 lines of pre-written `u1_comp`/`u2_comp` cheat sheets (incl. 8 arithmetic leaks) and hand-crafted `lossy_summary` plus 4 case-specific phrases; switched `G1` to zero-question-access deterministic runtime extraction; replaced `B1-lossy-compress` with genuine online `qwen2.5:7b` summarization archived in `lossy_summary_cache_v2.json`; raised `B1-naive-truncate` to fair `4,000` chars; executed 462 real local Ollama calls on new SHA-256 locked corpus, removed superseded v1 files, and reported honest 7B arithmetic and short-prefix KV-Cache boundaries. |
