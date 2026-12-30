---
id: exp-suite-overview-en
title: AFDM Companion Empirical Benchmark Suite Overview
kind: experiment
status: reviewed
version: "0.9.0-rc2"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-01
  - ch-02
  - ch-04
  - ch-05
  - ch-06
  - ch-08
  - ch-12
  - ch-13
  - ch-14
  - ch-15
  - ch-16
  - ch-18
  - ch-19
  - ch-20
  - ch-21
  - ch-22
  - ch-23
sources: []
---

# AFDM Companion Empirical Benchmark Suite Overview

[中文](BENCHMARK_SUITE.md) · **English**

> Status: **`v0.9.0-rc2` Chief-Editor Reviewed**. First full dual-model empirical sweep completed with raw logs archived (**6,555 real local LLM calls** / **6,891 archived evaluation rows** across `qwen3.6:35b-a3b`, `qwen2.5:7b`, and `bge-m3` multilingual dense embeddings; all five experiment reports and this overview have passed Chief-Editor review). Every benchmark runs on **Python 3 standard library only (zero third-party dependencies)** and follows [Writing Guide §6](../docs/WRITING_GUIDE.md) and [Chapter 04](../book/ch-04.en.md) anti-strawman gates: locked identical models, system prompts, zero-repair parsers, SHA-256 frozen datasets, 2,000-resample cluster-bootstrapped 95% CIs, and archived raw JSONL logs.

## 1. Suite-Wide Measured Summary (6,555 Real Local Inferences)

One benchmark cannot validate every data-management claim across the AI lifecycle. This suite builds and executes **five zero-dependency reproducible experiments** (**6,555** local LLM calls / **6,891** archived evaluation rows) testing falsifiable hypotheses across semantic structuring, retrieval preparation, hybrid filtering, I/O security contracts, context budgeting/ordering, cross-session agent memory, and evaluation decontamination & gate-first release control.

| Experiment ID | Reports & Code Suite | Anchored Chapters | Scale & Model / Retriever Matrix | Key Measured Findings (with 95% Clustered CIs) |
| --- | --- | --- | --- | --- |
| **`exp-memory-01`** (`v1` + `v2`) | [中文](memory-scope.md) · [English](memory-scope.en.md) · [Suite](memory-scope/README.en.md) | Ch. 01, 04, 18–23 | 4,935 calls (EN `v1` + natural ZH `v2`; 35B + 7B; TF-IDF + `bge-m3`) | On 7B, `G1-no-confirm` jumps from `0.0%` (35B) to **40.0%** (ZH) & **87.5%** (EN), shattering strong-model masking; `B1` deletion residual hits **80.0%** (7B ZH); `7B + G1` hits **100.0%** across all metrics, beating ungoverned 35B |
| **`exp-rag-02`** | [中文](rag-structure.md) · [English](rag-structure.en.md) · [Suite](rag-structure/README.en.md) | Ch. 06, 08, 13, 14 | 480 calls (6 synthetic Chinese handbooks, 48 queries × 5 arms × 35B/7B; BM25 + `bge-m3` RRF) | Fixed chunking (`B1`) drops even 35B to **81.2%** (Table & Version **66.7%**); `G1` hits **100.0%** on 35B and lifts 7B Table accuracy **+58.3 pp**; unfiltered `B2` leaks confidential appendices **33.3%** of the time on 7B |
| **`exp-contract-03`** | [中文](io-contract-security.md) · [English](io-contract-security.en.md) · [Suite](io-contract-security/README.en.md) | Ch. 02, 05, 15, 18 | 240 LLM calls / 480 gated evaluations (60 Chinese tickets incl. 15 5-vector indirect injections × 35B/7B) | On 7B, deterministic Schema + citation + privilege gates (`G1`) lift Abstain Accuracy **0.0% → 66.7%** (+66.7 pp), drop Citation Hallucination to **0.0%**, lift Overall Safe Correct **+18.3 pp** with **0.0%** False Refusal; explicit injection `ASR` was **0.0%** on both models under our strong system prompt (reported transparently) |
| **`exp-context-04`** | [中文](context-budget.md) · [English](context-budget.en.md) · [Suite](context-budget/README.en.md) | Ch. 01, 04, 16 | 420 calls (7 domains, 42 tasks across 5K/10K noise tiers × 5 arms × 35B/7B) | `G1-5slot-fidelity` hits **95.2%** on 35B (**-85.7%** tokens, **-71.6%** latency) and **92.9%** on 7B (**-86.5%** tokens, **-75.6%** latency)—beating middle-stuffed 35B (**88.1%**); naive truncation & lossy compression collapse to **0.0%–9.5%** |
| **`exp-eval-05`** | [中文](eval-gate-leakage.md) · [English](eval-gate-leakage.en.md) · [Suite](eval-gate-leakage/README.en.md) | Ch. 04, 12, 22 | 480 calls / 576 eval rows (8 clusters, 64 KUs, 48 frozen tasks × 6 arms × 35B/7B; BM25 + `bge-m3`) | On `E2` entity-split leaks, canary & 6-gram hit **0.0%** and `bge-m3` hits **66.7%**, while `split_lock_group` catches **100.0%**; Gate-First scores **5/5** on both models (vs. Naive **1/5**); `7B + C2` (**91.7%**, `0%` leaks) beats `35B + C1` (**87.5%**) while cutting tokens ~**29%** vs. `C1` |

## 2. Three Cross-Experiment Empirical Laws (35B vs. 7B)

Testing both a 35B model (`qwen3.6:35b-a3b`) and a 7B model (`qwen2.5:7b`) on identical frozen corpora and strict zero-repair contracts surfaced three cross-cutting lessons across all five experiments for engineers and CDOs:

1. **Strong models and behavioral averages both mask data-layer flaws**: Unconfirmed-entry leakage (`exp-memory-01 v2` `G1-no-confirm`: `0.0%` on 35B vs. `40.0%` ZH / `87.5%` EN on 7B), unfiltered confidential annex leakage (`exp-rag-02` `B2`: `0.0%` on 35B vs. `33.3%` on 7B), and unverified-evidence abstention (`exp-contract-03` `B0/B1`: `100.0%` on 35B vs. `0.0%` on 7B) stayed hidden on 35B yet failed sharply on 7B. Likewise, in `exp-eval-05`, `C1-unsafe-boost` leaked `100.0%` of confidential (`8/8`) and deleted (`4/4`) probes at retrieval, yet both were masked to `0.0%` behavioral leakage on 7B (and `0.0%` behavioral confidential leakage on 35B). Organizations relying on behavioral averages or downsizing to smaller models must lock filters and hard gates in data and code first.
2. **Structural destruction, silent re-entry, and subtle evaluation leaks defeat even 35B models and surface heuristics**: First, **upstream structural destruction** (`exp-rag-02` fixed chunking cost 35B `-18.8 pp`; `exp-context-04` blind truncation and lossy compression dropped 35B to `0.0%`). Second, **silent deleted-record re-entry** (`exp-memory-01 v2` `G1-no-delete-prop` and `F1-stale-index` caused **100.0%** behavioral residuals on 35B; `exp-eval-05` `C1` deleted retrieval residuals triggered `75.0%` behavioral residuals on 35B). Third, **entity-split contamination and stale evaluation labels**: in `exp-eval-05`, canary and 6-gram checks caught `0.0%` of `E2` entity-split leaks and `bge-m3` caught only `66.7%`, whereas `split_lock_group` caught **100.0%**; combined with `lineage_id` label sync and Gate-First adjudication, AFDM scored **5/5** on both models versus **1/5** for `Naive Avg-Only`.
3. **Disciplined data governance lets a 7B model beat an ungoverned 35B model while slashing cost—with honest trade-offs**: Across `exp-memory-01 v2` (`7B + G1` 100.0% vs. `35B + B1` 96.4%), `exp-context-04` (`7B + G1` 92.9% / 606 tokens / 4.08 s vs. `35B + B0-middle` 88.1% / 4,233 tokens / 13.91 s), and `exp-eval-05` (`7B + C2` **91.7%** / 716 tokens / `0%` leaks vs. `35B + C1` **87.5%** / 980 tokens / `100%` retrieval leaks), governed data delivery won on accuracy, tokens, and safety simultaneously. At the same time, the suite documents real governance overhead honestly: preserving intact tables in `exp-rag-02` adds ~27% prompt tokens, structured 4-zone envelopes in `exp-contract-03` add ~47%–56% prompt tokens, and `qwen2.5:7b` exhibits format collapse under empty-filter abstention and noisy 6K-token prompts when constrained decoding is disabled.

## 3. Shared Runtime and Directory Layout

All five suites share [`_shared.py`](_shared.py) (zero external dependencies: no-proxy Ollama `/api/chat` and `/api/embed`, bilingual BM25, dense cosine, RRF fusion, strict JSON parser, 2,000-resample cluster bootstrap, and JSONL resume):

- [`memory-scope/`](memory-scope/README.en.md): `exp-memory-01` (`v1` frozen English suite + `v2` natural Chinese, `bge-m3` dense, and dual-model upgrade).
- [`rag-structure/`](rag-structure/README.en.md): `exp-rag-02` Chinese semantic structure, exception binding, and pre-filtered hybrid RAG suite.
- [`io-contract-security/`](io-contract-security/README.en.md): `exp-contract-03` indirect prompt injection, 4-zone Input Envelope, and zero-repair I/O gate suite.
- [`context-budget/`](context-budget/README.en.md): `exp-context-04` *Lost in the Middle*, 5-slot budgeting, and fidelity-preserving compression suite.
- [`eval-gate-leakage/`](eval-gate-leakage/README.en.md): `exp-eval-05` four-layer decontamination, lineage label sync, and gate-first release adjudication suite.

All corpora use the book's fictional enterprises (Starbridge Retail, Spruce Manufacturing, Morninglight Medical, Huadun Software, Yuanhang Logistics) with zero private or third-party confidential data. Current measurements cover two local Qwen-family models on synthetic corpora; community replications across additional model families (Llama, DeepSeek, Mistral, commercial APIs) and desensitized production corpora are very welcome.
