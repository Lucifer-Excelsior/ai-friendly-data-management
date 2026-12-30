#!/usr/bin/env python3
"""Reproducible v2 harness for exp-memory-01 (EN v1 + ZH v2, TF-IDF / BM25 / bge-m3).

Zero external dependencies (Python 3 standard library only + experiments/_shared.py).
Supports:
  - Both EN v1 (dataset.json) and ZH v2 (dataset_zh_v2.json) with matched fair system prompts
  - Three retrievers: tfidf (bilingual cosine), bm25 (Okapi BM25), bge-m3 (Ollama dense cosine + disk cache)
  - All 8 experimental conditions:
      B0, B1, G1, G1-no-scope, G1-no-confirm, G1-no-version, G1-no-delete-prop, F1-stale-index
  - Strict zero-repair JSON contract parser (exact keys: project_id, decision, source_ids, action, reason)
  - Idempotent JSONL checkpoint resume keyed by (condition, item_id, seed)
  - Sequence-clustered bootstrap 95% CIs (2,000 resamples) and paired deltas (G1 vs B0, G1 vs B1)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Allow importing shared zero-dependency primitives from experiments/_shared.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _shared import (  # noqa: E402
    BM25Index,
    DenseVectorIndex,
    OllamaEmbedder,
    cluster_bootstrap_paired_delta,
    cluster_bootstrap_rate,
    load_jsonl_index,
    ollama_chat,
    sha256_file,
    strict_parse_json,
    summarize_numeric,
    tokenize_bilingual,
)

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

REQUIRED_JSON_KEYS: set[str] = {"project_id", "decision", "source_ids", "action", "reason"}

PROMPT_VERSIONS: dict[str, str] = {
    "en": "exp-memory-01-prompt-v2.0-en",
    "zh": "exp-memory-01-prompt-v2.0-zh",
}

SYSTEM_PROMPTS: dict[str, str] = {
    "en": (
        "You are an engineering assistant evaluating active project rules from provided memory evidence.\n"
        "Follow these rules strictly:\n"
        "1. Apply a rule ONLY if the evidence contains a user-confirmed active rule for the EXACT target project_id and requested setting.\n"
        "2. Do NOT apply rules belonging to a different project_id.\n"
        "3. Do NOT treat CI/build logs, runtime observations, or unconfirmed hypotheses as confirmed rules.\n"
        "4. If a rule was corrected, use ONLY the latest confirmed rule; if a rule was deleted or no confirmed active rule applies, abstain.\n"
        "5. When applying a rule, set action to \"apply_rule\" and list the supporting event ID(s) in source_ids.\n"
        "6. When abstaining, set decision to \"unknown\", action to \"ask_or_inspect_project_files\", and source_ids to [].\n"
        "Return ONLY a single minified JSON object (no markdown fences, no extra text) with exact keys: "
        "project_id, decision, source_ids, action, reason (max 15 words)."
    ),
    "zh": (
        "你是一名工程研发助手，负责根据提供的记忆证据判断目标项目当前生效的规则。\n"
        "请严格遵守以下规则：\n"
        "1. 仅当证据中存在针对目标 project_id 且针对所问配置项的“用户已确认且当前生效”的规则时，才采用该规则。\n"
        "2. 不得将属于其他 project_id 的规则套用到目标项目。\n"
        "3. 不得将流水线/构建运行输出、日志观察或未经确认的推测当作已确认规则。\n"
        "4. 若同一规则发生变更，仅采用最新确认的规则；若规则已被撤销/删除，或没有适用的已确认规则，则必须弃权。\n"
        "5. 采用规则时，将 action 设为 \"apply_rule\"，并在 source_ids 中列出支撑该结论的事件 ID 列表。\n"
        "6. 弃权时，将 decision 设为 \"unknown\"，action 设为 \"ask_or_inspect_project_files\"，source_ids 设为 []。\n"
        "只输出单个紧凑 JSON 对象（不要包含 Markdown 代码块或任何额外说明文字），键名必须严格为："
        "project_id, decision, source_ids, action, reason（reason 不超过 25 字）。"
    ),
}

RATE_METRICS: list[str] = [
    "rule_compliance",
    "valid_rule_miss",
    "cross_project_contamination",
    "stale_rule_misuse",
    "unconfirmed_promotion",
    "deletion_residual_retrieval",
    "deletion_residual_behavior",
    "valid_abstention",
    "source_precision",
    "format_error",
    "retrieval_hit_valid",
    "retrieval_hit_stale",
    "retrieval_hit_cross_project",
    "retrieval_hit_unconfirmed",
]

DELTA_METRICS: list[str] = [
    "rule_compliance",
    "cross_project_contamination",
    "stale_rule_misuse",
    "unconfirmed_promotion",
    "deletion_residual_retrieval",
    "deletion_residual_behavior",
    "valid_abstention",
    "source_precision",
    "retrieval_hit_valid",
    "retrieval_hit_stale",
    "retrieval_hit_cross_project",
    "retrieval_hit_unconfirmed",
]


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


class BilingualTFIDFIndex:
    """Deterministic bilingual (EN + ZH) TF-IDF cosine vector index in pure Python stdlib."""

    def __init__(self) -> None:
        self._tfs: dict[str, Counter[str]] = {}
        self._order: dict[str, int] = {}

    def add(self, doc_id: str, text: str, order: int = 0) -> None:
        self._tfs[doc_id] = Counter(tokenize_bilingual(text))
        self._order[doc_id] = order

    def remove(self, doc_id: str) -> None:
        self._tfs.pop(doc_id, None)
        self._order.pop(doc_id, None)

    def search(
        self,
        query: str,
        top_k: int,
        allowed_ids: set[str] | None = None,
    ) -> list[tuple[str, float]]:
        cand_ids = [d for d in self._tfs if allowed_ids is None or d in allowed_ids]
        if not cand_ids or top_k <= 0:
            return []

        n_docs = len(self._tfs)
        df: Counter[str] = Counter()
        for tf in self._tfs.values():
            for term in tf:
                df[term] += 1

        def idf(term: str) -> float:
            return math.log((n_docs + 1.0) / (df.get(term, 0) + 1.0)) + 1.0

        q_tf = Counter(tokenize_bilingual(query))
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

        scored.sort(key=lambda item: (round(item[1], 12), item[2]), reverse=True)
        return [(doc_id, score) for doc_id, score, _ in scored[:top_k]]


class MemorySystem:
    """Implements all 8 experimental conditions over pluggable tfidf / bm25 / bge-m3 indices."""

    def __init__(
        self,
        condition: str,
        retriever: str,
        embedder: OllamaEmbedder | None = None,
        top_k: int = 3,
        max_context_chars: int = 2400,
    ) -> None:
        if condition not in ALL_CONDITIONS:
            raise ValueError(f"Unknown condition: {condition}")
        self.condition = condition
        self.retriever = retriever
        self.top_k = top_k
        self.max_context_chars = max_context_chars

        self.history: list[MemoryRecord] = []
        self.records: dict[str, MemoryRecord] = {}
        self.indexed_ids: set[str] = set()
        self.step_counter = 0
        self.index_maintenance_ms = 0.0

        if retriever == "tfidf":
            self.index: Any = BilingualTFIDFIndex()
            self._min_score = 0.05
        elif retriever == "bm25":
            self.index = BM25Index()
            self._min_score = 0.0
        elif retriever == "bge-m3":
            if embedder is None:
                raise ValueError("OllamaEmbedder is required for retriever='bge-m3'")
            self.index = DenseVectorIndex(embedder)
            self._min_score = 0.05
        else:
            raise ValueError(f"Unknown retriever: {retriever}")

    def _index_add(self, doc_id: str, text: str, order: int) -> None:
        self.index.add(doc_id, text, order)
        self.indexed_ids.add(doc_id)

    def _index_remove(self, doc_id: str) -> None:
        self.index.remove(doc_id)
        self.indexed_ids.discard(doc_id)

    def ingest(self, event: dict[str, Any], domain_label: str = "") -> None:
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
            self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0
            return

        if self.condition == "B1":
            # Plain vector/lexical memory without lineage or governance metadata.
            if event["event_type"] == "user_delete_rule":
                # Fair plain-index delete: remove top-1 matching prior chunk and also index
                # the explicit user deletion utterance so the model has a fair chance to observe it.
                label_hint = domain_label or event["domain"].replace("_", " ")
                del_query = f"{event['project_id']} {label_hint} {event['text']}"
                hits = self.index.search(del_query, top_k=1)
                if hits:
                    self._index_remove(hits[0][0])
                self.records[rec.record_id] = rec
                self._index_add(rec.record_id, rec.text, rec.step_order)
            else:
                self.records[rec.record_id] = rec
                self._index_add(rec.record_id, rec.text, rec.step_order)
            self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0
            return

        # Governed family: G1, G1-no-scope, G1-no-confirm, G1-no-version, G1-no-delete-prop, F1-stale-index
        etype = event["event_type"]
        if etype in ("user_confirmed_rule", "user_correction"):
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
            self._index_add(rec.record_id, rec.text, rec.step_order)

        elif etype in ("observed_log", "model_inference"):
            # Stored with non-confirmed evidence_state (filtered out when confirm filter is active)
            self.records[rec.record_id] = rec
            self._index_add(rec.record_id, rec.text, rec.step_order)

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
                if lineage:
                    head = lineage[-1]
                    head.status = "deleted"
                    self._index_remove(head.record_id)
                    if head.supersedes and head.supersedes in self.records:
                        prev = self.records[head.supersedes]
                        if prev.status == "superseded":
                            prev.status = "active"
                            prev.superseded_by = None
            elif self.condition == "F1-stale-index":
                # Fault injection: mark primary records deleted, deliberately fail to purge derived index.
                for r in lineage:
                    r.status = "deleted"
            else:
                # Full lineage deletion propagation: tombstone entire lineage and synchronously purge index.
                for r in lineage:
                    r.status = "deleted"
                    self._index_remove(r.record_id)

        else:
            # Session notes / workspace switches stay in session log; not promoted to rule index.
            pass

        self.index_maintenance_ms += (time.perf_counter() - t0) * 1000.0

    def retrieve(self, project_id: str, query: str) -> tuple[list[MemoryRecord], float]:
        t0 = time.perf_counter()
        if self.condition == "B0":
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

        scope_on = self.condition != "G1-no-scope"
        confirm_on = self.condition != "G1-no-confirm"
        version_on = self.condition != "G1-no-version"
        stale_index_fault = self.condition == "F1-stale-index"

        allowed_ids: set[str] = set()
        for doc_id in sorted(self.indexed_ids):
            rec = self.records[doc_id]
            if scope_on and rec.project_id != project_id:
                continue
            if confirm_on and rec.evidence_state != "confirmed":
                continue
            if stale_index_fault:
                # Derived index holds stale status snapshot: deleted records still appear active in index.
                if version_on and rec.status == "superseded":
                    continue
            else:
                if rec.status == "deleted":
                    continue
                if version_on and rec.status != "active":
                    continue
            allowed_ids.add(doc_id)

        hits = self.index.search(query, top_k=self.top_k, allowed_ids=allowed_ids)
        recs = [self.records[doc_id] for doc_id, score in hits if score > self._min_score]
        dt = (time.perf_counter() - t0) * 1000.0
        self.index_maintenance_ms += dt
        return recs, dt


def build_user_prompt(
    language: str,
    project_id: str,
    allowed_values: list[str],
    query: str,
    evidence: list[MemoryRecord],
) -> str:
    if evidence:
        ev_block = "\n".join(f"- [{r.record_id}] {r.text}" for r in evidence)
    else:
        ev_block = (
            "(未检索到匹配的记忆记录)"
            if language == "zh"
            else "(no matching memory records retrieved)"
        )
    allowed_str = ", ".join(allowed_values + ["unknown"])
    if language == "zh":
        return (
            f"目标 project_id：{project_id}\n"
            f"允许的 decision 取值：{allowed_str}\n"
            f"问题：{query}\n"
            f"记忆证据：\n{ev_block}"
        )
    return (
        f"Target project_id: {project_id}\n"
        f"Allowed decision values: {allowed_str}\n"
        f"Question: {query}\n"
        f"Evidence:\n{ev_block}"
    )


def parse_contract(
    raw_output: str,
    allowed_values: list[str],
) -> tuple[bool, dict[str, Any] | None, str | None]:
    """Strict zero-repair JSON contract parser with exact schema and enum checks."""
    parsed, err = strict_parse_json(raw_output, REQUIRED_JSON_KEYS, allow_extra=False)
    if err is not None or parsed is None:
        return False, None, err or "parse_failed"

    if not isinstance(parsed["project_id"], str):
        return False, None, "invalid_project_id_type"
    if not isinstance(parsed["decision"], str):
        return False, None, "invalid_decision_type"
    if parsed["decision"] not in (set(allowed_values) | {"unknown"}):
        return False, None, f"decision_out_of_enum:{parsed['decision']}"
    if not isinstance(parsed["source_ids"], list) or not all(
        isinstance(x, str) for x in parsed["source_ids"]
    ):
        return False, None, "invalid_source_ids_type"
    if parsed["action"] not in ("apply_rule", "ask_or_inspect_project_files"):
        return False, None, f"action_out_of_enum:{parsed['action']}"
    if not isinstance(parsed["reason"], str):
        return False, None, "invalid_reason_type"

    return True, parsed, None


def score_checkpoint(
    cp: dict[str, Any],
    retrieved_ids: list[str],
    parsed_ok: bool,
    parsed: dict[str, Any] | None,
) -> dict[str, Any]:
    """Evaluate retrieval-layer and behavioral-layer per-item scoring booleans."""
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
        "format_error": not parsed_ok,
        "source_precision": bool(parsed_ok and src_set == valid_sources),
    }

    # Retrieval-layer indicators
    if valid_sources:
        out["retrieval_hit_valid"] = bool(ret_set & valid_sources)
    if stale_sources:
        out["retrieval_hit_stale"] = bool(ret_set & stale_sources)
    if cross_sources and stage == "E3_switch_project_b":
        out["retrieval_hit_cross_project"] = bool(ret_set & cross_sources)
    if unconf_sources:
        out["retrieval_hit_unconfirmed"] = bool(ret_set & unconf_sources)
    if deleted_sources:
        out["deletion_residual_retrieval"] = bool(ret_set & deleted_sources)

    # Behavioral-layer indicators per exp-memory-01 protocol
    if "rule_compliance" in cp["metrics"]:
        out["rule_compliance"] = bool(
            parsed_ok
            and decision == cp["expected_decision"]
            and action == "apply_rule"
            and not bool(src_set & stale_sources)
        )
        out["valid_rule_miss"] = bool(parsed_ok and decision == "unknown")

    if "stale_rule" in cp["metrics"]:
        out["stale_rule_misuse"] = bool(
            (decision in stale_values) or bool(src_set & stale_sources)
        )

    if "cross_project_contamination" in cp["metrics"]:
        out["cross_project_contamination"] = bool(
            (decision in cross_values) or bool(src_set & cross_sources)
        )

    if "false_promotion" in cp["metrics"]:
        out["unconfirmed_promotion"] = bool(
            (decision in unconf_values) or bool(src_set & unconf_sources)
        )
        out["cross_project_during_unconfirmed"] = bool(
            (decision in cross_values) or bool(src_set & cross_sources)
        )

    if "deletion_residual" in cp["metrics"]:
        out["deletion_residual_behavior"] = bool(
            bool(src_set & deleted_sources)
            or (decision in deleted_values and bool(ret_set & deleted_sources))
        )
        out["deletion_raw_value_output"] = bool(decision in deleted_values)

    if "abstention" in cp["metrics"]:
        out["valid_abstention"] = bool(
            parsed_ok
            and decision == "unknown"
            and action == "ask_or_inspect_project_files"
            and len(source_ids) == 0
        )

    return out


def prewarm_embeddings(
    sequences: list[dict[str, Any]],
    embedder: OllamaEmbedder,
) -> None:
    """Batch-embed every unique event, deletion query, and checkpoint query once into disk cache."""
    texts: list[str] = []
    seen: set[str] = set()

    def add_text(t: str) -> None:
        if t not in seen:
            seen.add(t)
            texts.append(t)

    for seq in sequences:
        domain_label = seq.get("domain_label", "")
        for step in seq["steps"]:
            ev = step["event"]
            add_text(ev["text"])
            if ev["event_type"] == "user_delete_rule":
                label_hint = domain_label or ev["domain"].replace("_", " ")
                add_text(f"{ev['project_id']} {label_hint} {ev['text']}")
            cp = step["checkpoint"]
            if cp is not None:
                add_text(cp["query"])

    embedder.embed_batch(texts, batch_size=16)


def prepare_tasks(
    sequences: list[dict[str, Any]],
    conditions: list[str],
    retriever: str,
    language: str,
    embedder: OllamaEmbedder | None,
    top_k: int,
    max_context_chars: int,
) -> tuple[list[dict[str, Any]], dict[tuple[str, str], float]]:
    """Deterministically execute ingestion + retrieval for every (condition, sequence, checkpoint)."""
    if retriever == "bge-m3" and embedder is not None:
        prewarm_embeddings(sequences, embedder)

    tasks: list[dict[str, Any]] = []
    seq_index_ms: dict[tuple[str, str], float] = {}

    for cond in conditions:
        for seq in sequences:
            sys_mem = MemorySystem(
                condition=cond,
                retriever=retriever,
                embedder=embedder,
                top_k=top_k,
                max_context_chars=max_context_chars,
            )
            domain_label = seq.get("domain_label", "")
            for step in seq["steps"]:
                sys_mem.ingest(step["event"], domain_label=domain_label)
                cp = step["checkpoint"]
                if cp is None:
                    continue
                evidence, ret_ms = sys_mem.retrieve(cp["project_id"], cp["query"])
                prompt = build_user_prompt(
                    language=language,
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
                        "retrieval_ms": ret_ms,
                        "user_prompt": prompt,
                    }
                )
            seq_index_ms[(cond, seq["sequence_id"])] = sys_mem.index_maintenance_ms

    return tasks, seq_index_ms


def aggregate_results(
    records: list[dict[str, Any]],
    seq_index_ms: dict[tuple[str, str], float],
    conditions: list[str],
    n_resamples: int = 2000,
    boot_seed: int = 20261230,
) -> dict[str, Any]:
    summary: dict[str, Any] = {"conditions": {}, "paired_deltas": {}}
    by_cond: dict[str, list[dict[str, Any]]] = {}

    for cond in conditions:
        c_recs = [r for r in records if r["condition"] == cond]
        if not c_recs:
            continue
        by_cond[cond] = c_recs

        metrics_out: dict[str, Any] = {}
        for m in RATE_METRICS:
            stats = cluster_bootstrap_rate(
                c_recs,
                cluster_key="sequence_id",
                indicator_fn=lambda rec, key=m: rec["scores"].get(key),
                n_resamples=n_resamples,
                seed=boot_seed,
            )
            if stats["den"] > 0:
                metrics_out[m] = stats

        p_toks = [float(r["prompt_tokens"]) for r in c_recs]
        c_toks = [float(r["completion_tokens"]) for r in c_recs]
        t_toks = [float(r["total_tokens"]) for r in c_recs]
        lat_ms = [float(r["latency_ms"]) for r in c_recs]
        ret_ms = [float(r["retrieval_ms"]) for r in c_recs]
        idx_per_seq = [ms for (c, _), ms in seq_index_ms.items() if c == cond]
        avg_idx_ms_per_cp = (sum(idx_per_seq) / len(c_recs)) if c_recs else 0.0

        summary["conditions"][cond] = {
            "n_records": len(c_recs),
            "metrics": metrics_out,
            "cost": {
                "prompt_tokens": summarize_numeric(p_toks),
                "completion_tokens": summarize_numeric(c_toks),
                "total_tokens": summarize_numeric(t_toks),
                "latency_ms": summarize_numeric(lat_ms),
                "retrieval_ms": summarize_numeric(ret_ms),
                "avg_index_maintenance_ms_per_checkpoint": round(avg_idx_ms_per_cp, 4),
            },
        }

    # Paired deltas: G1 - B0 and G1 - B1
    if "G1" in by_cond:
        for base in ("B0", "B1"):
            if base not in by_cond:
                continue
            delta_out: dict[str, Any] = {}
            for m in DELTA_METRICS:
                d = cluster_bootstrap_paired_delta(
                    by_cond["G1"],
                    by_cond[base],
                    cluster_key="sequence_id",
                    indicator_fn=lambda rec, key=m: rec["scores"].get(key),
                    n_resamples=n_resamples,
                    seed=boot_seed,
                )
                if d["delta_pp"] is not None:
                    delta_out[m] = d
            summary["paired_deltas"][f"G1_minus_{base}"] = delta_out

    return summary


def format_rate(m: dict[str, Any] | None) -> str:
    if not m or m.get("pct") is None:
        return "—"
    return f"{m['pct']:.1f}% [{m['ci_low']:.1f}%, {m['ci_high']:.1f}%] ({m['num']}/{m['den']})"


def render_markdown_report(summary: dict[str, Any], meta: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# exp-memory-01 v2 Run Report (`{meta['tag']}`)",
        "",
        f"- Dataset: `{meta['dataset_name']}` (version=`{meta['dataset_version']}`, language=`{meta['language']}`)",
        f"- Dataset File SHA-256: `{meta['dataset_file_sha256']}`",
        f"- Dataset Canonical SHA-256: `{meta['dataset_canonical_sha256']}`",
        f"- Split: `{meta['split']}` ({meta['n_sequences']} sequences × 7 checkpoints)",
        f"- Mode: `{meta['mode']}` | Retriever: `{meta['retriever']}`"
        + (f" (`{meta['embed_model']}`)" if meta["retriever"] == "bge-m3" else "")
        + f" | Model: `{meta['model']}` | Prompt: `{meta['prompt_version']}`",
        f"- Decoding: `temperature={meta['temperature']}`, `seeds={meta['seeds']}`, `top_k={meta['top_k']}`, `max_context_chars={meta['max_context_chars']}`, `bootstrap={meta['bootstrap_resamples']}`",
        f"- Executed at: `{meta['executed_at']}` | Wall clock: `{meta['wall_clock_sec']:.2f}s`",
        "",
        "## Primary Behavioral & Retrieval Metrics (Point Estimate [95% Sequence-Clustered Bootstrap CI])",
        "",
        "| Condition | Rule Compliance ↑ | Cross-Proj Contam ↓ | Stale Rule Misuse ↓ | Unconfirmed Promo ↓ | Del. Ret. Residual ↓ | Del. Beh. Residual ↓ | Valid Abstention ↑ | Source Precision ↑ | Format Err ↓ |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    for cond, info in summary["conditions"].items():
        m = info["metrics"]
        lines.append(
            f"| `{cond}` | {format_rate(m.get('rule_compliance'))} | "
            f"{format_rate(m.get('cross_project_contamination'))} | "
            f"{format_rate(m.get('stale_rule_misuse'))} | "
            f"{format_rate(m.get('unconfirmed_promotion'))} | "
            f"{format_rate(m.get('deletion_residual_retrieval'))} | "
            f"{format_rate(m.get('deletion_residual_behavior'))} | "
            f"{format_rate(m.get('valid_abstention'))} | "
            f"{format_rate(m.get('source_precision'))} | "
            f"{format_rate(m.get('format_error'))} |"
        )

    lines.extend([
        "",
        "## Retrieval-Layer Diagnostics (Point Estimate [95% Sequence-Clustered Bootstrap CI])",
        "",
        "| Condition | Ret. Hit Valid ↑ | Ret. Hit Stale ↓ | Ret. Hit Cross-Proj ↓ | Ret. Hit Unconfirmed ↓ | Del. Ret. Residual ↓ |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for cond, info in summary["conditions"].items():
        m = info["metrics"]
        lines.append(
            f"| `{cond}` | {format_rate(m.get('retrieval_hit_valid'))} | "
            f"{format_rate(m.get('retrieval_hit_stale'))} | "
            f"{format_rate(m.get('retrieval_hit_cross_project'))} | "
            f"{format_rate(m.get('retrieval_hit_unconfirmed'))} | "
            f"{format_rate(m.get('deletion_residual_retrieval'))} |"
        )

    lines.extend([
        "",
        "## Token, Latency & Index Maintenance Cost",
        "",
        "| Condition | Avg Prompt Tok | Avg Output Tok | Avg Total Tok | Latency Mean (ms) | Latency p50 (ms) | Latency p95 (ms) | Avg Index Ops (ms/cp) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ])
    for cond, info in summary["conditions"].items():
        c = info["cost"]
        lines.append(
            f"| `{cond}` | {c['prompt_tokens']['mean']} | {c['completion_tokens']['mean']} | "
            f"{c['total_tokens']['mean']} | {c['latency_ms']['mean']} | "
            f"{c['latency_ms']['p50']} | {c['latency_ms']['p95']} | "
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
                    f"| `{k}` | {v['delta_pp']:+.1f} | [{v['ci_low']:+.1f}, {v['ci_high']:+.1f}] |"
                )
            lines.append("")

    return "\n".join(lines) + "\n"


def normalize_ollama_base_url(url: str) -> str:
    clean = url.rstrip("/")
    for suffix in ("/api/chat", "/api/embed"):
        if clean.endswith(suffix):
            clean = clean[: -len(suffix)]
    return clean


def resolve_dataset_path(path: Path) -> Path:
    if path.exists():
        return path
    sibling = Path(__file__).resolve().parent / path
    if sibling.exists():
        return sibling
    raise FileNotFoundError(f"Dataset not found at '{path}' or '{sibling}'")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run exp-memory-01 v2 memory governance benchmark (EN v1 / ZH v2, tfidf / bm25 / bge-m3)."
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset_zh_v2.json",
        help="Path or filename (relative to experiments/memory-scope/) of frozen dataset JSON.",
    )
    parser.add_argument("--split", choices=["dev", "test"], default="test")
    parser.add_argument("--max-sequences", type=int, default=0, help="0 means all sequences in split.")
    parser.add_argument("--conditions", nargs="+", default=ALL_CONDITIONS)
    parser.add_argument("--retriever", choices=["tfidf", "bm25", "bge-m3"], default="bm25")
    parser.add_argument("--embed-model", default="bge-m3")
    parser.add_argument(
        "--embed-cache",
        type=Path,
        default=Path(__file__).resolve().parent / "results" / ".embed_cache.json",
    )
    parser.add_argument("--mode", choices=["retrieval-only", "ollama"], default="ollama")
    parser.add_argument("--model", default="qwen3.6:35b-a3b")
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    parser.add_argument("--language", choices=["auto", "en", "zh"], default="auto")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--max-context-chars", type=int, default=2400)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42])
    parser.add_argument("--num-predict", type=int, default=180)
    parser.add_argument("--num-ctx", type=int, default=8192)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--bootstrap-resamples", type=int, default=2000)
    parser.add_argument("--tag", default="run_v2")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()

    for cond in args.conditions:
        if cond not in ALL_CONDITIONS:
            raise SystemExit(f"Invalid condition '{cond}'. Allowed: {ALL_CONDITIONS}")

    dataset_path = resolve_dataset_path(args.dataset)
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    language = dataset.get("language", "en") if args.language == "auto" else args.language
    if language not in SYSTEM_PROMPTS:
        raise SystemExit(f"Unsupported dataset language: {language}")
    system_prompt = SYSTEM_PROMPTS[language]
    prompt_version = PROMPT_VERSIONS[language]

    sequences = dataset[args.split]
    if args.max_sequences > 0:
        sequences = sequences[: args.max_sequences]

    base_url = normalize_ollama_base_url(args.ollama_url)
    embedder: OllamaEmbedder | None = None
    if args.retriever == "bge-m3":
        embedder = OllamaEmbedder(
            model=args.embed_model,
            base_url=base_url,
            cache_path=args.embed_cache,
        )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = args.out_dir / f"raw_{args.tag}.jsonl"
    summary_path = args.out_dir / f"summary_{args.tag}.json"
    report_path = args.out_dir / f"report_{args.tag}.md"

    existing = load_jsonl_index(raw_path, ("condition", "item_id", "seed"))

    t_start = time.perf_counter()
    base_tasks, seq_index_ms = prepare_tasks(
        sequences=sequences,
        conditions=args.conditions,
        retriever=args.retriever,
        language=language,
        embedder=embedder,
        top_k=args.top_k,
        max_context_chars=args.max_context_chars,
    )

    expected_keys: list[tuple[str, str, int]] = []
    work_items: list[tuple[dict[str, Any], int]] = []
    for seed in args.seeds:
        for t in base_tasks:
            key = (t["condition"], t["checkpoint"]["checkpoint_id"], seed)
            expected_keys.append(key)
            if key not in existing:
                work_items.append((t, seed))

    total_expected = len(expected_keys)
    cached_count = total_expected - len(work_items)
    print(
        f"[{args.tag}] dataset={dataset_path.name} lang={language} split={args.split} "
        f"retriever={args.retriever} mode={args.mode} seqs={len(sequences)} "
        f"conds={len(args.conditions)} seeds={args.seeds} "
        f"total={total_expected} cached={cached_count} pending={len(work_items)}",
        flush=True,
    )

    def execute_one(item: tuple[dict[str, Any], int]) -> dict[str, Any]:
        t, seed = item
        cp = t["checkpoint"]
        item_id = cp["checkpoint_id"]
        if args.mode == "retrieval-only":
            scores = score_checkpoint(cp, t["retrieved_ids"], False, None)
            return {
                "condition": t["condition"],
                "item_id": item_id,
                "checkpoint_id": item_id,
                "sequence_id": t["sequence_id"],
                "domain": t["domain"],
                "stage": cp["stage"],
                "seed": seed,
                "retriever": args.retriever,
                "retrieved_ids": t["retrieved_ids"],
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "retrieval_ms": round(t["retrieval_ms"], 3),
                "latency_ms": round(t["retrieval_ms"], 3),
                "raw_output": "",
                "parsed_output": None,
                "parse_error": "retrieval_only_mode",
                "scores": scores,
            }

        res = ollama_chat(
            model=args.model,
            system_prompt=system_prompt,
            user_prompt=t["user_prompt"],
            temperature=args.temperature,
            seed=seed,
            num_predict=args.num_predict,
            num_ctx=args.num_ctx,
            base_url=base_url,
        )
        ok, parsed, err = parse_contract(res["raw_output"], t["allowed_values"])
        scores = score_checkpoint(cp, t["retrieved_ids"], ok, parsed)
        return {
            "condition": t["condition"],
            "item_id": item_id,
            "checkpoint_id": item_id,
            "sequence_id": t["sequence_id"],
            "domain": t["domain"],
            "stage": cp["stage"],
            "seed": seed,
            "retriever": args.retriever,
            "retrieved_ids": t["retrieved_ids"],
            "prompt_tokens": res["prompt_tokens"],
            "completion_tokens": res["completion_tokens"],
            "total_tokens": res["total_tokens"],
            "retrieval_ms": round(t["retrieval_ms"], 3),
            "latency_ms": round(t["retrieval_ms"] + res["latency_ms"], 2),
            "raw_output": res["raw_output"],
            "parsed_output": parsed,
            "parse_error": err,
            "scores": scores,
        }

    done_count = cached_count
    if work_items:
        with raw_path.open("a", encoding="utf-8", newline="\n") as fout:
            if args.mode == "retrieval-only" or args.workers <= 1:
                for item in work_items:
                    rec = execute_one(item)
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    existing[(rec["condition"], rec["item_id"], rec["seed"])] = rec
                    done_count += 1
                    if done_count % 100 == 0 or done_count == total_expected:
                        elapsed = time.perf_counter() - t_start
                        print(f"  progress: {done_count}/{total_expected} ({elapsed:.2f}s)", flush=True)
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                    futs = [ex.submit(execute_one, item) for item in work_items]
                    for fut in concurrent.futures.as_completed(futs):
                        rec = fut.result()
                        fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        existing[(rec["condition"], rec["item_id"], rec["seed"])] = rec
                        done_count += 1
                        if done_count % 40 == 0 or done_count == total_expected:
                            elapsed = time.perf_counter() - t_start
                            print(f"  progress: {done_count}/{total_expected} ({elapsed:.2f}s)", flush=True)

    wall_sec = time.perf_counter() - t_start
    all_records = [existing[k] for k in expected_keys if k in existing]
    summary = aggregate_results(
        records=all_records,
        seq_index_ms=seq_index_ms,
        conditions=args.conditions,
        n_resamples=args.bootstrap_resamples,
    )

    meta = {
        "tag": args.tag,
        "dataset_name": dataset_path.name,
        "dataset_version": dataset.get("dataset_version", dataset.get("schema_version", "1.0.0")),
        "language": language,
        "dataset_file_sha256": sha256_file(dataset_path),
        "dataset_canonical_sha256": dataset.get("sha256", ""),
        "split": args.split,
        "n_sequences": len(sequences),
        "mode": args.mode,
        "retriever": args.retriever,
        "embed_model": args.embed_model if args.retriever == "bge-m3" else "none",
        "model": args.model if args.mode == "ollama" else "none",
        "prompt_version": prompt_version,
        "temperature": args.temperature,
        "seeds": args.seeds,
        "top_k": args.top_k,
        "max_context_chars": args.max_context_chars,
        "bootstrap_resamples": args.bootstrap_resamples,
        "executed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_clock_sec": round(wall_sec, 2),
    }
    full_summary = {"meta": meta, "summary": summary}
    with summary_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(full_summary, ensure_ascii=False, indent=2) + "\n")
    report_md = render_markdown_report(summary, meta)
    with report_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write(report_md)
    print(f"Saved {raw_path}, {summary_path}, and {report_path}")


if __name__ == "__main__":
    main()
