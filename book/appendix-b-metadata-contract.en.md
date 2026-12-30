---
id: appendix-b-metadata-contract
title: "Appendix B: Canonical Metadata Contract and Reusable Template Index"
kind: appendix
status: reviewed
version: "1.0.0-draft"
updated_at: "2026-12-30"
authors:
  - "Lucifer-Excelsior"
reviewers:
  - "Lucifer-Excelsior"
related_chapters:
  - ch-01
  - ch-02
  - ch-03
  - ch-04
  - ch-05
  - ch-06
  - ch-07
  - ch-08
  - ch-09
  - ch-10
  - ch-11
  - ch-12
  - ch-13
  - ch-14
  - ch-15
  - ch-16
  - ch-17
  - ch-18
  - ch-19
  - ch-20
  - ch-21
  - ch-22
  - ch-23
  - ch-24
sources: []
---

# Appendix B: Canonical Metadata Contract and Reusable Template Index

[中文](appendix-b-metadata-contract.md) · **English** · [Book Outline](README.en.md) · [Appendix A](appendix-a-glossary.en.md) · [Template Catalog](../templates/README.md)

> Appendix B · `v1.0.0-draft` Chief-Editor Reviewed Baseline. This appendix defines the single canonical metadata envelope (`BaseEnvelope`), the unified four-class lifecycle status map, and the Master 18-Template Index spanning Chapters 01–24 of *AI-Friendly Data Management*. YAML, JSON, relational tables, and Markdown are interchangeable carriers—no single storage format is prescribed—and record text never substitutes for externally enforced access controls or instruction priority.

## B.1 Canonical BaseEnvelope and Serialization Rules

Converging shared operational metadata into one authoritative envelope eliminates both chapter-level boilerplate and cross-chapter schema drift. Across earlier drafts of Chapters 01 through 24, repeating identity, lineage, bitemporal, scope, and supersession headers added **377 lines** of duplicated YAML. Worse, repetition bred silent divergence: legacy `object_id` keys, retired `*_checksum` aliases, `role:`-prefixed `owner` strings, and semicolon-delimited `access_scope` expressions. Starting in `v1.0.0`, every chapter focuses exclusively on domain-specific payload fields and inherits its common header from `BaseEnvelope` defined below.

Maintain strict namespace separation at all times: this appendix governs operational business records (`record` namespace), completely separate from manuscript editorial front matter (`document` namespace) defined in [WRITING_GUIDE.md](../docs/WRITING_GUIDE.md) §2.

### 14 Core Universal Fields (Shared Across All Four Object Classes)

Every source asset, derived knowledge unit, long-term memory entry, and operational workflow record shares these 14 core envelope fields.

| Field | Type & Format | Requirement | Canonical Rule & Retired Drift | Purpose & Example |
| --- | --- | --- | --- | --- |
| `id` | `string` (ASCII kebab-case) | Required | Sole primary key name; **never `object_id`** (retires Ch. 03 legacy example) | Globally stable identifier, e.g., `ku-refund-sla-04`, `mem-atlas-sync-002` |
| `object_type` | `enum` (4 values) | Required | Strictly `source_asset \| knowledge_unit \| memory_entry \| workflow_record` | Binds the record to one canonical lifecycle state machine (Section B.2) |
| `kind` | `string` (`snake_case`) | Required | Business semantic subtype, strictly orthogonal to `object_type` | e.g., `policy_clause`, `metric_definition`, `decision`, `change_impact_record` |
| `status` | `enum` (per class) | Required | Strictly restricted to the four-class table in Section B.2; **never holds `evidence_state`** | Drives retrieval filtering, workflow progression, and retirement sweeps |
| `lineage_id` | `string` | Required | Shared family identifier across versions and downstream derivatives | Links source files, chunks, indexes, caches, and memories (`pol-refund-001`) |
| `owner` | `string` (`snake_case`) | Required | Prefix-free `snake_case` role identifier; **never add a `role:` prefix** (retires Ch. 19–20 legacy form) | Maps to the single Accountable maintenance role, e.g., `cs_policy_ops`, `atlas_data_steward` |
| `recorded_at` | `string` (ISO 8601 UTC) | Required | Second-precision transaction timestamp `YYYY-MM-DDTHH:MM:SSZ` | Records system write time for point-in-time audit replay |
| `updated_at` | `string` (ISO 8601 UTC) | Required | Refreshed on every substantive payload edit or status transition | Powers incremental sync pipelines and staleness SLA monitors |
| `valid_from` | `string \| null` (ISO 8601 UTC) | Required (nullable) | Business effective start timestamp; `null` for unapproved drafts or timeless tickets | Pairs with `recorded_at` for bitemporal separation of effective vs. write time |
| `valid_until` | `string \| null` (ISO 8601 UTC) | Required (nullable) | Business expiration timestamp; `null` when no fixed sunset applies | Excluded deterministically by pre-retrieval filters once expired |
| `supersedes` | `array<string>` | Required (default `[]`) | Always an array of IDs (`[]` when no predecessor exists) | Lists prior record `id` values directly replaced by this record |
| `superseded_by` | `array<string>` | Required (default `[]`) | **Always an array** (`[]` when current; never a scalar string or `null`) | Lists newer record `id` values replacing this record for history-chain purges |
| `scope` | `object` (canonical JSON) | Required | Authoritative flat key-value JSON object with deterministic `key=val` serialization below | Defines business applicability (project, region, channel), separate from permissions |
| `access_scope` | `string` (ABAC expr) | Required | Canonical ABAC boolean grammar (`AND` / `OR` / parentheses); retires semicolon/comma strings | Evaluated live by external gateways (PEP/PDP); plain text grants zero authority |

### 4 Canonical Integrity, Trust, and Indexing Extension Fields

These four governance fields are standardized across retrieval, inference, memory, training, and audit records, completing the 18-field canonical contract.

| Field | Type & Format | When Required | Canonical Rule & Retired Drift | Purpose & Example |
| --- | --- | --- | --- | --- |
| `content_hash` | `string` (`sha256:<64-hex>`) | Required on content-bearing records | Always `content_hash` (SHA-256); **retires legacy `*_checksum` aliases** | Detects substantive text changes, prevents redundant re-embedding, and verifies integrity |
| `evidence_state` | `enum` (3 values) | Required on knowledge, memory & workflow records | Strictly `verified \| observed_only \| unverified`; never placed inside `status` | Separates verified authority from raw runtime observations and unverified items |
| `trust_tier` | `enum` (4 lowercase values) | Required on retrieval, inference, tool & memory payloads | Always lowercase in metadata: `authority \| user_input \| reference_data \| untrusted_data` | Isolates system instructions from untrusted external text; prompt banners may uppercase visually |
| `index_version` | `string \| null` | Required on indexed derivatives | Identifies the serving index batch version (`null` if unindexed) | Enables canary index switching, instant rollback, and stale-shard audits |

### Canonical BaseEnvelope Reference Snippet (YAML)

The synthetic Starbridge Retail clause below (shared across Chapters 03, 08, and 13) illustrates all 18 canonical fields working together. Domain-specific fields (`source_ref`, `locator`, `payload`) append directly beneath the envelope.

```yaml
# BaseEnvelope v1.0.0 (14 core fields + 4 governance extensions; synthetic example)
id: "ku-refund-sla-04"
object_type: "knowledge_unit"
kind: "policy_clause"
status: "active"
lineage_id: "pol-refund-001"
owner: "cs_policy_ops"
recorded_at: "2026-12-15T18:05:00Z"
updated_at: "2026-12-16T00:00:00Z"
valid_from: "2026-12-16T00:00:00Z"
valid_until: null
supersedes: ["ku-refund-sla-03"]
superseded_by: []
scope:
  channel: "app_cn"
  domain: "customer_service"
  region: "cn_mainland"
access_scope: "role:cs_agent OR role:cs_supervisor"
# --- 4 integrity, trust & indexing extensions ---
content_hash: "sha256:9f2c8e1b4d70a31c6f52e8b0d1a4c7e9b3f2014a8c6e7d9f1b2a3c4d5e6f7a8b"
evidence_state: "verified"
trust_tier: "reference_data"
index_version: "idx-cs-prod-20261216"
```

### Deterministic Flat Serialization Rule for `scope`

Vector-store metadata filters, prefix-cache keys, and structured logs frequently require flattening `scope` into a single deterministic string. If upstream and downstream services serialize keys in different orders, cache hit rates drop and cross-project filters silently mismatch. Store `scope` canonically as a flat JSON object and apply four deterministic steps whenever generating a flat `key=val` string:

1. **Normalize keys**: Use lowercase `snake_case` keys (`domain`, `project`, `region`, `channel`) and sort all keys in strict ascending ASCII order.
2. **Normalize values**: Trim whitespace and convert values to lowercase ASCII; for array values, deduplicate, sort elements in ascending ASCII order, and join with `+`.
3. **Join deterministically**: Format each entry as `key=val` and join entries with `&` without surrounding whitespace.
4. **Byte-identical guarantee**: Equivalent JSON objects serialize deterministically to one byte-identical string across all languages and nodes.

```text
channel=app_cn&domain=customer_service&region=cn_mainland
```

### Canonical ABAC Boolean Grammar for `access_scope` (EBNF)

`access_scope` specifies who may read or invoke a record and is enforced externally by a Policy Enforcement Point (PEP) consulting a Policy Decision Point (PDP, such as OPA) before retrieval or tool execution. All chapters converge on one unambiguous boolean grammar, retiring the legacy semicolon/comma strings seen in earlier Chapters 19–20 drafts:

```ebnf
expr      := or_expr ;
or_expr   := and_expr ( " OR " and_expr )* ;
and_expr  := primary ( " AND " primary )* ;
primary   := "(" expr ")" | predicate ;
predicate := attr ":" value ;
attr      := [a-z][a-z0-9_]* ;
value     := [a-z0-9][a-z0-9_-]* ;
```

Two hard parsing rules govern every expression. First, `AND` binds tighter than `OR`, and parentheses are mandatory whenever mixing `AND` and `OR`. Second, legacy semicolon/comma strings must be rewritten into canonical boolean form during migration (see below).

```text
# Canonical parenthesized expression
(role:cs_ops OR role:finance_approver) AND region:cn_east

# Legacy syntax (retired) -> v1.0.0 canonical boolean grammar
tenant:acme-demo;role:atlas-maintainer,atlas-reader
  -> tenant:acme-demo AND (role:atlas-maintainer OR role:atlas-reader)
```

## B.2 Canonical Four-Class Object Status Mapping

Cross-chapter `status` drift creates brittle production filters. Earlier chapter schemas overloaded `status` with values such as `verified`, `frozen`, `triaged`, `approved_for_canary`, `verified_signed`, and legacy four-state memory `retired`, preventing shared gateways from enforcing one uniform filter contract. This section locks every runtime object across the book into exactly four `object_type` classes with mutually consistent, unambiguous status enums.

| Object Class | `object_type` Enum | Canonical `status` Values | Representative Chapters & Record Kinds | Transition Rules & Hard Guardrails |
| --- | --- | --- | --- | --- |
| **1. Source Data Asset** | `source_asset` | `active \| suspended \| retired` | Ch. 05, 06, 07, 09, 12 (source registries, multimodal originals, corpus recipes, frozen eval cards) | `suspended` pauses serving during legal or quality holds without purging history; `retired` triggers Ch. 23 cross-system retirement. Track immutability via `immutable: true`, not ad-hoc `status` strings. |
| **2. Derived Knowledge Unit** | `knowledge_unit` | `active \| superseded \| retired` | Ch. 03, 06, 07, 10, 11, 13, 14, 15, 18 (semantic specs, chunks, SFT/preference samples, contracts) | Default production retrieval admits only `status=active`; `superseded` requires non-empty `superseded_by`; `retired` is evicted immediately from active indexes. |
| **3. Long-Term Memory Entry** | `memory_entry` | `proposed \| active \| superseded \| archived \| deleted` | Ch. 01, 19, 20 and [Memory Entry Template](../templates/memory-entry.en.md) | **`v1.0` upgrade note**: The `v0.2.0` starter template used four-state `retired`; `v1.0` unifies all chapters on Ch. 20's five-state machine, splitting legacy `retired` into cold `archived` and hard-purged tombstone `deleted`. |
| **4. Change / Approval / Retirement Workflow & Receipt** | `workflow_record` | `proposed \| in_progress \| approved \| completed \| rolled_back \| closed` | Ch. 02, 04, 08, 16, 17, 18, 21, 22, 23, 24 (principle audits, decisions, context packs, task states, tool logs, experiments, retirement certificates, postmortems) | **Hard rule**: `evidence_state` is NEVER placed inside `status`! Store domain sub-stages (canary percentage, triage queue, approval wait) in `workflow_stage` or `execution_outcome`. |

```mermaid
flowchart LR
  subgraph S1["1. Source Data Asset (source_asset)"]
    SA1["active"] --> SA2["suspended"]
    SA2 --> SA1
    SA1 --> SA3["retired"]
    SA2 --> SA3
  end

  subgraph S2["2. Derived Knowledge Unit (knowledge_unit)"]
    KU1["active"] --> KU2["superseded"]
    KU1 --> KU3["retired"]
    KU2 --> KU3
  end

  subgraph S3["3. Long-Term Memory Entry (memory_entry · v1.0 5-State)"]
    ME1["proposed"] --> ME2["active"]
    ME2 --> ME3["superseded"]
    ME2 --> ME4["archived"]
    ME3 --> ME4
    ME1 --> ME5["deleted (tombstone)"]
    ME2 --> ME5
    ME3 --> ME5
    ME4 --> ME5
  end

  subgraph S4["4. Workflow Record & Receipt (workflow_record)"]
    WF1["proposed"] --> WF2["in_progress"]
    WF2 --> WF3["approved"]
    WF3 --> WF4["completed"]
    WF3 --> WF5["rolled_back"]
    WF4 --> WF6["closed"]
    WF5 --> WF6
  end
```

### Lossless Migration Table (`v0.2.0–v0.9.0-rc2` to `v1.0.0`)

Teams that implemented schemas from earlier chapter releases can map legacy `status` strings losslessly into `v1.0.0` using the correspondence below.

| Legacy Location | Legacy `status` Value | Canonical `v1.0.0` Mapping |
| --- | --- | --- |
| `v0.2.0` `templates/memory-entry.en.md` | `retired` | Use `archived` for cold audit retention or `deleted` (with `tombstone_reason`) for hard purge and resurrection blocking |
| Ch. 08 `change_impact_record` | `verified` | `status: completed` + `evidence_state: verified` (never fold verification into `status`) |
| Ch. 09 & Ch. 12 corpus recipes / eval cards | `frozen` | `object_type: source_asset`, `status: active` + `immutable: true` |
| Ch. 16 `context-pack` | `draft` / `ready` | `object_type: workflow_record`, `status: proposed` / `approved` (optional `workflow_stage`) |
| Ch. 17 task states & handoffs | `waiting_approval` / `pending` | `status: in_progress` + `workflow_stage: waiting_approval` |
| Ch. 18 tool execution records | `succeeded` | `status: completed` + `execution_outcome: succeeded` + `evidence_state: observed_only` |
| Ch. 21 failure-attribution tickets | `triaged` | `status: in_progress` + `workflow_stage: triaged` |
| Ch. 22 change-experiment records | `approved_for_canary` | `status: approved` + `workflow_stage: canary_rollout` |
| Ch. 23 retirement verification certificates | `verified_signed` | `status: closed` + `evidence_state: verified` (with `payload_sha256` + `audit_signature`) |

## B.3 Master 18-Template Index (Chapters 01–24)

A single master index turns 24 chapters of methodology into production-ready engineering scaffolding. The table below maps every deliverable from Chapters 01 through 24 directly to all **18 live templates** under `../templates/` (overview in [templates/README.md](../templates/README.md)). Bilingual prose-guided Markdown templates link to their `.en.md` editions wherever `.en.md` exists, while structured `.yaml` and `.json` schema files are language-neutral and shared directly by both editions.

| ID | Chapters Covered | Template File (Direct Link under `../templates/`) | Object Class (B.2) | Core Purpose & Key Capabilities |
| --- | --- | --- | --- | --- |
| `T01` | [Ch. 01](ch-01.en.md), [02](ch-02.en.md) | [task-data-requirements.md](../templates/task-data-requirements.md) | `workflow_record` | One-page intake sheet, prohibited-data isolation list, and risk-tier governance check |
| `T02` | [Ch. 04](ch-04.en.md) | [task-eval-record.md](../templates/task-eval-record.md) | `workflow_record` | Locked experimental controls, hard-guardrail gate table, 4D scorecard, and three-ledger cost model |
| `T03` | [Ch. 05](ch-05.en.md), [07](ch-07.en.md), [09](ch-09.en.md) | [source-provenance-record.yaml](../templates/source-provenance-record.yaml) | `source_asset` | Source asset registry, multimodal & pre-training licensing boundaries, and `content_hash` verification |
| `T04` | [Ch. 06](ch-06.en.md), [13](ch-13.en.md), [14](ch-14.en.md) | [semantic-rule-spec.yaml](../templates/semantic-rule-spec.yaml) | `knowledge_unit` | Atomic metric definitions, currency/tax bases, banned synonyms, knowledge-unit semantics, and explicit exceptions |
| `T05` | [Ch. 03](ch-03.en.md), [08](ch-08.en.md) | [change-impact-record.yaml](../templates/change-impact-record.yaml) | `workflow_record` | Upstream change propagation across chunks, indexes, caches, and memories (`status: completed` + `evidence_state: verified`) |
| `T06` | [Ch. 10](ch-10.en.md), [11](ch-11.en.md) | [preference-and-synthetic-batch.yaml](../templates/preference-and-synthetic-batch.yaml) | `knowledge_unit` | SFT/preference split locks, anti-collapse controls, and RLVR/GRPO verifier settings |
| `T07` | [Ch. 12](ch-12.en.md) | [eval-dataset-card.yaml](../templates/eval-dataset-card.yaml) | `source_asset` | Frozen evaluation dataset card, `split_lock_group` anti-leakage controls, and canary contamination tokens |
| `T08` | [Ch. 14](ch-14.en.md), [15](ch-15.en.md) | [inference-envelope.yaml](../templates/inference-envelope.yaml) | `knowledge_unit` | Four-zone inference input envelope isolating authority rules from untrusted attachments via lowercase `trust_tier` |
| `T09` | [Ch. 15](ch-15.en.md), [16](ch-16.en.md) | [inference-output.schema.json](../templates/inference-output.schema.json) | `knowledge_unit` | Four-state `oneOf` discriminated-union output schema (Draft 2020-12) placing `reasoning_summary` first |
| `T10` | [Ch. 16](ch-16.en.md), [19](ch-19.en.md) | [context-pack.en.md](../templates/context-pack.en.md) | `workflow_record` | Task context pack separating active instructions, confirmed facts, on-demand sources, and open gaps |
| `T11` | [Ch. 17](ch-17.en.md) | [agent-task-state-handoff.yaml](../templates/agent-task-state-handoff.yaml) | `workflow_record` | Long-running task checkpoints, optimistic CAS locks, fencing tokens, and multi-agent handoffs |
| `T12` | [Ch. 18](ch-18.en.md) | [tool-contract-audit.yaml](../templates/tool-contract-audit.yaml) | `knowledge_unit` / `workflow_record` | Tool contract registry, `idempotency_key` deduplication, Saga compensation hooks, and audit ledger |
| `T13` | [Ch. 01](ch-01.en.md), [19](ch-19.en.md), [20](ch-20.en.md) | [memory-entry.en.md](../templates/memory-entry.en.md) | `memory_entry` | Long-term memory entry with `v1.0` five-state lifecycle, `content_hash`, and six runtime extensions |
| `T14` | [Ch. 02](ch-02.en.md), [19](ch-19.en.md), [20](ch-20.en.md), [22](ch-22.en.md) | [decision-record.en.md](../templates/decision-record.en.md) | `workflow_record` | Principle waiver approvals, business decisions, rationale, authority roles, supersession chains, and review triggers |
| `T15` | [Ch. 21](ch-21.en.md) | [failure-attribution-record.yaml](../templates/failure-attribution-record.yaml) | `workflow_record` | Runtime failure-attribution ticket binding OTel `trace_id`/`span_id` and root-cause layer diagnosis |
| `T16` | [Ch. 22](ch-22.en.md) | [change-experiment-record.yaml](../templates/change-experiment-record.yaml) | `workflow_record` | Offline and canary change record (`dataset_sha256`, SRM checks, hard guardrails, and rollback target) |
| `T17` | [Ch. 23](ch-23.en.md) | [retirement-inventory-and-cert.yaml](../templates/retirement-inventory-and-cert.yaml) | `workflow_record` | Seven-layer retirement dependency inventory, PIPL/GDPR statutory holds, and KMS-signed verification certificate |
| `T18` | [Ch. 24](ch-24.en.md) | [maturity-and-postmortem.md](../templates/maturity-and-postmortem.md) | `workflow_record` | Four-level *AI-Friendly Data Management* maturity self-assessment and blameless postmortem template |

## B.4 Contract Adoption and Consistency Checklist

Run through all six checks before launching a new enterprise knowledge base, upgrading an agent memory store, or submitting a new schema template to this repository. Any failure blocks production release until resolved.

- [ ] **Canonical Envelope Alignment**: All records implement `BaseEnvelope` using `id` (never `object_id`), prefix-free `snake_case` `owner`, array-typed `superseded_by`, and SHA-256 `content_hash` (with zero legacy `*_checksum` aliases).
- [ ] **Deterministic Scope Serialization**: `scope` is stored as a flat JSON object and serialized in ascending ASCII `key=val` order joined by `&` for index filters and cache keys, never merged with access rules.
- [ ] **ABAC Grammar & External Enforcement**: `access_scope` validates against the EBNF boolean grammar (explicit parentheses when mixing `AND`/`OR`) and is enforced externally by PEP/PDP before retrieval or tool invocation.
- [ ] **Four-Class Status Purity**: `status` stays strictly inside the four-class map in Section B.2, with three-value `evidence_state` and lowercase four-value `trust_tier` kept in dedicated fields.
- [ ] **Five-State Memory & Tombstone Closure**: Long-term memory entries follow the `v1.0` five-state lifecycle (`proposed | active | superseded | archived | deleted`), and deletions persist `tombstone_reason` to block index or backup resurrection.
- [ ] **Namespace Separation**: Manuscript editorial front matter (`document`) remains strictly separated from operational business payloads (`record`) across all files and schemas.
