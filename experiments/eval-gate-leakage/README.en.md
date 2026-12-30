# `exp-eval-05` Reproducible Benchmark Suite (v2 Fair-Baseline Edition)

[中文](README.md) · **English**

This directory contains the zero-dependency Python 3 standard-library implementation, frozen Chinese enterprise cluster `v2` dataset, and dual-model raw logs for [Evaluation Decontamination Isolation and Gate-First Change Verification](../eval-gate-leakage.en.md).

## Contents

| Path | Description |
| --- | --- |
| `generate_dataset.py` | Deterministic `v2` generator building 8 synthetic Chinese enterprise clusters (`split_lock_group`), 80 structured knowledge units (10 per cluster, restoring full company names, formal policy titles, and 126–149-char clause length to all `exception_rule` units plus 2 realistic active operational SOPs `qa-checklist` and `routing-sop`), 48 frozen tasks across 4 Chapter 12 strata, plus `E1` verbatim backflow (12), `E2` same-entity paraphrase leaks (12), and `E3` stale `v1.0` ground-truth labels (12) |
| `dataset.json` | Frozen `v2` dataset (SHA-256: `ed82ac0000e38edff6e5894f5d2721be742d6b61251967abd57ea669da2874ab`) |
| `run_experiment.py` | Evaluation harness implementing the Chapter 12 4-layer decontamination gate, `lineage_id` label-sync pre-check, identical `top_k=4` BM25 + `bge-m3` RRF hybrid search across `C0` and `C2` (isolating only 1-hop `exception_refs` binding) vs. `top_k=8` unfiltered `C1`, strict zero-repair JSON parsing, 2,000-resample 8-cluster bootstrap 95% CIs, Chapters 04 & 22 Gate-First adjudication, and `--rescore-only` deterministic replay |
| `results/report_test_v2_qwen25_7b_bgem3.md` | Frozen `v2` test report on `qwen2.5:7b` + `bge-m3` (48 tasks × 5 LLM arms = 240 calls + zero-extra-call `C2-stale-labels` = 288 rows, `temperature=0.0, seed=42`) |
| `results/summary_test_v2_qwen25_7b_bgem3.json` | Structured JSON summary of 4-layer decontamination audit, six-arm metrics, paired deltas, token/latency costs, and release adjudication for 7B (`v2`) |
| `results/raw_test_v2_qwen25_7b_bgem3.jsonl` | All 288 per-task raw outputs, retrieved IDs, leak hits, token counts, and latencies for 7B (`v2`) |
| `results/report_test_v2_qwen36_35b_bgem3.md` | Frozen `v2` test report on `qwen3.6:35b-a3b` + `bge-m3` (240 live LLM calls / 288 evaluated rows, `temperature=0.0, seed=42`) |
| `results/summary_test_v2_qwen36_35b_bgem3.json` | Structured JSON summary of 4-layer decontamination audit, six-arm metrics, paired deltas, token/latency costs, and release adjudication for 35B (`v2`) |
| `results/raw_test_v2_qwen36_35b_bgem3.jsonl` | All 288 per-task raw outputs, retrieved IDs, leak hits, token counts, and latencies for 35B (`v2`) |

## Reproducing Locally

Zero third-party packages required (Python 3 standard library only; run from repository root):

```bash
# 1. Verify bit-for-bit v2 dataset reproducibility (SHA-256 matches ed82ac00...74ab)
python3 experiments/eval-gate-leakage/generate_dataset.py --output /tmp/eval05_v2_dataset_check.json

# 2. Offline dry-run: zero-LLM-cost 4-layer decontamination gate & retrieval diagnostic
python3 experiments/eval-gate-leakage/run_experiment.py --mode dry-run --no-embed
# With local Ollama running bge-m3, omit --no-embed to include dense cosine (>=0.80) audit:
python3 experiments/eval-gate-leakage/run_experiment.py --mode dry-run --embed-model bge-m3

# 3. Reproduce full qwen2.5:7b + bge-m3 v2 sweep (240 live calls / 288 evaluated rows; requires Ollama)
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen2.5:7b --embed-model bge-m3 \
  --temperature 0.0 --seed 42 --workers 2 --tag repro_v2_qwen25_7b_bgem3

# 4. Reproduce full qwen3.6:35b-a3b + bge-m3 v2 sweep (240 live calls / 288 evaluated rows)
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --embed-model bge-m3 \
  --temperature 0.0 --seed 42 --workers 2 --tag repro_v2_qwen36_35b_bgem3

# 5. Deterministic zero-LLM-cost rescore of archived v2 raw JSONL logs (verifies summaries & reports)
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen2.5:7b --embed-model bge-m3 \
  --rescore-only --tag test_v2_qwen25_7b_bgem3
python3 experiments/eval-gate-leakage/run_experiment.py \
  --mode ollama --model qwen3.6:35b-a3b --embed-model bge-m3 \
  --rescore-only --tag test_v2_qwen36_35b_bgem3
```

The harness includes automatic JSONL checkpoint resumption and on-disk `bge-m3` embedding caching: re-running with the same `--tag` skips already recorded rows, and `--rescore-only` deterministically re-evaluates existing `raw_<tag>.jsonl` files without re-sampling any LLM output. Legacy `v1` result artifacts were removed after the `v2` fairness upgrade. See [../eval-gate-leakage.en.md](../eval-gate-leakage.en.md) for full hypotheses, `v2` fairness methodology disclosures, dual-model tables, raw-trace forensics, and scope boundaries; pull requests adding cross-model or desensitized enterprise replications are welcome under [CONTRIBUTING.md](../../CONTRIBUTING.md).
