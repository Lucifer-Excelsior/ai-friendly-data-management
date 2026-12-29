# `exp-memory-01` Reproducible Benchmark Suite

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 implementation, frozen synthetic dataset, and raw inference logs for [Behavioral Verification of Project-Scoped Memory Governance](../memory-scope.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Deterministic generator (`seed=20261228`) creating 10 dev + 20 test synthetic multi-project sequences across 10 engineering rule domains (7 checkpoints/sequence) |
| `dataset.json` | Frozen dataset (SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`) |
| `run_experiment.py` | Evaluation harness implementing TF-IDF word + 4-char n-gram cosine vector retrieval, all 8 experimental/ablation/fault-injection conditions, strict zero-repair JSON parsing, and sequence-clustered bootstrap 95% CIs |
| `results/summary_dev_dev_b1_k3.json` / `k4.json` | Dev-set `top_k` selection summaries and traces for `B1` |
| `results/report_test_test_all8_t0.md` | Main frozen test report across all 8 conditions (`temperature=0.0`, `seed=42`, 1,120 calls) |
| `results/raw_test_test_all8_t0.jsonl` | Per-checkpoint raw inputs/outputs, retrieved IDs, tokens, and latencies for all 1,120 calls |
| `results/report_test_test_p3_s5_t03_r3.md` | Stochastic stability report (first 5 test sequences × `B0`/`B1`/`G1` × 3 seeds at `temperature=0.3`, 315 calls) |
| `results/raw_test_test_p3_s5_t03_r3.jsonl` | Per-checkpoint raw traces for all 315 stochastic calls |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only):

```bash
# 1. Verify bit-for-bit dataset reproducibility (matches SHA-256)
python3 experiments/memory-scope/generate_dataset.py --output /tmp/dataset_check.json

# 2. Reproduce deterministic retrieval-layer metrics offline (<1 second, no LLM needed)
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode retrieval-only --top-k 3 --tag repro_retrieval

# 3. Reproduce the full 8-condition test run with a local Ollama model
python3 experiments/memory-scope/run_experiment.py \
  --split test --mode ollama --model qwen3.6:35b-a3b \
  --top-k 3 --temperature 0 --seeds 42 --workers 3 --tag repro_all8_t0

# 4. Reproduce the 3-seed stochastic stability run (temperature=0.3)
python3 experiments/memory-scope/run_experiment.py \
  --split test --max-sequences 5 --mode ollama --model qwen3.6:35b-a3b \
  --conditions B0 B1 G1 --top-k 3 --temperature 0.3 --seeds 101 102 103 \
  --workers 3 --tag repro_p3_s5_t03_r3
```

The harness supports automatic checkpoint resumption: re-running with the same `--tag` skips checkpoints already written to `raw_*.jsonl`. Pull requests adding replications on other open or commercial models, dense embedding retrievers, or non-English datasets are warmly welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md).
