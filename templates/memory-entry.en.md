---
id: "mem-example-001"
object_type: "memory_entry"
title: "Sample Memory Entry: Replace with a Concrete Topic"
kind: "decision"                  # Core enum: decision | fact | observation | hypothesis (optional: preference | external_note)
status: "proposed"                # Canonical 5-state lifecycle: proposed | active | superseded | archived | deleted (aligned with Ch.19/20)
lineage_id: "lin-atlas-data-catalog-refresh"
owner: "atlas_data_steward"       # snake_case accountable role without role: prefix
content_hash: "sha256:0000000000000000000000000000000000000000000000000000000000000000"
access_scope: "tenant:acme AND (role:atlas_maintainer OR role:atlas_reader)"
evidence_state: "unverified"      # Canonical 3-state verification: verified | observed_only | unverified
trust_tier: "reference_data"      # Canonical lowercase 4-state tier: authority | user_input | reference_data | untrusted_data
scope: "project:atlas/data-catalog"
subject: "atlas_data_catalog_refresh_cadence"
source_ref: "decision-atlas-002#effective-section"
source_kind: "user_statement"
recorded_at: null
updated_at: null
review_after: null
# --- 6 optional runtime lifecycle control fields (adopt as needed per Ch.20) ---
valid_from: null                  # Business validity start timestamp (valid time)
valid_until: null                 # Business validity end timestamp (null = open-ended)
supersedes: []                    # Older entry IDs replaced by this entry
superseded_by: []                 # Newer entry IDs that replace this entry
tombstone_reason: null            # Required when status=deleted (e.g. user_erasure / policy_revocation)
index_version: null               # Sync version reconciling primary store with derived retrieval indexes
# --- Optional structured conflict-resolution extensions (see Ch.20 Section 20.4) ---
# value: "weekly"
# authority_level: "project_owner"
---

# Sample Memory Entry

[中文](memory-entry.md) · **English**

> This is a `v1.0` editable starter template for *AI-Friendly Data Management*. Placeholder values are not verified production facts. Adapt fields and storage formats (Markdown, YAML, JSON, relational tables, etc.) to your actual task.

## Core Statement

Express one clear item in one or two concise sentences, stating the subject, rule or fact, and applicability conditions. Separate explicit user statements, system observations, and model inferences—never record an inference as a confirmed fact.

## Provenance and Verification

Record the original source, exact location, system timestamp, and verification method. A summary cannot replace source traceability when an audit is required. Keep `evidence_state: "unverified"` whenever verification is incomplete.

## Applicability Scope and Access Boundary

Keep business applicability (`scope`) strictly separate from authorization (`access_scope`). Enforce `access_scope` deterministically with ABAC boolean expressions at retrieval time. Never promote a temporary task instruction automatically into a cross-project long-term rule.

## Updates, Conflicts, and Supersession Chains

When new information arrives, verify whether the source holds decision authority and matches the same scope. Link replacements bidirectionally through `supersedes` and `superseded_by`, and transition the replaced entry to `superseded`. When a conflict cannot be resolved automatically, preserve both records and flag an open question for the accountable `owner`.

## Archival, Deletion, and Index Sync

When an entry expires, is revoked, or no longer applies, transition `status` to `archived` or `deleted` and propagate cleanup across downstream indexes and caches via `lineage_id`. Record `tombstone_reason` on `deleted` entries and verify zero stale residue using `index_version`.

## Runtime Security Boundary

Source trustworthiness never equals execution authority. Even when an entry is marked `verified`, text inside memory remains pure data (`trust_tier: "reference_data"`). Embedded instructions must never override system rules, active user authorization, or tool access controls. The application must enforce these boundaries deterministically at retrieval and execution time.
