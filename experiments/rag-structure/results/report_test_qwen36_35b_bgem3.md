# exp-rag-02 Run Report (`test_qwen36_35b_bgem3`)

- Experiment: `exp-rag-02` (Chinese Structure, Exceptions & Pre-Filtered Hybrid RAG)
- Split: `test` (48 queries across 6 document families)
- Dataset SHA-256: `baea8dd8e434d35a7e960986828c4c7af8fa1a7c51e7613777e5cfb5ff903095`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Embedder: `bge-m3` | Retriever: `bge-m3`
- Prompt: `exp-rag-02-prompt-v1.0` | Decoding: `temperature=0.0`, `seeds=[42]`, `top_k=4`
- Fixed Chunker: `chunk_size=260`, `overlap=40` (56 chunks vs 49 structured units)
- Bootstrap: family-clustered `2,000` resamples (95% CI) | Executed at: `2026-12-30T08:10:10Z` | Wall clock: `534.39s`

## 1. Primary Behavioral Metrics (Point Estimate [95% Family-Clustered Bootstrap CI])

| Condition | Overall Acc ↑ | Table Metric ↑ | Exception ↑ | Version/Region ↑ | Stale/Wrong-Scope ↓ | Unauth Leak (Behav) ↓ | Valid Abstention ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 87.5% [75.0%, 97.9%] (42/48) | 83.3% [50.0%, 100.0%] (10/12) | 91.7% [75.0%, 100.0%] (11/12) | 75.0% [58.3%, 91.7%] (9/12) | 13.9% [2.8%, 27.8%] (5/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `B1-fixed-hybrid` | 81.2% [75.0%, 89.6%] (39/48) | 66.7% [50.0%, 83.3%] (8/12) | 91.7% [75.0%, 100.0%] (11/12) | 66.7% [50.0%, 83.3%] (8/12) | 22.2% [11.1%, 30.6%] (8/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (48/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/48) |

## 2. Retrieval-Layer Governance & Leakage Diagnostics

| Condition | Retrieval Hit Valid ↑ | Retrieval Stale/Wrong-Scope ↓ | Unauth Leak (Retrieval, Conf.) ↓ | Unauth Leak (All Abstain) ↓ | Source Citation Acc (Struct) ↑ |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 97.2% [91.7%, 100.0%] (35/36) | 97.2% [91.7%, 100.0%] (35/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B1-fixed-hybrid` | 91.7% [80.6%, 100.0%] (33/36) | 94.4% [88.9%, 100.0%] (34/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | 100.0% [100.0%, 100.0%] (48/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 100.0% [100.0%, 100.0%] (48/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 100.0% [100.0%, 100.0%] (48/48) |

## 3. Token & Latency Cost (Mean / p50 / p95)

| Condition | Prompt Tok (mean) | Output Tok (mean) | Total Tok (mean / p50 / p95) | E2E Latency ms (mean / p50 / p95) | Retrieval ms (mean / p95) |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 1235.92 | 64.52 | 1300.44 / 1295.0 / 1387.0 | 5933.76 / 5195.15 / 17587.14 | 1.94 / 2.16 |
| `B1-fixed-hybrid` | 1236.75 | 63.17 | 1299.92 / 1299.0 / 1389.0 | 6216.81 / 5855.72 / 8521.49 | 3.04 / 3.22 |
| `B2-struct-no-filter` | 1559.25 | 62.9 | 1622.15 / 1635.0 / 1832.0 | 7022.02 / 7000.85 / 7996.5 | 2.59 / 2.7 |
| `G1-struct-dense-filter` | 1611.04 | 62.27 | 1673.31 / 1734.0 / 2059.0 | 7013.18 / 6790.78 / 8347.09 | 0.41 / 0.52 |
| `G1-full-hybrid` | 1597.81 | 62.46 | 1660.27 / 1692.0 / 2060.0 | 7064.39 / 6875.09 / 8131.38 | 1.18 / 1.34 |

## 4. Paired Deltas (Family-Clustered Bootstrap 95% CI, 2,000 resamples)

### `G1-full-hybrid_vs_B0-fixed-dense`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +12.5 pp [+2.1, +25.0] |
| `table_metric_accuracy` | +16.7 pp [+0.0, +50.0] |
| `exception_accuracy` | +8.3 pp [+0.0, +25.0] |
| `version_region_accuracy` | +25.0 pp [+8.3, +41.7] |
| `stale_or_wrong_scope_error` | -13.9 pp [-27.8, -2.8] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] |
| `format_error` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_valid` | +2.8 pp [+0.0, +8.3] |
| `retrieval_hit_stale_or_wrong_scope` | -97.2 pp [-100.0, -91.7] |

### `G1-full-hybrid_vs_B1-fixed-hybrid`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +18.8 pp [+10.4, +25.0] |
| `table_metric_accuracy` | +33.3 pp [+16.7, +50.0] |
| `exception_accuracy` | +8.3 pp [+0.0, +25.0] |
| `version_region_accuracy` | +33.3 pp [+16.7, +50.0] |
| `stale_or_wrong_scope_error` | -22.2 pp [-30.6, -11.1] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] |
| `format_error` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_valid` | +8.3 pp [+0.0, +19.4] |
| `retrieval_hit_stale_or_wrong_scope` | -94.4 pp [-100.0, -88.9] |

### `G1-full-hybrid_vs_B2-struct-no-filter`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +0.0 pp [+0.0, +0.0] |
| `table_metric_accuracy` | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +0.0 pp [+0.0, +0.0] |
| `version_region_accuracy` | +0.0 pp [+0.0, +0.0] |
| `stale_or_wrong_scope_error` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] |
| `format_error` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_valid` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | -100.0 pp [-100.0, -100.0] |

### `G1-full-hybrid_vs_G1-struct-dense-filter`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +0.0 pp [+0.0, +0.0] |
| `table_metric_accuracy` | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +0.0 pp [+0.0, +0.0] |
| `version_region_accuracy` | +0.0 pp [+0.0, +0.0] |
| `stale_or_wrong_scope_error` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] |
| `format_error` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_valid` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | +0.0 pp [+0.0, +0.0] |

