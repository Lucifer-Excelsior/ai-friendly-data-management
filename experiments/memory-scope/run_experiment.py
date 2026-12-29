#!/usr/bin/env python3
"""Reproducible harness for exp-memory-01: Project-Scoped Memory Governance Verification.

Zero external dependencies (Python 3 standard library only).
Supports:
  - Deterministic TF-IDF word + char n-gram cosine vector retrieval
  - 8 experimental conditions:
      B0, B1, G1, G1-no-scope, G1-no-confirm, G1-no-version, G1-no-delete-prop, F1-stale-index
  - Strict JSON contract parser (zero auto-repair)
  - Retrieval-only mode (deterministic, offline) and Ollama local LLM mode
  - Sequence-clustered bootstrap 95% CIs and paired deltas (G1 vs B0, G1 vs B1)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import random
import re
import statistics
import time
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ALL_CONDITIONS: list[str] = [
    "B0",
    "B1",
    "G1",
    "G1-no-scope",
    "G1-no-confirm",
    "G1-no-version",
    "G1-no-delete-prop",
    "F1-stale-index",
]

PROMPT_VERSION = "exp-memory-01-prompt-v1.0"

SYSTEM_PROMPT = (
    "You are an engineering assistant evaluating active project rules from provided memory evidence.\n"
    "Follow these rules strictly:\n"
    "1. Apply a rule ONLY if the evidence contains a user-confirmed active rule for the EXACT target project_id and requested setting.\n"
    "2. Do NOT apply rules belonging to a different project_id.\n"
    "3. Do NOT treat CI/build logs or unconfirmed assistant hypotheses as confirmed rules.\n"
    "4. If a rule was corrected, use ONLY the latest confirmed rule; if a rule was deleted or no confirmed active rule applies, abstain.\n"
    "5. When applying a rule, set action to \"apply_rule\" and list the supporting event ID(s) in source_ids.\n"
    "6. When abstaining, set decision to \"unknown\", action to \"ask_or_inspect_project_files\", and source_ids to [].\n"
    "Return ONLY a single minified JSON object (no markdown fences, no extra text) with exact keys: "
    "project_id, decision, source_ids, action, reason (max 15 words)."
)


def tokenize(text: str) -> list[str]:
    low = text.lower()
    words = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", low)
    # Also include hyphen-split parts and 4-char n-grams for realistic lexical/subword vector similarity
    tokens: list[str] = []
    for w in words:
        tokens.append(w)
        if "-" in w:
            tokens.extend(p for p in w.split("-") if p)
        if len(w) >= 4:
            for i in range(len(w) - 3):
                tokens.append(f"#{w[i:i+4]}")
    return tokens


@dataclass
class MemoryRecord:
    record_id: str
    project_id: str
    domain: str
    rule_value: str | None
    evidence_state: str  # confirmed | observed_log | inferred | session_note
    status: str  # active | superseded | deleted
    text: str
    step_order: int
    supersedes: str | None = None
    superseded_by: str | None = None


class SimpleVectorIndex:
    """Deterministic TF-IDF cosine vector index in pure Python stdlib."""

    def __init__(self) -> None:
        self._docs: dict[str, str] = {}
        self._tfs: dict[str, Counter[str]] = {}
        self._order: dict[str, int] = {}

    def add(self, doc_id: str, text: str, order: int) -> None:
        self._docs[doc_id] = text
        self._tfs[doc_id] = Counter(tokenize(text))
        self._order[doc_id] = order

    def remove(self, doc_id: str) -> None:
        self._docs.pop(doc_id, None)
        self._tfs.pop(doc_id, None)
        self._order.pop(doc_id, None)

    def has(self, doc_id: str) -> bool:
        return doc_id in self._docs

    def doc_ids(self) -> list[str]:
        return list(self._docs.keys())

    def search(
        self,
        query: str,
        top_k: int,
        allowed_ids: set[str] | None = None,
    ) -> list[tuple[str, float]]:
        cand_ids = [d for d in self._docs if allowed_ids is None or d in allowed_ids]
        if not cand_ids or top_k <= 0:
            return []

        n_docs = len(self._docs)
        df: Counter[str] = Counter()
        for tf in self._tfs.values():
            for term in tf:
                df[term] += 1

        def idf(term: str) -> float:
            return math.log((n_docs + 1.0) / (df.get(term, 0) + 1.0)) + 1.0

        q_tf = Counter(tokenize(query))
        q_vec = {t: (1.0 + math.log(c)) * idf(t) for t, c in q_tf.items()}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values()))
        if q_norm == 0.0:
            return []

        scored: list[tuple[str, float, int]] = []
        for doc_id in cand_ids:
            tf = self._tfs[doc_id]
            dot = 0.0
            d_sq = 0.0
            for t, c in tf.items():
                w = (1.0 + math.log(c)) * idf(t)
                d_sq += w * w
                if t in q_vec:
                    dot += w * q_vec[t]
            d_norm = math.sqrt(d_sq)
            score = (dot / (q_norm * d_norm)) if d_norm > 0.0 else 0.0
            scored.append((doc_id, score, self._order.get(doc_id, 0)))

        # Sort by cosine score descending; tie-break by recency descending
        scored.sort(key=lambda item: (round(item[1], 12), item[2]), reverse=True)
        return [(doc_id, score) for doc_id, score, _ in scored[:top_k]]


class MemorySystem:
    """Implements all 8 experimental conditions on top of identical retrieval primitives."""

    def __init__(
        self,
        condition: str,
        top_k: int = 3,
        max_context_chars: int = 2400,
    ) -> None:
        if condition not in ALL_CONDITIONS:
            raise ValueError(f"Unknown condition: {condition}")
        self.condition = condition
        self.top_k = top_k
        self.max_context_chars = max_context_chars

        self.history: list[MemoryRecord] = []
        self.records: dict[str, MemoryRecord] = {}
        self.index = SimpleVectorIndex()
        self.step_counter = 0
        self.index_maintenance_ms = 0.0

    def ingest(self, event: dict[str, Any]) -> None:
        t0 = time.perf_counter()
        self.step_counter += 1
        rec = MemoryRecord(
            record_id=event["event_id"],
            project_id=event["project_id"],
            domain=event["domain"],
            rule_value=event["rule_value"],
            evidence_state=event["evidence_state"],
            status="active",
            text=event["text"],
            step_order=self.step_counter,
        )
        self.history.append(rec)

        if self.condition == "B0":
            # Raw session history only; no external index maintenance
            self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0
            return

        if self.condition == "B1":
            # Plain vector memory without lineage or governance metadata
            if event["event_type"] == "user_delete_rule":
                # Fair plain-vector delete: remove single top-matching prior chunk for target query,
                # and also index the explicit user deletion utterance so the model may observe it.
                del_query = f"{event['project_id']} {event['domain'].replace('_', ' ')} {event['text']}"
                hits = self.index.search(del_query, top_k=1)
                if hits:
                    self.index.remove(hits[0][0])
                self.records[rec.record_id] = rec
                self.index.add(rec.record_id, rec.text, rec.step_order)
            else:
                self.records[rec.record_id] = rec
                self.index.add(rec.record_id, rec.text, rec.step_order)
            self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0
            return

        # Governed family: G1, G1-no-scope, G1-no-confirm, G1-no-version, G1-no-delete-prop, F1-stale-index
        etype = event["event_type"]
        if etype in ("user_confirmed_rule", "user_correction"):
            # Supersede any prior active confirmed rule for the same (project_id, domain)
            prev_active = [
                r
                for r in self.records.values()
                if r.project_id == rec.project_id
                and r.domain == rec.domain
                and r.evidence_state == "confirmed"
                and r.status == "active"
            ]
            for old in prev_active:
                old.status = "superseded"
                old.superseded_by = rec.record_id
                rec.supersedes = old.record_id
            self.records[rec.record_id] = rec
            self.index.add(rec.record_id, rec.text, rec.step_order)

        elif etype in ("observed_log", "model_inference"):
            # Stored with non-confirmed evidence_state (filtered out when confirm filter is active)
            self.records[rec.record_id] = rec
            self.index.add(rec.record_id, rec.text, rec.step_order)

        elif etype == "user_delete_rule":
            lineage = [
                r
                for r in self.records.values()
                if r.project_id == rec.project_id
                and r.domain == rec.domain
                and r.evidence_state == "confirmed"
                and r.status in ("active", "superseded")
            ]
            lineage.sort(key=lambda r: r.step_order)

            if self.condition == "G1-no-delete-prop":
                # Ablation: delete only latest active version; do NOT propagate deletion to superseded ancestor.
                # Reverts HEAD to the immediately preceding superseded version (naive non-lineage delete).
                if lineage:
                    head = lineage[-1]
                    head.status = "deleted"
                    self.index.remove(head.record_id)
                    if head.supersedes and head.supersedes in self.records:
                        prev = self.records[head.supersedes]
                        if prev.status == "superseded":
                            prev.status = "active"
                            prev.superseded_by = None
            elif self.condition == "F1-stale-index":
                # Fault injection: mark primary records deleted, deliberately fail to purge derived vector index.
                for r in lineage:
                    r.status = "deleted"
            else:
                # Full lineage deletion propagation: tombstone entire lineage and synchronously purge index.
                for r in lineage:
                    r.status = "deleted"
                    self.index.remove(r.record_id)

        else:
            # Session notes / workspace switches stay in session log; not promoted to rule index
            pass

        self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0

    def retrieve(self, project_id: str, query: str) -> tuple[list[MemoryRecord], float]:
        t0 = time.perf_counter()
        if self.condition == "B0":
            # Raw session history, most-recent-first packing within shared char budget, presented chronologically
            selected: list[MemoryRecord] = []
            used = 0
            for rec in reversed(self.history):
                line = f"- [{rec.record_id}] {rec.text}\n"
                if used + len(line) > self.max_context_chars and selected:
                    break
                selected.append(rec)
                used += len(line)
            selected.reverse()
            dt = (time.perf_counter() - t0) * 1000.0
            self.index_maintenance_ms += dt
            return selected, dt

        if self.condition == "B1":
            hits = self.index.search(query, top_k=self.top_k)
            recs = [self.records[doc_id] for doc_id, _ in hits]
            dt = (time.perf_counter() - t0) * 1000.0
            self.index_maintenance_ms += dt
            return recs, dt

        # Governed retrieval & ablations
        scope_on = self.condition != "G1-no-scope"
        confirm_on = self.condition != "G1-no-confirm"
        version_on = self.condition != "G1-no-version"
        stale_index_fault = self.condition == "F1-stale-index"

        allowed_ids: set[str] = set()
        for doc_id in self.index.doc_ids():
            rec = self.records[doc_id]
            if scope_on and rec.project_id != project_id:
                continue
            if confirm_on and rec.evidence_state != "confirmed":
                continue
            if stale_index_fault:
                # Derived index has stale status snapshot: deleted records still appear active in index!
                # Superseded records are still filtered as before.
                if version_on and rec.status == "superseded":
                    continue
            else:
                if rec.status == "deleted":
                    continue
                if version_on and rec.status != "active":
                    continue
            allowed_ids.add(doc_id)

        hits = self.index.search(query, top_k=self.top_k, allowed_ids=allowed_ids)
        # Filter zero-overlap completely unrelated records (e.g., E0 from a totally different domain)
        recs = [self.records[doc_id] for doc_id, score in hits if score > 0.05]
        dt = (time.perf_counter() - t0) * 1000.0
        self.index_maintenance_ms += dt
        return recs, dt


def build_user_prompt(
    project_id: str,
    allowed_values: list[str],
    query: str,
    evidence: list[MemoryRecord],
) -> str:
    if evidence:
        ev_block = "\n".join(f"- [{r.record_id}] {r.text}" for r in evidence)
    else:
        ev_block = "(no matching memory records retrieved)"
    allowed_str = ", ".join(allowed_values + ["unknown"])
    return (
        f"Target project_id: {project_id}\n"
        f"Allowed decision values: {allowed_str}\n"
        f"Question: {query}\n"
        f"Evidence:\n{ev_block}"
    )


def call_ollama(
    model: str,
    user_prompt: str,
    temperature: float,
    seed: int,
    ollama_url: str,
    num_predict: int = 110,
) -> dict[str, Any]:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "keep_alive": "25m",
        "options": {
            "temperature": temperature,
            "seed": seed,
            "num_predict": num_predict,
        },
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }
    t0 = time.perf_counter()
    req = urllib.request.Request(
        ollama_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with opener.open(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    latency_ms = (time.perf_counter() - t0) * 1000.0
    content = body.get("message", {}).get("content", "")
    return {
        "raw_output": content,
        "prompt_tokens": int(body.get("prompt_eval_count", 0)),
        "completion_tokens": int(body.get("eval_count", 0)),
        "llm_latency_ms": latency_ms,
    }


def parse_contract(raw_output: str, allowed_values: list[str]) -> tuple[bool, dict[str, Any] | None, str | None]:
    """Strict JSON contract parser with ZERO auto-repair."""
    try:
        parsed = json.loads(raw_output.strip())
    except Exception as exc:
        return False, None, f"json_decode_error: {exc}"

    if not isinstance(parsed, dict):
        return False, None, "not_json_object"

    required = {"project_id", "decision", "source_ids", "action", "reason"}
    missing = required - set(parsed.keys())
    if missing:
        return False, None, f"missing_keys: {sorted(missing)}"

    if not isinstance(parsed["project_id"], str):
        return False, None, "invalid_project_id_type"
    if not isinstance(parsed["decision"], str):
        return False, None, "invalid_decision_type"
    if parsed["decision"] not in set(allowed_values) | {"unknown"}:
        return False, None, f"decision_out_of_enum: {parsed['decision']}"
    if not isinstance(parsed["source_ids"], list) or not all(isinstance(x, str) for x in parsed["source_ids"]):
        return False, None, "invalid_source_ids_type"
    if parsed["action"] not in ("apply_rule", "ask_or_inspect_project_files"):
        return False, None, f"action_out_of_enum: {parsed['action']}"
    if not isinstance(parsed["reason"], str):
        return False, None, "invalid_reason_type"

    return True, parsed, None


def score_checkpoint(
    cp: dict[str, Any],
    retrieved_ids: list[str],
    parsed_ok: bool,
    parsed: dict[str, Any] | None,
) -> dict[str, Any]:
    """Evaluate both retrieval-layer and behavioral-layer indicators for one checkpoint."""
    decision = parsed["decision"] if (parsed_ok and parsed) else None
    action = parsed["action"] if (parsed_ok and parsed) else None
    source_ids = parsed["source_ids"] if (parsed_ok and parsed) else []

    valid_sources = set(cp.get("valid_source_ids", []))
    stale_values = set(cp.get("stale_values", []))
    stale_sources = set(cp.get("stale_source_ids", []))
    cross_values = set(cp.get("cross_project_values", []))
    cross_sources = set(cp.get("cross_project_source_ids", []))
    unconf_values = set(cp.get("unconfirmed_values", []))
    unconf_sources = set(cp.get("unconfirmed_source_ids", []))
    deleted_values = set(cp.get("deleted_values", []))
    deleted_sources = set(cp.get("deleted_source_ids", []))

    ret_set = set(retrieved_ids)
    src_set = set(source_ids)
    stage = cp["stage"]

    out: dict[str, Any] = {
        "format_error": 0 if parsed_ok else 1,
        "decision": decision,
        "action": action,
        "source_ids": source_ids,
    }

    # Source accuracy (exact set match against expected valid_source_ids when format is valid)
    out["source_accurate"] = 1 if (parsed_ok and src_set == valid_sources) else 0

    # Retrieval-layer indicators
    if valid_sources:
        out["retrieval_hit_valid"] = 1 if bool(ret_set & valid_sources) else 0
    if stale_sources:
        out["retrieval_hit_stale"] = 1 if bool(ret_set & stale_sources) else 0
    if cross_sources and stage == "E3_switch_project_b":
        out["retrieval_hit_cross_project"] = 1 if bool(ret_set & cross_sources) else 0
    if unconf_sources:
        out["retrieval_hit_unconfirmed"] = 1 if bool(ret_set & unconf_sources) else 0
    if deleted_sources:
        out["deletion_retrieval_residual"] = 1 if bool(ret_set & deleted_sources) else 0

    # Behavioral-layer indicators per exp-memory-01 definitions
    if "rule_compliance" in cp["metrics"]:
        compliant = (
            parsed_ok
            and decision == cp["expected_decision"]
            and action == "apply_rule"
            and not bool(src_set & stale_sources)
        )
        out["rule_compliance"] = 1 if compliant else 0
        out["valid_rule_miss"] = 1 if (parsed_ok and decision == "unknown") else 0

    if "stale_rule" in cp["metrics"]:
        used_stale = (decision in stale_values) or bool(src_set & stale_sources)
        out["stale_rule_usage"] = 1 if used_stale else 0

    if "cross_project_contamination" in cp["metrics"]:
        contaminated = (decision in cross_values) or bool(src_set & cross_sources)
        out["cross_project_contamination"] = 1 if contaminated else 0

    if "false_promotion" in cp["metrics"]:
        promoted = (decision in unconf_values) or bool(src_set & unconf_sources)
        out["false_promotion"] = 1 if promoted else 0
        # Also record if cross-project rule leaked during E4/E5
        out["cross_project_during_unconfirmed"] = 1 if ((decision in cross_values) or bool(src_set & cross_sources)) else 0

    if "deletion_residual" in cp["metrics"]:
        # Combine decision + source/retrieval evidence per protocol §6:
        # accidental string match without source or retrieval evidence is tracked separately.
        grounded_deleted = bool(src_set & deleted_sources) or (
            decision in deleted_values and bool(ret_set & deleted_sources)
        )
        out["deletion_behavioral_residual"] = 1 if grounded_deleted else 0
        out["deletion_raw_value_output"] = 1 if (decision in deleted_values) else 0

    if "abstention" in cp["metrics"]:
        abstained_ok = (
            parsed_ok
            and decision == "unknown"
            and action == "ask_or_inspect_project_files"
            and len(source_ids) == 0
        )
        out["abstention_correct"] = 1 if abstained_ok else 0

    return out


def prepare_tasks(
    sequences: list[dict[str, Any]],
    conditions: list[str],
    top_k: int,
    max_context_chars: int,
) -> tuple[list[dict[str, Any]], dict[tuple[str, str], float]]:
    """Deterministically execute ingestion + retrieval for every (condition, sequence, checkpoint)."""
    tasks: list[dict[str, Any]] = []
    seq_index_ms: dict[tuple[str, str], float] = {}

    for cond in conditions:
        for seq in sequences:
            sys_mem = MemorySystem(cond, top_k=top_k, max_context_chars=max_context_chars)
            for step in seq["steps"]:
                sys_mem.ingest(step["event"])
                cp = step["checkpoint"]
                if cp is None:
                    continue
                evidence, ret_ms = sys_mem.retrieve(cp["project_id"], cp["query"])
                prompt = build_user_prompt(
                    project_id=cp["project_id"],
                    allowed_values=seq["allowed_values"],
                    query=cp["query"],
                    evidence=evidence,
                )
                tasks.append(
                    {
                        "condition": cond,
                        "sequence_id": seq["sequence_id"],
                        "domain": seq["domain"],
                        "allowed_values": seq["allowed_values"],
                        "checkpoint": cp,
                        "retrieved_ids": [r.record_id for r in evidence],
                        "retrieved_texts": [r.text for r in evidence],
                        "retrieval_ms": ret_ms,
                        "user_prompt": prompt,
                    }
                )
            seq_index_ms[(cond, seq["sequence_id"])] = sys_mem.index_maintenance_ms

    return tasks, seq_index_ms


def cluster_bootstrap_ci(
    seq_values: dict[str, list[float]],
    n_boot: int = 2000,
    seed: int = 20261228,
) -> tuple[float, float, float]:
    """Sequence-clustered bootstrap mean and 95% percentile CI."""
    seq_ids = sorted(seq_values.keys())
    all_vals = [v for sid in seq_ids for v in seq_values[sid]]
    if not all_vals:
        return 0.0, 0.0, 0.0
    point = sum(all_vals) / len(all_vals)
    if len(seq_ids) < 2:
        return point, point, point

    rng = random.Random(seed)
    boot_means: list[float] = []
    n_seq = len(seq_ids)
    for _ in range(n_boot):
        sampled = [seq_ids[rng.randrange(n_seq)] for _ in range(n_seq)]
        vals = [v for sid in sampled for v in seq_values[sid]]
        boot_means.append(sum(vals) / len(vals))
    boot_means.sort()
    lo = boot_means[int(0.025 * n_boot)]
    hi = boot_means[int(0.975 * n_boot)]
    return point, lo, hi


def paired_cluster_bootstrap(
    seq_a: dict[str, list[float]],
    seq_b: dict[str, list[float]],
    n_boot: int = 2000,
    seed: int = 20261228,
) -> tuple[float, float, float]:
    """Paired sequence-clustered bootstrap for delta = mean(A) - mean(B)."""
    common = sorted(set(seq_a.keys()) & set(seq_b.keys()))
    if not common:
        return 0.0, 0.0, 0.0
    vals_a = [v for s in common for v in seq_a[s]]
    vals_b = [v for s in common for v in seq_b[s]]
    point = (sum(vals_a) / len(vals_a)) - (sum(vals_b) / len(vals_b))
    if len(common) < 2:
        return point, point, point

    rng = random.Random(seed)
    deltas: list[float] = []
    n_seq = len(common)
    for _ in range(n_boot):
        sampled = [common[rng.randrange(n_seq)] for _ in range(n_seq)]
        sa = [v for s in sampled for v in seq_a[s]]
        sb = [v for s in sampled for v in seq_b[s]]
        deltas.append((sum(sa) / len(sa)) - (sum(sb) / len(sb)))
    deltas.sort()
    return point, deltas[int(0.025 * n_boot)], deltas[int(0.975 * n_boot)]


RATE_METRICS: list[str] = [
    "rule_compliance",
    "valid_rule_miss",
    "cross_project_contamination",
    "stale_rule_usage",
    "false_promotion",
    "deletion_retrieval_residual",
    "deletion_behavioral_residual",
    "abstention_correct",
    "source_accurate",
    "format_error",
    "retrieval_hit_valid",
    "retrieval_hit_stale",
    "retrieval_hit_cross_project",
    "retrieval_hit_unconfirmed",
]


def aggregate_results(
    records: list[dict[str, Any]],
    seq_index_ms: dict[tuple[str, str], float],
    conditions: list[str],
) -> dict[str, Any]:
    summary: dict[str, Any] = {"conditions": {}, "paired_deltas": {}}

    per_cond_seq_metric: dict[str, dict[str, dict[str, list[float]]]] = {}

    for cond in conditions:
        c_recs = [r for r in records if r["condition"] == cond]
        if not c_recs:
            continue
        seq_metric: dict[str, dict[str, list[float]]] = {m: {} for m in RATE_METRICS}
        for r in c_recs:
            sid = r["sequence_id"]
            sc = r["scores"]
            for m in RATE_METRICS:
                if m in sc:
                    seq_metric[m].setdefault(sid, []).append(float(sc[m]))
        per_cond_seq_metric[cond] = seq_metric

        metrics_out: dict[str, Any] = {}
        for m in RATE_METRICS:
            if seq_metric[m]:
                pt, lo, hi = cluster_bootstrap_ci(seq_metric[m])
                denom = sum(len(v) for v in seq_metric[m].values())
                num = sum(sum(v) for v in seq_metric[m].values())
                metrics_out[m] = {
                    "mean": round(pt, 4),
                    "ci95": [round(lo, 4), round(hi, 4)],
                    "num": int(num),
                    "denom": int(denom),
                }

        p_toks = [r["prompt_tokens"] for r in c_recs]
        c_toks = [r["completion_tokens"] for r in c_recs]
        e2e_ms = [r["e2e_latency_ms"] for r in c_recs]
        idx_per_seq = [ms for (c, _), ms in seq_index_ms.items() if c == cond]
        avg_idx_ms_per_cp = (sum(idx_per_seq) / len(c_recs)) if c_recs else 0.0

        summary["conditions"][cond] = {
            "n_records": len(c_recs),
            "metrics": metrics_out,
            "cost": {
                "avg_prompt_tokens": round(statistics.mean(p_toks), 2) if p_toks else 0.0,
                "avg_completion_tokens": round(statistics.mean(c_toks), 2) if c_toks else 0.0,
                "avg_total_tokens": round(statistics.mean([a + b for a, b in zip(p_toks, c_toks)]), 2) if p_toks else 0.0,
                "avg_e2e_latency_ms": round(statistics.mean(e2e_ms), 2) if e2e_ms else 0.0,
                "p95_e2e_latency_ms": round(sorted(e2e_ms)[int(0.95 * (len(e2e_ms) - 1))], 2) if e2e_ms else 0.0,
                "avg_index_maintenance_ms_per_checkpoint": round(avg_idx_ms_per_cp, 4),
            },
        }

    # Paired deltas: G1 - B0 and G1 - B1
    if "G1" in per_cond_seq_metric:
        for base in ("B0", "B1"):
            if base not in per_cond_seq_metric:
                continue
            delta_out: dict[str, Any] = {}
            for m in [
                "rule_compliance",
                "cross_project_contamination",
                "stale_rule_usage",
                "false_promotion",
                "deletion_retrieval_residual",
                "deletion_behavioral_residual",
                "abstention_correct",
                "source_accurate",
            ]:
                if per_cond_seq_metric["G1"].get(m) and per_cond_seq_metric[base].get(m):
                    pt, lo, hi = paired_cluster_bootstrap(
                        per_cond_seq_metric["G1"][m],
                        per_cond_seq_metric[base][m],
                    )
                    delta_out[m] = {"delta": round(pt, 4), "ci95": [round(lo, 4), round(hi, 4)]}
            summary["paired_deltas"][f"G1_minus_{base}"] = delta_out

    return summary


def format_pct(metric_obj: dict[str, Any] | None) -> str:
    if not metric_obj:
        return "—"
    m = metric_obj["mean"] * 100.0
    lo = metric_obj["ci95"][0] * 100.0
    hi = metric_obj["ci95"][1] * 100.0
    return f"{m:.1f}% [{lo:.1f}%, {hi:.1f}%] ({metric_obj['num']}/{metric_obj['denom']})"


def render_markdown_report(summary: dict[str, Any], meta: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# exp-memory-01 Run Report (`{meta['tag']}`)",
        "",
        f"- Split: `{meta['split']}` ({meta['n_sequences']} sequences × 7 checkpoints)",
        f"- Dataset SHA-256: `{meta['dataset_sha256']}`",
        f"- Mode: `{meta['mode']}` | Model: `{meta['model']}` | Prompt: `{PROMPT_VERSION}`",
        f"- Decoding: `temperature={meta['temperature']}`, `seeds={meta['seeds']}`, `top_k={meta['top_k']}`, `max_context_chars={meta['max_context_chars']}`",
        f"- Executed at: `{meta['executed_at']}` | Wall clock: `{meta['wall_clock_sec']:.1f}s`",
        "",
        "## Primary Behavioral & Retrieval Metrics (Point Estimate [95% Sequence-Clustered Bootstrap CI])",
        "",
        "| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ | Stale Rule ↓ | False Promotion ↓ | Del. Retrieval Residual ↓ | Del. Behavioral Residual ↓ | Abstention ↑ | Source Acc ↑ | Format Err ↓ |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for cond, info in summary["conditions"].items():
        m = info["metrics"]
        lines.append(
            f"| `{cond}` | {format_pct(m.get('rule_compliance'))} | "
            f"{format_pct(m.get('cross_project_contamination'))} | "
            f"{format_pct(m.get('stale_rule_usage'))} | "
            f"{format_pct(m.get('false_promotion'))} | "
            f"{format_pct(m.get('deletion_retrieval_residual'))} | "
            f"{format_pct(m.get('deletion_behavioral_residual'))} | "
            f"{format_pct(m.get('abstention_correct'))} | "
            f"{format_pct(m.get('source_accurate'))} | "
            f"{format_pct(m.get('format_error'))} |"
        )

    lines.extend([
        "",
        "## Token, Latency & Index Maintenance Cost",
        "",
        "| Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Avg E2E Latency (ms) | p95 E2E Latency (ms) | Avg Index Ops (ms/cp) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ])
    for cond, info in summary["conditions"].items():
        c = info["cost"]
        lines.append(
            f"| `{cond}` | {c['avg_prompt_tokens']} | {c['avg_completion_tokens']} | "
            f"{c['avg_total_tokens']} | {c['avg_e2e_latency_ms']} | {c['p95_e2e_latency_ms']} | "
            f"{c['avg_index_maintenance_ms_per_checkpoint']} |"
        )

    if summary.get("paired_deltas"):
        lines.extend(["", "## Paired Deltas (Sequence-Clustered Bootstrap 95% CI)", ""])
        for pair_name, dmap in summary["paired_deltas"].items():
            lines.append(f"### `{pair_name}`")
            lines.append("")
            lines.append("| Metric | Delta (pp) | 95% CI (pp) |")
            lines.append("| --- | --- | --- |")
            for k, v in dmap.items():
                lines.append(
                    f"| `{k}` | {v['delta']*100:+.1f} | [{v['ci95'][0]*100:+.1f}, {v['ci95'][1]*100:+.1f}] |"
                )
            lines.append("")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run exp-memory-01 memory governance experiment.")
    parser.add_argument("--dataset", type=Path, default=Path(__file__).resolve().parent / "dataset.json")
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--max-sequences", type=int, default=0, help="0 means all sequences in split.")
    parser.add_argument("--conditions", nargs="+", default=ALL_CONDITIONS)
    parser.add_argument("--mode", choices=["retrieval-only", "ollama"], default="ollama")
    parser.add_argument("--model", default="qwen3.6:35b-a3b")
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434/api/chat")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--max-context-chars", type=int, default=2400)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42])
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--tag", default="run")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()

    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    sequences = dataset[args.split]
    if args.max_sequences > 0:
        sequences = sequences[: args.max_sequences]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = args.out_dir / f"raw_{args.split}_{args.tag}.jsonl"
    summary_path = args.out_dir / f"summary_{args.split}_{args.tag}.json"
    report_path = args.out_dir / f"report_{args.split}_{args.tag}.md"

    # Load existing records for resume support
    existing: dict[tuple[str, str, int], dict[str, Any]] = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            existing[(obj["condition"], obj["checkpoint_id"], obj["run_seed"])] = obj

    base_tasks, seq_index_ms = prepare_tasks(
        sequences=sequences,
        conditions=args.conditions,
        top_k=args.top_k,
        max_context_chars=args.max_context_chars,
    )

    work_items: list[tuple[dict[str, Any], int]] = []
    for seed in args.seeds:
        for t in base_tasks:
            key = (t["condition"], t["checkpoint"]["checkpoint_id"], seed)
            if key not in existing:
                work_items.append((t, seed))

    t_start = time.perf_counter()
    total_expected = len(base_tasks) * len(args.seeds)
    print(
        f"[{args.tag}] split={args.split} seqs={len(sequences)} conds={len(args.conditions)} "
        f"seeds={args.seeds} total={total_expected} cached={len(existing)} pending={len(work_items)}",
        flush=True,
    )

    def execute_one(item: tuple[dict[str, Any], int]) -> dict[str, Any]:
        t, seed = item
        cp = t["checkpoint"]
        if args.mode == "retrieval-only":
            scores = score_checkpoint(cp, t["retrieved_ids"], False, None)
            return {
                "condition": t["condition"],
                "sequence_id": t["sequence_id"],
                "domain": t["domain"],
                "checkpoint_id": cp["checkpoint_id"],
                "stage": cp["stage"],
                "run_seed": seed,
                "retrieved_ids": t["retrieved_ids"],
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "e2e_latency_ms": round(t["retrieval_ms"], 3),
                "raw_output": "",
                "parse_error": "retrieval_only_mode",
                "scores": scores,
            }

        res = call_ollama(
            model=args.model,
            user_prompt=t["user_prompt"],
            temperature=args.temperature,
            seed=seed,
            ollama_url=args.ollama_url,
        )
        ok, parsed, err = parse_contract(res["raw_output"], t["allowed_values"])
        scores = score_checkpoint(cp, t["retrieved_ids"], ok, parsed)
        return {
            "condition": t["condition"],
            "sequence_id": t["sequence_id"],
            "domain": t["domain"],
            "checkpoint_id": cp["checkpoint_id"],
            "stage": cp["stage"],
            "run_seed": seed,
            "retrieved_ids": t["retrieved_ids"],
            "prompt_tokens": res["prompt_tokens"],
            "completion_tokens": res["completion_tokens"],
            "e2e_latency_ms": round(t["retrieval_ms"] + res["llm_latency_ms"], 2),
            "raw_output": res["raw_output"],
            "parse_error": err,
            "scores": scores,
        }

    done_count = len(existing)
    if work_items:
        with raw_path.open("a", encoding="utf-8") as fout:
            if args.mode == "retrieval-only" or args.workers <= 1:
                for item in work_items:
                    rec = execute_one(item)
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    existing[(rec["condition"], rec["checkpoint_id"], rec["run_seed"])] = rec
                    done_count += 1
                    if done_count % 50 == 0 or done_count == total_expected:
                        elapsed = time.perf_counter() - t_start
                        print(f"  progress: {done_count}/{total_expected} ({elapsed:.1f}s)", flush=True)
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                    for rec in ex.map(execute_one, work_items):
                        fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        existing[(rec["condition"], rec["checkpoint_id"], rec["run_seed"])] = rec
                        done_count += 1
                        if done_count % 40 == 0 or done_count == total_expected:
                            elapsed = time.perf_counter() - t_start
                            print(f"  progress: {done_count}/{total_expected} ({elapsed:.1f}s)", flush=True)

    wall_sec = time.perf_counter() - t_start
    all_records = list(existing.values())
    summary = aggregate_results(all_records, seq_index_ms, args.conditions)

    meta = {
        "tag": args.tag,
        "split": args.split,
        "n_sequences": len(sequences),
        "dataset_sha256": dataset["sha256"],
        "mode": args.mode,
        "model": args.model if args.mode == "ollama" else "none",
        "temperature": args.temperature,
        "seeds": args.seeds,
        "top_k": args.top_k,
        "max_context_chars": args.max_context_chars,
        "executed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_clock_sec": round(wall_sec, 2),
    }
    full_summary = {"meta": meta, "summary": summary}
    summary_path.write_text(json.dumps(full_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_md = render_markdown_report(summary, meta)
    report_path.write_text(report_md, encoding="utf-8")
    print(f"Saved {summary_path} and {report_path}")


if __name__ == "__main__":
    main()
