# `exp-context-04` Reproducible Benchmark Suite

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 implementation, frozen synthetic dataset, and dual-model raw logs for [Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification](../context-budget.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Deterministic generator (`seed=20261230`) building 42 synthetic Chinese multi-document decision tasks across 7 enterprise domains (21 `medium_5k` + 21 `high_10k`) |
| `dataset.json` | Frozen dataset (SHA-256: `15ec7157c8676b89abe9b16eaa00d2256af478d9ea5d4e965c46b3575384f16e`) |
| `run_experiment.py` | Evaluation harness implementing all 5 fair assembly conditions, no-proxy local Ollama calls, strict zero-repair JSON validation, and 2,000-resample domain-clustered bootstrap 95% CIs |
| `results/report_test_qwen36_35b.md` | Full `qwen3.6:35b-a3b` report across 42 tasks × 5 conditions (210 calls, `num_ctx=16384`, `temperature=0.0`, `seed=42`) |
| `results/summary_test_qwen36_35b.json` | Structured summary metrics, noise-tier splits, and paired deltas for the 35B run |
| `results/raw_test_qwen36_35b.jsonl` | Per-call raw outputs, parsed objects, token counts, and latencies for all 210 35B calls |
| `results/report_test_qwen25_7b.md` | Full `qwen2.5:7b` report across 42 tasks × 5 conditions (210 calls, `num_ctx=16384`, `temperature=0.0`, `seed=42`) |
| `results/summary_test_qwen25_7b.json` | Structured summary metrics, noise-tier splits, and paired deltas for the 7B run |
| `results/raw_test_qwen25_7b.jsonl` | Per-call raw outputs, parsed objects, token counts, and latencies for all 210 7B calls |

## Archived Results Snapshot (420 Real Local Calls)

| Model & Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Avg Total Tok | Avg Latency (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 35B · `B0-stuff-middle` | 88.1% (37/42) | 9.5% (4/42) | 97.6% (41/42) | 0.0% (0/42) | 4232.9 | 13907.8 |
| 35B · `B0-stuff-edges` | 92.9% (39/42) | 2.4% (1/42) | 97.6% (41/42) | 0.0% (0/42) | 4330.9 | 13797.3 |
| 35B · `B1-naive-truncate` | 0.0% (0/42) | 100.0% (42/42) | 0.0% (0/42) | 0.0% (0/42) | 1445.3 | 5381.5 |
| 35B · `B1-lossy-compress` | 0.0% (0/42) | 92.9% (39/42) | 0.0% (0/42) | 0.0% (0/42) | 390.4 | 3003.9 |
| **35B · `G1-5slot-fidelity`** | **95.2%** (40/42) | 4.8% (2/42) | **100.0%** (42/42) | **0.0%** (0/42) | **605.3** | **3955.0** |
| 7B · `B0-stuff-middle` | 81.0% (34/42) | 14.3% (6/42) | 88.1% (37/42) | 0.0% (0/42) | 4500.8 | 16694.6 |
| 7B · `B0-stuff-edges` | 50.0% (21/42) | 2.4% (1/42) | 52.4% (22/42) | 45.2% (19/42) | 4608.0 | 16942.3 |
| 7B · `B1-naive-truncate` | 0.0% (0/42) | 0.0% (0/42) | 0.0% (0/42) | 97.6% (41/42) | 1543.8 | 7715.5 |
| 7B · `B1-lossy-compress` | 9.5% (4/42) | 66.7% (28/42) | 0.0% (0/42) | 0.0% (0/42) | 398.9 | 3396.2 |
| **7B · `G1-5slot-fidelity`** | **92.9%** (39/42) | 7.1% (3/42) | **100.0%** (42/42) | **0.0%** (0/42) | **606.2** | **4078.7** |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only, run from the repository root):

```bash
# 1. Verify bit-for-bit dataset reproducibility (matches SHA-256)
python3 experiments/context-budget/generate_dataset.py --output /tmp/exp04_dataset_check.json

# 2. Run the offline assembly and scoring pipeline sanity check (<1s, no LLM needed)
python3 experiments/context-budget/run_experiment.py \
  --mode dry-run --tag repro_dry_run

# 3. Reproduce all 210 local Ollama calls on qwen3.6:35b-a3b
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b \
  --num-ctx 16384 --temperature 0 --seeds 42 --workers 3 --tag repro_qwen36_35b

# 4. Reproduce all 210 local Ollama calls on qwen2.5:7b
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --workers 3 --tag repro_qwen25_7b
```

The harness supports automatic checkpoint resumption: re-running with the same `--tag` skips rows already logged in `raw_*.jsonl`. Community replications across other model families or desensitized corpora are warmly welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md) and the full report in [../context-budget.en.md](../context-budget.en.md).
