# exp-context-04 v2 Run Report (`test_v2_qwen25_7b`)

- Dataset: `dataset.json` (42 tasks across 7 enterprise domains, zero pre-written cheat sheets)
- Dataset SHA-256: `5532f0cbc74f77861821efaeeb5016b8cc9b2e8b82aef04edce5cdd77f9449ce`
- Mode: `ollama` | Model: `qwen2.5:7b` | Lossy Summarizer: `qwen2.5:7b` | Prompt: `exp-context-04-prompt-v2.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `num_ctx=16384`, `truncate_chars=4000`
- Bootstrap: domain-clustered `2000` resamples (95% CI) | Executed at: `2026-12-30T15:45:16Z` | Wall clock: `819.75s`
- KV-Cache Scope Note: `Single-turn benchmark: STATIC_RULE_PREFIX (~120 tokens) is below real cloud provider KV-cache minimums (e.g., 1,024 tokens); metrics isolate context filtering, token economy, and decision fidelity, not production KV-cache billing discounts.`

## 1. Primary Behavioral & Fidelity Metrics (Overall 42 Tasks)

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Decisive Kept (/2) | Avg Chars | Avg Total Tok (Decision) | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 78.6% [64.3%, 95.2%] (33/42) | 16.7% [4.8%, 31.0%] (7/42) | 88.1% [78.6%, 95.2%] (37/42) | 0.0% [0.0%, 0.0%] (0/42) | 2.00 | 7840 | 4500.3 | 11909.5 / 13493.6 |
| `B0-stuff-edges` | 47.6% [35.7%, 57.1%] (20/42) | 2.4% [0.0%, 7.1%] (1/42) | 50.0% [42.9%, 57.1%] (21/42) | 47.6% [42.9%, 50.0%] (20/42) | 2.00 | 8097 | 4608.2 | 14049.6 / 15584.3 |
| `B1-naive-truncate` | 16.7% [9.5%, 23.8%] (7/42) | 2.4% [0.0%, 7.1%] (1/42) | 16.7% [16.7%, 16.7%] (7/42) | 78.6% [73.8%, 83.3%] (33/42) | 1.00 | 4140 | 2530.3 | 7376.8 / 8058.4 |
| `B1-lossy-compress` | 59.5% [47.6%, 71.4%] (25/42) | 28.6% [16.7%, 40.5%] (12/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.00 | 316 | 490.7 | 2575.6 / 2985.1 |
| `G1-5slot-fidelity` | 76.2% [61.9%, 90.5%] (32/42) | 11.9% [2.4%, 23.8%] (5/42) | 85.7% [78.6%, 92.9%] (36/42) | 7.1% [0.0%, 16.7%] (3/42) | 2.00 | 786 | 703.3 | 3080.6 / 3542.6 |

## 2. Breakdown by Noise Tier (`medium_5k` vs `high_10k`)

### Noise Tier: `medium_5k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Decisive Kept (/2) | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 23.8%] (3/21) | 90.5% [76.2%, 100.0%] (19/21) | 2.00 | 3225.1 | 11691.6 |
| `B0-stuff-edges` | 85.7% [66.7%, 100.0%] (18/21) | 4.8% [0.0%, 14.3%] (1/21) | 90.5% [81.0%, 100.0%] (19/21) | 2.00 | 3326.2 | 14082.9 |
| `B1-naive-truncate` | 28.6% [19.0%, 33.3%] (6/21) | 4.8% [0.0%, 14.3%] (1/21) | 33.3% [33.3%, 33.3%] (7/21) | 2.00 | 2527.2 | 7462.1 |
| `B1-lossy-compress` | 61.9% [47.6%, 76.2%] (13/21) | 23.8% [9.5%, 42.9%] (5/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 493.2 | 2643.9 |
| `G1-5slot-fidelity` | 81.0% [61.9%, 95.2%] (17/21) | 4.8% [0.0%, 14.3%] (1/21) | 85.7% [71.4%, 95.2%] (18/21) | 2.00 | 709.0 | 3070.4 |

### Noise Tier: `high_10k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Decisive Kept (/2) | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 76.2% [52.4%, 95.2%] (16/21) | 19.0% [4.8%, 38.1%] (4/21) | 85.7% [71.4%, 95.2%] (18/21) | 2.00 | 5775.5 | 12127.4 |
| `B0-stuff-edges` | 9.5% [0.0%, 23.8%] (2/21) | 0.0% [0.0%, 0.0%] (0/21) | 9.5% [0.0%, 23.8%] (2/21) | 2.00 | 5890.2 | 14016.4 |
| `B1-naive-truncate` | 4.8% [0.0%, 14.3%] (1/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 2533.4 | 7291.4 |
| `B1-lossy-compress` | 57.1% [38.1%, 66.7%] (12/21) | 33.3% [19.0%, 47.6%] (7/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.00 | 488.2 | 2507.3 |
| `G1-5slot-fidelity` | 71.4% [42.9%, 90.5%] (15/21) | 19.0% [4.8%, 38.1%] (4/21) | 85.7% [71.4%, 95.2%] (18/21) | 2.00 | 697.5 | 3090.8 |

## 3. Paired Deltas (Domain-Clustered Bootstrap 95% CI)

### `G1-5slot-fidelity_minus_B0-stuff-middle`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | -2.4 | [-14.3, +16.7] |
| `trap_or_condition_loss` | -4.8 | [-21.4, +9.5] |
| `source_citation_exact` | -2.4 | [-11.9, +7.1] |
| `format_error` | +7.1 | [+0.0, +16.7] |

### `G1-5slot-fidelity_minus_B0-stuff-edges`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +28.6 | [+14.3, +40.5] |
| `trap_or_condition_loss` | +9.5 | [+2.4, +19.0] |
| `source_citation_exact` | +35.7 | [+26.2, +45.2] |
| `format_error` | -40.5 | [-47.6, -31.0] |

### `G1-5slot-fidelity_minus_B1-naive-truncate`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +59.5 | [+47.6, +71.4] |
| `trap_or_condition_loss` | +9.5 | [+2.4, +19.0] |
| `source_citation_exact` | +69.0 | [+61.9, +76.2] |
| `format_error` | -71.4 | [-78.6, -61.9] |

### `G1-5slot-fidelity_minus_B1-lossy-compress`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +16.7 | [+9.5, +23.8] |
| `trap_or_condition_loss` | -16.7 | [-31.0, -2.4] |
| `source_citation_exact` | +85.7 | [+78.6, +92.9] |
| `format_error` | +7.1 | [+0.0, +16.7] |
