# -*- coding: utf-8 -*-
"""M04：Pure Pursuit 与 Stanley 在同一正弦路径上的对比。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

A, lam, L_WB, V = 1.6, 2 * np.pi / 24.0, 2.6, 3.0
def ypath(x): return A * np.sin(lam * x)
def heading(x): return np.arctan(A * lam * np.cos(lam * x))
def x_at_s(s):
    xs = np.linspace(0, 46, 4601)
    ds = np.hypot(np.diff(xs), np.diff(ypath(xs)))
    ss = np.concatenate([[0], np.cumsum(ds)])
    return np.interp(s, ss, xs)
def curv(x):
    yp = A * lam * np.cos(lam * x)
    ypp = -A * lam ** 2 * np.sin(lam * x)
    return ypp / (1 + yp ** 2) ** 1.5

def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi

XS = np.linspace(0, 46, 4601)
PTS = np.column_stack([XS, ypath(XS)])
S = np.concatenate([[0], np.cumsum(np.hypot(np.diff(XS), np.diff(ypath(XS))))])

def nearest_idx(x, y, idx, span=500):
    a = max(0, idx - 30); b = min(len(PTS), idx + span)
    d = np.hypot(PTS[a:b, 0] - x, PTS[a:b, 1] - y)
    return a + int(np.argmin(d))

def cross_track(x, y, i):
    xr, yr = PTS[i]; psir = heading(xr)
    return -(x - xr) * np.sin(psir) + (y - yr) * np.cos(psir)

def simulate_pp(Ld, dt=0.02, T=13.5):
    x, y = 0.0, 0.65; th = heading(0.0); idx = 0
    tx_, ty_, err = [], [], []
    for k in range(int(T / dt)):
        idx = nearest_idx(x, y, idx, 300)
        # project onto path to get current s
        xr, yr = PTS[idx]
        s_now = S[idx] + (x - xr) * np.cos(heading(xr)) + (y - yr) * np.sin(heading(xr))
        st = np.clip(s_now + Ld, 0, S[-1])
        xt = np.interp(st, S, PTS[:, 0]); yt = np.interp(st, S, PTS[:, 1])
        alpha = wrap(np.arctan2(yt - y, xt - x) - th)
        ld = np.hypot(xt - x, yt - y)          # 实际弦长（前视距离按弧长取点）
        kappa = 2 * np.sin(alpha) / max(ld, 1e-6)
        delta = np.clip(np.arctan(kappa * L_WB), -0.6, 0.6)
        x += V * np.cos(th) * dt; y += V * np.sin(th) * dt
        th = wrap(th + V * np.tan(delta) / L_WB * dt)
        tx_.append(x); ty_.append(y); err.append(cross_track(x, y, idx))
    return np.array(tx_), np.array(ty_), np.array(err)

def simulate_stanley(k_gain, dt=0.02, T=13.5):
    x, y = 0.0, 0.65; th = heading(0.0); idx = 0
    tx_, ty_, err = [], [], []
    for k in range(int(T / dt)):
        pf_x = x + L_WB * np.cos(th); pf_y = y + L_WB * np.sin(th)
        idx = nearest_idx(pf_x, pf_y, idx, 300)
        xr, yr = PTS[idx]; psir = heading(xr)
        e_f = cross_track(pf_x, pf_y, idx)
        e_psi = wrap(th - psir)                # 车辆航向相对参考：左偏为正
        delta = np.clip(-e_psi - np.arctan(k_gain * e_f / (V + 0.1)), -0.6, 0.6)
        x += V * np.cos(th) * dt; y += V * np.sin(th) * dt
        th = wrap(th + V * np.tan(delta) / L_WB * dt)
        # 记录前轴（控制点）轨迹与误差
        tx_.append(pf_x); ty_.append(pf_y); err.append(cross_track(pf_x, pf_y, idx))
    return np.array(tx_), np.array(ty_), np.array(err)

log = []
fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.8))
ax = style_axes(axes[0])
ax.plot(PTS[:, 0], PTS[:, 1], color=FAINT, lw=1.5, ls="--", label="reference path")
cases = [("PP  Ld=1.5 m (rear axle)", lambda: simulate_pp(1.5), GREEN),
         ("PP  Ld=3.0 m (rear axle)", lambda: simulate_pp(3.0), TEAL),
         ("Stanley k=2 (front axle)", lambda: simulate_stanley(2.0), ORANGE),
         ("Stanley k=6 (front axle)", lambda: simulate_stanley(6.0), BLUE)]
for lab, fn, col in cases:
    px, py, err = fn()
    ax.plot(px, py, color=col, lw=1.4, label=lab)
    n = len(err); dt = 0.02; t = np.arange(n) * dt
    m = t > 2.0
    log.append(f"{lab}: max|e_y| after 2s={np.max(np.abs(err[m])):.3f}m, rms={np.sqrt(np.mean(err[m]**2)):.3f}m")
    axes[1].plot(t, err, color=col, label=lab)
ax.set_xlim(0, 42); ax.set_ylim(-2.6, 2.6)
ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]")
ax.set_title("(a) Control-point trajectory (v = 3 m/s)")
ax.legend(loc="upper right", fontsize=8.5)
ax = style_axes(axes[1])
ax.axhline(0, color=FAINT, lw=0.9)
ax.set_xlim(0, 13.5); ax.set_ylim(-0.9, 0.9)
ax.set_xlabel("time [s]"); ax.set_ylabel("$e_y$ [m]")
ax.set_title("(b) Cross-track error")
ax.legend(loc="upper right", fontsize=8.5)
save(fig, "m04_pp_stanley.png")
open("out_m04.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
