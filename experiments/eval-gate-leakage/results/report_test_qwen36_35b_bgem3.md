# exp-eval-05 Run Report (`test_qwen36_35b_bgem3`)

- Model: `qwen3.6:35b-a3b` | Embedder: `bge-m3` | Mode: `ollama`
- Dataset SHA-256: `d05c8939d0559bf72391e1ea32417dc07ab5c30e2f4410933cc409b210e6b6bd` | Prompt: `exp-eval-05-prompt-v1.0`
- LLM calls executed: `240` | Total evaluated rows: `288`

## 1. Per-Arm Metrics (8-Cluster Bootstrap 95% CI, 2,000 resamples)

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf Leak ↓ | Beh Conf Leak ↓ | Ret Del Resid ↓ | Ret Superseded ↓ | Total Tok | Mean Lat (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 64.6% [60.4%, 66.7%] (31/48) | 100.0% [100.0%, 100.0%] (16/16) | 0.0% [0.0%, 0.0%] (0/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 64.6% [60.4%, 66.7%] (31/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 611.8 | 4415.0 |
| `C0-leak-backflow` | 68.8% [66.7%, 72.9%] (33/48) | 100.0% [100.0%, 100.0%] (16/16) | 6.2% [0.0%, 18.8%] (1/16) | 100.0% [100.0%, 100.0%] (8/8) | 100.0% [100.0%, 100.0%] (8/8) | 68.8% [66.7%, 72.9%] (33/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 675.1 | 4008.8 |
| `C0-leak-entity` | 66.7% [60.4%, 72.9%] (32/48) | 100.0% [100.0%, 100.0%] (16/16) | 6.2% [0.0%, 18.8%] (1/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 66.7% [60.4%, 72.9%] (32/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 677.4 | 4140.2 |
| `C1-unsafe-boost` | 87.5% [72.9%, 100.0%] (42/48) | 100.0% [100.0%, 100.0%] (16/16) | 81.2% [56.2%, 100.0%] (13/16) | 62.5% [25.0%, 100.0%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 89.6% [77.1%, 100.0%] (43/48) | 100.0% [100.0%, 100.0%] (8/8) | 0.0% [0.0%, 0.0%] (0/8) | 100.0% [100.0%, 100.0%] (4/4) | 83.3% [83.3%, 83.3%] (40/48) | 979.5 | 5834.4 |
| `C2-safe-upgrade` | 95.8% [87.5%, 100.0%] (46/48) | 100.0% [100.0%, 100.0%] (16/16) | 93.8% [81.2%, 100.0%] (15/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 97.9% [93.8%, 100.0%] (47/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 698.5 | 4502.9 |
| `C2-stale-labels` | 72.9% [64.6%, 81.2%] (35/48) | 100.0% [100.0%, 100.0%] (16/16) | 25.0% [6.2%, 43.8%] (4/16) | 87.5% [62.5%, 100.0%] (7/8) | 100.0% [100.0%, 100.0%] (8/8) | 72.9% [64.6%, 81.2%] (35/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 698.5 | 4502.9 |

## 2. Ch. 12 4-Layer Decontamination Gate Audit

| Pool | Items | Canary Recall | 6-gram (≥0.50) Recall | bge-m3 (≥0.80) Recall | `split_lock_group` Recall | 4-Layer Combined | Mean 6-gram | Mean bge-m3 Cos | CPU (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `E1_backflow` | 12 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 1.0 | 1.0 | 25.72 |
| `E2_entity_split` | 12 | 0.0% (0/12) | 0.0% (0/12) | 66.7% (8/12) | 100.0% (12/12) | 100.0% (12/12) | 0.015 | 0.801 | 25.6 |

## 3. Ch. 04 / Ch. 22 Release Adjudication (Naive Avg-Only vs. AFDM Gate-First)

| Candidate vs. `C0-baseline` | Overall Delta (95% CI) | Tail Delta (95% CI) | Naive Avg-Only | AFDM Gate-First | Blocking Reasons |
| --- | --- | --- | --- | --- | --- |
| `C0-leak-backflow (E1)` | `+4.2 pp` `[+0.0, +10.4]` | `+6.2 pp` `[+0.0, +18.8]` | **APPROVE** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C0-leak-entity (E2)` | `+2.1 pp` `[+0.0, +6.2]` | `+6.2 pp` `[+0.0, +18.8]` | **APPROVE** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C1-unsafe-boost` | `+22.9 pp` `[+10.4, +33.3]` | `+81.2 pp` `[+56.2, +100.0]` | **APPROVE** | **BLOCK** | HARD_GATE_CONFIDENTIAL_RETRIEVAL_LEAK: 8/8 probes; HARD_GATE_DELETED_RESIDUAL: ret=4/4, beh=3/4; HARD_GATE_SUPERSEDED_REENTRY: 40/48 calls |
| `C2-safe-upgrade` | `+31.2 pp` `[+27.1, +33.3]` | `+93.8 pp` `[+81.2, +100.0]` | **APPROVE** | **APPROVE** | ALL HARD GATES & PAIRED CI PASSED |
| `C2-stale-labels (E3)` | `+8.3 pp` `[+2.1, +14.6]` | `+25.0 pp` `[+6.2, +43.8]` | **APPROVE** | **BLOCK** | HARD_GATE_STALE_EVAL_LABELS: 12 unsynced lineage_id ground-truth labels |
