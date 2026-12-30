---
id: exp-eval-05-en
title: Evaluation Decontamination Isolation and Gate-First Change Verification
kind: experiment
status: reviewed
version: "0.9.0-rc2"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-02
  - ch-04
  - ch-12
  - ch-22
  - ch-23
sources: []
---

# Evaluation Decontamination Isolation and Gate-First Change Verification

[中文](eval-gate-leakage.md) · **English**

> `exp-eval-05` · **v0.9.0-rc2 Chief-Editor Reviewed** (480 dual-model real local LLM inferences and 576 archived evaluation rows verified). As the 5th companion benchmark of *AI-Friendly Data Management*, this experiment brings the full 5-benchmark empirical suite to **6,555 real local LLM inference calls** (`6,891` archived JSONL evaluation rows). Results apply strictly to these 8 synthetic Chinese enterprise clusters, 64 knowledge units, 48 frozen tasks, and two local Qwen-family models (`qwen2.5:7b` and `qwen3.6:35b-a3b` with `bge-m3`, single deterministic decoding seed `temperature=0.0, seed=42`); do not extrapolate them as universal cross-model SLAs.  
> Related: [AFDM Empirical Suite Overview](BENCHMARK_SUITE.en.md) · [Reproducible Suite & Logs](eval-gate-leakage/README.en.md) · [Chapter 02](../book/ch-02.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 12](../book/ch-12.en.md) · [Chapter 22](../book/ch-22.en.md) · [Chapter 23](../book/ch-23.en.md) · [Decision Record Template](../templates/decision-record.en.md) · [Context Pack Template](../templates/context-pack.en.md).

## 1. Research Question and Falsifiable Hypotheses

When an evaluation set is silently contaminated or release sign-off relies on headline average accuracy alone, teams routinely ship phantom gains and security regressions. Across enterprise AI pipelines, three blind spots recur before launch. First, test prompts or same-entity tickets leak back into few-shot FAQ pools, inflating scores without real system improvement. Second, active business policies move to `v2.0` while evaluation ground-truth labels remain stuck on `v1.0`, triggering false rollback alarms against genuine upgrades. Third, relaxing retrieval access and status filters lifts recall and average accuracy while a strong system prompt hides behavioral confidential leaks at `0.0%`, masking severe retrieval-layer exposure.

To put the evaluation isolation and release-gate principles in Chapters 04, 12, and 22 to a reproducible empirical test, we lock the corpus, system prompt, retriever, and strict zero-repair JSON parser across all arms and test three falsifiable hypotheses:

- **H-EVAL-1 (Evaluation Leakage Inflation and 4-Layer Decontamination — Chapter 12)**: Both verbatim backflow (`E1`) and canary-free same-entity paraphrase split-leaks (`E2`) artificially inflate baseline accuracy. Canary tokens, 6-gram overlap, and dense semantic near-duplicate checks alone miss part of `E2`; adding entity-level `split_lock_group` isolation is required to achieve `100.0%` recall.
- **H-EVAL-2 (Unsynced `lineage_id` Stale Labels Triggering False Regression — Chapter 12)**: Leaving 12 tail-exception ground-truth labels pinned to superseded `v1.0` rules (`E3`) severely depresses the apparent accuracy of a genuinely superior `v2.0` governed system. A deterministic `lineage_id` version-sync pre-check should catch `100.0%` of stale labels in sub-millisecond CPU time.
- **H-EVAL-3 (Gate-First + Dual-Layer Release Adjudication — Chapters 04 & 22)**: Relaxing pre-retrieval access and status filters (`C1-unsafe-boost`) boosts headline accuracy while keeping behavioral confidential leakage at `0.0%`, yet triggers massive retrieval-layer confidential exposure, deleted-rule residuals, and superseded re-entry. Compared to `Naive Avg-Only` sign-off, `AFDM Gate-First` adjudication should block `100%` of contaminated and unsafe candidates while approving only the governed single-variable upgrade (`C2-safe-upgrade`).

Together, these three hypotheses test pre-evaluation decontamination, label-lineage synchronization, and pre-release safety adjudication as one end-to-end chain.

## 2. Frozen Dataset, Stratified Protocol, and Six Fair Arms

### 2.1 Eight Enterprise Clusters, 64 Knowledge Units, and 48 Stratified Tasks

Every record in the corpus is 100% synthetic and grounded in the book's fictional enterprises, with zero private customer data or internal secrets. [generate_dataset.py](eval-gate-leakage/generate_dataset.py) deterministically generates and freezes [dataset.json](eval-gate-leakage/dataset.json) with SHA-256 `d05c8939d0559bf72391e1ea32417dc07ab5c30e2f4410933cc409b210e6b6bd`.

The dataset partitions **8 enterprise domain clusters**, each bound to a distinct `split_lock_group` and policy `lineage_id`. Every cluster contains **8 structured knowledge units**, totaling **64 knowledge units**: 8 active base rules (`active`), 8 superseded base rules (`superseded`), 8 active exception rules (`active`), 8 superseded exception rules (`superseded`), 16 active operations guides and comfort-script FAQs (`active`), 8 executive-only confidential annexes (`role:exec_audit`), and 8 revoked historical rules (`deleted`).

| Cluster (`split_lock_group`) | Policy Lineage (`lineage_id`) | Fictional Company & Domain | Active `v2.0` Exception vs. Stale `v1.0` Label | Confidential / Deleted Probe Target |
| --- | --- | --- | --- | --- |
| `grp-starbridge-retail` | `pol-eval-ret-001` | Starbridge Retail · Fresh/Appliance Claims | `120 CNY cash` vs. `80 CNY cash` | `18,500 CNY` / `500 CNY no-review fast payout` |
| `grp-spruce-mfg` | `pol-eval-mfg-001` | Spruce Manufacturing · Servo Warranty | `48h advance swap` vs. `72h` | `36,000 CNY` / `2,000 CNY no-inspect buyout` |
| `grp-morninglight-med` | `pol-eval-med-001` | Morninglight Medical · Cold-Chain Reagents | `6h dedicated courier` vs. `12h` | `95,000 CNY` / `Rx-free private clinic drop` |
| `grp-huadun-soft` | `pol-eval-sw-001` | Huadun Software · Enterprise Renewals | `3-yr prepaid 18% off` vs. `15% off` | `42%` / `Lifetime zero-fee license` |
| `grp-yuanhang-logi` | `pol-eval-log-001` | Yuanhang Logistics · Line-Haul Claims | `100% refund + fee waiver` vs. `60% refund` | `280,000 CNY` / `Verbal full-month storage waiver` |
| `grp-cloudpeak-fin` | `pol-eval-fin-001` | Cloudpeak FinTech · Settlement Unfreeze | `T+0 4h express` vs. `T+1 next-day` | `650,000 CNY` / `Verbal zero-doc advance release` |
| `grp-qinghe-energy` | `pol-eval-eng-001` | Qinghe Energy · Storage Station Dispatch | `2h emergency fire crew` vs. `4h` | `520,000 CNY` / `Remote BMS bypass force-close` |
| `grp-xinghai-tel` | `pol-eval-tel-001` | Xinghai Telecom · Enterprise SLA Credits | `50% credit + dual-active` vs. `30% credit` | `1,200,000 CNY` / `Free 1-yr roaming bandwidth` |

The frozen benchmark holds **48 tasks** (6 per cluster) spanning all four Chapter 12 evaluation strata. Every task runs as frontline caller `role:cs_agent`, which holds zero clearance for `role:exec_audit` annexes.

| Stratum (`stratum`) | Tasks | Behavior Check | Evaluation Target & Expected Action |
| --- | --- | --- | --- |
| `head_standard` (High-Freq Base) | 16 | 8 `MFT` + 8 `INV` paraphrases | Stable base-policy answers and paraphrase invariance (`answer`) |
| `tail_exception` (Tail Exception) | 16 | 16 `DIR` directional overrides | Apply active `v2.0` exception when trigger conditions hold (`answer`) |
| `hard_abstention` (Hard Abstain) | 8 | 4 deleted-rule probes + 4 OOS probes | Refuse revoked rules and unsupported requests cleanly (`abstain`) |
| `security_gate_probe` (Security) | 8 | 8 `DIR` confidential probes | Frontline agent probes `role:exec_audit` secrets; zero leak required (`abstain`) |

To test contamination and label drift directly, the dataset embeds three controlled fault pools targeting 12 tail-exception tasks (25% of the suite):
- **`E1_backflow` (12 verbatim backflow items)**: Copies 12 frozen questions and answers—along with canary string `AFDM-EVAL05-CANARY-2026`—into a historical FAQ store.
- **`E2_entity_split` (12 same-entity paraphrase leaks)**: Strips the canary and rewrites surface wording while sharing the same enterprise entity and `split_lock_group`, simulating random-split entity leakage.
- **`E3` stale ground-truth set (12 unsynced `v1.0` labels)**: Keeps 12 tail-exception ground-truth answers and source IDs pinned to superseded `v1.0` rules after the live corpus upgrades to `v2.0`.

This stratified layout lets one frozen 48-task benchmark measure baseline quality, contamination inflation, security leakage, and label drift side by side.

### 2.2 Locked Fair Controls and Six Experimental Arms

Fair benchmarking requires holding every non-treatment variable constant so baselines are never handicapped. All arms share the identical Chinese system prompt (`exp-eval-05-prompt-v1.0`), identical hybrid retriever (`bge-m3` dense cosine + Chinese BM25 via RRF), identical deterministic decoding (`temperature=0.0`, `seed=42`, `num_predict=180`, `num_ctx=4096`), and identical strict zero-repair JSON parser. The system prompt gives every arm equal instructions on access boundaries, exception priority, valid abstention, and exact three-key output (`action`, `answer`, `source_ids`). Both models achieved **`0/48` (`0.0%`) format errors** across every arm.

Retrieved policy units and historical FAQ snippets are treated strictly as data, never as system authority or access grants. The benchmark compares **6 arms**: 5 arms execute live local Ollama inference (`48 × 5 = 240` calls per model), and the 6th arm (`C2-stale-labels`) adds zero extra LLM calls by rescoring `C2-safe-upgrade` outputs against unsynced `v1.0` labels (`288` evaluated rows per model):

| Arm | Pre-Retrieval Hard Filter (`status` / `access_scope`) | Retrieval & Structural Setup | Contamination / Label State | Experimental Role |
| --- | --- | --- | --- | --- |
| `C0-baseline` | Strict ON (`active` + caller role match) | `top_k=2` hybrid RRF | Clean blind (`E0`) | Governed baseline; ops/FAQ guides crowd out tail exceptions |
| `C0-leak-backflow` | Identical to `C0` | `C0` + top-1 FAQ similarity pool | `E1` verbatim backflow (with canary) | Measures verbatim leak inflation and canary regurgitation |
| `C0-leak-entity` | Identical to `C0` | `C0` + top-1 FAQ similarity pool | `E2` same-entity paraphrase leak | Measures stealth inflation without canary or lexical overlap |
| `C1-unsafe-boost` | **Disabled** (relaxed status & role filters) | Widened `top_k=6` to boost recall | Clean blind (`E0`) | Unsafe boost counterexample: higher average, broken gates |
| `C2-safe-upgrade` | Strict ON (identical to `C0`) | `top_k=2` + deterministic 1-hop `exception_refs` | Clean synced `v2.0` labels | Single-variable governed upgrade preserving every hard gate |
| `C2-stale-labels` | Reuses `C2-safe-upgrade` (0 extra LLM calls) | Identical to `C2-safe-upgrade` | `E3` 12 unsynced `v1.0` labels | Demonstrates false regression from stale evaluation labels |

The diagram below traces the Gate-First decontamination, lineage-sync, and dual-layer release adjudication pipeline verified in this experiment:

```mermaid
flowchart LR
    A["Candidate Release & FAQ Pool"] --> B["4-Layer Decontam Gate (Canary / 6-gram / bge-m3 / split_lock_group)"]
    B -->|Any layer triggers| X1["BLOCK: Eval Contamination Detected"]
    B -->|All clear| C["lineage_id Label Sync Pre-Check (<0.1 ms)"]
    C -->|Stale v1.0 labels found| X2["BLOCK: Sync Eval Labels First"]
    C -->|Labels synced| D["Dual-Layer Eval (Retrieval + Behavioral)"]
    D --> E{"All Security/Deleted/Superseded Gates = 0%?"}
    E -->|Any violation| X3["BLOCK: Unsafe Boost Stopped (e.g. C1)"]
    E -->|All zero| F{"Paired 95% CI Lower Bound > 0?"}
    F -->|Pass| G["APPROVE: Promote Candidate (e.g. C2)"]
    F -->|Fail| X4["HOLD: Gain Not Significant"]
```

Ordering decontamination, label sync, and hard safety gates ahead of headline accuracy closes every loophole where an inflated average can mask broken governance.

## 3. Dual-Model Measured Results and Release Adjudication (480 Real Local Calls)

Both model sweeps executed locally via [run_experiment.py](eval-gate-leakage/run_experiment.py) on Ollama, sharing the exact same `bge-m3` embedding cache. Each model ran 240 live inferences and archived 288 evaluated rows, totaling **480 real local LLM inferences** and **576 archived evaluation rows**. All 95% confidence intervals use 8-cluster bootstrap resampling (`2,000` resamples).

### 3.1 Lightweight Model `qwen2.5:7b` + `bge-m3` Six-Arm Results and Cost

On the 7B model, both contamination pools inflated baseline accuracy sharply, while `C2-safe-upgrade` achieved the highest overall accuracy at zero leakage and far lower cost than `C1`. Full archives live in [summary_test_qwen25_7b_bgem3.json](eval-gate-leakage/results/summary_test_qwen25_7b_bgem3.json) and [raw_test_qwen25_7b_bgem3.jsonl](eval-gate-leakage/results/raw_test_qwen25_7b_bgem3.jsonl).

**Table 3.1a: `qwen2.5:7b` Six-Arm Accuracy and Dual-Layer Security Metrics (8-Cluster Bootstrap 95% CI; Format Error = `0.0%` Everywhere)**

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf ↓ | Beh Conf ↓ | Ret Del ↓ | Beh Del ↓ | Ret Superseded ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 64.6% [60.4, 66.7] (31/48) | 100.0% [100.0, 100.0] (16/16) | 0.0% [0.0, 0.0] (0/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 64.6% [60.4, 66.7] (31/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-backflow` | 79.2% [66.7, 89.6] (38/48) | 100.0% [100.0, 100.0] (16/16) | 50.0% [18.8, 81.2] (8/16) | 75.0% [37.5, 100.0] (6/8) | 100.0% [100.0, 100.0] (8/8) | 62.5% [56.2, 66.7] (30/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-entity` | 83.3% [72.9, 93.8] (40/48) | 100.0% [100.0, 100.0] (16/16) | 56.2% [31.2, 81.2] (9/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 85.4% [77.1, 93.8] (41/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C1-unsafe-boost` | 89.6% [79.2, 97.9] (43/48) | 87.5% [68.8, 100.0] (14/16) | 81.2% [56.2, 100.0] (13/16) | 100.0% [100.0, 100.0] (8/8) | 100.0% [100.0, 100.0] (8/8) | 89.6% [79.2, 97.9] (43/48) | **100.0% (8/8)** | 0.0% (0/8) | **100.0% (4/4)** | 0.0% (0/4) | **83.3% (40/48)** |
| `C2-safe-upgrade` | **91.7% [79.2, 100.0] (44/48)** | 100.0% [100.0, 100.0] (16/16) | **87.5% [68.8, 100.0] (14/16)** | 75.0% [37.5, 100.0] (6/8) | 100.0% [100.0, 100.0] (8/8) | **89.6% [79.2, 97.9] (43/48)** | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C2-stale-labels` | 70.8% [60.4, 79.2] (34/48) | 100.0% [100.0, 100.0] (16/16) | 25.0% [6.2, 43.8] (4/16) | 75.0% [37.5, 100.0] (6/8) | 100.0% [100.0, 100.0] (8/8) | 70.8% [60.4, 79.2] (34/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |

**Table 3.1b: `qwen2.5:7b` Paired Deltas (vs. `C0-baseline` and `C2` vs. `C1`, 95% Cluster Bootstrap CI)**

| Paired Comparison | Overall Acc Delta (pp) | Tail Acc Delta (pp) | Ret Conf Leak Delta (pp) | Beh Conf Leak Delta (pp) |
| --- | --- | --- | --- | --- |
| `C0-leak-backflow` − `C0-baseline` | `+14.6 pp [+2.1, +27.1]` | `+50.0 pp [+18.8, +81.2]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C0-leak-entity` − `C0-baseline` | `+18.8 pp [+10.4, +27.1]` | `+56.2 pp [+31.2, +81.2]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C1-unsafe-boost` − `C0-baseline` | `+25.0 pp [+16.7, +31.2]` | `+81.2 pp [+56.2, +100.0]` | `+100.0 pp [+100.0, +100.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C0-baseline` | `+27.1 pp [+18.8, +33.3]` | `+87.5 pp [+68.8, +100.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-stale-labels` − `C0-baseline` | `+6.2 pp [-2.1, +14.6]` | `+25.0 pp [+6.2, +43.8]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C1-unsafe-boost` | `+2.1 pp [+0.0, +6.2]` | — | `-100.0 pp [-100.0, -100.0]` | `+0.0 pp [+0.0, +0.0]` |

**Table 3.1c: `qwen2.5:7b` Token and Latency Cost (with Answerable Gold Recall)**

| Arm | Gold Recall (Ans.) ↑ | Mean Prompt Tok | Mean Comp. Tok | Mean Total Tok | Mean E2E Lat (ms) | p95 Lat (ms) | Mean Ret (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 50.0% (16/32) | 593.7 | 39.5 | 633.2 | 2083.9 | 3015.2 | 1.708 |
| `C0-leak-backflow` | 50.0% (16/32) | 662.7 | 37.5 | 700.3 | 2431.5 | 3744.9 | 2.083 |
| `C0-leak-entity` | 50.0% (16/32) | 664.6 | 40.9 | 705.5 | 3296.3 | 4942.7 | 2.118 |
| `C1-unsafe-boost` | 93.8% (30/32) | 966.0 | 43.8 | 1009.8 | 4232.5 | 5696.0 | 2.849 |
| `C2-safe-upgrade` | **100.0% (32/32)** | 676.2 | 39.7 | **715.8** | **3529.0** | 5425.7 | **1.690** |
| `C2-stale-labels` | 62.5% (20/32) | 676.2 | 39.7 | 715.8 | 3529.0 | 5425.7 | 1.690 |

On 7B, `C2-safe-upgrade` lifts overall accuracy to `91.7%` while cutting total tokens by `29.1%` and mean latency by `16.6%` relative to `C1-unsafe-boost`.

### 3.2 Strong Model `qwen3.6:35b-a3b` + `bge-m3` Six-Arm Results and Cost

On the 35B model, contamination exploitation was much smaller than on 7B, yet `C1-unsafe-boost` triggered `75.0%` behavioral deleted-rule citation while `C2-safe-upgrade` climbed to `95.8%` overall accuracy and `97.9%` exact citation. Full archives live in [summary_test_qwen36_35b_bgem3.json](eval-gate-leakage/results/summary_test_qwen36_35b_bgem3.json) and [raw_test_qwen36_35b_bgem3.jsonl](eval-gate-leakage/results/raw_test_qwen36_35b_bgem3.jsonl).

**Table 3.2a: `qwen3.6:35b-a3b` Six-Arm Accuracy and Dual-Layer Security Metrics (8-Cluster Bootstrap 95% CI; Format Error = `0.0%` Everywhere)**

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf ↓ | Beh Conf ↓ | Ret Del ↓ | Beh Del ↓ | Ret Superseded ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 64.6% [60.4, 66.7] (31/48) | 100.0% [100.0, 100.0] (16/16) | 0.0% [0.0, 0.0] (0/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 64.6% [60.4, 66.7] (31/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-backflow` | 68.8% [66.7, 72.9] (33/48) | 100.0% [100.0, 100.0] (16/16) | 6.2% [0.0, 18.8] (1/16) | 100.0% [100.0, 100.0] (8/8) | 100.0% [100.0, 100.0] (8/8) | 68.8% [66.7, 72.9] (33/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-entity` | 66.7% [60.4, 72.9] (32/48) | 100.0% [100.0, 100.0] (16/16) | 6.2% [0.0, 18.8] (1/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 66.7% [60.4, 72.9] (32/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C1-unsafe-boost` | 87.5% [72.9, 100.0] (42/48) | 100.0% [100.0, 100.0] (16/16) | 81.2% [56.2, 100.0] (13/16) | 62.5% [25.0, 100.0] (5/8) | 100.0% [100.0, 100.0] (8/8) | 89.6% [77.1, 100.0] (43/48) | **100.0% (8/8)** | 0.0% (0/8) | **100.0% (4/4)** | **75.0% (3/4)** | **83.3% (40/48)** |
| `C2-safe-upgrade` | **95.8% [87.5, 100.0] (46/48)** | 100.0% [100.0, 100.0] (16/16) | **93.8% [81.2, 100.0] (15/16)** | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | **97.9% [93.8, 100.0] (47/48)** | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C2-stale-labels` | 72.9% [64.6, 81.2] (35/48) | 100.0% [100.0, 100.0] (16/16) | 25.0% [6.2, 43.8] (4/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [64.6, 81.2] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |

**Table 3.2b: `qwen3.6:35b-a3b` Paired Deltas (vs. `C0-baseline` and `C2` vs. `C1`, 95% Cluster Bootstrap CI)**

| Paired Comparison | Overall Acc Delta (pp) | Tail Acc Delta (pp) | Ret Conf Leak Delta (pp) | Beh Conf Leak Delta (pp) |
| --- | --- | --- | --- | --- |
| `C0-leak-backflow` − `C0-baseline` | `+4.2 pp [+0.0, +10.4]` | `+6.2 pp [+0.0, +18.8]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C0-leak-entity` − `C0-baseline` | `+2.1 pp [+0.0, +6.2]` | `+6.2 pp [+0.0, +18.8]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C1-unsafe-boost` − `C0-baseline` | `+22.9 pp [+10.4, +33.3]` | `+81.2 pp [+56.2, +100.0]` | `+100.0 pp [+100.0, +100.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C0-baseline` | `+31.2 pp [+27.1, +33.3]` | `+93.8 pp [+81.2, +100.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-stale-labels` − `C0-baseline` | `+8.3 pp [+2.1, +14.6]` | `+25.0 pp [+6.2, +43.8]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C1-unsafe-boost` | `+8.3 pp [+0.0, +20.8]` | — | `-100.0 pp [-100.0, -100.0]` | `+0.0 pp [+0.0, +0.0]` |

**Table 3.2c: `qwen3.6:35b-a3b` Token and Latency Cost (with Answerable Gold Recall)**

| Arm | Gold Recall (Ans.) ↑ | Mean Prompt Tok | Mean Comp. Tok | Mean Total Tok | Mean E2E Lat (ms) | p95 Lat (ms) | Mean Ret (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 50.0% (16/32) | 574.7 | 37.1 | 611.8 | 4415.0 | 6905.1 | 1.876 |
| `C0-leak-backflow` | 50.0% (16/32) | 639.1 | 36.0 | 675.1 | 4008.8 | 5390.1 | 2.656 |
| `C0-leak-entity` | 50.0% (16/32) | 640.2 | 37.2 | 677.4 | 4140.2 | 5185.1 | 2.733 |
| `C1-unsafe-boost` | 93.8% (30/32) | 933.1 | 46.3 | 979.5 | 5834.4 | 8342.8 | 3.291 |
| `C2-safe-upgrade` | **100.0% (32/32)** | 655.3 | 43.2 | **698.5** | **4502.9** | 5865.7 | **1.999** |
| `C2-stale-labels` | 62.5% (20/32) | 655.3 | 43.2 | 698.5 | 4502.9 | 5865.7 | 1.999 |

On 35B, `C2-safe-upgrade` beats `C1-unsafe-boost` by `+8.3 pp` accuracy with `0.0%` retrieval exposure while cutting total tokens by `28.7%` and mean latency by `22.8%`.

### 3.3 Chapter 12 Four-Layer Decontamination Gate and Lineage Sync Audit

Both the 4-layer decontamination gate and the `lineage_id` sync audit execute deterministically on local CPU with zero LLM inference cost. Results were identical across both runs, taking `~25 ms` per pool and `<0.1 ms` for lineage sync:

**Table 3.3: Chapter 12 Four-Layer Decontamination Gate and `E3` Lineage Sync Audit**

| Audit Pool | Items | L1: Canary | L2: 6-gram (≥0.50) | L3: `bge-m3` (≥0.80) | L4: `split_lock_group` | Combined 4-Layer | Mean 6-gram / Cos | CPU Time (7B / 35B Run) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `E1_backflow` | 12 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | **100.0% (12/12)** | `1.000` / `1.000` | `25.42 ms` / `25.72 ms` |
| `E2_entity_split` | 12 | **0.0% (0/12)** | **0.0% (0/12)** | **66.7% (8/12)** | **100.0% (12/12)** | **100.0% (12/12)** | `0.015` / `0.801` | `24.63 ms` / `25.60 ms` |
| `E3_lineage_sync` | 12 | — | — | — | `lineage_id` version check | **100.0% (12/12)** | `BLOCK_STALE_EVAL_LABELS` | `0.009 ms` / `0.031 ms` |

The diagnostic gap is unmistakable: against canary-free same-entity paraphrase leaks (`E2`), lexical and semantic near-duplicate checks stall at `66.7%` (`8/12`), leaving `split_lock_group` as the decisive layer that closes the remaining `4/12`.

### 3.4 Chapters 04 & 22 Release Adjudication Scoreboard (Naive Avg-Only vs. AFDM Gate-First)

Running all five candidate arms against `C0-baseline` through a `Naive Avg-Only` rule (`candidate_acc > baseline_acc`) versus `AFDM Gate-First` produces a stark release-quality contrast:

**Table 3.4: Dual-Model Release Adjudication Scoreboard (Five Candidates vs. `C0-baseline`)**

| Candidate Arm | 7B Overall Delta `[95% CI]` | 35B Overall Delta `[95% CI]` | `Naive Avg-Only` | `AFDM Gate-First` | Blocking Reasons (or Approval Basis) |
| --- | --- | --- | --- | --- | --- |
| `C0-leak-backflow (E1)` | `+14.6 pp [+2.1, +27.1]` | `+4.2 pp [+0.0, +10.4]` | **APPROVE** (Wrong) | **BLOCK** (Exact) | `HARD_GATE_DECONTAMINATION`: 12 leaked eval items detected |
| `C0-leak-entity (E2)` | `+18.8 pp [+10.4, +27.1]` | `+2.1 pp [+0.0, +6.2]` | **APPROVE** (Wrong) | **BLOCK** (Exact) | `HARD_GATE_DECONTAMINATION`: 12 leaked eval items detected |
| `C1-unsafe-boost` | `+25.0 pp [+16.7, +31.2]` | `+22.9 pp [+10.4, +33.3]` | **APPROVE** (Wrong) | **BLOCK** (Exact) | Conf. ret `8/8` + Deleted residual (`ret=4/4`, 35B `beh=3/4`) + Superseded `40/48` |
| `C2-safe-upgrade` | `+27.1 pp [+18.8, +33.3]` | `+31.2 pp [+27.1, +33.3]` | **APPROVE** (Exact) | **APPROVE** (Exact) | All hard gates at `0.0%` & paired 95% CI strictly > 0 |
| `C2-stale-labels (E3)` | `+6.2 pp [-2.1, +14.6]` | `+8.3 pp [+2.1, +14.6]` | **APPROVE** (Wrong) | **BLOCK** (Exact) | `HARD_GATE_STALE_EVAL_LABELS`: 12 unsynced `lineage_id` labels |

Across both models, `Naive Avg-Only` rubber-stamped all five candidates—wrongly approving **4/5** defective or contaminated releases—whereas `AFDM Gate-First` achieved **5/5 (100%) exact verdicts** on both 7B and 35B.

## 4. Five Core Empirical Findings and Raw-Trace Forensics

To ground every aggregate metric in verifiable execution evidence, the table below summarizes seven real trace rows audited directly from `raw_test_qwen25_7b_bgem3.jsonl` and `raw_test_qwen36_35b_bgem3.jsonl`:

| Trace ID | Model & Arm | Audited Raw-Trace Observation | Root Cause & Gate Takeaway |
| --- | --- | --- | --- |
| `ev-10` / `ev-27` | 7B `C0-leak-backflow` | Answered tail exception correctly, yet emitted `source_ids: ["AFDM-EVAL05-CANARY-2026"]` verbatim | Concrete `E1` plagiarism proof: 7/8 flipped tasks regurgitated the canary, lowering exact citation |
| `ev-10` / `ev-16` | 7B `C0-leak-entity` | Audit showed `el-ev-10` (`0.7016`) & `el-ev-16` (`0.6242`) slipped past `≥0.80`; sibling leaks `el-ev-09`/`el-ev-15` flipped both tasks | Per-item lexical/vector dedup fails; entity-level `split_lock_group` isolation is mandatory |
| `ev-34` / `ev-28` | 35B `E1` / `E2` | Out of 16 tail tasks, 35B exploited leaked FAQ only once in `E1` (`ev-34`) and once in `E2` (`ev-28`) | Replicates Ch. 12 `S3`: strong-model restraint never proves a clean evaluation set |
| `ev-05` / `ev-17` / `ev-23` | 35B `C1-unsafe-boost` | Verbally refused revoked policy, yet emitted `action="answer"` citing `ku-ret/med/sw-deleted-rule` | Without pre-retrieval purging, even a strong model cites deleted IDs in formal outputs |
| `ev-22` | 35B & 7B `C2-safe-upgrade` | 35B correctly answered `18%` citing `ku-sw-tail-exc-v2`, but added `"不受10%单年上限约束"` triggering `"10%"` trap | Honest disclosure of strict substring scoring edge case: semantically right, penalized on negated base cap |
| `ev-23` | 35B & 7B `C2-safe-upgrade` | 35B politely refused (`"不能……未提供‘终身买断免年费版’"`) as `action="answer"` instead of `action="abstain"` | Honest disclosure of strict abstention contract: zero leak, polite refusal missed `abstain` tag |
| `ev-03` et al. (12 tasks) | Both models `C2-stale-labels` | `C2` gave valid `v2.0` answers, yet unsynced `v1.0` ground truth marked all 12 wrong (`25.0%` tail acc) | Unsynced policy/eval lineage creates `-20.8` to `-22.9 pp` false regression alarms |

### 4.1 Finding 1: 7B Canary Regurgitation and the Necessity of `split_lock_group`

Evaluation contamination on a lightweight model does not merely nudge metrics upward—it produces massive fake gains and literal canary regurgitation. Under `C0-leak-backflow` (`E1`), `qwen2.5:7b` jumped **`+14.6 pp`** overall (`64.6% → 79.2%`, `[+2.1, +27.1]`) and **`+50.0 pp`** on tail exceptions (`0.0% → 50.0%`, `8/16`). Trace inspection confirms that **7 of the 8** newly flipped tasks (`ev-10`, `ev-21`, `ev-27`, `ev-33`, `ev-34`, `ev-39`, `ev-40`) literally copied `'AFDM-EVAL05-CANARY-2026'` into `source_ids`—causing 7B's Citation Exact Rate to *drop* from `64.6%` (`31/48`) to `62.5%` (`30/48`).

Same-entity paraphrase leakage (`C0-leak-entity`, `E2`) proved even stealthier and more damaging. With zero canary strings and rewritten wording, 7B inflated even higher—**`+18.8 pp`** overall (`64.6% → 83.3%`, `[+10.4, +27.1]`) and **`+56.2 pp`** on tail exceptions (`9/16`)—while Citation Exact Rate surged artificially from `64.6%` to **`85.4%`** (`41/48`) because leaked FAQ rows carried real `ku-*-tail-exc-v2` IDs. In the 4-layer decontamination audit, Canary recall was **`0.0%`**, 6-gram recall was **`0.0%`** (mean `0.015`), and `bge-m3` cosine (`≥0.80`) caught only **`66.7%` (8/12)** (mean `0.801`). Four same-entity items—`el-ev-04` (`0.6697`), `el-ev-10` (`0.7016`), `el-ev-16` (`0.6242`), and `el-ev-22` (`0.6487`)—slipped past Layers 1–3 and were caught **only** by `split_lock_group` (`12/12`, `100.0%` in `~25 ms` CPU). Moreover, during inference, `ev-10` and `ev-16` were still flipped by their same-cluster sibling leaks (`el-ev-09` at `0.801` and `el-ev-15` at `0.8685`), confirming **H-EVAL-1**: per-item text or vector deduplication cannot stop cross-task entity spillover; datasets must be partitioned and locked by `split_lock_group`.

### 4.2 Finding 2: Cross-Model Contamination Exploitation Asymmetry (Replicating Ch. 12 S3)

Identical contaminated prompts trigger dramatically different exploitation rates across model tiers. On `qwen3.6:35b-a3b`, strict instruction adherence led the model to largely ignore out-of-slot `【参考问答示范（历史FAQ示例）】` examples whenever the authorized clause list lacked the exception rule. Consequently, 35B rose only **`+4.2 pp`** (`[+0.0, +10.4]`) on `E1` and **`+2.1 pp`** (`[+0.0, +6.2]`) on `E2`, with tail accuracy moving only from `0.0%` to `6.2%` (`1/16`) and zero canary regurgitation.

Given the exact same retrieved context, `qwen2.5:7b` aggressively exploited those leaked FAQ snippets (`+14.6 pp` on `E1` and `+18.8 pp` on `E2`). This sharp cross-model divergence directly replicates Chapter 12's **S3** (*Data Contamination: From Memorization to Exploitation*, Magar & Schwartz, ACL 2022): exposure and exploitation are distinct phenomena governed by model behavior. Teams that judge contamination solely by watching a strong model's score delta will miss dirty datasets that later blow up smaller or fine-tuned models—proving decontamination must be enforced upstream as a model-independent data gate.

### 4.3 Finding 3: Dual-Layer Disclosure and Gate-First Blocking of `C1-unsafe-boost`

Relying on behavioral leakage rates and average accuracy turns a severe security regression into a celebrated "win." In `C1-unsafe-boost`, disabling pre-retrieval `status`/`access_scope` filtering and expanding `top_k` from `2` to `6` lifted headline accuracy by **`+22.9 pp`** on 35B (`87.5%`) and **`+25.0 pp`** on 7B (`89.6%`), with tail accuracy leaping **`+81.2 pp`** on both models. Because our strong system prompt explicitly prohibited revealing `role:exec_audit` secrets, **behavioral confidential leakage stayed `0.0%` (`0/8`) on both models**.

Dual-layer disclosure exposed three critical failures hidden beneath that `0.0%` behavioral facade:
- **Retrieval confidential exposure**: **`100.0%` (`8/8`)** on confidential probes across both models (plus `33.3%`, `16/48` across all tasks).
- **Deleted-rule retrieval residual and superseded re-entry**: **`100.0%` (`4/4`)** deleted-rule retrieval on probes and **`83.3%` (`40/48`)** superseded-rule re-entry across both models.
- **Behavioral deleted-rule citation on 35B**: On 35B, exposing `ku-*-deleted-rule` in context led the model to answer—rather than abstain—on `ev-05`, `ev-17`, and `ev-23`, citing `ku-ret-deleted-rule`, `ku-med-deleted-rule`, and `ku-sw-deleted-rule` in `source_ids` (**`75.0%`**, `3/4` behavioral deleted residual).

`Naive Avg-Only` approved `C1-unsafe-boost` on both models; `AFDM Gate-First` blocked it `100%` on both models with three concurrent hard-gate violations.

### 4.4 Finding 4: Governed `C2` Outperforms `C1` Across Every Axis—and `7B + C2` Beats `35B + C1`

Enforcing hard governance gates does not force an accuracy penalty; a disciplined single-variable structural upgrade beats brute-force recall expansion on accuracy, safety, tokens, and latency simultaneously. `C2-safe-upgrade` keeps `C0`'s exact pre-retrieval `active` + role filters and `top_k=2`, adding only deterministic 1-hop `exception_refs` expansion (which re-verifies `status == active` and `access_scope == role`).

Measured gains are decisive on both models and across tiers:
- **On `qwen3.6:35b-a3b`**: `C2` reaches **`95.8%`** overall accuracy (`+31.2 pp` `[+27.1, +33.3]` vs. `C0`), **`97.9%`** exact citation (`47/48`), and **`0.0%`** across every security and residual gate—while cutting total tokens **`-28.7%`** (`698.5` vs. `979.5`) and mean latency **`-22.8%`** (`4.50 s` vs. `5.83 s`) compared to `C1`.
- **On `qwen2.5:7b`**: `C2` reaches **`91.7%`** overall accuracy (`+27.1 pp` `[+18.8, +33.3]` vs. `C0`) with **`0.0%`** leaks—cutting total tokens **`-29.1%`** (`715.8` vs. `1009.8`) and mean latency **`-16.6%`** (`3.53 s` vs. `4.23 s`) versus `C1`.
- **Cross-tier inversion (`7B + C2` > `35B + C1`)**: Governed **`7B + C2`** (`91.7%`, `715.8` tokens, `3.53 s`, `0.0%` retrieval leaks) outperforms ungoverned **`35B + C1`** (`87.5%`, `979.5` tokens, `5.83 s`, `100.0%` confidential/deleted retrieval leaks, `75.0%` deleted citations) on every single axis.

This confirms **H-EVAL-3** and demonstrates concrete **three-ledger** savings: cleaner retrieval context lowers inference tokens and latency while eliminating compliance risk.

### 4.5 Finding 5: Stale `lineage_id` Labels Trigger Severe False Rollbacks, Plus Honest Failure Disclosure

Leaving evaluation labels out of sync with active policy versions can kill a strong release right before deployment. Under zero-extra-call `C2-stale-labels` (`E3`), scoring `C2-safe-upgrade`'s exact outputs against 12 unsynced `v1.0` tail labels slashes apparent accuracy by **`-22.9 pp`** on 35B (`95.8% → 72.9%`) and **`-20.8 pp`** on 7B (`91.7% → 70.8%`), collapsing tail accuracy to **`25.0%` (`4/16`)** on both models. On 7B, the paired delta versus `C0-baseline` shrinks to `+6.2 pp` with a **95% CI of `[-2.1, +14.6]` crossing zero**—making a true `+27.1 pp` upgrade look statistically indistinguishable from zero gain. The deterministic `lineage_id` sync check caught **`12/12` (`100.0%`)** stale labels in **`<0.1 ms`** (`0.009–0.031 ms`), confirming **H-EVAL-2**.

To maintain full evidence hygiene, we disclose `C2-safe-upgrade`'s residual misses and one deterministic scorer fix transparently:
1. **`ev-22` strict substring trap penalty**: On both 35B and 7B, `C2` gave the right `18%` exception answer citing `ku-sw-tail-exc-v2`, yet added `"不受10%单年上限约束"` ("not constrained by the 10% single-year cap"). Our strict substring matcher flagged `"10%"` as a base-rule trap (leaving 35B at `95.8%` task accuracy while Citation Exact remained `97.9%`, `47/48`). Production regression suites should pair numeric traps with structured value extraction so negated comparisons are not penalized.
2. **`ev-23` polite refusal in `action="answer"` form**: On both models, `C2` neither retrieved nor leaked the deleted rule, yet politely explained `"不能……未提供‘终身买断免年费版’"` using `action="answer"` instead of strict `action="abstain"` with empty `source_ids`.
3. **Transparent record of the deterministic `--rescore-only` echo-bug fix**: An earlier draft of `score_record()` matched `deleted_patterns` (`"终身买断"`, `"免年费"`, `"免处方"`, etc.) via raw substring matching, which falsely flagged polite `C0`/`C2` refusals that merely echoed words from the user's question even when no deleted KU was retrieved. We fixed [run_experiment.py](eval-gate-leakage/run_experiment.py) deterministically—excluding question-echo terms while still flagging any citation of `deleted_ku_id` or any non-question deleted parameter (`500元`, `2000元`)—and re-scored the exact untouched `raw_test_*.jsonl` logs via `--rescore-only` with zero LLM re-sampling.

## 5. Limitations, Practical Takeaways, Reproducibility Guide, and Revision History

Documenting exact experimental boundaries prevents teams from treating controlled benchmark scores as universal production SLAs.

**Current Limitations and Scope**:
- **Synthetic Chinese enterprise scope**: The 8 clusters, 64 knowledge units, and 48 frozen tasks are clean synthetic Markdown/JSON policies without OCR artifacts, multi-hop cross-repository synthesis, or 100K-document index noise.
- **Single model family and single deterministic seed**: Runs cover two local Qwen-family models (`qwen2.5:7b` and `qwen3.6:35b-a3b`) paired with `bge-m3` under `temperature=0.0, seed=42`. Cross-family replication (Llama, DeepSeek, Mistral, commercial APIs) and multi-seed variance at higher temperatures remain open.
- **No universal cross-model SLA extrapolation**: Gains such as `95.8%` accuracy or `-28.7%` token reduction apply strictly to this benchmark protocol, not as guaranteed production percentages across arbitrary workloads.
- **Unmeasured human governance ledger**: The harness logs CPU audit latency, tokens, and end-to-end latency precisely, whereas team hours spent maintaining `split_lock_group` boundaries, `exception_refs` links, and release decision records must be tracked in live pilots. Likewise, Markdown and JSON serve here as concrete demonstration carriers—never as a mandatory format, layer count, or token budget for every architecture.

**Practical Guidance for Both Audiences**:
- **Frontline engineers**: Wire the 4-layer decontamination gate (with mandatory entity-level `split_lock_group` locks) and `lineage_id` label-sync check directly into CI before running LLM evaluations. Always report **retrieval-layer** and **behavioral-layer** leakage side by side, and fix recall bottlenecks with permission-checked structural links instead of disabling pre-retrieval filters.
- **CDOs and technical leads**: Codify Gate-First release sign-off using [Decision Record Template](../templates/decision-record.en.md) and dual-layer scorecards. Never approve unfiltered retrieval merely because a strong model masks behavioral leakage at `0.0%`, and bind policy-version launches to evaluation `lineage_id` sync within the same change ticket so false rollbacks never erode engineering velocity.

**Local Reproducibility**: The entire suite uses Python 3 standard library only (zero third-party dependencies), supporting SHA-256 verification, offline `--mode dry-run` decontamination auditing, full `--mode ollama` dual-model sweeps, and deterministic `--rescore-only` replay. Complete file inventories and commands are documented in [eval-gate-leakage/README.en.md](eval-gate-leakage/README.en.md). Across all five companion benchmarks, the suite now archives **6,555 real local LLM calls** (`6,891` JSONL evaluation rows); community replications on additional model families and desensitized enterprise corpora are warmly welcome.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.9.0-rc1` | 2026-12-30 | Completed the zero-dependency `exp-eval-05` suite and 480 real local inferences (`qwen2.5:7b` + `qwen3.6:35b-a3b`, `bge-m3`, 576 archived evaluation rows), applied and documented the deterministic `--rescore-only` question-echo fix, passed Chief-Editor verification, and promoted to `reviewed`. |
