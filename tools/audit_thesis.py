# -*- coding: utf-8 -*-
"""Audit Ch00-Ch07 Chinese character counts, citation coverage (1..58), and master DOCX OOXML."""
import zipfile
import re
from pathlib import Path
from lxml import etree

draft_dir = Path(__file__).resolve().parents[1] / "draft"
md_files = sorted(draft_dir.glob("Ch0*.md"))
total_cn = 0
cited = set()
for p in md_files:
    txt = p.read_text(encoding="utf-8")
    cn = len(re.findall(r"[\u4e00-\u9fff]", txt))
    total_cn += cn
    imgs = re.findall(r"!\[.*?\]\(.*?\)", txt)
    print(f"{p.name}: {cn} Chinese chars, {len(imgs)} md-images")
    if not p.name.startswith("Ch00"):
        for m in re.finditer(r"\[(\d+(?:[,–\-]\d+)*)\]", txt):
            for part in re.split(r"[,]", m.group(1)):
                if "–" in part or "-" in part:
                    a, b = re.split(r"[–\-]", part)
                    cited.update(range(int(a), int(b) + 1))
                else:
                    cited.add(int(part))

print(f"Total Chinese chars (Ch00-Ch07): {total_cn}")
print(f"Unique citations in Ch01-Ch07: {len(cited)} / 58, out-of-range: {[x for x in cited if x < 1 or x > 58]}")
missing = sorted(set(range(1, 59)) - cited)
print(f"Uncited refs (if any): {missing}")

alt_path = draft_dir / "面向电液伺服系统的全集成组态平台核心技术研究与实现_送审优化版.docx"
docx_path = alt_path if alt_path.exists() else (draft_dir / "面向电液伺服系统的全集成组态平台核心技术研究与实现_完整初稿_更新版.docx")
with zipfile.ZipFile(docx_path, "r") as z:
    media = [n for n in z.namelist() if n.startswith("word/media/")]
    xml_bytes = z.read("word/document.xml")
    settings_bytes = z.read("word/settings.xml")

root = etree.fromstring(xml_bytes)
ns = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
omaths = root.xpath(".//m:oMath", namespaces=ns)
tbls = root.xpath(".//w:tbl", namespaces=ns)
texts = "".join(root.xpath(".//w:t/text()", namespaces=ns))
bad_tokens = [
    "**", "`", "![", "$$", "---", "\\min", "\\max", "\\mathbb", "\\mathcal",
    "\\pm", "\\%", "\\dots", "mermaid", "（注：排版定稿时", "*definitionValid*",
    "DslCodeEditor"
]
leaks = [tok for tok in bad_tokens if tok in texts]
has_toc = "TOC" in "".join(root.xpath(".//w:instrText/text()", namespaces=ns))
has_update_fields = b"w:updateFields" in settings_bytes

print(f"DOCX size: {docx_path.stat().st_size} bytes")
print(f"Embedded media count: {len(media)}")
print(f"Native OMML equations: {len(omaths)}")
print(f"Total Word tables (cover+eqs+data): {len(tbls)}")
print(f"TOC field present: {has_toc}, updateFields on open: {has_update_fields}")
print(f"Raw Markdown/LaTeX token leaks: {leaks}")
print(f"Has Declaration: {'学位论文原创性声明' in texts}, Has Abbreviations: {'主要符号与缩略语对照表' in texts}, Has Achievements: {'攻读硕士学位期间取得的科研成果' in texts}")
print(f"表 6.2 count: {texts.count('表 6.2')}, 表 6.3 count: {texts.count('表 6.3')}, 表 6.4 count: {texts.count('表 6.4')}")
if "`" in texts:
    for t in root.xpath(".//w:t/text()", namespaces=ns):
        if "`" in t:
            print("  BACKTICK LEAK:", repr(t))
