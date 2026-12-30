#!/usr/bin/env python3
"""Automated editorial & integrity validator for AI-Friendly Data Management manuscripts.

Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import pathlib
import re
import sys

CORE_ZH_STATIC = [
    "README.md",
    "book/README.md",
    "articles/README.md",
    "articles/01-manifesto.md",
    "experiments/memory-scope.md",
]

FRONTMATTER_STATIC = [
    "articles/01-manifesto.md",
    "articles/01-manifesto.en.md",
]

BANNED_ZH_TONE = [
    "**示例（",
    "**建议（",
    "**建议**。",
    "**依据**。",
    "**假设**。",
    "**实测**。",
    "**实测（",
    "不声称数学形式具有原创性",
    "F(D, G",
    "可发现性",
    "可理解性",
    "可适用性",
    "综上所述",
    "不可否认",
    "拍砖",
    "怼到",
    "诈尸",
    "擦屁股",
    "干活",
    "干砸",
    "尸检",
    "瞎编",
    "瞎猜",
    "一锤子买卖",
    "做瘸",
    "撞墙",
    "裸奔",
    "糊上下文",
    "人话",
    "大白话",
    "泼冷水",
    "带沟里",
    "脑补",
    "拷问自己",
    "靶子",
    "翻车",
    "赔多少",
    "站台",
    # Grey bureaucratic / foggy words banned in bestseller textbook prose
    "结构断层",
    "横切治理层",
    "污染放大回路",
    "贯通机制",
    "着墨有限",
    "概念锚点",
    "放行控制点",
    "摩擦护栏",
    "伪达标",
    "边界侵蚀",
    "语义裁决",
    "谱系级联",
    "双防线同步",
    "刚性约束",
]

DISALLOWED_SECRETS_OR_PLACEHOLDERS = [
    "/Users/",
    "gho_",
    "attribution pending",
    "基于通知邮件所见评论",
]


def main() -> int:
    root = pathlib.Path.cwd().resolve()
    errors: list[str] = []

    for md in sorted(root.rglob("*.md")):
        if ".git" in md.parts:
            continue
        rel = md.relative_to(root).as_posix()
        raw = md.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"CRLF line endings found in {rel}")
        if not raw.endswith(b"\n"):
            errors.append(f"Missing final newline in {rel}")

        text = raw.decode("utf-8")

        # Strip fenced code blocks and inline code spans before scanning links
        text_no_code = re.sub(r"```.*?```", "", text, flags=re.S)
        text_no_code = re.sub(r"`[^`\n]+`", "", text_no_code)

        # Validate relative Markdown links
        for match in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text_no_code):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"Broken relative link in {rel}: {target}")

        # Privacy & placeholder guard (skip this skill's own documentation of banned tokens)
        if not rel.startswith(".agents/skills/"):
            for token in DISALLOWED_SECRETS_OR_PLACEHOLDERS:
                if token in text:
                    errors.append(f"Disallowed token {token!r} in {rel}")

    # Dynamically discover all chapter files (ch-01..ch-24, zh & en) and top-level experiment reports
    zh_chapters = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "book").glob("ch-[0-9][0-9].md")
    )
    en_chapters = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "book").glob("ch-[0-9][0-9].en.md")
    )
    exp_docs = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "experiments").glob("*.md")
        if p.name != "README.md"
    )
    appendix_docs = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "book").glob("appendix-*.md")
    )
    exp_zh_docs = [rel for rel in exp_docs if not rel.endswith(".en.md")]
    appendix_zh_docs = [rel for rel in appendix_docs if not rel.endswith(".en.md")]
    frontmatter_docs = FRONTMATTER_STATIC + zh_chapters + en_chapters + appendix_docs + exp_docs
    core_zh_docs = CORE_ZH_STATIC + zh_chapters + appendix_zh_docs + [r for r in exp_zh_docs if r not in CORE_ZH_STATIC]

    # Front matter title == H1 check
    for rel in frontmatter_docs:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text("utf-8")
        fm_match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not fm_match:
            errors.append(f"Missing YAML front matter in {rel}")
            continue
        fm = fm_match.group(1)
        t_match = re.search(r"^title:\s*(.+)$", fm, re.M)
        h1_match = re.search(r"^#\s+(.+)$", text[fm_match.end() :], re.M)
        if not t_match or not h1_match:
            errors.append(f"Missing title or H1 in {rel}")
        else:
            fm_title = t_match.group(1).strip().strip("\"'")
            h1_title = h1_match.group(1).strip()
            if fm_title != h1_title:
                errors.append(f"Title mismatch in {rel}: frontmatter={fm_title!r} vs H1={h1_title!r}")

    # Dual-tone check on core Chinese manuscripts
    for rel in core_zh_docs:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text("utf-8")
        for phrase in BANNED_ZH_TONE:
            if phrase in text:
                errors.append(f"Banned tone/cliche {phrase!r} found in {rel}")

    # Cross-book terminology, schema, RACI, parity & readability guards (v0.3.0+ & CMP Pre-Pub Audit)
    RETIRED_IN_REVIEWED = [
        "confirmed_rule",
        "episodic_event",
        "折现现金流（NPV）",
        "trust_tier: UNTRUSTED_DATA",
        'trust_tier: "UNTRUSTED_DATA"',
        "请填写任务和授权范围",
        "谱系删除传播",
        "确认状态分层",
        "ku-refund-delay-04",
        "signature_sha256",
        "幂等防重入",
        "实测耗时 4 小时 38 分钟",
        "content_checksum",
        "shingle=5_words",
        "（初稿待审）",
        "*(draft)*",
        "ISO/IEC 42001",
        "ISO/IEC 5259",
        "ISO/IEC 8183",
        "ISO/IEC 11179",
        "ISO/IEC 27701",
    ]
    CANONICAL_ZH_RACI_ROLES = [
        "业务负责人",
        "CDO 与数据治理团队",
        "数据工程师",
        "AI 与平台工程师",
        "安全与法务合规",
    ]

    reviewed_docs: set[str] = set()
    for rel in frontmatter_docs:
        path = root / rel
        if not path.exists():
            continue
        text = path.read_text("utf-8")
        fm_match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not fm_match:
            continue
        st_match = re.search(r"^status:\s*['\"]?([^'\"\n]+)['\"]?", fm_match.group(1), re.M)
        if st_match and st_match.group(1).strip() == "reviewed":
            reviewed_docs.add(rel)

        # Global EN term & template-link checks across all chapters/articles/experiments
        if rel.endswith(".en.md"):
            if re.search(r"\bthree-account\b", text, re.I):
                errors.append(f"Retired EN term 'three-account' found in {rel} (use 'three-ledger' or 'three-bucket')")
            if re.search(r"\bRMB\s+\d", text):
                errors.append(f"Inconsistent currency 'RMB' found in {rel} (use 'CNY' or 'USD')")
            if re.search(r"\bgrey\b", text):
                errors.append(f"British spelling 'grey' found in {rel} (use American 'gray')")
            for tpl in ("memory-entry", "decision-record", "context-pack"):
                if f"templates/{tpl}.md)" in text:
                    errors.append(f"EN manuscript {rel} links to Chinese templates/{tpl}.md instead of .en.md")
            if "experiments/memory-scope/README.md)" in text:
                errors.append(f"EN manuscript {rel} links to Chinese experiments/memory-scope/README.md")

        # Strict guards on reviewed manuscripts
        if rel in reviewed_docs:
            for token in RETIRED_IN_REVIEWED:
                if token in text:
                    errors.append(f"Retired schema/term {token!r} found in reviewed doc {rel}")
            if not rel.endswith(".en.md") and "AI 友好的数据管理" in text:
                errors.append(f"Spaced title 'AI 友好的数据管理' found in reviewed ZH doc {rel}")

            # RACI single-A & canonical 5-role header check on reviewed ZH chapters
            if rel.startswith("book/ch-") and not rel.endswith(".en.md"):
                lines = text.splitlines()
                for idx, line in enumerate(lines):
                    is_header = (
                        line.startswith("|")
                        and idx + 1 < len(lines)
                        and re.match(r"^\|\s*:?-{3,}", lines[idx + 1]) is not None
                    )
                    if is_header and "业务负责人" in line and "安全与法务合规" in line:
                        for role in CANONICAL_ZH_RACI_ROLES:
                            if role not in line:
                                errors.append(f"Non-canonical RACI header missing {role!r} in {rel}:{idx+1}")
                        # Inspect subsequent data rows
                        j = idx + 2
                        while j < len(lines) and lines[j].startswith("|"):
                            row = lines[j]
                            a_count = len(re.findall(r"\*\*A\*\*", row))
                            if a_count != 1:
                                errors.append(f"RACI row must have exactly one **A** (found {a_count}) in {rel}:{j+1}")
                            j += 1

            # Long-sentence check (>95 plain visible chars) on reviewed ZH manuscripts
            # Loosened from 75 -> 95 after China Machine Press Seat 5 prose cadence review
            # so natural DDIA-grade causal sentences breathe without metronome choppiness.
            # Exempt bibliography index (appendix-c-references.md), whose entries follow GB/T 7714-2015.
            if not rel.endswith(".en.md") and rel != "book/appendix-c-references.md":
                body = re.sub(r"^---\n.*?\n---\n", "", text, count=1, flags=re.S)
                body = re.sub(r"```.*?```", "", body, flags=re.S)
                for lno, line in enumerate(body.splitlines(), 1):
                    s = line.strip()
                    if not s or s.startswith(("#", "|", ">", "<!--", "---")):
                        continue
                    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
                    plain = re.sub(r"`([^`]+)`", r"\1", plain)
                    plain = plain.replace("**", "").replace("*", "")
                    plain = re.sub(r"^[-*]\s+(\[[ x]\]\s+)?", "", plain)
                    plain = re.sub(r"^\d+\.\s+", "", plain)
                    for sent in re.split(r"[。！？!?]", plain):
                        sent = sent.strip()
                        if len(sent) > 95:
                            errors.append(
                                f"Long Chinese prose sentence ({len(sent)} chars > 95) in reviewed doc {rel}: {sent[:45]}..."
                            )

    # Bilingual ZH <-> EN structural parity check across reviewed pairs
    for rel in sorted(reviewed_docs):
        if rel.endswith(".en.md"):
            continue
        en_rel = rel[:-3] + ".en.md"
        if en_rel not in reviewed_docs:
            errors.append(f"Reviewed ZH doc {rel} has unreviewed or missing EN counterpart {en_rel}")
            continue
        zt = (root / rel).read_text("utf-8")
        et = (root / en_rel).read_text("utf-8")
        for label, pat in [("H2", r"^## "), ("Mermaid", r"^```mermaid"), ("Checkboxes", r"^- \[ \] ")]:
            zc = len(re.findall(pat, zt, re.M))
            ec = len(re.findall(pat, et, re.M))
            if zc != ec:
                errors.append(f"Bilingual parity mismatch {rel} vs {en_rel} on {label}: ZH={zc} EN={ec}")

    if errors:
        print("MANUSCRIPT CHECK FAILED:")
        for err in errors:
            print(" -", err)
        return 1

    print(
        f"MANUSCRIPT CHECK PASSED (links, front matter, line endings, dual-tone, privacy, "
        f"{len(reviewed_docs)} reviewed schema/RACI/parity/sentence guards)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
