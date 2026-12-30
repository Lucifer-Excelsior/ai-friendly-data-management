# exp-context-04 Run Report (`test_qwen25_7b`)

- Dataset: `dataset.json` (42 tasks across 7 enterprise domains)
- Dataset SHA-256: `15ec7157c8676b89abe9b16eaa00d2256af478d9ea5d4e965c46b3575384f16e`
- Mode: `ollama` | Model: `qwen2.5:7b` | Prompt: `exp-context-04-prompt-v1.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `num_ctx=16384`, `truncate_chars=2200`
- Bootstrap: domain-clustered `2000` resamples (95% CI) | Executed at: `2026-12-30T09:01:17Z` | Wall clock: `685.14s`

## 1. Primary Behavioral & Fidelity Metrics (Overall 42 Tasks)

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Avg Chars | Prefix Share | Avg Total Tok | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [66.7%, 95.2%] (34/42) | 14.3% [4.8%, 23.8%] (6/42) | 88.1% [78.6%, 95.2%] (37/42) | 0.0% [0.0%, 0.0%] (0/42) | 7840 | 0.0% | 4500.8 | 16694.6 / 20398.6 |
| `B0-stuff-edges` | 50.0% [38.1%, 59.5%] (21/42) | 2.4% [0.0%, 7.1%] (1/42) | 52.4% [45.2%, 59.5%] (22/42) | 45.2% [40.5%, 50.0%] (19/42) | 8097 | 2.4% | 4608.0 | 16942.3 / 19268.5 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 97.6% [92.9%, 100.0%] (41/42) | 2339 | 0.0% | 1543.8 | 7715.5 / 9499.0 |
| `B1-lossy-compress` | 9.5% [2.4%, 14.3%] (4/42) | 66.7% [54.8%, 76.2%] (28/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 183 | 0.0% | 398.9 | 3396.2 / 3780.7 |
| `G1-5slot-fidelity` | 92.9% [83.3%, 100.0%] (39/42) | 7.1% [0.0%, 16.7%] (3/42) | 100.0% [100.0%, 100.0%] (42/42) | 0.0% [0.0%, 0.0%] (0/42) | 643 | 28.0% | 606.2 | 4078.7 / 4536.6 |

## 2. Breakdown by Noise Tier (`medium_5k` vs `high_10k`)

### Noise Tier: `medium_5k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 23.8%] (3/21) | 90.5% [76.2%, 100.0%] (19/21) | 3224.7 | 14932.5 |
| `B0-stuff-edges` | 85.7% [66.7%, 100.0%] (18/21) | 4.8% [0.0%, 14.3%] (1/21) | 90.5% [81.0%, 100.0%] (19/21) | 3325.1 | 15409.0 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 1546.8 | 7769.3 |
| `B1-lossy-compress` | 4.8% [0.0%, 14.3%] (1/21) | 61.9% [38.1%, 85.7%] (13/21) | 0.0% [0.0%, 0.0%] (0/21) | 400.4 | 3445.7 |
| `G1-5slot-fidelity` | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 609.8 | 4052.2 |

### Noise Tier: `high_10k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 85.7% [71.4%, 95.2%] (18/21) | 5776.9 | 18456.7 |
| `B0-stuff-edges` | 14.3% [4.8%, 28.6%] (3/21) | 0.0% [0.0%, 0.0%] (0/21) | 14.3% [4.8%, 28.6%] (3/21) | 5890.9 | 18475.6 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 0.0% [0.0%, 0.0%] (0/21) | 1540.7 | 7661.7 |
| `B1-lossy-compress` | 14.3% [4.8%, 28.6%] (3/21) | 71.4% [52.4%, 90.5%] (15/21) | 0.0% [0.0%, 0.0%] (0/21) | 397.5 | 3346.6 |
| `G1-5slot-fidelity` | 85.7% [66.7%, 100.0%] (18/21) | 14.3% [0.0%, 33.3%] (3/21) | 100.0% [100.0%, 100.0%] (21/21) | 602.6 | 4105.3 |

## 3. Paired Deltas (Domain-Clustered Bootstrap 95% CI)

### `G1-5slot-fidelity_minus_B0-stuff-middle`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +11.9 | [+0.0, +23.8] |
| `trap_or_condition_loss` | -7.1 | [-19.0, +4.8] |
| `source_citation_exact` | +11.9 | [+4.8, +21.4] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B0-stuff-edges`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +42.9 | [+31.0, +59.5] |
| `trap_or_condition_loss` | +4.8 | [-4.8, +16.7] |
| `source_citation_exact` | +47.6 | [+40.5, +54.8] |
| `format_error` | -45.2 | [-50.0, -40.5] |

### `G1-5slot-fidelity_minus_B1-naive-truncate`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +92.9 | [+83.3, +100.0] |
| `trap_or_condition_loss` | +7.1 | [+0.0, +16.7] |
| `source_citation_exact` | +100.0 | [+100.0, +100.0] |
| `format_error` | -97.6 | [-100.0, -92.9] |

### `G1-5slot-fidelity_minus_B1-lossy-compress`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +83.3 | [+69.0, +95.2] |
| `trap_or_condition_loss` | -59.5 | [-73.8, -45.2] |
| `source_citation_exact` | +100.0 | [+100.0, +100.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |
