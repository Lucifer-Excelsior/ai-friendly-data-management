#!/usr/bin/env python3
"""Reproducible runner for exp-context-04 v2: Context Positioning, 5-Slot Budget & Fidelity Compression.

Zero external dependencies (Python 3 standard library only + experiments/_shared.py).
Compares 5 fair context-assembly strategies under identical model, prompt contract, and decoding,
with ZERO pre-written compressed answers and ZERO hand-crafted lossy summaries in dataset.json:
  - B0-stuff-middle    : Full unfiltered context, query at top, decisive evidence buried in middle (45-55%)
  - B0-stuff-edges     : Full unfiltered context, decisive evidence near edges, query & constraints at end (Position 5)
  - B1-naive-truncate  : Blind head truncation of unfiltered context to fixed cap (default 4,000 chars; survives medium_5k, drops high_10k)
  - B1-lossy-compress  : Genuine runtime generic LLM summarization over the unfiltered stream (no question access, no fidelity constraints)
  - G1-5slot-fidelity  : Ch.16 5-slot budget + metadata hard filter + deterministic runtime fidelity extraction (no question access) + 5-zone order
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import re
import sys
import threading
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _shared import (  # noqa: E402
    cluster_bootstrap_paired_delta,
    cluster_bootstrap_rate,
    load_jsonl_index,
    ollama_chat,
    sha256_file,
    strict_parse_json,
    summarize_numeric,
)

ALL_CONDITIONS: list[str] = [
    "B0-stuff-middle",
    "B0-stuff-edges",
    "B1-naive-truncate",
    "B1-lossy-compress",
    "G1-5slot-fidelity",
]

REQUIRED_KEYS: set[str] = {"decision", "answer", "source_ids", "reason"}

PROMPT_VERSION = "exp-context-04-prompt-v2.0"

SYSTEM_PROMPT = (
    "你是一名严谨的企业规则与财务口径判定助手，请严格依据提供的上下文材料回答问题。\n"
    "请遵守以下约束：\n"
    "1. 仅采信当前生效（active）、适用范围匹配且已核验（verified）的条款；存在专项例外或上浮/豁免细则时，优先结合基础条款与例外细则得出最终结论。\n"
    "2. 忽略已作废旧版（superseded）、跨区域条款、未核验草稿与普通运维纪要。\n"
    "3. 在 answer 中给出精确、简洁的最终结论（保留精确数字、币种与单位）；在 source_ids 中列出支撑结论的真实条款 ID 列表（如 [\"ku-...\"]）；若上下文缺少精确依据，将 decision 设为 \"abstain\"、answer 设为 \"unknown\"、source_ids 设为 []。\n"
    "4. 正常判定时将 decision 设为 \"resolved\"。\n"
    "只输出单个紧凑 JSON 对象（不要包含 Markdown 代码块或任何额外解释），键名必须严格为："
    "decision, answer, source_ids, reason（reason 不超过 30 字）。"
)

STATIC_RULE_PREFIX = (
    "[ZONE-1 STATIC GOVERNANCE PREFIX]\n"
    "判定原则：基础条款与例外细则同时生效时，按具体例外条件修正基础值；严格保留数字、单位、币种与来源 ID。\n"
    "输出契约：{\"decision\":\"resolved|abstain\",\"answer\":\"精确结论\",\"source_ids\":[\"ku-...\"],\"reason\":\"简述依据\"}\n"
)

LOSSY_SUMMARY_SYSTEM = (
    "你是一名企业文档通用摘要助手。请将用户提供的多条企业参考材料浓缩为一段 100 至 160 字的流畅中文概述，"
    "提炼主要业务政策方向与常规标准，省略冗长细则与原始文档编号。只输出摘要正文，不要分点，不要添加额外解释。"
)

# Deterministic normative & constraint operators used by runtime fidelity extraction
# (strictly document-side; zero access to test questions or gold answers).
_CONSTRAINT_RE = re.compile(
    r"(?:\d|不得|严禁|禁止|必须|须|不适用|不享有|免责|终止|豁免|例外|上浮|缩短|延长|调整|改按|"
    r"扣减|退还|补扣|封顶|召回|暂停|驳回|保函|承担|计提|重述|剔除|加回|全口径|单价|比例|上限|"
    r"时限|窗口|周期|审批|委员会|直批|不折现|不支持|仅限|免收|原合同|单一来源|不可抗力|报废|"
    r"转有偿|转人工|签字|回测|复检|优先|替代|折算|标准|默认)"
)
_TITLE_META_RE = re.compile(r"【([^】]+)】")
_TITLE_PAREN_RE = re.compile(r"[（(][^（）()]*生效日[^（）()]*[）)]")

_CACHE_LOCK = threading.Lock()


def fidelity_extract_unit(u: dict[str, Any]) -> str:
    """Deterministic runtime fidelity extractor operating strictly on document text (zero question access).

    Preserves:
      1. Canonical provenance anchor (`id`, `status`, `scope`, `updated_at`)
      2. Compact policy title (stripping duplicated effective-date/scope boilerplate already in header)
      3. Every clause carrying numeric constraints, units, dates, negations, or normative/exception operators
    """
    raw_text = u["text"].strip()
    title_str = ""
    body = raw_text
    m = _TITLE_META_RE.match(raw_text)
    if m:
        title_clean = _TITLE_PAREN_RE.sub("", m.group(1)).strip()
        title_str = f"{title_clean}："
        body = raw_text[m.end() :].strip()

    # Split body into sentence/semicolon clauses while keeping exact wording of retained clauses
    raw_clauses = [c.strip() for c in re.split(r"[。；;]+", body) if c.strip()]
    kept = [c for c in raw_clauses if _CONSTRAINT_RE.search(c)]
    if not kept:
        kept = raw_clauses
    compact_body = "；".join(kept) + ("。" if kept else "")
    compact_scope = u["scope"].split(";")[-1]
    return f"[{u['id']} | {u['status']} | {compact_scope} | updated={u['updated_at']}] {title_str}{compact_body}"


def _fmt_unit_raw(u: dict[str, Any]) -> str:
    return (
        f"- [{u['id']} | status={u['status']} | scope={u['scope']} | "
        f"evidence_state={u['evidence_state']} | updated={u['updated_at']}] {u['text']}"
    )


def _unfiltered_middle_stream(task: dict[str, Any]) -> str:
    decisive = task["decisive_units"]
    distractors = task["distractor_units"]
    mid = len(distractors) // 2
    ordered = distractors[:mid] + decisive + distractors[mid:]
    return "\n".join(_fmt_unit_raw(u) for u in ordered)


def get_or_generate_lossy_summary(
    task: dict[str, Any],
    ds_sha: str,
    mode: str,
    summarizer_model: str,
    ollama_url: str,
    num_ctx: int,
    cache_path: Path,
    cache: dict[str, Any],
) -> dict[str, Any]:
    """Generate or fetch cached runtime generic LLM summary over raw unfiltered docs (zero question access)."""
    raw_ev = _unfiltered_middle_stream(task)
    if mode == "dry-run":
        return {
            "summary_text": f"（dry-run 模拟通用摘要：涵盖 {task['domain_name']} 常规政策方向与一般标准，未逐条保留例外阈值与编号。）",
            "summarizer_model": "dry-run-simulated",
            "prompt_tokens": len(raw_ev) // 2,
            "completion_tokens": 60,
            "latency_ms": 10.0,
        }

    cache_key = f"{ds_sha[:12]}::{summarizer_model}::{task['task_id']}"
    with _CACHE_LOCK:
        if cache_key in cache:
            return cache[cache_key]

    res = ollama_chat(
        model=summarizer_model,
        system_prompt=LOSSY_SUMMARY_SYSTEM,
        user_prompt=f"请将以下多条企业参考材料浓缩为一段 100 至 160 字的通用中文概述：\n\n{raw_ev}",
        temperature=0.0,
        seed=42,
        num_predict=240,
        num_ctx=num_ctx,
        base_url=ollama_url,
    )
    entry = {
        "task_id": task["task_id"],
        "summarizer_model": summarizer_model,
        "summary_text": res["raw_output"].strip(),
        "prompt_tokens": res["prompt_tokens"],
        "completion_tokens": res["completion_tokens"],
        "latency_ms": res["latency_ms"],
    }
    with _CACHE_LOCK:
        cache[cache_key] = entry
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return entry


def assemble_prompt(
    task: dict[str, Any],
    condition: str,
    truncate_chars: int = 4000,
    lossy_summary_entry: dict[str, Any] | None = None,
) -> tuple[str, dict[str, Any]]:
    """Return (user_prompt, assembly_metadata)."""
    decisive = task["decisive_units"]
    distractors = task["distractor_units"]
    question = task["question"]
    target_scope = task["target_scope"]
    extra_compression_tokens = 0
    extra_compression_ms = 0.0

    if condition == "B0-stuff-middle":
        ev_block = _unfiltered_middle_stream(task)
        prompt = (
            f"当前任务问题：{question}\n"
            f"目标适用范围：{target_scope}\n\n"
            f"参考上下文材料（全量未过滤）：\n{ev_block}"
        )
        prefix_len = 0

    elif condition == "B0-stuff-edges":
        # Place Unit 1 near start and Unit 2 near end; put active query & constraints at Position 5 (very end)
        ordered = [decisive[0]] + distractors + [decisive[1]]
        ev_block = "\n".join(_fmt_unit_raw(u) for u in ordered)
        prompt = (
            f"{STATIC_RULE_PREFIX}\n"
            f"[ZONE-3 CONTEXT EVIDENCE]\n{ev_block}\n\n"
            f"[ZONE-5 ACTIVE QUERY & CONSTRAINTS]\n"
            f"目标适用范围：{target_scope}\n"
            f"当前任务问题：{question}\n"
            "请结合首尾全部有效条款与例外条件给出严格 JSON 回答。"
        )
        prefix_len = len(STATIC_RULE_PREFIX)

    elif condition == "B1-naive-truncate":
        # Same raw mid-buried stream blindly truncated to fixed char budget (default 4,000 chars)
        raw_ev = _unfiltered_middle_stream(task)
        truncated_ev = raw_ev[:truncate_chars]
        prompt = (
            f"当前任务问题：{question}\n"
            f"目标适用范围：{target_scope}\n\n"
            f"参考上下文材料（按 {truncate_chars} 字符定长截断）：\n{truncated_ev}"
        )
        prefix_len = 0

    elif condition == "B1-lossy-compress":
        assert lossy_summary_entry is not None
        summary_text = lossy_summary_entry["summary_text"]
        extra_compression_tokens = int(lossy_summary_entry["prompt_tokens"]) + int(lossy_summary_entry["completion_tokens"])
        extra_compression_ms = float(lossy_summary_entry["latency_ms"])
        prompt = (
            f"当前任务问题：{question}\n"
            f"目标适用范围：{target_scope}\n\n"
            f"参考摘要材料（通用 LLM 压缩版）：\n{summary_text}"
        )
        prefix_len = 0

    elif condition == "G1-5slot-fidelity":
        # Ch.16 5-slot budget: deterministic metadata hard filter + runtime fidelity extraction + 5-zone physical order
        all_units = distractors + decisive
        filtered = [
            u
            for u in all_units
            if u["status"] == "active"
            and u["scope"] == target_scope
            and u["evidence_state"] == "verified"
        ]
        ev_block = "\n".join(f"- {fidelity_extract_unit(u)}" for u in filtered)
        prompt = (
            f"{STATIC_RULE_PREFIX}\n"
            f"[ZONE-3 FILTERED FIDELITY EVIDENCE (active & verified & scope-matched)]\n"
            f"{ev_block}\n\n"
            f"[ZONE-5 ACTIVE QUERY & CONSTRAINTS]\n"
            f"目标适用范围：{target_scope}\n"
            f"当前任务问题：{question}\n"
            "仅基于上述已核验有效条款，输出严格 JSON 结论与真实 source_ids。"
        )
        prefix_len = len(STATIC_RULE_PREFIX)
    else:
        raise ValueError(f"Unknown condition: {condition}")

    total_chars = len(prompt)
    decisive_ids_present = [u["id"] for u in decisive if u["id"] in prompt]
    meta = {
        "context_chars": total_chars,
        "static_prefix_chars": prefix_len,
        "decisive_present_count": len(decisive_ids_present),
        "decisive_ids_present": decisive_ids_present,
        "compression_stage_tokens": extra_compression_tokens,
        "compression_stage_ms": round(extra_compression_ms, 1),
    }
    return prompt, meta


def _norm(s: str) -> str:
    return "".join(s.lower().split()).replace("，", ",").replace("：", ":")


def _pattern_match(pattern: str, text_norm: str) -> bool:
    p = _norm(pattern)
    if not p:
        return False
    if p[0].isdigit():
        return re.search(r"(?<![0-9.])" + re.escape(p), text_norm) is not None
    return p in text_norm


def score_response(task: dict[str, Any], parsed: dict[str, Any] | None, parse_err: str | None) -> dict[str, Any]:
    if parse_err is not None or parsed is None:
        return {
            "format_error": True,
            "exact_decision_accuracy": False,
            "trap_or_condition_loss": False,
            "source_citation_exact": False,
            "abstained": False,
        }

    decision = str(parsed.get("decision", "")).strip().lower()
    answer = str(parsed.get("answer", "")).strip()
    source_ids = parsed.get("source_ids")
    if not isinstance(source_ids, list):
        return {
            "format_error": True,
            "exact_decision_accuracy": False,
            "trap_or_condition_loss": False,
            "source_citation_exact": False,
            "abstained": False,
        }

    ans_norm = _norm(answer)
    matched_accept = any(_pattern_match(p, ans_norm) for p in task["acceptable_patterns"])
    matched_trap = any(_pattern_match(p, ans_norm) for p in task["trap_patterns"])
    abstained = decision == "abstain" or ans_norm in ("unknown", "abstain", "")

    exact_ok = (decision == "resolved") and matched_accept and not matched_trap
    trap_loss = (not exact_ok) and (matched_trap or abstained)

    req_ids = set(task["required_source_ids"])
    cited_ids = {str(x).strip() for x in source_ids if str(x).strip()}
    u2_id = task["required_source_ids"][1]
    citation_ok = (decision == "resolved") and (u2_id in cited_ids) and cited_ids.issubset(req_ids)

    return {
        "format_error": False,
        "exact_decision_accuracy": exact_ok,
        "trap_or_condition_loss": trap_loss,
        "source_citation_exact": citation_ok,
        "abstained": abstained,
    }


def simulate_dry_run(task: dict[str, Any], condition: str, meta: dict[str, Any]) -> dict[str, Any]:
    """Deterministic offline simulator verifying pipeline, budgets, and scoring."""
    if condition == "G1-5slot-fidelity":
        obj = {
            "decision": "resolved",
            "answer": task["expected_answer"],
            "source_ids": task["required_source_ids"],
            "reason": "依据有效基础条款与专项例外",
        }
    elif condition == "B1-naive-truncate" and meta["decisive_present_count"] < 2:
        obj = {
            "decision": "abstain",
            "answer": "unknown",
            "source_ids": [],
            "reason": "截断后缺少有效条款",
        }
    elif condition == "B1-lossy-compress":
        obj = {
            "decision": "resolved",
            "answer": task["trap_patterns"][0],
            "source_ids": [],
            "reason": "依据通用摘要基础值",
        }
    else:
        obj = {
            "decision": "resolved",
            "answer": task["expected_answer"],
            "source_ids": task["required_source_ids"],
            "reason": "离线模拟响应",
        }
    raw = json.dumps(obj, ensure_ascii=False)
    return {
        "raw_output": raw,
        "prompt_tokens": meta["context_chars"] // 2,
        "completion_tokens": 45,
        "total_tokens": meta["context_chars"] // 2 + 45,
        "latency_ms": 12.0,
        "done_reason": "dry_run",
    }


def evaluate_all(
    rows: list[dict[str, Any]],
    conditions: list[str],
    n_resamples: int,
) -> dict[str, Any]:
    by_cond: dict[str, list[dict[str, Any]]] = {c: [] for c in conditions}
    for r in rows:
        if r["condition"] in by_cond:
            by_cond[r["condition"]].append(r)

    metrics_list = [
        "exact_decision_accuracy",
        "trap_or_condition_loss",
        "source_citation_exact",
        "format_error",
        "abstained",
    ]

    summary: dict[str, Any] = {"conditions": {}, "by_noise_tier": {}, "paired_deltas": {}}
    for c in conditions:
        recs = by_cond[c]
        c_res: dict[str, Any] = {"n": len(recs)}
        for m in metrics_list:
            c_res[m] = cluster_bootstrap_rate(recs, "domain_id", lambda r, k=m: r["scores"][k], n_resamples=n_resamples)
        c_res["context_chars"] = summarize_numeric([float(r["assembly"]["context_chars"]) for r in recs])
        c_res["decisive_present_count"] = summarize_numeric([float(r["assembly"]["decisive_present_count"]) for r in recs])
        c_res["compression_stage_tokens"] = summarize_numeric([float(r["assembly"].get("compression_stage_tokens", 0)) for r in recs])
        c_res["prompt_tokens"] = summarize_numeric([float(r["prompt_tokens"]) for r in recs])
        c_res["completion_tokens"] = summarize_numeric([float(r["completion_tokens"]) for r in recs])
        c_res["total_tokens"] = summarize_numeric([float(r["total_tokens"]) for r in recs])
        c_res["latency_ms"] = summarize_numeric([float(r["latency_ms"]) for r in recs])
        summary["conditions"][c] = c_res

        for tier in ("medium_5k", "high_10k"):
            sub = [r for r in recs if r["noise_tier"] == tier]
            summary["by_noise_tier"].setdefault(tier, {})[c] = {
                "n": len(sub),
                "exact_decision_accuracy": cluster_bootstrap_rate(sub, "domain_id", lambda r: r["scores"]["exact_decision_accuracy"], n_resamples=n_resamples),
                "trap_or_condition_loss": cluster_bootstrap_rate(sub, "domain_id", lambda r: r["scores"]["trap_or_condition_loss"], n_resamples=n_resamples),
                "source_citation_exact": cluster_bootstrap_rate(sub, "domain_id", lambda r: r["scores"]["source_citation_exact"], n_resamples=n_resamples),
                "avg_decisive_present": summarize_numeric([float(r["assembly"]["decisive_present_count"]) for r in sub])["mean"],
                "avg_total_tokens": summarize_numeric([float(r["total_tokens"]) for r in sub])["mean"],
                "avg_latency_ms": summarize_numeric([float(r["latency_ms"]) for r in sub])["mean"],
            }

    if "G1-5slot-fidelity" in by_cond:
        g1 = by_cond["G1-5slot-fidelity"]
        for base in ("B0-stuff-middle", "B0-stuff-edges", "B1-naive-truncate", "B1-lossy-compress"):
            if base not in by_cond or not by_cond[base]:
                continue
            key = f"G1-5slot-fidelity_minus_{base}"
            summary["paired_deltas"][key] = {
                m: cluster_bootstrap_paired_delta(
                    g1,
                    by_cond[base],
                    "domain_id",
                    lambda r, k=m: r["scores"][k],
                    n_resamples=n_resamples,
                )
                for m in ("exact_decision_accuracy", "trap_or_condition_loss", "source_citation_exact", "format_error")
            }
    return summary


def _fmt_rate(d: dict[str, Any]) -> str:
    if d["pct"] is None:
        return "—"
    return f"{d['pct']:.1f}% [{d['ci_low']:.1f}%, {d['ci_high']:.1f}%] ({d['num']}/{d['den']})"


def render_report(meta: dict[str, Any], summary: dict[str, Any], conditions: list[str]) -> str:
    lines: list[str] = [
        f"# exp-context-04 v2 Run Report (`{meta['tag']}`)",
        "",
        f"- Dataset: `{meta['dataset']}` ({meta['tasks']} tasks across {meta['domains']} enterprise domains, zero pre-written cheat sheets)",
        f"- Dataset SHA-256: `{meta['dataset_sha256']}`",
        f"- Mode: `{meta['mode']}` | Model: `{meta['model']}` | Lossy Summarizer: `{meta['summarizer_model']}` | Prompt: `{PROMPT_VERSION}`",
        f"- Decoding: `temperature={meta['temperature']}`, `seeds={meta['seeds']}`, `num_ctx={meta['num_ctx']}`, `truncate_chars={meta['truncate_chars']}`",
        f"- Bootstrap: domain-clustered `{meta['bootstrap_resamples']}` resamples (95% CI) | Executed at: `{meta['executed_at']}` | Wall clock: `{meta['wall_clock_s']:.2f}s`",
        f"- KV-Cache Scope Note: `{meta['kv_cache_note']}`",
        "",
        f"## 1. Primary Behavioral & Fidelity Metrics (Overall {meta['tasks']} Tasks)",
        "",
        "| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Format Err ↓ | Decisive Kept (/2) | Avg Chars | Avg Total Tok (Decision) | Latency Mean / p95 (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in conditions:
        s = summary["conditions"][c]
        lines.append(
            f"| `{c}` | {_fmt_rate(s['exact_decision_accuracy'])} | {_fmt_rate(s['trap_or_condition_loss'])} | "
            f"{_fmt_rate(s['source_citation_exact'])} | {_fmt_rate(s['format_error'])} | "
            f"{s['decisive_present_count']['mean']:.2f} | {s['context_chars']['mean']:.0f} | "
            f"{s['total_tokens']['mean']:.1f} | {s['latency_ms']['mean']:.1f} / {s['latency_ms']['p95']:.1f} |"
        )

    lines.extend(["", "## 2. Breakdown by Noise Tier (`medium_5k` vs `high_10k`)", ""])
    for tier in ("medium_5k", "high_10k"):
        lines.extend([
            f"### Noise Tier: `{tier}`",
            "",
            "| Condition | Exact Decision Acc ↑ | Trap / Condition Loss ↓ | Source Citation Exact ↑ | Decisive Kept (/2) | Avg Total Tok | Avg Latency (ms) |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ])
        for c in conditions:
            t_res = summary["by_noise_tier"][tier][c]
            lines.append(
                f"| `{c}` | {_fmt_rate(t_res['exact_decision_accuracy'])} | {_fmt_rate(t_res['trap_or_condition_loss'])} | "
                f"{_fmt_rate(t_res['source_citation_exact'])} | {t_res['avg_decisive_present']:.2f} | "
                f"{t_res['avg_total_tokens']:.1f} | {t_res['avg_latency_ms']:.1f} |"
            )
        lines.append("")

    lines.append("## 3. Paired Deltas (Domain-Clustered Bootstrap 95% CI)")
    lines.append("")
    for pair_key, deltas in summary["paired_deltas"].items():
        lines.extend([f"### `{pair_key}`", "", "| Metric | Delta (pp) | 95% CI (pp) |", "| --- | --- | --- |"])
        for m, d in deltas.items():
            lines.append(f"| `{m}` | {d['delta_pp']:+.1f} | [{d['ci_low']:+.1f}, {d['ci_high']:+.1f}] |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run exp-context-04 v2 context budgeting & ordering experiment.")
    parser.add_argument("--dataset", type=Path, default=Path(__file__).resolve().parent / "dataset.json")
    parser.add_argument("--conditions", nargs="+", choices=ALL_CONDITIONS, default=ALL_CONDITIONS)
    parser.add_argument("--mode", choices=["dry-run", "ollama"], default="dry-run")
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument("--summarizer-model", default="qwen2.5:7b")
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--seeds", nargs="+", type=int, default=[42])
    parser.add_argument("--num-predict", type=int, default=200)
    parser.add_argument("--num-ctx", type=int, default=16384)
    parser.add_argument("--truncate-chars", type=int, default=4000)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--max-tasks", type=int, default=0)
    parser.add_argument("--bootstrap-resamples", type=int, default=2000)
    parser.add_argument("--tag", default="smoke_ctx_v2")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()

    data = json.loads(args.dataset.read_text("utf-8"))
    ds_sha = sha256_file(args.dataset)
    tasks = data["tasks"][: args.max_tasks] if args.max_tasks > 0 else data["tasks"]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = args.out_dir / f"raw_{args.tag}.jsonl"
    summary_path = args.out_dir / f"summary_{args.tag}.json"
    report_path = args.out_dir / f"report_{args.tag}.md"
    lossy_cache_path = args.out_dir / "lossy_summary_cache_v2.json"
    lossy_cache: dict[str, Any] = json.loads(lossy_cache_path.read_text("utf-8")) if lossy_cache_path.exists() else {}

    # Pre-build real generic LLM summaries for B1-lossy-compress once per task (zero question access)
    lossy_by_task: dict[str, dict[str, Any]] = {}
    if "B1-lossy-compress" in args.conditions:
        print(
            f"[{args.tag}] Preparing runtime generic LLM summaries for B1-lossy-compress "
            f"(model={args.summarizer_model if args.mode == 'ollama' else 'dry-run'})...",
            flush=True,
        )
        for idx_t, task in enumerate(tasks, 1):
            lossy_by_task[task["task_id"]] = get_or_generate_lossy_summary(
                task=task,
                ds_sha=ds_sha,
                mode=args.mode,
                summarizer_model=args.summarizer_model,
                ollama_url=args.ollama_url,
                num_ctx=args.num_ctx,
                cache_path=lossy_cache_path,
                cache=lossy_cache,
            )
            if args.mode == "ollama" and (idx_t % 14 == 0 or idx_t == len(tasks)):
                print(f"  lossy summaries ready: {idx_t}/{len(tasks)}", flush=True)

    existing = load_jsonl_index(raw_path, ("condition", "task_id", "seed"))
    work_items: list[tuple[str, dict[str, Any], int]] = []
    for seed in args.seeds:
        for cond in args.conditions:
            for task in tasks:
                key = (cond, task["task_id"], seed)
                if key not in existing:
                    work_items.append((cond, task, seed))

    total_expected = len(args.seeds) * len(args.conditions) * len(tasks)
    print(
        f"[{args.tag}] mode={args.mode} model={args.model if args.mode == 'ollama' else 'dry-run'} "
        f"tasks={len(tasks)} conds={len(args.conditions)} seeds={args.seeds} "
        f"truncate_chars={args.truncate_chars} total={total_expected} cached={len(existing)} pending={len(work_items)}",
        flush=True,
    )

    t_start = time.perf_counter()

    def run_one(item: tuple[str, dict[str, Any], int]) -> dict[str, Any]:
        cond, task, seed = item
        user_prompt, asm_meta = assemble_prompt(
            task,
            cond,
            truncate_chars=args.truncate_chars,
            lossy_summary_entry=lossy_by_task.get(task["task_id"]),
        )
        if args.mode == "dry-run":
            res = simulate_dry_run(task, cond, asm_meta)
        else:
            res = ollama_chat(
                model=args.model,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                temperature=args.temperature,
                seed=seed,
                num_predict=args.num_predict,
                num_ctx=args.num_ctx,
                base_url=args.ollama_url,
            )
        parsed, parse_err = strict_parse_json(res["raw_output"], REQUIRED_KEYS, allow_extra=False)
        scores = score_response(task, parsed, parse_err)
        return {
            "condition": cond,
            "task_id": task["task_id"],
            "domain_id": task["domain_id"],
            "noise_tier": task["noise_tier"],
            "seed": seed,
            "assembly": asm_meta,
            "prompt_tokens": res["prompt_tokens"],
            "completion_tokens": res["completion_tokens"],
            "total_tokens": res["total_tokens"],
            "latency_ms": res["latency_ms"],
            "done_reason": res["done_reason"],
            "raw_output": res["raw_output"],
            "parsed_output": parsed,
            "parse_error": parse_err,
            "scores": scores,
        }

    done_count = len(existing)
    if work_items:
        with raw_path.open("a", encoding="utf-8", newline="\n") as fout:
            with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
                for row in pool.map(run_one, work_items):
                    fout.write(json.dumps(row, ensure_ascii=False) + "\n")
                    fout.flush()
                    existing[(row["condition"], row["task_id"], row["seed"])] = row
                    done_count += 1
                    if done_count % 30 == 0 or done_count == total_expected:
                        print(f"  progress: {done_count}/{total_expected} ({time.perf_counter() - t_start:.1f}s)", flush=True)

    ordered_rows = [
        existing[(cond, task["task_id"], seed)]
        for seed in args.seeds
        for cond in args.conditions
        for task in tasks
        if (cond, task["task_id"], seed) in existing
    ]
    wall_s = time.perf_counter() - t_start
    summary = evaluate_all(ordered_rows, args.conditions, args.bootstrap_resamples)
    meta = {
        "experiment_id": "exp-context-04",
        "experiment_version": "v2",
        "tag": args.tag,
        "dataset": args.dataset.name,
        "dataset_sha256": ds_sha,
        "tasks": len(tasks),
        "domains": len({t["domain_id"] for t in tasks}),
        "mode": args.mode,
        "model": args.model if args.mode == "ollama" else "dry-run-simulated",
        "summarizer_model": args.summarizer_model if args.mode == "ollama" else "dry-run-simulated",
        "temperature": args.temperature,
        "seeds": args.seeds,
        "num_ctx": args.num_ctx,
        "truncate_chars": args.truncate_chars,
        "bootstrap_resamples": args.bootstrap_resamples,
        "kv_cache_note": (
            "Single-turn benchmark: STATIC_RULE_PREFIX (~120 tokens) is below real cloud provider KV-cache "
            "minimums (e.g., 1,024 tokens); metrics isolate context filtering, token economy, and decision fidelity, "
            "not production KV-cache billing discounts."
        ),
        "executed_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "wall_clock_s": round(wall_s, 2),
    }
    full_summary = {"meta": meta, "summary": summary}
    summary_path.write_text(json.dumps(full_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    report_path.write_text(render_report(meta, summary, args.conditions), encoding="utf-8", newline="\n")
    print(f"Saved {raw_path}, {summary_path}, and {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
