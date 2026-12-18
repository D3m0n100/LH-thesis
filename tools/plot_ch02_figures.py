# -*- coding: utf-8 -*-
"""Generate 3 publication-grade 300 DPI Chinese academic diagrams for Chapter 2."""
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
             title_size=10.8, sub_size=9.1, title_color="#111111", sub_color="#333333",
             linestyle="-", radius=0.015):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=linestyle, zorder=3
    )
    ax.add_patch(box)
    cx = x + w / 2.0
    if subtitle:
        ax.text(cx, y + h * 0.64, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, y + h * 0.28, subtitle, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4)
    else:
        ax.text(cx, y + h / 2.0, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, text="", tx=None, ty=None, color="#333333",
               lw=1.3, ls="-", rad=0.0, text_size=9.1, ha="center", va="bottom"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.45",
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


def make_fig_2_1():
    """图 2.1 数字电液伺服闭环控制系统原理框图"""
    fig, ax = plt.subplots(figsize=(10.32, 4.6), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top-level supervisory & control forward path
    y_top = 0.56
    h_box = 0.24
    draw_box(ax, 0.02, y_top, 0.145, h_box, "上位机全集成平台 LH", "DSL组态 / 下载 / 调参监控",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.20, y_top, 0.12, h_box, "工业通信链路", "Modbus RTU / CAN / 网口",
             fc="#F4F6F9", ec="#555555", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.355, y_top, 0.135, h_box, "DSP 数字控制器", "周期调度 / PID与死区补偿",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.525, y_top, 0.115, h_box, "功率放大器", "力矩马达驱动级",
             fc="#FFF7E6", ec="#B26A00", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.675, y_top, 0.135, h_box, "电液伺服阀", "喷嘴挡板 / 射流管先导级",
             fc="#FFF0E6", ec="#C04000", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.845, y_top, 0.135, h_box, "液压动力源与液压缸", "执行位移 y / 驱动负载",
             fc="#FCEAEA", ec="#A61C1C", title_size=10.3, sub_size=8.7)

    # Forward arrows
    ym = y_top + h_box / 2.0
    draw_arrow(ax, 0.173, ym + 0.03, 0.192, ym + 0.03, "下发", ty=ym + 0.055, text_size=8.8)
    draw_arrow(ax, 0.192, ym - 0.03, 0.173, ym - 0.03, "回读", ty=ym - 0.075, va="top", text_size=8.8, color="#1F5A8A")
    draw_arrow(ax, 0.328, ym + 0.03, 0.347, ym + 0.03)
    draw_arrow(ax, 0.347, ym - 0.03, 0.328, ym - 0.03, color="#1F5A8A")
    draw_arrow(ax, 0.498, ym, 0.517, ym, "u(k)", ty=ym + 0.025, text_size=9.1)
    draw_arrow(ax, 0.648, ym, 0.667, ym, "i", ty=ym + 0.025, text_size=9.1)
    draw_arrow(ax, 0.818, ym, 0.837, ym, "Q_L, P_L", ty=ym + 0.025, text_size=8.8)

    # Disturbance arrow
    draw_arrow(ax, 0.912, 0.93, 0.912, 0.815, "外部负载扰动 F_L(t)", tx=0.895, ty=0.90, ha="right", color="#A61C1C", text_size=9.3)

    # Feedback path
    draw_box(ax, 0.55, 0.13, 0.24, 0.18, "高精度位移 / 压力传感器", "实时测量活塞位移 y 与负载压差 P_L",
             fc="#F0F7F4", ec="#2E7D32", title_size=10.3, sub_size=8.7)

    # Lines from cylinder to sensor and sensor to DSP
    ax.plot([0.912, 0.912, 0.798], [0.552, 0.22, 0.22], color="#2E7D32", lw=1.4, zorder=2)
    ax.annotate("", xy=(0.798, 0.22), xytext=(0.82, 0.22),
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color="#2E7D32", lw=1.4))
    ax.text(0.86, 0.33, "物理量传感\ny, P_L", ha="center", va="center", fontsize=9.1, color="#2E7D32",
            bbox=dict(fc="white", ec="none", pad=0.1))

    ax.plot([0.542, 0.422, 0.422], [0.22, 0.22, 0.548], color="#2E7D32", lw=1.4, zorder=2)
    ax.annotate("", xy=(0.422, 0.548), xytext=(0.422, 0.51),
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color="#2E7D32", lw=1.4))
    ax.text(0.422, 0.36, "A/D 采样反馈", ha="center", va="center", fontsize=9.1, color="#2E7D32",
            bbox=dict(fc="white", ec="none", pad=0.1))

    # Dashed supervisory monitoring feedback from bus to LH
    ax.plot([0.26, 0.26, 0.092, 0.092], [0.552, 0.36, 0.36, 0.548], color="#1F5A8A", lw=1.2, ls="--", zorder=2)
    ax.annotate("", xy=(0.092, 0.548), xytext=(0.092, 0.50),
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color="#1F5A8A", lw=1.2))
    ax.text(0.176, 0.36, "实时点位回读与状态上报", ha="center", va="center", fontsize=9.1, color="#1F5A8A",
            bbox=dict(fc="white", ec="none", pad=0.1))

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_2_1_ehss_closed_loop.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def make_fig_2_2():
    """图 2.2 全集成组态平台四层解耦架构与合法依赖关系图"""
    fig, ax = plt.subplots(figsize=(9.89, 6.2), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Layer 4: HMI / IDE
    ax.add_patch(FancyBboxPatch((0.02, 0.77), 0.74, 0.19, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc="#F7FAFE", ec="#2B5B84", lw=1.2, zorder=1))
    ax.text(0.035, 0.935, "第 4 层：人机交互与可视化层 (HMI / IDE)", fontsize=10.8, fontweight="bold", color="#1F4E78", va="center")
    draw_box(ax, 0.04, 0.79, 0.38, 0.11, "IDE 工作台模块 (designer)", "DSL 编辑器 / 拖拽组态 / 诊断导航 / 调参面板",
             fc="#E6F0FA", ec="#2B5B84", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.45, 0.79, 0.29, 0.11, "监控视图模块 (monitor_ui)", "多通道曲线渲染 / SVG 与图像导出",
             fc="#E6F0FA", ec="#2B5B84", title_size=10.3, sub_size=8.7)

    # Headless Core Boundary Line
    ax.plot([0.01, 0.78], [0.735, 0.735], color="#C0392B", lw=1.6, ls="--", zorder=6)
    ax.text(0.395, 0.735, "  无界面核心隔离边界 (check_module_boundaries.py 严禁下方引入 Qt GUI 依赖)  ",
            ha="center", va="center", fontsize=9.3, fontweight="bold", color="#C0392B",
            bbox=dict(boxstyle="round,pad=0.15", fc="#FFF5F5", ec="#C0392B", lw=0.8), zorder=7)

    # Layer 3: Compiler
    ax.add_patch(FancyBboxPatch((0.02, 0.52), 0.74, 0.18, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc="#FFFDF7", ec="#9C6500", lw=1.2, zorder=1))
    ax.text(0.035, 0.675, "第 3 层：组态逻辑与契约编译层 (Configuration & Compiler)", fontsize=10.8, fontweight="bold", color="#7F5200", va="center")
    draw_box(ax, 0.04, 0.54, 0.34, 0.105, "编译调度与输入预算 (compiler)", "异步准备 / 取消控制 / InputBudget",
             fc="#FFF5DF", ec="#B26A00", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.41, 0.54, 0.33, 0.105, "Python 契约式编译器 (lh_compiler)", "ANTLR4 前端 / 三层能力契约 / 字节码发射",
             fc="#FFF5DF", ec="#B26A00", title_size=10.3, sub_size=8.7)

    # Layer 2: Middleware
    ax.add_patch(FancyBboxPatch((0.02, 0.27), 0.74, 0.20, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc="#F6FBF7", ec="#2E7D32", lw=1.2, zorder=1))
    ax.text(0.035, 0.445, "第 2 层：运行时与核心服务中间件层 (Runtime & Core Services)", fontsize=10.8, fontweight="bold", color="#1E5E24", va="center")
    draw_box(ax, 0.04, 0.29, 0.18, 0.12, "运行时调参\n(runtime)", "会话与异步回读",
             fc="#E6F5E9", ec="#2E7D32", title_size=9.9, sub_size=8.5)
    draw_box(ax, 0.24, 0.29, 0.14, 0.12, "诊断服务\n(diagnostics)", "快照采集",
             fc="#E6F5E9", ec="#2E7D32", title_size=9.9, sub_size=8.5)
    draw_box(ax, 0.40, 0.29, 0.17, 0.12, "无界面监控核心\n(monitor_core)", "环形增量缓冲",
             fc="#E6F5E9", ec="#2E7D32", title_size=9.9, sub_size=8.5)
    draw_box(ax, 0.59, 0.29, 0.15, 0.12, "核心持久化\n(core)", "WAL 异步落库",
             fc="#E6F5E9", ec="#2E7D32", title_size=9.9, sub_size=8.5)

    # Layer 1: Communication
    ax.add_patch(FancyBboxPatch((0.02, 0.04), 0.74, 0.18, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc="#F9F7FC", ec="#5E35B1", lw=1.2, zorder=1))
    ax.text(0.035, 0.195, "第 1 层：统一通信与驱动层 (Communication & Backends)", fontsize=10.8, fontweight="bold", color="#4527A0", va="center")
    draw_box(ax, 0.04, 0.06, 0.70, 0.105, "统一设备抽象与工业协议栈 (communication)",
             "IDeviceBackend (真机/虚拟后端)  |  Modbus RTU / CAN / 以太网  |  DownloadProfile  |  AsyncOpcServer",
             fc="#EFEAF9", ec="#5E35B1", title_size=10.5, sub_size=8.8)

    # Right vertical bar: common shared contract
    draw_box(ax, 0.80, 0.04, 0.18, 0.92, "跨层共享数据契约\n(common)",
             "ConfigTypes\nProjectRuntimeConfig\nRuntimePointTable\nInputBudget\nPathSecurityUtils\nLogSafety\n(零外部依赖)",
             fc="#F0F2F5", ec="#37474F", lw=1.4, title_size=10.8, sub_size=9.3)

    # Clean vertical arrows between layers (routed clear of layer headers & red pill)
    draw_arrow(ax, 0.35, 0.782, 0.35, 0.653, color="#444444", lw=1.2)
    draw_arrow(ax, 0.70, 0.782, 0.70, 0.48, color="#444444", lw=1.2)
    draw_arrow(ax, 0.388, 0.592, 0.402, 0.592, color="#444444", lw=1.2)
    draw_arrow(ax, 0.36, 0.282, 0.36, 0.173, color="#444444", lw=1.2)
    draw_arrow(ax, 0.50, 0.282, 0.50, 0.173, color="#444444", lw=1.2)
    draw_arrow(ax, 0.578, 0.35, 0.584, 0.35, color="#444444", lw=1.0)
    # Arrows to common
    for y_c in [0.85, 0.59, 0.35, 0.11]:
        draw_arrow(ax, 0.768, y_c, 0.792, y_c, color="#546E7A", lw=1.1, ls="--")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_2_2_four_layer_architecture.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def make_fig_2_3():
    """图 2.3 组态工程全生命周期核心业务工作流图"""
    fig, ax = plt.subplots(figsize=(10.32, 4.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top row: Stages 1 -> 2 -> 3
    draw_box(ax, 0.03, 0.58, 0.24, 0.26, "1. 工程创建与四级配置校验",
             "ProjectConfigValidation\n结构 / 参数范围 / OPC / 传输校验",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.5, sub_size=8.8)
    draw_box(ax, 0.35, 0.58, 0.25, 0.26, "2. DSL 组态编辑与安全预览",
             "高亮 / 补全 / 拖拽片段\n>256 KiB 只读截断预览",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.5, sub_size=8.8)
    draw_box(ax, 0.68, 0.58, 0.28, 0.26, "3. 异步契约编译与原子发布",
             "InputBudget 预算检查 / 能力契约\n原子输出 .code/.list/.typ",
             fc="#FFF5DF", ec="#B26A00", title_size=10.5, sub_size=8.8)

    draw_arrow(ax, 0.278, 0.71, 0.342, 0.71, "通过", ty=0.735, text_size=9.1)
    draw_arrow(ax, 0.608, 0.71, 0.672, 0.71, "提交编译", ty=0.735, text_size=9.1)

    # Failure / rollback arrow from Stage 3 back to Stage 2
    draw_arrow(ax, 0.77, 0.848, 0.48, 0.848, "编译失败 / 超预算：清理旧产物并返回定位",
               tx=0.625, ty=0.92, color="#C0392B", ls="--", rad=0.22, text_size=9.1)

    # Bottom row: Stages 6 <- 5 <- 4 <- Gate
    # Diamond gate at right
    gx, gy = 0.82, 0.25
    diamond = Polygon([[gx, gy + 0.13], [gx + 0.11, gy], [gx, gy - 0.13], [gx - 0.11, gy]],
                      closed=True, facecolor="#FFF8E1", edgecolor="#B26A00", lw=1.3, zorder=3)
    ax.add_patch(diamond)
    ax.text(gx, gy, "非 compileOnly\n且二次确认?", ha="center", va="center", fontsize=9.3, fontweight="bold", zorder=4)

    draw_arrow(ax, 0.82, 0.572, 0.82, 0.388, "编译成功", tx=0.83, ty=0.48, ha="left", text_size=8.9)

    draw_box(ax, 0.48, 0.12, 0.20, 0.26, "4. 确认式产物下载",
             "DownloadProfile 五阶段\n取消优先 / 超时重试策略",
             fc="#EFEAF9", ec="#5E35B1", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.24, 0.12, 0.20, 0.26, "5. 在线调试与回读调参",
             "双断点 / 连续单步\n整批预校验 + 异步回读",
             fc="#E6F5E9", ec="#2E7D32", title_size=10.3, sub_size=8.7)
    draw_box(ax, 0.02, 0.12, 0.18, 0.26, "6. 实时监控与持久化",
             "环形缓冲限频渲染\nWAL 落库 / 多格式导出",
             fc="#E6F5E9", ec="#2E7D32", title_size=10.3, sub_size=8.7)

    draw_arrow(ax, 0.705, 0.25, 0.688, 0.25, "", text_size=8.8)
    ax.text(0.695, 0.295, "是", ha="center", va="bottom", fontsize=9.1, color="#2E7D32", fontweight="bold")
    draw_arrow(ax, 0.472, 0.25, 0.448, 0.25)
    draw_arrow(ax, 0.232, 0.25, 0.208, 0.25)

    # Note on compileOnly blocked
    ax.text(0.94, 0.10, "若为 compileOnly：\n阻断下载，仅保留本地检查", ha="center", va="center",
            fontsize=8.7, color="#888888",
            bbox=dict(boxstyle="round,pad=0.18", fc="#FAFAFA", ec="#CCCCCC", lw=0.7))

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_2_3_project_workflow.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig_2_1()
    make_fig_2_2()
    make_fig_2_3()
    print("Generated Chapter 2 figures in", FIG_DIR)
