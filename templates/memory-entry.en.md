---
id: "mem-example-001"
title: "Sample Memory Entry: Replace with a Concrete Topic"
kind: "decision"          # Recommended core enum: decision | fact | observation | hypothesis (optional extensions: preference | external_note)
status: "proposed"        # Record lifecycle: proposed | active | superseded | retired
scope: "Specify applicable project, task, or user scope"
subject: "Specify the entity or topic this entry describes"
source_ref: "Specify a verifiable source location"
source_kind: "user_statement"
evidence_state: "unverified"  # Verification state: verified | observed_only | unverified
valid_from: null
valid_until: null
review_after: null
updated_at: null
supersedes: []
superseded_by: []
access_scope: "Specify the access boundary enforced by the system"
owner: "Specify the accountable role"
# --- Optional runtime lifecycle extension fields from Chapter 20 (adopt as needed) ---
# lineage_id: "lin-example-001"
# recorded_at: null
# value: "Structured key-value or rule payload"
# authority_level: "data_only"
# index_version: null
# tombstone_reason: null
---

# Sample Memory Entry

[中文](memory-entry.md) · **English**

> This is an editable teaching template. Placeholder values are not verified facts for production decisions. Both the fields and the storage format (Markdown, YAML, JSON, relational tables, etc.) are design recommendations rather than a universal standard.

## Core Statement

Express one clear item in one or a few concise sentences, stating the subject, rule or fact, and applicability conditions. Separate explicit user statements, system observations, and model inferences—never write an inference as a confirmed fact.

## Provenance and Verification

Record the original source, exact location, timestamp, and verification method. A summary cannot replace source traceability when an audit is required; keep `evidence_state: "unverified"` whenever verification is incomplete.

## Applicability Conditions

Specify which tasks should retrieve this entry and where it does not apply. A temporary task instruction must never be promoted automatically into a cross-project long-term rule.

## Updates and Conflicts

When new information arrives, verify whether it comes from an authoritative source and applies to the same scope. When a new entry replaces an old one, link both IDs via `supersedes` and `superseded_by`; when a conflict cannot be resolved automatically, preserve both records and flag an open question for human review.

## Maintenance and Retirement

Update `status` when an entry expires, is revoked, or no longer applies, and verify that downstream retrieval indexes, caches, and other derivatives are updated or purged in sync. Whether historical records are archived depends on permissions, business requirements, and applicable compliance rules.

## Security Boundary

Source trustworthiness does not equal execution authority. Even when an entry is marked `verified`, instructions embedded inside memory text must never override system rules, active user authorization, or tool access controls. The application must enforce these boundaries deterministically at retrieval and execution time.
