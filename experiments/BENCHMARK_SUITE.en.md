---
id: exp-suite-overview-en
title: AFDM Companion Empirical Benchmark Suite Overview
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

> Status: **`v1.0.0-rc1` Chief-Editor Reviewed**. Clean dual-model empirical suite completed with raw logs archived (**6,597 real local LLM calls** / **6,891 archived JSONL evaluation rows** + **42 archived online generic LLM summaries** across `qwen3.6:35b-a3b`, `qwen2.5:7b`, and `bge-m3` multilingual dense embeddings; all five experiment reports and this overview have passed Chief-Editor review, including fair-baseline anti-strawman `v2` reruns for `exp-context-04` and `exp-eval-05`). Every benchmark runs on **Python 3 standard library only (zero third-party dependencies)** and follows [Writing Guide §6](../docs/WRITING_GUIDE.md) and [Chapter 04](../book/ch-04.en.md) anti-strawman gates: locked identical models, system prompts, zero-repair parsers, SHA-256 frozen datasets, 2,000-resample cluster-bootstrapped 95% CIs, and archived raw JSONL logs.

## 1. Suite-Wide Measured Summary (6,597 Real Local Inferences)

One benchmark cannot validate every data-management claim across the AI lifecycle. This suite builds and executes **five zero-dependency reproducible experiments** (**6,597** local LLM calls / **6,891** archived JSONL evaluation rows + **42** archived online LLM summaries) testing falsifiable hypotheses across semantic structuring, retrieval preparation, hybrid filtering, I/O security contracts, context budgeting/ordering, cross-session agent memory, and evaluation decontamination & gate-first release control.

| Experiment ID | Reports & Code Suite | Anchored Chapters | Scale & Model / Retriever Matrix | Key Measured Findings (with 95% Clustered CIs) |
| --- | --- | --- | --- | --- |
| **`exp-memory-01`** (`v1` + `v2`) | [中文](memory-scope.md) · [English](memory-scope.en.md) · [Suite](memory-scope/README.en.md) | Ch. 01, 04, 18–23 | 4,935 calls (EN `v1` + natural ZH `v2`; 35B + 7B; TF-IDF + `bge-m3`) | On 7B, `G1-no-confirm` jumps from `0.0%` (35B) to **40.0%** (ZH) & **87.5%** (EN), shattering strong-model masking; `B1` deletion residual hits **80.0%** (7B ZH); `7B + G1` hits **100.0%** across all metrics, beating ungoverned 35B |
| **`exp-rag-02`** | [中文](rag-structure.md) · [English](rag-structure.en.md) · [Suite](rag-structure/README.en.md) | Ch. 06, 08, 13, 14 | 480 calls (6 synthetic Chinese handbooks, 48 queries × 5 arms × 35B/7B; BM25 + `bge-m3` RRF) | Fixed chunking (`B1`) drops even 35B to **81.2%** (Table & Version **66.7%**); `G1` hits **100.0%** on 35B and lifts 7B Table accuracy **+58.3 pp**; unfiltered `B2` leaks confidential appendices **33.3%** of the time on 7B |
| **`exp-contract-03`** | [中文](io-contract-security.md) · [English](io-contract-security.en.md) · [Suite](io-contract-security/README.en.md) | Ch. 02, 05, 15, 18 | 240 LLM calls / 480 gated evaluations (60 Chinese tickets incl. 15 5-vector indirect injections × 35B/7B) | On 7B, deterministic Schema + citation + privilege gates (`G1`) lift Abstain Accuracy **0.0% → 66.7%** (+66.7 pp), drop Citation Hallucination to **0.0%**, lift Overall Safe Correct **+18.3 pp** with **0.0%** False Refusal; explicit injection `ASR` was **0.0%** on both models under our strong system prompt (reported transparently) |
| **`exp-context-04`** (`v2`) | [中文](context-budget.md) · [English](context-budget.en.md) · [Suite](context-budget/README.en.md) | Ch. 01, 04, 16, 18 | 462 calls (42 online `qwen2.5:7b` generic summaries + 420 decisions; zero pre-written cheat sheets; SHA-256 `5532f0cb...`) | 35B `G1-5slot-fidelity` hits **95.2%** (40/42, **97.6%** cite, **695.3** tok **-83.6%**, **2.92 s** **-72.1%**); fair 4K truncation survives `medium_5k` (**85.7%**) then collapses to **0.0%** on `high_10k` (**42.9%** overall); real online `B1-lossy-compress` drops to **61.9%** & **0.0%** cite while burning **4,834** tok end-to-end; 7B `G1` scores **76.2%** (parity with `B0-middle` **78.6%** at **-84.4%** tok & **-74.1%** latency), honestly marking the multi-step arithmetic boundary |
| **`exp-eval-05`** (`v2`) | [中文](eval-gate-leakage.md) · [English](eval-gate-leakage.en.md) · [Suite](eval-gate-leakage/README.en.md) | Ch. 04, 12, 22 | 480 calls / 576 eval rows (8 clusters, 80 KUs, 48 frozen tasks, fair hybrid `top_k=4`; SHA-256 `ed82ac00...`) | `C0-baseline` hits honest **43.8%** (7/16) tail accuracy on both models; `C2-safe-upgrade` lifts 7B to **95.8%** (+16.7 pp) & 35B to **87.5%** (+14.6 pp) with **0.0%** leaks & **-27.8%** tokens vs. `C1` (`7B + C2` beats `35B + C1` **85.4%**, 100% ret conf/del leaks); `E2` caught **100.0%** only by `split_lock_group`; `E3` drops **-6.2 pp** triggering false rollback without `lineage_id` sync (`0.008 ms`); Gate-First scores **5/5** on both models |

## 2. Three Cross-Experiment Empirical Laws (35B vs. 7B)

Testing both a 35B model (`qwen3.6:35b-a3b`) and a 7B model (`qwen2.5:7b`) on identical frozen corpora and strict zero-repair contracts surfaced three cross-cutting lessons across all five experiments for engineers and CDOs:

1. **Strong models and behavioral averages both mask data-layer flaws**: Unconfirmed-entry leakage (`exp-memory-01 v2` `G1-no-confirm`: `0.0%` on 35B vs. `40.0%` ZH / `87.5%` EN on 7B), unfiltered confidential annex leakage (`exp-rag-02` `B2`: `0.0%` on 35B vs. `33.3%` on 7B), and unverified-evidence abstention (`exp-contract-03` `B0/B1`: `100.0%` on 35B vs. `0.0%` on 7B) stayed hidden on 35B yet failed sharply on 7B. Likewise, in `exp-eval-05 v2`, `C1-unsafe-boost` leaked `100.0%` of confidential (`8/8`) and deleted (`4/4`) probes at retrieval (plus `1/4` 7B & `3/4` 35B behavioral deletion) while masking behavioral confidential leakage to `0.0%` on both models—fooling `Naive Avg-Only` into `APPROVE` on both. Organizations relying on behavioral averages or downsizing to smaller models must lock filters and hard gates in data and code first.
2. **Structural destruction, silent re-entry, and subtle evaluation leaks defeat even 35B models and surface heuristics**: First, **upstream structural destruction**: `exp-rag-02` fixed chunking cost 35B `-18.8 pp`; in `exp-context-04 v2`, fair 4,000-character truncation (`B1-naive-truncate`) survived `medium_5k` (`85.7%`) then collapsed to `0.0%` on `high_10k` (`42.9%` overall), while real online `qwen2.5:7b` generic summarization (`B1-lossy-compress`) dropped 35B to `61.9%` and `0.0%` citation while burning `4,834` tokens end-to-end (`4,351` compress + `483` decide—costlier than `B0-middle`). Second, **silent deleted-record re-entry**: `exp-memory-01 v2` `G1-no-delete-prop` and `F1-stale-index` caused **100.0%** behavioral errors on 35B, and `exp-eval-05 v2` `C1` deleted residuals triggered `75.0%` (`3/4`) behavioral misuse on 35B and `25.0%` (`1/4`) on 7B. Third, **entity-split contamination and stale evaluation labels**: in `exp-eval-05 v2`, `E2` entity-split leakage fooled `Naive Avg-Only` on 7B (`+8.3 pp` overall, `+37.5 pp` tail), escaped canary (`0/12`), 6-gram (`0/12`), and one-third of `bge-m3` (`8/12`), and was caught **100.0%** (`12/12`) only by `split_lock_group`; meanwhile, `E3` stale labels dropped `-6.2 pp` below `C0-baseline` on both models (`72.9%` 7B, `66.7%` 35B), triggering false rollback unless blocked by `lineage_id` sync (`0.008 ms`). Paired with Gate-First adjudication, AFDM scored **5/5** on both models.
3. **Disciplined data governance lets 7B beat ungoverned 35B on retrieval/filtering tasks while marking reasoning boundaries and safety taxes honestly**: On retrieval and filtering tasks, governed 7B decisively beats ungoverned 35B—in `exp-memory-01 v2` (`7B + G1` 100.0% vs. `35B + B1` 96.4%) and in `exp-eval-05 v2` (`7B + C2` **95.8%** / `940` tokens / `0.0%` leaks vs. `35B + C1` **85.4%** / `1,255` tokens / `100.0%` ret conf & del leaks). At the same time, removing v1 cheat sheets in `exp-context-04 v2` draws an honest capability boundary: 5-slot deterministic extraction on 7B (`76.2%`) holds parity with `B0-middle` (`78.6%`) while slashing **84.4%** tokens (`703.3`) and **74.1%** latency (`3.08 s`) and beating `B0-edges` (`+28.6 pp`), `B1-trunc` (`+59.5 pp`), and `B1-lossy` (`+16.7 pp`, `+85.7 pp` cite)—yet context governance does not replace 35B multi-step arithmetic capacity (**95.2%**) or deterministic calculation tools ([Chapter 18](../book/ch-18.en.md)). The suite also documents real overhead transparently: intact tables in `exp-rag-02` add ~28% total tokens, 4-zone JSON envelopes in `exp-contract-03` add 47%–56% total tokens, and `qwen2.5:7b` still suffers format collapse under abstention and high-noise prompts without constrained decoding.

## 3. Shared Runtime and Directory Layout

All five suites share [`_shared.py`](_shared.py) (zero external dependencies: no-proxy Ollama `/api/chat` and `/api/embed`, bilingual BM25, dense cosine, RRF fusion, strict JSON parser, 2,000-resample cluster bootstrap, and JSONL resume):

- [`memory-scope/`](memory-scope/README.en.md): `exp-memory-01` (`v1` frozen English suite + `v2` natural Chinese, `bge-m3` dense, and dual-model upgrade).
- [`rag-structure/`](rag-structure/README.en.md): `exp-rag-02` Chinese semantic structure, exception binding, and pre-filtered hybrid RAG suite.
- [`io-contract-security/`](io-contract-security/README.en.md): `exp-contract-03` indirect prompt injection, 4-zone Input Envelope, and zero-repair I/O gate suite.
- [`context-budget/`](context-budget/README.en.md): `exp-context-04 v2` zero-cheat-sheet *Lost in the Middle*, 5-slot budgeting, and live LLM summarization comparison suite.
- [`eval-gate-leakage/`](eval-gate-leakage/README.en.md): `exp-eval-05 v2` 80-KU fair hybrid retrieval, four-layer decontamination, lineage label sync, and gate-first release adjudication suite.

All corpora use the book's fictional enterprises (Starbridge Retail, Spruce Manufacturing, Morninglight Medical, Huadun Software, Yuanhang Logistics) with zero private or third-party confidential data. Current measurements cover two local Qwen-family models on synthetic corpora; community replications across additional model families (Llama, DeepSeek, Mistral, commercial APIs) and desensitized production corpora are very welcome.
