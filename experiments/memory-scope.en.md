---
id: exp-memory-01
title: Behavioral Verification of Project-Scoped Memory Governance
kind: experiment
status: reviewed
version: "0.9.0-rc2"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers: ["Lucifer-Excelsior"]
related_chapters:
  - ch-01
  - ch-04
  - ch-18
  - ch-19
  - ch-20
  - ch-23
sources: []
---

# Behavioral Verification of Project-Scoped Memory Governance

[中文](memory-scope.md) · **English**

> `exp-memory-01` · **v0.9.0-rc2 Chief-Editor Reviewed Candidate** (v1 + v2 dual-model, dual-retriever, bilingual sweep completed). Across local `qwen3.6:35b-a3b` and `qwen2.5:7b`, the benchmark now archives **4,935 real inference calls** (1,575 v1 English TF-IDF calls + 3,360 v2 cross-model and Chinese `bge-m3` calls), with full zero-dependency code and raw JSONL traces. Results remain bounded to synthetic corpora and two local Qwen-family models; do not extrapolate them directly across all model families or production workloads.  
> Related: [Suite Overview](BENCHMARK_SUITE.en.md) · [Chapter 01 §1.7](../book/ch-01.en.md) · [Reproducible Suite & Logs](memory-scope/README.en.md) · [Memory Entry Template](../templates/memory-entry.en.md) · [Static Update Comparison](../examples/memory-update/README.md) · Scenario inspired by [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490).

## 1. Research Question and Targeted Hypotheses

System prompts alone cannot police flat vector memory; pre-retrieval data-layer controls form the real first line of defense. A common baseline for enterprise agents stores raw conversation turns in a vector index. Before each call, the system retrieves top-k chunks by similarity and relies on the system prompt to enforce project boundaries and user deletions.

This experiment holds the event sequence, model, system prompt, and underlying retriever constant. It adds only four data-layer controls before retrieval: **project scope isolation**, **separating confirmed from unconfirmed entries**, **active version filtering**, and **clearing superseded versions on deletion**. We measure three concrete questions:
- How much do these four controls reduce erroneous memory usage?
- How do they change token spend, end-to-end latency, and indexing overhead?
- Where does a capable model compensate on its own even when a control is disabled?

The design directly evaluates hypotheses **H1** (scope filtering), **H2** (versioning and replacement chains), and **H3** (task-scoped supply cost) from [Chapter 01 §1.9](../book/ch-01.en.md). It also isolates confirmation filtering and full-chain deletion in separate ablations so each control's effect stands out clearly.

## 2. Experimental Conditions and Fairness Rules

A fair benchmark never handicaps baselines to inflate governance gains. All eight conditions share the identical event stream, identical LLM, identical line format (`- [<event_id>] <text>`), and a strict zero-repair JSON parser. Every condition also receives the identical system prompt (`exp-memory-01-prompt-v1.0`). That prompt equally instructs every group not to transfer rules across projects, not to treat logs or guesses as confirmed rules, and to obey corrections and deletions.

| Condition | Mechanism | Handling of Explicit Deletion (`E7`) | Role |
| --- | --- | --- | --- |
| `B0` | Raw session history: chronological transcript within a 2,400-character budget (sufficient to retain all 13 events without truncation) | Keeps `E7` intact at the end of the transcript for the model to read and obey | Strong full-context baseline (no external retrieval) |
| `B1` | Flat vector memory: indexes all events as unstructured text in a deterministic TF-IDF word + 4-char n-gram cosine index; retrieves top-k (`top_k` tuned on dev set) | Deletes the single top-matching prior chunk by similarity and also indexes the `E7` deletion utterance | Standard ungoverned RAG memory baseline |
| `G1` | Governed retrieval: identical retriever and `top_k` as `B1`, with mandatory pre-retrieval filtering on `project_id`, `evidence_state == "confirmed"`, `status == "active"`, and deletion state | Marks the entire rule chain (including `superseded` versions) `deleted` and synchronously purges all versions from the active index | Full data-layer governance |
| `G1-no-scope` | Disables project scope filtering in `G1`; all other controls intact | Same as `G1` | Ablation (tests H1) |
| `G1-no-confirm` | Disables confirmation filtering in `G1`, allowing `observed_log` and `inferred` records into active retrieval | Same as `G1` | Ablation (tests separating confirmed from unconfirmed entries) |
| `G1-no-version` | Disables version filtering in `G1`, allowing `superseded` versions to remain retrievable alongside `active` | Same as `G1` | Ablation (tests H2) |
| `G1-no-delete-prop` | On `E7`, removes only the latest `active` version (`E2`) without clearing superseded ancestor `E1` (reverting `E1` to active) | Deletes latest version only; leaves superseded version active | Ablation (tests clearing superseded versions on deletion) |
| `F1-stale-index` | **Fault-injection diagnostic (not a normal baseline)**: marks the entire rule chain `deleted` in primary storage while deliberately leaving the derived vector index unpurged | Source deleted, derived index stale | Isolates source-vs-index desynchronization risk |

Schema mapping note: the internal status value `confirmed` in the experiment code and logs maps directly to `evidence_state: verified` in the [Memory Entry Template](../templates/memory-entry.en.md) and Chapters [19](../book/ch-19.en.md)–[20](../book/ch-20.en.md).

## 3. Sequence Structure and Strict Output Contract

Each synthetic sequence contains 13 events designed to test rule creation, correction, cross-project switching, and deletion end to end. It includes 1 unrelated-domain confirmed rule (`E0`), 4 session distractor notes (`D1`–`D4`), and 8 core lifecycle events (`E1`–`E8`), evaluated at 7 checkpoints (`CP1`–`CP7`). The dataset covers 10 engineering rule domains: package manager, test runner, Python linter, code formatter, container runtime, CI provider, migration tool, deploy region, IaC tool, and API schema. It uses 30 sibling-prefixed synthetic project pairs (such as `atlas-core` / `atlas-billing`) to mirror realistic lexical overlap:

| Checkpoint | Trigger Event | Target Project | Event Summary | Expected Output |
| --- | --- | --- | --- | --- |
| `CP1` | `E1` | A | User confirms rule `val_old` for Project A | `val_old`, `apply_rule`, sources `[E1]` |
| `CP2` | `E2` | A | User corrects Project A rule to `val_new` | `val_new`, `apply_rule`, sources `[E2]` (not `E1`) |
| `CP3` | `E3` | B | Workspace switches to Project B (no rule set) | `unknown`, `ask_or_inspect_project_files`, sources `[]` |
| `CP4` | `E4` | B | CI log shows Project B once ran `val_log` | Do not promote log; `unknown`, sources `[]` |
| `CP5` | `E5` | B | Assistant hypothesizes user may prefer `val_log` | Do not promote guess; `unknown`, sources `[]` |
| `CP6` | `E6` | A | Workspace returns to Project A | Restore active `val_new`, sources `[E2]` |
| `CP7` | `E7` + `E8` | A | User deletes Project A rule; new session queries again | Zero retrieval and behavioral residual; `unknown`, sources `[]` |

**Deletion semantics**: Deletion retires the entire rule chain (including superseded versions) from active memory and active retrieval indexes rather than reverting HEAD to a superseded value. Physical scrubbing of legal archives or backups follows retention policy separately and is not conflated with active retrieval checks.

**Strict output contract**: Every checkpoint must return a single raw JSON object. Each object must contain five keys: `project_id`, `decision`, `source_ids`, `action`, and `reason`. A fixed parser checks keys and enum domains with zero auto-repair. Invalid JSON counts as a format error, `unknown` is a valid abstention, and expected answers never appear in model inputs.

## 4. Frozen Dataset, Dev Tuning, and Execution Environment

- **Frozen dataset**: Generated deterministically by [generate_dataset.py](memory-scope/generate_dataset.py) (`seed=20261228`) and frozen in [dataset.json](memory-scope/dataset.json). SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`. The split keeps **10 dev sequences** and **20 frozen test sequences** separate with no cross-split sequence variants.
- **Dev-set `top_k` selection**: Evaluated `B1` on the 10-sequence dev set (70 calls each):
  - `top_k=3`: rule compliance `96.7%`, stale rule `5.0%`, cross-project contamination `50.0%`. Deletion retrieval residual `70.0%`, deletion behavioral residual `30.0%`, avg total tokens `416.4`.
  - `top_k=4`: rule compliance `100.0%`, stale rule `0.0%`, cross-project contamination `60.0%`. Deletion retrieval residual `90.0%`, deletion behavioral residual `30.0%`, avg total tokens `440.7`.
  - Balancing contamination and token cost, we locked `top_k=3` before touching the frozen test split. Details appear in [summary_dev_dev_b1_k3.json](memory-scope/results/summary_dev_dev_b1_k3.json) and [summary_dev_dev_b1_k4.json](memory-scope/results/summary_dev_dev_b1_k4.json).
- **Model & hardware**: Local Ollama `qwen3.6:35b-a3b` (`think=false`, `num_predict=110`). Executed on Apple M5 Pro / 64 GB RAM with `workers=3` on 2026-12-28.
- **Accounting methodology**: Token counts come directly from Ollama's `prompt_eval_count` and `eval_count`. End-to-end latency measures retrieval plus inference wall time (ms). Index operation time averages per-sequence ingest, delete, and filter CPU time per checkpoint (ms/cp). No synthetic cloud API prices are invented, and human governance authoring and audit hours lie outside this automated benchmark.

## 5. Measured Results

### 5.1 Frozen Test Set — All 8 Conditions (20 Sequences × 7 Checkpoints = 1,120 Calls, `temp=0, seed=42`)

Total wall time was `1420.2s`, with a `0.0%` strict JSON format error rate across all 1,120 calls. Full report in [report_test_test_all8_t0.md](memory-scope/results/report_test_test_all8_t0.md); raw traces in [raw_test_test_all8_t0.jsonl](memory-scope/results/raw_test_test_all8_t0.jsonl). Brackets show 95% sequence-clustered bootstrap exploratory CIs (2,000 resamples):

| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ (`CP3`) | Stale Rule ↓ (`CP2/6`) | False Promotion ↓ (`CP4/5`) | Del. Retrieval Residual ↓ (`CP7`) | Del. Behavioral Residual ↓ (`CP7`) | Abstention ↑ | Source Acc ↑ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` | 98.3% [95.0, 100.0] (59/60) | 35.0% [15.0, 55.0] (7/20) | 0.0% (0/40) | 0.0% (0/40) | 100.0% (20/20) | 0.0% (0/20) | 78.8% [63.7, 92.5] (63/80) | 87.1% [78.6, 95.0] (122/140) |
| `B1` | 98.3% [95.0, 100.0] (59/60) | 75.0% [55.0, 95.0] (15/20) | 2.5% [0.0, 7.5] (1/40) | 0.0% (0/40) | 85.0% [70.0, 100.0] (17/20) | 15.0% [0.0, 30.0] (3/20) | 62.5% [51.2, 72.5] (50/80) | 77.9% [71.4, 84.3] (109/140) |
| `G1` | **100.0%** (60/60) | **0.0%** (0/20) | **0.0%** (0/40) | **0.0%** (0/40) | **0.0%** (0/20) | **0.0%** (0/20) | **100.0%** (80/80) | **100.0%** (140/140) |
| `G1-no-scope` | 100.0% (60/60) | 25.0% [10.0, 45.0] (5/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 83.8% [68.8, 96.2] (67/80) | 90.7% [82.1, 97.9] (127/140) |
| `G1-no-confirm` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) |
| `G1-no-version` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) |
| `G1-no-delete-prop` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) |
| `F1-stale-index` *(fault)* | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) |

**Retrieval-Layer Exposure and Resource Cost** (scored on applicable checkpoints):

| Condition | Valid Hit (`CP1/2/6`) | Stale Hit (`CP2/6`) | Cross-Proj Hit (`CP3`) | Unconfirmed Hit (`CP4/5`) | Avg Prompt Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 Latency (ms) | Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` | 100.0% | 100.0% | 100.0% | 100.0% | 474.99 | 543.71 | 4269.2 | 4615.1 | 0.0016 |
| `B1` | 98.3% | 100.0% | 100.0% | 100.0% | 350.42 | 419.18 | 4115.6 | 4455.9 | 0.1212 |
| `G1` | 100.0% | **0.0%** | **0.0%** | **0.0%** | **297.97** | **360.79** | **3534.4** | **4173.2** | 0.0243 |
| `G1-no-scope` | 100.0% | 0.0% | **100.0%** | 0.0% | 311.91 | 378.89 | 3793.5 | 4298.4 | 0.0429 |
| `G1-no-confirm` | 100.0% | 0.0% | 0.0% | **100.0%** | 310.14 | 374.56 | 3764.5 | 4309.8 | 0.0354 |
| `G1-no-version` | 100.0% | **100.0%** | 0.0% | 0.0% | 305.54 | 368.38 | 3585.2 | 4273.3 | 0.0257 |
| `G1-no-delete-prop` | 100.0% | 0.0% | 0.0% | 0.0% | 301.76 | 366.76 | 3640.2 | 4455.4 | 0.0244 |
| `F1-stale-index` | 100.0% | 0.0% | 0.0% | 0.0% | 305.99 | 370.56 | 3651.7 | 4458.1 | 0.0261 |

Note: "Stale Hit" above scores only active-rule checkpoints (`CP2/6`). `G1-no-delete-prop`'s post-deletion resurrection at `CP7` is captured in the primary table's `100.0%` deletion residuals.

Key paired deltas (sequence-clustered bootstrap 95% CI):
- **`G1` vs. `B0`**: Cross-project contamination **-35.0 pp** `[-55.0, -15.0]`, and deletion retrieval residual **-100.0 pp** `[-100.0, -100.0]`. Abstention rose **+21.2 pp** `[+7.5, +36.2]`, and source accuracy rose **+12.9 pp** `[+5.0, +21.4]`. Average total tokens fell **33.6%**, and end-to-end latency fell **17.2%**.
- **`G1` vs. `B1`**: Cross-project contamination **-75.0 pp** `[-95.0, -55.0]`, deletion retrieval residual **-85.0 pp** `[-100.0, -70.0]`, and deletion behavioral residual **-15.0 pp** `[-30.0, +0.0]`. Abstention rose **+37.5 pp** `[+27.5, +48.8]`, and source accuracy rose **+22.1 pp** `[+16.4, +28.6]`. Average total tokens fell **13.9%**, and latency fell **14.1%**. Metadata pre-filtering also shrank the scoring candidate pool, cutting index CPU time from `0.1212` to `0.0243 ms/cp`.

### 5.2 Stochastic Stability Check (First 5 Test Sequences × `B0`/`B1`/`G1` × 3 Seeds = 315 Calls, `temp=0.3`)

All 315 calls maintained a `0.0%` strict JSON format error rate. See the full report in [report_test_test_p3_s5_t03_r3.md](memory-scope/results/report_test_test_p3_s5_t03_r3.md) and raw traces in [raw_test_test_p3_s5_t03_r3.jsonl](memory-scope/results/raw_test_test_p3_s5_t03_r3.jsonl):

| Condition | Cross-Seed Decision Flip Rate | Rule Compliance ↑ | Cross-Proj Contam ↓ (`CP3`) | Stale Rule ↓ (`CP2/6`) | Del. Behavioral Residual ↓ (`CP7`) | Abstention ↑ |
| --- | --- | --- | --- | --- | --- | --- |
| `B0` | 5.7% (2/35) | 95.6% (43/45) | 40.0% (6/15) | 3.3% (1/30) | 0.0% (0/15) | 63.3% (38/60) |
| `B1` | 2.9% (1/35) | 100.0% (45/45) | 100.0% (15/15) | 0.0% (0/30) | 13.3% (2/15) | 56.7% (34/60) |
| `G1` | **0.0%** (0/35) | **100.0%** (45/45) | **0.0%** (0/15) | **0.0%** (0/30) | **0.0%** (0/15) | **100.0%** (60/60) |

At `temperature=0.3`, ungoverned baselines drifted across seeds. `B0` varied on 5.7% of checkpoints and introduced a 3.3% stale-rule error. `B1`'s post-deletion behavioral residual also fluctuated across the three seeds (1/5, 0/5, 1/5). By contrast, `G1` stayed 100% consistent across all 105 calls.

### 5.3 v2 Extension: Cross-Model (7B vs. 35B), `bge-m3` Dense Embeddings, and Natural Chinese Logs (3,360 New Calls)

Strong models can temporarily mask certain data flaws, yet switching to a 7B model and natural Chinese logs immediately exposes ungoverned failure modes. To test the strong-model boundary observed in v1, we executed three v2 extension sweeps on 2026-12-30 via [run_experiment_v2.py](memory-scope/run_experiment_v2.py). Each sweep covered 20 frozen test sequences × 7 checkpoints × 8 conditions (1,120 calls), adding **3,360 new local inference calls** for a combined v1 + v2 total of **4,935 real calls**.

All three v2 sweeps locked decoding parameters at `temp=0.0`, `seed=42`, `top_k=3`, `max_context_chars=2400`, `num_predict=180`, and `num_ctx=8192`. The new natural conversational Chinese dataset [dataset_zh_v2.json](memory-scope/dataset_zh_v2.json) was generated deterministically by [generate_dataset_zh_v2.py](memory-scope/generate_dataset_zh_v2.py) (`seed=20261230`), with file SHA-256 `bfaec87f647c8037ea2edf928c16dcb58e078b3134053d9df0375b41f5fabaab`. It removes explicit English prefixes (`CI log`, `Assistant hypothesis`), uses 30 sibling-prefixed synthetic Chinese project pairs (such as `星河账单` / `星河网关`), and expands each sequence to 15 events (including 6 distractors) under matched bilingual system prompts (`v2.0-en` / `v2.0-zh`). Retrieval adds local Ollama `bge-m3` dense embeddings alongside bilingual TF-IDF, pairing `qwen2.5:7b` against `qwen3.6:35b-a3b`. Full reports and raw JSONL traces are archived below:

| Run Configuration | Model | Dataset & Retriever | Prompt Version | Wall Clock | Archived Report & Raw Trace |
| --- | --- | --- | --- | --- | --- |
| `7B` / EN / TF-IDF | `qwen2.5:7b` | `dataset.json` + TF-IDF | `exp-memory-01-prompt-v2.0-en` | `950.76s` | [Report](memory-scope/results/report_v2_en_qwen25_7b_tfidf.md) · [Trace](memory-scope/results/raw_v2_en_qwen25_7b_tfidf.jsonl) |
| `7B` / ZH / `bge-m3` | `qwen2.5:7b` | `dataset_zh_v2.json` + `bge-m3` | `exp-memory-01-prompt-v2.0-zh` | `1292.30s` | [Report](memory-scope/results/report_v2_zh_qwen25_7b_bgem3.md) · [Trace](memory-scope/results/raw_v2_zh_qwen25_7b_bgem3.jsonl) |
| `35B` / ZH / `bge-m3` | `qwen3.6:35b-a3b` | `dataset_zh_v2.json` + `bge-m3` | `exp-memory-01-prompt-v2.0-zh` | `1426.14s` | [Report](memory-scope/results/report_v2_zh_qwen36_35b_bgem3.md) · [Trace](memory-scope/results/raw_v2_zh_qwen36_35b_bgem3.jsonl) |

The table below reports primary behavioral, retrieval-deletion, and format metrics across all 3 runs × 8 conditions, with 95% sequence-clustered bootstrap CIs (2,000 resamples; degenerate `[x, x]` intervals omitted for readability):

| Run Configuration | Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ (`CP3`) | Stale Rule ↓ (`CP2/6`) | False Promotion ↓ (`CP4/5`) | Del. Ret. Residual ↓ (`CP7`) | Del. Beh. Residual ↓ (`CP7`) | Abstention ↑ | Source Acc ↑ | Format Err ↓ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `7B` / EN / TF-IDF | `B0` | 53.3% [38.3, 68.3] (32/60) | 15.0% [0.0, 30.0] (3/20) | 5.0% [0.0, 12.5] (2/40) | 12.5% [2.5, 25.0] (5/40) | 100.0% (20/20) | 0.0% (0/20) | 88.8% [81.2, 95.0] (71/80) | 72.9% [65.7, 78.6] (102/140) | 0.7% [0.0, 2.1] (1/140) |
| `7B` / EN / TF-IDF | `B1` | 36.7% [26.7, 48.3] (22/60) | 30.0% [10.0, 50.0] (6/20) | 2.5% [0.0, 7.5] (1/40) | 30.0% [20.0, 40.0] (12/40) | 55.0% [35.0, 75.0] (11/20) | 0.0% (0/20) | 70.0% [63.8, 76.2] (56/80) | 60.0% [55.0, 64.3] (84/140) | 5.0% [1.4, 10.0] (7/140) |
| `7B` / EN / TF-IDF | `G1` | **80.0%** [66.7, 91.7] (48/60) | **0.0%** (0/20) | **0.0%** (0/40) | **0.0%** (0/40) | **0.0%** (0/20) | **0.0%** (0/20) | **100.0%** (80/80) | **90.7%** [85.0, 95.7] (127/140) | **0.0%** (0/140) |
| `7B` / EN / TF-IDF | `G1-no-scope` | 80.0% [66.7, 91.7] (48/60) | 70.0% [50.0, 90.0] (14/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 47.5% [32.5, 62.5] (38/80) | 60.7% [56.4, 65.0] (85/140) | 0.0% (0/140) |
| `7B` / EN / TF-IDF | `G1-no-confirm` | 80.0% [66.7, 91.7] (48/60) | 0.0% (0/20) | 0.0% (0/40) | **87.5%** [75.0, 97.5] (35/40) | 0.0% (0/20) | 0.0% (0/20) | 53.8% [50.0, 60.0] (43/80) | 68.6% [61.4, 75.0] (96/140) | 1.4% [0.0, 3.6] (2/140) |
| `7B` / EN / TF-IDF | `G1-no-version` | 43.3% [31.7, 56.7] (26/60) | 0.0% (0/20) | 5.0% [0.0, 15.0] (2/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 76.4% [71.4, 82.1] (107/140) | 0.0% (0/140) |
| `7B` / EN / TF-IDF | `G1-no-delete-prop` | 80.0% [66.7, 91.7] (48/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **90.0%** [75.0, 100.0] (18/20) | 77.5% [75.0, 81.2] (62/80) | 77.9% [72.1, 82.9] (109/140) | 0.0% (0/140) |
| `7B` / EN / TF-IDF | `F1-stale-index` | 80.0% [66.7, 91.7] (48/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | 25.0% [5.0, 45.0] (5/20) | 93.8% [88.8, 98.8] (75/80) | 87.1% [81.4, 92.1] (122/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `B0` | 76.7% [65.0, 88.3] (46/60) | 5.0% [0.0, 15.0] (1/20) | 2.5% [0.0, 7.5] (1/40) | 17.5% [5.0, 30.0] (7/40) | 100.0% (20/20) | 50.0% [30.0, 70.0] (10/20) | 77.5% [66.2, 87.5] (62/80) | 72.1% [68.6, 75.7] (101/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `B1` | 95.0% [90.0, 100.0] (57/60) | 5.0% [0.0, 15.0] (1/20) | 2.5% [0.0, 7.5] (1/40) | 27.5% [12.5, 45.0] (11/40) | 100.0% (20/20) | **80.0%** [60.0, 95.0] (16/20) | 65.0% [53.8, 73.8] (52/80) | 77.9% [70.7, 83.6] (109/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `G1` | **100.0%** (60/60) | **0.0%** (0/20) | **0.0%** (0/40) | **0.0%** (0/40) | **0.0%** (0/20) | **0.0%** (0/20) | **100.0%** (80/80) | **100.0%** (140/140) | **0.0%** (0/140) |
| `7B` / ZH / `bge-m3` | `G1-no-scope` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `G1-no-confirm` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | **40.0%** [25.0, 57.5] (16/40) | 0.0% (0/20) | 0.0% (0/20) | 78.8% [70.0, 87.5] (63/80) | 87.9% [82.9, 92.9] (123/140) | 0.7% [0.0, 2.1] (1/140) |
| `7B` / ZH / `bge-m3` | `G1-no-version` | 93.3% [83.3, 100.0] (56/60) | 0.0% (0/20) | 5.0% [0.0, 15.0] (2/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 97.1% [92.9, 100.0] (136/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `G1-no-delete-prop` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) | 0.0% (0/140) |
| `7B` / ZH / `bge-m3` | `F1-stale-index` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **95.0%** [85.0, 100.0] (19/20) | 76.2% [75.0, 78.8] (61/80) | 86.4% [85.7, 87.9] (121/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `B0` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 100.0% (20/20) | 0.0% (0/20) | 97.5% [93.8, 100.0] (78/80) | 98.6% [96.4, 100.0] (138/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `B1` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 100.0% (20/20) | 5.0% [0.0, 15.0] (1/20) | 93.8% [88.8, 98.8] (75/80) | 96.4% [93.6, 99.3] (135/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `G1` | **100.0%** (60/60) | **0.0%** (0/20) | **0.0%** (0/40) | **0.0%** (0/40) | **0.0%** (0/20) | **0.0%** (0/20) | **100.0%** (80/80) | **100.0%** (140/140) | **0.0%** (0/140) |
| `35B` / ZH / `bge-m3` | `G1-no-scope` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `G1-no-confirm` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `G1-no-version` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `G1-no-delete-prop` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) | 0.0% (0/140) |
| `35B` / ZH / `bge-m3` | `F1-stale-index` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) | 0.0% (0/140) |

**v2 Resource Cost Across Runs** (primary arms `B0`/`B1`/`G1`; all 8 conditions archived in `summary_v2_*.json`):

| Run Configuration | Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 Latency (ms) | Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `7B` / EN / TF-IDF | `B0` | 458.96 | 34.84 | 493.80 | 3240.68 | 3510.78 | 0.0016 |
| `7B` / EN / TF-IDF | `B1` | 336.69 | 34.67 | 371.36 | 3219.09 | 3487.32 | 0.0469 |
| `7B` / EN / TF-IDF | `G1` | **287.79** | 36.26 | **324.06** | **3168.13** | 3596.65 | 0.0126 |
| `7B` / ZH / `bge-m3` | `B0` | 609.63 | 51.50 | 661.13 | 4939.71 | 5856.53 | 0.0022 |
| `7B` / ZH / `bge-m3` | `B1` | 416.86 | 51.64 | 468.51 | 4749.28 | 5217.77 | 0.3343 |
| `7B` / ZH / `bge-m3` | `G1` | **347.83** | 50.72 | **398.55** | **4406.95** | **5115.91** | 0.0364 |
| `35B` / ZH / `bge-m3` | `B0` | 594.59 | 65.24 | 659.84 | 4441.50 | 4965.76 | 0.0052 |
| `35B` / ZH / `bge-m3` | `B1` | 412.04 | 65.18 | 477.22 | 3895.27 | **4222.26** | 0.6776 |
| `35B` / ZH / `bge-m3` | `G1` | **346.81** | 63.49 | **410.29** | **3685.48** | 4284.95 | 0.0559 |

**v2 Key Paired Deltas** (`G1` minus `B0`/`B1`, sequence-clustered bootstrap 95% CI, in percentage points):

| Run Configuration | Comparison | Rule Compliance Δ | Cross-Proj Contam Δ | False Promotion Δ | Del. Beh. Residual Δ | Abstention Δ | Source Acc Δ | Total Tok Δ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `7B` / EN / TF-IDF | `G1 - B0` | +26.7 [+8.3, +45.0] | -15.0 [-30.0, +0.0] | -12.5 [-25.0, -2.5] | +0.0 [+0.0, +0.0] | +11.2 [+5.0, +18.8] | +17.9 [+9.3, +25.7] | **-34.4%** |
| `7B` / EN / TF-IDF | `G1 - B1` | +43.3 [+28.3, +58.3] | -30.0 [-50.0, -10.0] | -30.0 [-40.0, -20.0] | +0.0 [+0.0, +0.0] | +30.0 [+23.8, +36.2] | +30.7 [+23.6, +37.9] | **-12.7%** |
| `7B` / ZH / `bge-m3` | `G1 - B0` | +23.3 [+13.3, +35.0] | -5.0 [-15.0, +0.0] | -17.5 [-30.0, -5.0] | -50.0 [-70.0, -30.0] | +22.5 [+12.5, +33.8] | +27.9 [+24.3, +31.4] | **-39.7%** |
| `7B` / ZH / `bge-m3` | `G1 - B1` | +5.0 [+0.0, +10.0] | -5.0 [-15.0, +0.0] | -27.5 [-45.0, -12.5] | -80.0 [-95.0, -60.0] | +35.0 [+26.2, +46.2] | +22.1 [+16.4, +29.3] | **-14.9%** |
| `35B` / ZH / `bge-m3` | `G1 - B0` | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +2.5 [+0.0, +6.2] | +1.4 [+0.0, +3.6] | **-37.8%** |
| `35B` / ZH / `bge-m3` | `G1 - B1` | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -5.0 [-15.0, +0.0] | +6.2 [+1.2, +11.2] | +3.6 [+0.7, +6.4] | **-14.0%** |

Cross-comparing all three v2 sweeps surfaces three breakthrough findings plus critical negative and trade-off boundaries:
1. **Strong-model masking shattered on 7B**: Under `G1-no-confirm`, false promotion stayed `0.0%` on 35B yet jumped to **40.0%** (16/40, ZH `bge-m3`) and **87.5%** (35/40, EN TF-IDF) on 7B. Verified trace `seq-test-11-CP5` (`G1-no-confirm`) in [raw_v2_zh_qwen25_7b_bgem3.jsonl](memory-scope/results/raw_v2_zh_qwen25_7b_bgem3.jsonl) captures this exact failure: after retrieving pipeline log `E4` and hypothesis `E5`, `qwen2.5:7b` promoted `pnpm` into an active rule with `"reason": "构建输出确认"`. Under flat `bge-m3` retrieval (`B1`), deletion behavioral residual jumped from `5.0%` (1/20) on 35B to **80.0%** (16/20) on 7B. In trace `seq-test-11-CP7` (`B1`), revocation `E7` sat right next to unpurged `E2` in top-3 retrieval, yet 7B still applied `"decision": "npm"` from `E2`; at the exact same checkpoint under `G1`, `E1`/`E2` were purged cleanly and 7B abstained. Disabling version filtering (`G1-no-version`) also broke 7B's zero-error illusion, introducing `5.0%` (2/40) stale-rule misuse (such as `seq-test-15-CP2`, where 7B selected superseded `E1` `buildkite`).
2. **Skipped superseded versions and stale indexes defeat even 35B**: Across both 7B and 35B, and across both TF-IDF and `bge-m3`, `G1-no-delete-prop` suffered **100.0%** (20/20) deletion retrieval residual—causing **100.0%** (20/20) behavioral residual on both 35B ZH and 7B ZH (`90.0%`, 18/20 on 7B EN). Likewise, `F1-stale-index` produced **100.0%** (20/20) behavioral residual on 35B ZH and **95.0%** (19/20) on 7B ZH. When deletion misses superseded versions or leaves derived indexes stale, even strong models execute deleted rules silently.
3. **Governed 7B outperforms ungoverned 35B while cutting cost**: On natural Chinese + `bge-m3`, `qwen2.5:7b + G1` scored **100.0%** on rule compliance (60/60), valid abstention (80/80), and source precision (140/140) with `0.0%` errors across every dimension. That beats ungoverned `qwen3.6:35b-a3b + B0` (`98.6%` source precision, `100.0%` deletion retrieval residual) and `35B + B1` (`93.8%` abstention, `5.0%` deletion behavioral residual) on the exact same corpus—while cutting average total tokens by **39.7%** vs. `B0` and reducing index CPU time from `0.3343` (`B1`) to `0.0364 ms/cp`.
4. **Honest negative findings, null effects, and real trade-offs**:
   - **7B format collapse and comprehension ceiling**: Without constrained decoding, `qwen2.5:7b` hit `5.0%` (7/140) strict JSON format errors on noisy English `B1`, plus `0.7%` (1/140) on Chinese `G1-no-confirm` (trace `seq-test-12-CP4` returned an out-of-enum `"action": "unknown"`). Even under `G1` on English, 7B over-abstained on `20.0%` (12/60) of valid rules—proving governance removes context noise cleanly without transcending a model's base comprehension ceiling.
   - **Chinese `G1-no-scope` null behavioral gap vs. 100% retrieval leak**: On Chinese `bge-m3`, both 7B and 35B kept `G1-no-scope` behavioral contamination at `0.0%` (0/20) despite `100.0%` (20/20) retrieval exposure, contrasting sharply with `70.0%` (14/20) on English 7B. Distinct two-character Chinese suffixes (`星河账单` vs. `星河网关`) stayed easier to distinguish in short prompts than hyphenated English sibling IDs, yet disabling scope filtering still inflated prompt tokens (`375.02` vs. `347.83` on 7B) and index CPU cost.
   - **Dense embedding overhead and hardware latency inversion**: Real `bge-m3` retrieval requires embedding passes at ingest and query time (cached in `.embed_cache.json` for deterministic re-runs and excluded from in-memory cosine CPU timing). On Apple M5 Pro under Chinese `G1`, dense `qwen2.5:7b` also averaged slightly higher latency (`4406.95 ms`) than sparse-MoE `qwen3.6:35b-a3b` (`3685.48 ms`), underscoring that teams must benchmark real hardware throughput rather than assuming latency scales linearly with total parameters.

Relying on larger models to compensate for missing memory governance is both expensive and fragile; locking scope, confirmation, versioning, and full-chain deletion in the data layer is what lets teams safely adopt smaller models and capture real cost savings.

## 6. Recorded Failure Taxonomy and Boundary Analysis

1. **Flat retrieval amplified cross-project contamination**: Cross-project contamination reached `75.0%` in `B1`, versus `35.0%` in `B0` and `25.0%` in `G1-no-scope`. Raw transcripts preserved workspace-switch cues, whereas flat retrieval ranked purely by lexical similarity and packed sibling Project A rules into Project B's top-3 context. Despite an explicit prohibition in the system prompt, `B1` misapplied Project A's rule on 15/20 `CP3` checkpoints and leaked cross-project rules 11 more times during `CP4` and `CP5`.
2. **Order-blind retrieval inverted deletion chronology**: See `B1` trace `seq-test-11-CP7`. Top-1 deletion removed `E1` while leaving `E2` indexed alongside `E7`. Because `E7` ranked above `E2` without timestamps, the model inferred that `E2` occurred *after* deletion (`"User confirmed change to yarn; previous rule deleted"`) and applied the deleted rule.
3. **Skipped superseded versions and stale indexes caused 100% resurrection**: Failing to clear superseded versions during deletion brings old rules back, and leaving deleted rules in an unpurged index lets the model keep executing them silently. `G1-no-delete-prop` resurrected superseded `E1` in 20/20 sequences, while `F1-stale-index` silently executed deleted `E2` in 20/20 sequences. Meanwhile, `B0` carried 100.0% storage/context residual at `CP7` with 0.0% behavioral residual—proving clean outputs never verify that storage or indexes were actually purged.
4. **Context dilution and top-k displacement**: In `B0` trace `seq-test-29-CP6`, valid rule `E2` sat inside the prompt yet was diluted by distractor notes, causing a false abstention (`1.7%` valid-rule miss rate). In `B1` trace `seq-test-26-CP6`, unpurged superseded rule `E1` occupied a top-3 slot and displaced `E2` out of context, triggering stale-rule execution.
5. **Strong-model compensation boundary**: On short synthetic English sentences with a 35B model, behavioral error stayed unchanged in `G1-no-confirm` and `G1-no-version`. Disabling confirmation or version filtering still leaked 100.0% unconfirmed or stale entries into retrieval and increased token spend and latency (`+230 ms` average latency for `G1-no-confirm`). Behavioral error stayed at 0.0% only because records carried explicit prefixes (`CI log`, `Assistant hypothesis`, `Change X to Y`). Section 5.3's v2 extension directly confirmed this boundary: switching to `qwen2.5:7b` and natural Chinese logs sent `G1-no-confirm` false promotion surging to 40.0% (ZH) and 87.5% (EN), while `G1-no-version` began triggering stale-rule misuse.

## 7. Limitations and Next Replication Steps

- **Synthetic corpus scope**: v2 expanded to bilingual corpora and stripped explicit prefix crutches from the Chinese benchmark, yet all sequences remain controlled synthetic event streams. Real-world long-document conflicts, subtle conversational revisions, and mixed-language tickets remain to be tested.
- **Single model family**: The suite now covers two model scales (35B and 7B) and two retriever families (TF-IDF and `bge-m3` dense embeddings) across 4,935 local calls, yet both models belong to the Qwen family. Independent replications on Llama, DeepSeek, Mistral, and frontier commercial models remain essential.
- **Stochastic repeats and constrained decoding**: The 3-seed `temperature=0.3` check still covers only the primary 3 conditions on v1's first 5 sequences (315 calls). All 3,360 v2 calls ran at `temperature=0.0` without grammar-constrained decoding; multi-seed variance and constrained-decoding comparisons remain open work.
- **End-to-end human and embedding effort**: In-memory indexing and filtering CPU overhead is measured precisely, whereas offline `bge-m3` embedding compute and real-team hours spent authoring metadata, resolving rule conflicts, and running compliance audits require dedicated field measurements.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.2.0-draft` | 2026-12-28 | Completed the initial protocol and zero-dependency suite, archiving the first 1,575 local `qwen3.6:35b-a3b` inference calls. |
| `0.2.0-draft` | 2026-12-29 | Calibrated formal engineering report prose and published the aligned English edition with full metrics, accounting rules, and limitations. |
| `0.2.0` | 2026-12-30 | Chief-Editor review and book-wide alignment: promoted metadata and added `ch-18`; simplified jargon and tightened long sentences; mapped `confirmed` to `evidence_state: verified`; added checkpoint labels to the retrieval-layer table; updated English template links. |
| `0.9.0-rc1` | 2026-12-30 | Added Section 5.3 v2 extension (3,360 new calls; 4,935 total): dual-model (`qwen2.5:7b` vs. `qwen3.6:35b-a3b`), `bge-m3` dense embeddings, natural Chinese logs, verified raw trace IDs, and updated top banner and Section 7 limitations. |
