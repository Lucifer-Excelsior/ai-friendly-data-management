# `exp-context-04` Reproducible Benchmark Suite (Clean v2)

[中文](README.md) · **English**

This directory holds the zero-dependency Python 3 implementation, clean v2 frozen dataset, archived online generic-summary cache, and 462-call dual-model logs for [Context Positioning, Five-Slot Budgeting, and Fidelity Compression Verification](../context-budget.en.md).

## v2 Scientific Integrity Highlights

- Stripped all 126 lines of pre-written `u1_comp`/`u2_comp` cheat sheets (including 8 arithmetic-leaked items in v1) and hand-crafted `lossy_summary` from `generate_dataset.py` and `dataset.json`, and cleaned 4 case-specific phrases from `u1_full`/`u2_full`.
- `G1-5slot-fidelity` executes purely at runtime via deterministic rule-based extraction `fidelity_extract_unit(u)` over `u["text"]` alone (zero question access).
- `B1-lossy-compress` executes genuine online generic LLM summarization via `qwen2.5:7b` (`temperature=0.0`, `seed=42`, zero question access), archived in `results/lossy_summary_cache_v2.json` (42 calls averaging `4,350.7` total tokens and `7,742.5 ms`).
- `B1-naive-truncate` uses fair `truncate_chars=4000` so both decisive units survive on `medium_5k` (`2.00/2`) and are cut off on `high_10k` (`0.00/2`).
- Explicitly discloses KV-Cache scope: `STATIC_RULE_PREFIX` (~120 tokens) is below real cloud provider prompt-caching minimums (e.g., `1,024` tokens); metrics isolate noise filtering, token economy, and decision fidelity rather than live KV-cache billing discounts.

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Clean v2 deterministic generator (`seed=20261230`) building 42 synthetic Chinese multi-document decision tasks across 7 domains (21 `medium_5k` + 21 `high_10k`) |
| `dataset.json` | Clean v2 frozen dataset (SHA-256: `5532f0cbc74f77861821efaeeb5016b8cc9b2e8b82aef04edce5cdd77f9449ce`) |
| `run_experiment.py` | v2 harness implementing runtime fidelity extraction, online generic LLM summarization, fair `4,000`-char truncation, no-proxy Ollama calls, strict zero-repair JSON validation, and 2,000-resample domain-clustered bootstrap 95% CIs |
| `results/lossy_summary_cache_v2.json` | Archived 42 real online `qwen2.5:7b` generic summaries for `B1-lossy-compress` (avg `4,230.2` prompt + `120.5` completion = `4,350.7` tokens, `7,742.5 ms`) |
| `results/report_test_v2_qwen36_35b.md` | Full `qwen3.6:35b-a3b` v2 report across 42 tasks × 5 conditions (210 decision calls, `num_ctx=16384`, `temperature=0.0`, `seed=42`, `truncate_chars=4000`) |
| `results/summary_test_v2_qwen36_35b.json` | Structured summary metrics, noise-tier splits, and paired deltas for the 35B v2 run |
| `results/raw_test_v2_qwen36_35b.jsonl` | Per-call raw outputs, parsed objects, token counts, and latencies for all 210 35B v2 decision calls |
| `results/report_test_v2_qwen25_7b.md` | Full `qwen2.5:7b` v2 report across 42 tasks × 5 conditions (210 decision calls, `num_ctx=16384`, `temperature=0.0`, `seed=42`, `truncate_chars=4000`) |
| `results/summary_test_v2_qwen25_7b.json` | Structured summary metrics, noise-tier splits, and paired deltas for the 7B v2 run |
| `results/raw_test_v2_qwen25_7b.jsonl` | Per-call raw outputs, parsed objects, token counts, and latencies for all 210 7B v2 decision calls |

## Archived Results Snapshot (462 Real Local Calls)

Includes 42 real online generic LLM summarization calls plus 420 dual-model decision calls (parentheses on `B1-lossy-compress` show end-to-end compress + decide totals):

| Model & Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Decision Tok (E2E) | Decision Lat (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| 35B · `B0-stuff-middle` | 88.1% (37/42) | 9.5% (4/42) | 95.2% (40/42) | 2.4% (1/42) | 4234.9 | 10459.1 |
| 35B · `B0-stuff-edges` | 92.9% (39/42) | 2.4% (1/42) | 97.6% (41/42) | 0.0% (0/42) | 4329.4 | 9905.3 |
| 35B · `B1-naive-truncate` | 42.9% (18/42) | 54.8% (23/42) | 50.0% (21/42) | 0.0% (0/42) | 2379.2 | 5972.2 |
| 35B · `B1-lossy-compress` | 61.9% (26/42) | 33.3% (14/42) | 0.0% (0/42) | 0.0% (0/42) | 483.5 (4834.2) | 2612.0 (10354.5) |
| **35B · `G1-5slot-fidelity`** | **95.2%** (40/42) | 4.8% (2/42) | **97.6%** (41/42) | **0.0%** (0/42) | **695.3** | **2920.5** |
| 7B · `B0-stuff-middle` | 78.6% (33/42) | 16.7% (7/42) | 88.1% (37/42) | 0.0% (0/42) | 4500.3 | 11909.5 |
| 7B · `B0-stuff-edges` | 47.6% (20/42) | 2.4% (1/42) | 50.0% (21/42) | 47.6% (20/42) | 4608.2 | 14049.6 |
| 7B · `B1-naive-truncate` | 16.7% (7/42) | 2.4% (1/42) | 16.7% (7/42) | 78.6% (33/42) | 2530.3 | 7376.8 |
| 7B · `B1-lossy-compress` | 59.5% (25/42) | 28.6% (12/42) | 0.0% (0/42) | 0.0% (0/42) | 490.7 (4841.4) | 2575.6 (10318.1) |
| **7B · `G1-5slot-fidelity`** | **76.2%** (32/42) | 11.9% (5/42) | **85.7%** (36/42) | 7.1% (3/42) | **703.3** | **3080.6** |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only, run from the repository root):

```bash
# 1. Verify bit-for-bit v2 dataset reproducibility (SHA-256: 5532f0cb...)
python3 experiments/context-budget/generate_dataset.py --output /tmp/exp04_v2_dataset_check.json

# 2. Run the offline assembly and scoring pipeline sanity check (<1s, no LLM needed)
python3 experiments/context-budget/run_experiment.py \
  --mode dry-run --truncate-chars 4000 --tag repro_v2_dry_run

# 3. Reproduce qwen2.5:7b (first run also generates the 42-call online summary cache)
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen2.5:7b --summarizer-model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --truncate-chars 4000 --workers 3 --tag repro_v2_qwen25_7b

# 4. Reproduce all 210 local Ollama decision calls on qwen3.6:35b-a3b (reuses summary cache)
python3 experiments/context-budget/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --summarizer-model qwen2.5:7b \
  --num-ctx 16384 --temperature 0 --seeds 42 --truncate-chars 4000 --workers 3 --tag repro_v2_qwen36_35b
```

The harness supports automatic checkpoint resumption and summary-cache reuse: re-running with the same `--tag` skips rows already logged in `raw_*.jsonl`. Community replications across other model families or desensitized corpora are warmly welcome—see [CONTRIBUTING.md](../../CONTRIBUTING.md) and the full report in [../context-budget.en.md](../context-budget.en.md).
