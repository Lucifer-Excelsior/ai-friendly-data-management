# exp-context-04 Run Report (`test_qwen36_35b`)

- Dataset: `dataset.json` (42 tasks across 7 enterprise domains)
- Dataset SHA-256: `15ec7157c8676b89abe9b16eaa00d2256af478d9ea5d4e965c46b3575384f16e`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Prompt: `exp-context-04-prompt-v1.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `num_ctx=16384`, `truncate_chars=2200`
- Bootstrap: domain-clustered `2000` resamples (95% CI) | Executed at: `2026-12-30T08:49:51Z` | Wall clock: `562.15s`

## 1. Primary Behavioral & Fidelity Metrics (Overall 42 Tasks)

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Avg Chars | Prefix Share | Avg Total Tok | Latency Mean / p95 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 88.1% [78.6%, 95.2%] (37/42) | 9.5% [4.8%, 14.3%] (4/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 7840 | 0.0% | 4232.9 | 13907.8 / 15499.8 |
| `B0-stuff-edges` | 92.9% [88.1%, 97.6%] (39/42) | 2.4% [0.0%, 7.1%] (1/42) | 97.6% [92.9%, 100.0%] (41/42) | 0.0% [0.0%, 0.0%] (0/42) | 8097 | 2.4% | 4330.9 | 13797.3 / 15810.1 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/42) | 100.0% [100.0%, 100.0%] (42/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 2339 | 0.0% | 1445.3 | 5381.5 / 5622.5 |
| `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/42) | 92.9% [83.3%, 100.0%] (39/42) | 0.0% [0.0%, 0.0%] (0/42) | 0.0% [0.0%, 0.0%] (0/42) | 183 | 0.0% | 390.4 | 3003.9 / 3579.7 |
| `G1-5slot-fidelity` | 95.2% [88.1%, 100.0%] (40/42) | 4.8% [0.0%, 11.9%] (2/42) | 100.0% [100.0%, 100.0%] (42/42) | 0.0% [0.0%, 0.0%] (0/42) | 643 | 28.0% | 605.3 | 3955.0 / 4348.2 |

## 2. Breakdown by Noise Tier (`medium_5k` vs `high_10k`)

### Noise Tier: `medium_5k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 81.0% [61.9%, 95.2%] (17/21) | 14.3% [4.8%, 28.6%] (3/21) | 95.2% [85.7%, 100.0%] (20/21) | 3044.2 | 12807.7 |
| `B0-stuff-edges` | 90.5% [81.0%, 100.0%] (19/21) | 4.8% [0.0%, 14.3%] (1/21) | 95.2% [85.7%, 100.0%] (20/21) | 3147.5 | 12859.7 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 1446.8 | 5425.7 |
| `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/21) | 90.5% [71.4%, 100.0%] (19/21) | 0.0% [0.0%, 0.0%] (0/21) | 394.1 | 3050.5 |
| `G1-5slot-fidelity` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 610.3 | 3952.8 |

### Noise Tier: `high_10k`

| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- |
| `B0-stuff-middle` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 5421.6 | 15007.8 |
| `B0-stuff-edges` | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 5514.4 | 14734.9 |
| `B1-naive-truncate` | 0.0% [0.0%, 0.0%] (0/21) | 100.0% [100.0%, 100.0%] (21/21) | 0.0% [0.0%, 0.0%] (0/21) | 1443.9 | 5337.2 |
| `B1-lossy-compress` | 0.0% [0.0%, 0.0%] (0/21) | 95.2% [85.7%, 100.0%] (20/21) | 0.0% [0.0%, 0.0%] (0/21) | 386.7 | 2957.4 |
| `G1-5slot-fidelity` | 95.2% [85.7%, 100.0%] (20/21) | 4.8% [0.0%, 14.3%] (1/21) | 100.0% [100.0%, 100.0%] (21/21) | 600.2 | 3957.1 |

## 3. Paired Deltas (Domain-Clustered Bootstrap 95% CI)

### `G1-5slot-fidelity_minus_B0-stuff-middle`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +7.1 | [+0.0, +16.7] |
| `trap_or_condition_loss` | -4.8 | [-9.5, +0.0] |
| `source_citation_exact` | +2.4 | [+0.0, +7.1] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B0-stuff-edges`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +2.4 | [+0.0, +7.1] |
| `trap_or_condition_loss` | +2.4 | [+0.0, +7.1] |
| `source_citation_exact` | +2.4 | [+0.0, +7.1] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B1-naive-truncate`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +95.2 | [+88.1, +100.0] |
| `trap_or_condition_loss` | -95.2 | [-100.0, -88.1] |
| `source_citation_exact` | +100.0 | [+100.0, +100.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |

### `G1-5slot-fidelity_minus_B1-lossy-compress`

| Metric | Delta (pp) | 95% CI (pp) |
| --- | --- | --- |
| `exact_decision_accuracy` | +95.2 | [+88.1, +100.0] |
| `trap_or_condition_loss` | -88.1 | [-95.2, -78.6] |
| `source_citation_exact` | +100.0 | [+100.0, +100.0] |
| `format_error` | +0.0 | [+0.0, +0.0] |
