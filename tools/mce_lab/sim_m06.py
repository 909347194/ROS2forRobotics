# -*- coding: utf-8 -*-
"""M06：匀速模型 Kalman 滤波、Q/R 整定与测量延迟影响。"""
import numpy as np
import matplotlib.pyplot as plt
from sim_common import *

rng = np.random.default_rng(7)
DT, T = 0.1, 12.0
N = int(T / DT); t = np.arange(N) * DT
def ptrue(tt): return 2.0 * tt + 0.8 * np.sin(0.5 * tt)
def vtrue(tt): return 2.0 + 0.4 * np.cos(0.5 * tt)
P = ptrue(t); Vt = vtrue(t)
R_MEAS = 0.8 ** 2
Z = P + rng.normal(0, 0.8, N)

F = np.array([[1.0, DT], [0.0, 1.0]])
H = np.array([[1.0, 0.0]])

def kf(z, q, r, delay=0):
    X = np.zeros((N, 2)); X[0] = [z[max(0, 0 - delay)], 0.0]
    Pk = np.eye(2) * 1.0
    Q = np.diag([q, q * 0.25]) * 1.0
    out = []
    for k in range(N):
        if k > 0:
            X[k] = F @ X[k - 1]
            Pk = F @ Pk @ F.T + Q
        zk = z[max(0, k - delay)]
        S = float(H @ Pk @ H.T + r)
        K = Pk @ H.T / S
        X[k] = X[k] + (K * (zk - H @ X[k])).ravel()
        Pk = (np.eye(2) - K @ H) @ Pk
        out.append(X[k].copy())
    return np.array(out)

X = kf(Z, 0.05, R_MEAS)
log = []
m = t > 1.0
rmse_tuned = np.sqrt(np.mean((X[m, 0] - P[m]) ** 2))
rmse_raw = np.sqrt(np.mean((Z[m] - P[m]) ** 2))
log.append(f"raw measurement RMSE={rmse_raw:.3f} m; KF tuned RMSE={rmse_tuned:.3f} m")
for q in [0.005, 0.05, 0.5]:
    Xq = kf(Z, q, R_MEAS)
    e = np.sqrt(np.mean((Xq[m, 0] - P[m]) ** 2))
    log.append(f"Q={q}: pos RMSE={e:.3f} m, vel RMSE={np.sqrt(np.mean((Xq[m,1]-Vt[m])**2)):.3f} m/s")
for dl in [0, 1, 2, 3, 5]:
    Xd = kf(Z, 0.05, R_MEAS, delay=dl)
    log.append(f"delay={dl*DT*1000:.0f} ms: pos RMSE={np.sqrt(np.mean((Xd[m,0]-P[m])**2)):.3f} m")

fig, axes = plt.subplots(1, 3, figsize=(13.2, 3.5))
ax = style_axes(axes[0])
ax.plot(t, P, color=FAINT, lw=1.3, ls="--", label="truth $p$")
ax.scatter(t[::3], Z[::3], s=7, color=ORANGE, alpha=0.45, label="measurement $z$")
ax.plot(t, X[:, 0], color=GREEN, lw=1.8, label="KF estimate")
ax.set_xlim(0, 6); ax.set_xlabel("time [s]"); ax.set_ylabel("position [m]")
ax.set_title("(a) KF fuses noisy position"); ax.legend(fontsize=8.2, loc="upper left")

ax = style_axes(axes[1])
qs = [0.005, 0.05, 0.5]; labs = ["$Q$ too small", "$Q$ tuned", "$Q$ too large"]
vals = [np.sqrt(np.mean((kf(Z, q, R_MEAS)[m, 0] - P[m]) ** 2)) for q in qs]
bars = ax.bar(range(3), vals, width=0.58, color=[FAINT, GREEN, ORANGE], alpha=0.9)
for b, v in zip(bars, vals): ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels(labs, fontsize=8.8)
ax.set_ylim(0, max(vals) * 1.25); ax.set_ylabel("position RMSE [m]")
ax.set_title("(b) Process noise $Q$ tuning")

ax = style_axes(axes[2])
ds = [0, 1, 2, 3, 5]; xl = [f"{d*DT*1000:.0f}" for d in ds]
vals = [np.sqrt(np.mean((kf(Z, 0.05, R_MEAS, delay=d)[m, 0] - P[m]) ** 2)) for d in ds]
ax.plot(range(len(ds)), vals, marker="o", color=BLUE)
for i, v in enumerate(vals): ax.text(i, v + 0.05, f"{v:.2f}", ha="center", fontsize=8.8)
ax.set_xticks(range(len(ds))); ax.set_xticklabels(xl)
ax.set_xlabel("measurement delay [ms]"); ax.set_ylabel("position RMSE [m]")
ax.set_title("(c) Stale measurement degrades track")
save(fig, "m06_kalman.png")
open("out_m06.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
