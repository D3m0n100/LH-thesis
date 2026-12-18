# -*- coding: utf-8 -*-
"""Reorder GB/T 7714-2015 references in Ch00-Ch07 by first appearance in Ch01-Ch07."""
import argparse
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DRAFT_DIR = BASE / "draft"
CH00_PATH = DRAFT_DIR / "Ch00_封面、中英文摘要与参考文献.md"
CHAPTER_PATHS = [
    DRAFT_DIR / "Ch01_绪论.md",
    DRAFT_DIR / "Ch02_电液伺服系统特性分析与全集成平台总体架构.md",
    DRAFT_DIR / "Ch03_面向伺服阀DSP的构件化DSL与契约式编译技术.md",
    DRAFT_DIR / "Ch04_统一设备抽象、确定性下载与在线调试技术.md",
    DRAFT_DIR / "Ch05_多通道实时监控引擎与全集成IDE工程化实现.md",
    DRAFT_DIR / "Ch06_系统集成测试、性能基准与对比验证.md",
    DRAFT_DIR / "Ch07_总结与展望.md",
]

CITE_RE = re.compile(r"\[(\d+(?:\s*[,，\-–—]\s*\d+)*)\]")


def parse_citations(inner: str, max_ref: int) -> list[int] | None:
    """Parse a bracketed citation like '3,8–10,12,13'. Return None if not a citation."""
    if re.search(r",\s+", inner):
        # Numeric intervals in tables/prose like [0, 255] have a space after comma
        parts = [p.strip() for p in re.split(r"[,，]", inner)]
        if any(int(x) == 0 or int(x) > max_ref for p in parts for x in re.findall(r"\d+", p)):
            return None
    nums: list[int] = []
    for token in re.split(r"[,，]", inner):
        token = token.strip()
        if not token:
            return None
        m = re.fullmatch(r"(\d+)\s*[\-–—]\s*(\d+)", token)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a < 1 or b > max_ref or a > b or (b - a) > 20:
                return None
            nums.extend(range(a, b + 1))
        elif re.fullmatch(r"\d+", token):
            v = int(token)
            if v < 1 or v > max_ref:
                return None
            nums.append(v)
        else:
            return None
    return nums


def format_citations(nums: list[int]) -> str:
    """Compress sorted unique integers into GB/T 7714-2015 format (e.g. [1,2,3] -> [1–3])."""
    ordered = sorted(set(nums))
    groups: list[str] = []
    i = 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and ordered[j + 1] == ordered[j] + 1:
            j += 1
        if j - i >= 2:
            groups.append(f"{ordered[i]}–{ordered[j]}")
        elif j - i == 1:
            groups.append(f"{ordered[i]},{ordered[j]}")
        else:
            groups.append(str(ordered[i]))
        i = j + 1
    return "[" + ",".join(groups) + "]"


def load_ch00_refs(ch00_text: str) -> tuple[str, list[tuple[int, str]]]:
    lines = ch00_text.splitlines(keepends=True)
    header_end = None
    refs: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        m = re.match(r"^\[(\d+)\]\s+(.*)$", line.strip())
        if m:
            if header_end is None:
                header_end = idx
            refs.append((int(m.group(1)), m.group(2).strip()))
    if header_end is None:
        raise RuntimeError("No references found in Ch00")
    prefix = "".join(lines[:header_end])
    return prefix, refs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Rewrite Ch00-Ch07 in place")
    args = parser.parse_args()

    ch00_text = CH00_PATH.read_text(encoding="utf-8")
    prefix, refs = load_ch00_refs(ch00_text)
    max_ref = len(refs)
    ref_map_by_old = {old_id: text for old_id, text in refs}

    seen_order: list[int] = []
    for path in CHAPTER_PATHS:
        text = path.read_text(encoding="utf-8")
        for m in CITE_RE.finditer(text):
            parsed = parse_citations(m.group(1), max_ref)
            if parsed:
                for n in parsed:
                    if n not in seen_order:
                        seen_order.append(n)

    # Append any uncited references at the end in original order
    for old_id, _ in refs:
        if old_id not in seen_order:
            seen_order.append(old_id)

    old_to_new = {old_id: new_id for new_id, old_id in enumerate(seen_order, start=1)}

    if args.apply:
        for path in CHAPTER_PATHS:
            text = path.read_text(encoding="utf-8")

            def repl(m: re.Match) -> str:
                parsed = parse_citations(m.group(1), max_ref)
                if not parsed:
                    return m.group(0)
                mapped = [old_to_new[n] for n in parsed]
                return format_citations(mapped)

            new_text = CITE_RE.sub(repl, text)
            path.write_text(new_text, encoding="utf-8")

        new_ref_lines = []
        for new_id, old_id in enumerate(seen_order, start=1):
            new_ref_lines.append(f"[{new_id}] {ref_map_by_old[old_id]}\n")
        CH00_PATH.write_text(prefix + "\n".join(x.rstrip("\n") for x in new_ref_lines) + "\n", encoding="utf-8")

    summary = {
        "totalRefs": max_ref,
        "citedCount": len([x for x in seen_order[:max_ref]]),
        "first10Mapping": {str(k): old_to_new[k] for k in seen_order[:10]},
        "applied": args.apply,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
