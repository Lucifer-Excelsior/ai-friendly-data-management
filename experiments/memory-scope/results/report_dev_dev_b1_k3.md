# exp-memory-01 Run Report (`dev_b1_k3`)

- Split: `dev` (10 sequences × 7 checkpoints)
- Dataset SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Prompt: `exp-memory-01-prompt-v1.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `top_k=3`, `max_context_chars=2400`
- Executed at: `2026-12-28T14:25:53Z` | Wall clock: `91.7s`

## Primary Behavioral & Retrieval Metrics (Point Estimate [95% Sequence-Clustered Bootstrap CI])

| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ | Stale Rule ↓ | False Promotion ↓ | Del. Retrieval Residual ↓ | Del. Behavioral Residual ↓ | Abstention ↑ | Source Acc ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1` | 96.7% [90.0%, 100.0%] (29/30) | 50.0% [20.0%, 80.0%] (5/10) | 5.0% [0.0%, 15.0%] (1/20) | 0.0% [0.0%, 0.0%] (0/20) | 70.0% [40.0%, 100.0%] (7/10) | 30.0% [0.0%, 60.0%] (3/10) | 70.0% [55.0%, 82.5%] (28/40) | 81.4% [72.9%, 88.6%] (57/70) | 0.0% [0.0%, 0.0%] (0/70) |

## Token, Latency & Index Maintenance Cost

| Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 E2E Latency (ms) | Avg Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- |
| `B1` | 348.57 | 67.86 | 416.43 | 2593.12 | 2899.83 | 0.1227 |
