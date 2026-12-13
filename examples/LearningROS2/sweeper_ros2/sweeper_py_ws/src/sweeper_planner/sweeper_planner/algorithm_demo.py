"""
Standalone algorithm demo (no ROS needed).
Runs all four algorithms on a fixed scenario and prints path stats.
Usage: ros2 run sweeper_planner algorithm_demo
   or: python3 algorithm_demo.py
"""
import math
import numpy as np
from sweeper_planner.algorithm import (AStarPlanner, BugPlanner,
                                       CoveragePlanner, DWAConfig, dwa_control)


def make_obstacles():
    return [(1.5, 1.0, 0.4), (2.5, 2.0, 0.5), (3.0, 0.0, 0.4)]


def demo_astar():
    ox = [o[0] for o in make_obstacles()] + [0, 5, 0, 5]
    oy = [o[1] for o in make_obstacles()] + [0, 0, 5, 5]
    planner = AStarPlanner(ox, oy, resolution=0.5, rr=0.3)
    rx, ry = planner.planning(0.5, 0.5, 4.5, 4.5)
    print(f"[A*]       waypoints={len(rx)}  start=({rx[0]:.1f},{ry[0]:.1f})  end=({rx[-1]:.1f},{ry[-1]:.1f})")
    return len(rx) > 1


def demo_bug():
    planner = BugPlanner((0.0, 0.0), (5.0, 3.0), make_obstacles(),
                         step=0.25, robot_radius=0.3)
    rx, ry = planner.planning()
    reached = math.hypot(rx[-1] - 5.0, ry[-1] - 3.0) < 0.5
    print(f"[Bug2]     waypoints={len(rx)}  reached_goal={reached}")
    return reached


def demo_dwa():
    cfg = DWAConfig(robot_radius=0.5, max_speed=1.0)
    x = np.array([0.0, 0.0, 0.0, 0.4, 0.0])  # 初速 0.4 m/s
    goal = np.array([4.0, 2.0])
    ob = np.array([[1.0, 1.0], [2.0, 1.5], [2.5, 0.5]])
    u, traj = dwa_control(x, cfg, goal, ob)
    print(f"[DWA]      v={u[0]:.3f} m/s  w={u[1]:.3f} rad/s  traj_points={len(traj)}")
    return abs(u[0]) > 0


def demo_coverage():
    planner = CoveragePlanner((0.0, 5.0, 0.0, 4.0), make_obstacles(),
                              resolution=0.5, robot_radius=0.3)
    rx, ry = planner.planning()
    length = planner.path_length(rx, ry)
    print(f"[Coverage] waypoints={len(rx)}  path_length={length:.1f} m")
    return len(rx) > 10


def main():
    print("=== PythonRobotics 四算法自测（无 ROS 依赖）===")
    results = [demo_astar(), demo_bug(), demo_dwa(), demo_coverage()]
    print(f"=== 通过 {sum(results)}/{len(results)} ===")


if __name__ == '__main__':
    main()
