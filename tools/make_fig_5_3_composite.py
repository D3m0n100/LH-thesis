# -*- coding: utf-8 -*-
"""Create Fig 5.3 composite: (a) 500-channel Qt monitor screenshot + (b) 4-channel key servo waveforms zoom."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE = Path(__file__).resolve().parents[1]
SHOT = BASE / "benchmarks" / "perf_sample_500pts_30s" / "monitor-end.png"
CSV_PATH = BASE / "benchmarks" / "exp4_servo_step.csv"
OUT_FIG = BASE / "figures" / "fig_5_3_monitor_realtime_ui.png"


def main():
    t, ref, y_t, err, u_t = [], [], [], [], []
    with CSV_PATH.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tv = float(row["t_s"])
            rv = float(row["ref_mm"])
            yt = float(row["y_tuned_mm"])
            ut = float(row["u_tuned"])
            t.append(tv)
            ref.append(rv)
            y_t.append(yt)
            err.append(rv - yt)
            u_t.append(ut * 10.0)  # scaled to 10x for clear visual comparison

    img = mpimg.imread(str(SHOT))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.4), dpi=300,
                                   gridspec_kw={"width_ratios": [1.32, 1.0]})

    ax1.imshow(img)
    ax1.axis("off")
    ax1.set_title("(a) 500 通道并发监控与 9,000 点实时窗口实景", fontsize=10.5, fontweight="bold", pad=8)

    ax2.plot(t, ref, "--", color="#455A64", lw=1.3, label="位置指令 ref (mm)")
    ax2.plot(t, y_t, "-", color="#1F5A8A", lw=1.8, label="实际位移 y (mm)")
    ax2.plot(t, err, "-", color="#C62828", lw=1.3, label="跟踪误差 e (mm)")
    ax2.plot(t, u_t, "-.", color="#2E7D32", lw=1.2, label="阀控指令 10u (V等效)")
    ax2.axvline(1.5, color="#B26A00", linestyle=":", lw=1.1)
    ax2.text(1.54, 41.5, "t=1.5s 2.5 kN 扰动", fontsize=8.2, color="#B26A00")
    ax2.set_xlim(0, 3.0)
    ax2.set_ylim(-5, 58)
    ax2.set_xlabel("仿真/监控时间 (s)", fontsize=9.5)
    ax2.set_ylabel("通道工程量数值", fontsize=9.5)
    ax2.set_title("(b) 勾选 4 路关键伺服通道局部波形对照", fontsize=10.5, fontweight="bold", pad=8)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.legend(loc="center right", fontsize=8.0, framealpha=0.92)
    ax2.tick_params(labelsize=8.5)

    fig.tight_layout(pad=0.8)
    fig.savefig(OUT_FIG, dpi=300)
    plt.close(fig)
    print(f"Saved Fig 5.3 composite: {OUT_FIG}")


if __name__ == "__main__":
    main()
