# -*- coding: utf-8 -*-
"""M02：位置伺服 PID 对比 + 执行器饱和/积分限幅 + 微分噪声。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

J, b, d = 0.35, 0.2, 0.5
DT = 0.002
T_END = 6.0

def sim(Kp, Ki, Kd, umax=99.0, aw=False, noise=0.0, filt=0.04, seed=0):
    n = int(T_END / DT)
    th = w = I = D = yp = 0.0
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 4))
    for k in range(n):
        meas = th + (rng.normal(0, noise) if noise > 0 else 0.0)
        e = 1.0 - meas
        raw_d = -(meas - yp) / DT if k > 0 else 0.0
        yp = meas
        D += DT / (filt + DT) * (raw_d - D)
        un = Kp * e + I + Kd * D
        u = max(-umax, min(umax, un))
        if (not aw) or (u == un) or (un * e < 0):
            I += Ki * e * DT
        w += DT * (u - b * w - d) / J
        th += DT * w
        out[k] = (th, u, I, D)
    return out

def metrics(a):
    th = a[:, 0]; n = len(th); t = np.arange(n) * DT
    os_ = max(0.0, (th.max() - 1.0) * 100.0)
    idx = np.where(np.abs(th - 1.0) > 0.02)[0]
    ts = t[idx[-1] + 1] if len(idx) and idx[-1] + 1 < n else float("nan")
    ss = float(np.mean(th[-int(0.5 / DT):]))
    return os_, ts, ss

log = []
t = np.arange(int(T_END / DT)) * DT

# (a) linear comparison
fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.65))
ax = style_axes(axes[0])
cases = [("P  ($K_p$=3.2)", (3.2, 0.0, 0.0), GREEN),
         ("PI ($K_i$=0.8)", (3.2, 0.8, 0.0), ORANGE),
         ("PID ($K_d$=1.5)", (3.2, 0.8, 1.5), BLUE)]
for lab, g, col in cases:
    a = sim(*g)
    ax.plot(t, a[:, 0], color=col, label=lab)
    os_, ts, ss = metrics(a)
    log.append(f"{lab.split('(')[0].strip()} K={g}: overshoot={os_:.1f}%, ts(2%)={ts:.2f}s, ss={ss:.3f}")
ax.axhline(1.0, color=FAINT, lw=0.9, ls="--")
ax.set_xlim(0, 6); ax.set_ylim(0, 1.85)
ax.set_xlabel("time [s]"); ax.set_ylabel(r"$\theta$ [rad]")
ax.set_title("(a) Linear plant: P / PI / PID")
ax.legend(loc="lower right")

# (b) saturation + anti-windup (same PID gains, aggressive Ki)
ax = style_axes(axes[1])
for aw, lab, col in [(False, "saturated, no anti-windup", ORANGE),
                     (True, "saturated + anti-windup", GREEN)]:
    a = sim(3.2, 1.8, 1.5, umax=1.2, aw=aw)
    ax.plot(t, a[:, 0], color=col, label=lab)
    ax.plot(t, a[:, 1] / 5.0 + 0.05, color=col, lw=1.0, ls=":", alpha=0.8)
    os_, ts, ss = metrics(a)
    log.append(f"SAT umax=1.2 aw={aw}: overshoot={os_:.1f}%, ts(2%)={ts:.2f}s, ss={ss:.3f}, I_end={a[-1,2]:.2f}")
ax.axhline(1.0, color=FAINT, lw=0.9, ls="--")
ax.set_xlim(0, 6); ax.set_ylim(0, 1.6)
ax.set_xlabel("time [s]"); ax.set_title("(b) Actuator limit 1.2 (dotted = u/5)")
ax.legend(loc="lower right")
save(fig, "m02_pid_step.png")

# (c) derivative noise
fig, ax = plt.subplots(figsize=(6.4, 3.3))
style_axes(ax)
x = np.arange(int(3.0 / DT)) * DT
for filt, lab, col in [(0.04, "filtered derivative  ($\\tau_f$=40 ms)", GREEN),
                       (0.0001, "raw difference  (no filter)", ORANGE)]:
    a = sim(3.2, 0.8, 1.5, noise=0.006, filt=filt)
    ax.plot(x, a[:len(x), 1], color=col, lw=1.2, label=lab)
    log.append(f"noise sigma=0.006 filt={filt}: u_std={a[:len(x),1].std():.3f}, u_range={np.ptp(a[:len(x),1]):.2f}")
ax.set_xlim(0, 3); ax.set_xlabel("time [s]"); ax.set_ylabel("u(t)")
ax.set_title("Derivative term amplifies measurement noise")
ax.legend(loc="upper right")
save(fig, "m02_noise.png")

open("out_m02.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
