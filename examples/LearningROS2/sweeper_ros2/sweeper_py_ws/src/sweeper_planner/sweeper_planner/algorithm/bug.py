"""
Bug-family path planning (Bug2 algorithm), grid-based.
参考 PythonRobotics/PathPlanning/BugPlanning/bug.py 的 Bug 思想，重写为更清晰的
连续坐标 + 障碍集合版本，实现 Bug2 的 M-line 策略：
  1) 沿 M-line（start->goal 直线）前进；
  2) 撞到障碍则切换到绕障模式，沿障碍边界行走；
  3) 当重新回到 M-line 且更接近目标时，离开障碍继续沿 M-line。
"""
import math


class BugPlanner:
    def __init__(self, start, goal, obstacles, step=0.5, robot_radius=0.3):
        """
        start, goal : (x, y)
        obstacles   : [(x, y, radius), ...] 圆形障碍
        step        : 每步移动距离 [m]
        """
        self.start = tuple(start)
        self.goal = tuple(goal)
        self.obstacles = obstacles
        self.step = step
        self.robot_radius = robot_radius

    def _in_free(self, p):
        for (ox, oy, r) in self.obstacles:
            if math.hypot(p[0] - ox, p[1] - oy) <= r + self.robot_radius:
                return False
        return True

    def _dist_to_goal(self, p):
        return math.hypot(p[0] - self.goal[0], p[1] - self.goal[1])

    def _on_m_line(self, p, tol=0.6):
        """点到 M-line (start->goal) 的垂距"""
        sx, sy = self.start
        gx, gy = self.goal
        dx, dy = gx - sx, gy - sy
        seg2 = dx * dx + dy * dy
        if seg2 == 0:
            return math.hypot(p[0] - sx, p[1] - sy) < tol
        t = max(0.0, min(1.0, ((p[0] - sx) * dx + (p[1] - sy) * dy) / seg2))
        px, py = sx + t * dx, sy + t * dy
        return math.hypot(p[0] - px, p[1] - py) <= tol

    def planning(self, max_iter=3000):
        path = [self.start]
        p = self.start
        hit_point = None          # 撞障点（离开条件要回到 M-line 且离目标更近）
        closest = self._dist_to_goal(p)
        mode = "toward"           # toward | wall
        wall_dir = 1              # 绕障方向 1=逆时针 -1=顺时针

        for _ in range(max_iter):
            if self._dist_to_goal(p) <= self.step:
                path.append(self.goal)
                break

            if mode == "toward":
                # 沿 M-line 朝目标
                dx = self.goal[0] - p[0]
                dy = self.goal[1] - p[1]
                d = math.hypot(dx, dy)
                cand = (p[0] + dx / d * self.step, p[1] + dy / d * self.step)
                if self._in_free(cand):
                    p = cand
                    path.append(p)
                    closest = min(closest, self._dist_to_goal(p))
                else:
                    hit_point = p
                    mode = "wall"
            else:  # wall following：绕最近障碍切向行走
                # 找最近障碍
                nearest = min(self.obstacles,
                              key=lambda o: math.hypot(p[0] - o[0], p[1] - o[1]))
                ox, oy, r = nearest
                ang = math.atan2(p[1] - oy, p[0] - ox)
                tang = ang + wall_dir * math.pi / 2
                cand = (p[0] + math.cos(tang) * self.step,
                        p[1] + math.sin(tang) * self.step)
                if not self._in_free(cand):
                    wall_dir *= -1      # 换方向重试
                    tang = ang + wall_dir * math.pi / 2
                    cand = (p[0] + math.cos(tang) * self.step,
                            p[1] + math.sin(tang) * self.step)
                if self._in_free(cand):
                    p = cand
                    path.append(p)
                # 离开条件：回到 M-line 且比撞障点更接近目标
                if hit_point is not None and self._on_m_line(p) and \
                        self._dist_to_goal(p) < closest - self.robot_radius:
                    mode = "toward"
                    closest = self._dist_to_goal(p)
        return [x for x, _ in path], [y for _, y in path]
