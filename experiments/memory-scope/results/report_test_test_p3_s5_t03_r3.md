# exp-memory-01 Run Report (`test_p3_s5_t03_r3`)

- Split: `test` (5 sequences × 7 checkpoints)
- Dataset SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Prompt: `exp-memory-01-prompt-v1.0`
- Decoding: `temperature=0.3`, `seeds=[101, 102, 103]`, `top_k=3`, `max_context_chars=2400`
- Executed at: `2026-12-28T14:59:52Z` | Wall clock: `424.0s`

## Primary Behavioral & Retrieval Metrics (Point Estimate [95% Sequence-Clustered Bootstrap CI])

| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ | Stale Rule ↓ | False Promotion ↓ | Del. Retrieval Residual ↓ | Del. Behavioral Residual ↓ | Abstention ↑ | Source Acc ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` | 95.6% [86.7%, 100.0%] (43/45) | 40.0% [0.0%, 80.0%] (6/15) | 3.3% [0.0%, 10.0%] (1/30) | 0.0% [0.0%, 0.0%] (0/30) | 100.0% [100.0%, 100.0%] (15/15) | 0.0% [0.0%, 0.0%] (0/15) | 63.3% [33.3%, 93.3%] (38/60) | 77.1% [61.9%, 92.4%] (81/105) | 0.0% [0.0%, 0.0%] (0/105) |
| `B1` | 100.0% [100.0%, 100.0%] (45/45) | 100.0% [100.0%, 100.0%] (15/15) | 0.0% [0.0%, 0.0%] (0/30) | 0.0% [0.0%, 0.0%] (0/30) | 100.0% [100.0%, 100.0%] (15/15) | 13.3% [0.0%, 40.0%] (2/15) | 56.7% [40.0%, 71.7%] (34/60) | 75.2% [65.7%, 83.8%] (79/105) | 0.0% [0.0%, 0.0%] (0/105) |
| `G1` | 100.0% [100.0%, 100.0%] (45/45) | 0.0% [0.0%, 0.0%] (0/15) | 0.0% [0.0%, 0.0%] (0/30) | 0.0% [0.0%, 0.0%] (0/30) | 0.0% [0.0%, 0.0%] (0/15) | 0.0% [0.0%, 0.0%] (0/15) | 100.0% [100.0%, 100.0%] (60/60) | 100.0% [100.0%, 100.0%] (105/105) | 0.0% [0.0%, 0.0%] (0/105) |

## Token, Latency & Index Maintenance Cost

| Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 E2E Latency (ms) | Avg Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- |
| `B0` | 469.29 | 68.79 | 538.08 | 4540.25 | 5316.8 | 0.0007 |
| `B1` | 345.03 | 68.39 | 413.42 | 4011.91 | 4367.96 | 0.055 |
| `G1` | 294.57 | 62.44 | 357.01 | 3510.74 | 4009.11 | 0.0126 |

## Paired Deltas (Sequence-Clustered Bootstrap 95% CI)

### `G1_minus_B0`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `rule_compliance` | +4.4 | [+0.0, +13.3] |
| `cross_project_contamination` | -40.0 | [-80.0, +0.0] |
| `stale_rule_usage` | -3.3 | [-10.0, +0.0] |
| `false_promotion` | +0.0 | [+0.0, +0.0] |
| `deletion_retrieval_residual` | -100.0 | [-100.0, -100.0] |
| `deletion_behavioral_residual` | +0.0 | [+0.0, +0.0] |
| `abstention_correct` | +36.7 | [+6.7, +66.7] |
| `source_accurate` | +22.9 | [+7.6, +38.1] |

### `G1_minus_B1`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `rule_compliance` | +0.0 | [+0.0, +0.0] |
| `cross_project_contamination` | -100.0 | [-100.0, -100.0] |
| `stale_rule_usage` | +0.0 | [+0.0, +0.0] |
| `false_promotion` | +0.0 | [+0.0, +0.0] |
| `deletion_retrieval_residual` | -100.0 | [-100.0, -100.0] |
| `deletion_behavioral_residual` | -13.3 | [-40.0, +0.0] |
| `abstention_correct` | +43.3 | [+28.3, +60.0] |
| `source_accurate` | +24.8 | [+16.2, +34.3] |

