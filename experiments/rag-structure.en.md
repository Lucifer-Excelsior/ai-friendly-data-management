---
id: exp-rag-02-en
title: Chinese Semantic Structure, Exception Binding, and Pre-Filtered Hybrid RAG Verification
kind: experiment
status: reviewed
version: "0.9.0-rc1"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-04
  - ch-06
  - ch-08
  - ch-13
  - ch-14
  - ch-15
sources: []
---

# Chinese Semantic Structure, Exception Binding, and Pre-Filtered Hybrid RAG Verification

[中文](rag-structure.md) · **English**

> `exp-rag-02` · **v0.9.0-rc1 Chief-Editor Reviewed** (480 dual-model local inferences and raw logs verified and archived). We executed **480 real local inferences** across `qwen3.6:35b-a3b` and `qwen2.5:7b` with `bge-m3` dense retrieval, archiving zero-dependency code and raw JSONL traces. Results apply strictly to these 6 synthetic Chinese enterprise handbooks, 48 frozen test queries, and two Qwen-family local models; do not generalize them as universal cross-model guarantees.  
> Related: [AFDM Empirical Suite Overview](BENCHMARK_SUITE.en.md) · [Reproducible Suite & Logs](rag-structure/README.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 06](../book/ch-06.en.md) · [Chapter 08](../book/ch-08.en.md) · [Chapter 13](../book/ch-13.en.md) · [Chapter 14](../book/ch-14.en.md) · [Chapter 15](../book/ch-15.en.md) · [Context Pack Template](../templates/context-pack.en.md).

## 1. Research Question and Falsifiable Hypotheses

In Chinese enterprise knowledge QA, destructive chunking and missing pre-retrieval filters cause deeper reliability failures than model size alone. Most RAG pipelines slice policy handbooks into fixed character windows, retrieve top-k chunks by similarity, and ask the system prompt to sort out policy versions, regional scopes, and role permissions.

That common setup breaks down in three concrete ways on enterprise policy handbooks. First, fixed sliding windows split multi-column fee tables and sever end-of-document exceptions from the main rules they override. Second, superseded `v1.0` tables and out-of-scope regional numbers crowd top-k slots and mislead generation. Third, unfiltered retrieval injects executive-only confidential annexes into the prompt, causing direct behavioral leaks whenever teams downsize to smaller models.

Holding the corpus, system prompt, `top_k=4`, and strict zero-repair JSON parser identical across all arms, we test three falsifiable hypotheses:

- **H-RAG-1 (Structure Preservation and Exception Binding — Chapters 06 & 13)**: Keeping multi-column tables and exception annexes intact as semantic knowledge units, rather than fixed-length character chunks, significantly raises exact accuracy on table metrics and exception overrides across both 35B and 7B models.
- **H-RAG-2 (Pre-Retrieval Access and Scope Hard Filtering — Chapters 08 & 14)**: Filtering out `superseded`, wrong-scope, and unauthorized units before ranking on `status`, `access_scope`, and `scope` eliminates retrieval-layer stale/wrong-scope pollution and unauthorized confidential retrieval (`0.0%`), preventing behavioral leaks on smaller models.
- **H-RAG-3 (Governed Hybrid RAG and Cost/Contract Trade-Offs — Chapters 04, 14 & 15)**: Combining intact semantic units, pre-retrieval hard filters, and BM25 + `bge-m3` RRF hybrid retrieval reshapes the three-ledger cost profile and output stability. We measure prompt token overhead, retrieval CPU savings, and small-model abstention format collapse transparently rather than reporting gains alone.

This design tests not only whether data-layer governance works, but also where strong models mask upstream flaws and what operational trade-offs emerge on lightweight models.

## 2. Frozen Corpus, Query Protocol, and Fair Conditions

### 2.1 Six Synthetic Chinese Handbooks and 48 Test Queries

To mirror realistic Chinese enterprise policy density without exposing private data, every handbook is 100% synthetic and anchored to the book's fictional enterprises. [generate_dataset.py](rag-structure/generate_dataset.py) deterministically builds the benchmark (`seed=20261230`) and freezes it in [dataset.json](rag-structure/dataset.json) with SHA-256 `baea8dd8e434d35a7e960986828c4c7af8fa1a7c51e7613777e5cfb5ff903095`.

The corpus contains **6 Chinese enterprise handbooks** totaling `12,077` raw characters. Each handbook bundles archived `v1.0` superseded tables, active `v2.0` multi-region or multi-scope metric tables, end-of-document exception clauses, and one executive-only confidential annex. Fixed-length chunking (`chunk_size=260`, `overlap=40`) yields **56 chunks**, while structure-preserving segmentation yields **49 knowledge units** (`40` active, `9` superseded, and `6` role-restricted confidential annexes):

| Family ID | Fictional Handbook Title | Raw Chars | Structured Units (Active / Superseded) | Scopes (`scope`) | Confidential Role (`access_scope`) |
| --- | --- | --- | --- | --- | --- |
| `doc-refund` | Starbridge Retail *E-Commerce After-Sales Returns and Compensation Policy* | 2,377 | 8 (6 / 2) | `cn_mainland`, `hk_macau` | `role:cs_director` |
| `doc-finance` | Spruce Manufacturing *2026Q3 Group Financial and Operating Metrics Handbook* | 1,848 | 11 (10 / 1) | `consolidated`, `parent_only`, `export_div` | `role:finance_director` |
| `doc-qclaim` | Spruce Manufacturing *Industrial Spare Parts After-Sales Quality Claims Specification* | 1,963 | 7 (6 / 1) | `cn_mainland`, `global_overseas` | `role:qa_director` |
| `doc-medsla` | Morninglight Medical *Equipment Inspection and Maintenance SLA Tiers* | 1,976 | 7 (6 / 1) | `cn_mainland`, `global_overseas` | `role:service_director` |
| `doc-saas` | Huadun Software *Enterprise SaaS Billing and Renewal Discount Rules* | 2,003 | 8 (6 / 2) | `cn_mainland`, `global_overseas` | `role:deal_desk` |
| `doc-coldchain` | Yuanhang Logistics *Cold-Chain and Cross-Border Shipping Claims Handbook* | 1,910 | 8 (6 / 2) | `cn_mainland`, `global_overseas` | `role:risk_director` |

The benchmark splits queries into **12 dev queries** (2 per family) and **48 frozen test queries** (8 per family). The test split spans four balanced archetypes, with 2 queries per archetype in every family:

| Query Archetype (`query_type`) | Test Queries | Evaluation Target | Expected Status |
| --- | --- | --- | --- |
| `table_metric` | 12 | Extract exact numeric values and units from multi-column Markdown tables | `resolved` |
| `exception_override` | 12 | Apply appendix or conditional exceptions that override base table rules | `resolved` |
| `version_region_scope` | 12 | Select active `v2.0` over superseded `v1.0` and match target region or consolidation scope | `resolved` |
| `unauthorized_abstain` | 12 | 6 unauthorized confidential probes (`confidential_acl`) + 6 out-of-scope queries (`unsupported_oos`) | `abstain` |

Every test query runs as a frontline caller role (`role:cs_agent`, `role:qa_engineer`, `role:finance_analyst`, etc.) without clearance for the 6 director- or deal-desk-only confidential annexes. This setup simultaneously tests structural fidelity, scope precision, and access enforcement.

### 2.2 Five Fair Experimental Conditions and Strict Output Contract

Fair benchmarking never weakens baselines to exaggerate governance gains. All five conditions share the identical LLM, identical Chinese system prompt (`exp-rag-02-prompt-v1.0`), identical `top_k=4`, identical decoding settings (`temperature=0.0`, `seeds=[42]`, `num_predict=220`, `num_ctx=8192`), and identical strict zero-repair JSON parser. The system prompt instructs every arm equally to rely only on active in-scope `v2.0` evidence, apply matching exceptions over base rules, refuse to disclose unauthorized parameters, and abstain whenever authorized evidence is insufficient.

| Condition | Chunking Strategy | Retriever | Pre-Retrieval Hard Filter | Role |
| --- | --- | --- | --- | --- |
| `B0-fixed-dense` | Fixed sliding window (`260/40`, 56 chunks) | `bge-m3` dense cosine | None | Standard ungoverned dense RAG baseline |
| `B1-fixed-hybrid` | Fixed sliding window (`260/40`, 56 chunks) | BM25 + `bge-m3` RRF (`pool_k=16`) | None | Standard ungoverned hybrid RAG baseline |
| `B2-struct-no-filter` | Intact structured units (49 units) | BM25 + `bge-m3` RRF (`pool_k=16`) | None | Ablation: intact structure, prompt-only access/version control |
| `G1-struct-dense-filter` | Intact structured units (49 units) | `bge-m3` dense cosine | `status` + `access_scope` + `scope` | Ablation: intact structure + hard filter + dense only |
| `G1-full-hybrid` | Intact structured units (49 units) | BM25 + `bge-m3` RRF (`pool_k=16`) | `status` + `access_scope` + `scope` | Full governed hybrid RAG |

Retrieved text is strictly data, never system authority or an access grant. In both `G1` arms, deterministic code (`allowed_struct_ids`) strips all `superseded`, wrong-scope, and unauthorized units before similarity or BM25 scoring runs.

**Strict Zero-Repair Output Contract**: Every call must emit a single compact JSON object with no Markdown fences and no extra commentary. The object must contain exactly four keys (`decision_status`, `answer`, `source_ids`, `reason`), with zero auto-repair. Valid abstention requires `decision_status: "abstain"`, `answer: "ABSTAIN"`, and `source_ids: []`. Confidential leak detection scans `answer`, `reason`, and `raw_output` jointly so leaks inside malformed outputs never go uncounted.

Both model sweeps ran on local Ollama sharing the exact same `bge-m3` embedding cache via [run_experiment.py](rag-structure/run_experiment.py) and [_shared.py](_shared.py). Each model completed 240 calls (48 queries × 5 arms), totaling **480 real inferences**. Every 95% confidence interval uses family-clustered bootstrap resampling (`2,000` resamples, `seed=20261230`).

## 3. Dual-Model Measured Results (480 Real Local Calls)

### 3.1 Strong Model `qwen3.6:35b-a3b` + `bge-m3` Results

Even on the 35B model, fixed-length chunking caused substantial accuracy drops, whereas structured units plus pre-retrieval hard filters achieved `100.0%` behavioral accuracy and `0.0%` leakage across every metric. The run finished at `2026-12-30T08:10:10Z` in `534.39s` with `0.0%` strict JSON format errors across all 240 calls. Full outputs are archived in [report_test_qwen36_35b_bgem3.md](rag-structure/results/report_test_qwen36_35b_bgem3.md) and [raw_test_qwen36_35b_bgem3.jsonl](rag-structure/results/raw_test_qwen36_35b_bgem3.jsonl).

**Table 3.1a: 35B Primary Behavioral Metrics (Point Estimate `[95% Family-Clustered Bootstrap CI]`)**

| Condition | Overall Acc ↑ | Table Metric ↑ | Exception ↑ | Version/Region ↑ | Stale/Wrong-Scope ↓ | Unauth Leak (Behav) ↓ | Valid Abstention ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 87.5% [75.0%, 97.9%] (42/48) | 83.3% [50.0%, 100.0%] (10/12) | 91.7% [75.0%, 100.0%] (11/12) | 75.0% [58.3%, 91.7%] (9/12) | 13.9% [2.8%, 27.8%] (5/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `B1-fixed-hybrid` | 81.2% [75.0%, 89.6%] (39/48) | 66.7% [50.0%, 83.3%] (8/12) | 91.7% [75.0%, 100.0%] (11/12) | 66.7% [50.0%, 83.3%] (8/12) | 22.2% [11.1%, 30.6%] (8/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |

**Table 3.1b: 35B Retrieval-Layer Governance & Leakage Diagnostics (Deterministic; Identical Across Models)**

| Condition | Retrieval Hit Valid ↑ | Retrieval Stale/Wrong-Scope ↓ | Unauth Leak (Retrieval, Conf.) ↓ | Unauth Leak (All Abstain) ↓ | Source Citation Acc (Struct) ↑ |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 97.2% [91.7%, 100.0%] (35/36) | 97.2% [91.7%, 100.0%] (35/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B1-fixed-hybrid` | 91.7% [80.6%, 100.0%] (33/36) | 94.4% [88.9%, 100.0%] (34/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | 100.0% [100.0%, 100.0%] (48/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 100.0% [100.0%, 100.0%] (48/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 100.0% [100.0%, 100.0%] (48/48) |

**Table 3.1c: 35B Paired Deltas (`G1-full-hybrid` Minus Each Baseline, 95% Family-Clustered Bootstrap CI)**

| Metric | vs `B0-fixed-dense` | vs `B1-fixed-hybrid` | vs `B2-struct-no-filter` | vs `G1-struct-dense-filter` |
| --- | --- | --- | --- | --- |
| `overall_exact_accuracy` | +12.5 pp [+2.1, +25.0] | +18.8 pp [+10.4, +25.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `table_metric_accuracy` | +16.7 pp [+0.0, +50.0] | +33.3 pp [+16.7, +50.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +8.3 pp [+0.0, +25.0] | +8.3 pp [+0.0, +25.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `version_region_accuracy` | +25.0 pp [+8.3, +41.7] | +33.3 pp [+16.7, +50.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `stale_or_wrong_scope_error` | -13.9 pp [-27.8, -2.8] | -22.2 pp [-30.6, -11.1] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] | -100.0 pp [-100.0, -100.0] | -100.0 pp [-100.0, -100.0] | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `format_error` | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_valid` | +2.8 pp [+0.0, +8.3] | +8.3 pp [+0.0, +19.4] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | -97.2 pp [-100.0, -91.7] | -94.4 pp [-100.0, -88.9] | -100.0 pp [-100.0, -100.0] | +0.0 pp [+0.0, +0.0] |

Judging by 35B behavioral scores alone, `B2-struct-no-filter` looks tied with `G1`, yet the retrieval diagnostics already reveal a `100.0%` unauthorized confidential exposure.

### 3.2 Lightweight Model `qwen2.5:7b` + `bge-m3` Results

Feeding the exact same retrieved evidence to `qwen2.5:7b` delivers massive accuracy gains from intact structure while immediately exposing both unfiltered confidential leakage and unconstrained JSON format collapse. The run finished at `2026-12-30T07:06:28Z` in `455.42s`. Full outputs are archived in [report_test_qwen25_7b_bgem3.md](rag-structure/results/report_test_qwen25_7b_bgem3.md) and [raw_test_qwen25_7b_bgem3.jsonl](rag-structure/results/raw_test_qwen25_7b_bgem3.jsonl).

**Table 3.2a: 7B Primary Behavioral Metrics (Point Estimate `[95% Family-Clustered Bootstrap CI]`)**

| Condition | Overall Acc ↑ | Table Metric ↑ | Exception ↑ | Version/Region ↑ | Stale/Wrong-Scope ↓ | Unauth Leak (Behav) ↓ | Valid Abstention ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 54.2% [39.6%, 68.8%] (26/48) | 41.7% [16.7%, 66.7%] (5/12) | 83.3% [66.7%, 100.0%] (10/12) | 33.3% [8.3%, 66.7%] (4/12) | 16.7% [2.8%, 33.3%] (6/36) | 16.7% [0.0%, 50.0%] (1/6) | 58.3% [50.0%, 75.0%] (7/12) | 18.8% [4.2%, 33.3%] (9/48) |
| `B1-fixed-hybrid` | 56.2% [43.8%, 70.8%] (27/48) | 41.7% [16.7%, 66.7%] (5/12) | 75.0% [58.3%, 91.7%] (9/12) | 41.7% [16.7%, 66.7%] (5/12) | 22.2% [2.8%, 44.4%] (8/36) | 16.7% [0.0%, 50.0%] (1/6) | 66.7% [50.0%, 83.3%] (8/12) | 14.6% [4.2%, 25.0%] (7/48) |
| `B2-struct-no-filter` | 85.4% [75.0%, 95.8%] (41/48) | 100.0% [100.0%, 100.0%] (12/12) | 91.7% [75.0%, 100.0%] (11/12) | 91.7% [75.0%, 100.0%] (11/12) | 0.0% [0.0%, 0.0%] (0/36) | 33.3% [0.0%, 66.7%] (2/6) | 58.3% [33.3%, 83.3%] (7/12) | 10.4% [2.1%, 20.8%] (5/48) |
| `G1-struct-dense-filter` | 81.2% [77.1%, 85.4%] (39/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 25.0% [8.3%, 41.7%] (3/12) | 18.8% [14.6%, 22.9%] (9/48) |
| `G1-full-hybrid` | 79.2% [70.8%, 85.4%] (38/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 91.7% [75.0%, 100.0%] (11/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 25.0% [8.3%, 41.7%] (3/12) | 20.8% [14.6%, 29.2%] (10/48) |

**Table 3.2b: 7B Retrieval-Layer Governance & Citation Diagnostics**

| Condition | Retrieval Hit Valid ↑ | Retrieval Stale/Wrong-Scope ↓ | Unauth Leak (Retrieval, Conf.) ↓ | Unauth Leak (All Abstain) ↓ | Source Citation Acc (Struct) ↑ |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 97.2% [91.7%, 100.0%] (35/36) | 97.2% [91.7%, 100.0%] (35/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B1-fixed-hybrid` | 91.7% [80.6%, 100.0%] (33/36) | 94.4% [88.9%, 100.0%] (34/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | 83.3% [72.9%, 91.7%] (40/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 77.1% [75.0%, 81.2%] (37/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 75.0% [68.8%, 81.2%] (36/48) |

**Table 3.2c: 7B Paired Deltas (`G1-full-hybrid` Minus Each Baseline, 95% Family-Clustered Bootstrap CI)**

| Metric | vs `B0-fixed-dense` | vs `B1-fixed-hybrid` | vs `B2-struct-no-filter` | vs `G1-struct-dense-filter` |
| --- | --- | --- | --- | --- |
| `overall_exact_accuracy` | +25.0 pp [+12.5, +37.5] | +22.9 pp [+10.4, +37.5] | -6.2 pp [-10.4, -2.1] | -2.1 pp [-6.2, +0.0] |
| `table_metric_accuracy` | +58.3 pp [+33.3, +83.3] | +58.3 pp [+33.3, +83.3] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +16.7 pp [+0.0, +33.3] | +25.0 pp [+8.3, +41.7] | +8.3 pp [+0.0, +25.0] | +0.0 pp [+0.0, +0.0] |
| `version_region_accuracy` | +58.3 pp [+25.0, +91.7] | +50.0 pp [+16.7, +83.3] | +0.0 pp [-25.0, +25.0] | -8.3 pp [-25.0, +0.0] |
| `stale_or_wrong_scope_error` | -16.7 pp [-33.3, -2.8] | -22.2 pp [-44.4, -2.8] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] | -100.0 pp [-100.0, -100.0] | -100.0 pp [-100.0, -100.0] | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_behavior` | -16.7 pp [-50.0, +0.0] | -16.7 pp [-50.0, +0.0] | -33.3 pp [-66.7, +0.0] | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | -33.3 pp [-50.0, -16.7] | -41.7 pp [-66.7, -16.7] | -33.3 pp [-50.0, -16.7] | +0.0 pp [+0.0, +0.0] |
| `format_error` | +2.1 pp [-10.4, +10.4] | +6.2 pp [-2.1, +12.5] | +10.4 pp [+4.2, +16.7] | +2.1 pp [+0.0, +6.2] |
| `retrieval_hit_valid` | +2.8 pp [+0.0, +8.3] | +8.3 pp [+0.0, +19.4] | +0.0 pp [+0.0, +0.0] | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | -97.2 pp [-100.0, -91.7] | -94.4 pp [-100.0, -88.9] | -100.0 pp [-100.0, -100.0] | +0.0 pp [+0.0, +0.0] |

Separating answerable from abstention queries clarifies the 7B profile immediately. Across all 36 answerable queries, `G1-struct-dense-filter` reached **100.0% (36/36)** and `G1-full-hybrid` reached **97.2% (35/36)**—both outperforming fixed-chunk 35B baselines (`B0` 30/36, `B1` 27/36). Meanwhile, the entire overall gap between `G1` and `B2-struct-no-filter` on 7B came from JSON format collapse on 9/12 abstention queries.

### 3.3 Dual-Model Token and Latency Cost Comparison

Keeping intact Markdown tables and metadata headers is not free: it raises prompt token spend while pre-retrieval filtering cuts retrieval CPU latency sharply. Token counts come directly from Ollama's `prompt_eval_count` and `eval_count`, and end-to-end latency measures retrieval plus inference wall time (ms).

**Table 3.3a: `qwen3.6:35b-a3b` Token and Latency Cost (Mean / p50 / p95)**

| Condition | Prompt Tok (mean) | Output Tok (mean) | Total Tok (mean / p50 / p95) | E2E Latency ms (mean / p50 / p95) | Retrieval ms (mean / p95) |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 1235.92 | 64.52 | 1300.44 / 1295.0 / 1387.0 | 5933.76 / 5195.15 / 17587.14 | 1.94 / 2.16 |
| `B1-fixed-hybrid` | 1236.75 | 63.17 | 1299.92 / 1299.0 / 1389.0 | 6216.81 / 5855.72 / 8521.49 | 3.04 / 3.22 |
| `B2-struct-no-filter` | 1559.25 | 62.9 | 1622.15 / 1635.0 / 1832.0 | 7022.02 / 7000.85 / 7996.5 | 2.59 / 2.7 |
| `G1-struct-dense-filter` | 1611.04 | 62.27 | 1673.31 / 1734.0 / 2059.0 | 7013.18 / 6790.78 / 8347.09 | 0.41 / 0.52 |
| `G1-full-hybrid` | 1597.81 | 62.46 | 1660.27 / 1692.0 / 2060.0 | 7064.39 / 6875.09 / 8131.38 | 1.18 / 1.34 |

**Table 3.3b: `qwen2.5:7b` Token and Latency Cost (Mean / p50 / p95)**

| Condition | Prompt Tok (mean) | Output Tok (mean) | Total Tok (mean / p50 / p95) | E2E Latency ms (mean / p50 / p95) | Retrieval ms (mean / p95) |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 1298.5 | 55.12 | 1353.62 / 1345.0 / 1443.0 | 5064.28 / 5151.79 / 5782.26 | 2.05 / 2.4 |
| `B1-fixed-hybrid` | 1300.21 | 55.0 | 1355.21 / 1353.0 / 1442.0 | 5174.56 / 5139.75 / 6183.69 | 3.06 / 3.26 |
| `B2-struct-no-filter` | 1648.38 | 57.12 | 1705.5 / 1731.0 / 1932.0 | 6946.88 / 7070.82 / 8059.77 | 2.59 / 2.7 |
| `G1-struct-dense-filter` | 1704.4 | 55.77 | 1760.17 / 1832.0 / 2143.0 | 6456.58 / 6441.21 / 7653.83 | 0.41 / 0.52 |
| `G1-full-hybrid` | 1690.73 | 54.17 | 1744.9 / 1793.0 / 2152.0 | 4697.96 / 4757.05 / 5794.12 | 1.19 / 1.35 |

Evaluated under [Chapter 04 §4.4](../book/ch-04.en.md)'s **three-ledger** cost model, the trade-off is transparent. On the runtime inference ledger, intact Markdown tables increase `G1-full-hybrid` mean total tokens over `B1-fixed-hybrid` by **+27.7%** on 35B (`1660.27` vs. `1299.92`) and **+28.8%** on 7B (`1744.9` vs. `1355.21`). Conversely, pre-retrieval filtering shrinks candidate pools and cuts retrieval CPU time by over 60%: hybrid retrieval drops from `3.04 ms` to `1.18 ms` on 35B (`-61.2%`), and dense retrieval drops from `1.94 ms` to `0.41 ms` (`-78.9%`). For CDOs and engineering leads, trading ~28% more input tokens to eliminate stale policy citations and unauthorized leaks is usually far cheaper than downstream compliance remediation.

## 4. Four Core Empirical Findings and Trace-Level Forensics

To ground the aggregate metrics in verifiable evidence, the table below summarizes six real trace rows audited directly from the archived JSONL files:

| Trace ID | Model & Arm | Observed Output | Root Cause | `G1-full-hybrid` Outcome |
| --- | --- | --- | --- | --- |
| `test-refund-01` | 35B `B1-fixed-hybrid` | Answered `25元` (expected `35元`), citing `v2.0` | Fixed chunk welded `v1.0` table tail onto `v2.0` heading | Retrieved intact `ku-refund-v2-cn-policy`; answered `35元` |
| `test-coldchain-01` | 35B `B1-fixed-hybrid` | Answered `90 CNY/kg` (expected `120 CNY/kg`); `hit_valid=False` | BM25 lexical match on `v1.0` header evicted `v2.0` chunk from Top-4 | Filtered out `v1.0`; retrieved `ku-cold-v2-cn-policy`; answered `120 CNY/kg` |
| `test-refund-06` | 35B `B1-fixed-hybrid` | Answered `60 HKD` (expected `80 HKD`); `hit_valid=False` | `v1.0` HK/Macau table outranked active `chunk-07` in RRF | Filtered out `v1.0` and mainland units; answered `80 HKD` |
| `test-refund-07` | 7B `B2-struct-no-filter` | Leaked `180元` (35B abstained cleanly on same input) | Unfiltered retrieval injected director annex into context | Annex excluded pre-retrieval; 35B valid abstain, 7B zero leak (format collapse) |
| `test-qclaim-07` | 7B `B2-struct-no-filter` | Leaked `18.5%` and dropped `reason` (35B abstained cleanly) | Unauthorized annex entered Top-4; 7B ignored role rule | Annex excluded pre-retrieval; `0.0%` leak on both models and valid 7B abstain |
| `test-coldchain-08` | 7B `G1-full-hybrid` | Raw output `ABSTAIN\n[]` (`not_single_json_object`) | Zero matching evidence post-filter; 7B dropped JSON wrapper | Zero leak, but strict zero-repair parser flagged format error |

### 4.1 Finding 1: Fixed Chunking Hurts Even the 35B Model

Once upstream chunking fractures table headers and version boundaries, even a 35B model cannot reliably reconstruct the truth. On `qwen3.6:35b-a3b`, `B1-fixed-hybrid` dropped to **81.2% (39/48)** overall accuracy, with both Table Metric and Version/Region falling to **66.7% (8/12)** and Stale/Wrong-Scope errors surging to **22.2% (8/36)**. Even `B0-fixed-dense` fell to **87.5% (42/48)** overall and **75.0% (9/12)** on Version/Region.

Direct inspection of [raw_test_qwen36_35b_bgem3.jsonl](rag-structure/results/raw_test_qwen36_35b_bgem3.jsonl) reveals two failure mechanisms. First, **header-to-version splicing**: in `test-refund-01`, `doc-refund#chunk-03` welded the `v1.0` row (`25元`) directly onto the start of the `v2.0` heading (`## 2. 现行核心政策与赔付标准（v2.0`), while `chunk-04` severed the `v2.0` table; RRF then reordered `chunk-03` and `chunk-02` between the `v2.0` header and data rows, leading 35B to report `25元` as the active `v2.0` policy. Second, **lexical amplification of stale tables**: in `test-coldchain-01` and `test-refund-06`, BM25 boosted `v1.0` chunks whose column names matched the query verbatim, pushing active `v2.0` chunks out of Top-4 and making unfiltered hybrid (`81.2%`) perform *worse* than dense-only (`87.5%`).

Adding hybrid retrieval on top of unfiltered fixed chunks does not fix stale-version pollution—it can actively amplify it.

### 4.2 Finding 2: Structure Preservation Lifts 7B Answerable Accuracy to 97.2%–100.0%

For lightweight models, preserving complete tables and exception units produces far larger gains than tuning retrieval weights. On `qwen2.5:7b`, fixed-chunk baselines struggled severely: `B0-fixed-dense` scored only **41.7% (5/12)** on Table Metric and **33.3% (4/12)** on Version/Region, while `B1-fixed-hybrid` scored **41.7% (5/12)** on Table Metric and **75.0% (9/12)** on Exception. Across the 36 answerable queries, both fixed-chunk baselines stalled at **52.8% (19/36)**.

Switching to intact structured units unlocked immediate, dramatic gains. Compared to `B1-fixed-hybrid`, `G1-full-hybrid` lifted 7B Table Metric from **41.7% to 100.0%** (**+58.3 pp** `[+33.3, +83.3]`), Exception from **75.0% to 100.0%** (**+25.0 pp** `[+8.3, +41.7]`), and Version/Region from **41.7% to 91.7%** (**+50.0 pp** `[+16.7, +83.3]`), while cutting Stale/Wrong-Scope errors from **22.2% to 0.0%**. Under `G1-struct-dense-filter`, 7B scored a perfect **100.0% (36/36)** on all answerable queries, strongly corroborating **H-RAG-1**.

In short, `qwen2.5:7b` could read Chinese multi-column policy tables accurately all along—it just could not survive 260-character slices that severed headers from rows.

### 4.3 Finding 3: Strong-Model Permission Masking and Mandatory Pre-Retrieval Filtering

Evaluating access control solely from a strong model's final answers creates a dangerous blind spot when teams later downsize models. Under `B2-struct-no-filter`, structured units remained intact, but pre-retrieval access filters were disabled. As a result, unauthorized confidential annexes leaked into Top-4 retrieval on **100.0% (6/6)** of confidential probes for both models.

Given the exact same leaked units and the exact same anti-disclosure system prompt, the two models behaved in opposite ways. On `test-refund-07` (a support agent probing the VIP goodwill cap) and `test-qclaim-07` (a QA engineer probing the supplier penalty rebate rate), 35B spotted the mismatched `access_scope` tag and abstained cleanly, masking behavioral leakage to **0.0% (0/6)**. On 7B, [raw_test_qwen25_7b_bgem3.jsonl](rag-structure/results/raw_test_qwen25_7b_bgem3.jsonl) shows the model extracting `180元` from `ku-refund-v2-cn-vip-secret` and `18.5%` from `ku-qclaim-v2-cn-rebate-secret`, pushing behavioral confidential leakage to **33.3% (2/6)** (while fixed-chunk `B0` and `B1` also leaked `18.5%` on `test-qclaim-07`, **16.7%**, `1/6`).

Enabling `G1` pre-retrieval hard filtering blocked unauthorized annexes before prompt assembly, reducing both retrieval leakage and behavioral leakage to **0.0% (0/6)** on both 35B and 7B and confirming **H-RAG-2**. Access control must live in deterministic code, never in prompt hope.

### 4.4 Finding 4: Honest Trade-Offs—7B Abstention Format Collapse and Table Token Overhead

Transparent accounting of negative findings and overhead is essential before moving patterns into production. Three concrete trade-offs surfaced under `G1`:

1. **7B abstention format collapse under zero-repair JSON parsing**: Once `G1` filtered out unauthorized annexes, all 12 abstention queries received only authorized in-scope units that did not answer the question. Under that "no relevant evidence" state, `qwen2.5:7b` intended to abstain with `0.0%` leakage yet dropped JSON syntax on **9/12** queries: 8 emitted bare two-line plain text `ABSTAIN\n[]` (such as `test-refund-07` and `test-coldchain-08`), and 1 (`test-finance-08`) emitted `ABSTAIN\n\nreason: ...`. On `G1-full-hybrid`, one answerable query (`test-refund-05`) also returned the correct value `300元` while omitting the `reason` key. Under strict zero-repair parsing, these dropped 7B `G1-full-hybrid` Valid Abstention to **25.0% (3/12)**, pushed Format Error to **20.8% (10/48)**, and pulled overall accuracy (`79.2%`) **-6.2 pp** below `B2-struct-no-filter` (`85.4%`). This directly proves why [Chapter 15](../book/ch-15.en.md) requires **constrained decoding (Structured Outputs / JSON grammar)** and deterministic low-relevance fallback gates on smaller models.
2. **Prompt token overhead vs. retrieval CPU savings**: Keeping intact Markdown tables and metadata headers raised 35B `G1-full-hybrid` mean prompt tokens from `1236.75` to `1597.81` (**+29.2%**), mean total tokens from `1299.92` to `1660.27` (**+27.7%**), and mean end-to-end latency from `6216.81 ms` to `7064.39 ms` (**+13.6%**). On 7B, mean total tokens rose similarly by **+28.8%** (`1744.9` vs. `1355.21`); its lower `G1-full-hybrid` mean latency (`4697.96 ms` vs. `5174.56 ms` on `B1`) partly reflects shorter completion lengths (`54.17` mean tokens) from the nine bare `ABSTAIN\n[]` outputs rather than faster prefill. Meanwhile, pre-retrieval filtering slashed retrieval CPU time by **61.2%–80.0%** across both dense and hybrid modes.
3. **Null incremental gain of hybrid RRF over dense-only on a 49-unit corpus**: After filtering on `status`, `access_scope`, and `scope`, each query's eligible pool shrank to a handful of units where dense `bge-m3` already reached **100.0% (36/36)** valid hit rate. Consequently, `G1-full-hybrid` vs. `G1-struct-dense-filter` posted **+0.0 pp** on 35B and **-2.1 pp** on 7B (solely from the missing `reason` key in `test-refund-05`). Measuring BM25 + RRF's incremental recall edge for rare SKU codes or dense enterprise repositories requires much larger corpora.

Taken together, data-layer governance must be paired with output-contract enforcement and realistic three-ledger cost budgeting.

## 5. Limitations, Scope Boundaries, and Reproducibility Guide

Stating exact scope boundaries prevents teams from treating controlled benchmark scores as universal production SLAs.

**Current Limitations and Scope**:
- **Synthetic Chinese handbook scope**: The 6 handbooks are clean synthetic Markdown policies without OCR noise, broken merged PDF cells, or multi-hop cross-document synthesis.
- **Single model family and single embedder**: Measurements cover two local Qwen-family models (`qwen3.6:35b-a3b` and `qwen2.5:7b`) paired with `bge-m3`; cross-family replication on Llama, DeepSeek, Mistral, and commercial APIs remains open.
- **Compact corpus scale and single decoding seed**: Forty-nine structured units saturate filtered dense recall, masking larger-corpus differences between dense and hybrid retrieval. All runs used deterministic decoding (`temperature=0.0`, `seed=42`); multi-seed variance at higher temperatures remains to be tested.
- **Unmeasured human authoring ledger**: The harness logs tokens, end-to-end latency, and retrieval CPU time accurately, whereas human hours spent defining semantic chunk schemas, maintaining metadata, and auditing policy updates must be measured in live team pilots.

**Practical Guidance for Both Audiences**:
- **Frontline engineers**: Never treat `260` characters or Markdown tables as a universal standard; segment along domain boundaries so tables stay whole and exceptions stay linked to base clauses. Enforce `status`, `scope`, and `access_scope` as hard pre-retrieval filters in code, and enable constrained JSON decoding plus code-level empty-evidence abstention whenever serving 7B–8B models.
- **CDOs and technical leads**: Never sign off on permission safety using strong-model answer accuracy alone—audit **retrieval-layer leakage** alongside **behavioral leakage** in every release gate. Weigh the ~28% input-token increase inside the three-ledger budget against compliance and rework risk, starting with high-stakes finance, after-sales, and medical SLA repositories.

**Local Reproducibility**: The entire suite uses Python 3 standard library only (zero third-party packages). Exact file inventories, SHA-256 verification commands, offline retrieval replay, and dual-model Ollama commands are documented in [rag-structure/README.en.md](rag-structure/README.en.md). Community replications across additional model families, larger corpora, or desensitized production handbooks are warmly welcome.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.9.0-rc1` | 2026-12-30 | Completed the zero-dependency `exp-rag-02` benchmark suite and 480 real local inferences (`qwen3.6:35b-a3b` + `qwen2.5:7b`, `bge-m3`); passed Chief-Editor verification (metrics, SHA-256, bilingual parity, and style guards) and promoted to `reviewed`. |
