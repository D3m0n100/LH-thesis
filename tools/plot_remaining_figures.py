# -*- coding: utf-8 -*-
"""Generate remaining 8 publication-grade 300 DPI Chinese academic diagrams (Ch01, Ch04, Ch05)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def draw_box(ax, x, y, w, h, title, subtitle="", fc="#EBF3FA", ec="#2B5B84", lw=1.3,
             title_size=10.5, sub_size=8.7, title_color="#111111", sub_color="#333333",
             linestyle="-", radius=0.014, title_y=0.66, sub_y=0.28):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.006,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=linestyle, zorder=3
    )
    ax.add_patch(box)
    cx = x + w / 2.0
    if subtitle:
        ax.text(cx, y + h * title_y, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(cx, y + h * sub_y, subtitle, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4)
    else:
        ax.text(cx, y + h / 2.0, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, text="", tx=None, ty=None, color="#333333",
               lw=1.3, ls="-", rad=0.0, text_size=8.7, ha="center", va="bottom"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.40",
                        color=color, lw=lw, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}"),
        zorder=5
    )
    if text:
        mx = (x1 + x2) / 2.0 if tx is None else tx
        my = (y1 + y2) / 2.0 if ty is None else ty
        ax.text(mx, my, text, ha=ha, va=va, fontsize=text_size, color=color,
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.90),
                zorder=6)


def make_fig_1_1():
    """图 1.1 电液伺服组态平台技术演进与本文研究路线图"""
    fig, ax = plt.subplots(figsize=(10.49, 6.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Column headers
    headers = [
        (0.02, 0.22, "工业需求与前代痛点 (第 1-2 章)", "#FCE8E6", "#B71C1C"),
        (0.27, 0.45, "核心技术攻关与平台实现 (第 3-5 章)", "#E8F1FA", "#1F5A8A"),
        (0.75, 0.23, "双套实验验证 (第 6 章)", "#E9F5EC", "#2E7D32"),
    ]
    for hx, hw, htxt, hfc, hec in headers:
        draw_box(ax, hx, 0.89, hw, 0.08, htxt, fc=hfc, ec=hec, title_size=10.7)

    # Left column: 4 pain points
    pains = [
        (0.69, "痛点1: 封闭耦合与跨平台难", "LM V2.01 紧耦合 Win32/MFC\n物理约束未映射至软件分层"),
        (0.49, "痛点2: 契约缺失与编译失真", "空参数表误判、无溢出拦截\n海量工程引发编译内存失控"),
        (0.29, "痛点3: 写确认与观测混淆", "总线 ACK 误作参数生效\n下载/OPC 阻塞与调试脆弱"),
        (0.09, "痛点4: 高频监控与落库阻塞", "500 通道采样与 UI 耦合\n同步事务阻塞主线程 349 ms"),
    ]
    for py, pt, ps in pains:
        draw_box(ax, 0.02, py, 0.22, 0.145, pt, ps, fc="#FFF5F5", ec="#C62828",
                 title_size=9.9, sub_size=8.5)

    # Middle column: architecture + 3 core breakthroughs
    draw_box(ax, 0.27, 0.69, 0.45, 0.145,
             "Ch02: 四层解耦架构与静态依赖边界约束",
             "UI (designer/monitor_ui) -> compiler -> runtime/core -> communication\nHeadless 编译/采样核与物理电液伺服控制约束对齐",
             fc="#EDF4FC", ec="#1F5A8A", title_size=10.1, sub_size=8.5)

    techs = [
        (0.49, "Ch03: ANTLR4 DSL 与三层契约式编译技术",
         "definitionValid / compilerHandles / targetExecutionVerified\n补码溢出行级拦截 + Fail-Closed 原子回滚 + InputBudget 防护",
         "#E8F1FA", "#1F5A8A"),
        (0.29, "Ch04: 统一设备抽象、确定性下载与调试状态机",
         "IDeviceBackend (写确认/回读分离) + 异步 COM STA OPC DA 代理\nDownloadProfile 五阶段状态机 + 双断点/连续单步调试协议",
         "#FFF5DF", "#B26A00"),
        (0.09, "Ch05: 单调序号环形缓冲与异步 WAL 监控引擎",
         "ChannelDeltaBuffer (nextSequence/resetEpoch) + 限频渲染\nAsyncDatabaseWorker (50,000 有界队列 + 分块清理) + 全集成 IDE",
         "#EFEAF9", "#5E35B1"),
    ]
    for ty, tt, ts, tfc, tec in techs:
        draw_box(ax, 0.27, ty, 0.45, 0.145, tt, ts, fc=tfc, ec=tec,
                 title_size=10.1, sub_size=8.5)

    # Right column: Suite A & Suite B
    draw_box(ax, 0.75, 0.54, 0.23, 0.295,
             "Suite A: 同环境可控消融\n与闭环仿真验证 (已完成)",
             "165 pytest + 63/63 CTest\nDSL 热编译 7.79x / 8/8 拦截\n下载容错 100% / 假阳性 0%\nWAL 调用端 P95 0.009 ms\n500 通道 UI P95 = 2 ms\nSIL 阶跃超调 -81.9%",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.1, sub_size=8.5, title_y=0.80, sub_y=0.36)

    draw_box(ax, 0.75, 0.29, 0.23, 0.19,
             "Suite B: 物理控制器台架\n实机预留验收槽位 (R1-R4)",
             "DSP 固件 ABI 冻结后接入\n串口实机下载/阶跃正弦实测\nOPC DA 现场互通验收",
             fc="#F4F6F8", ec="#546E7A", linestyle="--", title_size=9.9, sub_size=8.5)

    draw_box(ax, 0.75, 0.09, 0.23, 0.145,
             "Ch07: 总结与后续演进",
             "4 项核心创新收口\n125 构件真机验证与非线性自整定",
             fc="#EFEAF9", ec="#5E35B1", title_size=9.9, sub_size=8.5)

    # Arrows left -> mid
    for py in [0.76, 0.56, 0.36, 0.16]:
        draw_arrow(ax, 0.246, py, 0.264, py, color="#555555")

    # Arrows mid -> right
    draw_arrow(ax, 0.726, 0.75, 0.744, 0.73, color="#2E7D32")
    draw_arrow(ax, 0.726, 0.56, 0.744, 0.66, color="#2E7D32")
    draw_arrow(ax, 0.726, 0.36, 0.744, 0.60, color="#2E7D32")
    draw_arrow(ax, 0.726, 0.16, 0.744, 0.56, color="#2E7D32")
    draw_arrow(ax, 0.865, 0.534, 0.865, 0.486, color="#546E7A", ls="--")
    draw_arrow(ax, 0.865, 0.284, 0.865, 0.241, color="#5E35B1")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_1_1_research_roadmap.png", dpi=600)
    plt.close(fig)


def make_fig_4_1():
    """图 4.1 IDeviceBackend 统一设备抽象与双后端多态类图"""
    fig, ax = plt.subplots(figsize=(10.15, 5.4), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Top: Upper-layer services
    draw_box(ax, 0.04, 0.80, 0.26, 0.15, "ParameterController",
             "参数批量预校验与回读确认\napplyModifiedParametersWithReadbackAsync()",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.3)
    draw_box(ax, 0.37, 0.80, 0.26, 0.15, "DownloadProfileRunner",
             "五阶段确定性下载状态机\nrunSendChunkPackets() / runPollLoop()",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.3)
    draw_box(ax, 0.70, 0.80, 0.26, 0.15, "BackendSampler / DebugUI",
             "周期无界面采样与双断点控制\n仅依赖抽象接口与点表",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.3)

    # Middle: IDeviceBackend interface
    draw_box(ax, 0.18, 0.42, 0.64, 0.27,
             "<<interface>> IDeviceBackend (统一设备后端抽象契约)",
             "+ connect() / disconnect() / statusSnapshot() -> BackendStatusSnapshot\n"
             "+ readPointsAsync(ids, reqId) / writePointsAsync(updates, reqId)\n"
             "+ [信号] writeAcknowledged(reqId, ok, msg)   <-- 仅代表总线写传输 ACK\n"
             "+ [信号] pointsChanged(updates)              <-- 仅由真实回读/仿真采样触发",
             fc="#FFF5DF", ec="#B26A00", title_size=10.5, sub_size=8.7, title_y=0.84, sub_y=0.38)

    for ux in [0.17, 0.50, 0.83]:
        draw_arrow(ax, ux, 0.794, ux if ux == 0.50 else (0.35 if ux < 0.5 else 0.65), 0.696,
                   color="#1F5A8A", lw=1.3)

    # Bottom: Concrete backends
    draw_box(ax, 0.06, 0.05, 0.40, 0.25,
             "ControllerDeviceBackend (物理控制器后端)",
             "通信适配: ModbusInterface / Ethernet / CANopen / J1939\n"
             "点表编解码: RuntimePointRegisterCodec & QualityMapper\n"
             "写入后不直接更新缓存，必须经周期/显式回读验证",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.1, sub_size=8.5, title_y=0.78, sub_y=0.34)

    draw_box(ax, 0.54, 0.05, 0.40, 0.25,
             "VirtualDeviceBackend (虚拟在环仿真后端)",
             "内存态点表状态机 + 故障注入钩子 (丢包/延迟/取消)\n"
             "支持无硬件下的下载消融、采样压力与闭环 SIL 验证\n"
             "严格遵循与物理后端一致的异步信号时序契约",
             fc="#EFEAF9", ec="#5E35B1", title_size=10.1, sub_size=8.5, title_y=0.78, sub_y=0.34)

    draw_arrow(ax, 0.26, 0.306, 0.38, 0.414, text="实现", color="#2E7D32", ls="--")
    draw_arrow(ax, 0.74, 0.306, 0.62, 0.414, text="实现", color="#5E35B1", ls="--")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_4_1_backend_separation.png", dpi=600)
    plt.close(fig)


def make_fig_4_2():
    """图 4.2 写传输确认与真实回读观测状态分离交互时序图"""
    fig, ax = plt.subplots(figsize=(10.15, 5.6), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    lifelines = [
        (0.11, "UI / 调参视图\n(ParameterPage)", "#E8F1FA", "#1F5A8A"),
        (0.37, "ParameterController\n(参数控制核心)", "#FFF5DF", "#B26A00"),
        (0.63, "IDeviceBackend\n(物理/虚拟后端)", "#E9F5EC", "#2E7D32"),
        (0.89, "DSP 控制器\n(Modbus 从站)", "#F4F6F8", "#546E7A"),
    ]
    for lx, ltxt, lfc, lec in lifelines:
        draw_box(ax, lx - 0.095, 0.86, 0.19, 0.10, ltxt, fc=lfc, ec=lec, title_size=9.7)
        ax.plot([lx, lx], [0.06, 0.855], linestyle="--", color="#90A4AE", lw=1.1, zorder=1)

    # Step 1: pre-validation
    draw_box(ax, 0.26, 0.75, 0.22, 0.07, "1. 整批校验 (类型/范围)",
             "任一越界则整批阻塞拒发", fc="#FCE8E6", ec="#C62828", title_size=9.1, sub_size=8.1)
    draw_arrow(ax, 0.11, 0.785, 0.254, 0.785, text="提交批量修改", text_size=8.5)

    # Step 2: writePointsAsync & writeAcknowledged
    draw_arrow(ax, 0.37, 0.67, 0.63, 0.67, text="2. writePointsAsync(updates, reqId)", text_size=8.7)
    draw_arrow(ax, 0.63, 0.61, 0.89, 0.61, text="3. 写寄存器请求 (0x10)", text_size=8.7)
    draw_arrow(ax, 0.89, 0.55, 0.63, 0.55, text="4. 总线层写响应 ACK", text_size=8.7, ls="--")
    draw_arrow(ax, 0.63, 0.49, 0.37, 0.49, text="5. writeAcknowledged(reqId, true) [不改缓存!]",
               text_size=8.6, color="#B26A00", ls="--")

    # Note box: pending confirmation
    draw_box(ax, 0.16, 0.40, 0.28, 0.065, "状态: 待回读核验 (Pending Readback)",
             "防止下位机保护限幅/静默丢弃产生假阳性", fc="#FFF8E1", ec="#F57F17",
             title_size=8.8, sub_size=7.9)

    # Step 3: async readback
    draw_arrow(ax, 0.37, 0.33, 0.63, 0.33, text="6. readPointsAsync(targetIds) 显式回读", text_size=8.7)
    draw_arrow(ax, 0.63, 0.27, 0.89, 0.27, text="7. 读保持寄存器 (0x03)", text_size=8.7)
    draw_arrow(ax, 0.89, 0.21, 0.63, 0.21, text="8. 返回真实寄存器当前值", text_size=8.7, ls="--")
    draw_arrow(ax, 0.63, 0.15, 0.37, 0.15, text="9. pointsChanged(actualValues)",
               text_size=8.7, color="#2E7D32", ls="--")
    draw_arrow(ax, 0.37, 0.09, 0.11, 0.09, text="10. 一致性比对通过 -> 已确认 / 否则告警",
               text_size=8.6, color="#1F5A8A", ls="--")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_4_2_write_readback_seq.png", dpi=600)
    plt.close(fig)


def make_fig_4_3():
    """图 4.3 异步 OPC DA 套间线程隔离与有界背压代理架构图"""
    fig, ax = plt.subplots(figsize=(10.15, 4.6), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Left: Qt UI / Runtime domain
    draw_box(ax, 0.02, 0.12, 0.26, 0.76, "", fc="#F4F8FC", ec="#1F5A8A", lw=1.2, linestyle="--")
    ax.text(0.15, 0.83, "Qt 主线程 / 无界面运行域", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#1F5A8A", zorder=4)
    draw_box(ax, 0.045, 0.54, 0.21, 0.20, "RuntimePointTable\n/ BackendSampler",
             "高频发布运行点变更\n不可被 COM 调用阻塞", fc="#E8F1FA", ec="#1F5A8A", title_size=9.7, sub_size=8.3)
    draw_box(ax, 0.045, 0.20, 0.21, 0.22, "Diagnostics / UI 告警",
             "接收单次合并告警信号\nvisibleErrorSignals = 1", fc="#FCE8E6", ec="#C62828", title_size=9.7, sub_size=8.3)

    # Middle: AsyncOpcServer bounded queue
    draw_box(ax, 0.33, 0.12, 0.31, 0.76, "", fc="#FFFDF6", ec="#B26A00", lw=1.3)
    ax.text(0.485, 0.83, "AsyncOpcServer (线程安全代理)", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#B26A00", zorder=4)
    draw_box(ax, 0.355, 0.53, 0.26, 0.21, "有界转发队列 (上限 128 条)",
             "QMutex 保护 + 节流合并\n满载时按背压策略丢弃溢出帧", fc="#FFF5DF", ec="#B26A00",
             title_size=9.7, sub_size=8.3)
    draw_box(ax, 0.355, 0.20, 0.26, 0.22, "生命周期与守恒计数",
             "delivered + dropped = total\n队列越界触发节流告警不刷屏", fc="#FFF5DF", ec="#B26A00",
             title_size=9.7, sub_size=8.3)

    # Right: COM STA Worker Thread
    draw_box(ax, 0.69, 0.12, 0.29, 0.76, "", fc="#F2F9F4", ec="#2E7D32", lw=1.3)
    ax.text(0.835, 0.83, "独立 COM STA 工作线程", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color="#2E7D32", zorder=4)
    draw_box(ax, 0.715, 0.53, 0.24, 0.21, "CoInitializeEx(APARTMENTTHREADED)\n套间消息泵隔离",
             "隔离 DCOM 阻塞与重入风险", fc="#E9F5EC", ec="#2E7D32", title_size=9.5, sub_size=8.3)
    draw_box(ax, 0.715, 0.20, 0.24, 0.22, "ClassicOpcServer /\nMatrikonOpcServer",
             "向 SCADA / OPC 客户端\n提供只读/可控点表映射", fc="#E9F5EC", ec="#2E7D32",
             title_size=9.6, sub_size=8.3)

    # Arrows
    draw_arrow(ax, 0.26, 0.64, 0.35, 0.64, text="异步入队 (<0.1ms)", text_size=8.5)
    draw_arrow(ax, 0.62, 0.64, 0.71, 0.64, text="跨线程投递", text_size=8.5)
    draw_arrow(ax, 0.835, 0.525, 0.835, 0.425, text="STA 内调度", text_size=8.5, color="#2E7D32")
    draw_arrow(ax, 0.35, 0.31, 0.26, 0.31, text="背压告警", text_size=8.5, color="#C62828")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_4_3_opc_apartment.png", dpi=600)
    plt.close(fig)


def make_fig_4_4():
    """图 4.4 DownloadProfile 五阶段确定性下载状态机与容错迁移图"""
    fig, ax = plt.subplots(figsize=(10.49, 4.8), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    stages = [
        (0.02, 0.56, 0.16, 0.25, "1. Enter", "置位下载模式寄存器\n或触发复位握手"),
        (0.22, 0.56, 0.17, 0.25, "2. SendChunk", "按 123 寄存器上限分包\n(ModbusLimits::WriteRegisters)"),
        (0.43, 0.56, 0.18, 0.25, "3. Poll (轮询窗口)", "周期读取 DSP 状态寄存器\n等待烧写就绪位/完成位"),
        (0.65, 0.56, 0.15, 0.25, "4. Finalize", "发送校验提交/保存指令\n(如 ConfSave=21)"),
        (0.84, 0.56, 0.14, 0.25, "5. QueryResult", "回读最终错误码\n确认程序生效"),
    ]
    for sx, sy, sw, sh, st, ss in stages:
        draw_box(ax, sx, sy, sw, sh, st, ss, fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.3)

    draw_arrow(ax, 0.184, 0.685, 0.214, 0.685)
    draw_arrow(ax, 0.394, 0.685, 0.424, 0.685)
    draw_arrow(ax, 0.614, 0.685, 0.644, 0.685)
    draw_arrow(ax, 0.804, 0.685, 0.834, 0.685)

    # Bottom: Poll policy & cancellation priority
    draw_box(ax, 0.04, 0.11, 0.28, 0.26,
             "取消优先与迟到回复丢弃\n(DownloadPollPolicy)",
             "取消请求优先于状态判定:\n即使并发迟到回复到达，只要已取消\n立即返回 OperationCancelled (503)",
             fc="#FCE8E6", ec="#C62828", title_size=9.7, sub_size=8.3)

    draw_box(ax, 0.37, 0.11, 0.29, 0.26,
             "轮询瞬态容错策略对比",
             "fail-fast: 单次超时/通信抖动即中止\nretry-timeout: 窗口预算内允许重试\n仅超时总预算耗尽才判定失败",
             fc="#FFF5DF", ec="#B26A00", title_size=9.7, sub_size=8.3)

    draw_box(ax, 0.71, 0.11, 0.27, 0.26,
             "安全约束与终态输出",
             "禁止跳过 Poll 直接 Finalize\n失败保留上下文日志与错误码\n成功则切换就绪并允许在线监控",
             fc="#E9F5EC", ec="#2E7D32", title_size=9.7, sub_size=8.3)

    draw_arrow(ax, 0.52, 0.554, 0.52, 0.376, text="Poll 策略分支", text_size=8.5, color="#B26A00")
    draw_arrow(ax, 0.46, 0.554, 0.22, 0.376, text="用户取消 / 迟到回包", text_size=8.4, color="#C62828")
    draw_arrow(ax, 0.91, 0.554, 0.86, 0.376, text="结果校验", text_size=8.5, color="#2E7D32")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_4_4_download_fsm.png", dpi=600)
    plt.close(fig)


def make_fig_4_5():
    """图 4.5 双位置断点与连续单步调试协议交互时序图"""
    fig, ax = plt.subplots(figsize=(10.15, 5.2), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    cols = [
        (0.14, "IDE 调试面板\n(断点行号/步长选择)", "#E8F1FA", "#1F5A8A"),
        (0.50, "ControllerDebugProtocol\n(系统寄存器编解码器)", "#FFF5DF", "#B26A00"),
        (0.86, "伺服阀 DSP 控制器\n(寄存器 10, 26-32)", "#E9F5EC", "#2E7D32"),
    ]
    for cx, ctxt, cfc, cec in cols:
        draw_box(ax, cx - 0.12, 0.85, 0.24, 0.11, ctxt, fc=cfc, ec=cec, title_size=9.7)
        ax.plot([cx, cx], [0.06, 0.845], linestyle="--", color="#90A4AE", lw=1.1, zorder=1)

    draw_arrow(ax, 0.14, 0.77, 0.50, 0.77, text="1. 设置双断点与工作模式 (Debug=2)", text_size=8.7)
    draw_arrow(ax, 0.50, 0.70, 0.86, 0.70, text="写 WorkMode(26)=2, BreakPoint1(29), BreakPoint2(30)", text_size=8.5)

    draw_arrow(ax, 0.14, 0.60, 0.50, 0.60, text="2. 触发单步/连续单步 (周期 50-60,000 ms)", text_size=8.7)
    draw_arrow(ax, 0.50, 0.53, 0.86, 0.53, text="写 DebugStep(31)=1 (或 RunToCursor(28)=行号)", text_size=8.5)

    draw_arrow(ax, 0.86, 0.43, 0.50, 0.43, text="3. 周期轮询返回 State(10) 与 ComponentLine(27)", text_size=8.5, ls="--", color="#2E7D32")
    draw_arrow(ax, 0.50, 0.36, 0.14, 0.36, text="高亮当前执行语句行并刷新监视点", text_size=8.7, ls="--", color="#1F5A8A")

    draw_box(ax, 0.24, 0.18, 0.52, 0.11,
             "4. 连续单步安全终止护栏",
             "任一条件触发即自动停止定时步进: 命中 BreakPoint1/2 | 用户点击暂停 (DebugPause=32) |\n"
             "工作模式脱离调试态 | 连续通信异常 / 设备断开",
             fc="#FCE8E6", ec="#C62828", title_size=9.5, sub_size=8.1)

    draw_arrow(ax, 0.50, 0.175, 0.86, 0.09, text="5. 写 DebugPause(32)=1 冻结运行", text_size=8.6, color="#C62828")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_4_5_debug_sequence.png", dpi=600)
    plt.close(fig)


def make_fig_5_1():
    """图 5.1 基于单调序号游标与环形缓冲的多通道监控数据流图"""
    fig, ax = plt.subplots(figsize=(10.32, 4.7), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.02, 0.48, 0.19, 0.34,
             "BackendSampler\n(无界面采样核心)",
             "固定周期拉取后端点值\n完全不依赖 Qt Widgets\n批量投递至 MonitorManager",
             fc="#E8F1FA", ec="#1F5A8A", title_size=10.1, sub_size=8.4)

    draw_box(ax, 0.26, 0.44, 0.44, 0.42, "", fc="#FFFDF6", ec="#B26A00", lw=1.3)
    ax.text(0.48, 0.81, "ChannelDeltaBuffer (定长 RingBuffer 容量 C = 5,000)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color="#B26A00", zorder=4)
    draw_box(ax, 0.285, 0.59, 0.18, 0.16, "单调递增序号\nnextSequence",
             "每写入 1 点自增 1\n不随覆盖回绕而复位", fc="#FFF5DF", ec="#B26A00", title_size=9.3, sub_size=8.1)
    draw_box(ax, 0.495, 0.59, 0.18, 0.16, "消费游标与代数\nconsumedSeq / resetEpoch",
             "清空重置时 epoch + 1\n防止跨代游标错位", fc="#FFF5DF", ec="#B26A00", title_size=9.3, sub_size=8.1)
    draw_box(ax, 0.285, 0.46, 0.39, 0.095,
             "增量窗口截取: start = max(consumedSeq, nextSeq - C)",
             fc="#FFF8E1", ec="#F57F17", title_size=8.9)

    draw_box(ax, 0.75, 0.48, 0.23, 0.34,
             "MonitorChartView\n(限频增量渲染视图)",
             "UI 16 ms 节流刷新增量点\n避免全量重绘与数组拷贝\n500 通道下 P95 <= 2 ms",
             fc="#E9F5EC", ec="#2E7D32", title_size=10.1, sub_size=8.4)

    draw_box(ax, 0.26, 0.10, 0.44, 0.22,
             "AsyncDatabaseWorker (异步持久化分支)",
             "采样数据同步入队至 50,000 条有界队列 (丢旧保新)\n与绘图路径解耦，写盘延迟不反压采样与 UI 渲染",
             fc="#EFEAF9", ec="#5E35B1", title_size=9.9, sub_size=8.4)

    draw_arrow(ax, 0.214, 0.65, 0.256, 0.65, text="采样批次", text_size=8.5)
    draw_arrow(ax, 0.704, 0.65, 0.746, 0.65, text="O(Δ) 增量点", text_size=8.5)
    draw_arrow(ax, 0.115, 0.474, 0.256, 0.21, text="异步入库流", text_size=8.5, color="#5E35B1")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_5_1_monitor_ringbuffer.png", dpi=600)
    plt.close(fig)


def make_fig_5_2():
    """图 5.2 AsyncDatabaseWorker 异步 WAL 落库与分块清理并发流程图"""
    fig, ax = plt.subplots(figsize=(10.32, 4.7), dpi=600)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.02, 0.55, 0.18, 0.28,
             "1. 非阻塞入队",
             "enqueueBatch()\n队列上限 50,000 条\n超限执行丢旧保新",
             fc="#E8F1FA", ec="#1F5A8A", title_size=9.9, sub_size=8.3)

    draw_box(ax, 0.24, 0.55, 0.22, 0.28,
             "2. 独立工作线程批写",
             "Chunk = 1,000 条/事务\nPRAGMA journal_mode=WAL\n指数退避重连 <= 5,000 ms",
             fc="#FFF5DF", ec="#B26A00", title_size=9.9, sub_size=8.3)

    draw_box(ax, 0.50, 0.55, 0.22, 0.28,
             "3. SQLite WAL 存储",
             "读写并发互不阻塞\n(timestamp, id) 复合索引\n支持 HistoryQuery 分页取消",
             fc="#E9F5EC", ec="#2E7D32", title_size=9.9, sub_size=8.3)

    draw_box(ax, 0.76, 0.55, 0.22, 0.28,
             "4. 分块短事务清理",
             "按 (timestamp, id) 游标\n分块删除过期历史记录\n避免长写锁冻结前台查询",
             fc="#EFEAF9", ec="#5E35B1", title_size=9.9, sub_size=8.3)

    draw_arrow(ax, 0.204, 0.69, 0.236, 0.69)
    draw_arrow(ax, 0.464, 0.69, 0.496, 0.69)
    draw_arrow(ax, 0.724, 0.69, 0.756, 0.69)

    draw_box(ax, 0.14, 0.12, 0.34, 0.26,
             "PersistenceHealth 健康状态监测",
             "实时统计: 入库总条数 / 丢弃条数 / 失败次数\n"
             "触发状态降级与 UI 节流告警，保障静默不丢数感知",
             fc="#FCE8E6", ec="#C62828", title_size=9.8, sub_size=8.3)

    draw_box(ax, 0.54, 0.12, 0.34, 0.26,
             "多格式科研/工程导出服务",
             "流式导出: CSV / JSON / TSV 历史数据\n"
             "视图导出: PNG / JPG / SVG 高清矢量波形",
             fc="#F4F6F8", ec="#546E7A", title_size=9.8, sub_size=8.3)

    draw_arrow(ax, 0.35, 0.544, 0.31, 0.386, text="健康度上报", text_size=8.4, color="#C62828")
    draw_arrow(ax, 0.61, 0.544, 0.70, 0.386, text="分页读取", text_size=8.4, color="#546E7A")

    fig.tight_layout(pad=0.3)
    fig.savefig(FIG_DIR / "fig_5_2_async_wal.png", dpi=600)
    plt.close(fig)


if __name__ == "__main__":
    make_fig_1_1()
    make_fig_4_1()
    make_fig_4_2()
    make_fig_4_3()
    make_fig_4_4()
    make_fig_4_5()
    make_fig_5_1()
    make_fig_5_2()
    print("Generated 8 remaining 300 DPI diagrams successfully.")
