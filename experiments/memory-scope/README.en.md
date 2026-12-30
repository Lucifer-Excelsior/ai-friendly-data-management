# `exp-memory-01` Reproducible Benchmark Suite

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 implementation (v2 shares [`../_shared.py`](../_shared.py)), frozen v1/v2 synthetic datasets, and **4,935 archived local inference calls** (1,575 v1 + 3,360 v2) for [Behavioral Verification of Project-Scoped Memory Governance](../memory-scope.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | v1 English generator (`seed=20261228`): builds 10 dev + 20 test synthetic multi-project sequences across 10 engineering domains (13 events / 7 checkpoints per sequence) |
| `dataset.json` | Frozen v1 English dataset (canonical SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`; file SHA-256: `e2d0d4e91b4ae111172d8fb27abbbe0cdbe7b186f25c68f4bb6fca344b7986ac`) |
| `generate_dataset_zh_v2.py` | v2 natural conversational Chinese generator (`seed=20261230`): strips explicit English prefixes and creates 30 sibling-prefixed synthetic Chinese project pairs (10 dev + 20 test, 15 events incl. 6 distractors / 7 checkpoints) |
| `dataset_zh_v2.json` | Frozen v2 natural Chinese dataset (file SHA-256: `bfaec87f647c8037ea2edf928c16dcb58e078b3134053d9df0375b41f5fabaab`; canonical SHA-256: `edc3a4417ff734a87e204a979218fe379a942c02d0213ff24497c12f3b54ccc7`) |
| `run_experiment.py` | v1 harness: deterministic TF-IDF word + 4-char n-gram cosine vector retrieval, all 8 experimental/ablation/fault conditions, zero-repair JSON parser, and 2,000-resample cluster bootstrap 95% CIs |
| `run_experiment_v2.py` | v2 bilingual/multi-retriever harness: supports `dataset.json` and `dataset_zh_v2.json`, three retrievers (`tfidf`, `bm25`, Ollama `bge-m3` dense cosine + disk cache), matched bilingual prompts (`v2.0-en` / `v2.0-zh`), and JSONL resume |
| `results/summary_dev_dev_b1_k3.json` / `k4.json` | v1 dev-set `top_k` selection summaries and traces for `B1` (140 calls) |
| `results/report_test_test_all8_t0.md` / `raw_*.jsonl` | v1 frozen test report and raw traces across all 8 conditions (`qwen3.6:35b-a3b`, EN TF-IDF, `temp=0.0`, 1,120 calls) |
| `results/report_test_test_p3_s5_t03_r3.md` / `raw_*.jsonl` | v1 stochastic stability report and raw traces (first 5 sequences × `B0`/`B1`/`G1` × 3 seeds at `temp=0.3`, 315 calls) |
| `results/report_v2_en_qwen25_7b_tfidf.md` / `summary_*.json` / `raw_*.jsonl` | v2 English 7B replication (`qwen2.5:7b`, EN `dataset.json`, TF-IDF, `temp=0.0`, 1,120 calls) |
| `results/report_v2_zh_qwen25_7b_bgem3.md` / `summary_*.json` / `raw_*.jsonl` | v2 Chinese 7B dense replication (`qwen2.5:7b`, ZH `dataset_zh_v2.json`, `bge-m3`, `temp=0.0`, 1,120 calls) |
| `results/report_v2_zh_qwen36_35b_bgem3.md` / `summary_*.json` / `raw_*.jsonl` | v2 Chinese 35B dense replication (`qwen3.6:35b-a3b`, ZH `dataset_zh_v2.json`, `bge-m3`, `temp=0.0`, 1,120 calls) |

## Reproducing Locally

Zero third-party Python packages required (Python 3 standard library only):

### v1 English TF-IDF Suite (1,575 Archived Calls)

```bash
# 1. Verify bit-for-bit v1 dataset reproducibility (matches SHA-256)
python3 experiments/memory-scope/generate_dataset.py --output /tmp/dataset_check.json

# 2. Reproduce deterministic v1 retrieval-layer metrics offline (<1 second, no LLM needed)
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode retrieval-only --top-k 3 --tag repro_retrieval

# 3. Reproduce the full v1 8-condition test run (qwen3.6:35b-a3b)
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --top-k 3 --temperature 0 --seeds 42 --workers 3 --tag repro_all8_t0

# 4. Reproduce the v1 3-seed stochastic stability run (temperature=0.3)
python3 experiments/memory-scope/run_experiment.py \
  --split test --max-sequences 5 --mode ollama --model qwen3.6:35b-a3b \
  --conditions B0 B1 G1 --top-k 3 --temperature 0.3 --seeds 101 102 103 \
  --workers 3 --tag repro_p3_s5_t03_r3
```

### v2 Cross-Model, `bge-m3` Dense, and Natural Chinese Suite (3,360 New Calls)

```bash
# 0. Pull local chat and embedding models (requires running Ollama)
ollama pull bge-m3 && ollama pull qwen2.5:7b && ollama pull qwen3.6:35b-a3b

# 1. Verify bit-for-bit v2 Chinese dataset reproducibility (file SHA-256: bfaec87f...)
python3 experiments/memory-scope/generate_dataset_zh_v2.py --output /tmp/dataset_zh_v2_check.json

# 2. Reproduce deterministic v2 Chinese retrieval diagnostics offline (tfidf / bm25, no LLM needed)
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever tfidf \
  --mode retrieval-only --top-k 3 --tag repro_v2_zh_retrieval

# 3. Reproduce v2 English 7B + TF-IDF across all 8 conditions (1,120 calls)
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset.json --split test --retriever tfidf \
  --mode ollama --model qwen2.5:7b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_en_qwen25_7b_tfidf

# 4. Reproduce v2 Chinese 7B + bge-m3 across all 8 conditions (1,120 calls)
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever bge-m3 --embed-model bge-m3 \
  --mode ollama --model qwen2.5:7b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_zh_qwen25_7b_bgem3

# 5. Reproduce v2 Chinese 35B + bge-m3 across all 8 conditions (1,120 calls)
python3 experiments/memory-scope/run_experiment_v2.py \
  --dataset dataset_zh_v2.json --split test --retriever bge-m3 --embed-model bge-m3 \
  --mode ollama --model qwen3.6:35b-a3b --top-k 3 --temperature 0 --seeds 42 \
  --workers 2 --tag repro_v2_zh_qwen36_35b_bgem3
```

Every harness supports automatic checkpoint resumption: re-running with the same `--tag` skips checkpoints already written to `raw_*.jsonl`. See [../memory-scope.en.md](../memory-scope.en.md) for the full protocol, v1/v2 results, failure trace walkthroughs, and limitations, and [../BENCHMARK_SUITE.en.md](../BENCHMARK_SUITE.en.md) for the book-wide suite overview. Pull requests adding replications on additional model families (Llama, DeepSeek, Mistral, commercial APIs) or desensitized production corpora are warmly welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md).
