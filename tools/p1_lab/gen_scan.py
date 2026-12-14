# -*- coding: utf-8 -*-
"""生成 P1 用的激光扫描日志（CSV）。

场景：8 m × 6 m 房间，右侧墙（x=8）上开一个 1.2 m 的门洞；
房间内有一个箱子和一根柱子。机器人沿 x 轴直线走 12 帧（10 Hz），朝向固定 0°。
每帧 360 束，-180°..179°，1° 一束。

真实感来自三处，都是真机日志里常见的：
  1. 门洞方向的束打不到东西，返回 inf（超出 range_max=8 m）；
  2. 少量掉线（约 1%）返回 0.0；
  3. 测距带 1 cm 高斯噪声。

用法：python3 gen_scan.py > data/scan_room.csv
"""
import math
import random

W, H = 8.0, 6.0
DOOR_Y0, DOOR_Y1 = 2.0, 3.2      # 右墙门洞
RANGE_MIN, RANGE_MAX = 0.12, 8.0

# 墙：四条边，右墙被门洞切成两段
WALLS = [
    ((0, 0), (W, 0)), ((W, 0), (W, DOOR_Y0)), ((W, DOOR_Y1), (W, H)),
    ((W, H), (0, H)), ((0, H), (0, 0)),
]
# 障碍：箱子（矩形）+ 柱子（圆）
BOXES = [((4.2, 4.0), (5.2, 4.6)), ((1.5, 4.1), (2.0, 4.7))]
CIRCLES = [((2.9, 1.3), 0.28)]


def ray_segment(px, py, dx, dy, a, b):
    """射线与线段求交，返回 t>0 的最小参数，无交返回 None。"""
    ax, ay = a
    bx, by = b
    ex, ey = bx - ax, by - ay
    den = dx * ey - dy * ex
    if abs(den) < 1e-12:
        return None
    t = ((ax - px) * ey - (ay - py) * ex) / den
    u = ((ax - px) * dy - (ay - py) * dx) / den
    if t > 1e-6 and 0.0 <= u <= 1.0:
        return t
    return None


def ray_circle(px, py, dx, dy, c, r):
    """射线与圆求交（圆心 c 半径 r），返回最近的正 t。"""
    cx, cy = c
    ox, oy = px - cx, py - cy
    b = ox * dx + oy * dy
    cc = ox * ox + oy * oy - r * r
    disc = b * b - cc
    if disc < 0:
        return None
    s = math.sqrt(disc)
    for t in (-b - s, -b + s):
        if t > 1e-6:
            return t
    return None


def cast(px, py, theta, rng):
    dx, dy = math.cos(theta), math.sin(theta)
    best = None
    for a, b in WALLS:
        t = ray_segment(px, py, dx, dy, a, b)
        if t is not None and (best is None or t < best):
            best = t
    for (x0, y0), (x1, y1) in BOXES:
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                     ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            t = ray_segment(px, py, dx, dy, a, b)
            if t is not None and (best is None or t < best):
                best = t
    for c, r in CIRCLES:
        t = ray_circle(px, py, dx, dy, c, r)
        if t is not None and (best is None or t < best):
            best = t
    if best is None or best > RANGE_MAX:
        return float("inf")
    r = best + rng.gauss(0.0, 0.01)
    if r < RANGE_MIN:
        return 0.0
    return r


def main():
    rng = random.Random(20240613)
    frames, beams = 12, 360
    print("frame,stamp,beam,angle_deg,range_m")
    for f in range(frames):
        px = 2.0 + 0.09 * f          # 沿 x 轴慢速前进
        py = 2.4
        stamp = f * 0.1
        for b in range(beams):
            ang = -180.0 + b
            r = cast(px, py, math.radians(ang), rng)
            if r != float("inf") and rng.random() < 0.01:   # 1% 掉线
                r = 0.0
            txt = "inf" if r == float("inf") else f"{r:.3f}"
            print(f"{f},{stamp:.1f},{b},{ang:.0f},{txt}")


if __name__ == "__main__":
    main()
