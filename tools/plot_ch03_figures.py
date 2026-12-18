# -*- coding: utf-8 -*-
"""Generate 4 publication-grade 300 DPI Chinese academic diagrams for Chapter 3."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def draw_box(ax, x, y, w, h, title, subtitle="", fc="#EBF3FA", ec="#2B5B84", lw=1.3,
             title_size=10.5, sub_size=8.8, title_color="#111111", sub_color="#333333",
             linestyle="-", radius=0.015):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=linestyle, zorder=3
    )
    ax.add_patch(box)
    cx = x + w / 2.0
    if subtitle:
        ax.text(cx, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, y + h * 0.28, subtitle, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4)
    else:
        ax.text(cx, y + h / 2.0, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, text="", tx=None, ty=None, color="#333333",
               lw=1.3, ls="-", rad=0.0, text_size=8.9, ha="center", va="bottom"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.26,head_length=0.42",
                        color=color, lw=lw, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}"),
        zorder=5
    )
    if text:
        mx = (x1 + x2) / 2.0 if tx is None else tx
        my = (y1 + y2) / 2.0 if ty is None else ty
        ax.text(mx, my, text, ha=ha, va=va, fontsize=text_size, color=color,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
                zorder=6)


def make_fig_3_1():
    """图 3.1 LH-DSL 契约式编译流水线总体架构图"""
    fig, ax = plt.subplots(figsize=(10.49, 4.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    y_top = 0.56
    h_box = 0.25
    draw_box(ax, 0.015, y_top, 0.135, h_box, "多文件 .lh 工程", "单单元语法预检\nvalidate_unit_syntax",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.5)
    draw_box(ax, 0.18, y_top, 0.155, h_box, "C++ 输入预算防护", "InputBudget::Session\n2 MiB/8 MiB/TOCTOU",
             fc="#FFF5DF", ec="#B26A00", title_size=10.1, sub_size=8.5)
    draw_box(ax, 0.365, y_top, 0.155, h_box, "ANTLR4 语法前端", "LHLexer / LHParser\nALL(*) 预测分析",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.1, sub_size=8.5)
    draw_box(ax, 0.55, y_top, 0.18, h_box, "AST 与三层契约校验", "ASTBuilder / 20类构件库\n位宽/补码/溢出静态校验",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.1, sub_size=8.5)
    draw_box(ax, 0.76, y_top, 0.22, h_box, "字节码发射与原子发布", "CodeGenerator / CodeEmitter\nfsync+replace(.code/.list/.typ)",
             fc="#EFEAF9", ec="#5E35B1", title_size=10.1, sub_size=8.5)

    ym = y_top + h_box / 2.0
    draw_arrow(ax, 0.158, ym, 0.172, ym)
    draw_arrow(ax, 0.343, ym, 0.357, ym)
    draw_arrow(ax, 0.528, ym, 0.542, ym)
    draw_arrow(ax, 0.738, ym, 0.752, ym)

    # Bottom row: Failure & Rollback + compileOnly isolation
    draw_box(ax, 0.30, 0.12, 0.32, 0.20, "Fail-Closed 拦截与产物回滚",
             "收集行列精准诊断 -> _cleanup_output_on_failure()\n确定性清除旧 .code/.list/.typ，保留 .rep 报告",
             fc="#FCEAEA", ec="#C0392B", title_size=10.1, sub_size=8.5)
    draw_box(ax, 0.72, 0.12, 0.26, 0.20, "未认证执行隔离标识",
             "写入 UNCONFIRMED_EXECUTION_MARKER\n标记 compileOnly，阻断下游盲目下载",
             fc="#F4F6F9", ec="#546E7A", title_size=10.1, sub_size=8.5)

    draw_arrow(ax, 0.257, 0.55, 0.36, 0.33, "超限/取消", tx=0.25, ty=0.43, color="#C0392B", ls="--", text_size=8.7)
    draw_arrow(ax, 0.442, 0.55, 0.442, 0.33, "语法错误", tx=0.442, ty=0.43, color="#C0392B", ls="--", text_size=8.7)
    draw_arrow(ax, 0.64, 0.55, 0.56, 0.33, "契约/语义拒收", tx=0.66, ty=0.43, color="#C0392B", ls="--", text_size=8.7)
    draw_arrow(ax, 0.87, 0.55, 0.87, 0.33, "常量赋值等未认证项", tx=0.87, ty=0.43, color="#546E7A", ls="--", text_size=8.7)

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_3_1_dsl_pipeline.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def make_fig_3_2():
    """图 3.2 三层能力契约状态判定与 Fail-Closed 拦截逻辑图"""
    fig, ax = plt.subplots(figsize=(9.89, 5.2), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def draw_diamond(cx, cy, w, h, text):
        pts = [[cx, cy + h / 2], [cx + w / 2, cy], [cx, cy - h / 2], [cx - w / 2, cy]]
        ax.add_patch(Polygon(pts, closed=True, facecolor="#FFF8E1", edgecolor="#B26A00", lw=1.3, zorder=3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=9.6, fontweight="bold", zorder=4)

    draw_box(ax, 0.03, 0.72, 0.18, 0.16, "功能块注册表加载", "140 项伺服控制构件\n(20 个工程分类)",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.6)

    draw_diamond(0.35, 0.80, 0.18, 0.22, "Tier 1: 契约完整性\nstatus == supported\n且 definition_errors 为空?")
    draw_diamond(0.63, 0.80, 0.18, 0.22, "Tier 2: 构造参数编译\ncompilerHandles\n类型/方向/布局合法?")
    draw_diamond(0.88, 0.80, 0.19, 0.22, "Tier 3: 固件认证\ntargetExecutionVerified\n== true?")

    draw_arrow(ax, 0.218, 0.80, 0.255, 0.80)
    draw_arrow(ax, 0.445, 0.80, 0.535, 0.80, "通过 (13项)", ty=0.82, text_size=8.9)
    draw_arrow(ax, 0.725, 0.80, 0.780, 0.80, "通过 (13项)", ty=0.82, text_size=8.9)

    # Rejection / bottom boxes
    draw_box(ax, 0.22, 0.28, 0.26, 0.22, "Fail-Closed 显式拒绝 (127项)",
             "• 125 项 incomplete（空参数/缺固件契约）\n• 2 项越界拦截：DrvT2PeriodIn / DrvTimeIn\n  (Mask=65535 超出 INT 范围 [-32768, 32767])",
             fc="#FCEAEA", ec="#C0392B", title_size=9.9, sub_size=8.4)
    draw_box(ax, 0.52, 0.28, 0.22, 0.22, "编译期语义拒收",
             "拒绝未声明引用、输出绑定写回\n及非立即数参数；清理旧产物",
             fc="#FCEAEA", ec="#C0392B", title_size=9.9, sub_size=8.4)
    draw_box(ax, 0.77, 0.44, 0.21, 0.16, "本地构造可编译 (13项)\n目标执行待认证 (0项)",
             "允许生成本地 .code/.list/.typ\n保留未认证固件边界提示",
             fc="#FFF5DF", ec="#B26A00", title_size=9.7, sub_size=8.4)
    draw_box(ax, 0.77, 0.14, 0.21, 0.16, "全链路可下发运行",
             "需目标控制器指令表冻结\n并完成实机回归后方可解锁",
             fc="#E9F5EC", ec="#2E7D32", title_size=9.7, sub_size=8.4)

    draw_arrow(ax, 0.35, 0.685, 0.35, 0.51, "否", tx=0.365, ty=0.60, ha="left", color="#C0392B", text_size=9.1)
    draw_arrow(ax, 0.63, 0.685, 0.63, 0.51, "否", tx=0.645, ty=0.60, ha="left", color="#C0392B", text_size=9.1)
    draw_arrow(ax, 0.88, 0.685, 0.88, 0.61, "否 (当前)", tx=0.895, ty=0.645, ha="left", color="#B26A00", text_size=8.9)
    draw_arrow(ax, 0.88, 0.43, 0.88, 0.31, "未来固件\n认证通过", tx=0.895, ty=0.37, ha="left", color="#2E7D32", ls="--", text_size=8.6)

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_3_2_capability_contract.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def make_fig_3_3():
    """图 3.3 运行时字段内存布局与越界/重叠静态校验示意图"""
    fig, ax = plt.subplots(figsize=(9.89, 4.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Row 1: Valid layout [0..memory_size=8]
    ax.text(0.03, 0.82, "(a) 合法显式布局 (memory_size = 8 单元，validate_runtime_layout 通过)",
            fontsize=10.8, fontweight="bold", color="#1E5E24")
    # 8 cells from x=0.05 to 0.85 (each cell 0.10)
    cell_w = 0.095
    x0 = 0.06
    for i in range(8):
        ax.add_patch(FancyBboxPatch((x0 + i * cell_w, 0.62), cell_w - 0.004, 0.12,
                                    boxstyle="square,pad=0", fc="#F5F7FA", ec="#999999", lw=0.8))
        ax.text(x0 + i * cell_w + cell_w / 2, 0.585, f"{i}", ha="center", va="center", fontsize=9.3, color="#555555")

    draw_box(ax, x0 + 0.004, 0.625, cell_w * 2 - 0.012, 0.11, "Setpoint (REAL)", "offset=0, size=2, IN",
             fc="#D8ECD9", ec="#2E7D32", title_size=9.5, sub_size=8.3, radius=0.008)
    draw_box(ax, x0 + 2 * cell_w + 0.004, 0.625, cell_w * 2 - 0.012, 0.11, "Feedback (REAL)", "offset=2, size=2, IN",
             fc="#D8ECD9", ec="#2E7D32", title_size=9.5, sub_size=8.3, radius=0.008)
    draw_box(ax, x0 + 4 * cell_w + 0.004, 0.625, cell_w * 2 - 0.012, 0.11, "Output (REAL)", "offset=4, size=2, OUT",
             fc="#E3EFFA", ec="#1F5A8A", title_size=9.5, sub_size=8.3, radius=0.008)
    draw_box(ax, x0 + 6 * cell_w + 0.004, 0.625, cell_w * 1 - 0.012, 0.11, "Enable", "6, 1",
             fc="#FFF3D6", ec="#B26A00", title_size=9.1, sub_size=8.1, radius=0.008)

    # Row 2: Overlap & Out-of-bounds intercepted
    ax.text(0.03, 0.42, "(b) 非法布局静态拦截 (区间重叠与容量越界均在加载阶段抛出 ValueError)",
            fontsize=10.8, fontweight="bold", color="#A61C1C")
    for i in range(8):
        ax.add_patch(FancyBboxPatch((x0 + i * cell_w, 0.18), cell_w - 0.004, 0.15,
                                    boxstyle="square,pad=0", fc="#F5F7FA", ec="#999999", lw=0.8))
        ax.text(x0 + i * cell_w + cell_w / 2, 0.145, f"{i}", ha="center", va="center", fontsize=9.3, color="#555555")
    # Out-of-bounds cell 8
    ax.add_patch(FancyBboxPatch((x0 + 8 * cell_w, 0.18), cell_w - 0.004, 0.15,
                                boxstyle="square,pad=0", fc="#FFF0F0", ec="#C0392B", lw=1.0, ls="--"))
    ax.text(x0 + 8 * cell_w + cell_w / 2, 0.145, "8 (越界)", ha="center", va="center", fontsize=9.1, color="#C0392B")

    draw_box(ax, x0 + 0.004, 0.255, cell_w * 2 - 0.012, 0.07, "FieldA (offset=0, size=2)", "",
             fc="#D8ECD9", ec="#2E7D32", title_size=9.1, radius=0.006)
    draw_box(ax, x0 + 1 * cell_w + 0.004, 0.185, cell_w * 2 - 0.012, 0.07, "FieldB (offset=1, size=2) 重叠!", "",
             fc="#FADBD8", ec="#C0392B", title_size=8.9, title_color="#922B21", radius=0.006)
    draw_box(ax, x0 + 7 * cell_w + 0.004, 0.205, cell_w * 2 - 0.012, 0.10, "FieldC (7+2 > 8)", "越界拦截!",
             fc="#FADBD8", ec="#C0392B", title_size=9.1, sub_size=8.3, title_color="#922B21", sub_color="#922B21", radius=0.006)

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_3_3_runtime_field_layout.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def make_fig_3_4():
    """图 3.4 编译输入资源预算防护与失败原子回滚时序图"""
    fig, ax = plt.subplots(figsize=(9.89, 5.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    actors = [
        (0.11, "IDE / BuildController", "#E8F1FA", "#1F5A8A"),
        (0.37, "InputBudget::Session", "#FFF5DF", "#B26A00"),
        (0.64, "Python LHCompiler", "#E9F5EC", "#2E7D32"),
        (0.89, "文件系统 / 产物目录", "#EFEAF9", "#5E35B1"),
    ]
    for ax_x, name, fc, ec in actors:
        draw_box(ax, ax_x - 0.095, 0.86, 0.19, 0.09, name, "", fc=fc, ec=ec, title_size=10.1)
        ax.plot([ax_x, ax_x], [0.06, 0.855], color="#888888", lw=1.1, ls="--", zorder=1)

    # Sequence messages top-to-bottom
    draw_arrow(ax, 0.11, 0.79, 0.37, 0.79, "1. preflight(paths) 预检文件数≤256 / 单文件≤2MiB / 总计≤8MiB",
               tx=0.24, ty=0.805, text_size=8.8)
    draw_arrow(ax, 0.37, 0.70, 0.89, 0.70, "2. 校验非符号链接/重解析点 + 打开前后 canonicalFilePath 防TOCTOU",
               tx=0.63, ty=0.715, text_size=8.8)
    draw_arrow(ax, 0.89, 0.62, 0.37, 0.62, "3. readBounded() 按 64 KiB 分块读取并轮询取消标志与 120s 总限",
               tx=0.63, ty=0.635, color="#1F5A8A", text_size=8.8)
    draw_arrow(ax, 0.37, 0.52, 0.64, 0.52, "4. chargeMapping()≤128MiB 通过，启动异步编译",
               tx=0.505, ty=0.535, text_size=8.8)

    # Success branch
    ax.add_patch(FancyBboxPatch((0.55, 0.32), 0.41, 0.14, boxstyle="round,pad=0.008,rounding_size=0.01",
                                fc="#F4FBF5", ec="#2E7D32", lw=1.0, ls="-", zorder=2))
    ax.text(0.565, 0.435, "[分支A: 编译成功]", fontsize=9.1, fontweight="bold", color="#1E5E24")
    draw_arrow(ax, 0.64, 0.37, 0.89, 0.37, "5a. atomic_write(mkstemp -> fsync -> os.replace)",
               tx=0.765, ty=0.385, color="#2E7D32", text_size=8.6)

    # Failure / cancel branch
    ax.add_patch(FancyBboxPatch((0.55, 0.11), 0.41, 0.17, boxstyle="round,pad=0.008,rounding_size=0.01",
                                fc="#FFF5F5", ec="#C0392B", lw=1.0, ls="--", zorder=2))
    ax.text(0.565, 0.255, "[分支B: 失败 / 取消]", fontsize=9.1, fontweight="bold", color="#A61C1C")
    draw_arrow(ax, 0.64, 0.18, 0.89, 0.18, "5b. _cleanup_output_on_failure() 清理旧.code/.list/.typ\n     (same_file保护源文件，保留.rep诊断报告)",
               tx=0.765, ty=0.20, color="#C0392B", text_size=8.4)

    draw_arrow(ax, 0.64, 0.08, 0.11, 0.08, "6. 返回结构化编译结果与诊断定位（保留编辑器内容不丢失）",
               tx=0.375, ty=0.095, color="#333333", text_size=8.8)

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_3_4_input_budget_rollback.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig_3_1()
    make_fig_3_2()
    make_fig_3_3()
    make_fig_3_4()
    print("Generated Chapter 3 figures in", FIG_DIR)
