# -*- coding: utf-8 -*-
"""生成 P2 用的轮速日志与真值轨迹。

真值：差速底盘沿「圆角正方形」跑一圈（4 段直行 + 4 段 90° 转弯），回到起点。
日志：左右轮速各加 σ=0.015 m/s 的独立噪声；t∈[20,21) 右轮打滑 12%（这一段滤波器救不回来）。
真值另存一份，用来算 RMS 偏差。

轮距 L = 0.30 m（与真实差速底盘一致）。
用法：python3 gen_odom.py   # 写出 data/wheel_speeds.csv 与 data/truth.csv
"""
import math
import os
import random

L = 0.30
DT = 0.005           # 仿真步长 200 Hz
SAMPLE_EVERY = 10    # 日志 20 Hz

SEGMENTS = [         # (v m/s, w rad/s, 时长 s)
    (0.35, 0.0, 6.0),
    (0.20, math.pi / 3, 1.5),
    (0.35, 0.0, 6.0),
    (0.20, math.pi / 3, 1.5),
    (0.35, 0.0, 6.0),
    (0.20, math.pi / 3, 1.5),
    (0.35, 0.0, 6.0),
    (0.20, math.pi / 3, 1.5),
]


def main():
    rng = random.Random(20240613)
    x = y = th = 0.0
    t = 0.0
    log_rows, truth_rows = [], []

    for v, w, dur in SEGMENTS:
        n = int(round(dur / DT))
        for k in range(n):
            if k % SAMPLE_EVERY == 0:
                vl = v - w * L / 2.0
                vr = v + w * L / 2.0
                # 轮速噪声：左右独立，σ=0.015 m/s
                nl, nr = rng.gauss(0, 0.015), rng.gauss(0, 0.015)
                # t∈[20,21) 右轮打滑 12%
                slip = 0.12 if 20.0 <= t < 21.0 else 0.0
                log_rows.append((t, vl + nl, vr + nr - slip * vr))
                truth_rows.append((t, x, y, th))
            x += v * math.cos(th) * DT
            y += v * math.sin(th) * DT
            th += w * DT
            t += DT

    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "data"), exist_ok=True)
    with open(os.path.join(here, "data", "wheel_speeds.csv"), "w") as f:
        f.write("t,v_left,v_right\n")
        for r in log_rows:
            f.write(f"{r[0]:.2f},{r[1]:.5f},{r[2]:.5f}\n")
    with open(os.path.join(here, "data", "truth.csv"), "w") as f:
        f.write("t,x,y,yaw\n")
        for r in truth_rows:
            f.write(f"{r[0]:.2f},{r[1]:.5f},{r[2]:.5f},{r[3]:.5f}\n")
    print(f"wheel_speeds.csv {len(log_rows)} 行   truth.csv {len(truth_rows)} 行  "
          f"真值终点 ({x:.4f}, {y:.4f}, {th:.4f})")


if __name__ == "__main__":
    main()
