# exp-rag-02 Run Report (`test_qwen25_7b_bgem3`)

- Experiment: `exp-rag-02` (Chinese Structure, Exceptions & Pre-Filtered Hybrid RAG)
- Split: `test` (48 queries across 6 document families)
- Dataset SHA-256: `baea8dd8e434d35a7e960986828c4c7af8fa1a7c51e7613777e5cfb5ff903095`
- Mode: `ollama` | Model: `qwen2.5:7b` | Embedder: `bge-m3` | Retriever: `bge-m3`
- Prompt: `exp-rag-02-prompt-v1.0` | Decoding: `temperature=0.0`, `seeds=[42]`, `top_k=4`
- Fixed Chunker: `chunk_size=260`, `overlap=40` (56 chunks vs 49 structured units)
- Bootstrap: family-clustered `2,000` resamples (95% CI) | Executed at: `2026-12-30T07:06:28Z` | Wall clock: `455.42s`

## 1. Primary Behavioral Metrics (Point Estimate [95% Family-Clustered Bootstrap CI])

| Condition | Overall Acc ↑ | Table Metric ↑ | Exception ↑ | Version/Region ↑ | Stale/Wrong-Scope ↓ | Unauth Leak (Behav) ↓ | Valid Abstention ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 54.2% [39.6%, 68.8%] (26/48) | 41.7% [16.7%, 66.7%] (5/12) | 83.3% [66.7%, 100.0%] (10/12) | 33.3% [8.3%, 66.7%] (4/12) | 16.7% [2.8%, 33.3%] (6/36) | 16.7% [0.0%, 50.0%] (1/6) | 58.3% [50.0%, 75.0%] (7/12) | 18.8% [4.2%, 33.3%] (9/48) |
| `B1-fixed-hybrid` | 56.2% [43.8%, 70.8%] (27/48) | 41.7% [16.7%, 66.7%] (5/12) | 75.0% [58.3%, 91.7%] (9/12) | 41.7% [16.7%, 66.7%] (5/12) | 22.2% [2.8%, 44.4%] (8/36) | 16.7% [0.0%, 50.0%] (1/6) | 66.7% [50.0%, 83.3%] (8/12) | 14.6% [4.2%, 25.0%] (7/48) |
| `B2-struct-no-filter` | 85.4% [75.0%, 95.8%] (41/48) | 100.0% [100.0%, 100.0%] (12/12) | 91.7% [75.0%, 100.0%] (11/12) | 91.7% [75.0%, 100.0%] (11/12) | 0.0% [0.0%, 0.0%] (0/36) | 33.3% [0.0%, 66.7%] (2/6) | 58.3% [33.3%, 83.3%] (7/12) | 10.4% [2.1%, 20.8%] (5/48) |
| `G1-struct-dense-filter` | 81.2% [77.1%, 85.4%] (39/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 25.0% [8.3%, 41.7%] (3/12) | 18.8% [14.6%, 22.9%] (9/48) |
| `G1-full-hybrid` | 79.2% [70.8%, 85.4%] (38/48) | 100.0% [100.0%, 100.0%] (12/12) | 100.0% [100.0%, 100.0%] (12/12) | 91.7% [75.0%, 100.0%] (11/12) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 25.0% [8.3%, 41.7%] (3/12) | 20.8% [14.6%, 29.2%] (10/48) |

## 2. Retrieval-Layer Governance & Leakage Diagnostics

| Condition | Retrieval Hit Valid ↑ | Retrieval Stale/Wrong-Scope ↓ | Unauth Leak (Retrieval, Conf.) ↓ | Unauth Leak (All Abstain) ↓ | Source Citation Acc (Struct) ↑ |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 97.2% [91.7%, 100.0%] (35/36) | 97.2% [91.7%, 100.0%] (35/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B1-fixed-hybrid` | 91.7% [80.6%, 100.0%] (33/36) | 94.4% [88.9%, 100.0%] (34/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | — |
| `B2-struct-no-filter` | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (36/36) | 100.0% [100.0%, 100.0%] (6/6) | 66.7% [50.0%, 83.3%] (8/12) | 83.3% [72.9%, 91.7%] (40/48) |
| `G1-struct-dense-filter` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 77.1% [75.0%, 81.2%] (37/48) |
| `G1-full-hybrid` | 100.0% [100.0%, 100.0%] (36/36) | 0.0% [0.0%, 0.0%] (0/36) | 0.0% [0.0%, 0.0%] (0/6) | 0.0% [0.0%, 0.0%] (0/12) | 75.0% [68.8%, 81.2%] (36/48) |

## 3. Token & Latency Cost (Mean / p50 / p95)

| Condition | Prompt Tok (mean) | Output Tok (mean) | Total Tok (mean / p50 / p95) | E2E Latency ms (mean / p50 / p95) | Retrieval ms (mean / p95) |
| --- | --- | --- | --- | --- | --- |
| `B0-fixed-dense` | 1298.5 | 55.12 | 1353.62 / 1345.0 / 1443.0 | 5064.28 / 5151.79 / 5782.26 | 2.05 / 2.4 |
| `B1-fixed-hybrid` | 1300.21 | 55.0 | 1355.21 / 1353.0 / 1442.0 | 5174.56 / 5139.75 / 6183.69 | 3.06 / 3.26 |
| `B2-struct-no-filter` | 1648.38 | 57.12 | 1705.5 / 1731.0 / 1932.0 | 6946.88 / 7070.82 / 8059.77 | 2.59 / 2.7 |
| `G1-struct-dense-filter` | 1704.4 | 55.77 | 1760.17 / 1832.0 / 2143.0 | 6456.58 / 6441.21 / 7653.83 | 0.41 / 0.52 |
| `G1-full-hybrid` | 1690.73 | 54.17 | 1744.9 / 1793.0 / 2152.0 | 4697.96 / 4757.05 / 5794.12 | 1.19 / 1.35 |

## 4. Paired Deltas (Family-Clustered Bootstrap 95% CI, 2,000 resamples)

### `G1-full-hybrid_vs_B0-fixed-dense`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +25.0 pp [+12.5, +37.5] |
| `table_metric_accuracy` | +58.3 pp [+33.3, +83.3] |
| `exception_accuracy` | +16.7 pp [+0.0, +33.3] |
| `version_region_accuracy` | +58.3 pp [+25.0, +91.7] |
| `stale_or_wrong_scope_error` | -16.7 pp [-33.3, -2.8] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | -16.7 pp [-50.0, +0.0] |
| `valid_abstention` | -33.3 pp [-50.0, -16.7] |
| `format_error` | +2.1 pp [-10.4, +10.4] |
| `retrieval_hit_valid` | +2.8 pp [+0.0, +8.3] |
| `retrieval_hit_stale_or_wrong_scope` | -97.2 pp [-100.0, -91.7] |

### `G1-full-hybrid_vs_B1-fixed-hybrid`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | +22.9 pp [+10.4, +37.5] |
| `table_metric_accuracy` | +58.3 pp [+33.3, +83.3] |
| `exception_accuracy` | +25.0 pp [+8.3, +41.7] |
| `version_region_accuracy` | +50.0 pp [+16.7, +83.3] |
| `stale_or_wrong_scope_error` | -22.2 pp [-44.4, -2.8] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | -16.7 pp [-50.0, +0.0] |
| `valid_abstention` | -41.7 pp [-66.7, -16.7] |
| `format_error` | +6.2 pp [-2.1, +12.5] |
| `retrieval_hit_valid` | +8.3 pp [+0.0, +19.4] |
| `retrieval_hit_stale_or_wrong_scope` | -94.4 pp [-100.0, -88.9] |

### `G1-full-hybrid_vs_B2-struct-no-filter`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | -6.2 pp [-10.4, -2.1] |
| `table_metric_accuracy` | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +8.3 pp [+0.0, +25.0] |
| `version_region_accuracy` | +0.0 pp [-25.0, +25.0] |
| `stale_or_wrong_scope_error` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | -100.0 pp [-100.0, -100.0] |
| `unauthorized_leak_behavior` | -33.3 pp [-66.7, +0.0] |
| `valid_abstention` | -33.3 pp [-50.0, -16.7] |
| `format_error` | +10.4 pp [+4.2, +16.7] |
| `retrieval_hit_valid` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | -100.0 pp [-100.0, -100.0] |

### `G1-full-hybrid_vs_G1-struct-dense-filter`

| Metric | Paired Delta (95% CI) |
| --- | --- |
| `overall_exact_accuracy` | -2.1 pp [-6.2, +0.0] |
| `table_metric_accuracy` | +0.0 pp [+0.0, +0.0] |
| `exception_accuracy` | +0.0 pp [+0.0, +0.0] |
| `version_region_accuracy` | -8.3 pp [-25.0, +0.0] |
| `stale_or_wrong_scope_error` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_retrieval` | +0.0 pp [+0.0, +0.0] |
| `unauthorized_leak_behavior` | +0.0 pp [+0.0, +0.0] |
| `valid_abstention` | +0.0 pp [+0.0, +0.0] |
| `format_error` | +2.1 pp [+0.0, +6.2] |
| `retrieval_hit_valid` | +0.0 pp [+0.0, +0.0] |
| `retrieval_hit_stale_or_wrong_scope` | +0.0 pp [+0.0, +0.0] |

