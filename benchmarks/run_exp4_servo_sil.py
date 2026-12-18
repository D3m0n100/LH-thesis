# -*- coding: utf-8 -*-
"""
Exp 4: Electro-Hydraulic Servo Valve-Controlled Cylinder SIL Closed-Loop Simulation.
Models a four-way symmetric hydraulic servo cylinder with:
- 2nd-order servo valve spool dynamics (wn = 2*pi*50 rad/s, zeta = 0.7)
- Spool dead-zone nonlinearity (delta = 0.04) & input saturation [-1, 1]
- Nonlinear orifice flow-pressure equation Q_L = K_q * x_v * sqrt(max(0, P_s - sign(x_v)*P_L)/P_s)
- Chamber compressibility continuity & piston force dynamics with external load disturbance
Compares:
1. Step response (+ load disturbance at t=1.5s): Un-tuned initial PID vs LH Online-Tuned PID
2. Sinusoidal tracking (1.0 Hz, 20 mm amplitude): PID without dead-zone comp vs PID + dead-zone inverse comp
"""
import csv
import json
import math
from pathlib import Path
import numpy as np


def simulate_step(kp: float, ki: float, kd: float, deadzone_comp: float, t_end: float = 3.0):
    dt = 0.0005
    ts_ctrl = 0.01  # 10 ms digital controller cycle
    ctrl_steps = int(round(ts_ctrl / dt))
    n_steps = int(round(t_end / dt))

    # Physical parameters (representative electro-hydraulic servo cylinder)
    wn_v = 2.0 * math.pi * 50.0  # 50 Hz servo valve bandwidth
    zeta_v = 0.7
    delta = 0.04                 # normalized spool dead-zone
    Ps = 14.0e6                  # 14 MPa supply pressure
    Kq = 0.0022                  # flow gain at Ps (m^3/s per unit spool)
    Ap = 1.25e-3                 # piston area (m^2)
    Vt = 1.8e-4                  # total chamber volume (m^3)
    beta_e = 7.0e8               # effective bulk modulus (Pa)
    Ct = 2.5e-12                 # total leakage coeff
    m = 45.0                     # equivalent load mass (kg)
    Bp = 650.0                   # viscous damping (N*s/m)

    r_step = 0.05                # 50 mm step target

    y = 0.0
    v = 0.0
    PL = 0.0
    xv = 0.0
    xvd = 0.0

    integral = 0.0
    prev_err = r_step
    u_cmd = 0.0

    t_arr, r_arr, y_arr, u_arr, fl_arr = [], [], [], [], []

    def rhs(state, u_in, fl):
        y_s, v_s, pl_s, xv_s, xvd_s = state
        # 2nd order valve spool
        xvdd = wn_v * wn_v * (u_in - xv_s) - 2.0 * zeta_v * wn_v * xvd_s
        # spool dead-zone
        if xv_s > delta:
            xv_eff = (xv_s - delta) / (1.0 - delta)
        elif xv_s < -delta:
            xv_eff = (xv_s + delta) / (1.0 - delta)
        else:
            xv_eff = 0.0
        dp = max(0.0, Ps - math.copysign(1.0, xv_eff) * pl_s) if xv_eff != 0.0 else Ps
        QL = Kq * xv_eff * math.sqrt(dp / Ps)
        pl_dot = (4.0 * beta_e / Vt) * (QL - Ap * v_s - Ct * pl_s)
        a_s = (Ap * pl_s - Bp * v_s - fl) / m
        return np.array([v_s, a_s, pl_dot, xvd_s, xvdd], dtype=float)

    state = np.zeros(5, dtype=float)
    for k in range(n_steps + 1):
        t = k * dt
        fl = 2500.0 if t >= 1.5 else 0.0  # 2.5 kN external load step at t=1.5s

        if k % ctrl_steps == 0:
            err = r_step - state[0]
            integral = max(-0.4, min(0.4, integral + err * ts_ctrl))
            deriv = (err - prev_err) / ts_ctrl if k > 0 else 0.0
            prev_err = err
            u_raw = kp * err + ki * integral + kd * deriv
            if deadzone_comp > 0.0 and abs(u_raw) > 1e-4:
                u_raw = u_raw + math.copysign(deadzone_comp, u_raw)
            u_cmd = max(-1.0, min(1.0, u_raw))

            if k % (ctrl_steps) == 0:
                t_arr.append(round(t, 4))
                r_arr.append(r_step * 1000.0)
                y_arr.append(state[0] * 1000.0)
                u_arr.append(u_cmd)
                fl_arr.append(fl)

        if k < n_steps:
            k1 = rhs(state, u_cmd, fl)
            k2 = rhs(state + 0.5 * dt * k1, u_cmd, fl)
            k3 = rhs(state + 0.5 * dt * k2, u_cmd, fl)
            k4 = rhs(state + dt * k3, u_cmd, fl)
            state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    t_np = np.array(t_arr)
    y_np = np.array(y_arr)
    r_mm = r_step * 1000.0

    # Metrics before disturbance (t < 1.5s)
    pre_mask = t_np < 1.5
    y_pre = y_np[pre_mask]
    t_pre = t_np[pre_mask]
    y_max = float(np.max(y_pre))
    overshoot_pct = max(0.0, (y_max - r_mm) / r_mm * 100.0)
    band = 0.02 * r_mm
    out_of_band = np.where(np.abs(y_pre - r_mm) > band)[0]
    settling_s = float(t_pre[out_of_band[-1]]) if len(out_of_band) > 0 and out_of_band[-1] + 1 < len(t_pre) else float(t_pre[-1])
    ess_pre_mm = float(abs(r_mm - y_pre[-1]))

    # Disturbance recovery metrics (t >= 1.5s)
    post_mask = t_np >= 1.5
    y_post = y_np[post_mask]
    dist_drop_mm = float(np.max(np.abs(y_post - r_mm)))
    ess_post_mm = float(abs(r_mm - y_post[-1]))

    return {
        "t": t_arr,
        "r_mm": r_arr,
        "y_mm": y_arr,
        "u": u_arr,
        "metrics": {
            "overshootPct": round(overshoot_pct, 2),
            "settlingTimeS": round(settling_s, 3),
            "steadyErrorBeforeDistMm": round(ess_pre_mm, 3),
            "disturbanceMaxDevMm": round(dist_drop_mm, 3),
            "steadyErrorAfterDistMm": round(ess_post_mm, 3),
        },
    }


def simulate_sine(kp: float, ki: float, kd: float, deadzone_comp: float, t_end: float = 2.0):
    dt = 0.0005
    ts_ctrl = 0.01
    ctrl_steps = int(round(ts_ctrl / dt))
    n_steps = int(round(t_end / dt))

    wn_v = 2.0 * math.pi * 50.0
    zeta_v = 0.7
    delta = 0.04
    Ps = 14.0e6
    Kq = 0.0022
    Ap = 1.25e-3
    Vt = 1.8e-4
    beta_e = 7.0e8
    Ct = 2.5e-12
    m = 45.0
    Bp = 650.0

    amp = 0.02   # 20 mm
    freq = 1.0   # 1.0 Hz

    integral = 0.0
    prev_err = 0.0
    u_cmd = 0.0
    state = np.zeros(5, dtype=float)

    def rhs(st, u_in):
        y_s, v_s, pl_s, xv_s, xvd_s = st
        xvdd = wn_v * wn_v * (u_in - xv_s) - 2.0 * zeta_v * wn_v * xvd_s
        if xv_s > delta:
            xv_eff = (xv_s - delta) / (1.0 - delta)
        elif xv_s < -delta:
            xv_eff = (xv_s + delta) / (1.0 - delta)
        else:
            xv_eff = 0.0
        dp = max(0.0, Ps - math.copysign(1.0, xv_eff) * pl_s) if xv_eff != 0.0 else Ps
        QL = Kq * xv_eff * math.sqrt(dp / Ps)
        pl_dot = (4.0 * beta_e / Vt) * (QL - Ap * v_s - Ct * pl_s)
        a_s = (Ap * pl_s - Bp * v_s) / m
        return np.array([v_s, a_s, pl_dot, xvd_s, xvdd], dtype=float)

    t_arr, r_arr, y_arr, err_arr = [], [], [], []
    for k in range(n_steps + 1):
        t = k * dt
        r_val = amp * math.sin(2.0 * math.pi * freq * t)
        if k % ctrl_steps == 0:
            err = r_val - state[0]
            integral = max(-0.4, min(0.4, integral + err * ts_ctrl))
            deriv = (err - prev_err) / ts_ctrl if k > 0 else 0.0
            prev_err = err
            u_raw = kp * err + ki * integral + kd * deriv
            if deadzone_comp > 0.0 and abs(u_raw) > 1e-4:
                u_raw = u_raw + math.copysign(deadzone_comp, u_raw)
            u_cmd = max(-1.0, min(1.0, u_raw))

            t_arr.append(round(t, 4))
            r_arr.append(r_val * 1000.0)
            y_arr.append(state[0] * 1000.0)
            err_arr.append((r_val - state[0]) * 1000.0)

        if k < n_steps:
            k1 = rhs(state, u_cmd)
            k2 = rhs(state + 0.5 * dt * k1, u_cmd)
            k3 = rhs(state + 0.5 * dt * k2, u_cmd)
            k4 = rhs(state + dt * k3, u_cmd)
            state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    err_np = np.array(err_arr)
    rmse_mm = float(np.sqrt(np.mean(err_np ** 2)))
    max_err_mm = float(np.max(np.abs(err_np)))
    return {
        "t": t_arr,
        "r_mm": r_arr,
        "y_mm": y_arr,
        "err_mm": err_arr,
        "metrics": {
            "rmseMm": round(rmse_mm, 3),
            "maxAbsErrorMm": round(max_err_mm, 3),
        },
    }


def main():
    base = Path(__file__).resolve().parent

    # Step comparison: Initial un-tuned PID vs LH Online-Tuned PID (+ dead-zone comp)
    step_untuned = simulate_step(kp=38.0, ki=4.0, kd=0.0, deadzone_comp=0.0)
    step_tuned = simulate_step(kp=26.0, ki=12.0, kd=0.35, deadzone_comp=0.038)

    # Sine tracking: Tuned PID without vs with dead-zone inverse compensation
    sine_nocomp = simulate_sine(kp=32.0, ki=10.0, kd=0.25, deadzone_comp=0.0)
    sine_comp = simulate_sine(kp=32.0, ki=10.0, kd=0.25, deadzone_comp=0.038)

    with open(base / "exp4_servo_step.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "ref_mm", "y_untuned_mm", "y_tuned_mm", "u_untuned", "u_tuned"])
        for i in range(len(step_tuned["t"])):
            w.writerow([
                step_tuned["t"][i], step_tuned["r_mm"][i],
                round(step_untuned["y_mm"][i], 4), round(step_tuned["y_mm"][i], 4),
                round(step_untuned["u"][i], 4), round(step_tuned["u"][i], 4),
            ])

    with open(base / "exp4_servo_sine.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "ref_mm", "y_nocomp_mm", "y_comp_mm", "err_nocomp_mm", "err_comp_mm"])
        for i in range(len(sine_comp["t"])):
            w.writerow([
                sine_comp["t"][i], round(sine_comp["r_mm"][i], 4),
                round(sine_nocomp["y_mm"][i], 4), round(sine_comp["y_mm"][i], 4),
                round(sine_nocomp["err_mm"][i], 4), round(sine_comp["err_mm"][i], 4),
            ])

    summary = {
        "step": {
            "untuned": {"kp": 38.0, "ki": 4.0, "kd": 0.0, "deadzoneComp": 0.0, **step_untuned["metrics"]},
            "tuned": {"kp": 26.0, "ki": 12.0, "kd": 0.35, "deadzoneComp": 0.038, **step_tuned["metrics"]},
        },
        "sine": {
            "withoutDeadzoneComp": {"kp": 32.0, "ki": 10.0, "kd": 0.25, "deadzoneComp": 0.0, **sine_nocomp["metrics"]},
            "withDeadzoneComp": {"kp": 32.0, "ki": 10.0, "kd": 0.25, "deadzoneComp": 0.038, **sine_comp["metrics"]},
        },
    }
    (base / "exp4_servo_sil_result.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
