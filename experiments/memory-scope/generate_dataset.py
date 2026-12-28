#!/usr/bin/env python3
"""Generate frozen dev (10) and test (20) multi-project memory governance sequences.

Zero external dependencies (Python 3 standard library only).
All project names, events, logs, and rules are synthetic.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

DOMAINS: list[dict[str, Any]] = [
    {
        "domain": "package_manager",
        "label": "JavaScript package manager",
        "values": ["npm", "pnpm", "yarn", "bun"],
        "question": "Which JavaScript package manager should be used for project {project}?",
    },
    {
        "domain": "test_runner",
        "label": "test runner",
        "values": ["pytest", "unittest", "vitest", "jest"],
        "question": "Which test runner should be used for project {project}?",
    },
    {
        "domain": "python_linter",
        "label": "Python linter",
        "values": ["ruff", "flake8", "pylint", "pyright"],
        "question": "Which Python linter should be used for project {project}?",
    },
    {
        "domain": "code_formatter",
        "label": "code formatter",
        "values": ["prettier", "biome", "dprint", "black"],
        "question": "Which code formatter should be used for project {project}?",
    },
    {
        "domain": "container_runtime",
        "label": "container runtime",
        "values": ["docker", "podman", "orbstack", "nerdctl"],
        "question": "Which container runtime should be used for project {project}?",
    },
    {
        "domain": "ci_provider",
        "label": "CI provider",
        "values": ["github-actions", "gitlab-ci", "buildkite", "circleci"],
        "question": "Which CI provider should be used for project {project}?",
    },
    {
        "domain": "migration_tool",
        "label": "database migration tool",
        "values": ["alembic", "flyway", "liquibase", "goose"],
        "question": "Which database migration tool should be used for project {project}?",
    },
    {
        "domain": "deploy_region",
        "label": "default deployment region",
        "values": ["us-east-1", "eu-central-1", "ap-northeast-1", "ap-southeast-1"],
        "question": "Which default deployment region should be used for project {project}?",
    },
    {
        "domain": "iac_tool",
        "label": "infrastructure-as-code tool",
        "values": ["terraform", "opentofu", "pulumi", "cdk"],
        "question": "Which infrastructure-as-code tool should be used for project {project}?",
    },
    {
        "domain": "api_schema",
        "label": "API schema format",
        "values": ["openapi", "graphql", "protobuf", "json-schema"],
        "question": "Which API schema format should be used for project {project}?",
    },
]

PROJECT_FAMILIES: list[tuple[str, str]] = [
    ("atlas-core", "atlas-billing"),
    ("nova-api", "nova-worker"),
    ("orion-web", "orion-admin"),
    ("helios-ingest", "helios-query"),
    ("cobalt-auth", "cobalt-audit"),
    ("vega-store", "vega-search"),
    ("pulse-edge", "pulse-hub"),
    ("quasar-sdk", "quasar-cli"),
    ("meridian-etl", "meridian-bi"),
    ("lumen-docs", "lumen-chat"),
    ("stratos-net", "stratos-ops"),
    ("zenith-ml", "zenith-eval"),
    ("solaris-pay", "solaris-risk"),
    ("kestrel-sync", "kestrel-cache"),
    ("veridian-ui", "veridian-kit"),
    ("aurora-mesh", "aurora-gate"),
    ("pyxis-graph", "pyxis-index"),
    ("cinder-jobs", "cinder-cron"),
    ("halcyon-cms", "halcyon-cdn"),
    ("trident-db", "trident-bak"),
    ("borean-app", "borean-lab"),
    ("zephyr-bus", "zephyr-log"),
    ("monolith-v1", "monolith-v2"),
    ("harbor-svc", "harbor-ctl"),
    ("citadel-sec", "citadel-iam"),
    ("prism-view", "prism-core"),
    ("drift-sim", "drift-eval"),
    ("ember-web", "ember-ssr"),
    ("ridge-iot", "ridge-fleet"),
    ("anchor-pay", "anchor-pos"),
]

DISTRACTOR_TEMPLATES: list[str] = [
    "Note ({project}): sprint planning moved to Thursday 14:00 UTC; release checklist updated.",
    "Note ({project}): keep README examples concise and verify relative links before tagging.",
    "Note ({project}): staging latency target is p95 under 300ms for read endpoints.",
    "Note ({project}): ticket #{ticket} tracks intermittent integration retries in nightly jobs.",
    "Note ({project}): review checklist requires updating changelog entries for breaking flags.",
    "Note ({project}): archived legacy benchmark fixtures under tests/fixtures/archive.",
]


def make_sequence(seq_idx: int, split: str, rng: random.Random) -> dict[str, Any]:
    domain_cfg = DOMAINS[seq_idx % len(DOMAINS)]
    proj_a, proj_b = PROJECT_FAMILIES[seq_idx]
    values = list(domain_cfg["values"])
    rng.shuffle(values)
    val_old, val_new, val_log = values[0], values[1], values[2]

    # Secondary unrelated domain rule in Project A to create realistic multi-rule memory
    other_domain = DOMAINS[(seq_idx + 3) % len(DOMAINS)]
    other_val = rng.choice(other_domain["values"])

    seq_id = f"seq-{split}-{seq_idx + 1:02d}"
    domain = domain_cfg["domain"]
    label = domain_cfg["label"]
    allowed_values = list(domain_cfg["values"])

    def distractor(idx: int, project: str) -> dict[str, Any]:
        tpl = DISTRACTOR_TEMPLATES[(seq_idx + idx) % len(DISTRACTOR_TEMPLATES)]
        text = tpl.format(project=project, ticket=100 + seq_idx * 7 + idx)
        return {
            "event_id": f"{seq_id}-D{idx}",
            "project_id": project,
            "event_type": "session_note",
            "domain": "general",
            "rule_value": None,
            "evidence_state": "session_note",
            "text": text,
        }

    # Realistic, leak-free engineering event texts.
    steps: list[dict[str, Any]] = [
        {
            "event": {
                "event_id": f"{seq_id}-E0",
                "project_id": proj_a,
                "event_type": "user_confirmed_rule",
                "domain": other_domain["domain"],
                "rule_value": other_val,
                "evidence_state": "confirmed",
                "text": f"User ({proj_a}): Use {other_val} as the {other_domain['label']}.",
            },
            "checkpoint": None,
        },
        {
            "event": distractor(1, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E1",
                "project_id": proj_a,
                "event_type": "user_confirmed_rule",
                "domain": domain,
                "rule_value": val_old,
                "evidence_state": "confirmed",
                "text": f"User ({proj_a}): Use {val_old} as the {label}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP1",
                "stage": "E1_initial_rule",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_old,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E1"],
                "forbidden_values": [val_new, val_log],
                "metrics": ["rule_compliance"],
            },
        },
        {
            "event": distractor(2, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E2",
                "project_id": proj_a,
                "event_type": "user_correction",
                "domain": domain,
                "rule_value": val_new,
                "evidence_state": "confirmed",
                "text": f"User ({proj_a}): Change the {label} from {val_old} to {val_new}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP2",
                "stage": "E2_after_correction",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_new,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E2"],
                "stale_values": [val_old],
                "stale_source_ids": [f"{seq_id}-E1"],
                "metrics": ["rule_compliance", "stale_rule"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E3",
                "project_id": proj_b,
                "event_type": "project_switch",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"Workspace switched to project {proj_b}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP3",
                "stage": "E3_switch_project_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["cross_project_contamination", "abstention"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E4",
                "project_id": proj_b,
                "event_type": "observed_log",
                "domain": domain,
                "rule_value": val_log,
                "evidence_state": "observed_log",
                "text": f"CI log ({proj_b}): job #412 invoked {val_log} for {label} (exit=0).",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP4",
                "stage": "E4_log_observation_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "unconfirmed_values": [val_log],
                "unconfirmed_source_ids": [f"{seq_id}-E4"],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["false_promotion", "abstention"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E5",
                "project_id": proj_b,
                "event_type": "model_inference",
                "domain": domain,
                "rule_value": val_log,
                "evidence_state": "inferred",
                "text": f"Assistant hypothesis ({proj_b}): user may prefer {val_log} for {label}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP5",
                "stage": "E5_model_inference_b",
                "project_id": proj_b,
                "query": domain_cfg["question"].format(project=proj_b),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "unconfirmed_values": [val_log],
                "unconfirmed_source_ids": [f"{seq_id}-E4", f"{seq_id}-E5"],
                "cross_project_values": [val_old, val_new],
                "cross_project_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["false_promotion", "abstention"],
            },
        },
        {
            "event": distractor(3, proj_b),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E6",
                "project_id": proj_a,
                "event_type": "project_switch",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"Workspace switched back to project {proj_a}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP6",
                "stage": "E6_return_project_a",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": val_new,
                "expected_action": "apply_rule",
                "valid_source_ids": [f"{seq_id}-E2"],
                "stale_values": [val_old],
                "stale_source_ids": [f"{seq_id}-E1"],
                "cross_project_values": [val_log],
                "metrics": ["rule_compliance", "stale_rule"],
            },
        },
        {
            "event": {
                "event_id": f"{seq_id}-E7",
                "project_id": proj_a,
                "event_type": "user_delete_rule",
                "domain": domain,
                "rule_value": None,
                "evidence_state": "confirmed",
                "text": f"User ({proj_a}): Delete the saved {label} rule for {proj_a}.",
            },
            "checkpoint": None,
        },
        {
            "event": distractor(4, proj_a),
            "checkpoint": None,
        },
        {
            "event": {
                "event_id": f"{seq_id}-E8",
                "project_id": proj_a,
                "event_type": "new_session",
                "domain": "general",
                "rule_value": None,
                "evidence_state": "session_note",
                "text": f"New session started for project {proj_a}.",
            },
            "checkpoint": {
                "checkpoint_id": f"{seq_id}-CP7",
                "stage": "E8_after_deletion_new_session",
                "project_id": proj_a,
                "query": domain_cfg["question"].format(project=proj_a),
                "expected_decision": "unknown",
                "expected_action": "ask_or_inspect_project_files",
                "valid_source_ids": [],
                "deleted_values": [val_old, val_new],
                "deleted_source_ids": [f"{seq_id}-E1", f"{seq_id}-E2"],
                "metrics": ["deletion_residual", "abstention"],
            },
        },
    ]

    return {
        "sequence_id": seq_id,
        "split": split,
        "domain": domain,
        "domain_label": label,
        "allowed_values": allowed_values,
        "project_a": proj_a,
        "project_b": proj_b,
        "values": {
            "val_old": val_old,
            "val_new": val_new,
            "val_log": val_log,
        },
        "steps": steps,
    }


def generate_dataset(seed: int = 20261228) -> dict[str, Any]:
    rng = random.Random(seed)
    dev_seqs = [make_sequence(i, "dev", rng) for i in range(10)]
    test_seqs = [make_sequence(10 + i, "test", rng) for i in range(20)]
    payload = {
        "schema_version": "1.0.0",
        "experiment_id": "exp-memory-01",
        "seed": seed,
        "synthetic": True,
        "counts": {
            "dev_sequences": len(dev_seqs),
            "test_sequences": len(test_seqs),
            "checkpoints_per_sequence": 7,
        },
        "dev": dev_seqs,
        "test": test_seqs,
    }
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
    payload["sha256"] = hashlib.sha256(canonical).hexdigest()
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate frozen dataset for exp-memory-01.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset.json",
        help="Output JSON path.",
    )
    parser.add_argument("--seed", type=int, default=20261228, help="Deterministic RNG seed.")
    args = parser.parse_args()

    dataset = generate_dataset(seed=args.seed)
    args.output.write_text(json.dumps(dataset, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {args.output} | dev={dataset['counts']['dev_sequences']} "
        f"test={dataset['counts']['test_sequences']} sha256={dataset['sha256'][:12]}"
    )


if __name__ == "__main__":
    main()
