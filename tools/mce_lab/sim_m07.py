# -*- coding: utf-8 -*-
"""M07：梯形速度规划与 jerk-limited S 曲线对比。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

D, VMAX, AMAX, JMAX = 6.0, 1.2, 1.0, 4.0
DT = 0.002

def trap_profile():
    ta = VMAX / AMAX; sa = 0.5 * AMAX * ta ** 2
    tc = (D - 2 * sa) / VMAX; T = 2 * ta + tc
    t = np.arange(0, T + DT / 2, DT)
    a = np.where((t < ta), AMAX, np.where(t < ta + tc, 0.0, np.where(t < 2 * ta + tc, -AMAX, 0.0)))
    v = np.cumsum(a) * DT; s = np.cumsum(v) * DT
    return t, s, v, a, T

def scurve_profile():
    tj = AMAX / JMAX; ta = VMAX / AMAX - tj
    seg = [(JMAX, tj), (0.0, ta), (-JMAX, tj)]
    # integrate accel phase analytically
    a = v = s = 0.0; sa = 0.0
    for j, dur in seg:
        n = max(1, int(round(dur / DT)))
        for _ in range(n):
            a += j * DT; v += a * DT; s += v * DT; sa += 0
    # above loop leaves a==0, v==VMAX, s = distance of accel phase
    v = VMAX  # clean rounding
    tc = (D - 2 * s) / VMAX
    jerk_parts = [(JMAX, tj), (0.0, ta), (-JMAX, tj), (0.0, tc),
                  (-JMAX, tj), (0.0, ta), (JMAX, tj)]
    js = []
    for j, dur in jerk_parts:
        n = int(round(dur / DT)); js.extend([j] * n)
    jerk = np.array(js); n = len(jerk)
    a = np.cumsum(jerk) * DT; a -= np.linspace(0, a[-1], n) * (np.abs(np.linspace(0, 1, n)) > 0) if False else 0
    v = np.cumsum(a) * DT; s_ = np.cumsum(v) * DT
    t = np.arange(n) * DT
    # scale tiny numeric drift at end
    return t, s_, v, a, jerk

t1, s1, v1, a1, T1 = trap_profile()
t2, s2, v2, a2, j2 = scurve_profile()
log = [f"Trapezoid: T={T1:.2f}s, peak accel={AMAX:.1f} m/s^2, accel jumps at t={VMAX/AMAX:.2f}s & {T1-VMAX/AMAX:.2f}s",
       f"S-curve: T={t2[-1]:.2f}s, peak accel={np.max(np.abs(a2)):.2f} m/s^2, peak jerk={np.max(np.abs(j2)):.1f} m/s^3, end s={s2[-1]:.2f}m"]
fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.5))
ax = style_axes(axes[0])
ax.plot(t1, s1, color=ORANGE, label="Trapezoid")
ax.plot(t2, s2, color=GREEN, label="S-curve (jerk-limited)")
ax.set_xlabel("time [s]"); ax.set_ylabel("arc length $s$ [m]"); ax.set_title("(a) Distance profile")
ax.legend(fontsize=8.6)
ax = style_axes(axes[1])
ax.plot(t1, v1, color=ORANGE, label="Trapezoid")
ax.plot(t2, v2, color=GREEN, label="S-curve")
ax.fill_between(t2, 0, v2, color=GREEN, alpha=0.07)
ax.set_xlabel("time [s]"); ax.set_ylabel("speed $v$ [m/s]"); ax.set_title("(b) Speed profile")
ax = style_axes(axes[2])
ax.plot(t1, a1, color=ORANGE, label="Trapezoid (discontinuous)")
ax.plot(t2, a2, color=GREEN, label="S-curve (continuous)")
ax.set_xlabel("time [s]"); ax.set_ylabel("accel $a$ [m/s$^2$]"); ax.set_title("(c) Acceleration")
ax.legend(fontsize=8.4, loc="lower right")
save(fig, "m07_speed_plan.png")
open("out_m07.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
