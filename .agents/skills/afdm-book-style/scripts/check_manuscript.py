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
    "experiments/memory-scope.md",
    "experiments/memory-scope.en.md",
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

    # Dynamically discover all chapter files (ch-01..ch-24, zh & en)
    zh_chapters = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "book").glob("ch-[0-9][0-9].md")
    )
    en_chapters = sorted(
        p.relative_to(root).as_posix()
        for p in (root / "book").glob("ch-[0-9][0-9].en.md")
    )
    frontmatter_docs = FRONTMATTER_STATIC + zh_chapters + en_chapters
    core_zh_docs = CORE_ZH_STATIC + zh_chapters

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

    if errors:
        print("MANUSCRIPT CHECK FAILED:")
        for err in errors:
            print(" -", err)
        return 1

    print("MANUSCRIPT CHECK PASSED (links, front matter, line endings, dual-tone, privacy).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
