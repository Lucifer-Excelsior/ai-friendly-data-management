# exp-memory-01 Run Report (`dev_b1_k4`)

- Split: `dev` (10 sequences × 7 checkpoints)
- Dataset SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`
- Mode: `ollama` | Model: `qwen3.6:35b-a3b` | Prompt: `exp-memory-01-prompt-v1.0`
- Decoding: `temperature=0.0`, `seeds=[42]`, `top_k=4`, `max_context_chars=2400`
- Executed at: `2026-12-28T14:27:32Z` | Wall clock: `99.4s`

## Primary Behavioral & Retrieval Metrics (Point Estimate [95% Sequence-Clustered Bootstrap CI])

| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ | Stale Rule ↓ | False Promotion ↓ | Del. Retrieval Residual ↓ | Del. Behavioral Residual ↓ | Abstention ↑ | Source Acc ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1` | 100.0% [100.0%, 100.0%] (30/30) | 60.0% [30.0%, 90.0%] (6/10) | 0.0% [0.0%, 0.0%] (0/20) | 0.0% [0.0%, 0.0%] (0/20) | 90.0% [70.0%, 100.0%] (9/10) | 30.0% [0.0%, 60.0%] (3/10) | 70.0% [60.0%, 82.5%] (28/40) | 82.9% [77.1%, 90.0%] (58/70) | 0.0% [0.0%, 0.0%] (0/70) |

## Token, Latency & Index Maintenance Cost

| Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 E2E Latency (ms) | Avg Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- |
| `B1` | 372.31 | 68.39 | 440.7 | 2811.25 | 3160.05 | 0.1233 |
