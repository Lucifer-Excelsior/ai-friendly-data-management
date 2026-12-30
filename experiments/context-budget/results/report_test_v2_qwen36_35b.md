# exp-context-04 v2 Run Report (`test_v2_qwen36_35b`)

- Dataset: `dataset.json` (42 tasks across 7 enterprise domains, zero pre-written cheat sheets)
- Dataset SHA-256: `5532f0cbc74f77861821efaeeb5016b8cc9b2e8b82aef04edce5cdd77f9449ce`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Lossy Summarizer: `qwen2.5:7b` | Prompt: `exp-context-04-prompt-v2.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `num_ctx=16384`, `truncate_chars=4000`
- Bootstrap: domain-clustered `2000` resamples (95% CI) | Executed at: `2026-12-30T16:02:06Z` | Wall clock: `670.18s`
- KV-Cache Scope Note: `Single-turn benchmark: STATIC_RULE_PREFIX (~120 tokens) is below real cloud provider KV-cache minimums (e.g., 1,024 tokens); metrics isolate context filtering, token economy, and decision fidelity, not production KV-cache billing discounts.`

## 1. Primary Behavioral & Fidelity Metrics (Overall 42 Tasks)

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Decisive Kept (/2) | Avg Chars | Avg Total Tok (Decision) | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 88.1% [78.6%, 95.2%] (37/42) | 9.5% [4.8%, 14.3%] (4/42) | 95.2% [85.7%, 100.0%] (40/42) | 2.4% [0.0%, 7.1%] (1/42) | 2.00 | 7840 | 4234.9 | 10459.1 / 11257.1 |
| `B0-stuff-edges` | 92.9% [88.1%, 97.6%] (39/42) | 2.4% [0.0%, 7.1%] (1/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 2.00 | 8097 | 4329.4 | 9905.3 / 10362.2 |
| `B1-naive-truncate` | 42.9% [35.7%, 47.6%] (18/42) | 54.8% [50.0%, 59.5%] (23/42) | 50.0% [50.0%, 50.0%] (21/42) | 0.0% [0.0%, 0.0%] (0/42) | 1.00 | 4140 | 2379.2 | 5972.2 / 6454.9 |
| `B1-lossy-compress` | 61.9% [45.2%, 76.2%] (26/42) | 33.3% [16.7%, 50.0%] (14/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.00 | 316 | 483.5 | 2612.0 / 3013.1 |
| `G1-5slot-fidelity` | 95.2% [88.1%, 100.0%] (40/42) | 4.8% [0.0%, 11.9%] (2/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 2.00 | 786 | 695.3 | 2920.5 / 3366.5 |

## 2. Breakdown by Noise Tier (`medium_5k` vs `high_10k`)

### Noise Tier: `medium_5k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Decisive Kept (/2) | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 90.5% [71.4%, 100.0%] (19/21) | 2.00 | 3050.2 | 10312.1 |
| `B0-stuff-edges` | 90.5% [81.0%, 100.0%] (19/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | 2.00 | 3145.4 | 9903.7 |
| `B1-naive-truncate` | 85.7% [71.4%, 95.2%] (18/21) | 9.5% [0.0%, 19.0%] (2/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 2402.5 | 6051.3 |
| `B1-lossy-compress` | 57.1% [33.3%, 76.2%] (12/21) | 38.1% [14.3%, 66.7%] (8/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 485.8 | 2648.5 |
| `G1-5slot-fidelity` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | 2.00 | 701.8 | 2915.2 |

### Noise Tier: `high_10k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Decisive Kept (/2) | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 5419.6 | 10606.1 |
| `B0-stuff-edges` | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 5513.5 | 9906.8 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 2355.9 | 5893.1 |
| `B1-lossy-compress` | 66.7% [38.1%, 85.7%] (14/21) | 28.6% [9.5%, 57.1%] (6/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 481.2 | 2575.6 |
| `G1-5slot-fidelity` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 2.00 | 688.8 | 2925.8 |

## 3. Paired Deltas (Domain-Clustered Bootstrap 95% CI)

### `G1-5slot-fidelity_minus_B0-stuff-middle`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +7.1 | [+0.0, +16.7] |
| `trap_or_condition_loss` | -4.8 | [-9.5, +0.0] |
| `source_citation_exact` | +2.4 | [+0.0, +7.1] |
| `format_error` | -2.4 | [-7.1, +0.0] |

### `G1-5slot-fidelity_minus_B0-stuff-edges`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +2.4 | [+0.0, +7.1] |
| `trap_or_condition_loss` | +2.4 | [+0.0, +7.1] |
| `source_citation_exact` | +0.0 | [+0.0, +0.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B1-naive-truncate`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +52.4 | [+42.9, +59.5] |
| `trap_or_condition_loss` | -50.0 | [-57.1, -42.9] |
| `source_citation_exact` | +47.6 | [+42.9, +50.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B1-lossy-compress`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +33.3 | [+21.4, +50.0] |
| `trap_or_condition_loss` | -28.6 | [-45.2, -14.3] |
| `source_citation_exact` | +97.6 | [+92.9, +100.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |
