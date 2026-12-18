# -*- coding: utf-8 -*-
"""Build formatted Microsoft Word (.docx) for Chapter 2 with embedded 300 DPI figures,
academic three-line tables, and native editable Word OMML equations (2-1)-(2-4)."""
from pathlib import Path
import html
import re
from lxml import etree
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE = Path(__file__).resolve().parents[1]
FIG_DIR = BASE / "figures"
OUT_DOCX = BASE / "draft" / "Ch02_电液伺服系统特性分析与全集成平台总体架构.docx"
OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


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


def add_body_paragraph(doc, text, indent=True, space_before=0, space_after=0, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.25
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(24)
    add_rich_runs(p, text, base_bold=bold)
    return p


def add_rich_runs(p, text, size_pt=12, base_bold=False, cn_font="宋体"):
    """Parse inline `code`, **bold**, `[n]` citations, and simple inline $...$ symbols."""
    # Tokenize: `...`, **...**, `[n]`, $...$
    token_re = re.compile(r"(`\[\d+(?:[,–-]\d+)*\]`|\*\*[^*]+\*\*|`[^`]+`|\$[^$]+\$)")
    pos = 0
    for m in token_re.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold)
        tok = m.group(0)
        if tok.startswith("`[") and tok.endswith("]`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold, superscript=True)
        elif tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=True)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            set_run_font(r, cn_font=cn_font, en_font="Consolas", size_pt=size_pt - 0.5, bold=base_bold)
        elif tok.startswith("$") and tok.endswith("$"):
            inner = tok[1:-1]
            # Clean readable inline math representation
            inner = (inner.replace(r"\text{ ms}", " ms")
                          .replace(r"\text{ MPa}", " MPa")
                          .replace(r"\text{ Hz}", " Hz")
                          .replace(r"\text{rad/s}", "rad/s")
                          .replace(r"\text{m}^3/\text{s}", "m³/s")
                          .replace(r"\text{m}^3/(\text{s}\cdot\text{Pa})", "m³/(s·Pa)")
                          .replace(r"\text{N}\cdot\text{s}/\text{m}", "N·s/m")
                          .replace(r"\text{m}^2", "m²")
                          .replace(r"\text{m}^3", "m³")
                          .replace(r"\text{Pa}", "Pa")
                          .replace(r"\text{kg}", "kg")
                          .replace(r"\text{N}", "N")
                          .replace(r"\in", "∈")
                          .replace(r"\le", "≤")
                          .replace(r"\ge", "≥")
                          .replace(r"\omega_v", "ωᵥ")
                          .replace(r"\zeta_v", "ζᵥ")
                          .replace(r"\beta_e", "βₑ")
                          .replace(r"\delta", "δ")
                          .replace(r"\dot{y}", "ẏ")
                          .replace(r"\ddot{y}", "ÿ")
                          .replace(r"\dot{P}_L", "Ṗ_L")
                          .replace(r"\mathrm{eff}", "eff"))
            r = p.add_run(inner)
            set_run_font(r, cn_font=cn_font, en_font="Cambria Math", size_pt=size_pt, italic=True)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, cn_font=cn_font, size_pt=size_pt, bold=base_bold)


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.25
    pf.keep_with_next = True
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(12)
        pf.space_after = Pt(12)
        r = p.add_run(text)
        set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=16, bold=True)
    elif level == 2:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
        r = p.add_run(text)
        set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=14, bold=True)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.space_before = Pt(8)
        pf.space_after = Pt(4)
        r = p.add_run(text)
        set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=12, bold=True)
    return p


def add_figure(doc, img_name, caption):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(FIG_DIR / img_name), width=Cm(14.8))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=10.5, bold=True)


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


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_three_line_table(doc, title, headers, rows, col_widths_cm):
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(4)
    p_title.paragraph_format.keep_with_next = True
    r = p_title.add_run(title)
    set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=10.5, bold=True)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    # Clear default table borders
    tblPr = tbl._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(tblBorders)

    # Header row
    hdr_cells = tbl.rows[0].cells
    for j, h_text in enumerate(headers):
        cell = hdr_cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_borders(cell, top=12, bottom=6)
        set_cell_margins(cell, 90, 90, 90, 90)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        add_rich_runs(p, h_text, size_pt=10.5, base_bold=True)

    # Data rows
    for i, row_data in enumerate(rows):
        is_last = (i == len(rows) - 1)
        row_cells = tbl.rows[i + 1].cells
        for j, val in enumerate(row_data):
            cell = row_cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_borders(cell, top=None, bottom=12 if is_last else None)
            set_cell_margins(cell, 70, 70, 90, 90)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if len(val) > 12 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            add_rich_runs(p, val, size_pt=10.0, base_bold=False)

    # Small spacer after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


# ---- Native Word OMML Helpers ----
def m_r(text, sty="p"):
    """Create <m:r> math run."""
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


def add_header_footer(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.8)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.5)

    # Header
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hr = hp.add_run("上海应用技术大学专业硕士学位论文")
    set_run_font(hr, cn_font="宋体", size_pt=9)
    pPr = hp._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="4" w:color="444444"/></w:pBdr>'))

    # Footer with PAGE field
    ftr = sec.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = parse_xml(
        f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>'
        '</w:fldSimple>'
    )
    fp._p.append(fld)


def build_document():
    doc = Document()
    add_header_footer(doc)

    # Chapter Title
    add_heading(doc, "第 2 章 电液伺服系统特性分析与全集成平台总体架构", 1)

    add_body_paragraph(
        doc,
        "电液伺服系统（Electro-Hydraulic Servo System, EHSS）的上位机软件并非孤立的桌面工具，"
        "其架构形态与安全边界从根本上受制于被控液压对象的强非线性动态特性、苛刻的失效防护要求以及复杂的工业现场通信环境。"
        "本章从电液伺服阀控液压缸的物理机理与非线性数学模型出发，系统剖析伺服控制任务对软件平台提出的工程约束，"
        "建立“物理对象约束→核心软件需求”的因果映射模型；在此基础上，提出基于四层解耦架构与静态依赖边界校验的 `LH` 全集成组态平台总体方案，"
        "并给出支撑跨模块协同的共享数据契约模型，为后续第 3 至第 5 章的核心技术展开奠定架构基础。"
    )

    # 2.1
    add_heading(doc, "2.1 电液伺服系统组成、控制机理与软件需求映射", 2)
    add_heading(doc, "2.1.1 阀控液压缸闭环系统结构与非线性动力学特性", 3)

    add_body_paragraph(
        doc,
        "典型的数字电液伺服闭环控制系统由上位机全集成组态平台、工业通信链路、数字信号处理器（Digital Signal Processor, DSP）控制器、"
        "功率放大与力矩马达驱动单元、电液伺服阀、液压执行机构（对称或非对称液压缸）以及位移/压力传感反馈环节构成，"
        "其闭环信号流与能量流结构如图 2.1 所示。作为连接数字控制律与大功率液压执行机构的电液转换核心元件，"
        "电液伺服阀（主流包括喷嘴挡板式与射流管式两类结构 `[1]`）接收控制器输出的微弱电流指令，"
        "经力矩马达与先导级放大驱动主阀芯产生微米级至毫米级精密位移，从而对输入液压缸两腔的高压油液流量与压差进行连续比例调节，"
        "最终实现活塞杆位移、速度或加载力的闭环高精度跟踪。"
    )

    add_figure(doc, "fig_2_1_ehss_closed_loop.png", "图 2.1 数字电液伺服闭环控制系统原理框图")

    add_body_paragraph(
        doc,
        "在高频响与重载工况下（如轨道交通车辆主动悬挂作动器 `[11]`、大型养路机械液压伺服调平机构及高端装备动态加载试验台），"
        "电液伺服阀控液压缸表现出显著的动力学耦合与强非线性特征 `[6,39]`。为量化揭示被控对象对数字控制周期、参数整定精度与安全限幅机制的内在约束，"
        "以四通滑阀控对称液压缸为典型物理对象，建立其非线性连续状态模型。"
    )

    add_body_paragraph(
        doc,
        "首先，电液伺服阀内部力矩马达与液压先导级驱动主阀芯运动的快速响应特性可近似为受控二阶阻尼环节，"
        "其标准化阀芯位移 $x_v$ 对输入控制指令 $u \\in [-1, 1]$ 的动力学方程为："
    )

    # (2-1)
    xv = m_sub(m_r("x", "i"), m_r("v", "i"))
    om = m_sub(m_r("ω", "i"), m_r("v", "i"))
    ze = m_sub(m_r("ζ", "i"), m_r("v", "i"))
    eq21 = (
        m_acc(xv, "̈") + m_r(" + 2", "p") + ze + om + m_acc(xv, "̇")
        + m_r(" + ", "p") + m_sup(om, m_r("2", "p")) + xv
        + m_r(" = ", "p") + m_sup(om, m_r("2", "p")) + m_r("u", "i")
    )
    add_omml_equation(doc, eq21, "(2-1)")
    add_body_paragraph(
        doc,
        "式中：$ω_v$ 为伺服阀固有角频率（rad/s）；$ζ_v$ 为伺服阀阻尼比（无量纲）；$u$ 为经数字控制器限幅后的归一化控制指令（无量纲）。",
        indent=False
    )

    add_body_paragraph(
        doc,
        "受机械加工公差与零位正遮盖（Overlap）影响，伺服阀阀口普遍存在非对称或对称死区非线性，使得微小控制指令下阀口不产生有效节流流量 `[7,8,13]`。"
        "考虑阀芯重叠死区宽度 $δ$ 后的有效阀芯开度 $x_{v,\\mathrm{eff}}$ 满足分段非线性关系："
    )

    # (2-2)
    xveff = m_sub(m_r("x", "i"), m_r("v,eff", "i"))
    f1 = m_frac(xv + m_r(" − δ", "i"), m_r("1 − δ", "p")) + m_r(",   ", "p") + xv + m_r(" > δ", "i")
    f2 = m_r("0,   |", "p") + xv + m_r("| ≤ δ", "i")
    f3 = m_frac(xv + m_r(" + δ", "i"), m_r("1 − δ", "p")) + m_r(",   ", "p") + xv + m_r(" < −δ", "i")
    eq22 = xveff + m_r(" = ", "p") + m_delim(m_eq_row([f1, f2, f3]), "{", "")
    add_omml_equation(doc, eq22, "(2-2)")
    add_body_paragraph(
        doc,
        "式中：$δ ∈ [0, 1)$ 为归一化阀芯死区阈值（无量纲）；当 $|x_v| ≤ δ$ 时形成控制平顶盲区，易引发稳态跟踪误差与低频极限环抖振 `[7,12]`。",
        indent=False
    )

    add_body_paragraph(
        doc,
        "进一步地，忽略油液惯性与管道动态，基于滑阀锐边节流孔口压降规律，流经伺服阀的负载流量 $Q_L$ 与负载压差 $P_L$ 之间存在典型的平方根耦合非线性："
    )

    # (2-3)
    QL = m_sub(m_r("Q", "i"), m_r("L", "i"))
    Kq = m_sub(m_r("K", "i"), m_r("q", "i"))
    Ps = m_sub(m_r("P", "i"), m_r("s", "i"))
    PL = m_sub(m_r("P", "i"), m_r("L", "i"))
    eq23 = QL + m_r(" = ", "p") + Kq + xveff + m_rad(
        m_frac(m_r("max", "p") + m_delim(Ps + m_r(" − sign", "p") + m_delim(xveff) + PL), Ps)
    )
    add_omml_equation(doc, eq23, "(2-3)")
    add_body_paragraph(
        doc,
        "式中：$K_q$ 为供油压力 $P_s$ 下的额定空载流量增益（$\\text{m}^3/\\text{s}$）；$P_s$ 为系统恒压油源供油压力（Pa）；$P_L$ 为液压缸两腔负载压差（Pa）。",
        indent=False
    )

    add_body_paragraph(
        doc,
        "结合液压油有效体积弹性模量造成的腔室可压缩性及活塞力平衡关系，液压缸负载压力动态与活塞位移 $y$ 动力学方程可联立表示为："
    )

    # (2-4)
    be = m_sub(m_r("β", "i"), m_r("e", "i"))
    Vt = m_sub(m_r("V", "i"), m_r("t", "i"))
    Ap = m_sub(m_r("A", "i"), m_r("p", "i"))
    Ct = m_sub(m_r("C", "i"), m_r("t", "i"))
    Bp = m_sub(m_r("B", "i"), m_r("p", "i"))
    FL = m_sub(m_r("F", "i"), m_r("L", "i"))
    r1 = m_acc(PL, "̇") + m_r(" = ", "p") + m_frac(m_r("4", "p") + be, Vt) + m_delim(QL + m_r(" − ", "p") + Ap + m_acc(m_r("y", "i"), "̇") + m_r(" − ", "p") + Ct + PL)
    r2 = m_r("m", "i") + m_acc(m_r("y", "i"), "̈") + m_r(" = ", "p") + Ap + PL + m_r(" − ", "p") + Bp + m_acc(m_r("y", "i"), "̇") + m_r(" − ", "p") + FL + m_delim(m_r("t", "i"))
    eq24 = m_delim(m_eq_row([r1, r2]), "{", "")
    add_omml_equation(doc, eq24, "(2-4)")
    add_body_paragraph(
        doc,
        "式中：$β_e$ 为液压油有效体积弹性模量（Pa）；$V_t$ 为液压缸两腔总容积（$\\text{m}^3$）；$A_p$ 为活塞有效承压面积（$\\text{m}^2$）；"
        "$C_t$ 为系统总泄漏系数（$\\text{m}^3/(\\text{s}\\cdot\\text{Pa})$）；$m$ 为折算至活塞杆的总负载质量（kg）；"
        "$B_p$ 为粘性阻尼系数（$\\text{N}\\cdot\\text{s}/\\text{m}$）；$F_L(t)$ 为作用在执行器上的时变外部负载扰动力（N）。",
        indent=False
    )

    add_body_paragraph(
        doc,
        "由式（2-1）至式（2-4）可见，电液伺服系统不仅包含高频阀芯二阶动态、死区平顶盲区与平方根流量压力耦合，"
        "还伴随油温变化引起的 $β_e$、$C_t$ 参数漂移以及突发外部负载 $F_L(t)$ 冲击。这类复杂物理特性决定了数字控制器必须以确定性短周期（如 10 ms）"
        "执行多闭环控制律与在线死区补偿算法，并高度依赖上位机提供灵活的组态编程与在线参数整定手段。"
    )

    add_heading(doc, "2.1.2 伺服控制典型任务与高安全运行约束", 3)
    add_body_paragraph(
        doc,
        "结合工业现场与轨道交通装备应用实践，电液伺服控制系统的日常工程开发与运行维护面临四类典型技术约束："
    )
    for item in [
        "**（1）多模态复合控制与功能构件化需求：**单一标准 PID 控制难以兼顾大范围阶跃快速性与小信号高稳态精度，工程现场常需组合使用死区逆补偿 `[7,12]`、自适应复合控制 `[3,6]`、巴特沃斯数字滤波、双位/继电自整定（TSO）以及多任务周期调度 `[29]`。传统基于底层 C 语言硬编码的开发方式耦合度高、复用困难，亟需具备领域抽象能力的构件化脚本语言支撑灵活重构。",
        "**（2）高安全边界与单点失效防护需求：**液压系统具有极高能量密度，一旦控制器出现除零异常、有符号整数溢出截断、非法类型写入或未完成验证的残缺控制逻辑被误下载运行，极易诱发伺服阀剧烈冲击、油压过载甚至机械结构损毁 `[5,10]`。因此，组态平台必须在编译前端拦截不安全语义与越界常量，并在目标固件契约尚未确认时执行严格的“失效关闭（Fail-Closed）”拒绝策略，严禁生成伪指令。",
        "**（3）异构总线与脆弱现场链路下的状态一致性约束：**现场控制器常经由半双工 RS-485/Modbus RTU 串口或车载 CAN/CANopen、以太网链路与上位机交互 `[15,43,45]`，同时部分工业现场需通过数据访问服务（OPC DA）与第三方监控系统对接 `[44]`。在电磁干扰或链路抖动场景下，传统上位机常将“通信层写指令应答（ACK）”直接等同于“控制器参数生效”，一旦发生设备侧静默限幅或部分点位拒收，便会造成界面显示与物理阀门实际增益不一致的严重安全隐患。",
        "**（4）高频动态观测与海量历史溯源约束：**伺服阀阶跃响应与抗扰动调试通常需在毫秒级采样速率下连续观测多通道位移、压力与控制输出曲线，并同步落盘以供事后故障分析。若采用传统的界面主线程同步读写数据库模式，极易触发磁盘 I/O 阻塞与事件循环卡顿，导致监控画面掉帧或调参操作假死。"
    ]:
        add_body_paragraph(doc, item)

    add_heading(doc, "2.1.3 物理控制约束向软件平台需求的映射模型", 3)
    add_body_paragraph(
        doc,
        "针对上述物理对象机理与工程约束，本文确立了从电液伺服系统特征向 `LH` 全集成平台软件核心技术方案的精确映射关系，如表 2.1 所示。该映射表构成全书第 3 章至第 5 章技术架构设计的顶层依据。"
    )

    add_three_line_table(
        doc,
        "表 2.1 电液伺服系统控制约束向全集成平台核心软件需求映射表",
        ["电液伺服系统物理与控制约束", "对上位机软件平台提出的工程需求", "本文 LH 平台对应的核心技术方案（章节落点）"],
        [
            ["复合闭环控制律（PID/TSO/滤波/逻辑联锁）与多工况快速重构", "具备领域特定语言（DSL）与可复用伺服功能块构件库，避免底层硬编码", "第 3 章（3.1～3.2 节）：基于 ANTLR4 构建 LH-DSL 前端，封装 20 类伺服控制功能块定义"],
            ["高能量密度液压冲击风险与单点失效防护要求", "编译期静态拦截除零、溢出、类型混用及缺契约模块；拒绝残留无效产物；限制超大工程输入引发资源耗尽", "第 3 章（3.2～3.4 节）：三层能力契约模型、补码/溢出静态校验、原子落盘清理与 2 MiB/8 MiB 输入预算防护"],
            ["现场总线抖动、离线仿真联调及参数静默拒收风险", "剥离上位机逻辑与物理通道耦合；区分“传输写确认”与“真实回读生效”；下载支持可配置容错与即时取消", "第 4 章（4.1～4.4 节）：IDeviceBackend 统一抽象（真机/虚拟后端切换）、五阶段 DownloadProfile 状态机、写确认/回读分离及整批参数预校验"],
            ["高频多通道动态曲线观测、历史回放与工程易用性", "高频采样与持久化不阻塞 GUI 主线程事件循环；兼容标准 OPC DA；支持大文本安全预览与错误定位跳转", "第 5 章（5.1～5.3 节）：无界面采样核心 + 单调序号环形缓冲限频渲染、SQLite WAL 异步落库、套间隔离 AsyncOpcServer 及 IDE 诊断导航"]
        ],
        [4.8, 5.2, 6.0]
    )

    # 2.2
    add_heading(doc, "2.2 平台四层解耦架构与静态依赖边界约束", 2)
    add_heading(doc, "2.2.1 四层模块化总体架构", 3)
    add_body_paragraph(
        doc,
        "针对传统工业组态工具（如前代桌面系统 `LM V2.01`）普遍存在的界面层、通信驱动层与持久化存储层深度耦合、难以开展自动化回归测试及跨平台扩展的弊端 `[14,20,23,27]`，"
        "本文基于模块化与关注点分离原则 `[26,30]`，采用 C++17 与 Qt 5.15.2 技术栈并协同 Python 编译服务，设计了 `LH` 平台的四层解耦软件架构。"
        "平台自底向上划分为统一通信与驱动层、核心服务与运行时中间件层、组态逻辑与契约编译层以及人机交互与可视化层，"
        "并由跨层共享契约基础模块 `common` 提供无环基础数据结构支撑，整体架构如图 2.2 所示。"
    )

    add_figure(doc, "fig_2_2_four_layer_architecture.png", "图 2.2 全集成组态平台四层解耦架构与合法依赖关系图")

    add_body_paragraph(doc, "各层级核心职责界定如下：")
    for item in [
        "**（1）统一通信与驱动层（`communication`）：**对上层屏蔽串口、以太网与总线协议差异。核心抽象 `IDeviceBackend` 向上提供统一的异步读写、产物下载与状态快照接口，由物理控制器后端（`ControllerDeviceBackend`）与软件在环虚拟后端（`VirtualDeviceBackend`）共同实现；底层集成基于状态机的 Modbus RTU 主栈（并预留以太网、CANopen 与 J1939 扩展接口）、配置驱动的下载描述引擎（`DownloadProfile`）、双断点调试协议（`ControllerDebugProtocol`）及线程套间隔离的异步 OPC DA 服务（`AsyncOpcServer`）。",
        "**（2）运行时与核心服务中间件层（`runtime` / `core` / `diagnostics` / `monitor_core`）：**承担状态机协调、数据持久化与无界面采样核心任务。其中 `runtime` 管理运行会话生命周期（`RuntimeSessionService`）与参数整批预校验/异步回读确认（`ParameterController`）；`core` 通过独立线程运行的 `AsyncDatabaseWorker` 管理 SQLite WAL 模式异步批量写入与历史分块清理；`monitor_core` 封装无界面的通道采集器（`BackendSampler`）与单调序号环形增量缓冲（`ChannelDeltaBuffer`）。",
        "**（3）组态逻辑与契约编译层（`compiler` + `lh_compiler`）：**由 C++ 编译调度模块与独立 Python `lh_compiler` 运行时构成。C++ 端负责工程编译输入预算核查（`InputBudget`）、路径安全校验与可取消的异步进程调度；Python 编译器基于 ANTLR4 文法 `LH.g4` 完成词法/语法分析、抽象语法树构建、三层能力契约检验及 `.code/.list/.typ` 产物原子发布。",
        "**（4）人机交互与可视化层（`designer` / `monitor_ui`）：**基于 Qt Widgets `QMainWindow`、`QDockWidget` 与 `QMdiArea` 构建集成开发环境（IDE）工作台，提供 DSL 语法高亮/补全/拖拽片段、超过 256 KiB 大文件只读安全预览、结构化问题面板跳转、多通道实时曲线视图（`MonitorChartView`）及高 DPI 主题密度适配。"
    ]:
        add_body_paragraph(doc, item)

    add_heading(doc, "2.2.2 静态依赖边界校验与无界面核心解耦机制", 3)
    add_body_paragraph(
        doc,
        "在中大型工业桌面软件演进过程中，最常见的架构腐化现象是底层服务（如通信轮询、数据库查询或编译器准备逻辑）反向引入界面控件头文件（如 `QWidget`、`QMessageBox`），"
        "形成网状循环依赖。这不仅会导致核心逻辑无法脱离桌面环境开展单元测试，还极易引发跨线程操作 GUI 对象导致的程序崩溃。"
    )
    add_body_paragraph(
        doc,
        "为此，本文在 `LH` 平台构建过程中确立了严格的静态架构依赖约束，并通过自动化静态扫描工具（`tests/check_module_boundaries.py`）纳入持续集成回归体系强制门禁。"
        "该机制对源码中所有 `#include` 指令与 CMake `target_include_directories` 导出规则实施自动审计，核心约束包括："
        "（1）有向无环（DAG）分层约束，严格限定各子系统允许依赖的模块集合，禁止反向引用或跨层越界依赖，同时禁止任何模块向外暴露私有源码目录；"
        "（2）无界面核心（Headless Core）隔离约束，严禁 `common`、`core`、`diagnostics`、`compiler`、`communication`、`runtime` 以及监控核心 `monitor_core`（含采样端口 `BackendSampler`）引入任何 `QtWidgets`、`QtGui`、`QtCharts`、`QtSvg` 及 `QColor` 等图形界面依赖，从而确保全部非 UI 核心模块均可独立编译与自动化测试。经静态扫描验证的平台核心模块依赖权限矩阵如表 2.2 所示。"
    )

    add_three_line_table(
        doc,
        "表 2.2 平台核心模块静态依赖权限矩阵",
        ["模块名称", "架构层级", "允许依赖的内部模块集合", "Qt GUI 依赖", "核心职责与隔离边界说明"],
        [
            ["common", "跨层基础", "common", "禁止", "共享配置类型、运行点表、输入预算与安全工具"],
            ["core", "中间件层", "common, core", "禁止", "异步 SQLite WAL 持久化、历史查询与安全日志"],
            ["diagnostics", "中间件层", "common, core, diagnostics", "禁止", "诊断快照采集与结构化健康状态汇出"],
            ["communication", "通信驱动层", "common, communication", "禁止", "统一设备后端接口、Modbus/OPC/下载/调试协议栈"],
            ["compiler", "编译服务层", "common, compiler, communication", "禁止", "异步编译输入准备、预算检查与进程接口调度"],
            ["runtime", "运行时层", "common, runtime, core, compiler, communication", "禁止", "参数批量校验、异步回读确认与运行会话状态机"],
            ["monitor_core", "中间件层", "common, core, communication, monitor_core", "禁止", "无界面采样器、环形增量缓冲与持久化健康监控"],
            ["designer / monitor_ui", "表现层", "上述全部无界面核心模块", "允许", "IDE 主窗口、DSL 编辑器、调参面板与实时图表视图"]
        ],
        [3.1, 2.1, 4.3, 1.8, 4.7]
    )

    # 2.3
    add_heading(doc, "2.3 平台核心工作流与共享数据契约建模", 2)
    add_heading(doc, "2.3.1 工程全生命周期闭环工作流", 3)
    add_body_paragraph(
        doc,
        "围绕电液伺服阀控制工程的实际开发与现场调试流程，`LH` 平台构建了“配置校验→组态编辑→契约编译→下载确认→调试调参→实时监控与溯源”六阶段闭环工作流，如图 2.3 所示。"
    )

    add_figure(doc, "fig_2_3_project_workflow.png", "图 2.3 组态工程全生命周期核心业务工作流图")

    add_body_paragraph(
        doc,
        "在工程生命周期流转中，平台显式贯彻“软件本地检查”与“物理目标验证”相分离的安全准则：编译阶段若存在未绑定下载配置或仅完成常量赋值检查的产物，"
        "系统自动标注 `compileOnly` 保护标记，界面明确区分“编译通过”与“可下发运行”；下载阶段须经用户二次确认且仅完成字节码传输，不自动触发设备运行，从而将现场误动作风险降至最低。"
    )

    add_heading(doc, "2.3.2 跨模块共享配置与四级前置校验模型", 3)
    add_body_paragraph(
        doc,
        "为消除组态编辑器、编译器、通信后端与监控模块间的数据格式歧义，平台在 `common/ConfigTypes.h` 中定义了统一的工程配置契约，核心包含三类实体："
        "（1）`DslMappingEntry` 维护 DSL 功能块组件标识（`snippetId`）与监控通道名（`channelName`）、物理信号路径（`signalPath`）、物理单位、采样周期及源码行号之间的双向映射，支撑“监控通道↔DSL 源码行”的双向定位；"
        "（2）`VariableDefinition` 与 `ParameterDefinition` 显式区分只读变量与在线可调参数，绑定数据类型、默认值、当前值、物理上下限及编辑权限；"
        "（3）`ProjectRuntimeConfig` 聚合工程标识、主脚本路径、通信链路参数、OPC 服务配置及采样提供者清单。"
    )
    add_body_paragraph(
        doc,
        "在工程加载与编译运行前，`ProjectConfigValidation` 模块对 `ProjectRuntimeConfig` 执行四级前置结构化校验："
        "（1）结构完整性校验（`validateProjectConfigShape`），核验工程 JSON 骨架字段类型、必填主键与标识合法性；"
        "（2）参数边界合法性校验（`validateParameterRanges`），拦截上下限反向（`min > max`）、非法数值或越出声明类型范围的参数定义；"
        "（3）OPC 服务配置校验（`validateOpcServerConfiguration`），核查服务器标识、刷新周期与标签映射一致性；"
        "（4）通信传输配置校验（`validateTransportConfiguration`），校验串口波特率、从站地址边界及超时参数合法性。"
    )

    add_heading(doc, "2.3.3 面向并发共享的 RuntimePointTable 运行点契约设计", 3)
    add_body_paragraph(
        doc,
        "在实时监控、在线调参、OPC DA 服务与底层通信轮询并发运行的多线程环境中，运行点位表是全平台最高频访问的共享状态中心。"
        "若直接采用带 Qt 信号槽的重量级对象或全局单一粗锁，极易在高频采样与界面刷新间引发锁竞争。为此，本文设计了轻量级、无信号槽依赖的 `RuntimePointTable` 共享运行点契约模型（位于 `src/common/RuntimePointTable.h`），其关键架构特性如下："
    )
    add_body_paragraph(
        doc,
        "**（1）五类运行点与三级权限模型：**通过枚举 `RuntimePointKind` 将系统内所有交互点位划分为 `Variable`（DSL 变量）、`Parameter`（可调参数）、`Status`（设备状态量）、`Alarm`（告警量）与 `Resource`（硬件资源）五类；通过 `RuntimePointAccess` 严格约束 `ReadOnly`、`WriteOnly` 与 `ReadWrite` 三级访问权限，防止调参模块误写只读传感器通道。"
    )
    add_body_paragraph(
        doc,
        "**（2）读写锁与数值锁双层分离：**将低频变更的点位元数据定义索引（`m_defs`、`m_nameIndex`、`m_kindIndex`）交由读写锁 `QReadWriteLock` 保护，允许监控、OPC 与界面线程并发无阻塞读取点位定义；将高频刷新的实时点位值与质量戳（`m_values`）独立交由细粒度互斥锁 `QMutex` 保护，并配合确定性字典序冲突回退策略维护名称映射一致性，从而在多线程高频读写下兼顾了 O(1) 索引检索效率与线程安全。"
    )

    # 2.4
    add_heading(doc, "2.4 本章小结", 2)
    add_body_paragraph(
        doc,
        "本章从电液伺服阀控液压缸的物理特性出发，建立了包含伺服阀二阶动态、阀芯重叠死区、节流口平方根非线性及腔室压力连续性的数学模型，"
        "进而提炼出多模态控制、单点失效防护、异构总线一致性与高频低阻塞观测四项核心工程约束，并完成了向软件平台核心需求的精确映射。"
        "在此基础上，设计了由通信驱动、运行时中间件、契约编译与 HMI 交互构成的四层解耦架构，通过静态依赖边界门禁与无界面核心隔离防止架构腐化，"
        "并给出了 `ConfigTypes` 四级校验与双锁分离的 `RuntimePointTable` 共享契约模型。下一章将围绕该架构中的组态逻辑与编译层，深入阐述面向伺服阀 DSP 的构件化 DSL 与契约式编译关键技术。"
    )

    doc.save(str(OUT_DOCX))
    print("Saved:", OUT_DOCX)


if __name__ == "__main__":
    build_document()
