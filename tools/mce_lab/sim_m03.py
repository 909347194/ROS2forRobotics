# -*- coding: utf-8 -*-
"""M03：运动学小车沿正弦路径的误差反馈（速度调度极点配置）仿真。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

A, lam = 1.3, 2 * np.pi / 22.0
def path_x(x):
    return np.array([x, A * np.sin(lam * x)])
def path_heading(x):
    return np.arctan(A * lam * np.cos(lam * x))
def path_curv(x):
    yp = A * lam * np.cos(lam * x)
    ypp = -A * lam ** 2 * np.sin(lam * x)
    return ypp / (1 + yp ** 2) ** 1.5

def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi

xs_ref = np.linspace(0, 46, 4601)
pts = np.column_stack([xs_ref, A * np.sin(lam * xs_ref)])

def simulate(scale=1.0, v=2.5, dt=0.02, T=20.0):
    wn, zeta = 1.2 * np.sqrt(scale), 0.8
    ky = wn ** 2 / v
    kpsi = 2 * zeta * wn / v
    x, y = 0.0, 0.75
    th = path_heading(0.0) + 0.15
    px, py, ths, ds, t = [x], [y], [th], [], []
    idx = 0
    for k in range(int(T / dt)):
        # local projection search
        sub = pts[max(0, idx - 20): idx + 400]
        dist = np.hypot(sub[:, 0] - x, sub[:, 1] - y)
        j = int(np.argmin(dist))
        idx = max(0, idx - 20) + j
        xr, yr = pts[idx]
        psir = path_heading(xr)
        d = -(x - xr) * np.sin(psir) + (y - yr) * np.cos(psir)
        epsi = wrap(th - psir)
        wr = v * path_curv(xr)
        w = wr - ky * d - kpsi * epsi
        x += v * np.cos(th) * dt
        y += v * np.sin(th) * dt
        th = wrap(th + w * dt)
        px.append(x); py.append(y); ths.append(th); ds.append(d); t.append((k + 1) * dt)
    return (np.array(t), np.array(ds), np.array(px), np.array(py))

log = []
fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.8))
ax = style_axes(axes[0])
ax.plot(pts[:, 0], pts[:, 1], color=FAINT, lw=1.6, ls="--", label="reference path")
for i, sc in enumerate([0.3, 1.0, 2.5]):
    t, d, px, py = simulate(sc)
    ax.plot(px, py, color=PALETTE[i], lw=1.5, label=f"gain x{sc}")
    m = t > 2.0
    log.append(f"track gain x{sc}: max|e_y| after 2s={np.max(np.abs(d[m])):.3f}m, rms={np.sqrt(np.mean(d[m]**2)):.3f}m, final={d[-1]:+.4f}m")
    axes[1].plot(t, d, color=PALETTE[i], label=f"gain x{sc}")
ax.set_xlim(0, 42); ax.set_ylim(-2.2, 2.2)
ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]")
ax.set_title("(a) Trajectory (start offset 0.75 m)")
ax.legend(loc="upper right", fontsize=8.5)
ax = style_axes(axes[1])
ax.axhline(0, color=FAINT, lw=0.9)
ax.set_xlim(0, 20); ax.set_ylim(-0.9, 0.9)
ax.set_xlabel("time [s]"); ax.set_ylabel("$e_y$ [m]")
ax.set_title("(b) Cross-track error (pole placement)")
ax.legend(loc="upper right", fontsize=8.5)
save(fig, "m03_track.png")
open("out_m03.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
