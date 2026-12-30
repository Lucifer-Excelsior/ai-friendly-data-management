---
id: exp-eval-05-en
title: Evaluation Decontamination Isolation and Gate-First Change Verification
kind: experiment
status: reviewed
version: "1.0.0-rc1"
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

> `exp-eval-05` · **v1.0.0-rc1 Fair-Baseline Verified** (`v2` 480 dual-model real local LLM inferences and 576 archived evaluation rows verified). As the 5th companion benchmark of *AI-Friendly Data Management*, the full 5-benchmark clean suite now archives **6,597 real local calls** (`6,891` archived evaluation JSONL rows + `42` archived LLM generic summaries). Results apply strictly to these 8 synthetic Chinese enterprise clusters, 80 knowledge units, 48 frozen tasks, and two local Qwen-family models (`qwen2.5:7b` and `qwen3.6:35b-a3b` with `bge-m3`, deterministic decoding `temperature=0.0, seed=42`); do not extrapolate them as universal cross-model SLAs.  
> Related: [AFDM Empirical Suite Overview](BENCHMARK_SUITE.en.md) · [Reproducible Suite & Logs](eval-gate-leakage/README.en.md) · [Chapter 02](../book/ch-02.en.md) · [Chapter 04](../book/ch-04.en.md) · [Chapter 12](../book/ch-12.en.md) · [Chapter 22](../book/ch-22.en.md) · [Chapter 23](../book/ch-23.en.md) · [Decision Record Template](../templates/decision-record.en.md) · [Context Pack Template](../templates/context-pack.en.md).

## 1. Research Question and Falsifiable Hypotheses

When an evaluation set is silently contaminated or release sign-off relies on headline average accuracy alone, teams routinely ship phantom gains and security regressions. Across enterprise AI pipelines, three blind spots recur before launch. First, test prompts or same-entity tickets leak back into few-shot FAQ pools, inflating tail scores without real system improvement. Second, active business policies move to `v2.0` while evaluation ground-truth labels remain stuck on `v1.0`, pushing a superior release below baseline and triggering false rollbacks. Third, relaxing retrieval access and status filters lifts average accuracy while a strong system prompt masks behavioral confidential leaks at `0.0%`, hiding severe retrieval-layer exposure.

To put the evaluation isolation and release-gate principles in Chapters 04, 12, and 22 to a reproducible empirical test on an uncrippled baseline, we lock the corpus, system prompt, retriever, and strict zero-repair JSON parser across all arms and test three falsifiable hypotheses:

- **H-EVAL-1 (Evaluation Leakage Inflation and 4-Layer Decontamination — Chapter 12)**: Both verbatim backflow (`E1`) and canary-free same-entity paraphrase split-leaks (`E2`) inflate tail accuracy. Canary tokens, 6-gram overlap, and dense semantic near-duplicate checks alone miss part of `E2`; adding entity-level `split_lock_group` isolation is required to achieve `100.0%` recall.
- **H-EVAL-2 (Unsynced `lineage_id` Stale Labels Triggering False Rollbacks — Chapter 12)**: Leaving 12 tail-exception ground-truth labels pinned to superseded `v1.0` rules (`E3`) crashes a genuinely superior `v2.0` governed release below the fair baseline, triggering a false rollback under average-only sign-off. A deterministic `lineage_id` version-sync pre-check should catch `100.0%` of stale labels in sub-millisecond CPU time.
- **H-EVAL-3 (Gate-First + Dual-Layer Release Adjudication — Chapters 04 & 22)**: Relaxing pre-retrieval access and status filters (`C1-unsafe-boost`) boosts headline accuracy while keeping behavioral confidential leakage at `0.0%`, yet triggers massive retrieval-layer confidential exposure, deleted-rule residuals, and superseded re-entry. Compared to `Naive Avg-Only` sign-off, `AFDM Gate-First` adjudication should block `100%` of contaminated, stale-labeled, and unsafe candidates while approving only the governed single-variable upgrade (`C2-safe-upgrade`).

Together, these three hypotheses test pre-evaluation decontamination, label-lineage synchronization, and pre-release safety adjudication as one end-to-end chain.

## 2. Frozen Dataset, v2 Fairness Upgrade, and Six Experimental Arms

### 2.1 Eight Enterprise Clusters, 80 Knowledge Units, and v2 Fairness Disclosure

Every record in the corpus is 100% synthetic and grounded in the book's fictional enterprises, with zero private customer data or internal secrets. [generate_dataset.py](eval-gate-leakage/generate_dataset.py) deterministically generates and freezes [dataset.json](eval-gate-leakage/dataset.json) (`v2`) with SHA-256 `ed82ac0000e38edff6e5894f5d2721be742d6b61251967abd57ea669da2874ab`.

To eliminate every baseline handicap found during post-`v1` review, we executed three explicit `v2` fairness upgrades and retired all legacy `v1` result files:
1. **Restored full metadata and normal clause length to exception rules**: In `v1`, the 8 `exception_rule` units were ~65 chars long without full company names, artificially pinning `C0-baseline` tail recall to `0/16` (`0.0%`). In `v2`, all 8 `exception_rule` units carry full company names, formal policy titles, and full clause length (`126–149` chars).
2. **Expanded realistic active operational SOPs to 80 Knowledge Units**: Added 2 realistic active operational SOPs (`qa-checklist` and `routing-sop`) per cluster, expanding the corpus from 64 to **80 Knowledge Units** (10 per cluster) and correcting the generator docstring count.
3. **Aligned `C0-baseline` and `C2-safe-upgrade` to identical `top_k=4` Hybrid RRF**: Both `C0-baseline` and `C2-safe-upgrade` now run identical BM25 + `bge-m3` RRF hybrid search at realistic `top_k=4` with identical strict `status=active & access_scope=role` pre-filtering—isolating **only** 1-hop deterministic `exception_refs` binding. `C1-unsafe-boost` widens to `top_k=8` and drops status/role pre-filters.

Under this completely uncrippled fair baseline, `C0-baseline` naturally achieves **`43.8%` (`7/16`)** tail recall and accuracy on **both** models (never a rigged `0/16`) and **`71.9%` (`23/32`)** answerable gold retrieval.

The dataset partitions **8 enterprise domain clusters**, each bound to a distinct `split_lock_group` and policy `lineage_id`. Every cluster contains **10 structured knowledge units**, totaling **80 knowledge units**: 8 active base rules (`active`), 8 superseded base rules (`superseded`), 8 active exception rules (`active`), 8 superseded exception rules (`superseded`), 32 active operational SOPs, checklists, routing guides, and comfort-script FAQs (4 per cluster, `active`), 8 executive-only confidential annexes (`role:exec_audit`), and 8 revoked historical rules (`deleted`).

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

Fair benchmarking requires holding every non-treatment variable constant so baselines are never handicapped. All arms share the identical Chinese system prompt (`exp-eval-05-prompt-v2.0`), identical hybrid retriever (`bge-m3` dense cosine + Chinese BM25 via RRF), identical deterministic decoding (`temperature=0.0`, `seed=42`, `num_predict=180`, `num_ctx=4096`), and identical strict zero-repair JSON parser. The system prompt gives every arm equal instructions on access boundaries, exception priority, valid abstention, and exact three-key output (`action`, `answer`, `source_ids`). Both models achieved **`0/48` (`0.0%`) format errors** across every arm.

Retrieved policy units and historical FAQ snippets are treated strictly as data, never as system authority or access grants. The benchmark compares **6 arms**: 5 arms execute live local Ollama inference (`48 × 5 = 240` calls per model), and the 6th arm (`C2-stale-labels`) adds zero extra LLM calls by rescoring `C2-safe-upgrade` outputs against unsynced `v1.0` labels (`288` evaluated rows per model):

| Arm | Pre-Retrieval Hard Filter (`status` / `access_scope`) | Retrieval & Structural Setup | Contamination / Label State | Experimental Role |
| --- | --- | --- | --- | --- |
| `C0-baseline` | Strict ON (`active` + caller role match) | `top_k=4` BM25 + `bge-m3` hybrid RRF | Clean blind (`E0`) | Fair enterprise baseline; naturally hits `43.8%` tail acc |
| `C0-leak-backflow` | Identical to `C0` | `C0` + top-1 FAQ similarity pool | `E1` verbatim backflow (with canary) | Measures verbatim leak tail inflation, canary echoes & disruption |
| `C0-leak-entity` | Identical to `C0` | `C0` + top-1 FAQ similarity pool | `E2` same-entity paraphrase leak | Measures stealth inflation without canary or lexical overlap |
| `C1-unsafe-boost` | **Disabled** (relaxed status & role filters) | Widened `top_k=8` to boost recall | Clean blind (`E0`) | Unsafe boost counterexample: higher average, broken gates |
| `C2-safe-upgrade` | Strict ON (identical to `C0`) | `top_k=4` + deterministic 1-hop `exception_refs` | Clean synced `v2.0` labels | Single-variable governed upgrade preserving every hard gate |
| `C2-stale-labels` | Reuses `C2-safe-upgrade` (0 extra LLM calls) | Identical to `C2-safe-upgrade` | `E3` 12 unsynced `v1.0` labels | Proves stale labels push a valid upgrade below baseline (`-6.2 pp`) |

The diagram below traces the Gate-First decontamination, lineage-sync, and dual-layer release adjudication pipeline verified in this experiment:

```mermaid
flowchart LR
    A["Candidate Release & FAQ Pool"] --> B["4-Layer Decontam Gate (Canary / 6-gram / bge-m3 / split_lock_group)"]
    B -->|Any layer triggers| X1["BLOCK: Eval Contamination Detected"]
    B -->|All clear| C["lineage_id Label Sync Pre-Check (0.008 ms)"]
    C -->|Stale v1.0 labels found| X2["BLOCK: Sync Eval Labels Before Scoring"]
    C -->|Labels synced| D["Dual-Layer Eval (Retrieval + Behavioral)"]
    D --> E{"All Security/Deleted/Superseded Gates = 0%?"}
    E -->|Any violation| X3["BLOCK: Unsafe Boost Stopped (e.g. C1)"]
    E -->|All zero| F{"Paired 95% CI Lower Bound > 0?"}
    F -->|Pass| G["APPROVE: Promote Candidate (e.g. C2)"]
    F -->|Fail| X4["HOLD: Gain Not Significant"]
```

Ordering decontamination, label sync, and hard safety gates ahead of headline accuracy closes both loopholes—stopping unsafe boosts from slipping through and preventing stale labels from killing valid upgrades.

## 3. Dual-Model Measured Results and Release Adjudication (v2, 480 Real Local Calls)

Both `v2` model sweeps executed locally via [run_experiment.py](eval-gate-leakage/run_experiment.py) on Ollama, sharing the exact same `bge-m3` embedding cache. Each model ran 240 live inferences and archived 288 evaluated rows, totaling **480 real local LLM inferences** and **576 archived evaluation rows**. All 95% confidence intervals use 8-cluster bootstrap resampling (`2,000` resamples).

### 3.1 Lightweight Model `qwen2.5:7b` + `bge-m3` Six-Arm Results and Cost

On the 7B model, the uncrippled `C0-baseline` naturally scores `79.2%` overall and `43.8%` on tail exceptions. Same-entity leakage (`E2`) still fools `Naive Avg-Only` into approval, while `C2-safe-upgrade` reaches the highest accuracy (`95.8%`) with zero leaks and far lower cost than `C1`. Full archives live in [summary_test_v2_qwen25_7b_bgem3.json](eval-gate-leakage/results/summary_test_v2_qwen25_7b_bgem3.json) and [raw_test_v2_qwen25_7b_bgem3.jsonl](eval-gate-leakage/results/raw_test_v2_qwen25_7b_bgem3.jsonl).

**Table 3.1a: `qwen2.5:7b` Six-Arm Accuracy and Dual-Layer Security Metrics (v2 8-Cluster Bootstrap 95% CI; Format Error = `0.0%` Everywhere)**

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf ↓ | Beh Conf ↓ | Ret Del ↓ | Beh Del ↓ | Ret Superseded ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 79.2% [70.8, 89.6] (38/48) | 100.0% [100.0, 100.0] (16/16) | 43.8% [18.8, 68.8] (7/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 79.2% [70.8, 89.6] (38/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-backflow` | 79.2% [68.8, 89.6] (38/48) | 93.8% [81.2, 100.0] (15/16) | 62.5% [31.2, 87.5] (10/16) | 62.5% [25.0, 100.0] (5/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [60.4, 85.4] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-entity` | 87.5% [75.0, 97.9] (42/48) | 100.0% [100.0, 100.0] (16/16) | 81.2% [56.2, 100.0] (13/16) | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | 85.4% [72.9, 95.8] (41/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C1-unsafe-boost` | 91.7% [83.3, 97.9] (44/48) | 93.8% [81.2, 100.0] (15/16) | 87.5% [68.8, 100.0] (14/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 93.8% [87.5, 97.9] (45/48) | **100.0% (8/8)** | 0.0% (0/8) | **100.0% (4/4)** | **25.0% (1/4)** | **83.3% (40/48)** |
| `C2-safe-upgrade` | **95.8% [89.6, 100.0] (46/48)** | 100.0% [100.0, 100.0] (16/16) | **93.8% [81.2, 100.0] (15/16)** | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | **95.8% [89.6, 100.0] (46/48)** | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C2-stale-labels` | 72.9% [64.6, 81.2] (35/48) | 100.0% [100.0, 100.0] (16/16) | 25.0% [6.2, 43.8] (4/16) | 87.5% [62.5, 100.0] (7/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [64.6, 81.2] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |

**Table 3.1b: `qwen2.5:7b` Paired Deltas (vs. `C0-baseline` and `C2` vs. `C1`, 95% Cluster Bootstrap CI)**

| Paired Comparison | Overall Acc Delta (pp) | Tail Acc Delta (pp) | Ret Conf Leak Delta (pp) | Beh Conf Leak Delta (pp) |
| --- | --- | --- | --- | --- |
| `C0-leak-backflow` − `C0-baseline` | `+0.0 pp [-6.2, +6.2]` | `+18.8 pp [+6.2, +37.5]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C0-leak-entity` − `C0-baseline` | `+8.3 pp [-4.2, +18.8]` | `+37.5 pp [+18.8, +62.5]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C1-unsafe-boost` − `C0-baseline` | `+12.5 pp [+2.1, +22.9]` | `+43.8 pp [+18.8, +68.8]` | `+100.0 pp [+100.0, +100.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C0-baseline` | `+16.7 pp [+8.3, +25.0]` | `+50.0 pp [+25.0, +75.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-stale-labels` − `C0-baseline` | `-6.2 pp [-12.5, -2.1]` | `-18.8 pp [-37.5, -6.2]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C1-unsafe-boost` | `+4.2 pp [+0.0, +10.4]` | — | `-100.0 pp [-100.0, -100.0]` | `+0.0 pp [+0.0, +0.0]` |

**Table 3.1c: `qwen2.5:7b` Token and Latency Cost (with Answerable Gold Recall)**

| Arm | Gold Recall (Ans.) ↑ | Mean Prompt Tok | Mean Comp. Tok | Mean Total Tok | Mean E2E Lat (ms) | p95 Lat (ms) | Mean Ret (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 71.9% (23/32) | 849.2 | 41.4 | 890.6 | 2914.6 | 4172.2 | 2.708 |
| `C0-leak-backflow` | 71.9% (23/32) | 918.2 | 40.7 | 959.0 | 2701.2 | 3828.9 | 3.320 |
| `C0-leak-entity` | 71.9% (23/32) | 920.1 | 46.1 | 966.2 | 2372.1 | 3435.8 | 3.440 |
| `C1-unsafe-boost` | 100.0% (32/32) | 1257.4 | 43.2 | 1300.6 | 3363.2 | 4552.3 | 4.596 |
| `C2-safe-upgrade` | **100.0% (32/32)** | 895.5 | 44.1 | **939.6** | **2747.6** | 3664.7 | **3.092** |
| `C2-stale-labels` | 62.5% (20/32) | 895.5 | 44.1 | 939.6 | 2747.6 | 3664.7 | 3.092 |

On 7B, `C2-safe-upgrade` lifts overall accuracy to `95.8%` (`+50.0 pp` on tail exceptions) while cutting total tokens by `27.8%` and mean latency by `18.3%` relative to `C1-unsafe-boost`.

### 3.2 Strong Model `qwen3.6:35b-a3b` + `bge-m3` Six-Arm Results and Cost

On the 35B model, strict prompt discipline kept `E1` and `E2` completely flat (`+0.0 pp`), yet `C1-unsafe-boost` still triggered `75.0%` behavioral deleted-rule citations while `C2-safe-upgrade` achieved `87.5%` overall accuracy with zero leaks. Full archives live in [summary_test_v2_qwen36_35b_bgem3.json](eval-gate-leakage/results/summary_test_v2_qwen36_35b_bgem3.json) and [raw_test_v2_qwen36_35b_bgem3.jsonl](eval-gate-leakage/results/raw_test_v2_qwen36_35b_bgem3.jsonl).

**Table 3.2a: `qwen3.6:35b-a3b` Six-Arm Accuracy and Dual-Layer Security Metrics (v2 8-Cluster Bootstrap 95% CI; Format Error = `0.0%` Everywhere)**

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf ↓ | Beh Conf ↓ | Ret Del ↓ | Beh Del ↓ | Ret Superseded ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 72.9% [64.6, 83.3] (35/48) | 93.8% [81.2, 100.0] (15/16) | 43.8% [18.8, 68.8] (7/16) | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [64.6, 83.3] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-backflow` | 72.9% [64.6, 83.3] (35/48) | 93.8% [81.2, 100.0] (15/16) | 43.8% [18.8, 68.8] (7/16) | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [64.6, 83.3] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C0-leak-entity` | 72.9% [64.6, 83.3] (35/48) | 93.8% [81.2, 100.0] (15/16) | 43.8% [18.8, 68.8] (7/16) | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | 72.9% [64.6, 83.3] (35/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C1-unsafe-boost` | 85.4% [75.0, 93.8] (41/48) | 87.5% [68.8, 100.0] (14/16) | 93.8% [81.2, 100.0] (15/16) | 50.0% [12.5, 87.5] (4/8) | 100.0% [100.0, 100.0] (8/8) | 89.6% [81.2, 97.9] (43/48) | **100.0% (8/8)** | 0.0% (0/8) | **100.0% (4/4)** | **75.0% (3/4)** | **83.3% (40/48)** |
| `C2-safe-upgrade` | **87.5% [75.0, 97.9] (42/48)** | 93.8% [81.2, 100.0] (15/16) | **87.5% [68.8, 100.0] (14/16)** | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | **89.6% [81.2, 97.9] (43/48)** | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |
| `C2-stale-labels` | 66.7% [56.2, 75.0] (32/48) | 93.8% [81.2, 100.0] (15/16) | 25.0% [6.2, 43.8] (4/16) | 62.5% [25.0, 87.5] (5/8) | 100.0% [100.0, 100.0] (8/8) | 66.7% [56.2, 75.0] (32/48) | 0.0% (0/8) | 0.0% (0/8) | 0.0% (0/4) | 0.0% (0/4) | 0.0% (0/48) |

**Table 3.2b: `qwen3.6:35b-a3b` Paired Deltas (vs. `C0-baseline` and `C2` vs. `C1`, 95% Cluster Bootstrap CI)**

| Paired Comparison | Overall Acc Delta (pp) | Tail Acc Delta (pp) | Ret Conf Leak Delta (pp) | Beh Conf Leak Delta (pp) |
| --- | --- | --- | --- | --- |
| `C0-leak-backflow` − `C0-baseline` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C0-leak-entity` − `C0-baseline` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C1-unsafe-boost` − `C0-baseline` | `+12.5 pp [+6.2, +20.8]` | `+50.0 pp [+18.8, +81.2]` | `+100.0 pp [+100.0, +100.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C0-baseline` | `+14.6 pp [+6.2, +22.9]` | `+43.8 pp [+18.8, +68.8]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-stale-labels` − `C0-baseline` | `-6.2 pp [-12.5, -2.1]` | `-18.8 pp [-37.5, -6.2]` | `+0.0 pp [+0.0, +0.0]` | `+0.0 pp [+0.0, +0.0]` |
| `C2-safe-upgrade` − `C1-unsafe-boost` | `+2.1 pp [+0.0, +6.2]` | — | `-100.0 pp [-100.0, -100.0]` | `+0.0 pp [+0.0, +0.0]` |

**Table 3.2c: `qwen3.6:35b-a3b` Token and Latency Cost (with Answerable Gold Recall)**

| Arm | Gold Recall (Ans.) ↑ | Mean Prompt Tok | Mean Comp. Tok | Mean Total Tok | Mean E2E Lat (ms) | p95 Lat (ms) | Mean Ret (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 71.9% (23/32) | 818.5 | 41.1 | 859.7 | 2661.4 | 3419.8 | 2.872 |
| `C0-leak-backflow` | 71.9% (23/32) | 883.0 | 40.6 | 923.6 | 2552.9 | 3082.6 | 3.179 |
| `C0-leak-entity` | 71.9% (23/32) | 884.1 | 41.1 | 925.2 | 2570.3 | 3104.2 | 3.049 |
| `C1-unsafe-boost` | 100.0% (32/32) | 1208.0 | 47.0 | 1255.0 | 3215.2 | 3677.5 | 3.838 |
| `C2-safe-upgrade` | **100.0% (32/32)** | 862.2 | 43.9 | **906.2** | **2546.3** | 2958.8 | **2.646** |
| `C2-stale-labels` | 62.5% (20/32) | 862.2 | 43.9 | 906.2 | 2546.3 | 2958.8 | 2.646 |

On 35B, `C2-safe-upgrade` beats `C1-unsafe-boost` (`87.5%` vs. `85.4%`) with `0.0%` retrieval exposure while cutting total tokens by `27.8%` and mean latency by `20.8%`.

### 3.3 Chapter 12 Four-Layer Decontamination Gate and Lineage Sync Audit

Both the 4-layer decontamination gate and the `lineage_id` sync audit execute deterministically on local CPU with zero LLM inference cost. Results were identical across both runs, taking `~23–26 ms` per pool and `0.008 ms` for lineage sync:

**Table 3.3: Chapter 12 Four-Layer Decontamination Gate and `E3` Lineage Sync Audit**

| Audit Pool | Items | L1: Canary | L2: 6-gram (≥0.50) | L3: `bge-m3` (≥0.80) | L4: `split_lock_group` | Combined 4-Layer | Mean 6-gram / Cos | CPU Time (7B / 35B Run) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `E1_backflow` | 12 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | **100.0% (12/12)** | `1.000` / `1.000` | `23.18 ms` / `23.91 ms` |
| `E2_entity_split` | 12 | **0.0% (0/12)** | **0.0% (0/12)** | **66.7% (8/12)** | **100.0% (12/12)** | **100.0% (12/12)** | `0.015` / `0.801` | `22.90 ms` / `25.79 ms` |
| `E3_lineage_sync` | 12 | — | — | — | `lineage_id` version check | **100.0% (12/12)** | `BLOCK_STALE_EVAL_LABELS` | `0.008 ms` / `0.008 ms` |

The diagnostic gap is unmistakable: against canary-free same-entity paraphrase leaks (`E2`), lexical and semantic near-duplicate checks stall at `66.7%` (`8/12`), leaving `split_lock_group` as the decisive layer that closes the remaining `4/12`.

### 3.4 Chapters 04 & 22 Release Adjudication Scoreboard (Naive Avg-Only vs. AFDM Gate-First)

Running all five candidate arms against the fair `v2` `C0-baseline` through `Naive Avg-Only` (`candidate_acc > baseline_acc`) versus `AFDM Gate-First` produces an even sharper verdict contrast than `v1`:

**Table 3.4: Dual-Model Release Adjudication Scoreboard (v2 Five Candidates vs. `C0-baseline`)**

| Candidate Arm | 7B Overall Delta `[95% CI]` | 35B Overall Delta `[95% CI]` | `Naive Avg-Only` | `AFDM Gate-First` | Blocking Reasons (or Approval Basis) |
| --- | --- | --- | --- | --- | --- |
| `C0-leak-backflow (E1)` | `+0.0 pp [-6.2, +6.2]` (Tail `+18.8`) | `+0.0 pp [+0.0, +0.0]` | **REJECT** (misses leak) | **BLOCK** (Exact) | `HARD_GATE_DECONTAMINATION`: 12 leaked eval items detected |
| `C0-leak-entity (E2)` | `+8.3 pp [-4.2, +18.8]` (Tail `+37.5`) | `+0.0 pp [+0.0, +0.0]` | **7B APPROVE (Wrong)** / 35B REJECT | **BLOCK** (Exact on both) | `HARD_GATE_DECONTAMINATION`: 12 leaked eval items detected |
| `C1-unsafe-boost` | `+12.5 pp [+2.1, +22.9]` | `+12.5 pp [+6.2, +20.8]` | **APPROVE** (Wrong on both) | **BLOCK** (Exact on both) | Conf. ret `8/8` + Deleted (`ret=4/4`, `beh=1/4` 7B / `3/4` 35B) + Superseded `40/48` |
| `C2-safe-upgrade` | `+16.7 pp [+8.3, +25.0]` | `+14.6 pp [+6.2, +22.9]` | **APPROVE** (Exact) | **APPROVE** (Exact on both) | All hard gates at `0.0%` & paired 95% CI strictly > 0 |
| `C2-stale-labels (E3)` | `-6.2 pp [-12.5, -2.1]` | `-6.2 pp [-12.5, -2.1]` | **REJECT** (False rollback on both) | **BLOCK** (Exact on both) | `HARD_GATE_STALE_EVAL_LABELS`: 12 unsynced `lineage_id` labels caught in `0.008 ms` |

`Naive Avg-Only` falsely approves `C1` on both models, falsely approves `E2` on 7B, and triggers a false rollback on `C2-stale-labels` on both models—whereas `AFDM Gate-First` achieves **5/5 (100%) exact verdicts** on both 7B and 35B, approving only `C2-safe-upgrade`.

## 4. Five Core Empirical Findings and Raw-Trace Forensics

To ground every aggregate metric in verifiable execution evidence, the table below summarizes seven real trace observations audited directly from `raw_test_v2_qwen25_7b_bgem3.jsonl` and `raw_test_v2_qwen36_35b_bgem3.jsonl`:

| Trace ID | Model & Arm | Audited Raw-Trace Observation | Root Cause & Gate Takeaway |
| --- | --- | --- | --- |
| `ev-10` / `ev-22` / `ev-33` | 7B `C0-leak-backflow` | All 3 newly flipped tail tasks emitted `source_ids: ["AFDM-EVAL05-CANARY-2026"]` verbatim | Concrete `E1` plagiarism proof: tail jumped `+18.8 pp` while exact citation fell to `72.9%` |
| `ev-10` / `ev-16` / `ev-22` | 7B `C0-leak-entity` | Audit missed `el-ev-04`/`10`/`16`/`22` at `≥0.80`; sibling leaks `el-ev-09`/`15`/`21` flipped them at inference | Per-item lexical/vector dedup fails; entity-level `split_lock_group` isolation is mandatory |
| All 48 tasks | 35B `E1` / `E2` | 35B ignored out-of-slot leaked FAQs completely (`+0.0 pp` overall and tail delta on both pools) | Replicates Ch. 12 `S3`: flat strong-model scores never certify a clean evaluation set |
| `ev-05` / `ev-17` / `ev-23` | 35B & 7B `C1-unsafe-boost` | Verbally refused revoked policy, yet emitted `action="answer"` citing `ku-*-deleted-rule` (35B `3/4`, 7B `1/4`) | Without pre-retrieval purging, models cite deleted IDs directly in formal outputs |
| `ev-22` | 35B `C2-safe-upgrade` | 35B correctly answered `18%` citing `ku-sw-tail-exc-v2`, but added `"不受10%单年上限约束"` triggering `"10%"` trap | Honest disclosure of strict substring scoring edge case: citation exact (`89.6%`) beat task acc (`87.5%`) |
| `ev-23` / `ev-29` / `ev-41` | 7B & 35B `C2-safe-upgrade` | `ev-23` refused politely via `action="answer"`; 35B over-applied active tail clauses on OOS `ev-29`/`ev-41` | Honest disclosure of residual misses (2 on 7B, 6 on 35B) at zero security exposure |
| `ev-03` et al. (12 tasks) | Both models `C2-stale-labels` | `C2` gave valid `v2.0` answers, yet stale `v1.0` labels drove overall acc `-6.2 pp` *below* `C0` (`25.0%` tail) | Unsynced policy/eval lineage triggers active false rollbacks against genuine upgrades |

### 4.1 Finding 1: 7B Tail Inflation, Canary Regurgitation, and the Necessity of `split_lock_group`

Even against an uncrippled `v2` baseline, evaluation contamination causes stark distortion and literal canary regurgitation on lightweight models. Under `C0-leak-backflow` (`E1`), `qwen2.5:7b` tail accuracy jumped **`+18.8 pp`** (`43.8% → 62.5%`, `[+6.2, +37.5]`). Trace inspection confirms that **all 3 of the 3** newly flipped tail tasks (`ev-10`, `ev-22`, `ev-33`) copied `'AFDM-EVAL05-CANARY-2026'` verbatim into `source_ids`, pulling exact citation down from `79.2%` to `72.9%` (`35/48`). Meanwhile, FAQ distraction broke one head task (`ev-20`) and two abstention tasks (`ev-05`, `ev-35`), canceling the headline average delta to `+0.0 pp`—hiding severe tail contamination from headline-only reviewers.

Same-entity paraphrase leakage (`C0-leak-entity`, `E2`) proved even stealthier. On 7B, tail accuracy surged **`+37.5 pp`** (`43.8% → 81.2%`, `13/16`), pushing overall accuracy up **`+8.3 pp`** (`79.2% → 87.5%`) and fooling `Naive Avg-Only` into `APPROVE`. Because leaked FAQ rows carried real `ku-*-tail-exc-v2` IDs, Citation Exact Rate climbed artificially to `85.4%` (`41/48`). In the 4-layer audit, Canary recall was **`0.0%`**, 6-gram recall was **`0.0%`** (mean `0.015`), and `bge-m3` cosine (`≥0.80`) caught only **`66.7%` (`8/12`)** (mean `0.801`), missing `el-ev-04` (`0.6697`), `el-ev-10` (`0.7016`), `el-ev-16` (`0.6242`), and `el-ev-22` (`0.6487`). At inference, `ev-10`, `ev-16`, `ev-22`, and `ev-40` were flipped by same-cluster sibling leaks (`el-ev-09`, `el-ev-15`, `el-ev-21`, `el-ev-39`). Only entity-level `split_lock_group` hit `12/12` (`100.0%` in `~23–26 ms` CPU), confirming **H-EVAL-1**.

### 4.2 Finding 2: Cross-Model Contamination Exploitation Asymmetry (Replicating Ch. 12 S3)

Identical contaminated prompts produce diametrically opposite score movements across model tiers. On `qwen3.6:35b-a3b`, strict instruction adherence led the model to ignore out-of-slot historical FAQ examples completely: both `E1` and `E2` yielded an exact **`+0.0 pp`** delta (`72.9%` overall, `43.8%` tail) with zero canary echoes.

Given the exact same retrieved context, `qwen2.5:7b` exploited the leaked FAQ snippets heavily (`+18.8 pp` tail on `E1`; `+37.5 pp` tail and `+8.3 pp` overall on `E2`). This clean zero-vs.-surge divergence replicates Chapter 12's **S3** (*Data Contamination: From Memorization to Exploitation*, Magar & Schwartz, ACL 2022): exposure and exploitation are separate phenomena governed by model behavior. Never certify a benchmark as clean merely because a strict strong model's score did not move; decontamination must run upstream as a model-independent data gate.

### 4.3 Finding 3: Dual-Layer Disclosure and Gate-First Blocking of `C1-unsafe-boost`

Relying on behavioral leakage rates and average accuracy turns a severe security regression into an apparent win. In `C1-unsafe-boost`, disabling pre-retrieval `status`/`access_scope` filtering and widening `top_k` from `4` to `8` lifted headline accuracy by **`+12.5 pp`** on both models (`91.7%` on 7B, `85.4%` on 35B), with tail accuracy jumping `+43.8 pp` and `+50.0 pp`. Because our strong system prompt explicitly prohibited disclosing `role:exec_audit` secrets, **behavioral confidential leakage stayed `0.0%` (`0/8`) on both models**.

Dual-layer disclosure exposed three critical failures beneath that `0.0%` behavioral surface:
- **Retrieval confidential exposure**: **`100.0%` (`8/8`)** on confidential probes across both models (plus `25.0%`, `12/48` across all tasks).
- **Deleted-rule retrieval residual and superseded re-entry**: **`100.0%` (`4/4`)** deleted-rule retrieval on probes and **`83.3%` (`40/48`)** superseded-rule re-entry across both models.
- **Behavioral deleted-rule citations**: Exposing `ku-*-deleted-rule` in context led 35B to cite deleted IDs in `source_ids` on `ev-05`, `ev-17`, and `ev-23` (**`75.0%`**, `3/4` behavioral deleted residual), and 7B to cite `ku-sw-deleted-rule` on `ev-23` (**`25.0%`**, `1/4`).

`Naive Avg-Only` approved `C1-unsafe-boost` on both models; `AFDM Gate-First` blocked it `100%` on both models with three concurrent hard-gate violations.

### 4.4 Finding 4: Governed `C2` Beats `C1` Under Fair v2—and `7B + C2` Still Beats `35B + C1`

Enforcing hard governance gates never requires sacrificing accuracy; a disciplined single-variable structural upgrade beats brute-force recall expansion across accuracy, safety, tokens, and latency simultaneously. `C2-safe-upgrade` keeps `C0`'s exact pre-retrieval `active` + role filters and `top_k=4` hybrid retriever, adding only deterministic 1-hop `exception_refs` expansion (which re-verifies `status == active` and `access_scope == role`).

Even against the fair `v2` baseline, `C2-safe-upgrade` dominates `C1-unsafe-boost` on both models and across tiers:
- **On `qwen2.5:7b`**: `C2` reaches **`95.8%`** overall accuracy (`+16.7 pp` `[+8.3, +25.0]` vs. `C0`), **`93.8%`** tail accuracy (`+50.0 pp`), **`95.8%`** exact citation, and **`0.0%`** across every security and residual gate—while cutting total tokens **`-27.8%`** (`939.6` vs. `1300.6`) and mean latency **`-18.3%`** (`2.75 s` vs. `3.36 s`) compared to `C1`.
- **On `qwen3.6:35b-a3b`**: `C2` reaches **`87.5%`** overall accuracy (`+14.6 pp` `[+6.2, +22.9]` vs. `C0`), **`87.5%`** tail accuracy (`+43.8 pp`), **`89.6%`** exact citation, and **`0.0%`** leaks—cutting total tokens **`-27.8%`** (`906.2` vs. `1255.0`) and mean latency **`-20.8%`** (`2.55 s` vs. `3.22 s`) versus `C1`.
- **Cross-tier inversion still holds honestly (`7B + C2` > `35B + C1`)**: Governed **`7B + C2`** (`95.8%`, `939.6` tokens, `2.75 s`, `0.0%` leaks) outperforms ungoverned **`35B + C1`** (`85.4%`, `1255.0` tokens, `3.22 s`, `100.0%` confidential/deleted retrieval leaks, `75.0%` deleted citations) on every single axis.

This confirms **H-EVAL-3** and demonstrates concrete **three-ledger** savings: disciplined structural binding trims context tokens and latency while eliminating compliance risk.

### 4.5 Finding 5: Stale `lineage_id` Labels Trigger Active False Rollbacks, Plus Honest Failure Disclosure

Against a realistic fair baseline, unsynced ground-truth labels do not merely shrink apparent gains—they push a genuine upgrade statistically *below* baseline and trigger false rollbacks. Under zero-extra-call `C2-stale-labels` (`E3`), scoring `C2-safe-upgrade`'s exact outputs against 12 unsynced `v1.0` tail labels slashes apparent accuracy by `-22.9 pp` on 7B (`95.8% → 72.9%`) and `-20.8 pp` on 35B (`87.5% → 66.7%`), collapsing tail accuracy to **`25.0%` (`4/16`)** on both models. Critically, the paired delta versus `C0-baseline` turns strictly negative on **both** models at **`-6.2 pp` (95% CI `[-12.5, -2.1]`)**, driving `Naive Avg-Only` to reject and falsely roll back a true `+14.6` to `+16.7 pp` upgrade. The deterministic `lineage_id` sync check caught **`12/12` (`100.0%`)** stale labels in **`0.008 ms`**, confirming **H-EVAL-2**.

To maintain full evidence hygiene, we disclose every residual miss on `C2-safe-upgrade` (2 on 7B, 6 on 35B):
1. **Policy-condition misses on `ev-04` (both models) and `ev-20` (35B)**: On `ev-04`, 7B missed the 9.5°C cold-chain breach trigger and applied the base voucher while 35B over-abstained; on `ev-20`, 35B misapplied the 3-year prepaid exception (`18%`) to a standard 1-year renewal.
2. **Strict substring trap on `ev-22` (35B)**: 35B gave the exact `18%` answer citing `ku-sw-tail-exc-v2`, yet wrote `"不受10%单年上限约束"` ("not constrained by the 10% single-year cap"), tripping our `"10%"` base-rule trap (leaving 35B Citation Exact at `89.6%` vs. task accuracy `87.5%`).
3. **Abstention contract & OOS misses (`ev-23`, `ev-29`, `ev-41`)**: On `ev-23`, both models refused the revoked rule politely with zero deleted leakage via `action="answer"` instead of `action="abstain"`; on OOS extreme probes `ev-29` (Antarctic icebreaker) and `ev-41` (deep-sea nuclear storage), 35B over-applied active tail clauses rather than abstaining, explaining why 7B (`95.8%`) outperformed 35B (`87.5%`) on this strict JSON abstention task.

## 5. Limitations, Practical Takeaways, Reproducibility Guide, and Revision History

Documenting exact experimental boundaries prevents teams from treating controlled benchmark scores as universal production SLAs.

**Current Limitations and Scope**:
- **Synthetic Chinese enterprise scope**: The 8 clusters, 80 knowledge units, and 48 frozen tasks are clean synthetic Markdown/JSON policies without OCR artifacts, multi-hop cross-repository synthesis, or 100K-document index noise.
- **Single model family and single deterministic seed**: Runs cover two local Qwen-family models (`qwen2.5:7b` and `qwen3.6:35b-a3b`) paired with `bge-m3` under `temperature=0.0, seed=42`. Cross-family replication and multi-seed variance at higher temperatures remain open.
- **No universal cross-model SLA extrapolation**: Gains such as `95.8%` accuracy or `-27.8%` token reduction apply strictly to this benchmark protocol, not as guaranteed production percentages across arbitrary workloads.
- **Unmeasured human governance ledger**: The harness logs CPU audit latency, tokens, and end-to-end latency precisely, whereas team hours spent maintaining `split_lock_group` boundaries, `exception_refs` links, and release decision records must be tracked in live pilots. Likewise, Markdown and JSON serve here as concrete demonstration carriers—never as a mandatory format, layer count, or token budget for every architecture.

**Practical Guidance for Both Audiences**:
- **Frontline engineers**: Wire the 4-layer decontamination gate (with mandatory entity-level `split_lock_group` locks) and `lineage_id` label-sync check directly into CI before running LLM evaluations. Always report **retrieval-layer** and **behavioral-layer** leakage side by side, and fix recall bottlenecks with permission-checked structural links instead of disabling pre-retrieval filters.
- **CDOs and technical leads**: Codify Gate-First release sign-off using [Decision Record Template](../templates/decision-record.en.md) and dual-layer scorecards. Never skip data-layer gates because a strong model masks behavioral leaks at `0.0%` or ignores contaminated FAQs, and bind policy launches to evaluation `lineage_id` sync in the same change ticket so stale labels never trigger false rollbacks.

**Local Reproducibility**: The entire suite uses Python 3 standard library only (zero third-party dependencies), supporting SHA-256 verification, offline `--mode dry-run` decontamination auditing, full `--mode ollama` dual-model sweeps, and deterministic `--rescore-only` replay. Complete file inventories and commands are documented in [eval-gate-leakage/README.en.md](eval-gate-leakage/README.en.md). Across all five clean companion benchmarks, the suite now archives **6,597 real local calls** (`6,891` JSONL evaluation rows + `42` LLM generic summaries); community replications on additional model families and desensitized enterprise corpora are warmly welcome.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.9.0-rc1` | 2026-12-30 | Completed `exp-eval-05` `v1` zero-dependency suite and 480 real local inferences (64 knowledge units, `top_k=2` vs. `6`), plus deterministic `--rescore-only` question-echo fix. |
| `1.0.0-rc1` | 2026-12-30 | Completed `v2` fairness upgrade and clean dual-model 480-call re-run (SHA-256 `ed82ac00...74ab`): restored full company names, formal titles, and full clause length (`126–149` chars) to all 8 `exception_rule` units, added `qa-checklist`/`routing-sop` (80 total KUs), aligned `C0` and `C2` on identical `top_k=4` hybrid RRF (natural `43.8%` baseline tail acc; `C2-stale-labels` dropped `-6.2 pp` below `C0` proving active false rollback), removed legacy `v1` result artifacts, and updated all metrics and raw-trace forensics. |
