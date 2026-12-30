# -*- coding: utf-8 -*-
"""M05：LQR（DARE）与带约束 MPC 的横向纠偏对比。"""
import numpy as np
from scipy.linalg import solve_discrete_are
from scipy.optimize import minimize
import matplotlib.pyplot as plt
from sim_common import *

V, L, DT = 6.0, 2.6, 0.05
Ad = np.array([[1.0, V * DT], [0.0, 1.0]])
Bd = np.array([[0.5 * V / L * DT ** 2], [V / L * DT]])

def lqr(Q, R):
    P = solve_discrete_are(Ad, Bd, Q, np.array([[R]]))
    return np.asarray(np.linalg.inv(np.array([[R]]) + Bd.T @ P @ Bd) @ Bd.T @ P @ Ad).ravel()

def sim_lqr(K, T=4.0, x0=(1.0, 0.0)):
    x = np.array([x0[0], x0[1]], float); ts, ys, us = [], [], []
    for k in range(int(T / DT)):
        u = float(np.asarray(np.clip(-K @ x, -0.5, 0.5)).item())
        ts.append(k * DT); ys.append(x[0]); us.append(u)
        x = Ad @ x + Bd[:, 0] * u
    return np.array(ts), np.array(ys), np.array(us)

def mpc_solve(x0, Q, R, N=18, dmax=0.12, rate=0.04, u_prev=0.0):
    Sx = np.zeros((2 * N, 2)); Su = np.zeros((2 * N, N))
    Ak = np.eye(2)
    for i in range(N):
        Ak = Ad @ Ak
        Sx[2 * i:2 * i + 2] = Ak
        for j in range(i + 1):
            Su[2 * i:2 * i + 2, j] = np.linalg.matrix_power(Ad, i - j) @ Bd[:, 0]
    Qb = np.kron(np.eye(N), Q); Rb = np.kron(np.eye(N), np.array([[R]]))
    H = Su.T @ Qb @ Su + Rb; H = 0.5 * (H + H.T)
    f = Su.T @ Qb @ Sx @ x0
    def obj(u): return 0.5 * u @ H @ u + f @ u
    def jac(u): return H @ u + f
    cons = []
    for i in range(1, N):
        e = np.zeros(N); e[i] = 1; e[i - 1] = -1
        cons.append({"type": "ineq", "fun": lambda u, e=e: rate - e @ u, "jac": lambda u, e=e: -e})
        cons.append({"type": "ineq", "fun": lambda u, e=e: rate + e @ u, "jac": lambda u, e=e: e})
    e0 = np.zeros(N); e0[0] = 1
    cons.append({"type": "ineq", "fun": lambda u: rate - (e0 @ u - u_prev), "jac": lambda u: -e0})
    cons.append({"type": "ineq", "fun": lambda u: rate + (e0 @ u - u_prev), "jac": lambda u: e0})
    res = minimize(obj, np.zeros(N), jac=jac, bounds=[(-dmax, dmax)] * N,
                   constraints=cons, method="SLSQP", options={"ftol": 1e-9, "maxiter": 60})
    return float(res.x[0])

def sim_mpc(Q, R, T=4.0, x0=(1.0, 0.0)):
    x = np.array([x0[0], x0[1]], float); ts, ys, us = [], [], []; up = 0.0
    for k in range(int(T / DT)):
        u = mpc_solve(x, Q, R, u_prev=up); up = u
        ts.append(k * DT); ys.append(x[0]); us.append(u)
        x = Ad @ x + Bd[:, 0] * u
    return np.array(ts), np.array(ys), np.array(us)

log = []
fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.8))
Qsoft = np.diag([1.0, 0.5]); Rsoft = 60.0
Qhard = np.diag([60.0, 8.0]); Rhard = 1.0
cases = [("LQR  Q=diag(1,0.5), R=60", lqr(Qsoft, Rsoft), Qsoft, Rsoft, GREEN),
         ("LQR  Q=diag(60,8), R=1", lqr(Qhard, Rhard), Qhard, Rhard, ORANGE)]
for lab, K, Q, R, col in cases:
    t, y, u = sim_lqr(K)
    axes[0].plot(t, y, color=col, label=lab)
    axes[1].plot(t, u, color=col, label="LQR")
    log.append(f"{lab}: K=[{K[0]:.3f},{K[1]:.3f}], peak|e|={np.max(np.abs(y)):.3f}m, settle(2%)={t[np.where(np.abs(y)>0.02)[0][-1]]:.2f}s")
t, y, u = sim_mpc(Qhard, Rhard)
axes[0].plot(t, y, color=BLUE, ls="--", label="MPC  (|δ|≤0.12, |Δδ|≤0.04)")
axes[1].plot(t, u, color=BLUE, ls="--", label="MPC (constrained)")
log.append(f"MPC constrained: peak|e|={np.max(np.abs(y)):.3f}m, settle(2%)={t[np.where(np.abs(y)>0.02)[0][-1]]:.2f}s, peak|u|={np.max(np.abs(u)):.3f}rad")
ax = style_axes(axes[0]); ax.axhline(0, color=FAINT, lw=0.8)
ax.set_xlim(0, 4); ax.set_ylim(-0.1, 1.15); ax.set_xlabel("time [s]"); ax.set_ylabel("$e_y$ [m]")
ax.set_title("(a) Lateral error from 1 m initial offset (v = 6 m/s)")
ax.legend(loc="upper right", fontsize=8.5)
ax = style_axes(axes[1]); ax.axhline(0, color=FAINT, lw=0.8)
ax.set_xlim(0, 4); ax.set_ylim(-0.6, 0.3); ax.set_xlabel("time [s]"); ax.set_ylabel("steer δ [rad]")
ax.set_title("(b) Steering command")
ax.legend(loc="lower right", fontsize=8.5)
save(fig, "m05_lqr_mpc.png")
open("out_m05.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
