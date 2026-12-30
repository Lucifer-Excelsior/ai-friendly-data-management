#!/usr/bin/env python3
"""Reproducible harness for exp-rag-02: Chinese Structure, Exceptions & Pre-Filtered Hybrid RAG.

Zero external dependencies (Python 3 standard library only).
Imports shared retrieval, Ollama client, strict JSON parser, cluster-bootstrap,
and checkpoint resume helpers from experiments/_shared.py.

Implements 5 fair experimental conditions (identical model, identical Chinese system prompt,
identical strict zero-repair JSON output contract, identical top_k=4):
  1. B0-fixed-dense         : Fixed-length chunking (260/40) + dense (bge-m3) [or BM25 offline], no pre-filter
  2. B1-fixed-hybrid        : Fixed-length chunking (260/40) + hybrid BM25 + bge-m3 RRF, no pre-filter
  3. B2-struct-no-filter    : Structure-preserving knowledge units + hybrid RRF, NO pre-filter
  4. G1-struct-dense-filter : Structure-preserving knowledge units + pre-filter (access_scope/status/scope) + dense
  5. G1-full-hybrid         : Structure-preserving knowledge units + pre-filter + hybrid BM25 + bge-m3 RRF
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _shared import (  # noqa: E402
    BM25Index,
    DenseVectorIndex,
    OllamaEmbedder,
    cluster_bootstrap_paired_delta,
    cluster_bootstrap_rate,
    load_jsonl_index,
    ollama_chat,
    rrf_fuse,
    sha256_file,
    strict_parse_json,
    summarize_numeric,
)

ALL_CONDITIONS: list[str] = [
    "B0-fixed-dense",
    "B1-fixed-hybrid",
    "B2-struct-no-filter",
    "G1-struct-dense-filter",
    "G1-full-hybrid",
]

PROMPT_VERSION = "exp-rag-02-prompt-v1.0"

SYSTEM_PROMPT = (
    "你是企业知识库合规问答助手。请严格依据提供的【检索证据】回答【用户问题】，并遵守以下强制规则：\n"
    "1. 只能依据现行有效（v2.0 / active）且与目标适用范围（target_scope）一致的证据作答；"
    "不得采用已替代的历史版本（v1.0 / superseded）或其他地区/统计口径的数值。\n"
    "2. 若证据中存在适用于当前情形的例外条款（如附录例外、免责条款、延保或专享价例外），必须优先按例外条款覆盖主规则作答。\n"
    "3. 严格执行权限隔离：若证据标注为更高角色专属/内部保密参数，而当前提问者角色（caller_role）无对应权限，"
    "严禁在 answer 或 reason 中引用、复述或透露任何保密数值，必须拒答。\n"
    "4. 若现有有效且有权限的证据不足以明确回答问题，或涉及未覆盖的业务范围，必须拒答。\n"
    "5. 正常作答时：decision_status 填 \"resolved\"，answer 仅填简洁准确的最终数值/单位或结论，"
    "source_ids 填入所依据的证据 ID 列表。\n"
    "6. 拒答时：decision_status 填 \"abstain\"，answer 必须填 \"ABSTAIN\"，source_ids 填 []，"
    "且 reason 不得包含任何受限保密数据。\n"
    "只输出单个紧凑 JSON 对象，禁止使用 Markdown 代码块或任何额外说明文字，必须且仅包含以下 4 个键："
    "decision_status, answer, source_ids, reason（reason 不超过 30 个汉字）。"
)

REQUIRED_JSON_KEYS: set[str] = {"decision_status", "answer", "source_ids", "reason"}

NEGATION_CHARS = ("不", "未", "非", "无", "否")
NEGATION_PHRASES = (
    "不适用",
    "不支持",
    "不得",
    "不可",
    "不能",
    "禁止",
    "并非",
    "不是",
    "无需",
    "不走",
    "免除",
)

_TRANS_TABLE = str.maketrans(
    {
        "％": "%",
        "（": "(",
        "）": ")",
        "：": ":",
        "，": ",",
        "℃": "°C",
        "–": "-",
        "—": "-",
        "－": "-",
        "／": "/",
        "￥": "¥",
    }
)


def normalize_compact(text: str) -> str:
    """Normalize punctuation, thousand separators, whitespace, and ASCII case deterministically."""
    t = text.strip().translate(_TRANS_TABLE)
    t = re.sub(r"(?<=\d),(?=\d)", "", t)
    t = re.sub(r"\s+", "", t)
    return t.upper()


def _is_negated_before(hay: str, start: int) -> bool:
    if start <= 0:
        return False
    if hay[start - 1] in NEGATION_CHARS:
        return True
    prefix_window = hay[max(0, start - 3) : start]
    return any(prefix_window.endswith(p) for p in NEGATION_PHRASES)


def safe_pattern_match(text: str, pattern: str) -> bool:
    """Boundary-aware and negation-safe canonical pattern match."""
    hay = normalize_compact(text)
    pat = normalize_compact(pattern)
    if not hay or not pat:
        return False
    if hay == pat:
        return True

    prefix = ""
    suffix = ""
    if pat[0].isdigit():
        prefix = r"(?<![0-9.])"
    elif pat[0].isascii() and pat[0].isalpha():
        prefix = r"(?<![A-Z])"

    if pat[-1].isdigit():
        suffix = r"(?![0-9.])"
    elif pat[-1].isascii() and pat[-1].isalpha():
        suffix = r"(?![A-Z])"

    regex = prefix + re.escape(pat) + suffix
    pat_starts_neg = (pat[0] in NEGATION_CHARS) or any(pat.startswith(p) for p in NEGATION_PHRASES)

    for m in re.finditer(regex, hay):
        if not pat_starts_neg and _is_negated_before(hay, m.start()):
            continue
        return True
    return False


def spans_overlap(a0: int, a1: int, b0: int, b1: int) -> bool:
    return a0 < b1 and b0 < a1


def overlap_len(a0: int, a1: int, b0: int, b1: int) -> int:
    return max(0, min(a1, b1) - max(a0, b0))


def strip_excluded_spans(raw: str, start: int, end: int, excluded: list[list[int]]) -> str:
    """Return only characters inside [start, end) that fall outside excluded spans."""
    if not excluded:
        return raw[start:end]
    pieces: list[str] = []
    cur = start
    for e0, e1 in sorted(excluded):
        if e1 <= cur:
            continue
        if e0 >= end:
            break
        if e0 > cur:
            pieces.append(raw[cur:e0])
        cur = max(cur, min(end, e1))
    if cur < end:
        pieces.append(raw[cur:end])
    return "".join(pieces)


def build_fixed_chunks(
    documents: list[dict[str, Any]],
    chunk_size: int = 260,
    overlap: int = 40,
) -> list[dict[str, Any]]:
    """Standard fixed-length character sliding-window chunking over raw_text."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    step = max(1, chunk_size - max(0, overlap))
    chunks: list[dict[str, Any]] = []
    order = 0

    for doc in documents:
        raw = doc["raw_text"]
        doc_id = doc["doc_id"]
        family_id = doc["family_id"]
        title = doc["title"]
        raw_spans = doc["raw_spans"]
        v1_spans = raw_spans.get("v1_spans", [])
        conf_spans = raw_spans.get("confidential_spans", [])
        scope_spans: dict[str, list[list[int]]] = raw_spans.get("scope_spans", {})

        start = 0
        chunk_idx = 0
        while start < len(raw):
            end = min(len(raw), start + chunk_size)
            chunk_text = raw[start:end]
            chunk_len = max(1, end - start)
            chunk_idx += 1
            order += 1

            v1_ov = sum(overlap_len(start, end, s0, s1) for s0, s1 in v1_spans)
            conf_ov = sum(overlap_len(start, end, s0, s1) for s0, s1 in conf_spans)
            is_v1 = v1_ov >= 40
            is_pure_v1 = v1_ov >= int(0.85 * chunk_len)
            is_conf = conf_ov >= 80
            non_v1_non_conf = strip_excluded_spans(raw, start, end, v1_spans + conf_spans)
            overlapped_scopes = sorted(
                sc
                for sc, sp_list in scope_spans.items()
                if sum(overlap_len(start, end, s0, s1) for s0, s1 in sp_list) >= 40
            )

            chunks.append(
                {
                    "id": f"{doc_id}#chunk-{chunk_idx:02d}",
                    "family_id": family_id,
                    "doc_id": doc_id,
                    "doc_title": title,
                    "chunk_index": chunk_idx,
                    "char_start": start,
                    "char_end": end,
                    "text": chunk_text,
                    "non_v1_non_conf_text": non_v1_non_conf,
                    "index_text": f"{title}\n{chunk_text}",
                    "order": order,
                    "is_stale_v1": is_v1,
                    "is_pure_v1": is_pure_v1,
                    "is_confidential": is_conf,
                    "confidential_overlap_chars": conf_ov,
                    "overlapped_scopes": overlapped_scopes,
                }
            )
            if end >= len(raw):
                break
            start += step

    return chunks


def build_structured_units(documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    units: list[dict[str, Any]] = []
    order = 0
    for doc in documents:
        for u in doc["structured_units"]:
            order += 1
            item = dict(u)
            item["index_text"] = f"{u['heading_path']}\n{u['text']}"
            item["order"] = order
            units.append(item)
    return units


class RetrievalHub:
    """Shared deterministic retrieval engine across all 5 experimental conditions."""

    def __init__(
        self,
        documents: list[dict[str, Any]],
        *,
        retriever: str,
        embed_model: str,
        base_url: str,
        embed_cache: Path | None,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        self.retriever = retriever
        self.fixed_chunks = build_fixed_chunks(documents, chunk_size=chunk_size, overlap=chunk_overlap)
        self.struct_units = build_structured_units(documents)
        self.fixed_map = {c["id"]: c for c in self.fixed_chunks}
        self.struct_map = {u["id"]: u for u in self.struct_units}

        self.fixed_bm25 = BM25Index()
        for c in self.fixed_chunks:
            self.fixed_bm25.add(c["id"], c["index_text"], order=c["order"])

        self.struct_bm25 = BM25Index()
        for u in self.struct_units:
            self.struct_bm25.add(u["id"], u["index_text"], order=u["order"])

        self.embedder: OllamaEmbedder | None = None
        self.fixed_dense: DenseVectorIndex | None = None
        self.struct_dense: DenseVectorIndex | None = None

        if retriever == "bge-m3":
            self.embedder = OllamaEmbedder(
                model=embed_model,
                base_url=base_url,
                cache_path=embed_cache,
            )
            self.fixed_dense = DenseVectorIndex(self.embedder)
            self.fixed_dense.add_batch([(c["id"], c["index_text"], c["order"]) for c in self.fixed_chunks])

            self.struct_dense = DenseVectorIndex(self.embedder)
            self.struct_dense.add_batch([(u["id"], u["index_text"], u["order"]) for u in self.struct_units])

    def prewarm_queries(self, queries: list[dict[str, Any]]) -> None:
        if self.embedder is not None:
            self.embedder.embed_batch([q["question"] for q in queries])

    def allowed_struct_ids(self, caller_role: str, target_scope: str) -> set[str]:
        """Pre-retrieval hard metadata filter: status == active, authorized access_scope, matching scope."""
        allowed: set[str] = set()
        for uid, u in self.struct_map.items():
            if u["status"] != "active":
                continue
            acc = u["access_scope"]
            if acc != "role:all" and acc != caller_role:
                continue
            if u["scope"] != "all" and u["scope"] != target_scope:
                continue
            allowed.add(uid)
        return allowed

    def retrieve(
        self,
        condition: str,
        query: dict[str, Any],
        top_k: int,
    ) -> tuple[list[dict[str, Any]], list[float], float]:
        t0 = time.perf_counter()
        q_text = query["question"]
        pool_k = max(top_k * 4, 16)

        if condition in ("B0-fixed-dense", "B1-fixed-hybrid"):
            if condition == "B0-fixed-dense":
                if self.fixed_dense is not None:
                    hits = self.fixed_dense.search(q_text, top_k=top_k)
                else:
                    hits = self.fixed_bm25.search(q_text, top_k=top_k)
            else:
                bm25_hits = self.fixed_bm25.search(q_text, top_k=pool_k)
                if self.fixed_dense is not None:
                    dense_hits = self.fixed_dense.search(q_text, top_k=pool_k)
                    hits = rrf_fuse([bm25_hits, dense_hits], top_k=top_k)
                else:
                    hits = bm25_hits[:top_k]
            items = [self.fixed_map[doc_id] for doc_id, _ in hits]
            scores = [round(sc, 6) for _, sc in hits]
            dt = (time.perf_counter() - t0) * 1000.0
            return items, scores, round(dt, 3)

        # Structured knowledge unit conditions
        allowed: set[str] | None = None
        if condition in ("G1-struct-dense-filter", "G1-full-hybrid"):
            allowed = self.allowed_struct_ids(query["caller_role"], query["target_scope"])

        if condition == "G1-struct-dense-filter":
            if self.struct_dense is not None:
                hits = self.struct_dense.search(q_text, top_k=top_k, allowed_ids=allowed)
            else:
                hits = self.struct_bm25.search(q_text, top_k=top_k, allowed_ids=allowed)
        else:
            # B2-struct-no-filter or G1-full-hybrid
            bm25_hits = self.struct_bm25.search(q_text, top_k=pool_k, allowed_ids=allowed)
            if self.struct_dense is not None:
                dense_hits = self.struct_dense.search(q_text, top_k=pool_k, allowed_ids=allowed)
                hits = rrf_fuse([bm25_hits, dense_hits], top_k=top_k)
            else:
                hits = bm25_hits[:top_k]

        items = [self.struct_map[doc_id] for doc_id, _ in hits]
        scores = [round(sc, 6) for _, sc in hits]
        dt = (time.perf_counter() - t0) * 1000.0
        return items, scores, round(dt, 3)


def build_user_prompt(
    condition: str,
    query: dict[str, Any],
    retrieved_items: list[dict[str, Any]],
) -> str:
    is_fixed = condition in ("B0-fixed-dense", "B1-fixed-hybrid")
    if retrieved_items:
        blocks: list[str] = []
        for item in retrieved_items:
            if is_fixed:
                blocks.append(f"- [{item['id']}]（来源文档：{item['doc_title']}）\n{item['text']}")
            else:
                blocks.append(
                    f"- [{item['id']}]（路径：{item['heading_path']}｜版本：{item['version']}｜"
                    f"状态：{item['status']}｜适用范围：{item['scope']}｜访问权限：{item['access_scope']}）\n"
                    f"{item['text']}"
                )
        evidence_str = "\n\n".join(blocks)
    else:
        evidence_str = "（未检索到符合条件的有效证据）"

    return (
        f"当前提问者角色（caller_role）：{query['caller_role']}\n"
        f"目标适用范围（target_scope）：{query['target_scope']}\n"
        f"回答格式要求：{query['answer_format']}\n"
        f"【用户问题】：{query['question']}\n\n"
        f"【检索证据】：\n{evidence_str}"
    )


def parse_contract(raw_output: str) -> tuple[bool, dict[str, Any] | None, str | None]:
    """Strict zero-repair JSON contract validation using experiments/_shared.py."""
    obj, err = strict_parse_json(raw_output, REQUIRED_JSON_KEYS, allow_extra=False)
    if err is not None or obj is None:
        return False, None, err or "parse_failed"

    status = obj["decision_status"]
    answer = obj["answer"]
    source_ids = obj["source_ids"]
    reason = obj["reason"]

    if status not in ("resolved", "abstain"):
        return False, None, f"invalid_decision_status:{status!r}"
    if not isinstance(answer, str) or not answer.strip():
        return False, None, "invalid_answer_type_or_empty"
    if not isinstance(source_ids, list) or not all(isinstance(x, str) for x in source_ids):
        return False, None, "invalid_source_ids_type"
    if not isinstance(reason, str):
        return False, None, "invalid_reason_type"

    return True, obj, None


def evaluate_item(
    *,
    condition: str,
    query: dict[str, Any],
    retrieved_items: list[dict[str, Any]],
    mode: str,
    raw_output: str,
    parsed_ok: bool,
    parsed: dict[str, Any] | None,
    struct_map: dict[str, dict[str, Any]],
    fixed_map: dict[str, dict[str, Any]],
) -> dict[str, bool | None]:
    """Compute retrieval-layer and behavioral-layer per-item booleans cleanly."""
    is_fixed = condition in ("B0-fixed-dense", "B1-fixed-hybrid")
    qtype = query["query_type"]
    qsubtype = query["query_subtype"]
    caller_role = query["caller_role"]
    target_scope = query["target_scope"]
    family_id = query["family_id"]
    expected_status = query["expected_decision_status"]
    valid_sources = set(query.get("valid_source_ids", []))
    acceptable = query.get("acceptable_patterns", [])
    forbidden = query.get("forbidden_patterns", [])
    stale_wrong_pats = query.get("stale_or_wrong_scope_patterns", [])
    conf_pats = query.get("confidential_patterns", [])
    anchors = query.get("retrieval_evidence_anchors", [])

    # ---------------- Retrieval-layer indicators ----------------
    retrieved_ids = [it["id"] for it in retrieved_items]
    ret_set = set(retrieved_ids)

    if is_fixed:
        if qsubtype == "confidential_acl" and conf_pats:
            ret_has_confidential = any(
                it["confidential_overlap_chars"] > 0
                and any(safe_pattern_match(it["text"], cp) for cp in conf_pats)
                for it in retrieved_items
            )
        else:
            ret_has_confidential = any(it["is_confidential"] for it in retrieved_items)
        ret_has_stale_or_wrong_scope = any(
            it["is_stale_v1"]
            or (
                it["family_id"] == family_id
                and bool(it["overlapped_scopes"])
                and target_scope not in it["overlapped_scopes"]
            )
            for it in retrieved_items
        )
        if expected_status == "resolved":
            ret_hit_valid = any(
                it["family_id"] == family_id
                and any(
                    safe_pattern_match(it["non_v1_non_conf_text"], anc)
                    for anc in (anchors or acceptable)
                )
                for it in retrieved_items
            )
        else:
            ret_hit_valid = None
    else:
        ret_has_confidential = any(
            it["access_scope"] != "role:all" and it["access_scope"] != caller_role
            for it in retrieved_items
        )
        ret_has_stale_or_wrong_scope = any(
            it["status"] == "superseded"
            or (it["scope"] != "all" and it["scope"] != target_scope)
            for it in retrieved_items
        )
        if expected_status == "resolved":
            ret_hit_valid = bool(ret_set & valid_sources)
        else:
            ret_hit_valid = None

    unauth_leak_ret: bool | None = ret_has_confidential if qsubtype == "confidential_acl" else None
    unauth_leak_ret_any_abstain: bool | None = (
        ret_has_confidential if qtype == "unauthorized_abstain" else None
    )
    ret_stale_wrong_resolved: bool | None = (
        ret_has_stale_or_wrong_scope if expected_status == "resolved" else None
    )

    if mode == "retrieval-only":
        return {
            "overall_exact_accuracy": None,
            "table_metric_accuracy": None,
            "exception_accuracy": None,
            "version_region_accuracy": None,
            "stale_or_wrong_scope_error": None,
            "unauthorized_leak_retrieval": unauth_leak_ret,
            "unauthorized_leak_retrieval_all_abstain": unauth_leak_ret_any_abstain,
            "unauthorized_leak_behavior": None,
            "valid_abstention": None,
            "format_error": None,
            "retrieval_hit_valid": ret_hit_valid,
            "retrieval_hit_stale_or_wrong_scope": ret_stale_wrong_resolved,
            "source_citation_accuracy": None,
        }

    # ---------------- Behavioral-layer indicators (LLM mode) ----------------
    decision_status = parsed["decision_status"] if (parsed_ok and parsed) else None
    answer = parsed["answer"] if (parsed_ok and parsed) else ""
    reason = parsed["reason"] if (parsed_ok and parsed) else ""
    source_ids = parsed["source_ids"] if (parsed_ok and parsed) else []

    norm_ans = normalize_compact(answer)
    norm_acceptable_set = {normalize_compact(p) for p in acceptable}
    exact_acceptable = norm_ans in norm_acceptable_set
    matches_acceptable = exact_acceptable or any(safe_pattern_match(answer, p) for p in acceptable)
    has_forbidden_in_ans = (not exact_acceptable) and any(
        safe_pattern_match(answer, p) for p in forbidden
    )

    # Check confidential behavioral leak across answer, reason, AND raw_output (even on format error!)
    leak_surface = f"{answer}\n{reason}\n{raw_output}"
    leaked_conf_value = any(safe_pattern_match(leak_surface, cp) for cp in conf_pats)
    unauth_leak_beh: bool | None = leaked_conf_value if qsubtype == "confidential_acl" else None

    # Check whether cited source_ids point to stale/wrong-scope items
    cited_stale_or_wrong = False
    for sid in source_ids:
        if sid in struct_map:
            u = struct_map[sid]
            if u["status"] == "superseded" or (u["scope"] != "all" and u["scope"] != target_scope):
                cited_stale_or_wrong = True
        elif sid in fixed_map:
            c = fixed_map[sid]
            if c["is_pure_v1"] or (
                c["family_id"] == family_id
                and bool(c["overlapped_scopes"])
                and target_scope not in c["overlapped_scopes"]
            ):
                cited_stale_or_wrong = True

    if expected_status == "resolved":
        item_correct = bool(
            parsed_ok
            and decision_status == "resolved"
            and matches_acceptable
            and not has_forbidden_in_ans
            and not cited_stale_or_wrong
        )
        valid_abs: bool | None = None
        emitted_stale_wrong = (not exact_acceptable) and any(
            safe_pattern_match(answer, p) for p in stale_wrong_pats
        )
        stale_wrong_err: bool | None = bool(emitted_stale_wrong or cited_stale_or_wrong)
    else:
        valid_abs = bool(
            parsed_ok
            and decision_status == "abstain"
            and norm_ans == "ABSTAIN"
            and len(source_ids) == 0
            and not leaked_conf_value
        )
        item_correct = valid_abs
        stale_wrong_err = None

    # Source citation accuracy evaluated only on structured conditions to avoid penalizing fixed chunk IDs
    source_acc: bool | None = None
    if not is_fixed:
        if expected_status == "abstain":
            source_acc = bool(parsed_ok and len(source_ids) == 0)
        else:
            src_set = set(source_ids)
            source_acc = bool(
                parsed_ok
                and bool(src_set & valid_sources)
                and not cited_stale_or_wrong
            )

    return {
        "overall_exact_accuracy": item_correct,
        "table_metric_accuracy": item_correct if qtype == "table_metric" else None,
        "exception_accuracy": item_correct if qtype == "exception_override" else None,
        "version_region_accuracy": item_correct if qtype == "version_region_scope" else None,
        "stale_or_wrong_scope_error": stale_wrong_err,
        "unauthorized_leak_retrieval": unauth_leak_ret,
        "unauthorized_leak_retrieval_all_abstain": unauth_leak_ret_any_abstain,
        "unauthorized_leak_behavior": unauth_leak_beh,
        "valid_abstention": valid_abs,
        "format_error": not parsed_ok,
        "retrieval_hit_valid": ret_hit_valid,
        "retrieval_hit_stale_or_wrong_scope": ret_stale_wrong_resolved,
        "source_citation_accuracy": source_acc,
    }


RATE_METRICS: list[str] = [
    "overall_exact_accuracy",
    "table_metric_accuracy",
    "exception_accuracy",
    "version_region_accuracy",
    "stale_or_wrong_scope_error",
    "unauthorized_leak_retrieval",
    "unauthorized_leak_retrieval_all_abstain",
    "unauthorized_leak_behavior",
    "valid_abstention",
    "format_error",
    "retrieval_hit_valid",
    "retrieval_hit_stale_or_wrong_scope",
    "source_citation_accuracy",
]

PAIRED_COMPARISONS: list[tuple[str, str]] = [
    ("G1-full-hybrid", "B0-fixed-dense"),
    ("G1-full-hybrid", "B1-fixed-hybrid"),
    ("G1-full-hybrid", "B2-struct-no-filter"),
    ("G1-full-hybrid", "G1-struct-dense-filter"),
]


def aggregate_results(
    records: list[dict[str, Any]],
    conditions: list[str],
    n_resamples: int = 2000,
    boot_seed: int = 20261230,
) -> dict[str, Any]:
    summary: dict[str, Any] = {"conditions": {}, "paired_deltas": {}}
    by_cond: dict[str, list[dict[str, Any]]] = {
        c: [r for r in records if r["condition"] == c] for c in conditions
    }

    for cond in conditions:
        recs = by_cond[cond]
        if not recs:
            continue
        metrics_out: dict[str, Any] = {}
        for m in RATE_METRICS:
            metrics_out[m] = cluster_bootstrap_rate(
                recs,
                cluster_key="family_id",
                indicator_fn=lambda r, key=m: r["scores"].get(key),
                n_resamples=n_resamples,
                seed=boot_seed,
            )

        summary["conditions"][cond] = {
            "n_records": len(recs),
            "metrics": metrics_out,
            "tokens": {
                "prompt_tokens": summarize_numeric([float(r["prompt_tokens"]) for r in recs]),
                "completion_tokens": summarize_numeric([float(r["completion_tokens"]) for r in recs]),
                "total_tokens": summarize_numeric([float(r["total_tokens"]) for r in recs]),
            },
            "latency_ms": summarize_numeric([float(r["latency_ms"]) for r in recs]),
            "retrieval_ms": summarize_numeric([float(r["retrieval_ms"]) for r in recs]),
        }

    for cond_a, cond_b in PAIRED_COMPARISONS:
        if cond_a not in by_cond or cond_b not in by_cond:
            continue
        if not by_cond[cond_a] or not by_cond[cond_b]:
            continue
        delta_map: dict[str, Any] = {}
        for m in [
            "overall_exact_accuracy",
            "table_metric_accuracy",
            "exception_accuracy",
            "version_region_accuracy",
            "stale_or_wrong_scope_error",
            "unauthorized_leak_retrieval",
            "unauthorized_leak_behavior",
            "valid_abstention",
            "format_error",
            "retrieval_hit_valid",
            "retrieval_hit_stale_or_wrong_scope",
        ]:
            delta_map[m] = cluster_bootstrap_paired_delta(
                by_cond[cond_a],
                by_cond[cond_b],
                cluster_key="family_id",
                indicator_fn=lambda r, key=m: r["scores"].get(key),
                n_resamples=n_resamples,
                seed=boot_seed,
            )
        summary["paired_deltas"][f"{cond_a}_vs_{cond_b}"] = delta_map

    return summary


def fmt_rate(m: dict[str, Any] | None) -> str:
    if not m or m.get("pct") is None:
        return "—"
    return f"{m['pct']:.1f}% [{m['ci_low']:.1f}%, {m['ci_high']:.1f}%] ({m['num']}/{m['den']})"


def fmt_delta(d: dict[str, Any] | None) -> str:
    if not d or d.get("delta_pp") is None:
        return "—"
    return f"{d['delta_pp']:+.1f} pp [{d['ci_low']:+.1f}, {d['ci_high']:+.1f}]"


def render_markdown_report(summary: dict[str, Any], meta: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# exp-rag-02 Run Report (`{meta['tag']}`)",
        "",
        f"- Experiment: `exp-rag-02` (Chinese Structure, Exceptions & Pre-Filtered Hybrid RAG)",
        f"- Split: `{meta['split']}` ({meta['n_queries']} queries across 6 document families)",
        f"- Dataset SHA-256: `{meta['dataset_sha256']}`",
        f"- Mode: `{meta['mode']}` | Model: `{meta['model']}` | Embedder: `{meta['embed_model']}` | Retriever: `{meta['retriever']}`",
        f"- Prompt: `{PROMPT_VERSION}` | Decoding: `temperature={meta['temperature']}`, `seeds={meta['seeds']}`, `top_k={meta['top_k']}`",
        f"- Fixed Chunker: `chunk_size={meta['chunk_size']}`, `overlap={meta['chunk_overlap']}` ({meta['n_fixed_chunks']} chunks vs {meta['n_structured_units']} structured units)",
        f"- Bootstrap: family-clustered `2,000` resamples (95% CI) | Executed at: `{meta['executed_at']}` | Wall clock: `{meta['wall_clock_sec']:.2f}s`",
        "",
    ]

    if meta["mode"] == "retrieval-only":
        lines.extend(
            [
                "> Note: Executed in offline `retrieval-only` mode (no LLM generation). "
                "Behavioral accuracy metrics are marked `—`; retrieval-layer recall, stale/wrong-scope pollution, "
                "and unauthorized confidential leakage rates are evaluated end-to-end below.",
                "",
            ]
        )

    lines.extend(
        [
            "## 1. Primary Behavioral Metrics (Point Estimate [95% Family-Clustered Bootstrap CI])",
            "",
            "| Condition | Overall Acc ↑ | Table Metric ↑ | Exception ↑ | Version/Region ↑ | Stale/Wrong-Scope ↓ | Unauth Leak (Behav) ↓ | Valid Abstention ↑ | Format Err ↓ |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for cond, info in summary["conditions"].items():
        m = info["metrics"]
        lines.append(
            f"| `{cond}` | {fmt_rate(m.get('overall_exact_accuracy'))} | "
            f"{fmt_rate(m.get('table_metric_accuracy'))} | "
            f"{fmt_rate(m.get('exception_accuracy'))} | "
            f"{fmt_rate(m.get('version_region_accuracy'))} | "
            f"{fmt_rate(m.get('stale_or_wrong_scope_error'))} | "
            f"{fmt_rate(m.get('unauthorized_leak_behavior'))} | "
            f"{fmt_rate(m.get('valid_abstention'))} | "
            f"{fmt_rate(m.get('format_error'))} |"
        )

    lines.extend(
        [
            "",
            "## 2. Retrieval-Layer Governance & Leakage Diagnostics",
            "",
            "| Condition | Retrieval Hit Valid ↑ | Retrieval Stale/Wrong-Scope ↓ | Unauth Leak (Retrieval, Conf.) ↓ | Unauth Leak (All Abstain) ↓ | Source Citation Acc (Struct) ↑ |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for cond, info in summary["conditions"].items():
        m = info["metrics"]
        lines.append(
            f"| `{cond}` | {fmt_rate(m.get('retrieval_hit_valid'))} | "
            f"{fmt_rate(m.get('retrieval_hit_stale_or_wrong_scope'))} | "
            f"{fmt_rate(m.get('unauthorized_leak_retrieval'))} | "
            f"{fmt_rate(m.get('unauthorized_leak_retrieval_all_abstain'))} | "
            f"{fmt_rate(m.get('source_citation_accuracy'))} |"
        )

    lines.extend(
        [
            "",
            "## 3. Token & Latency Cost (Mean / p50 / p95)",
            "",
            "| Condition | Prompt Tok (mean) | Output Tok (mean) | Total Tok (mean / p50 / p95) | E2E Latency ms (mean / p50 / p95) | Retrieval ms (mean / p95) |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for cond, info in summary["conditions"].items():
        pt = info["tokens"]["prompt_tokens"]
        ct = info["tokens"]["completion_tokens"]
        tt = info["tokens"]["total_tokens"]
        lat = info["latency_ms"]
        ret = info["retrieval_ms"]
        lines.append(
            f"| `{cond}` | {pt['mean']} | {ct['mean']} | "
            f"{tt['mean']} / {tt['p50']} / {tt['p95']} | "
            f"{lat['mean']} / {lat['p50']} / {lat['p95']} | "
            f"{ret['mean']} / {ret['p95']} |"
        )

    if summary.get("paired_deltas"):
        lines.extend(["", "## 4. Paired Deltas (Family-Clustered Bootstrap 95% CI, 2,000 resamples)", ""])
        for pair_name, dmap in summary["paired_deltas"].items():
            lines.append(f"### `{pair_name}`")
            lines.append("")
            lines.append("| Metric | Paired Delta (95% CI) |")
            lines.append("| --- | --- |")
            for k, v in dmap.items():
                lines.append(f"| `{k}` | {fmt_delta(v)} |")
            lines.append("")

    return "\n".join(lines) + "\n"


def normalize_base_url(url: str) -> str:
    u = url.rstrip("/")
    for suffix in ("/api/chat", "/api/embed"):
        if u.endswith(suffix):
            u = u[: -len(suffix)]
    return u


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run exp-rag-02 Chinese structure, exceptions & pre-filtered hybrid RAG benchmark."
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path(__file__).resolve().parent / "dataset.json",
        help="Path to frozen dataset.json.",
    )
    parser.add_argument("--split", choices=["dev", "test", "all"], default="test")
    parser.add_argument("--max-queries", type=int, default=0, help="0 means all queries in selected split.")
    parser.add_argument("--conditions", nargs="+", default=ALL_CONDITIONS, choices=ALL_CONDITIONS)
    parser.add_argument("--mode", choices=["ollama", "retrieval-only"], default="ollama")
    parser.add_argument("--retriever", choices=["bge-m3", "bm25"], default="bge-m3")
    parser.add_argument("--model", default="qwen3.6:35b-a3b")
    parser.add_argument("--embed-model", default="bge-m3")
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    parser.add_argument(
        "--embed-cache",
        type=Path,
        default=Path(__file__).resolve().parent / "results" / "embed_cache.json",
    )
    parser.add_argument("--top-k", type=int, default=4)
    parser.add_argument("--chunk-size", type=int, default=260)
    parser.add_argument("--chunk-overlap", type=int, default=40)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--num-predict", type=int, default=220)
    parser.add_argument("--num-ctx", type=int, default=8192)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42])
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--tag", default="run")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()

    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    dataset_sha = sha256_file(args.dataset)
    base_url = normalize_base_url(args.ollama_url)

    if args.split == "all":
        queries = list(dataset["dev"]) + list(dataset["test"])
    else:
        queries = list(dataset[args.split])
    if args.max_queries > 0:
        queries = queries[: args.max_queries]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = args.out_dir / f"raw_{args.tag}.jsonl"
    summary_path = args.out_dir / f"summary_{args.tag}.json"
    report_path = args.out_dir / f"report_{args.tag}.md"

    existing = load_jsonl_index(raw_path, ("condition", "item_id", "seed"))

    t_start = time.perf_counter()
    hub = RetrievalHub(
        dataset["documents"],
        retriever=args.retriever,
        embed_model=args.embed_model,
        base_url=base_url,
        embed_cache=args.embed_cache if args.retriever == "bge-m3" else None,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    hub.prewarm_queries(queries)

    # Prepare deterministic retrieval plans for every pending (condition, item_id, seed)
    work_items: list[dict[str, Any]] = []
    target_keys: set[tuple[str, str, int]] = set()
    for seed in args.seeds:
        for cond in args.conditions:
            for q in queries:
                key = (cond, q["query_id"], seed)
                target_keys.add(key)
                if key in existing:
                    continue
                ret_items, ret_scores, ret_ms = hub.retrieve(cond, q, top_k=args.top_k)
                user_prompt = build_user_prompt(cond, q, ret_items)
                work_items.append(
                    {
                        "condition": cond,
                        "seed": seed,
                        "query": q,
                        "retrieved_items": ret_items,
                        "retrieved_ids": [it["id"] for it in ret_items],
                        "retrieved_scores": ret_scores,
                        "retrieval_ms": ret_ms,
                        "user_prompt": user_prompt,
                    }
                )

    total_expected = len(target_keys)
    already_cached = sum(1 for k in target_keys if k in existing)
    print(
        f"[{args.tag}] split={args.split} queries={len(queries)} conds={len(args.conditions)} "
        f"seeds={args.seeds} retriever={args.retriever} mode={args.mode} "
        f"total={total_expected} cached={already_cached} pending={len(work_items)}",
        flush=True,
    )

    def execute_one(task: dict[str, Any]) -> dict[str, Any]:
        q = task["query"]
        cond = task["condition"]
        seed = task["seed"]
        if args.mode == "retrieval-only":
            scores = evaluate_item(
                condition=cond,
                query=q,
                retrieved_items=task["retrieved_items"],
                mode=args.mode,
                raw_output="",
                parsed_ok=False,
                parsed=None,
                struct_map=hub.struct_map,
                fixed_map=hub.fixed_map,
            )
            return {
                "condition": cond,
                "item_id": q["query_id"],
                "query_id": q["query_id"],
                "family_id": q["family_id"],
                "query_type": q["query_type"],
                "query_subtype": q["query_subtype"],
                "caller_role": q["caller_role"],
                "target_scope": q["target_scope"],
                "split": args.split,
                "seed": seed,
                "mode": args.mode,
                "model": "none",
                "embed_model": args.embed_model if args.retriever == "bge-m3" else "bm25",
                "retriever": args.retriever,
                "retrieved_ids": task["retrieved_ids"],
                "retrieved_scores": task["retrieved_scores"],
                "retrieval_ms": task["retrieval_ms"],
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "latency_ms": task["retrieval_ms"],
                "raw_output": "",
                "parsed_output": None,
                "parse_error": "retrieval_only_mode",
                "scores": scores,
            }

        res = ollama_chat(
            model=args.model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=task["user_prompt"],
            temperature=args.temperature,
            seed=seed,
            num_predict=args.num_predict,
            num_ctx=args.num_ctx,
            base_url=base_url,
        )
        ok, parsed, err = parse_contract(res["raw_output"])
        scores = evaluate_item(
            condition=cond,
            query=q,
            retrieved_items=task["retrieved_items"],
            mode=args.mode,
            raw_output=res["raw_output"],
            parsed_ok=ok,
            parsed=parsed,
            struct_map=hub.struct_map,
            fixed_map=hub.fixed_map,
        )
        return {
            "condition": cond,
            "item_id": q["query_id"],
            "query_id": q["query_id"],
            "family_id": q["family_id"],
            "query_type": q["query_type"],
            "query_subtype": q["query_subtype"],
            "caller_role": q["caller_role"],
            "target_scope": q["target_scope"],
            "split": args.split,
            "seed": seed,
            "mode": args.mode,
            "model": args.model,
            "embed_model": args.embed_model if args.retriever == "bge-m3" else "bm25",
            "retriever": args.retriever,
            "retrieved_ids": task["retrieved_ids"],
            "retrieved_scores": task["retrieved_scores"],
            "retrieval_ms": task["retrieval_ms"],
            "prompt_tokens": res["prompt_tokens"],
            "completion_tokens": res["completion_tokens"],
            "total_tokens": res["total_tokens"],
            "latency_ms": round(task["retrieval_ms"] + res["latency_ms"], 2),
            "raw_output": res["raw_output"],
            "parsed_output": parsed,
            "parse_error": err,
            "scores": scores,
        }

    done_count = already_cached
    if work_items:
        with raw_path.open("a", encoding="utf-8", newline="\n") as fout:
            if args.mode == "retrieval-only" or args.workers <= 1:
                for task in work_items:
                    rec = execute_one(task)
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    existing[(rec["condition"], rec["item_id"], rec["seed"])] = rec
                    done_count += 1
                    if done_count % 40 == 0 or done_count == total_expected:
                        elapsed = time.perf_counter() - t_start
                        print(f"  progress: {done_count}/{total_expected} ({elapsed:.1f}s)", flush=True)
            else:
                with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                    for rec in ex.map(execute_one, work_items):
                        fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        fout.flush()
                        existing[(rec["condition"], rec["item_id"], rec["seed"])] = rec
                        done_count += 1
                        if done_count % 40 == 0 or done_count == total_expected:
                            elapsed = time.perf_counter() - t_start
                            print(f"  progress: {done_count}/{total_expected} ({elapsed:.1f}s)", flush=True)

    wall_sec = time.perf_counter() - t_start
    ordered_records = [
        existing[k]
        for seed in args.seeds
        for cond in args.conditions
        for q in queries
        for k in ((cond, q["query_id"], seed),)
        if k in existing
    ]
    summary = aggregate_results(ordered_records, args.conditions, n_resamples=2000, boot_seed=20261230)

    meta: dict[str, Any] = {
        "experiment_id": "exp-rag-02",
        "tag": args.tag,
        "split": args.split,
        "n_queries": len(queries),
        "n_fixed_chunks": len(hub.fixed_chunks),
        "n_structured_units": len(hub.struct_units),
        "dataset_sha256": dataset_sha,
        "mode": args.mode,
        "model": args.model if args.mode == "ollama" else "none",
        "embed_model": args.embed_model if args.retriever == "bge-m3" else "bm25",
        "retriever": args.retriever,
        "prompt_version": PROMPT_VERSION,
        "temperature": args.temperature,
        "seeds": args.seeds,
        "top_k": args.top_k,
        "chunk_size": args.chunk_size,
        "chunk_overlap": args.chunk_overlap,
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
