# -*- coding: utf-8 -*-
"""M08：控制回路延迟对横向稳定性的影响（PD 车道保持）。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

V, L, DT, T = 5.0, 2.6, 0.01, 8.0
B = V ** 2 / L
KP, KD = 1.5, 0.6

def sim(delay_ms, dmax=0.5):
    n = round((delay_ms / 1000.0) / DT)
    y, yd = 1.0, 0.0
    ye, yde = [0.0] * n + [y], [0.0] * n + [yd]
    ts, ys, us = [], [], []
    for k in range(int(T / DT)):
        i = max(0, len(ye) - 1 - n)
        e, ed = ye[i], yde[i]
        u = float(np.clip(-(KP * e + KD * ed), -dmax, dmax))
        yd_new = yd + B * u * DT
        y = y + yd * DT; yd = yd_new
        ye.append(y); yde.append(yd)
        ts.append(k * DT); ys.append(y); us.append(u)
    return np.array(ts), np.array(ys), np.array(us)

log = []
fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.8))
for dl, col in [(0, GREEN), (100, TEAL), (200, BLUE), (300, ORANGE), (350, "#8C3B2E")]:
    t, y, u = sim(dl)
    axes[0].plot(t, y, color=col, lw=1.5, label=f"delay {dl} ms")
    axes[1].plot(t, u, color=col, lw=1.2)
    m = t > 1.0
    log.append(f"delay={dl} ms: max|e| after 1s={np.max(np.abs(y[m])):.2f} m, rms={np.sqrt(np.mean(y[m]**2)):.3f} m, peak|δ|={np.max(np.abs(u)):.2f} rad")
ax = style_axes(axes[0]); ax.axhline(0, color=FAINT, lw=0.8)
ax.set_xlim(0, 8); ax.set_ylim(-2.0, 2.0); ax.set_xlabel("time [s]"); ax.set_ylabel("lateral error $e_y$ [m]")
ax.set_title("(a) Lane-keeping response under loop delay"); ax.legend(fontsize=8.5, ncol=2)
ax = style_axes(axes[1]); ax.axhline(0, color=FAINT, lw=0.8)
ax.set_xlim(0, 8); ax.set_ylim(-0.65, 0.65); ax.set_xlabel("time [s]"); ax.set_ylabel("steering $\\delta$ [rad]")
ax.set_title("(b) Steering command (saturates at ±0.5 rad)")
save(fig, "m08_delay.png")
open("out_m08.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
