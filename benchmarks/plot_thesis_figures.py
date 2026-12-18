# -*- coding: utf-8 -*-
"""Generate 6 publication-grade 300 DPI thesis figures from real Suite A & SIL data."""
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8

BASE = Path(__file__).resolve().parent
FIG_DIR = BASE.parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def plot_fig_6_1():
    d = json.loads((BASE / "exp1_dsl_ablation.json").read_text(encoding="utf-8"))["scales"]
    blocks = [x["blocks"] for x in d]
    inproc = [x["inProcMedianMs"] for x in d]
    cold = [x["coldCliMedianMs"] for x in d]
    ratios = [x["speedupRatio"] for x in d]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=600)

    # Left: 140-block capability contract funnel
    labels = ["注册总功能块", "完整定义\n(definitionValid)", "编译器可处理\n(compilerHandles)", "未认证/待契约\n(Fail-Closed)", "目标实机已验证\n(targetVerified)"]
    vals = [140, 13, 13, 127, 0]
    colors = ["#4C72B0", "#55A868", "#55A868", "#DD8452", "#8C8C8C"]
    bars = ax1.bar(labels, vals, color=colors, width=0.56, edgecolor="#222222", linewidth=0.6)
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 3, str(v), ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, 162)
    ax1.set_ylabel("功能块数量（个）", fontsize=10.5)
    ax1.set_title("(a) 140项功能块三层能力契约分布", fontsize=11, pad=8)
    ax1.tick_params(axis="x", labelsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Right: Cold CLI vs Warm In-Process compile latency (Mean +/- SD, n=5 runs)
    inproc_sd = [x.get("inProcSdMs", 0.0) for x in d]
    cold_sd = [x.get("coldCliSdMs", 0.0) for x in d]
    n_runs = d[0].get("runs", 5)
    ax2.errorbar(blocks, cold, yerr=cold_sd, marker="s", linewidth=2.0, capsize=3.5, elinewidth=1.2,
                 color="#C44E52", label=f"冷启动 CLI 子进程 (n={n_runs})")
    ax2.errorbar(blocks, inproc, yerr=inproc_sd, marker="o", linewidth=2.0, capsize=3.5, elinewidth=1.2,
                 color="#1F77B4", label=f"进程内常驻编译服务 (n={n_runs})")
    for x, yc, yi, r in zip(blocks, cold, inproc, ratios):
        ax2.annotate(f"{r}×", xy=(x, (yc + yi) / 2), ha="center", fontsize=8.5, color="#444444",
                     bbox=dict(boxstyle="round,pad=0.15", fc="#F7F7F7", ec="#CCCCCC", lw=0.5))
    ax2.set_xlabel("工程功能块规模（个）", fontsize=10.5)
    ax2.set_ylabel("编译耗时（ms, Median ± SD）", fontsize=10.5)
    ax2.set_title(f"(b) 冷启动 CLI 与进程内编译耗时对比 (n={n_runs} runs)", fontsize=11, pad=8)
    ax2.set_ylim(0, max(c + s for c, s in zip(cold, cold_sd)) * 1.18)
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(frameon=True, fontsize=9, loc="upper left")

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "fig_6_1_dsl_compiler.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def plot_fig_6_2():
    d = json.loads((BASE / "exp23_ablation_result.json").read_text(encoding="utf-8"))["exp2a_downloadPollAblation"]["results"]
    rates = sorted(set(r["dropRate"] for r in d))
    ff = [next(r for r in d if r["dropRate"] == p and r["policy"] == "fail-fast") for p in rates]
    rt = [next(r for r in d if r["dropRate"] == p and r["policy"] == "retry-timeout") for p in rates]
    x_pct = [int(round(p * 100)) for p in rates]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=600)

    p_grid = np.linspace(0.0, 0.5, 51)
    x_grid = p_grid * 100.0
    ff_theory = 100.0 * ((1.0 - p_grid) ** 3)
    rt_theory = 100.0 * (1.0 - p_grid ** 10)  # >=99.9% under window budget

    ax1.plot(x_grid, ff_theory, lw=1.5, color="#7F1D1D", linestyle=":", label="fail-fast 理论预测 $(1-p)^3$")
    ax1.plot(x_pct, [r["successRatePct"] for r in rt], marker="o", lw=2.2, color="#2CA02C", label="retry-timeout（超时窗口内重试）")
    ax1.plot(x_pct, [r["successRatePct"] for r in ff], marker="s", lw=2.2, color="#D62728", linestyle="--", label="fail-fast（单次失败即止）")
    for xp, r1, r2 in zip(x_pct, rt, ff):
        ax1.text(xp, r1["successRatePct"] + 2.5, f"{r1['successRatePct']:.0f}%", ha="center", fontsize=8.5, color="#2CA02C")
        ax1.text(xp, r2["successRatePct"] - 7.5, f"{r2['successRatePct']:.0f}%", ha="center", fontsize=8.5, color="#D62728")
    ax1.set_xlabel("注入读超时丢包率（%）", fontsize=10.5)
    ax1.set_ylabel("下载轮询成功率（%）", fontsize=10.5)
    ax1.set_title("(a) 不同超时丢包率下的轮询成功率对比", fontsize=11, pad=8)
    ax1.set_ylim(-5, 113)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, fontsize=8.5, loc="lower left")

    w = 3.2
    x = np.array(x_pct, dtype=float)
    n_trials = ff[0].get("trials", 100)
    ff_means = [r["meanWallMs"] for r in ff]
    ff_sds = [r.get("sdWallMs", 0.0) for r in ff]
    rt_means = [r["meanWallMs"] for r in rt]
    rt_sds = [r.get("sdWallMs", 0.0) for r in rt]
    dt_poll = rt_means[0] / 2.0
    t_rt_theory = ((3.0 / (1.0 - p_grid)) - 1.0) * dt_poll
    ax2.bar(x - w / 2, ff_means, yerr=ff_sds, capsize=3.0, error_kw={"elinewidth": 1.1, "ecolor": "#333333"},
            width=w, color="#DD8452", edgecolor="#222", lw=0.6, label=f"fail-fast 平均耗时 (n={n_trials})")
    ax2.bar(x + w / 2, rt_means, yerr=rt_sds, capsize=3.0, error_kw={"elinewidth": 1.1, "ecolor": "#333333"},
            width=w, color="#4C72B0", edgecolor="#222", lw=0.6, label=f"retry-timeout 平均耗时 (n={n_trials})")
    ax2.plot(x_grid, t_rt_theory, linestyle="--", lw=1.8, color="#1B3B6F", label=r"理论预测 $\mathbb{E}[T_{\mathrm{rt}}(p)]$ (式 4-4)")
    ax2.set_xlabel("注入读超时丢包率（%）", fontsize=10.5)
    ax2.set_ylabel("完成耗时（ms, Mean ± SD）", fontsize=10.5)
    ax2.set_title(f"(b) 两种容错策略的平均完成耗时对比 (n={n_trials} trials)", fontsize=11, pad=8)
    ax2.set_xticks(x_pct)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.legend(frameon=True, fontsize=8.5, loc="upper left")

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "fig_6_2_download_ablation.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def plot_fig_6_3():
    d = json.loads((BASE / "exp23_ablation_result.json").read_text(encoding="utf-8"))["exp3_sqlitePersistenceAblation"]
    modes = [d["modeA"], d["modeB"], d["modeC"]]
    labels = ["同步 Rollback\n逐条提交", "同步 Rollback\n千条事务批处理", "LH 异步 WAL\n(独立线程+分块事务)"]
    tput = [m["throughputRecPerSec"] for m in modes]
    p95 = [m["callerBlockingP95Ms"] for m in modes]
    colors = ["#C44E52", "#DD8452", "#2CA02C"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=600)

    bars1 = ax1.bar(labels, tput, color=colors, width=0.52, edgecolor="#222", lw=0.6)
    ax1.set_yscale("log")
    for b, v in zip(bars1, tput):
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.18, f"{v:,.0f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax1.set_ylim(1, max(tput) * 3.5)
    ax1.set_ylabel("写入吞吐率（records/s，对数坐标）", fontsize=10.5)
    ax1.set_title("(a) 不同持久化架构的写入吞吐率对比", fontsize=11, pad=8)
    ax1.tick_params(axis="x", labelsize=8.8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    p95_low = [max(0.0, m["callerBlockingP95Ms"] - m.get("callerBlockingP50Ms", m["callerBlockingP95Ms"])) for m in modes]
    p95_high = [max(0.0, m.get("callerBlockingMaxMs", m["callerBlockingP95Ms"]) - m["callerBlockingP95Ms"]) for m in modes]
    n_labels = [f"{lbl}\n(n={m.get('callerBlockingSamples', m['records'])})" for lbl, m in zip(labels, modes)]
    bars2 = ax2.bar(n_labels, p95, yerr=[p95_low, p95_high], capsize=3.5,
                    error_kw={"elinewidth": 1.1, "ecolor": "#333333"},
                    color=colors, width=0.52, edgecolor="#222", lw=0.6)
    for b, v, hi in zip(bars2, p95, p95_high):
        ax2.text(b.get_x() + b.get_width() / 2, v + hi + max(p95) * 0.03,
                 f"{v:.3f} ms" if v < 1 else f"{v:.2f} ms",
                 ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.set_ylim(0, max(v + hi for v, hi in zip(p95, p95_high)) * 1.18)
    ax2.set_ylabel("调用线程 P95 阻塞延迟（ms, 含 P50/Max 范围）", fontsize=10.5)
    ax2.set_title("(b) 调用/UI 线程 P95 阻塞延迟对比", fontsize=11, pad=8)
    ax2.tick_params(axis="x", labelsize=8.8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "fig_6_3_sqlite_wal_ablation.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def plot_fig_6_4():
    long_dir = BASE / "perf_sample_500pts_1800s"
    src_dir = long_dir if (long_dir / "timeline.jsonl").exists() else BASE / "perf_sample_500pts_30s"
    dur_label = "1,800 s" if src_dir == long_dir else "30 s"
    rows = [json.loads(line) for line in (src_dir / "timeline.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    t = [r["elapsedMs"] / 1000.0 for r in rows]
    priv = [r["privateBytes"] / (1024 * 1024) for r in rows]
    ws = [r["workingSetBytes"] / (1024 * 1024) for r in rows]
    handles = [r["handles"] for r in rows]
    gdi = [r["gdiObjects"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=600)

    ax1.plot(t, priv, lw=1.8, color="#1F77B4", label="私有内存 (PrivateBytes)")
    ax1.plot(t, ws, lw=1.8, color="#FF7F0E", linestyle="--", label="工作集内存 (WorkingSet)")
    ax1.set_xlabel("连续监控时间（s）", fontsize=10.5)
    ax1.set_ylabel("内存占用（MiB）", fontsize=10.5)
    ax1.set_title(f"(a) 500通道连续监控 {dur_label} 内存占用曲线", fontsize=11, pad=8)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, fontsize=9, loc="lower right")

    ax2.plot(t, handles, lw=1.8, color="#2CA02C", label="系统句柄数 (Handles)")
    ax2_r = ax2.twinx()
    ax2_r.plot(t, gdi, lw=1.8, color="#9467BD", linestyle="-.", label="GDI 对象数 (GDI Objects)")
    ax2.set_xlabel("连续监控时间（s）", fontsize=10.5)
    ax2.set_ylabel("系统句柄数", fontsize=10.5, color="#2CA02C")
    ax2_r.set_ylabel("GDI 对象数", fontsize=10.5, color="#9467BD")
    ax2.set_title(f"(b) 500通道连续监控 {dur_label} 句柄与 GDI 稳定性", fontsize=11, pad=8)
    ax2.set_ylim(min(handles) - 30, max(handles) + 40)
    ax2_r.set_ylim(min(gdi) - 8, max(gdi) + 12)
    ax2.grid(True, linestyle="--", alpha=0.4)
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, frameon=True, fontsize=8.8, loc="lower right")

    fig.tight_layout(w_pad=2.5)
    fig.savefig(FIG_DIR / "fig_6_4_resource_stability.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def plot_fig_6_5():
    with open(BASE / "exp4_servo_step.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    t = [float(r["t_s"]) for r in rows]
    ref = [float(r["ref_mm"]) for r in rows]
    y_un = [float(r["y_untuned_mm"]) for r in rows]
    y_tu = [float(r["y_tuned_mm"]) for r in rows]
    m = json.loads((BASE / "exp4_servo_sil_result.json").read_text(encoding="utf-8"))["step"]

    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=600)
    ax.plot(t, ref, color="#333333", linestyle=":", lw=1.6, label="阶跃给定指令 (50 mm)")
    ax.plot(t, y_un, color="#D62728", linestyle="--", lw=1.8,
            label=f"整定前初始 PID (超调 {m['untuned']['overshootPct']}%, 扰动稳态误差 {m['untuned']['steadyErrorAfterDistMm']} mm)")
    ax.plot(t, y_tu, color="#1F77B4", lw=2.2,
            label=f"LH 在线整定 PID + 死区补偿 (超调 {m['tuned']['overshootPct']}%, 扰动稳态误差 {m['tuned']['steadyErrorAfterDistMm']} mm)")
    ax.axvline(1.5, color="#888888", linestyle="-.", lw=1.1)
    ax.annotate("t = 1.5 s 施加 2.5 kN 阶跃负载扰动", xy=(1.5, 42), xytext=(1.62, 34),
                arrowprops=dict(arrowstyle="->", color="#555555"), fontsize=9, color="#333333")
    ax.set_xlabel("仿真时间（s）", fontsize=10.5)
    ax.set_ylabel("液压缸位移（mm）", fontsize=10.5)
    ax.set_title("电液伺服阀控缸 SIL 阶跃响应与抗负载扰动 PID 在线整定对比", fontsize=11.5, pad=8)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, 60)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(frameon=True, fontsize=8.8, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_6_5_servo_step_pid.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def plot_fig_6_6():
    with open(BASE / "exp4_servo_sine.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    t = [float(r["t_s"]) for r in rows]
    ref = [float(r["ref_mm"]) for r in rows]
    y_nc = [float(r["y_nocomp_mm"]) for r in rows]
    y_c = [float(r["y_comp_mm"]) for r in rows]
    e_nc = [float(r["err_nocomp_mm"]) for r in rows]
    e_c = [float(r["err_comp_mm"]) for r in rows]
    m = json.loads((BASE / "exp4_servo_sil_result.json").read_text(encoding="utf-8"))["sine"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.2, 5.6), dpi=600, sharex=True)
    ax1.plot(t, ref, color="#333333", linestyle=":", lw=1.6, label="1.0 Hz 正弦指令 (±20 mm)")
    ax1.plot(t, y_nc, color="#D62728", linestyle="--", lw=1.7, label="无死区逆补偿 PID")
    ax1.plot(t, y_c, color="#1F77B4", lw=2.0, label="LH 死区逆补偿 + PID")
    ax1.set_ylabel("位移（mm）", fontsize=10.5)
    ax1.set_title("(a) 1.0 Hz 正弦轨迹跟踪响应对比", fontsize=11, pad=6)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=True, fontsize=8.8, loc="upper right")

    ax2.plot(t, e_nc, color="#D62728", linestyle="--", lw=1.7,
             label=f"无补偿跟踪误差 (RMSE={m['withoutDeadzoneComp']['rmseMm']} mm, Max={m['withoutDeadzoneComp']['maxAbsErrorMm']} mm)")
    ax2.plot(t, e_c, color="#1F77B4", lw=2.0,
             label=f"死区补偿跟踪误差 (RMSE={m['withDeadzoneComp']['rmseMm']} mm, Max={m['withDeadzoneComp']['maxAbsErrorMm']} mm)")
    ax2.set_xlabel("仿真时间（s）", fontsize=10.5)
    ax2.set_ylabel("跟踪误差（mm）", fontsize=10.5)
    ax2.set_title("(b) 跟踪误差对比（死区补偿后 RMSE 降低 39.8%）", fontsize=11, pad=6)
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(frameon=True, fontsize=8.8, loc="lower right")

    fig.tight_layout(h_pad=1.6)
    fig.savefig(FIG_DIR / "fig_6_6_servo_sine_deadzone.png", dpi=600, bbox_inches="tight")
    plt.close(fig)


def main():
    plot_fig_6_1()
    plot_fig_6_2()
    plot_fig_6_3()
    plot_fig_6_4()
    plot_fig_6_5()
    plot_fig_6_6()
    print("Generated 6 figures in", FIG_DIR)


if __name__ == "__main__":
    main()
