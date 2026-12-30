# `exp-rag-02` Reproducible Benchmark Suite

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 implementation, frozen synthetic Chinese enterprise handbook dataset, and dual-model raw logs for [Chinese Semantic Structure, Exception Binding, and Pre-Filtered Hybrid RAG Verification](../rag-structure.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Deterministic generator (`seed=20261230`) producing 6 synthetic Chinese enterprise handbooks (49 structured units incl. superseded tables and 6 role-restricted confidential annexes), 12 dev queries, and 48 frozen test queries |
| `dataset.json` | Frozen dataset (SHA-256: `baea8dd8e434d35a7e960986828c4c7af8fa1a7c51e7613777e5cfb5ff903095`) |
| `run_experiment.py` | Evaluation harness implementing fixed-length (`260/40`) vs. structured-unit retrieval, pre-retrieval hard metadata filtering, `bge-m3` dense and bilingual BM25 RRF hybrid search, strict zero-repair JSON parsing, and family-clustered bootstrap 95% CIs |
| `results/report_test_qwen36_35b_bgem3.md` | Frozen test report on `qwen3.6:35b-a3b` + `bge-m3` (48 queries × 5 arms = 240 calls, `temperature=0.0`, `seed=42`) |
| `results/summary_test_qwen36_35b_bgem3.json` | Structured JSON summary of metrics, tokens, latencies, and paired deltas for the 35B run |
| `results/raw_test_qwen36_35b_bgem3.jsonl` | Per-query raw prompts/outputs, retrieved IDs, tokens, and latencies for all 240 calls on 35B |
| `results/report_test_qwen25_7b_bgem3.md` | Frozen test report on `qwen2.5:7b` + `bge-m3` (48 queries × 5 arms = 240 calls, `temperature=0.0`, `seed=42`) |
| `results/summary_test_qwen25_7b_bgem3.json` | Structured JSON summary of metrics, tokens, latencies, and paired deltas for the 7B run |
| `results/raw_test_qwen25_7b_bgem3.jsonl` | Per-query raw prompts/outputs, retrieved IDs, tokens, and latencies for all 240 calls on 7B |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only; run from repository root):

```bash
# 1. Verify bit-for-bit dataset reproducibility (matches SHA-256)
python3 experiments/rag-structure/generate_dataset.py --output /tmp/rag_dataset_check.json

# 2. Reproduce retrieval-layer hard filtering offline (BM25 only, <1 second, no Ollama needed)
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode retrieval-only --retriever bm25 --top-k 4 --tag repro_retrieval_bm25

# 3. Reproduce the full 5-condition test run on qwen3.6:35b-a3b + bge-m3 (requires local Ollama)
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --retriever bge-m3 --embed-model bge-m3 \
  --top-k 4 --temperature 0 --seeds 42 --workers 2 --tag repro_qwen36_35b_bgem3

# 4. Reproduce the full 5-condition test run on qwen2.5:7b + bge-m3
python3 experiments/rag-structure/run_experiment.py \
  --split test --mode ollama --model qwen2.5:7b \
  --retriever bge-m3 --embed-model bge-m3 \
  --top-k 4 --temperature 0 --seeds 42 --workers 2 --tag repro_qwen25_7b_bgem3
```

The harness supports automatic checkpoint resumption and on-disk embedding caching: re-running with the same `--tag` skips queries already recorded in `raw_*.jsonl`. See [../rag-structure.en.md](../rag-structure.en.md) for full hypotheses, dual-model analysis, trace forensics, and scope boundaries; pull requests adding cross-model or desensitized production replications are welcome under [CONTRIBUTING.md](../../CONTRIBUTING.md).
