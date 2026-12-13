"""
Grid-based Boustrophedon (弓字形) coverage path planning.
参考 PythonRobotics/PathPlanning/GridBasedSweepCPP 的栅格往返扫描思想，
重写为自洽的栅格版本：逐行扫描，遇障则换行，跳过被障碍占据的栅格。
"""
import math


class CoveragePlanner:
    def __init__(self, bounds, obstacles, resolution=0.5, robot_radius=0.2):
        """
        bounds    : (xmin, xmax, ymin, ymax)
        obstacles : [(x, y, radius), ...]
        resolution: 栅格大小 [m]
        """
        self.xmin, self.xmax, self.ymin, self.ymax = bounds
        self.obstacles = obstacles
        self.res = resolution
        self.rr = robot_radius

    def _occupied(self, x, y):
        for (ox, oy, r) in self.obstacles:
            if math.hypot(x - ox, y - oy) <= r + self.rr:
                return True
        return False

    def planning(self):
        """返回完整覆盖路径的 (xs, ys)，蛇形遍历所有自由栅格中心"""
        xs, ys = [], []
        nx = int((self.xmax - self.xmin) / self.res) + 1
        ny = int((self.ymax - self.ymin) / self.res) + 1
        left_to_right = True
        for jy in range(ny):
            y = self.ymin + jy * self.res
            row = []
            cols = range(nx) if left_to_right else range(nx - 1, -1, -1)
            for ix in cols:
                x = self.xmin + ix * self.res
                if not self._occupied(x, y):
                    row.append((x, y))
            if row:
                # 若与前一行方向相反，用换行连接（就近接入）
                if xs and left_to_right is False:
                    pass
                for (x, y) in row:
                    xs.append(x)
                    ys.append(y)
            left_to_right = not left_to_right
        return xs, ys

    def path_length(self, xs, ys):
        return sum(math.hypot(xs[i] - xs[i-1], ys[i] - ys[i-1])
                   for i in range(1, len(xs)))
