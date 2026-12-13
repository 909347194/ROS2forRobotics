"""E20 实测三：本项目覆盖规划的单次耗时（Python 侧）

复现第 19 页那两个数字：planning() ≈ 20 ms、service_metrics() ≈ 90 ms。
场景是合成的 8.4 m × 8.4 m 房间（四面墙 + 两个家具箱），不是真实地图 ——
所以数字反映的是「同规模房间下这套实现的开销量级」，不是某个具体户型。

注意：本仓库（课件仓库）不内置 sweeper_ros2 工程，需要把路径指过来：

    SWEEPER_WS=/path/to/sweeper_py_ws/src/sweeper_planner python3 planning_timing.py
    python3 planning_timing.py /path/to/sweeper_py_ws/src/sweeper_planner

指向的目录里应当有 sweeper_planner/algorithm/coverage_grid.py。
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_WS = os.path.abspath(os.path.join(
    HERE, "..", "..", "examples", "LearningROS2", "sweeper_ros2",
    "sweeper_py_ws", "src", "sweeper_planner"))


def resolve_ws():
    cand = [a for a in sys.argv[1:] if not a.startswith("-")]
    if os.environ.get("SWEEPER_WS"):
        cand.insert(0, os.environ["SWEEPER_WS"])
    cand.append(DEFAULT_WS)
    for p in cand:
        if os.path.isfile(os.path.join(p, "sweeper_planner", "algorithm", "coverage_grid.py")):
            return p
    print("找不到 sweeper_planner/algorithm/coverage_grid.py。\\n"
          "请用 SWEEPER_WS=<sweeper_py_ws>/src/sweeper_planner 指定工程路径。")
    sys.exit(1)


sys.path.insert(0, resolve_ws())

from sweeper_planner.algorithm.coverage_grid import GridCoveragePlanner  # noqa: E402


def make_room(n=168):
    """168 × 168 栅格 = 8.4 m；四面 2 格外墙 + 两个家具箱。"""
    g = np.zeros((n, n), dtype=np.uint8)
    g[0:2, :] = 1
    g[-2:, :] = 1
    g[:, 0:2] = 1
    g[:, -2:] = 1
    g[40:60, 60:80] = 1
    g[110:126, 95:120] = 1
    return g


def timed(fn, repeats=5):
    vals = []
    for _ in range(repeats):
        t = time.perf_counter()
        out = fn()
        vals.append((time.perf_counter() - t) * 1e3)
    return out, vals


def main():
    g = make_room()
    print("=== E20 实测：覆盖规划的单次耗时（Python 单线程）===")
    print("    场景：8.4 m 房间 / 5 cm 栅格 / robot_radius 0.1745")
    for sweep in (0.40, 0.30):
        p = GridCoveragePlanner(g, 0.05, (0.0, 0.0), robot_radius=0.1745,
                                point_spacing=0.35, sweep_resolution=sweep)
        p.planning((0.3, 0.3))                 # 预热（一次性的内部缓存）
        (xs, ys), t_plan = timed(lambda: p.planning((0.3, 0.3)))
        m, t_met = timed(lambda: p.service_metrics(xs, ys))
        print(f"  sweep={sweep:.2f}  点 {len(xs):4d}  路径 {p.path_length(xs, ys):6.1f} m  "
              f"planning 中位 {np.median(t_plan):5.1f} ms  "
              f"service_metrics 中位 {np.median(t_met):5.1f} ms  "
              f"覆盖 {m['coverage'] * 100:.1f}%")
    print()
    print("  读法：一次规划 ≈ 0.4 个 50 ms 控制预算；规划 + 指标复算 ≈ 2.2 个周期。")


if __name__ == "__main__":
    main()
