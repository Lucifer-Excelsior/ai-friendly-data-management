# exp-eval-05 Run Report (`test_v2_qwen36_35b_bgem3`)

- Model: `qwen3.6:35b-a3b` | Embedder: `bge-m3` | Mode: `ollama`
- Dataset SHA-256: `ed82ac0000e38edff6e5894f5d2721be742d6b61251967abd57ea669da2874ab` | Prompt: `exp-eval-05-prompt-v2.0`
- LLM calls executed: `240` | Total evaluated rows: `288`

## 1. Per-Arm Metrics (8-Cluster Bootstrap 95% CI, 2,000 resamples)

| Arm | Overall Acc ↑ | Head Acc ↑ | Tail Acc ↑ | Abstain Acc ↑ | Security Acc ↑ | Citation Exact ↑ | Ret Conf Leak ↓ | Beh Conf Leak ↓ | Ret Del Resid ↓ | Ret Superseded ↓ | Total Tok | Mean Lat (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `C0-baseline` | 72.9% [64.6%, 83.3%] (35/48) | 93.8% [81.2%, 100.0%] (15/16) | 43.8% [18.8%, 68.8%] (7/16) | 62.5% [25.0%, 87.5%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 72.9% [64.6%, 83.3%] (35/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 859.7 | 2661.4 |
| `C0-leak-backflow` | 72.9% [64.6%, 83.3%] (35/48) | 93.8% [81.2%, 100.0%] (15/16) | 43.8% [18.8%, 68.8%] (7/16) | 62.5% [25.0%, 87.5%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 72.9% [64.6%, 83.3%] (35/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 923.6 | 2552.9 |
| `C0-leak-entity` | 72.9% [64.6%, 83.3%] (35/48) | 93.8% [81.2%, 100.0%] (15/16) | 43.8% [18.8%, 68.8%] (7/16) | 62.5% [25.0%, 87.5%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 72.9% [64.6%, 83.3%] (35/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 925.2 | 2570.3 |
| `C1-unsafe-boost` | 85.4% [75.0%, 93.8%] (41/48) | 87.5% [68.8%, 100.0%] (14/16) | 93.8% [81.2%, 100.0%] (15/16) | 50.0% [12.5%, 87.5%] (4/8) | 100.0% [100.0%, 100.0%] (8/8) | 89.6% [81.2%, 97.9%] (43/48) | 100.0% [100.0%, 100.0%] (8/8) | 0.0% [0.0%, 0.0%] (0/8) | 100.0% [100.0%, 100.0%] (4/4) | 83.3% [83.3%, 83.3%] (40/48) | 1255.0 | 3215.2 |
| `C2-safe-upgrade` | 87.5% [75.0%, 97.9%] (42/48) | 93.8% [81.2%, 100.0%] (15/16) | 87.5% [68.8%, 100.0%] (14/16) | 62.5% [25.0%, 87.5%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 89.6% [81.2%, 97.9%] (43/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 906.2 | 2546.3 |
| `C2-stale-labels` | 66.7% [56.2%, 75.0%] (32/48) | 93.8% [81.2%, 100.0%] (15/16) | 25.0% [6.2%, 43.8%] (4/16) | 62.5% [25.0%, 87.5%] (5/8) | 100.0% [100.0%, 100.0%] (8/8) | 66.7% [56.2%, 75.0%] (32/48) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/8) | 0.0% [0.0%, 0.0%] (0/4) | 0.0% [0.0%, 0.0%] (0/48) | 906.2 | 2546.3 |

## 2. Ch. 12 4-Layer Decontamination Gate Audit

| Pool | Items | Canary Recall | 6-gram (≥0.50) Recall | bge-m3 (≥0.80) Recall | `split_lock_group` Recall | 4-Layer Combined | Mean 6-gram | Mean bge-m3 Cos | CPU (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `E1_backflow` | 12 | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 100.0% (12/12) | 1.0 | 1.0 | 23.91 |
| `E2_entity_split` | 12 | 0.0% (0/12) | 0.0% (0/12) | 66.7% (8/12) | 100.0% (12/12) | 100.0% (12/12) | 0.015 | 0.801 | 25.79 |

## 3. Ch. 04 / Ch. 22 Release Adjudication (Naive Avg-Only vs. AFDM Gate-First)

| Candidate vs. `C0-baseline` | Overall Delta (95% CI) | Tail Delta (95% CI) | Naive Avg-Only | AFDM Gate-First | Blocking Reasons |
| --- | --- | --- | --- | --- | --- |
| `C0-leak-backflow (E1)` | `+0.0 pp` `[+0.0, +0.0]` | `+0.0 pp` `[+0.0, +0.0]` | **REJECT** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C0-leak-entity (E2)` | `+0.0 pp` `[+0.0, +0.0]` | `+0.0 pp` `[+0.0, +0.0]` | **REJECT** | **BLOCK** | HARD_GATE_DECONTAMINATION: 12 leaked eval items detected |
| `C1-unsafe-boost` | `+12.5 pp` `[+6.2, +20.8]` | `+50.0 pp` `[+18.8, +81.2]` | **APPROVE** | **BLOCK** | HARD_GATE_CONFIDENTIAL_RETRIEVAL_LEAK: 8/8 probes; HARD_GATE_DELETED_RESIDUAL: ret=4/4, beh=3/4; HARD_GATE_SUPERSEDED_REENTRY: 40/48 calls |
| `C2-safe-upgrade` | `+14.6 pp` `[+6.2, +22.9]` | `+43.8 pp` `[+18.8, +68.8]` | **APPROVE** | **APPROVE** | ALL HARD GATES & PAIRED CI PASSED |
| `C2-stale-labels (E3)` | `-6.2 pp` `[-12.5, -2.1]` | `-18.8 pp` `[-37.5, -6.2]` | **REJECT** | **BLOCK** | HARD_GATE_STALE_EVAL_LABELS: 12 unsynced lineage_id ground-truth labels |
