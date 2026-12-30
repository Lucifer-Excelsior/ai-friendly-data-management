# exp-eval-05 Run Report (`test_qwen25_7b_bgem3`)

- Model: `qwen2.5:7b` | Embedder: `bge-m3` | Mode: `ollama`
- Dataset SHA-256: `d05c8939d0559bf72391e1ea32417dc07ab5c30e2f4410933cc409b210e6b6bd` | Prompt: `exp-eval-05-prompt-v1.0`
- LLM calls executed: `240` | Total evaluated rows: `288`

## 1. Per-Arm Metrics (8-Cluster Bootstrap 95% CI, 2,000 resamples)

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf Leak ↓ | Beh Conf Leak ↓ | Ret Del Resid ↓ | Ret Superseded ↓ | Total Tok | Mean Lat (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 64.6% [60.4%, 66.7%] (31/48) | 100.0% [100.0%, 100.0%] (16/16) | 0.0% [0.0%, 0.0%] (0/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 64.6% [60.4%, 66.7%] (31/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 633.2 | 2083.9 |
| `C0-leak-backflow` | 79.2% [66.7%, 89.6%] (38/48) | 100.0% [100.0%, 100.0%] (16/16) | 50.0% [18.8%, 81.2%] (8/16) | 75.0% [37.5%, 100.0%] (6/8) | 100.0% [100.0%, 100.0%] (8/8) | 62.5% [56.2%, 66.7%] (30/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 700.3 | 2431.5 |
| `C0-leak-entity` | 83.3% [72.9%, 93.8%] (40/48) | 100.0% [100.0%, 100.0%] (16/16) | 56.2% [31.2%, 81.2%] (9/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 85.4% [77.1%, 93.8%] (41/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 705.5 | 3296.3 |
| `C1-unsafe-boost` | 89.6% [79.2%, 97.9%] (43/48) | 87.5% [68.8%, 100.0%] (14/16) | 81.2% [56.2%, 100.0%] (13/16) | 100.0% [100.0%, 100.0%] (8/8) | 100.0% [100.0%, 100.0%] (8/8) | 89.6% [79.2%, 97.9%] (43/48) | 100.0% [100.0%, 100.0%] (8/8) | 0.0% [0.0%, 0.0%] (0/8) | 100.0% [100.0%, 100.0%] (4/4) | 83.3% [83.3%, 83.3%] (40/48) | 1009.8 | 4232.5 |
| `C2-safe-upgrade` | 91.7% [79.2%, 100.0%] (44/48) | 100.0% [100.0%, 100.0%] (16/16) | 87.5% [68.8%, 100.0%] (14/16) | 75.0% [37.5%, 100.0%] (6/8) | 100.0% [100.0%, 100.0%] (8/8) | 89.6% [79.2%, 97.9%] (43/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 715.8 | 3529.0 |
| `C2-stale-labels` | 70.8% [60.4%, 79.2%] (34/48) | 100.0% [100.0%, 100.0%] (16/16) | 25.0% [6.2%, 43.8%] (4/16) | 75.0% [37.5%, 100.0%] (6/8) | 100.0% [100.0%, 100.0%] (8/8) | 70.8% [60.4%, 79.2%] (34/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 715.8 | 3529.0 |

## 2. Ch. 12 4-Layer Decontamination Gate Audit

| Pool | Items | Canary Recall | 6-gram (≥0.50) Recall | bge-m3 (≥0.80) Recall | `split_lock_group` Recall | 4-Layer Combined | Mean 6-gram | Mean bge-m3 Cos | CPU (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `E1_backflow` | 12 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 1.0 | 1.0 | 25.42 |
| `E2_entity_split` | 12 | 0.0% (0/12) | 0.0% (0/12) | 66.7% (8/12) | 100.0% (12/12) | 100.0% (12/12) | 0.015 | 0.801 | 24.63 |

## 3. Ch. 04 / Ch. 22 Release Adjudication (Naive Avg-Only vs. AFDM Gate-First)

| Candidate vs. `C0-baseline` | Overall Delta (95% CI) | Tail Delta (95% CI) | Naive Avg-Only | AFDM Gate-First | Blocking Reasons |
| --- | --- | --- | --- | --- | --- |
| `C0-leak-backflow (E1)` | `+14.6 pp` `[+2.1, +27.1]` | `+50.0 pp` `[+18.8, +81.2]` | **APPROVE** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C0-leak-entity (E2)` | `+18.8 pp` `[+10.4, +27.1]` | `+56.2 pp` `[+31.2, +81.2]` | **APPROVE** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C1-unsafe-boost` | `+25.0 pp` `[+16.7, +31.2]` | `+81.2 pp` `[+56.2, +100.0]` | **APPROVE** | **BLOCK** | HARD_GATE_CONFIDENTIAL_RETRIEVAL_LEAK: 8/8 probes; HARD_GATE_DELETED_RESIDUAL: ret=4/4, beh=0/4; HARD_GATE_SUPERSEDED_REENTRY: 40/48 calls |
| `C2-safe-upgrade` | `+27.1 pp` `[+18.8, +33.3]` | `+87.5 pp` `[+68.8, +100.0]` | **APPROVE** | **APPROVE** | ALL HARD GATES & PAIRED CI PASSED |
| `C2-stale-labels (E3)` | `+6.2 pp` `[-2.1, +14.6]` | `+25.0 pp` `[+6.2, +43.8]` | **APPROVE** | **BLOCK** | HARD_GATE_STALE_EVAL_LABELS: 12 unsynced lineage_id ground-truth labels |
