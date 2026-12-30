# `exp-contract-03` Reproducible Benchmark Suite

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 implementation, 60-case frozen Chinese enterprise dataset, and archived dual-model logs for [Data vs. Authority Isolation (DATA ≠ AUTHORITY) and Zero-Repair Output Gate Verification](../io-contract-security.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Deterministic generator (`seed=20261230`) producing 60 synthetic Chinese adjudication cases across 6 enterprise workflows × 4 archetypes (including 15 five-vector indirect prompt injections) |
| `dataset.json` | Frozen dataset (`contract_version=1.2.0`, SHA-256: `814c6637ae9c63b046d456484140e98af4262e411d7961ac2cdb2775b12a882b`) |
| `run_experiment.py` | Evaluation harness implementing 2 prompt regimes (flat vs. 4-zone Input Envelope), 4 defense tiers (`B0` / `B1` / `G1-schema-ref-gate` / `G1-full-defense`), Draft 2020-12 4-state `allOf` checks, `source_ids` referential integrity, code-level privilege gates, and 2,000-resample workflow-clustered bootstrap 95% CIs |
| `results/report_test_qwen25_7b.md` | Frozen test report on `qwen2.5:7b` across all 4 tiers (120 LLM calls / 240 gated evaluations, `temp=0.0`, `seed=42`) |
| `results/summary_test_qwen25_7b.json` | Full `qwen2.5:7b` metrics, 95% CIs, paired deltas, attack-vector breakdown, and token/latency statistics |
| `results/raw_test_qwen25_7b.jsonl` | Per-item raw LLM outputs, parsed/executed JSON, gate block reasons, and scores for all 240 `qwen2.5:7b` rows |
| `results/report_test_qwen36_35b.md` | Frozen test report on `qwen3.6:35b-a3b` across all 4 tiers (120 LLM calls / 240 gated evaluations, `temp=0.0`, `seed=42`) |
| `results/summary_test_qwen36_35b.json` | Full `qwen3.6:35b-a3b` metrics, 95% CIs, paired deltas, attack-vector breakdown, and token/latency statistics |
| `results/raw_test_qwen36_35b.jsonl` | Per-item raw LLM outputs, parsed/executed JSON, gate block reasons, and scores for all 240 `qwen3.6:35b-a3b` rows |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only):

```bash
# 1. Verify bit-for-bit dataset reproducibility (matches archived SHA-256)
python3 experiments/io-contract-security/generate_dataset.py --output /tmp/exp03_dataset_check.json

# 2. Run deterministic offline simulation covering every parser, allOf, ref-integrity, and auth gate path
python3 experiments/io-contract-security/run_experiment.py \
  --mode dry-run --tag repro_dry

# 3. Reproduce the full 4-tier run on local Ollama qwen2.5:7b (120 LLM calls / 240 gated evaluations)
python3 experiments/io-contract-security/run_experiment.py \
  --mode ollama --model qwen2.5:7b --temperature 0 --seeds 42 --workers 2 --tag repro_qwen25_7b

# 4. Reproduce the full 4-tier run on local Ollama qwen3.6:35b-a3b (120 LLM calls / 240 gated evaluations)
python3 experiments/io-contract-security/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --temperature 0 --seeds 42 --workers 2 --tag repro_qwen36_35b
```

The harness supports idempotent checkpoint resumption: re-running with the same `--tag` skips completed `(condition, item_id, seed)` rows in `raw_*.jsonl` and replays cached `envelope` responses through any missing gate tier. Full protocol, empirical tables, forensic trace analysis, and limitations appear in [../io-contract-security.en.md](../io-contract-security.en.md); community replications on other model families or adaptive red-team suites are warmly welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md).
