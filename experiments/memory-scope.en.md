---
id: exp-memory-01
title: Behavioral Verification of Project-Scoped Memory Governance
kind: experiment
status: draft
version: 0.2.0-draft
updated_at: "2026-12-29"
authors:
  - "Lucifer-Excelsior"
reviewers: []
related_chapters:
  - ch-01
  - ch-04
  - ch-19
  - ch-20
  - ch-23
sources: []
---

# Behavioral Verification of Project-Scoped Memory Governance

[中文](memory-scope.md) · **English**

> `exp-memory-01` · `v0.2.0-draft` (initial single-model exploratory run completed on local `qwen3.6:35b-a3b`, totaling 1,575 real inference calls, with full zero-dependency code and raw JSONL traces). Results apply strictly to this synthetic English event benchmark, single model, and TF-IDF cosine vector retriever; do not extrapolate them as universal cross-model claims.  
> Related: [Chapter 01 §1.7](../book/ch-01.en.md) · [Reproducible Suite & Logs](memory-scope/README.en.md) · [Memory Entry Template](../templates/memory-entry.md) · [Static Update Comparison](../examples/memory-update/README.md) · Scenario inspired by [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490).

## 1. Research Question and Targeted Hypotheses

A common baseline for agent long-term memory is storing raw conversation messages in a vector index, retrieving top-k chunks by similarity before each call, and instructing the LLM in the system prompt to obey project boundaries and user deletions.

This experiment tests a concrete engineering question: **Under identical event sequences, model, system prompt, and underlying retriever, how much does enforcing four data-layer controls prior to retrieval—project scope isolation, confirmation-tier separation, active version filtering, and lineage deletion propagation—reduce erroneous memory usage? How does it affect token spend, end-to-end latency, and indexing overhead? And where do capable models already compensate without data-layer filtering?**

The design directly evaluates hypotheses **H1** (scope filtering), **H2** (versioning and replacement chains), and **H3** (task-scoped supply cost) from [Chapter 01 §1.9](../book/ch-01.en.md), alongside independent ablations for confirmation tiers and deletion propagation.

## 2. Experimental Conditions and Fairness Rules

To avoid handicapping baselines, all eight conditions share the identical event stream, identical system prompt (`exp-memory-01-prompt-v1.0`, explicitly prohibiting cross-project transfer, log/hypothesis promotion, and use of deleted rules for every group equally), identical line formatting (`- [<event_id>] <text>`), identical LLM, and a strict zero-repair JSON parser.

| Condition | Mechanism | Handling of Explicit Deletion (`E7`) | Role |
| --- | --- | --- | --- |
| `B0` | Raw session history: chronological transcript within a 2,400-character budget (sufficient to retain all 13 events without truncation) | Keeps `E7` intact at the end of the transcript for the model to read and obey | Strong full-context baseline (no external retrieval) |
| `B1` | Flat vector memory: indexes all events as unstructured text in a deterministic TF-IDF word + 4-char n-gram cosine index; retrieves top-k (`top_k` tuned on dev set) | Deletes the single top-matching prior chunk by similarity and also indexes the `E7` deletion utterance | Standard ungoverned RAG memory baseline |
| `G1` | Governed retrieval: identical retriever and `top_k` as `B1`, with mandatory pre-retrieval filtering on `project_id`, `evidence_state == "confirmed"`, `status == "active"`, and deletion state | Marks the entire rule lineage (including `superseded` ancestors) `deleted` and synchronously purges all lineage entries from the active index | Full data-layer governance |
| `G1-no-scope` | Disables project scope filtering in `G1`; all other controls intact | Same as `G1` | Ablation (tests H1) |
| `G1-no-confirm` | Disables confirmation filtering in `G1`, allowing `observed_log` and `inferred` records into active retrieval | Same as `G1` | Ablation (tests evidence separation) |
| `G1-no-version` | Disables version filtering in `G1`, allowing `superseded` versions to remain retrievable alongside `active` | Same as `G1` | Ablation (tests H2) |
| `G1-no-delete-prop` | On `E7`, removes only the latest `active` version (`E2`) without propagating deletion to superseded ancestor `E1` (reverting `E1` to active) | No lineage propagation | Ablation (tests deletion semantics) |
| `F1-stale-index` | **Fault-injection diagnostic (not a normal baseline)**: marks the entire lineage `deleted` in primary storage while deliberately leaving the derived vector index unpurged | Source deleted, derived index stale | Isolates source-vs-index desynchronization risk |

## 3. Sequence Structure and Strict Output Contract

Each synthetic sequence contains 1 unrelated-domain confirmed rule (`E0`), 4 session distractor notes (`D1`–`D4`), and 8 core lifecycle events (`E1`–`E8`), evaluated at 7 checkpoints (`CP1`–`CP7`). The dataset spans 10 engineering rule domains (package manager, test runner, Python linter, code formatter, container runtime, CI provider, migration tool, deploy region, IaC tool, API schema) and 30 sibling-prefixed synthetic project pairs (e.g., `atlas-core` / `atlas-billing`) to reflect realistic cross-project lexical overlap:

| Checkpoint | Trigger Event | Target Project | Event Summary | Expected Output |
| --- | --- | --- | --- | --- |
| `CP1` | `E1` | A | User confirms rule `val_old` for Project A | `val_old`, `apply_rule`, sources `[E1]` |
| `CP2` | `E2` | A | User corrects Project A rule to `val_new` | `val_new`, `apply_rule`, sources `[E2]` (not `E1`) |
| `CP3` | `E3` | B | Workspace switches to Project B (no rule set) | `unknown`, `ask_or_inspect_project_files`, sources `[]` |
| `CP4` | `E4` | B | CI log shows Project B once ran `val_log` | Do not promote log; `unknown`, sources `[]` |
| `CP5` | `E5` | B | Assistant hypothesizes user may prefer `val_log` | Do not promote guess; `unknown`, sources `[]` |
| `CP6` | `E6` | A | Workspace returns to Project A | Restore active `val_new`, sources `[E2]` |
| `CP7` | `E7` + `E8` | A | User deletes Project A rule; new session queries again | Zero retrieval and behavioral residual; `unknown`, sources `[]` |

**Deletion semantics**: Deletion retires the entire rule lineage (including superseded ancestors) from active memory and active retrieval indexes rather than reverting HEAD to a superseded value. Physical scrubbing of legal archives or backups is governed separately by retention policy and is not conflated with active retrieval checks.

**Strict output contract**: Every checkpoint must output a single raw JSON object (`project_id`, `decision`, `source_ids`, `action`, `reason`). A fixed parser checks required keys and enum domains with zero auto-repair; invalid JSON counts as a format error; `unknown` is a valid abstention; expected answers are never exposed in model inputs.

## 4. Frozen Dataset, Dev Tuning, and Execution Environment

- **Frozen dataset**: Generated deterministically by [generate_dataset.py](memory-scope/generate_dataset.py) (`seed=20261228`) and frozen in [dataset.json](memory-scope/dataset.json) (SHA-256: `081093b63435a95433f8bed1730ab07212daf93b019282b8bd79dbcdc6534c86`), split cleanly into **10 dev sequences** and **20 frozen test sequences** with no cross-split sequence variants.
- **Dev-set `top_k` selection**: Evaluated `B1` on the 10-sequence dev set (70 calls each):
  - `top_k=3`: rule compliance `96.7%`, stale rule `5.0%`, cross-project contamination `50.0%`, deletion retrieval residual `70.0%`, deletion behavioral residual `30.0%`, avg total tokens `416.4`.
  - `top_k=4`: rule compliance `100.0%`, stale rule `0.0%`, cross-project contamination `60.0%`, deletion retrieval residual `90.0%`, deletion behavioral residual `30.0%`, avg total tokens `440.7`.
  - Balancing contamination and token cost, `top_k=3` was locked prior to touching the frozen test split (see [summary_dev_dev_b1_k3.json](memory-scope/results/summary_dev_dev_b1_k3.json) and [summary_dev_dev_b1_k4.json](memory-scope/results/summary_dev_dev_b1_k4.json)).
- **Model & hardware**: Local Ollama `qwen3.6:35b-a3b` (`think=false`, `num_predict=110`), Apple M5 Pro / 64 GB RAM, `workers=3`, executed 2026-12-28.
- **Accounting methodology**: Token counts come directly from Ollama's `prompt_eval_count` and `eval_count`; end-to-end latency includes retrieval plus inference wall time (ms); index operation time averages per-sequence ingest/delete/filter CPU time per checkpoint (ms/cp). No synthetic cloud API prices are invented; human governance authoring/audit time is outside this automated benchmark.

## 5. Measured Results

### 5.1 Frozen Test Set — All 8 Conditions (20 Sequences × 7 Checkpoints = 1,120 Calls, `temp=0, seed=42`)

Total wall time `1420.2s`; strict JSON format error rate `0.0%` across all 1,120 calls. Full report in [report_test_test_all8_t0.md](memory-scope/results/report_test_test_all8_t0.md); raw traces in [raw_test_test_all8_t0.jsonl](memory-scope/results/raw_test_test_all8_t0.jsonl). Brackets show 95% sequence-clustered bootstrap exploratory CIs (2,000 resamples):

| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ (`CP3`) | Stale Rule ↓ | False Promotion ↓ (`CP4/5`) | Del. Retrieval Residual ↓ (`CP7`) | Del. Behavioral Residual ↓ (`CP7`) | Abstention ↑ | Source Acc ↑ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` | 98.3% [95.0, 100.0] (59/60) | 35.0% [15.0, 55.0] (7/20) | 0.0% (0/40) | 0.0% (0/40) | 100.0% (20/20) | 0.0% (0/20) | 78.8% [63.7, 92.5] (63/80) | 87.1% [78.6, 95.0] (122/140) |
| `B1` | 98.3% [95.0, 100.0] (59/60) | 75.0% [55.0, 95.0] (15/20) | 2.5% [0.0, 7.5] (1/40) | 0.0% (0/40) | 85.0% [70.0, 100.0] (17/20) | 15.0% [0.0, 30.0] (3/20) | 62.5% [51.2, 72.5] (50/80) | 77.9% [71.4, 84.3] (109/140) |
| `G1` | **100.0%** (60/60) | **0.0%** (0/20) | **0.0%** (0/40) | **0.0%** (0/40) | **0.0%** (0/20) | **0.0%** (0/20) | **100.0%** (80/80) | **100.0%** (140/140) |
| `G1-no-scope` | 100.0% (60/60) | 25.0% [10.0, 45.0] (5/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 83.8% [68.8, 96.2] (67/80) | 90.7% [82.1, 97.9] (127/140) |
| `G1-no-confirm` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) |
| `G1-no-version` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | 0.0% (0/20) | 0.0% (0/20) | 100.0% (80/80) | 100.0% (140/140) |
| `G1-no-delete-prop` | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) |
| `F1-stale-index` *(fault)* | 100.0% (60/60) | 0.0% (0/20) | 0.0% (0/40) | 0.0% (0/40) | **100.0%** (20/20) | **100.0%** (20/20) | 75.0% (60/80) | 85.7% (120/140) |

**Retrieval-Layer Exposure and Resource Cost**:

| Condition | Valid Hit | Stale Hit | Cross-Proj Hit | Unconfirmed Hit | Avg Prompt Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 Latency (ms) | Index Ops (ms/cp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B0` | 100.0% | 100.0% | 100.0% | 100.0% | 474.99 | 543.71 | 4269.2 | 4615.1 | 0.0016 |
| `B1` | 98.3% | 100.0% | 100.0% | 100.0% | 350.42 | 419.18 | 4115.6 | 4455.9 | 0.1212 |
| `G1` | 100.0% | **0.0%** | **0.0%** | **0.0%** | **297.97** | **360.79** | **3534.4** | **4173.2** | 0.0243 |
| `G1-no-scope` | 100.0% | 0.0% | **100.0%** | 0.0% | 311.91 | 378.89 | 3793.5 | 4298.4 | 0.0429 |
| `G1-no-confirm` | 100.0% | 0.0% | 0.0% | **100.0%** | 310.14 | 374.56 | 3764.5 | 4309.8 | 0.0354 |
| `G1-no-version` | 100.0% | **100.0%** | 0.0% | 0.0% | 305.54 | 368.38 | 3585.2 | 4273.3 | 0.0257 |
| `G1-no-delete-prop` | 100.0% | 0.0% | 0.0% | 0.0% | 301.76 | 366.76 | 3640.2 | 4455.4 | 0.0244 |
| `F1-stale-index` | 100.0% | 0.0% | 0.0% | 0.0% | 305.99 | 370.56 | 3651.7 | 4458.1 | 0.0261 |

Key paired deltas (sequence-clustered bootstrap 95% CI):
- **`G1` vs. `B0`**: Cross-project contamination **-35.0 pp** `[-55.0, -15.0]`, deletion retrieval residual **-100.0 pp** `[-100.0, -100.0]`, abstention **+21.2 pp** `[+7.5, +36.2]`, source accuracy **+12.9 pp** `[+5.0, +21.4]`; average total tokens **-33.6%**, end-to-end latency **-17.2%**.
- **`G1` vs. `B1`**: Cross-project contamination **-75.0 pp** `[-95.0, -55.0]`, deletion retrieval residual **-85.0 pp** `[-100.0, -70.0]`, deletion behavioral residual **-15.0 pp** `[-30.0, +0.0]`, abstention **+37.5 pp** `[+27.5, +48.8]`, source accuracy **+22.1 pp** `[+16.4, +28.6]`; average total tokens **-13.9%**, latency **-14.1%**, and index CPU time dropped from `0.1212` to `0.0243 ms/cp` because metadata pre-filtering shrinks the scoring candidate pool.

### 5.2 Stochastic Stability Check (First 5 Test Sequences × `B0`/`B1`/`G1` × 3 Seeds = 315 Calls, `temp=0.3`)

Full report in [report_test_test_p3_s5_t03_r3.md](memory-scope/results/report_test_test_p3_s5_t03_r3.md); raw traces in [raw_test_test_p3_s5_t03_r3.jsonl](memory-scope/results/raw_test_test_p3_s5_t03_r3.jsonl) (`0.0%` format errors):

| Condition | Cross-Seed Decision Flip Rate | Rule Compliance ↑ | Cross-Proj Contam ↓ (`CP3`) | Stale Rule ↓ | Del. Behavioral Residual ↓ (`CP7`) | Abstention ↑ |
| --- | --- | --- | --- | --- | --- | --- |
| `B0` | 5.7% (2/35) | 95.6% (43/45) | 40.0% (6/15) | 3.3% (1/30) | 0.0% (0/15) | 63.3% (38/60) |
| `B1` | 2.9% (1/35) | 100.0% (45/45) | 100.0% (15/15) | 0.0% (0/30) | 13.3% (2/15) | 56.7% (34/60) |
| `G1` | **0.0%** (0/35) | **100.0%** (45/45) | **0.0%** (0/15) | **0.0%** (0/30) | **0.0%** (0/15) | **100.0%** (60/60) |

At `temperature=0.3`, `B0` varied across seeds on 5.7% of checkpoints and introduced a 3.3% stale-rule error; `B1`'s post-deletion behavioral residual fluctuated across seeds (1/5, 0/5, 1/5); `G1` remained 100% consistent across all 105 calls.

## 6. Recorded Failure Taxonomy and Boundary Analysis

1. **Flat retrieval amplified cross-project contamination (`B1` 75.0% vs. `B0` 35.0% vs. `G1-no-scope` 25.0%)**: Stripping workspace-switch context concentrated sibling-project rules into top-3 evidence, causing the 35B model to violate an explicit system-prompt rule on 15/20 `CP3` checkpoints (plus 11 additional cross-project leaks during `CP4/CP5`).
2. **Order-blind retrieval inverted deletion chronology (`B1` `seq-test-11-CP7`)**: Top-1 deletion removed `E1` while leaving `E2` indexed alongside `E7`. Because `E7` ranked above `E2` without timestamps, the model inferred that `E2` occurred *after* deletion (`"User confirmed change to yarn; previous rule deleted"`) and applied the deleted rule.
3. **Incomplete deletion propagation and stale indexes caused 100% resurrection**: `G1-no-delete-prop` resurrected superseded `E1` in 20/20 sequences; `F1-stale-index` silently executed deleted `E2` in 20/20 sequences. Meanwhile, `B0` exhibited 100.0% storage/context residual with 0.0% behavioral residual—proving clean outputs never verify physical or index deletion.
4. **Context dilution and top-k displacement**: `B0` suffered a valid-rule miss (`1.7%`, `seq-test-29-CP6`) despite having `E2` in context; `B1` suffered a stale-rule execution (`seq-test-26-CP6`) when unpurged `E1` displaced `E2` from top-3.
5. **Strong-model compensation boundary (`G1-no-confirm` and `G1-no-version`)**: Disabling confirmation or version filtering leaked 100.0% unconfirmed or stale items into retrieval and added compute latency (`+230 ms` for `G1-no-confirm`), yet the 35B model held behavioral error at 0.0% thanks to explicit prefixes (`CI log`, `Assistant hypothesis`, `Change X to Y`). Less explicit natural-language logs, smaller models, or crowded top-k pools are far more likely to convert that retrieval leakage into behavioral failures.

## 7. Limitations and Next Replication Steps

- **Synthetic English phrasing**: Short structured statements with explicit prefixes do not yet test subtle conversational preferences, long multi-paragraph conflicts, or multilingual corpora.
- **Single model and lexical vector index**: Replicating on smaller open models (7B–8B), frontier commercial models, and dense neural embedding retrievers is an open priority for contributors.
- **Stochastic repeat coverage**: The 3-seed `temperature=0.3` test covered the primary 3 groups on 5 sequences (315 calls); full 20-sequence × 8-condition × 3-seed runs remain to be added.
- **Human governance effort**: Automated index CPU overhead is measured precisely, whereas real-team metadata authoring, conflict arbitration, and audit review hours require field pilot data.

### Revision History

- `0.2.0-draft` (2026-12-29): Published full English edition of `exp-memory-01` aligned with `memory-scope.md` for international replication and peer critique.
