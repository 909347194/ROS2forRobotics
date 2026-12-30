# -*- coding: utf-8 -*-
"""v2 教学图解（白底工程笔记风）：字号按最终页面 ≥18pt 设计，所有图程序绘制。"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Arc, Circle, Rectangle, Ellipse
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec

BG="#FFFFFF"; INK="#1B2430"; SUB="#4B5B70"; NAVY="#14213D"; BLUE="#1D4ED8"
TEAL="#0F766E"; CORAL="#D9482B"; AMBER="#B45309"; FAINT="#6B7A90"
LINE="#D8E0EC"; WHITE="#FFFFFF"; GRID="#E6ECF4"; WASH="#EEF4FF"; WASH2="#EAF6F3"; WASH3="#FFF4E5"
FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
os.makedirs(FIG_DIR, exist_ok=True)
plt.rcParams.update({
    "font.family": "Noto Sans CJK SC",
    "font.size": 19,
    "axes.unicode_minus": False,
    "axes.titlesize": 20,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.labelsize": 19,
    "axes.labelcolor": INK,
    "axes.edgecolor": SUB,
    "axes.linewidth": 1.0,
    "xtick.color": SUB, "ytick.color": SUB,
    "xtick.labelsize": 18, "ytick.labelsize": 18,
    "legend.fontsize": 18, "legend.frameon": False,
    "lines.linewidth": 2.4,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
})

def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=200, facecolor=BG)
    plt.close(fig)
    print("saved", name)

def clean(ax, xlim=(0,1), ylim=(0,1), equal=False):
    ax.set_facecolor(BG); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    if equal: ax.set_aspect("equal")
    ax.axis("off")

def box(ax, x, y, w, h, title, sub=None, color=BLUE, fill=WASH, fs=19, sfs=17):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.022",
                                facecolor=fill, edgecolor=color, lw=1.8, zorder=2))
    if sub:
        ax.text(x+w/2, y+h*0.64, title, ha="center", va="center", fontsize=fs, color=color, fontweight="bold", zorder=3)
        ax.text(x+w/2, y+h*0.27, sub, ha="center", va="center", fontsize=sfs, color=INK, zorder=3)
    else:
        ax.text(x+w/2, y+h/2, title, ha="center", va="center", fontsize=fs, color=color, fontweight="bold", zorder=3)

def arr(ax, p1, p2, color=INK, lw=1.8, rad=0.0, ls="-", ms=14):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=ms, linewidth=lw,
                                 color=color, connectionstyle=f"arc3,rad={rad}", linestyle=ls, zorder=4))

def line(ax, xs, ys, color=INK, lw=1.6, ls="-", z=1):
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z)

def sumdot(ax, x, y, r=0.030, color=INK):
    ax.add_patch(Circle((x, y), r, facecolor=BG, edgecolor=color, lw=1.6, zorder=5))
    ax.plot([x-r*0.55, x+r*0.55], [y, y], color=color, lw=1.4, zorder=5)
    ax.plot([x, x], [y-r*0.55, y+r*0.55], color=color, lw=1.4, zorder=5)

def tag(ax, x, y, txt, color=SUB, fs=18, ha="center", va="center", weight="normal", rot=0):
    ax.text(x, y, txt, color=color, fontsize=fs, ha=ha, va=va, fontweight=weight, rotation=rot)

def style_ax(ax):
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(True, color=GRID, lw=0.9); ax.set_axisbelow(True)
    ax.tick_params(length=3)

def ptitle(ax, txt, x=0.012, y=0.98):
    ax.text(x, y, txt, transform=ax.transAxes, ha="left", va="top", fontsize=20, color=INK, fontweight="bold")

# ---------------- M01 loop ----------------
def v2_01_loop():
    fig, ax = plt.subplots(figsize=(12.8, 4.0)); clean(ax, xlim=(0, 1.24), ylim=(0, 1.0))
    y=0.55; h=0.25; cy=y+h/2
    tag(ax, 0.02, cy, "目标 r(t)", color=INK, fs=19, weight="bold", ha="left")
    arr(ax, (0.145, cy), (0.185, cy))
    sumdot(ax, 0.21, cy)
    tag(ax, 0.188, cy+0.12, "+", color=TEAL, fs=21)
    tag(ax, 0.235, cy-0.12, "−", color=CORAL, fs=21)
    arr(ax, (0.24, cy), (0.305, cy))
    box(ax, 0.315, y, 0.225, h, "控制器", "PID / LQR / MPC")
    arr(ax, (0.54, cy), (0.60, cy))
    sumdot(ax, 0.625, cy, r=0.027)
    arr(ax, (0.652, cy), (0.72, cy))
    box(ax, 0.73, y, 0.225, h, "被控对象", "车辆、电机", color=TEAL, fill=WASH2)
    arr(ax, (0.955, cy), (1.03, cy))
    tag(ax, 1.045, cy, "y(t)", color=INK, fs=19, weight="bold", ha="left")
    # disturbance
    arr(ax, (0.625, 0.84), (0.625, cy+0.03), color=CORAL)
    tag(ax, 0.65, 0.88, "扰动 d(t)：坡道、风、负载", color=CORAL, fs=18, ha="left")
    tag(ax, 0.607, cy+0.13, "+", color=CORAL, fs=21)
    # feedback
    line(ax, [1.00, 1.00, 0.21], [cy, 0.17, 0.17], color=SUB, lw=1.8)
    arr(ax, (0.21, 0.17), (0.21, cy-0.035), color=SUB, lw=1.8)
    tag(ax, 0.61, 0.10, "传感器 / 估计器：测到的 y 有噪声、有延迟", color=SUB, fs=18)
    tag(ax, 0.39, 0.36, "反馈：用测到的 y 和 r 比，决定下一步怎么改", color=BLUE, fs=19, weight="bold")
    save(fig, "v2_01_loop.png")

def v2_01_first():
    fig, ax = plt.subplots(figsize=(7.4, 4.15)); fig.subplots_adjust(left=0.17, right=0.97, top=0.84, bottom=0.22)
    style_ax(ax)
    t = np.linspace(0, 5.2, 500); y = 1-np.exp(-t)
    ax.plot(t, y, color=BLUE, lw=3.0)
    ax.axhline(1, color=FAINT, lw=1.3, ls="--")
    ax.plot([1], [1-np.exp(-1)], "o", color=CORAL, ms=9, zorder=5)
    ax.plot([1,1], [0,1-np.exp(-1)], color=CORAL, lw=1.4, ls=":")
    ax.annotate("t=T\n完成 63%", xy=(1, 0.63), xytext=(1.9, 0.40), fontsize=18, color=CORAL,
                arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.4))
    ax.plot([3], [1-np.exp(-3)], "o", color=TEAL, ms=9, zorder=5)
    ax.plot([3,3], [0,0.95], color=TEAL, lw=1.4, ls=":")
    ax.annotate("t=3T\n完成 95%", xy=(3, 0.95), xytext=(3.4, 0.55), fontsize=18, color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.4))
    ax.set_xlim(0,5.2); ax.set_ylim(0,1.12)
    ax.set_xlabel("时间 t（单位：时间常数 T）"); ax.set_ylabel("输出 y(t)")
    ax.set_title("一阶系统阶跃响应：T 越大，追得越慢")
    save(fig, "v2_01_first.png")

# ---------------- M01 zeta ----------------
def v2_01_zeta():
    from scipy.signal import TransferFunction, step
    fig, ax = plt.subplots(figsize=(7.4, 4.15)); fig.subplots_adjust(left=0.16, right=0.97, top=0.84, bottom=0.22)
    style_ax(ax)
    t = np.linspace(0, 14, 2000)
    cols = [CORAL, AMBER, TEAL, BLUE]
    for i, z in enumerate([0.2, 0.5, 0.707, 1.0]):
        _, y = step(TransferFunction([1], [1, 2*z, 1]), T=t)
        ax.plot(t, y, color=cols[i], lw=2.6, label=f"ζ={z:g}")
    ax.axhline(1, color=FAINT, lw=1.2, ls="--")
    ax.set_xlim(0,14); ax.set_ylim(-0.2, 1.95)
    ax.set_xlabel("时间 t / s"); ax.set_ylabel("输出 y(t)")
    ax.set_title("二阶系统：ζ 越小，超调越大、振荡越久（ωn=1）")
    ax.legend(loc="upper center", ncol=4, handlelength=1.0, columnspacing=0.7, bbox_to_anchor=(0.5, 1.0))
    save(fig, "v2_01_zeta.png")

# ---------------- M01 poles ----------------
def v2_01_poles():
    fig, ax = plt.subplots(figsize=(6.9, 4.15)); fig.subplots_adjust(left=0.06, right=0.96, top=0.85, bottom=0.16)
    clean(ax, xlim=(-1.25, 0.55), ylim=(-1.35, 1.35), equal=True)
    ax.add_patch(Rectangle((-1.25, -1.35), 1.25, 2.70, facecolor=WASH2, alpha=0.6, zorder=0))
    ax.axhline(0, color=SUB, lw=1.2); ax.axvline(0, color=SUB, lw=1.2)
    tag(ax, -1.20, 1.24, "稳定：左半平面", color=TEAL, fs=19, weight="bold", ha="left")
    tag(ax, 0.04, -0.72, "不稳定\n右半平面", color=CORAL, fs=18, ha="left")
    th = np.linspace(0, 2*np.pi, 300); ax.plot(np.cos(th), np.sin(th), color=LINE, lw=1.8)
    for z, c in [(0.2, CORAL), (0.5, AMBER), (0.707, TEAL)]:
        re, im = -z, np.sqrt(1-z*z)
        for sg in (1,-1):
            ax.plot(re, sg*im, "o", color=c, ms=10, zorder=5)
            ax.plot([0, re], [0, sg*im], color=c, lw=1.4, ls=(0,(4,2)))
    ax.plot(-1, 0, "o", color=BLUE, ms=10, zorder=5)
    ax.set_title("极点位置：决定系统稳不稳、抖不抖", fontsize=20, color=INK, pad=12)
    save(fig, "v2_01_poles.png")

def v2_01_delay():
    T=0.5; Kp=2.2; dt=0.002; T_end=10.0; n=int(T_end/dt)
    def sim(tau):
        x=0.0; hist=np.zeros(n+1); yy=np.zeros(n+1); d=int(round(tau/dt))
        for k in range(n):
            yd = hist[k-d] if k-d>=0 else 0.0
            u = 1.0 + Kp*(1.0-yd)
            x = x + dt*(-x+u)/T
            hist[k+1]=x; yy[k+1]=x
        return np.arange(n+1)*dt, yy
    fig, ax = plt.subplots(figsize=(7.4, 4.15)); fig.subplots_adjust(left=0.16, right=0.97, top=0.84, bottom=0.22)
    style_ax(ax)
    cols=[BLUE, TEAL, AMBER, CORAL]
    for i,tau in enumerate([0.0, 0.1, 0.3, 0.5]):
        tt,yy = sim(tau); ax.plot(tt, yy, color=cols[i], lw=2.4, label=f"延迟 {tau:g} s")
    ax.axhline(1, color=FAINT, lw=1.2, ls="--")
    ax.set_xlim(0,10); ax.set_ylim(0,3.7)
    ax.set_xlabel("时间 t / s"); ax.set_ylabel("输出 y(t)")
    ax.set_title("同一控制器：延迟越大，超调越大、振荡越久")
    ax.legend(loc="upper center", ncol=2, handlelength=1.0, columnspacing=0.8, bbox_to_anchor=(0.5, 1.0))
    save(fig, "v2_01_delay.png")


# ---------------- M02 PID roles ----------------
def v2_02_roles():
    fig = plt.figure(figsize=(12.8, 4.25))
    ax = fig.add_axes([0.075, 0.17, 0.47, 0.68]); style_ax(ax)
    t = np.linspace(0, 4.5, 600)
    e = 1.0 * np.exp(-0.72*t) * (np.cos(1.9*t) + 0.25*np.sin(1.9*t))
    ax.plot(t, e, color=INK, lw=3.0)
    ax.fill_between(t, 0, e, where=(t <= 1.55), color=WASH, alpha=0.95, zorder=0)
    ax.axhline(0, color=FAINT, lw=1.1, ls="--")
    ax.set_xlim(0, 4.3); ax.set_ylim(-0.58, 1.22)
    ax.set_xlabel("时间 t"); ax.set_ylabel("误差 e(t)")
    ax.set_title("同一条误差曲线：P/I/D 各看一个量")
    ax.annotate("高度 = P", xy=(0.08, 0.93), xytext=(0.55, 0.78),
                fontsize=18, color=BLUE, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.8))
    ax.annotate("面积 = I", xy=(1.25, 0.16), xytext=(1.75, -0.40),
                fontsize=18, color=TEAL, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.8))
    k0 = 1.05; eps=0.05
    ax.plot([k0-eps, k0+eps], [np.interp(k0-eps,t,e), np.interp(k0+eps,t,e)], color=CORAL, lw=5.0, solid_capstyle="round")
    ax.annotate("斜率 = D", xy=(k0+0.04, np.interp(k0,t,e)), xytext=(2.35, 0.72),
                fontsize=18, color=CORAL, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.8))
    ar = fig.add_axes([0.58, 0.06, 0.40, 0.88]); ar.axis("off"); ar.set_xlim(0,1); ar.set_ylim(0,1)
    ar.text(0.0, 0.93, "三者相加，就是 PID", fontsize=21, color=INK, fontweight="bold", va="center")
    rows = [("P", "比例：看现在", "Kp · e(t)", BLUE),
            ("I", "积分：看过去", "Ki · ∫e(t) dt", TEAL),
            ("D", "微分：看趋势", "Kd · de(t)/dt", CORAL)]
    y = 0.76
    for sym, role, term, col in rows:
        ar.text(0.02, y, sym, fontsize=25, color=col, fontweight="bold", va="center")
        ar.text(0.15, y+0.035, role, fontsize=19, color=INK, fontweight="bold", va="center")
        ar.text(0.15, y-0.055, term, fontsize=19, color=col, va="center")
        y -= 0.235
    ar.plot([0.0,0.95],[0.11,0.11], color=LINE, lw=1.4)
    ar.text(0.0, 0.015, "u = P + I + D", fontsize=21, color=NAVY, fontweight="bold", va="center")
    save(fig, "v2_02_roles.png")

def _pid_sim(Kp, Ki, Kd, umax=99.0, aw=False):
    J, b, d, DT, T_END = 0.35, 0.2, 0.5, 0.002, 6.0
    n = int(T_END/DT); th=w=I=D=yp=0.0
    out=np.zeros((n,4))
    for k in range(n):
        e = 1.0-th
        raw_d = -(th-yp)/DT if k>0 else 0.0; yp=th
        D += DT/(0.04+DT)*(raw_d-D)
        un = Kp*e + I + Kd*D
        u = max(-umax, min(umax, un))
        if (not aw) or (u == un) or (un*e < 0):
            I += Ki*e*DT
        w += DT*(u - b*w - d)/J; th += DT*w
        out[k]=(th,u,I,D)
    return out

# ---------------- M02 step ----------------
def v2_02_step():
    fig, ax = plt.subplots(figsize=(7.4, 4.15)); fig.subplots_adjust(left=0.16, right=0.97, top=0.84, bottom=0.22)
    style_ax(ax)
    t = np.arange(int(6.0/0.002))*0.002
    for (kp,ki,kd), lab, col in [((3.2,0,0),"P 比例",CORAL),((3.2,0.8,0),"PI 加积分",AMBER),((3.2,0.8,1.5),"PID 加微分",BLUE)]:
        a=_pid_sim(kp,ki,kd)
        ax.plot(t, a[:,0], color=col, lw=2.6, label=lab)
    ax.axhline(1.0, color=FAINT, lw=1.2, ls="--")
    ax.set_xlim(0,6); ax.set_ylim(0,2.45)
    ax.set_xlabel("时间 t / s"); ax.set_ylabel("位置 θ / rad")
    ax.set_title("同一个对象：P / PI / PID 的阶跃响应")
    ax.legend(loc="upper center", ncol=3, handlelength=0.9, columnspacing=0.5, bbox_to_anchor=(0.5,1.0))
    save(fig, "v2_02_step.png")

# ---------------- M02 cascade ----------------
def v2_02_cascade():
    fig, ax = plt.subplots(figsize=(12.8, 4.1)); clean(ax, xlim=(0,1.52), ylim=(0,1))
    y=0.46; h=0.25; cy=y+h/2
    tag(ax, 0.005, cy, "目标", color=INK, fs=18, weight="bold", ha="left")
    arr(ax, (0.075, cy), (0.135, cy))
    sumdot(ax, 0.16, cy)
    arr(ax, (0.19, cy), (0.255, cy))
    box(ax, 0.265, y, 0.21, h, "位置环 P", color=BLUE, fill=WASH)
    arr(ax, (0.475, cy), (0.575, cy))
    sumdot(ax, 0.60, cy, r=0.026)
    arr(ax, (0.626, cy), (0.695, cy))
    box(ax, 0.705, y, 0.225, h, "速度环 PI", color=TEAL, fill=WASH2)
    arr(ax, (0.93, cy), (1.005, cy))
    box(ax, 1.015, y, 0.21, h, "电机 / 车", color=TEAL, fill=WASH2)
    arr(ax, (1.225, cy), (1.305, cy))
    tag(ax, 1.32, cy, "位置", color=INK, fs=18, weight="bold", ha="left")
    # inner feedback
    line(ax, [1.28, 1.28, 0.60], [0.26, 0.26, 0.26], color=TEAL, lw=1.7)
    arr(ax, (0.60, 0.26), (0.60, cy-0.034), color=TEAL, lw=1.7)
    tag(ax, 0.93, 0.305, "速度反馈", color=TEAL, fs=18)
    # outer feedback
    line(ax, [1.28, 1.28, 0.16], [cy, 0.10, 0.10], color=SUB, lw=1.7)
    arr(ax, (0.16, 0.10), (0.16, cy-0.032), color=SUB, lw=1.7)
    tag(ax, 0.90, 0.145, "位置反馈", color=SUB, fs=18)
    # disturbance
    arr(ax, (1.12, 0.86), (1.12, y+h+0.02), color=CORAL)
    tag(ax, 1.14, 0.88, "负载扰动", color=CORAL, fs=18, ha="left")
    save(fig, "v2_02_cascade.png")

def v2_02_aw():
    fig, ax = plt.subplots(figsize=(7.2, 4.15)); fig.subplots_adjust(left=0.17, right=0.97, top=0.82, bottom=0.22)
    style_ax(ax)
    t = np.arange(int(6.0/0.002))*0.002
    for aw, lab, col in [(False,"不限幅（windup）",CORAL),(True,"抗饱和（clamp）",TEAL)]:
        a=_pid_sim(3.2,1.8,1.5,umax=1.2,aw=aw)
        ax.plot(t, a[:,2], color=col, lw=2.6, label=lab)
    ax.axhline(1.2, color=BLUE, lw=1.6, ls="--", label="执行器上限")
    ax.set_xlim(0,6); ax.set_ylim(0,3.0)
    ax.set_xlabel("时间 t / s"); ax.set_ylabel("积分项 I")
    ax.set_title("积分饱和：输出被限幅，积分还在涨")
    ax.legend(loc="upper left", handlelength=1.2)
    save(fig, "v2_02_aw.png")

# ---------------- M03 bicycle ----------------
def v2_03_bicycle():
    fig = plt.figure(figsize=(12.8, 4.15))
    ax = fig.add_axes([0.025, 0.06, 0.47, 0.88]); clean(ax, xlim=(0, 4.7), ylim=(0, 3.25))
    L=1.85; delta=np.deg2rad(26)
    rx, ry, cyy = 1.15, 0.80, 0.80
    fx = rx+L
    # car body
    ax.add_patch(FancyBboxPatch((rx-0.22, cyy-0.34), L+0.62, 0.68, boxstyle="round,pad=0.01,rounding_size=0.07",
                                facecolor=WASH, edgecolor=LINE, lw=1.6, zorder=1))
    ax.add_patch(FancyBboxPatch((rx+0.15, cyy-0.26), L-0.50, 0.52, boxstyle="round,pad=0.01,rounding_size=0.06",
                                facecolor=BG, edgecolor=SUB, lw=1.4, zorder=2))
    ax.plot([rx, fx], [cyy, cyy], color=INK, lw=2.2, zorder=4)
    for x in (rx, fx):
        ax.add_patch(Rectangle((x-0.08, cyy-0.21), 0.16, 0.42, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    ax.plot([fx-0.30*np.cos(delta), fx+0.30*np.cos(delta)], [cyy-0.30*np.sin(delta), cyy+0.30*np.sin(delta)],
            color=CORAL, lw=6, zorder=6, solid_capstyle="round")
    ax.plot([rx-0.10, fx+0.80], [cyy,cyy], color=SUB, lw=1.1, ls=(0,(5,3)), zorder=3)
    ax.plot([fx, fx+0.78*np.cos(delta)], [cyy, cyy+0.78*np.sin(delta)], color=CORAL, lw=1.4, ls=(0,(5,3)), zorder=3)
    ax.add_patch(Arc((fx,cyy), 1.42, 1.42, theta1=0, theta2=26, color=CORAL, lw=2.0, zorder=5))
    tag(ax, fx+0.82, cyy+0.33, "δ", color=CORAL, fs=22, weight="bold")
    # L dim
    ax.annotate("", xy=(rx, 0.22), xytext=(fx, 0.22), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.8))
    tag(ax, (rx+fx)/2, 0.02, "L：轴距", color=BLUE, fs=18, weight="bold")
    # turning center and radius
    ox, oy = rx, 2.80
    ax.plot(ox, oy, "o", color=TEAL, ms=9, zorder=6); tag(ax, ox+0.12, oy, "O 转弯中心", color=TEAL, fs=18, ha="left")
    ax.plot([ox, rx], [oy, cyy], color=TEAL, lw=1.5, ls=(0,(5,3)))
    ax.plot([ox, fx], [oy, cyy], color=TEAL, lw=1.1, ls=(0,(3,3)), alpha=0.7)
    tag(ax, ox+0.12, 1.95, "R = 1/κ", color=TEAL, fs=19, weight="bold", ha="left")
    tag(ax, rx, cyy+0.48, "后轴", color=NAVY, fs=18, weight="bold")
    tag(ax, fx, cyy+0.48, "前轴", color=NAVY, fs=18, weight="bold")
    # rear velocity
    arr(ax, (rx-0.62, cyy), (rx-0.20, cyy), color=BLUE)
    tag(ax, rx-0.42, cyy+0.18, "v", color=BLUE, fs=22, weight="bold")
    # right formulas
    ar = fig.add_axes([0.53, 0.06, 0.45, 0.88]); ar.axis("off"); ar.set_xlim(0,1); ar.set_ylim(0,1)
    ar.text(0.0, 0.94, "自行车模型：只关心后轴怎么走", fontsize=21, color=INK, fontweight="bold", va="center")
    rows=[("κ = tan δ / L", NAVY, 23, "bold"),("R = L / tan δ", NAVY, 23, "bold"),
          (r"$\dot{x}=v\,\cos\theta$", SUB, 20, "normal"),(r"$\dot{y}=v\,\sin\theta$", SUB, 20, "normal"),
          (r"$\dot{\theta}=v\,\tan\delta/L$", SUB, 20, "normal")]
    yy=0.77
    for txt,col,fs,w in rows:
        ar.text(0.0, yy, txt, fontsize=fs, color=col, fontweight=w, va="center")
        yy -= 0.13
    ar.plot([0,0.95],[0.19,0.19], color=LINE, lw=1.4)
    ar.text(0.0, 0.12, "符号：左转 δ > 0，κ > 0", fontsize=18, color=BLUE, va="center")
    ar.text(0.0, 0.035, "δ 越大 → 转弯半径越小、转得越急", fontsize=18, color=SUB, va="center")
    save(fig, "v2_03_bicycle.png")

def v2_03_frenet():
    fig, ax = plt.subplots(figsize=(12.8, 4.1)); fig.subplots_adjust(left=0.02, right=0.98, top=0.93, bottom=0.04)
    clean(ax, xlim=(0, 8.6), ylim=(-1.4, 1.9), equal=False)
    # reference path y = 0.45 sin(0.75x) + 0.2
    def f(x): return 0.45*np.sin(0.78*x)+0.15
    def df(x): return 0.45*0.78*np.cos(0.78*x)
    xs = np.linspace(0.3, 4.2, 200); ys = f(xs)
    ax.plot(xs, ys, color=SUB, lw=4.0, solid_capstyle="round", zorder=1)
    # choose s at xq=2.0
    xq=2.0; yq=f(xq); slope=df(xq); psiref=np.arctan(slope); tvec=np.array([np.cos(psiref), np.sin(psiref)])
    nvec=np.array([-np.sin(psiref), np.cos(psiref)])  # left normal
    # vehicle point at e_y=0.52 left of path
    ey=0.62; px=xq + nvec[0]*ey; py=yq + nvec[1]*ey
    # projection marker and normal
    ax.plot([xq],[yq],"o",color=BLUE,ms=9,zorder=7)
    ax.plot([xq,px],[yq,py],color=BLUE,lw=2.0,ls=(0,(4,3)),zorder=4)
    ax.annotate("", xy=(px,py), xytext=(xq,yq), arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.2))
    tag(ax, xq-0.14, (yq+py)/2, "e_y", color=BLUE, fs=21, weight="bold", ha="right")
    tag(ax, xq-0.03, yq-0.24, "Q(s)：投影点", color=BLUE, fs=18, ha="center")
    # tangent at Q
    ax.plot([xq-0.75*tvec[0], xq+0.95*tvec[0]], [yq-0.75*tvec[1], yq+0.95*tvec[1]], color=TEAL, lw=2.2, ls=(0,(5,3)), zorder=3)
    tag(ax, xq+0.95*tvec[0]+0.06, yq+0.95*tvec[1]+0.10, "路径切线", color=TEAL, fs=18, ha="left")
    # vehicle heading theta = psiref + epsi
    epsi=0.42; theta=psiref+epsi; hvec=np.array([np.cos(theta), np.sin(theta)])
    ax.add_patch(FancyBboxPatch((px-0.18, py-0.28), 0.60, 0.56, boxstyle="round,pad=0.01,rounding_size=0.06",
                                facecolor=WASH, edgecolor=INK, lw=1.6, zorder=5))
    # rear axle dot? just arrow from P
    ax.annotate("", xy=(px+hvec[0]*0.95, py+hvec[1]*0.95), xytext=(px,py), arrowprops=dict(arrowstyle="->", color=CORAL, lw=2.4))
    tag(ax, px+hvec[0]*0.98+0.04, py+hvec[1]*0.98+0.08, "θ：车头方向", color=CORAL, fs=19, weight="bold", ha="left")
    # parallel tangent at P for epsi: line from P along psiref
    ax.plot([px-0.55*tvec[0], px+0.85*tvec[0]], [py-0.55*tvec[1], py+0.85*tvec[1]], color=TEAL, lw=1.6, ls=(0,(3,3)), alpha=0.8)
    # arc between tangent at P and heading
    ax.add_patch(Arc((px,py), 1.35, 1.35, theta1=np.rad2deg(psiref), theta2=np.rad2deg(theta), color=CORAL, lw=2.0))
    midang=(psiref+theta)/2
    tag(ax, px+0.72, py-0.06, "e_ψ", color=CORAL, fs=20, weight="bold")
    tag(ax, px-0.05, py+0.40, "车辆 P", color=INK, fs=18, weight="bold", ha="center")
    # curvature label
    tag(ax, 0.45, -0.30, "参考路径", color=SUB, fs=18, ha="left")
    # right formulas
    tag(ax, 5.05, 1.68, "Frenet 误差：离多远、偏多少", color=INK, fs=20, weight="bold", ha="left")
    items=[("e_y：横向距离（左正）", BLUE),("e_ψ = θ − ψ_ref", CORAL),
           ("车头相对路径的偏角", CORAL),("左偏为正，右偏为负", SUB)]
    yy=1.28
    for txt,col in items:
        tag(ax, 5.05, yy, txt, color=col, fs=18, ha="left")
        yy -= 0.37
    ax.plot([5.05, 8.35], [-0.10,-0.10], color=LINE, lw=1.4)
    tag(ax, 5.05, -0.42, r"$\dot{e}_y \approx v\,e_\psi$", color=NAVY, fs=21, weight="bold", ha="left")
    tag(ax, 5.05, -0.82, r"$\dot{e}_\psi \approx v\,\tan\delta/L - v\,\kappa_{ref}$", color=NAVY, fs=21, weight="bold", ha="left")
    tag(ax, 5.05, -1.22, "下一讲：用这两个方程设计反馈", color=BLUE, fs=18, ha="left")
    save(fig, "v2_03_frenet.png")


# ---------------- M04 Pure Pursuit geometry ----------------
def v2_04_pp():
    fig = plt.figure(figsize=(12.8, 4.15))
    ax = fig.add_axes([0.02, 0.04, 0.48, 0.90]); clean(ax, xlim=(0, 5.2), ylim=(0, 4.65))
    def f(x): return 0.80 + 0.22*(x-1.0)**2
    xs=np.linspace(0.25,4.25,200); ax.plot(xs, f(xs), color=TEAL, lw=4.0, solid_capstyle="round")
    P=(1.0,0.80); G=(3.0,f(3.0))
    ax.plot([P[0]],[P[1]],"o",color=NAVY,ms=10,zorder=8)
    ax.plot([G[0]],[G[1]],"o",color=CORAL,ms=11,zorder=8)
    # chord
    ax.plot([P[0],G[0]],[P[1],G[1]], color=BLUE, lw=2.4, zorder=5)
    # heading line
    ax.plot([P[0]-0.35,P[0]+1.35],[P[1],P[1]], color=SUB, lw=1.3, ls=(0,(5,3)))
    # alpha arc
    alpha=np.arctan2(G[1]-P[1], G[0]-P[0]); rad=0.72
    ax.add_patch(Arc(P, 2*rad, 2*rad, theta1=0, theta2=np.rad2deg(alpha), color=CORAL, lw=2.0))
    tag(ax, 1.80, 0.58, "α", color=CORAL, fs=21, weight="bold")
    tag(ax, P[0]-0.05, 0.12, "P 后轴", color=NAVY, fs=18, weight="bold", ha="left")
    tag(ax, G[0]+0.12, G[1]+0.03, "G 前视点", color=CORAL, fs=18, weight="bold", ha="left")
    tag(ax, (P[0]+G[0])/2-0.55, (P[1]+G[1])/2+0.55, "l_d 弦长", color=BLUE, fs=19, weight="bold", ha="left")
    # car
    ax.add_patch(FancyBboxPatch((P[0]-0.30, P[1]-0.22), 0.72, 0.44, boxstyle="round,pad=0.01,rounding_size=0.08",
                                facecolor=WASH, edgecolor=NAVY, lw=1.8, zorder=6))
    # center O and radii
    l=np.hypot(G[0]-P[0], G[1]-P[1]); R=l/(2*np.sin(alpha))
    mx,my=(P[0]+G[0])/2,(P[1]+G[1])/2
    nvec=np.array([-(G[1]-P[1])/l, (G[0]-P[0])/l])
    h=np.sqrt(R*R-(l/2)**2); O=np.array([mx,my])+h*nvec
    ax.plot([O[0]],[O[1]],"o",color=TEAL,ms=9,zorder=8)
    ax.plot([O[0],P[0]],[O[1],P[1]], color=TEAL, lw=1.5, ls=(0,(5,3)))
    ax.plot([O[0],G[0]],[O[1],G[1]], color=TEAL, lw=1.5, ls=(0,(5,3)))
    tag(ax, O[0]-0.92, O[1]+0.05, "O 圆心", color=TEAL, fs=18, ha="left")
    tag(ax, 0.78, 2.00, "R", color=TEAL, fs=21, weight="bold")
    tag(ax, 0.35, 4.25, "盯住前方点 G", color=TEAL, fs=20, weight="bold", ha="left")
    # right panel
    ar=fig.add_axes([0.525,0.06,0.455,0.88]); ar.axis("off"); ar.set_xlim(0,1); ar.set_ylim(0,1)
    ar.text(0,0.94,"看几何：α 决定曲率",fontsize=21,color=INK,fontweight="bold",va="center")
    rows=[("α：车头方向与 PG 的夹角",CORAL,18,0.76),("l_d：P 到 G 的弦长",BLUE,18,0.63),
          ("κ = 2 sin α / l_d",NAVY,22,0.48),("δ = atan(κ L)",NAVY,22,0.31)]
    for txt,col,fs,yy in rows:
        ar.text(0,yy,txt,fontsize=fs,color=col,fontweight=("bold" if fs>=22 else "normal"),va="center")
    ar.plot([0,0.95],[0.22,0.22],color=LINE,lw=1.4)
    ar.text(0,0.14,"工程里：前视点按路径弧长取",fontsize=18,color=SUB,va="center")
    ar.text(0,0.03,"弦长 l_d 用实际两点的欧氏距离",fontsize=18,color=SUB,va="center")
    save(fig,"v2_04_pp.png")

# ---------------- M04 Stanley geometry ----------------
def v2_04_stanley():
    fig = plt.figure(figsize=(12.8, 4.15))
    ax = fig.add_axes([0.02,0.04,0.48,0.90]); clean(ax, xlim=(0,5.4), ylim=(0,3.25))
    def f(x): return 0.52 + 0.28*(x-1.0)
    xs=np.linspace(0.45,4.75,50); ax.plot(xs, f(xs), color=TEAL, lw=4.0, solid_capstyle="round")
    yc=1.70; rx=1.0; fx=2.65
    ax.add_patch(FancyBboxPatch((rx-0.48, yc-0.23), fx-rx+0.62, 0.46, boxstyle="round,pad=0.01,rounding_size=0.08",
                                facecolor=WASH, edgecolor=NAVY, lw=1.8, zorder=3))
    ax.plot([rx-0.70, fx+1.05],[yc,yc], color=SUB, lw=1.2, ls=(0,(5,3)), zorder=1)
    ax.plot([fx],[yc],"o",color=NAVY,ms=10,zorder=8)
    xq=fx; yq=f(xq)
    ax.plot([xq],[yq],"o",color=TEAL,ms=10,zorder=8)
    ax.plot([fx,fx],[yq,yc], color=BLUE, lw=2.4, zorder=5)
    ax.annotate("", xy=(fx,yc), xytext=(fx,yq), arrowprops=dict(arrowstyle="<->", color=BLUE, lw=2.0))
    tag(ax, fx-0.14, (yq+yc)/2, "e_f", color=BLUE, fs=21, weight="bold", ha="right")
    tag(ax, fx-0.95, yc+0.48, "P_f 前轴", color=NAVY, fs=18, weight="bold", ha="left")
    tag(ax, 0.58, 0.20, "参考路径", color=TEAL, fs=18, ha="left")
    slope=0.28; psi=np.arctan(slope)
    ax.plot([xq-0.95*np.cos(psi), xq+1.02*np.cos(psi)], [yq-0.95*np.sin(psi), yq+1.02*np.sin(psi)],
            color=TEAL, lw=2.0, ls=(0,(5,3)), zorder=4)
    tag(ax, xq+1.02, yq+1.02, "ψ_ref", color=TEAL, fs=19, weight="bold")
    ax.plot([fx-0.55, fx+0.95],[yc,yc], color=SUB, lw=1.2, ls=(0,(3,3)))
    ax.plot([fx, fx+0.95*np.cos(psi)], [yc, yc+0.95*np.sin(psi)], color=NAVY, lw=1.8)
    ax.add_patch(Arc((fx,yc), 1.55,1.55, theta1=0, theta2=np.rad2deg(psi), color=CORAL, lw=2.0))
    tag(ax, fx+0.86, yc-0.17, "e_ψ", color=CORAL, fs=20, weight="bold")
    tag(ax, 0.52, yc-0.58, "θ：车头方向", color=NAVY, fs=18, ha="left")
    ar=fig.add_axes([0.525,0.05,0.46,0.90]); ar.axis("off"); ar.set_xlim(0,1); ar.set_ylim(0,1)
    ar.text(0,0.95,"Stanley：两个误差，两个修正",fontsize=21,color=INK,fontweight="bold",va="center")
    ar.text(0,0.78,"δ = − e_ψ − atan( k e_f / (v+ε) )",fontsize=20,color=NAVY,fontweight="bold",va="center")
    ar.text(0,0.63,"e_f：前轴横向误差（左正）",fontsize=18,color=BLUE,va="center")
    ar.text(0,0.51,"e_ψ = θ − ψ_ref：车头相对路径偏角",fontsize=18,color=CORAL,va="center")
    ar.plot([0,0.95],[0.39,0.39],color=LINE,lw=1.4)
    ar.text(0,0.29,"k：拉回路径的强度",fontsize=18,color=SUB,va="center")
    ar.text(0,0.17,"v 越大，同样的 e_f 打角越小",fontsize=18,color=SUB,va="center")
    ar.text(0,0.05,"k_soft：避免低速时 atan 突变",fontsize=18,color=SUB,va="center")
    save(fig,"v2_04_stanley.png")

# ---------------- M05 MPC receding horizon ----------------
def v2_05_mpc():
    fig, ax = plt.subplots(figsize=(12.08, 4.0)); clean(ax, xlim=(0,1.26), ylim=(-0.08,1.13))
    W=0.15; H=0.17
    def row(x0,y,labels,fade=False,active=0):
        for i,lab in enumerate(labels):
            x=x0+i*(W+0.03)
            fc = WHITE if fade else (NAVY if i==active else BG)
            ec = LINE if fade else (NAVY if i==active else BLUE)
            ax.add_patch(FancyBboxPatch((x,y),W,H, boxstyle="round,pad=0.004,rounding_size=0.02",
                                        facecolor=fc, edgecolor=ec, lw=1.6))
            ax.text(x+W/2, y+H/2, lab, ha="center", va="center", fontsize=18,
                    color=(FAINT if fade else (WHITE if i==active else INK)), fontweight="bold")
        return x0
    x1=row(0.07,0.70,["k","k+1","k+2","k+3","k+4"],fade=False,active=0)
    ax.add_patch(FancyBboxPatch((0.05,0.665), 5*W+4*0.03+0.04, H+0.07,
                                boxstyle="round,pad=0.004,rounding_size=0.025", facecolor="none", edgecolor=CORAL, lw=2.0, ls=(0,(5,3))))
    tag(ax, 0.07, 1.04, "预测窗：往后看 N 步", color=CORAL, fs=20, weight="bold", ha="left")
    tag(ax, 0.07, 0.49, "只执行第一个 u_k；其余暂不执行", color=TEAL, fs=19, weight="bold", ha="left")
    arr(ax, (0.145, 0.66), (0.145, 0.565), color=TEAL, lw=1.8)
    x2=row(0.34,0.20,["k+1","k+2","k+3","k+4","k+5"],fade=True,active=0)
    tag(ax, 0.34, 0.04, "下一拍：窗口右移，重新优化", color=SUB, fs=19, ha="left")
    save(fig,"v2_05_mpc.png")

# ---------------- M06 Gaussian fusion ----------------
def v2_06_gauss():
    fig, ax = plt.subplots(figsize=(6.05, 3.55)); fig.subplots_adjust(left=0.13, right=0.97, top=0.82, bottom=0.22)
    style_ax(ax)
    x=np.linspace(2,18,600); mu1,s1=8.0,2.0; mu2,s2=11.0,1.0
    K=s1**2/(s1**2+s2**2); mup=mu1+K*(mu2-mu1); sp=np.sqrt((1-K)*s1**2)
    y1=np.exp(-0.5*((x-mu1)/s1)**2)/(s1*np.sqrt(2*np.pi))
    y2=np.exp(-0.5*((x-mu2)/s2)**2)/(s2*np.sqrt(2*np.pi))
    yp=np.exp(-0.5*((x-mup)/sp)**2)/(sp*np.sqrt(2*np.pi))
    ax.plot(x,y1,color=BLUE,lw=2.6,label="预测 N(8, 2²)")
    ax.plot(x,y2,color=TEAL,lw=2.6,label="量测 N(11, 1²)")
    ax.plot(x,yp,color=CORAL,lw=3.0,label="更新 N(10.4, 0.9²)")
    ax.fill_between(x,0,yp,color=WASH3,alpha=.6)
    ax.set_xlim(2,18); ax.set_ylim(0,1.18)
    ax.set_xlabel("位置 x / m"); ax.set_ylabel("概率密度")
    ax.set_title("两个高斯相乘：预测 + 修正 = 新估计")
    ax.legend(loc="upper left", fontsize=18, handlelength=1.0)
    save(fig,"v2_06_gauss.png")

# ---------------- M06 delay replay ----------------
def v2_06_delay():
    fig, ax = plt.subplots(figsize=(12.08, 3.85)); clean(ax, xlim=(0,1.10), ylim=(0,1.02))
    y0=0.70; x0=0.08; x1=1.05
    ax.plot([x0,x1],[y0,y0], color=SUB, lw=1.8)
    for ms in [0,100,200,300,400,500]:
        x=x0+(x1-x0)*ms/500
        ax.plot([x,x],[y0-0.03,y0+0.03], color=SUB, lw=1.4)
        tag(ax, x, y0-0.10, f"{ms} ms", color=SUB, fs=18)
    def tx(ms): return x0+(x1-x0)*ms/500
    xs, xa = tx(100), tx(300)
    ax.plot([xs],[y0],"o",color=BLUE,ms=12,zorder=8)
    ax.plot([xa],[y0],"o",color=CORAL,ms=12,zorder=8)
    tag(ax, xs, y0+0.29, "采样 100 ms：存下 (x,P)", color=BLUE, fs=18, weight="bold")
    tag(ax, xa, y0+0.29, "到达 300 ms", color=CORAL, fs=18, weight="bold")
    ax.annotate("", xy=(xa-0.01,y0+0.075), xytext=(xs+0.01,y0+0.075),
                arrowprops=dict(arrowstyle="<->", color=CORAL, lw=1.8))
    tag(ax, (xs+xa)/2, y0+0.135, "延迟 200 ms", color=CORAL, fs=19, weight="bold")
    # cached actions
    y2=0.32
    for i,ms in enumerate([100,200,300]):
        x=tx(ms)
        ax.plot([x],[y2],"s",color=TEAL,ms=11,zorder=6)
    tag(ax, 0.08, y2+0.14, "控制器缓存：状态快照 + 每一步的控制动作", color=TEAL, fs=18, ha="left")
    # boxes
    rw=0.34; rh=0.17; by=0.055
    ax.add_patch(FancyBboxPatch((0.10,by),rw,rh,boxstyle="round,pad=0.006,rounding_size=0.025",
                                facecolor=WASH, edgecolor=BLUE, lw=1.7))
    tag(ax, 0.10+rw/2, by+rh/2, "① 回到采样时刻更新", color=BLUE, fs=18, weight="bold")
    ax.add_patch(FancyBboxPatch((0.50,by),rw,rh,boxstyle="round,pad=0.006,rounding_size=0.025",
                                facecolor=WASH2, edgecolor=TEAL, lw=1.7))
    tag(ax, 0.50+rw/2, by+rh/2, "② 重放动作到当前", color=TEAL, fs=18, weight="bold")
    arr(ax, (0.445,by+rh/2), (0.495,by+rh/2), color=SUB, lw=1.6)
    tag(ax, 0.875, by+rh/2, "③ 输出当前估计", color=INK, fs=18, weight="bold", ha="left")
    arr(ax, (0.845,by+rh/2), (0.87,by+rh/2), color=SUB, lw=1.6)
    save(fig,"v2_06_delay.png")

# ---------------- M07 quintic ----------------
def v2_07_quintic():
    fig, axes = plt.subplots(1,3, figsize=(12.08, 3.40)); fig.subplots_adjust(left=0.075,right=0.985,top=0.80,bottom=0.22,wspace=0.32)
    T=4.0; t=np.linspace(0,T,500); tau=t/T
    s = 10*tau**3 - 15*tau**4 + 6*tau**5
    v = (30*tau**2 - 60*tau**3 + 30*tau**4)/T
    a = (60*tau - 180*tau**2 + 120*tau**3)/(T*T)
    for ax, y, col, title, unit in [
        (axes[0], s, BLUE, "位置 s(t)", "m"),
        (axes[1], v, TEAL, "速度 v(t)", "m/s"),
        (axes[2], a, CORAL, "加速度 a(t)", "m/s²")]:
        style_ax(ax); ax.plot(t,y,color=col,lw=3.0)
        ax.set_xlim(0,T); ax.set_xlabel("时间 t / s"); ax.set_title(title, pad=8)
        ax.tick_params(labelsize=18)
        ymax=max(np.max(np.abs(y)), 1e-6)
        ax.set_ylim(min(-0.12*ymax, np.min(y)-0.08*ymax), max(y)+0.28*ymax)
    axes[0].set_ylabel("s / m"); axes[1].set_ylabel("v / (m/s)"); axes[2].set_ylabel("a / (m/s²)")
    # annotate simple shapes
    save(fig,"v2_07_quintic.png")

# ---------------- M07 S-curve 7 segments ----------------
def v2_07_scurve():
    D=6.0; vmax=1.2; amax=1.0; jmax=4.0; dt=0.002
    tj=amax/jmax; ta=vmax/amax-tj
    def integrate(segs, a0=0.0, v0=0.0, t0=0.0, s0=0.0):
        ts=[t0]; vs=[v0]; accs=[a0]; a,v,s,t=a0,v0,s0,t0
        for J,T in segs:
            n=int(round(T/dt)); tt=np.linspace(0,T,n+1)
            for k in range(1,n+1):
                a += J*dt; v += a*dt; s += v*dt; t += dt
                ts.append(t); vs.append(v); accs.append(a)
        return np.array(ts),np.array(vs),np.array(accs),s
    t1,v1,a1,s_acc=integrate([(jmax,tj),(0,ta),(-jmax,tj)])
    tc=(D-2*s_acc)/vmax
    segs=[(jmax,tj),(0,ta),(-jmax,tj),(0,tc),(-jmax,tj),(0,ta),(jmax,tj)]
    t=[0]; v=[0]; acc=[0]; a=0.0; vt=0.0; bounds=[0.0]; colids=[]
    for i,(J,T) in enumerate(segs):
        n=int(round(T/dt)); tt=np.linspace(0,T,n+1)
        for k in range(1,n+1):
            a += J*dt; vt += a*dt
            t.append(t[-1]+dt); v.append(vt); acc.append(a); colids.append(i)
        bounds.append(bounds[-1]+T)
    t=np.array(t); v=np.array(v); acc=np.array(acc); colids=np.array(colids)
    cols=[CORAL,AMBER,TEAL,BLUE,TEAL,AMBER,CORAL]
    fig, (ax1,ax2)=plt.subplots(2,1, figsize=(12.08,4.15), gridspec_kw={"height_ratios":[1.3,1],"hspace":0.16})
    fig.subplots_adjust(left=0.07,right=0.985,top=0.86,bottom=0.19)
    style_ax(ax1); ax1.plot(t,v,color=NAVY,lw=3.2); ax1.set_xlim(0,t[-1]); ax1.set_ylim(-0.08,1.55)
    ax1.set_ylabel("速度 v"); ax1.set_title("七段 S 曲线：加速度连续、jerk 有界（D=6 m，vmax=1.2 m/s）", pad=8)
    for b in bounds[1:-1]: ax1.axvline(b, color=LINE, lw=1.0, ls=(0,(4,3)))
    ax1.tick_params(labelbottom=False)
    style_ax(ax2)
    for i in range(7):
        m=(t>=bounds[i]-1e-9)&(t<=bounds[i+1]+1e-9)
        ax2.plot(t[m],acc[m],color=cols[i],lw=3.2)
        mid=(bounds[i]+bounds[i+1])/2
        ax2.text(mid, 1.26, f"T{i+1}", ha="center", va="center", fontsize=18, color=cols[i], fontweight="bold")
    for b in bounds[1:-1]: ax2.axvline(b, color=LINE, lw=1.0, ls=(0,(4,3)))
    ax2.set_xlim(0,t[-1]); ax2.set_ylim(-1.45,1.45); ax2.set_xlabel("时间 t / s"); ax2.set_ylabel("加速度 a")
    save(fig,"v2_07_scurve.png")

# ---------------- M08 latency pipeline ----------------
def v2_08_latency():
    fig, ax = plt.subplots(figsize=(12.08, 3.95)); clean(ax, xlim=(0,1.42), ylim=(0.18,1.0))
    y=0.52; h=0.27; cy=y+h/2; W=0.265
    xs=[0.02,0.355,0.69,1.025]
    titles=["定位 / 感知","路径规划","控制器","执行器"]
    subs=["50 Hz · 20 ms","10 Hz · 100 ms","50 Hz · 20 ms","200 Hz · 5 ms"]
    cols=[TEAL,BLUE,BLUE,CORAL]; fills=[WASH2,WASH,WASH,WASH3]
    for x,tit,sub,col,fill in zip(xs,titles,subs,cols,fills):
        box(ax,x,y,W,h,tit,sub,color=col,fill=fill,fs=19,sfs=18)
    for i in range(3):
        arr(ax,(xs[i]+W+0.005,cy),(xs[i+1]-0.01,cy),lw=1.8)
    # output
    arr(ax,(xs[-1]+W+0.005,cy),(1.36,cy),lw=1.8)
    tag(ax,1.365,cy,"车辆",color=INK,fs=19,weight="bold",ha="left")
    # sensing
    line(ax,[1.30,1.30,0.145],[0.27,0.27,0.27],color=SUB,lw=1.8)
    arr(ax,(0.145,0.27),(0.145,y-0.02),color=SUB,lw=1.8)
    tag(ax,0.55,0.32,"传感器反馈：位置、速度、IMU（有噪声、带时间戳）",color=SUB,fs=18,ha="left")
    # top budget label
    tag(ax,0.02,0.93,"控制链延迟 = 感知 + 定位 + 规划 + 控制 + 执行（每一段都要记账）",color=INK,fs=19,weight="bold",ha="left")
    save(fig,"v2_08_latency.png")

# ---------------- M08 lane delay response ----------------
def v2_08_delay():
    V,L,DT,T=5.0,2.6,0.01,8.0; B=V**2/L; KP,KD=1.5,0.6
    def sim(delay_ms,dmax=0.5):
        n=round((delay_ms/1000.0)/DT); y,yd=1.0,0.0
        ye=[0.0]*n+[y]; yde=[0.0]*n+[yd]; ts=[]; ys=[]
        for k in range(int(T/DT)):
            i=max(0,len(ye)-1-n); e,ed=ye[i],yde[i]
            u=float(np.clip(-(KP*e+KD*ed),-dmax,dmax))
            yd_new=yd+B*u*DT; y=y+yd*DT; yd=yd_new
            ye.append(y); yde.append(yd); ts.append(k*DT); ys.append(y)
        return np.array(ts),np.array(ys)
    fig, ax=plt.subplots(figsize=(6.05,3.55)); fig.subplots_adjust(left=0.17,right=0.97,top=0.84,bottom=0.21)
    style_ax(ax)
    for dl,col in [(0,BLUE),(200,AMBER),(300,TEAL),(350,CORAL)]:
        t,y=sim(dl); ax.plot(t,y,color=col,lw=2.5,label=f"{dl} ms")
    ax.axhline(0,color=FAINT,lw=1.1,ls="--")
    ax.set_xlim(0,6.5); ax.set_ylim(-3.6,5.4)
    ax.set_xlabel("时间 t / s"); ax.set_ylabel("横向误差 e_y / m")
    ax.set_title("延迟越大，车道保持越难压住误差")
    ax.legend(loc="upper center", ncol=2, handlelength=0.9, columnspacing=0.6, bbox_to_anchor=(0.5,1.0), fontsize=18)
    save(fig,"v2_08_delay.png")

if __name__ == "__main__":
    v2_01_loop(); v2_01_first(); v2_01_zeta(); v2_01_poles(); v2_01_delay()
    v2_02_roles(); v2_02_step(); v2_02_cascade(); v2_02_aw()
    v2_03_bicycle(); v2_03_frenet()
    v2_04_pp(); v2_04_stanley(); v2_05_mpc()
    v2_06_gauss(); v2_06_delay()
    v2_07_quintic(); v2_07_scurve()
    v2_08_latency(); v2_08_delay()
