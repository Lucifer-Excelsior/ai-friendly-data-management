---
id: exp-memory-01
title: Behavioral Verification of Project-Scoped Memory Governance
kind: experiment
status: reviewed
version: "0.2.0"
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

> `exp-memory-01` · **v0.2.0 Chief-Editor Reviewed** (initial single-model exploratory run completed). All 1,575 real inference calls ran on local `qwen3.6:35b-a3b`, with full zero-dependency code and raw JSONL traces archived. Results apply strictly to this synthetic English event benchmark, single model, and TF-IDF cosine vector retriever; do not extrapolate them as universal cross-model claims.  
> Related: [Chapter 01 §1.7](../book/ch-01.en.md) · [Reproducible Suite & Logs](memory-scope/README.en.md) · [Memory Entry Template](../templates/memory-entry.en.md) · [Static Update Comparison](../examples/memory-update/README.md) · Scenario inspired by [Discussion #3](https://github.com/Lucifer-Excelsior/ai-friendly-data-management/discussions/3#discussioncomment-20834490).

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

## 6. Recorded Failure Taxonomy and Boundary Analysis

1. **Flat retrieval amplified cross-project contamination**: Cross-project contamination reached `75.0%` in `B1`, versus `35.0%` in `B0` and `25.0%` in `G1-no-scope`. Raw transcripts preserved workspace-switch cues, whereas flat retrieval ranked purely by lexical similarity and packed sibling Project A rules into Project B's top-3 context. Despite an explicit prohibition in the system prompt, `B1` misapplied Project A's rule on 15/20 `CP3` checkpoints and leaked cross-project rules 11 more times during `CP4` and `CP5`.
2. **Order-blind retrieval inverted deletion chronology**: See `B1` trace `seq-test-11-CP7`. Top-1 deletion removed `E1` while leaving `E2` indexed alongside `E7`. Because `E7` ranked above `E2` without timestamps, the model inferred that `E2` occurred *after* deletion (`"User confirmed change to yarn; previous rule deleted"`) and applied the deleted rule.
3. **Skipped superseded versions and stale indexes caused 100% resurrection**: Failing to clear superseded versions during deletion brings old rules back, and leaving deleted rules in an unpurged index lets the model keep executing them silently. `G1-no-delete-prop` resurrected superseded `E1` in 20/20 sequences, while `F1-stale-index` silently executed deleted `E2` in 20/20 sequences. Meanwhile, `B0` carried 100.0% storage/context residual at `CP7` with 0.0% behavioral residual—proving clean outputs never verify that storage or indexes were actually purged.
4. **Context dilution and top-k displacement**: In `B0` trace `seq-test-29-CP6`, valid rule `E2` sat inside the prompt yet was diluted by distractor notes, causing a false abstention (`1.7%` valid-rule miss rate). In `B1` trace `seq-test-26-CP6`, unpurged superseded rule `E1` occupied a top-3 slot and displaced `E2` out of context, triggering stale-rule execution.
5. **Strong-model compensation boundary**: On short synthetic English sentences with a 35B model, behavioral error stayed unchanged in `G1-no-confirm` and `G1-no-version`. Disabling confirmation or version filtering still leaked 100.0% unconfirmed or stale entries into retrieval and increased token spend and latency (`+230 ms` average latency for `G1-no-confirm`). Behavioral error stayed at 0.0% only because records carried explicit prefixes (`CI log`, `Assistant hypothesis`, `Change X to Y`). In natural conversational logs without explicit prefixes, on smaller models, or in crowded top-k pools, retrieval leakage is far more likely to turn into behavioral failures.

## 7. Limitations and Next Replication Steps

- **Synthetic English phrasing**: The current benchmark uses short structured statements with explicit prefixes. It does not yet test subtle conversational preferences, long multi-paragraph conflicts, or multilingual corpora.
- **Single model and lexical vector index**: This round ran on one 35B local model with a word/char TF-IDF cosine retriever. Replicating on smaller open models (7B–8B), frontier commercial models, and dense neural embedding retrievers remains an open priority.
- **Stochastic repeat coverage**: The 3-seed `temperature=0.3` check covered the primary 3 conditions on 5 sequences (315 calls). Full 20-sequence × 8-condition × 3-seed runs and larger sample sizes remain to be added.
- **Human governance effort**: Automated index and filter CPU overhead is measured precisely. Real-team hours spent authoring metadata, resolving rule conflicts, and running compliance audits require field pilot measurements.

### Revision History

| Version | Date | Summary |
| --- | --- | --- |
| `0.2.0-draft` | 2026-12-28 | Completed the initial protocol and zero-dependency suite, archiving the first 1,575 local `qwen3.6:35b-a3b` inference calls. |
| `0.2.0-draft` | 2026-12-29 | Calibrated formal engineering report prose and published the aligned English edition with full metrics, accounting rules, and limitations. |
| `0.2.0` | 2026-12-30 | Chief-Editor review and book-wide alignment: promoted metadata and added `ch-18`; simplified jargon and tightened long sentences; mapped `confirmed` to `evidence_state: verified`; added checkpoint labels to the retrieval-layer table; updated English template links. |
