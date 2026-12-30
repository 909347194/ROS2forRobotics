# -*- coding: utf-8 -*-
"""M01：二阶系统阶跃、一阶+纯延迟闭环、稳定/不稳定焦点相图。"""
import numpy as np
from scipy.signal import TransferFunction, step
import matplotlib.pyplot as plt
from sim_common import *

log = []
# ---------- 1) second-order step ----------
wn = 1.0
t = np.linspace(0, 30, 6000)
fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.7))
ax = style_axes(axes[0])
for i, z in enumerate([0.2, 0.5, 0.707, 1.0]):
    sys = TransferFunction([wn ** 2], [1, 2 * z * wn, wn ** 2])
    _, y = step(sys, T=t)
    ax.plot(t, y, color=PALETTE[i], label=f"$\\zeta$ = {z}")
    # metrics
    os_ = (y.max() - 1) * 100 if z < 1 else 0.0
    # 2% settling time
    idx = np.where(np.abs(y - 1) > 0.02)[0]
    ts = t[idx[-1] + 1] if len(idx) and idx[-1] + 1 < len(t) else float("nan")
    log.append(f"2nd-order zeta={z}: overshoot={os_:.1f}%, ts(2%)={ts:.2f}s")
ax.axhline(1.0, color=FAINT, lw=0.9, ls="--")
ax.set_xlim(0, 30); ax.set_ylim(-0.15, 1.75)
ax.set_xlabel("time [s]"); ax.set_ylabel("y(t)")
ax.set_title("(a) Second-order step response ($\\omega_n=1$)")
ax.legend(loc="lower right", ncol=2)
ax = style_axes(axes[1])
for i, z in enumerate([0.0, 0.15, 0.5, 1.0]):
    # phase portrait of x'' + 2 z x' + x = 0
    ax = axes[1]
for z, col in [(0.0, BLUE), (0.15, ORANGE), (0.5, GREEN)]:
    x, v = 1.0, 0.0
    dt = 0.005
    xs, vs = [], []
    for _ in range(1600):
        x, v = x + v * dt, v + (-2 * z * v - x) * dt
        xs.append(x); vs.append(v)
    axes[1].plot(xs, vs, color=col, label=f"$\\zeta$={z}")
axes[1].set_title("(b) Phase portrait: damped / unstable focus")
axes[1].set_xlabel("$x_1$"); axes[1].set_ylabel("$x_2$")
axes[1].legend(loc="upper right")
axes[1].set_xlim(-1.6, 1.6); axes[1].set_ylim(-1.6, 1.6)
save(fig, "m01_step_phase.png")

# ---------- 2) first-order + delay closed loop ----------
T = 0.5
Kp = 2.2
def sim_delay(tau, dt=0.002, T_end=10.0):
    n = int(T_end / dt); delay = int(round(tau / dt))
    x = 0.0
    hist = np.zeros(n + 1)
    y = np.zeros(n + 1)
    for k in range(n):
        yd = hist[k - delay] if k - delay >= 0 else 0.0
        u = 1.0 + Kp * (1.0 - yd)
        x = x + dt * (-x + u) / T
        hist[k + 1] = x; y[k + 1] = x
    return np.arange(n + 1) * dt, y

fig, ax = plt.subplots(figsize=(6.2, 3.5))
style_axes(ax)
for i, tau in enumerate([0.0, 0.1, 0.3, 0.5]):
    tt, yy = sim_delay(tau)
    ax.plot(tt, yy, color=PALETTE[i], label=f"$\\tau$={tau}s")
    os_ = (yy.max() - 1) * 100
    idx = np.where(np.abs(yy - 1) > 0.02)[0]
    ts = tt[idx[-1] + 1] if len(idx) and idx[-1] + 1 < len(tt) else float("nan")
    log.append(f"FO+delay Kp={Kp}, T={T}, tau={tau}: overshoot={os_:.1f}%, ts(2%)={ts:.2f}s, max={yy.max():.3f}")
ax.axhline(1.0, color=FAINT, lw=0.9, ls="--")
ax.set_xlim(0, 10); ax.set_ylim(0, 2.35)
ax.set_xlabel("time [s]"); ax.set_ylabel("y(t)")
ax.set_title("First-order loop with pure delay ($K_p=2.2$, $T=0.5$ s)")
ax.legend(loc="lower right", ncol=2)
save(fig, "m01_delay.png")
open("out_m01.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
