# -*- coding: utf-8 -*-
"""Assemble the complete unified master's thesis Word document (.docx) from Ch00-Ch07 Markdown drafts,
21 embedded 300 DPI figures, 12 academic three-line tables, 10 native editable Word OMML equations,
cover page, Chinese/English abstracts, Word TOC field, and 58 GB/T 7714-2015 references."""
from pathlib import Path
import html
import re
from lxml import etree
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE = Path(__file__).resolve().parents[1]
DRAFT_DIR = BASE / "draft"
FIG_DIR = BASE / "figures"
OUT_DOCX = DRAFT_DIR / "面向电液伺服系统的全集成组态平台核心技术研究与实现_送审优化版.docx"

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"

CHAPTER_FILES = [
    DRAFT_DIR / "Ch01_绪论.md",
    DRAFT_DIR / "Ch02_电液伺服系统特性分析与全集成平台总体架构.md",
    DRAFT_DIR / "Ch03_面向伺服阀DSP的构件化DSL与契约式编译技术.md",
    DRAFT_DIR / "Ch04_统一设备抽象、确定性下载与在线调试技术.md",
    DRAFT_DIR / "Ch05_多通道实时监控引擎与全集成IDE工程化实现.md",
    DRAFT_DIR / "Ch06_系统集成测试、性能基准与对比验证.md",
    DRAFT_DIR / "Ch07_总结与展望.md",
]


def set_run_font(run, cn_font="宋体", en_font="Times New Roman", size_pt=12,
                 bold=False, italic=False, color_rgb=None, superscript=False):
    run.font.name = en_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.superscript = superscript
    if color_rgb is not None:
        run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)
    rFonts.set(qn("w:eastAsia"), cn_font)
    rFonts.set(qn("w:cs"), en_font)


def clean_inline_math(inner: str) -> str:
    replacements = [
        (r"\text{ ms}", " ms"), (r"\text{ MPa}", " MPa"), (r"\text{ Hz}", " Hz"),
        (r"\text{ s}", " s"), (r"\text{rad/s}", "rad/s"),
        (r"\text{m}^3/\text{s}", "m³/s"), (r"\text{m}^3/(\text{s}\cdot\text{Pa})", "m³/(s·Pa)"),
        (r"\text{N}\cdot\text{s}/\text{m}", "N·s/m"),
        (r"\text{m}^2", "m²"), (r"\text{m}^3", "m³"),
        (r"\text{Pa}", "Pa"), (r"\text{kg}", "kg"), (r"\text{N}", "N"),
        (r"\mathrm{eff}", "eff"), (r"\mathrm{size}", "size"), (r"\mathrm{map}", "map"),
        (r"\mathrm{prep}", "prep"), (r"\mathrm{file}", "file"), (r"\mathrm{total}", "total"),
        (r"\text{succ}", "succ"), (r"\text{FP}", "FP"), (r"\text{next}", "next"),
        (r"\text{cons}", "cons"), (r"\text{oldest}", "oldest"), (r"\text{start}", "start"),
        (r"\text{unread}", "unread"), (r"\text{drop}", "drop"), (r"\text{comp}", "comp"),
        (r"\mathbb{E}", "E"), (r"\mathbb{I}", "I"), (r"\mathbb{Z}", "Z"), (r"\mathcal{F}", "F"),
        (r"\in", "∈"), (r"\notin", "∉"), (r"\pm", "±"), (r"\%", "%"),
        (r"\le", "≤"), (r"\ge", "≥"), (r"\neq", "≠"), (r"\approx", "≈"),
        (r"\times", "×"), (r"\cdot", "·"), (r"\cap", "∩"), (r"\cup", "∪"),
        (r"\emptyset", "∅"), (r"\forall", "∀"), (r"\sum", "∑"),
        (r"\max", "max"), (r"\min", "min"), (r"\dots", "…"), (r"\ldots", "…"),
        (r"\omega", "ω"), (r"\zeta", "ζ"), (r"\beta", "β"),
        (r"\delta", "δ"), (r"\sigma", "σ"), (r"\Delta", "Δ"),
        (r"\dot{y}", "ẏ"), (r"\ddot{y}", "ÿ"), (r"\dot{P}", "Ṗ"),
        (r"\{", "{"), (r"\}", "}"), (r"\,", " "), (r"\;", " "), (r"\!", ""),
    ]
    for src, dst in replacements:
        inner = inner.replace(src, dst)
    inner = re.sub(r"\\(?:text|mathrm|mathbb|mathcal|operatorname)\{([^}]*)\}", r"\1", inner)
    return inner


def add_inline_math_runs(p, raw_inner: str, size_pt=12, base_bold=False, cn_font="宋体"):
    """Render inline LaTeX math with real Word subscript/superscript runs and zero raw _/^."""
    s = clean_inline_math(raw_inner)
    # Tokenize _{...}, ^{...}, _x, ^x
    tok_re = re.compile(r"([_^])(?:\{([^}]*)\}|([A-Za-z0-9\+\-−]+))")
    pos = 0
    for m in tok_re.finditer(s):
        if m.start() > pos:
            r = p.add_run(s[pos:m.start()])
            set_run_font(r, cn_font=cn_font, en_font="Cambria Math", size_pt=size_pt, italic=True, bold=base_bold)
        kind = m.group(1)
        val = m.group(2) if m.group(2) is not None else m.group(3)
        r = p.add_run(val)
        set_run_font(
            r, cn_font=cn_font, en_font="Cambria Math", size_pt=size_pt, italic=True, bold=base_bold,
            superscript=(kind == "^")
        )
        if kind == "_":
            r.font.subscript = True
        pos = m.end()
    if pos < len(s):
        r = p.add_run(s[pos:])
        set_run_font(r, cn_font=cn_font, en_font="Cambria Math", size_pt=size_pt, italic=True, bold=base_bold)


def _is_valid_citation_list(inner: str) -> bool:
    parts = re.split(r"[,–\-]", inner)
    try:
        nums = [int(x) for x in parts if x]
        return bool(nums) and all(1 <= n <= 58 for n in nums)
    except ValueError:
        return False


def add_rich_runs(p, text, size_pt=12, base_bold=False, base_italic=False, cn_font="宋体"):
    token_re = re.compile(
        r"(`\[\d+(?:[,–\-]\d+)*\]`|\[\d+(?:[,–\-]\d+)*\]|\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`]+`|\$[^$]+\$)"
    )
    pos = 0
    for m in token_re.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, italic=base_italic)
        tok = m.group(0)
        if tok.startswith("`[") and tok.endswith("]`") and _is_valid_citation_list(tok[2:-2]):
            r = p.add_run(tok[1:-1])
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, superscript=True)
        elif tok.startswith("[") and tok.endswith("]") and _is_valid_citation_list(tok[1:-1]):
            r = p.add_run(tok)
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, superscript=True)
        elif tok.startswith("**") and tok.endswith("**"):
            add_rich_runs(p, tok[2:-2], size_pt=size_pt, base_bold=True, base_italic=base_italic, cn_font=cn_font)
        elif tok.startswith("*") and tok.endswith("*"):
            add_rich_runs(p, tok[1:-1], size_pt=size_pt, base_bold=base_bold, base_italic=True, cn_font=cn_font)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, cn_font=cn_font, en_font="Consolas", size_pt=max(9.0, size_pt - 0.5), bold=base_bold)
        elif tok.startswith("$") and tok.endswith("$"):
            add_inline_math_runs(p, tok[1:-1], size_pt=size_pt, base_bold=base_bold, cn_font=cn_font)
        else:
            r = p.add_run(tok)
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, italic=base_italic)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, italic=base_italic)


def add_body_paragraph(doc, text, indent=True, space_before=0, space_after=0, bold=False, size_pt=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.25
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.widow_control = True
    if indent:
        pf.first_line_indent = Pt(24)
    add_rich_runs(p, text, size_pt=size_pt, base_bold=bold)
    return p


def ensure_caption_styles(doc):
    for name in ("FigureCaption", "TableCaption"):
        if name not in [s.name for s in doc.styles]:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = doc.styles["Normal"]
            st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            st.paragraph_format.widow_control = True


def configure_styles(doc):
    ensure_caption_styles(doc)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    rPr = normal._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:eastAsia"), "宋体")
    pPr_n = normal._element.get_or_add_pPr()
    for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
        if pPr_n.find(qn(tag)) is None:
            el = OxmlElement(tag)
            el.set(qn("w:val"), "1")
            pPr_n.append(el)

    for lvl, (sz, align, sb, sa) in {
        1: (16, WD_ALIGN_PARAGRAPH.CENTER, 12, 12),
        2: (14, WD_ALIGN_PARAGRAPH.LEFT, 12, 6),
        3: (12, WD_ALIGN_PARAGRAPH.LEFT, 8, 4),
    }.items():
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.alignment = align
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        st.paragraph_format.line_spacing = 1.25
        st.paragraph_format.keep_with_next = True
        srPr = st._element.get_or_add_rPr()
        srFonts = srPr.find(qn("w:rFonts"))
        if srFonts is None:
            srFonts = OxmlElement("w:rFonts")
            srPr.insert(0, srFonts)
        srFonts.set(qn("w:ascii"), "Times New Roman")
        srFonts.set(qn("w:hAnsi"), "Times New Roman")
        srFonts.set(qn("w:eastAsia"), "黑体")


def add_heading_styled(doc, text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    sz = {1: 16, 2: 14, 3: 12}[level]
    clean_text = text.replace("`", "")
    r = p.add_run(clean_text)
    set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=sz, bold=True, color_rgb=(0, 0, 0))
    return p


def add_figure(doc, img_path: Path, caption: str):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Cm(14.8))

    p_cap = doc.add_paragraph(style="FigureCaption")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.widow_control = True
    add_rich_runs(p_cap, caption, size_pt=10.5, base_bold=True)


def set_cell_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is not None:
        tcPr.remove(tcBorders)
    top_xml = f'<w:top w:val="single" w:sz="{top}" w:space="0" w:color="000000"/>' if top else '<w:top w:val="none"/>'
    bot_xml = f'<w:bottom w:val="single" w:sz="{bottom}" w:space="0" w:color="000000"/>' if bottom else '<w:bottom w:val="none"/>'
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'{top_xml}<w:left w:val="none"/>{bot_xml}<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)


def set_cell_margins(cell, top=75, bottom=75, left=85, right=85):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def compute_col_widths(headers, rows, total_cm=16.0):
    ncols = len(headers)
    weights = []
    for j in range(ncols):
        max_len = max([len(headers[j])] + [len(r[j]) if j < len(r) else 0 for r in rows])
        weights.append(max(4.0, min(42.0, float(max_len))))
    s = sum(weights)
    return [round(total_cm * w / s, 2) for w in weights]


def add_three_line_table(doc, title, headers, rows):
    if title:
        p_title = doc.add_paragraph(style="TableCaption")
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(4)
        p_title.paragraph_format.keep_with_next = True
        p_title.paragraph_format.widow_control = True
        add_rich_runs(p_title, title, size_pt=10.5, base_bold=True)

    col_widths_cm = compute_col_widths(headers, rows, total_cm=16.0)
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))

    # Repeat header row across pages
    trPr0 = tbl.rows[0]._tr.get_or_add_trPr()
    trPr0.append(OxmlElement("w:tblHeader"))
    trPr0.append(OxmlElement("w:cantSplit"))

    hdr_cells = tbl.rows[0].cells
    for j, h_text in enumerate(headers):
        cell = hdr_cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_borders(cell, top=12, bottom=6)
        set_cell_margins(cell, 85, 85, 80, 80)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        add_rich_runs(p, h_text, size_pt=10.0, base_bold=True)

    for i, row_data in enumerate(rows):
        is_last = (i == len(rows) - 1)
        trPr = tbl.rows[i + 1]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        row_cells = tbl.rows[i + 1].cells
        for j in range(len(headers)):
            val = row_data[j] if j < len(row_data) else ""
            cell = row_cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_borders(cell, top=None, bottom=12 if is_last else None)
            set_cell_margins(cell, 65, 65, 80, 80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if len(val) > 14 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            add_rich_runs(p, val, size_pt=9.5, base_bold=False)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


# ---- Native Word OMML Helpers ----
def m_r(text, sty="p"):
    sty_xml = f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else ""
    safe = html.escape(text, quote=False)
    return f'<m:r>{sty_xml}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:sz w:val="24"/></w:rPr><m:t>{safe}</m:t></m:r>'


def m_sub(base_xml, sub_xml):
    return f'<m:sSub><m:e>{base_xml}</m:e><m:sub>{sub_xml}</m:sub></m:sSub>'


def m_sup(base_xml, sup_xml):
    return f'<m:sSup><m:e>{base_xml}</m:e><m:sup>{sup_xml}</m:sup></m:sSup>'


def m_frac(num_xml, den_xml):
    return f'<m:f><m:num>{num_xml}</m:num><m:den>{den_xml}</m:den></m:f>'


def m_rad(inner_xml):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{inner_xml}</m:e></m:rad>'


def m_delim(inner_xml, beg="(", end=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr><m:e>{inner_xml}</m:e></m:d>'


def m_acc(base_xml, ch="̇"):
    return f'<m:acc><m:accPr><m:chr m:val="{ch}"/></m:accPr><m:e>{base_xml}</m:e></m:acc>'


def m_eq_row(cells_xml):
    rows = "".join(f'<m:mr><m:e>{c}</m:e></m:mr>' for c in cells_xml)
    return f'<m:m>{rows}</m:m>'


def add_omml_equation(doc, omath_inner_xml, eq_num):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    c0, c1 = tbl.rows[0].cells
    c0.width = Cm(14.0)
    c1.width = Cm(2.0)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(4)
    p0.paragraph_format.space_after = Pt(4)
    omath = etree.fromstring(f'<m:oMath xmlns:m="{M_NS}" {nsdecls("w")}>{omath_inner_xml}</m:oMath>')
    p0._p.append(omath)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(4)
    p1.paragraph_format.space_after = Pt(4)
    r = p1.add_run(eq_num)
    set_run_font(r, size_pt=12)


# ---- All 10 Native OMML Equation Builders ----
def eq_2_1(doc):
    xv = m_sub(m_r("x", "i"), m_r("v", "i"))
    om = m_sub(m_r("ω", "i"), m_r("v", "i"))
    ze = m_sub(m_r("ζ", "i"), m_r("v", "i"))
    add_omml_equation(doc, m_acc(xv, "̈") + m_r(" + 2", "p") + ze + om + m_acc(xv, "̇") + m_r(" + ", "p") + m_sup(om, m_r("2", "p")) + xv + m_r(" = ", "p") + m_sup(om, m_r("2", "p")) + m_r("u", "i"), "(2-1)")


def eq_2_2(doc):
    xv = m_sub(m_r("x", "i"), m_r("v", "i"))
    xveff = m_sub(m_r("x", "i"), m_r("v,eff", "i"))
    f1 = m_frac(xv + m_r(" − δ", "i"), m_r("1 − δ", "p")) + m_r(",   ", "p") + xv + m_r(" > δ", "i")
    f2 = m_r("0,   |", "p") + xv + m_r("| ≤ δ", "i")
    f3 = m_frac(xv + m_r(" + δ", "i"), m_r("1 − δ", "p")) + m_r(",   ", "p") + xv + m_r(" < −δ", "i")
    add_omml_equation(doc, xveff + m_r(" = ", "p") + m_delim(m_eq_row([f1, f2, f3]), "{", ""), "(2-2)")


def eq_2_3(doc):
    xveff = m_sub(m_r("x", "i"), m_r("v,eff", "i"))
    QL = m_sub(m_r("Q", "i"), m_r("L", "i"))
    Kq = m_sub(m_r("K", "i"), m_r("q", "i"))
    Ps = m_sub(m_r("P", "i"), m_r("s", "i"))
    PL = m_sub(m_r("P", "i"), m_r("L", "i"))
    add_omml_equation(doc, QL + m_r(" = ", "p") + Kq + xveff + m_rad(m_frac(m_r("max", "p") + m_delim(Ps + m_r(" − sign", "p") + m_delim(xveff) + PL), Ps)), "(2-3)")


def eq_2_4(doc):
    QL = m_sub(m_r("Q", "i"), m_r("L", "i"))
    PL = m_sub(m_r("P", "i"), m_r("L", "i"))
    be = m_sub(m_r("β", "i"), m_r("e", "i"))
    Vt = m_sub(m_r("V", "i"), m_r("t", "i"))
    Ap = m_sub(m_r("A", "i"), m_r("p", "i"))
    Ct = m_sub(m_r("C", "i"), m_r("t", "i"))
    Bp = m_sub(m_r("B", "i"), m_r("p", "i"))
    FL = m_sub(m_r("F", "i"), m_r("L", "i"))
    r1 = m_acc(PL, "̇") + m_r(" = ", "p") + m_frac(m_r("4", "p") + be, Vt) + m_delim(QL + m_r(" − ", "p") + Ap + m_acc(m_r("y", "i"), "̇") + m_r(" − ", "p") + Ct + PL)
    r2 = m_r("m", "i") + m_acc(m_r("y", "i"), "̈") + m_r(" = ", "p") + Ap + PL + m_r(" − ", "p") + Bp + m_acc(m_r("y", "i"), "̇") + m_r(" − ", "p") + FL + m_delim(m_r("t", "i"))
    add_omml_equation(doc, m_delim(m_eq_row([r1, r2]), "{", ""), "(2-4)")


def eq_3_1(doc):
    c_b = m_r("C", "i") + m_delim(m_r("b", "i"))
    row1 = m_r("(d, c, t),   d, c, t ∈ {0, 1} ∧ t ≤ c ≤ d", "p")
    row2 = m_sub(m_r("⊥", "p"), m_r("reject", "p")) + m_r(",   otherwise", "p")
    add_omml_equation(doc, c_b + m_r(" = ", "p") + m_delim(m_eq_row([row1, row2]), "{", ""), "(3-1)")


def eq_3_2(doc):
    oi = m_sub(m_r("o", "i"), m_r("i", "i"))
    si = m_sub(m_r("s", "i"), m_r("i", "i"))
    oj = m_sub(m_r("o", "i"), m_r("j", "i"))
    sj = m_sub(m_r("s", "i"), m_r("j", "i"))
    c1 = oi + m_r(" ≥ 0,  ", "p") + si + m_r(" > 0,  ", "p") + oi + m_r(" + ", "p") + si + m_r(" ≤ M,   ∀i ∈ {1,…,k}", "p")
    c2 = m_r("[", "p") + oi + m_r(", ", "p") + oi + m_r(" + ", "p") + si + m_r(") ∩ [", "p") + oj + m_r(", ", "p") + oj + m_r(" + ", "p") + sj + m_r(") = ∅,   ∀i ≠ j", "p")
    add_omml_equation(doc, m_delim(m_eq_row([c1, c2]), "{", ""), "(3-2)")


def eq_3_3(doc):
    mask = m_delim(m_sup(m_r("2", "p"), m_r("w", "i")) + m_r(" − 1", "p"))
    xm = m_delim(m_r("x mod ", "p") + m_sup(m_r("2", "p"), m_r("w", "i")))
    r_def = m_r("r = ", "p") + mask + m_r(" − ", "p") + xm
    b1 = mask + m_r(" − x,   无符号整型", "p")
    b2 = m_r("r − ", "p") + m_sup(m_r("2", "p"), m_r("w", "i")) + m_r("·I[r ≥ ", "p") + m_sup(m_r("2", "p"), m_r("w−1", "i")) + m_r("],   有符号整型", "p")
    b3 = m_r("其中 ", "p") + r_def
    add_omml_equation(doc, m_sub(m_r("bitnot", "p"), m_r("w", "i")) + m_delim(m_r("x", "i")) + m_r(" = ", "p") + m_delim(m_eq_row([b1, b2, b3]), "{", ""), "(3-3)")


def eq_3_4(doc):
    r31 = m_r("n ≤ ", "p") + m_sub(m_r("N", "i"), m_r("file", "p")) + m_r(" = 256,   max S(", "p") + m_sub(m_r("f", "i"), m_r("i", "i")) + m_r(") ≤ ", "p") + m_sub(m_r("B", "i"), m_r("file", "p")) + m_r(" = 2 MiB", "p")
    r32 = m_r("∑ S(", "p") + m_sub(m_r("f", "i"), m_r("i", "i")) + m_r(") ≤ ", "p") + m_sub(m_r("B", "i"), m_r("total", "p")) + m_r(" = 8 MiB", "p")
    r33 = m_sub(m_r("B", "i"), m_r("map", "p")) + m_r(" ≤ 128 MiB,   ", "p") + m_sub(m_r("T", "i"), m_r("prep", "p")) + m_r(" < 120 s", "p")
    add_omml_equation(doc, m_delim(m_eq_row([r31, r32, r33]), "{", ""), "(3-4)")


def eq_4_1(doc):
    pfp = m_sub(m_r("P", "i"), m_r("FP", "p"))
    pe = m_sub(m_r("p", "i"), m_r("e", "i"))
    inner = pfp + m_delim(pe + m_r(", M", "i")) + m_r(" = 1 − ", "p") + m_sup(m_delim(m_r("1 − ", "p") + pe), m_r("M", "i"))
    add_omml_equation(doc, inner, "(4-1)")


def eq_4_2(doc):
    pw = m_sub(m_r("p", "i"), m_r("w", "i"))
    pr = m_sub(m_r("p", "i"), m_r("r", "i"))
    p_ctrl = m_sub(m_r("P", "b"), m_r("ctrl", "p"))
    r1 = m_r("P(Confirmed) = (1 − ", "p") + pw + m_r(")(1 − ", "p") + pr + m_r(")", "p")
    r2 = m_r("P(Rejected) = ", "p") + pw + m_r("(1 − ", "p") + pr + m_r("),   P(Uncertain) = ", "p") + pr
    r3 = m_sub(m_sup(m_r("P", "i"), m_r("LH", "p")), m_r("FP", "p")) + m_delim(pw + m_r(", ", "p") + pr) + m_r(" ≡ 0", "p")
    add_omml_equation(doc, p_ctrl + m_delim(pw + m_r(", ", "p") + pr) + m_r(": ", "p") + m_delim(m_eq_row([r1, r2, r3]), "{", ""), "(4-2)")


def eq_4_3(doc):
    ps = m_sub(m_r("P", "i"), m_r("succ", "p"))
    pk = m_sup(m_r("p", "i"), m_r("K", "i"))
    left = ps + m_delim(m_r("p, K", "i")) + m_r(" = 1 − ", "p") + pk + m_r(",    ", "p")
    en = m_r("E[N] = ", "p") + m_frac(m_r("1 − ", "p") + pk, m_r("1 − p", "p"))
    add_omml_equation(doc, left + en, "(4-3)")


def eq_4_4(doc):
    k_min = m_sub(m_r("K", "i"), m_r("min", "p")) + m_delim(m_r("p", "i"))
    t_min = m_sub(m_r("T", "i"), m_r("min", "p")) + m_delim(m_r("p", "i"))
    t_tx = m_sub(m_r("T", "i"), m_r("tx", "p"))
    t_ack = m_sub(m_r("T", "i"), m_r("ack", "p"))
    t_bo = m_sub(m_r("T", "i"), m_r("backoff", "p"))
    left = k_min + m_r(" = ⌈", "p") + m_frac(m_r("ln α", "p"), m_r("ln p", "p")) + m_r("⌉,   ", "p")
    right = t_min + m_r(" = ", "p") + k_min + m_delim(t_tx + m_r(" + ", "p") + t_ack) + m_r(" + (", "p") + k_min + m_r(" − 1)", "p") + t_bo
    add_omml_equation(doc, left + right, "(4-4)")


def eq_5_1(doc):
    s_start = m_sub(m_r("s", "i"), m_r("start", "p"))
    s_cons = m_sub(m_r("s", "i"), m_r("cons", "p"))
    s_next = m_sub(m_r("s", "i"), m_r("next", "p"))
    s_old = m_sub(m_r("s", "i"), m_r("oldest", "p"))
    n_un = m_sub(m_r("N", "i"), m_r("unread", "p"))
    d_dr = m_sub(m_r("Δ", "i"), m_r("drop", "p"))
    r1 = s_start + m_r(" = max(", "p") + s_cons + m_r(", ", "p") + s_next + m_r(" − n)", "p")
    r2 = n_un + m_r(" = max(0, ", "p") + s_next + m_r(" − ", "p") + s_start + m_r(")", "p")
    r3 = d_dr + m_r(" = max(0, ", "p") + s_old + m_r(" − ", "p") + s_cons + m_r(")", "p")
    add_omml_equation(doc, m_delim(m_eq_row([r1, r2, r3]), "{", ""), "(5-1)")


def eq_5_2(doc):
    lam = m_sub(m_r("λ", "i"), m_r("sample", "p"))
    nc = m_sub(m_r("N", "i"), m_r("c", "i"))
    ts = m_sub(m_r("T", "i"), m_r("s", "i"))
    mu = m_sub(m_r("μ", "i"), m_r("WAL", "p"))
    qmax = m_sub(m_r("Q", "i"), m_r("max", "p"))
    tstall = m_sub(m_r("T", "i"), m_r("stall,max", "p"))
    left = lam + m_r(" = ", "p") + m_frac(nc, ts) + m_r(" < ", "p") + mu + m_r(",    ", "p")
    right = tstall + m_r(" = ", "p") + m_frac(qmax, lam)
    add_omml_equation(doc, left + right, "(5-2)")


EQ_BUILDERS = {
    "(2-1)": eq_2_1, "(2-2)": eq_2_2, "(2-3)": eq_2_3, "(2-4)": eq_2_4,
    "(3-1)": eq_3_1, "(3-2)": eq_3_2, "(3-3)": eq_3_3, "(3-4)": eq_3_4,
    "(4-1)": eq_4_1, "(4-2)": eq_4_2, "(4-3)": eq_4_3, "(4-4)": eq_4_4,
    "(5-1)": eq_5_1, "(5-2)": eq_5_2,
}


# ---- Section & Header/Footer Helpers ----
def configure_page_margins(sec):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.8)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)


def set_section_header_footer(sec, page_fmt="decimal", start_at=None, hide_first=False):
    sec.different_first_page_header_footer = hide_first
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False

    if not hide_first:
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hr = hp.add_run("上海应用技术大学专业硕士学位论文")
        set_run_font(hr, cn_font="宋体", size_pt=9)
        pPr = hp._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="4" w:color="444444"/></w:pBdr>'))

        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fld = parse_xml(
            f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
            '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>'
            '</w:fldSimple>'
        )
        fp._p.append(fld)

    sectPr = sec._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), page_fmt)
    if start_at is not None:
        pgNumType.set(qn("w:start"), str(start_at))


def enable_update_fields_on_open(doc):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def add_toc_field(doc, instr=' TOC \\o "1-3" \\h \\z \\u ',
                  placeholder="（请在 Word 中右键点击“更新域”以自动生成完整页码目录）"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

    def _run_fld(fld_char_type=None, fld_instr=None, text=None):
        r = p.add_run()
        set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=12)
        if fld_char_type:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), fld_char_type)
            r._r.append(fc)
        if fld_instr:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = fld_instr
            r._r.append(it)
        if text:
            r.text = text

    _run_fld(fld_char_type="begin")
    _run_fld(fld_instr=instr)
    _run_fld(fld_char_type="separate")
    _run_fld(text=placeholder)
    _run_fld(fld_char_type="end")


# ---- Cover, Abstracts & References Builder ----
def add_cover_page(doc):
    p0 = doc.add_paragraph()
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(28)
    p0.paragraph_format.space_after = Pt(18)
    r0 = p0.add_run("上海应用技术大学")
    set_run_font(r0, cn_font="黑体", size_pt=24, bold=True)

    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(42)
    r1 = p1.add_run("专业硕士学位论文")
    set_run_font(r1, cn_font="宋体", size_pt=20, bold=True)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(12)
    p2.paragraph_format.space_after = Pt(12)
    p2.paragraph_format.line_spacing = 1.35
    r2 = p2.add_run("面向电液伺服系统的全集成组态平台\n核心技术研究与实现")
    set_run_font(r2, cn_font="黑体", size_pt=22, bold=True)

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(4)
    p3.paragraph_format.space_after = Pt(36)
    p3.paragraph_format.line_spacing = 1.25
    r3 = p3.add_run(
        "Research and Implementation of Core Technologies for a Fully Integrated\n"
        "Configuration Platform Oriented to Electro-Hydraulic Servo Systems"
    )
    set_run_font(r3, en_font="Times New Roman", size_pt=13, italic=True)

    meta = [
        ("培养单位：", "智能技术学部"),
        ("专业领域：", "086100 交通运输"),
        ("作者姓名：", "刘宇豪"),
        ("学　　号：", "246152113"),
        ("校内导师：", "谢鲲 教授"),
        ("企业导师：", "吴浩 高级工程师"),
    ]
    tbl = doc.add_table(rows=len(meta), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    for i, (k, v) in enumerate(meta):
        c0, c1 = tbl.rows[i].cells
        c0.width = Cm(3.6)
        c1.width = Cm(6.8)
        set_cell_margins(c0, 80, 80, 60, 60)
        set_cell_margins(c1, 80, 80, 60, 60)
        set_cell_borders(c0, None, None)
        set_cell_borders(c1, None, 6)
        p_k = c0.paragraphs[0]
        p_k.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        rk = p_k.add_run(k)
        set_run_font(rk, cn_font="黑体", size_pt=14, bold=True)
        p_v = c1.paragraphs[0]
        p_v.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rv = p_v.add_run(v)
        set_run_font(rv, cn_font="宋体", en_font="Times New Roman", size_pt=14)

    p_dt = doc.add_paragraph()
    p_dt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dt.paragraph_format.space_before = Pt(36)
    rdt = p_dt.add_run("二〇二六年十二月")
    set_run_font(rdt, cn_font="宋体", size_pt=14, bold=True)


def add_declaration_page(doc):
    p_h1 = doc.add_paragraph()
    p_h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h1.paragraph_format.space_before = Pt(12)
    p_h1.paragraph_format.space_after = Pt(16)
    r_h1 = p_h1.add_run("学位论文原创性声明")
    set_run_font(r_h1, cn_font="黑体", size_pt=16, bold=True)

    add_body_paragraph(
        doc,
        "本人郑重声明：所呈交的学位论文，是本人在导师的指导下，独立进行研究工作所取得的成果。"
        "除文中已经注明引用的内容外，本论文不含任何其他个人或集体已经发表或撰写过的作品成果。"
        "对本文的研究做出重要贡献的个人和集体，均已在文中以明确方式标明。本人完全意识到本声明的法律结果由本人承担。",
        indent=True, space_after=16
    )
    p_s1 = doc.add_paragraph()
    p_s1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_s1.paragraph_format.space_after = Pt(28)
    r_s1 = p_s1.add_run("学位论文作者签名：_______________        日期：    年   月   日")
    set_run_font(r_s1, cn_font="宋体", size_pt=12)

    p_h2 = doc.add_paragraph()
    p_h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h2.paragraph_format.space_before = Pt(12)
    p_h2.paragraph_format.space_after = Pt(16)
    r_h2 = p_h2.add_run("学位论文版权使用授权书")
    set_run_font(r_h2, cn_font="黑体", size_pt=16, bold=True)

    add_body_paragraph(
        doc,
        "本学位论文作者完全了解学校有关保留、使用学位论文的规定，同意学校保留并向国家有关部门或机构送交论文的复印件和电子版，"
        "允许论文被查阅和借阅。本人授权上海应用技术大学可以将本学位论文的全部或部分内容编入有关数据库进行检索，"
        "可以采用影印、缩印或扫描等复制手段保存和汇编本学位论文。",
        indent=True, space_after=18
    )
    p_s2 = doc.add_paragraph()
    p_s2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_s2.paragraph_format.space_after = Pt(10)
    r_s2 = p_s2.add_run("学位论文作者签名：_______________        指导教师签名：_______________")
    set_run_font(r_s2, cn_font="宋体", size_pt=12)

    p_s3 = doc.add_paragraph()
    p_s3.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r_s3 = p_s3.add_run("日期：    年   月   日                      日期：    年   月   日")
    set_run_font(r_s3, cn_font="宋体", size_pt=12)


def add_front_matter(doc):
    ch00 = (DRAFT_DIR / "Ch00_封面、中英文摘要与参考文献.md").read_text(encoding="utf-8")
    cn_match = re.search(r"## 摘 要\s*(.*?)\s*---\s*## Abstract", ch00, re.S)
    en_match = re.search(r"## Abstract\s*(.*?)\s*---\s*## 参考文献", ch00, re.S)
    ref_match = re.search(r"## 参考文献\s*(.*)$", ch00, re.S)

    # Originality Declaration & Authorization
    add_declaration_page(doc)
    doc.add_page_break()

    # Chinese Abstract
    add_heading_styled(doc, "摘 要", 1)
    for blk in cn_match.group(1).strip().split("\n\n"):
        blk = blk.strip()
        if not blk:
            continue
        if blk.startswith("**关键词**"):
            add_body_paragraph(doc, blk, indent=False, space_before=10)
        else:
            add_body_paragraph(doc, blk, indent=True)

    doc.add_page_break()

    # English Abstract
    add_heading_styled(doc, "Abstract", 1)
    for blk in en_match.group(1).strip().split("\n\n"):
        blk = blk.strip()
        if not blk:
            continue
        if blk.startswith("**Keywords**"):
            add_body_paragraph(doc, blk, indent=False, space_before=10)
        else:
            add_body_paragraph(doc, blk, indent=True)

    doc.add_page_break()

    # TOC Page
    add_heading_styled(doc, "目 录", 1)
    add_toc_field(doc)

    doc.add_page_break()

    # Figure List Page (图目录)
    p_tof = doc.add_paragraph()
    p_tof.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tof.paragraph_format.space_before = Pt(12)
    p_tof.paragraph_format.space_after = Pt(12)
    r_tof = p_tof.add_run("图 目 录")
    set_run_font(r_tof, cn_font="黑体", size_pt=16, bold=True)
    add_toc_field(
        doc,
        instr=' TOC \\h \\z \\t "FigureCaption,1" ',
        placeholder="（请在 Word 中更新域以生成图目录）",
    )

    doc.add_page_break()

    # Table List Page (表目录)
    p_tot = doc.add_paragraph()
    p_tot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tot.paragraph_format.space_before = Pt(12)
    p_tot.paragraph_format.space_after = Pt(12)
    r_tot = p_tot.add_run("表 目 录")
    set_run_font(r_tot, cn_font="黑体", size_pt=16, bold=True)
    add_toc_field(
        doc,
        instr=' TOC \\h \\z \\t "TableCaption,1" ',
        placeholder="（请在 Word 中更新域以生成表目录）",
    )

    doc.add_page_break()

    # Abbreviations & Symbols Table
    p_abbr = doc.add_paragraph()
    p_abbr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abbr.paragraph_format.space_before = Pt(12)
    p_abbr.paragraph_format.space_after = Pt(12)
    r_abbr = p_abbr.add_run("主要符号与缩略语对照表")
    set_run_font(r_abbr, cn_font="黑体", size_pt=16, bold=True)
    add_three_line_table(
        doc,
        "",
        ["缩略语 / 符号", "英文全称", "中文含义"],
        [
            ["EHSS", "Electro-Hydraulic Servo System", "电液伺服系统"],
            ["DSL", "Domain-Specific Language", "领域特定语言"],
            ["DSP", "Digital Signal Processor", "数字信号处理器"],
            ["AST / CST", "Abstract / Concrete Syntax Tree", "抽象语法树 / 具体语法树"],
            ["ABI", "Application Binary Interface", "应用程序二进制接口"],
            ["IDE", "Integrated Development Environment", "集成开发环境"],
            ["SIL / HIL", "Software / Hardware-in-the-Loop", "软件在环 / 硬件在环"],
            ["WAL", "Write-Ahead Logging", "预写式日志"],
            ["OPC DA", "OLE for Process Control Data Access", "过程控制数据访问标准"],
            ["STA", "Single-Threaded Apartment", "单线程套间（COM 线程模型）"],
            ["TOCTOU", "Time-of-Check to Time-of-Use", "检查时间与使用时间竞态差"],
            ["RMSE", "Root Mean Square Error", "均方根误差"],
        ],
    )

    return ref_match.group(1).strip()


# ---- Markdown Chapter Parser ----
def parse_md_table(lines, start_idx):
    raw_rows = []
    i = start_idx
    while i < len(lines) and lines[i].strip().startswith("|"):
        row_str = lines[i].strip()
        cells = [c.strip() for c in row_str.strip("|").split("|")]
        raw_rows.append(cells)
        i += 1
    if len(raw_rows) >= 2 and all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in raw_rows[1]):
        headers = raw_rows[0]
        data_rows = raw_rows[2:]
        return headers, data_rows, i
    return None, None, start_idx + 1


MERMAID_FIG_MAP = {
    "2.1": "fig_2_1_ehss_closed_loop.png",
    "2.2": "fig_2_2_four_layer_architecture.png",
    "2.3": "fig_2_3_project_workflow.png",
    "3.1": "fig_3_1_dsl_pipeline.png",
    "3.2": "fig_3_2_capability_contract.png",
    "3.3": "fig_3_3_runtime_field_layout.png",
    "3.4": "fig_3_4_input_budget_rollback.png",
}


def render_chapter_md(doc, md_path: Path, is_first_chapter=False):
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    i = 0
    pending_table_title = None

    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1
            continue

        # Skip fenced mermaid code blocks (replaced by 300 DPI PNG via > **图 X.Y ...**)
        if line.startswith("```mermaid"):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                i += 1
            if i < len(lines):
                i += 1
            continue

        # Render other fenced code blocks (e.g. ```pascal DSL listings) cleanly
        if line.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i].rstrip())
                i += 1
            if i < len(lines):
                i += 1
            for cl in code_lines:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(24)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.1
                r = p.add_run(cl if cl else " ")
                r.font.name = "Consolas"
                r.font.size = Pt(9.0)
            continue

        # Headings
        if line.startswith("# "):
            if not is_first_chapter:
                doc.add_page_break()
            add_heading_styled(doc, line[2:].strip(), 1)
            i += 1
            continue
        if line.startswith("## "):
            add_heading_styled(doc, line[3:].strip(), 2)
            i += 1
            continue
        if line.startswith("### "):
            add_heading_styled(doc, line[4:].strip(), 3)
            i += 1
            continue

        # Display math block $$ ... \tag{X-Y} $$
        if line == "$$" or (line.startswith("$$") and line.endswith("$$")):
            if line.startswith("$$") and line.endswith("$$") and len(line) > 4:
                math_block = line
                i += 1
            else:
                buf = [line]
                i += 1
                while i < len(lines) and lines[i].strip() != "$$":
                    buf.append(lines[i])
                    i += 1
                if i < len(lines):
                    buf.append(lines[i])
                    i += 1
                math_block = "\n".join(buf)
            tag_m = re.search(r"\\tag\{([^}]+)\}", math_block)
            if tag_m:
                eq_key = f"({tag_m.group(1)})"
                if eq_key in EQ_BUILDERS:
                    EQ_BUILDERS[eq_key](doc)
                    continue
            raise ValueError(f"Missing OMML builder for equation block in {md_path.name}: {math_block}")

        # Image + caption
        img_m = re.match(r"^!\[(.*?)\]\((.*?)\)$", line)
        if img_m:
            alt_text, rel_path = img_m.group(1), img_m.group(2)
            img_file = (md_path.parent / rel_path).resolve()
            caption = alt_text
            # Check next non-empty line for bold figure caption
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and re.match(r"^\*\*图\s+\d+\.\d+.*\*\*$", lines[j].strip()):
                caption = lines[j].strip()[2:-2]
                i = j + 1
            else:
                i += 1
            add_figure(doc, img_file, caption)
            continue

        # Blockquote figure caption > **图 X.Y ...** (from Ch02/Ch03 mermaid placeholders)
        fig_bq = re.match(r"^>\s*\*\*图\s+(\d+\.\d+)\s+(.*?)\*\*(.*)$", line)
        if fig_bq:
            fig_num = fig_bq.group(1)
            fig_title = f"图 {fig_num} {fig_bq.group(2)}".strip()
            if fig_num in MERMAID_FIG_MAP:
                add_figure(doc, FIG_DIR / MERMAID_FIG_MAP[fig_num], fig_title)
            i += 1
            continue

        # Bold Table Caption **表 X.Y ...** or > **表 X.Y ...**
        tbl_m = re.match(r"^(?:>\s*)?\*\*(表\s+\d+\.\d+.*?)\*\*$", line)
        if tbl_m:
            pending_table_title = tbl_m.group(1)
            i += 1
            continue

        # Markdown Pipe Table
        if line.startswith("|"):
            headers, data_rows, next_i = parse_md_table(lines, i)
            if headers is not None:
                title = pending_table_title or "数据表"
                pending_table_title = None
                add_three_line_table(doc, title, headers, data_rows)
                i = next_i
                continue

        # Bullet / Numbered list item
        if re.match(r"^-\s+", line):
            body = re.sub(r"^-\s+", "", line)
            add_body_paragraph(doc, body, indent=True)
            i += 1
            continue

        # Formula legend ("式中：...") -> no first-line indent
        if line.startswith("式中："):
            add_body_paragraph(doc, line, indent=False)
            i += 1
            continue

        # Normal paragraph
        add_body_paragraph(doc, line, indent=True)
        i += 1


def add_back_matter(doc, ref_text: str):
    doc.add_page_break()
    add_heading_styled(doc, "参考文献", 1)
    for line in ref_text.splitlines():
        s = line.strip()
        if not s:
            continue
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.25
        pf.space_before = Pt(0)
        pf.space_after = Pt(2)
        pf.left_indent = Pt(24)
        pf.first_line_indent = Pt(-24)
        r = p.add_run(s)
        set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=10.5)

    doc.add_page_break()
    add_heading_styled(doc, "致 谢", 1)
    add_body_paragraph(
        doc,
        "时光荏苒，研究生阶段的学习与研究工作即将画上句号。本论文是在校内导师谢鲲教授和企业导师吴浩高级工程师的悉心指导下完成的。"
        "从课题选题论证、电液伺服系统控制机理梳理，到系统架构重构与消融实验设计，两位导师均给予了细致入微的指导与严格把关，"
        "在此谨致以最诚挚的谢意！",
        indent=True
    )
    add_body_paragraph(
        doc,
        "同时感谢上海应用技术大学智能技术学部各位任课教师与实验室同窗在研究过程中的热情交流与帮助，"
        "也感谢家人在求学期间一贯的理解、鼓励与默默支持。未来我将继续保持严谨求实的工程科研态度，在工作中不断进取。",
        indent=True
    )

    doc.add_page_break()
    add_heading_styled(doc, "攻读硕士学位期间取得的科研成果", 1)
    add_body_paragraph(
        doc,
        "1. 参与研发《面向电液伺服系统的全集成组态平台（LH）》核心软件系统（C++17 / Qt 5.15.2 与 Python/ANTLR4），"
        "独立承担构件化 DSL 契约式编译、统一设备后端抽象、五阶段确定性下载状态机、单调序号环形缓冲监控与异步 SQLite WAL 持久化等关键模块设计及自动化回归验证。",
        indent=True
    )
    add_body_paragraph(
        doc,
        "2. （注：此处可根据实际投稿或录用的学术论文、发明专利及软件著作权清单补充填写具体题录信息。）",
        indent=True
    )


def build_full_thesis():
    from datetime import datetime
    doc = Document()
    doc.core_properties.author = "刘宇豪"
    doc.core_properties.title = "面向电液伺服系统的全集成组态平台核心技术研究与实现"
    doc.core_properties.subject = "086100 交通运输 专业硕士学位论文"
    doc.core_properties.comments = ""
    doc.core_properties.created = datetime(2026, 12, 10, 10, 0, 0)
    doc.core_properties.modified = datetime(2026, 12, 10, 10, 0, 0)
    configure_styles(doc)
    enable_update_fields_on_open(doc)

    # Section 1: Cover (no header/footer)
    sec1 = doc.sections[0]
    configure_page_margins(sec1)
    set_section_header_footer(sec1, page_fmt="upperRoman", start_at=1, hide_first=True)
    add_cover_page(doc)

    # Section 2: Front Matter (Roman numerals starting at I)
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_page_margins(sec2)
    set_section_header_footer(sec2, page_fmt="upperRoman", start_at=1, hide_first=False)
    ref_text = add_front_matter(doc)

    # Section 3: Main Body & Back Matter (Arabic numerals starting at 1)
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_page_margins(sec3)
    set_section_header_footer(sec3, page_fmt="decimal", start_at=1, hide_first=False)

    for idx, ch_path in enumerate(CHAPTER_FILES):
        render_chapter_md(doc, ch_path, is_first_chapter=(idx == 0))

    add_back_matter(doc, ref_text)

    out_path = OUT_DOCX
    try:
        doc.save(str(out_path))
    except PermissionError:
        out_path = OUT_DOCX.with_name(OUT_DOCX.stem + "_更新版.docx")
        doc.save(str(out_path))
    print(f"Successfully built unified thesis Word document: {out_path}")


if __name__ == "__main__":
    build_full_thesis()
