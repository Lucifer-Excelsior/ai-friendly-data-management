#!/usr/bin/env python3
"""Shared zero-dependency primitives for the AFDM Empirical Benchmark Suite.

Python 3 standard library only. Provides:
  - No-proxy localhost Ollama chat (/api/chat) and dense embedding (/api/embed) clients
  - Deterministic embedding disk cache (JSON) for fast, reproducible dense/hybrid retrieval
  - Pure-Python BM25, TF-IDF cosine, dense cosine, and Reciprocal Rank Fusion (RRF)
  - Strict zero-repair JSON contract validator
  - Cluster-bootstrap 95% confidence intervals and paired difference CIs (2,000 resamples)
  - SHA-256 file hashing and JSONL resume helpers
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any, Callable

# Always bypass ambient HTTP/HTTPS proxies for local Ollama daemon
_NO_PROXY_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokenize_bilingual(text: str) -> list[str]:
    """Deterministic bilingual (Chinese char bigrams/unigrams + English/numeric tokens) tokenizer."""
    low = text.lower()
    tokens: list[str] = []
    # ASCII alphanumerics & hyphenated/underscored identifiers
    for w in re.findall(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", low):
        tokens.append(w)
        if "-" in w:
            tokens.extend(p for p in w.split("-") if p)
        if "_" in w:
            tokens.extend(p for p in w.split("_") if p)
    # CJK characters: unigrams + bigrams for strong Chinese lexical BM25/TF-IDF
    for seg in re.findall(r"[\u4e00-\u9fff]+", text):
        for ch in seg:
            tokens.append(ch)
        for i in range(len(seg) - 1):
            tokens.append(seg[i : i + 2])
    return tokens


def cosine_dense(a: list[float], b: list[float]) -> float:
    dot = 0.0
    na = 0.0
    nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    denom = math.sqrt(na) * math.sqrt(nb)
    return (dot / denom) if denom > 0.0 else 0.0


class BM25Index:
    """Deterministic Okapi BM25 index in pure Python stdlib (supports Chinese & English)."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._tfs: dict[str, Counter[str]] = {}
        self._lens: dict[str, int] = {}
        self._order: dict[str, int] = {}

    def add(self, doc_id: str, text: str, order: int = 0) -> None:
        toks = tokenize_bilingual(text)
        self._tfs[doc_id] = Counter(toks)
        self._lens[doc_id] = len(toks)
        self._order[doc_id] = order

    def remove(self, doc_id: str) -> None:
        self._tfs.pop(doc_id, None)
        self._lens.pop(doc_id, None)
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
        avgdl = sum(self._lens.values()) / max(n_docs, 1)
        df: Counter[str] = Counter()
        for tf in self._tfs.values():
            for term in tf:
                df[term] += 1

        q_toks = tokenize_bilingual(query)
        scored: list[tuple[str, float, int]] = []
        for doc_id in cand_ids:
            tf = self._tfs[doc_id]
            dl = self._lens[doc_id]
            score = 0.0
            for t in q_toks:
                f = tf.get(t, 0)
                if f == 0:
                    continue
                n_qi = df.get(t, 0)
                idf = math.log((n_docs - n_qi + 0.5) / (n_qi + 0.5) + 1.0)
                score += idf * (f * (self.k1 + 1.0)) / (f + self.k1 * (1.0 - self.b + self.b * dl / max(avgdl, 1.0)))
            scored.append((doc_id, score, self._order.get(doc_id, 0)))

        scored.sort(key=lambda item: (round(item[1], 12), item[2]), reverse=True)
        return [(d, s) for d, s, _ in scored[:top_k]]


class OllamaEmbedder:
    """Local Ollama /api/embed client with optional on-disk JSON cache."""

    def __init__(
        self,
        model: str = "bge-m3",
        base_url: str = "http://127.0.0.1:11434",
        cache_path: Path | None = None,
        timeout: int = 60,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.cache_path = cache_path
        self.timeout = timeout
        self._cache: dict[str, list[float]] = {}
        self._dirty = False
        if cache_path and cache_path.exists():
            try:
                self._cache = json.loads(cache_path.read_text("utf-8"))
            except Exception:
                self._cache = {}

    def _key(self, text: str) -> str:
        return f"{self.model}:{sha256_text(text)}"

    def embed_batch(self, texts: list[str], batch_size: int = 16) -> list[list[float]]:
        missing_keys: list[tuple[str, str]] = []
        seen: set[str] = set()
        for t in texts:
            k = self._key(t)
            if k not in self._cache and k not in seen:
                missing_keys.append((k, t))
                seen.add(k)

        for i in range(0, len(missing_keys), batch_size):
            chunk = missing_keys[i : i + batch_size]
            payload = {"model": self.model, "input": [t for _, t in chunk]}
            req = urllib.request.Request(
                f"{self.base_url}/api/embed",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _NO_PROXY_OPENER.open(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            embs = data.get("embeddings")
            if not embs or len(embs) != len(chunk):
                raise RuntimeError(f"Unexpected Ollama /api/embed response: keys={list(data.keys())}")
            for (k, _), vec in zip(chunk, embs):
                self._cache[k] = vec
                self._dirty = True

        self.save_cache()
        return [self._cache[self._key(t)] for t in texts]

    def embed(self, text: str) -> list[float]:
        return self.embed_batch([text])[0]

    def save_cache(self) -> None:
        if self.cache_path and self._dirty:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self.cache_path.write_text(json.dumps(self._cache), "utf-8")
            self._dirty = False


class DenseVectorIndex:
    """Deterministic cosine-similarity dense vector index backed by OllamaEmbedder."""

    def __init__(self, embedder: OllamaEmbedder) -> None:
        self.embedder = embedder
        self._vecs: dict[str, list[float]] = {}
        self._order: dict[str, int] = {}

    def add_batch(self, items: list[tuple[str, str, int]]) -> None:
        if not items:
            return
        vecs = self.embedder.embed_batch([t for _, t, _ in items])
        for (doc_id, _, order), vec in zip(items, vecs):
            self._vecs[doc_id] = vec
            self._order[doc_id] = order

    def add(self, doc_id: str, text: str, order: int = 0) -> None:
        self._vecs[doc_id] = self.embedder.embed(text)
        self._order[doc_id] = order

    def remove(self, doc_id: str) -> None:
        self._vecs.pop(doc_id, None)
        self._order.pop(doc_id, None)

    def search(
        self,
        query: str,
        top_k: int,
        allowed_ids: set[str] | None = None,
    ) -> list[tuple[str, float]]:
        cand_ids = [d for d in self._vecs if allowed_ids is None or d in allowed_ids]
        if not cand_ids or top_k <= 0:
            return []
        q_vec = self.embedder.embed(query)
        scored = [
            (doc_id, cosine_dense(q_vec, self._vecs[doc_id]), self._order.get(doc_id, 0))
            for doc_id in cand_ids
        ]
        scored.sort(key=lambda item: (round(item[1], 12), item[2]), reverse=True)
        return [(d, s) for d, s, _ in scored[:top_k]]


def rrf_fuse(
    ranked_lists: list[list[tuple[str, float]]],
    top_k: int,
    k_const: int = 60,
) -> list[tuple[str, float]]:
    """Reciprocal Rank Fusion (Cormack et al., 2009)."""
    scores: dict[str, float] = {}
    for rlist in ranked_lists:
        for rank, (doc_id, _) in enumerate(rlist, 1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k_const + rank)
    ordered = sorted(scores.items(), key=lambda kv: (round(kv[1], 12), kv[0]), reverse=True)
    return ordered[:top_k]


def ollama_chat(
    *,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.0,
    seed: int = 42,
    num_predict: int = 180,
    num_ctx: int = 8192,
    base_url: str = "http://127.0.0.1:11434",
    timeout: int = 180,
    retries: int = 2,
) -> dict[str, Any]:
    """Call local Ollama /api/chat with proxy bypass, disabling thinking tokens for Qwen3 family."""
    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {
            "temperature": temperature,
            "seed": seed,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
        },
    }
    if "qwen3" in model.lower():
        payload["think"] = False

    last_err: Exception | None = None
    for attempt in range(retries + 1):
        t0 = time.perf_counter()
        try:
            req = urllib.request.Request(
                f"{base_url.rstrip('/')}/api/chat",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _NO_PROXY_OPENER.open(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            msg = body.get("message", {})
            content = msg.get("content", "")
            prompt_tokens = int(body.get("prompt_eval_count") or 0)
            completion_tokens = int(body.get("eval_count") or 0)
            return {
                "raw_output": content,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "latency_ms": round(elapsed_ms, 2),
                "done_reason": body.get("done_reason"),
            }
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Ollama /api/chat failed after {retries + 1} attempts: {last_err}")


def strict_parse_json(raw: str, required_keys: set[str], allow_extra: bool = False) -> tuple[dict[str, Any] | None, str | None]:
    """Zero-auto-repair JSON contract parser. Rejects markdown fences, trailing prose, or missing keys."""
    s = raw.strip()
    if not s or not s.startswith("{") or not s.endswith("}"):
        return None, "not_single_json_object"
    try:
        obj = json.loads(s)
    except Exception as e:
        return None, f"json_decode_error:{type(e).__name__}"
    if not isinstance(obj, dict):
        return None, "not_dict"
    keys = set(obj.keys())
    missing = required_keys - keys
    if missing:
        return None, f"missing_keys:{sorted(missing)}"
    if not allow_extra:
        extra = keys - required_keys
        if extra:
            return None, f"extra_keys:{sorted(extra)}"
    return obj, None


def cluster_bootstrap_rate(
    records: list[dict[str, Any]],
    cluster_key: str,
    indicator_fn: Callable[[dict[str, Any]], bool | None],
    n_resamples: int = 2000,
    seed: int = 20261230,
) -> dict[str, Any]:
    """Compute point estimate (num/den, %) and cluster-bootstrapped 95% CI."""
    clusters: dict[str, list[bool]] = {}
    total_num = 0
    total_den = 0
    for rec in records:
        val = indicator_fn(rec)
        if val is None:
            continue
        cid = str(rec[cluster_key])
        clusters.setdefault(cid, []).append(bool(val))
        total_den += 1
        if val:
            total_num += 1

    if total_den == 0:
        return {"num": 0, "den": 0, "pct": None, "ci_low": None, "ci_high": None}

    pct = 100.0 * total_num / total_den
    cids = sorted(clusters.keys())
    if len(cids) <= 1:
        return {"num": total_num, "den": total_den, "pct": round(pct, 1), "ci_low": round(pct, 1), "ci_high": round(pct, 1)}

    rng = random.Random(seed)
    c_stats = [(sum(clusters[c]), len(clusters[c])) for c in cids]
    k = len(c_stats)
    samples: list[float] = []
    for _ in range(n_resamples):
        s_num = 0
        s_den = 0
        for _ in range(k):
            n, d = c_stats[rng.randrange(k)]
            s_num += n
            s_den += d
        if s_den > 0:
            samples.append(100.0 * s_num / s_den)
    samples.sort()
    lo = samples[int(0.025 * len(samples))]
    hi = samples[min(len(samples) - 1, int(0.975 * len(samples)))]
    return {
        "num": total_num,
        "den": total_den,
        "pct": round(pct, 1),
        "ci_low": round(lo, 1),
        "ci_high": round(hi, 1),
    }


def cluster_bootstrap_paired_delta(
    records_a: list[dict[str, Any]],
    records_b: list[dict[str, Any]],
    cluster_key: str,
    indicator_fn: Callable[[dict[str, Any]], bool | None],
    n_resamples: int = 2000,
    seed: int = 20261230,
) -> dict[str, Any]:
    """Paired cluster-bootstrap CI for (rate_A - rate_B) in percentage points."""
    ca: dict[str, list[bool]] = {}
    cb: dict[str, list[bool]] = {}
    for rec in records_a:
        v = indicator_fn(rec)
        if v is not None:
            ca.setdefault(str(rec[cluster_key]), []).append(bool(v))
    for rec in records_b:
        v = indicator_fn(rec)
        if v is not None:
            cb.setdefault(str(rec[cluster_key]), []).append(bool(v))
    cids = sorted(set(ca.keys()) & set(cb.keys()))
    if not cids:
        return {"delta_pp": None, "ci_low": None, "ci_high": None}

    na = sum(sum(ca[c]) for c in cids)
    da = sum(len(ca[c]) for c in cids)
    nb = sum(sum(cb[c]) for c in cids)
    db = sum(len(cb[c]) for c in cids)
    delta = (100.0 * na / da) - (100.0 * nb / db)

    rng = random.Random(seed)
    stats_pairs = [((sum(ca[c]), len(ca[c])), (sum(cb[c]), len(cb[c]))) for c in cids]
    k = len(stats_pairs)
    deltas: list[float] = []
    for _ in range(n_resamples):
        sna = sda = snb = sdb = 0
        for _ in range(k):
            (a_n, a_d), (b_n, b_d) = stats_pairs[rng.randrange(k)]
            sna += a_n
            sda += a_d
            snb += b_n
            sdb += b_d
        if sda > 0 and sdb > 0:
            deltas.append((100.0 * sna / sda) - (100.0 * snb / sdb))
    deltas.sort()
    lo = deltas[int(0.025 * len(deltas))]
    hi = deltas[min(len(deltas) - 1, int(0.975 * len(deltas)))]
    return {"delta_pp": round(delta, 1), "ci_low": round(lo, 1), "ci_high": round(hi, 1)}


def load_jsonl_index(path: Path, key_fields: tuple[str, ...]) -> dict[tuple[Any, ...], dict[str, Any]]:
    """Load previously completed JSONL rows for idempotent resume."""
    out: dict[tuple[Any, ...], dict[str, Any]] = {}
    if not path.exists():
        return out
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            k = tuple(row.get(fld) for fld in key_fields)
            out[k] = row
    return out


def percentile(vals: list[float], p: float) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(math.ceil(p * len(s))) - 1))
    return round(s[idx], 2)


def summarize_numeric(vals: list[float]) -> dict[str, float]:
    if not vals:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0}
    return {
        "mean": round(statistics.mean(vals), 2),
        "p50": percentile(vals, 0.50),
        "p95": percentile(vals, 0.95),
    }
