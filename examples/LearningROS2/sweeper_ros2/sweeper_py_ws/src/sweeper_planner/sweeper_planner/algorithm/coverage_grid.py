"""
Grid-based coverage planning on an occupancy grid.

参考 PythonRobotics/PathPlanning/GridBasedSweepCPP 的弓字形(Boustrophedon)思想，
去掉了 matplotlib 与 polygon 输入，改为直接消费 OccupancyGrid 栅格，
因此可以无缝接进 Nav2（map_server 发布的 /map）。

算法结构
--------
  1. 障碍膨胀：按机器人半径把障碍膨胀成 forbidden，避免路径贴着墙
  2. 连通性检查：从起点 BFS，标出真正可达的栅格（死区自动排除）
  3. 行分段：把每行可达栅格切成若干"连续段"，一段 = 一条扫描线
  4. 蛇形排序：行与行之间交替方向（第 0 行从左到右，第 1 行从右到左），
     这就是弓字形的"掉头"
  5. 段间衔接：两段之间若不直接相邻（被障碍隔开），用 BFS 在可达区里
     找一条最短连接路径绕过去 —— 这是朴素弓字形实现最常见的坑：
     直接横穿障碍会导致路径不可执行

与 algorithm/coverage.py 的 CircleCoveragePlanner 的区别：
  - coverage.py  : 输入是圆形障碍物列表，纯几何，适合快速演示与单测
  - 本文件       : 输入是 OccupancyGrid 栅格，直接对接真实导航栈
"""
import math
from collections import deque


class GridCoveragePlanner:
    """在占据栅格上规划弓字形全覆盖路径。

    参数
    ----
    grid : 二维 int 列表，grid[j][i] 为栅格 (i, j) 的占据值（0 空闲，>=65 障碍）
    resolution : 栅格边长 [m]
    origin : 栅格 (0,0) 左下角在 map 坐标系中的位置 (x, y)
    robot_radius : 机器人半径 [m]，用于障碍膨胀
    point_spacing : 输出路径点的间隔 [m]
    sweep_resolution : 扫线间距 [m]，即每隔多少米推进一条扫描线。
                       真实清扫机器人的刷盘有宽度，不需要逐 5cm 栅格都扫，
                       这个参数决定覆盖路径的总长度。
    """

    def __init__(self, grid, resolution, origin=(0.0, 0.0), robot_radius=0.2,
                 point_spacing=0.1, sweep_resolution=0.4):
        self.grid = grid
        self.res = resolution
        self.ox, self.oy = origin
        self.rr = robot_radius
        self.point_spacing = point_spacing
        self.sweep_resolution = sweep_resolution

        self.height = len(grid)
        self.width = len(grid[0]) if self.height else 0
        self.inflated = self._inflate()
        self.reachable = None          # 可达栅格集合 (i, j)
        self.visited = set()           # 已覆盖栅格集合 (i, j)

    # ------------------------------------------------------------------
    # 栅格 <-> 坐标
    # ------------------------------------------------------------------
    def to_grid(self, x, y):
        """世界坐标 -> 栅格索引"""
        i = int((x - self.ox) / self.res)
        j = int((y - self.oy) / self.res)
        return i, j

    def to_world(self, i, j):
        """栅格索引 -> 世界坐标（栅格中心）"""
        x = self.ox + (i + 0.5) * self.res
        y = self.oy + (j + 0.5) * self.res
        return x, y

    # ------------------------------------------------------------------
    # 障碍膨胀
    # ------------------------------------------------------------------
    def _occupied(self, i, j):
        if j < 0 or j >= self.height or i < 0 or i >= self.width:
            return True
        return self.grid[j][i] >= 65

    def _inflate(self):
        """把障碍按机器人半径膨胀，输出 bool 矩阵（True = 不可通行）"""
        n = int(math.ceil(self.rr / self.res))
        out = [[False] * self.width for _ in range(self.height)]
        for j in range(self.height):
            for i in range(self.width):
                if not self._occupied(i, j):
                    continue
                for dj in range(-n, n + 1):
                    for di in range(-n, n + 1):
                        if di * di + dj * dj > n * n:
                            continue
                        ii, jj = i + di, j + dj
                        if 0 <= jj < self.height and 0 <= ii < self.width:
                            out[jj][ii] = True
        return out

    def _blocked(self, i, j):
        if j < 0 or j >= self.height or i < 0 or i >= self.width:
            return True
        return self.inflated[j][i]

    # ------------------------------------------------------------------
    # 连通性：从起点 BFS，标出真正可达的栅格
    # ------------------------------------------------------------------
    def _mark_reachable(self, start):
        if start is None:
            return set()
        si, sj = start
        if self._blocked(si, sj):
            return set()
        seen = {(si, sj)}
        q = deque([(si, sj)])
        while q:
            i, j = q.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if (ni, nj) in seen:
                    continue
                if self._blocked(ni, nj):
                    continue
                seen.add((ni, nj))
                q.append((ni, nj))
        self.reachable = seen
        return seen

    # ------------------------------------------------------------------
    # BFS 最短连接路径（段间衔接用）
    # ------------------------------------------------------------------
    def _bfs_path(self, start, goal):
        """在可达区内找 start -> goal 的最短路径，返回 [(i,j), ...]；失败返回 None"""
        if start == goal:
            return [start]
        prev = {start: None}
        q = deque([start])
        while q:
            cur = q.popleft()
            if cur == goal:
                path = []
                node = cur
                while node is not None:
                    path.append(node)
                    node = prev[node]
                path.reverse()
                return path
            ci, cj = cur
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (ci + di, cj + dj)
                if nxt in prev:
                    continue
                if nxt not in self.reachable:
                    continue
                prev[nxt] = cur
                q.append(nxt)
        return None

    # ------------------------------------------------------------------
    # 主规划
    # ------------------------------------------------------------------
    def planning(self, start_xy=None):
        """规划覆盖路径，返回 (xs, ys) 世界坐标列表。"""
        if self.width == 0 or self.height == 0:
            return [], []

        start = self.to_grid(*start_xy) if start_xy else self._default_start()
        if start is None or self._blocked(*start):
            start = self._nearest_free(start)
        if start is None:
            return [], []

        reachable = self._mark_reachable(start)
        if not reachable:
            return [], []
        self.visited = set()

        # --- 按行提取"连续自由段" ---
        rows = {}
        for (i, j) in reachable:
            rows.setdefault(j, []).append(i)
        for j in rows:
            rows[j].sort()

        # 按扫线间距抽行：每隔 step 行保留一条扫描线
        step = max(1, int(round(self.sweep_resolution / self.res)))
        row_j = sorted(rows)
        kept_rows = set(row_j[::step])
        # 保证最后一行也被扫到，避免漏掉顶部区域
        if row_j:
            kept_rows.add(row_j[-1])

        strips = []      # [(j, i0, i1), ...]
        for j in sorted(kept_rows):
            cur_start = None
            prev = None
            for i in rows[j]:
                if cur_start is None:
                    cur_start = i
                elif i != prev + 1:
                    strips.append((j, cur_start, prev))
                    cur_start = i
                prev = i
            if cur_start is not None:
                strips.append((j, cur_start, prev))
        if not strips:
            return [], []

        # --- 蛇形排序：行间交替方向 ---
        # 关键：不仅要反转"段"的排列顺序，还要反转"段内"的行进方向，
        # 否则每行都从左走到右，会反复横穿房间（路径长度暴涨）。
        by_row = {}
        for s in strips:
            by_row.setdefault(s[0], []).append(s)
        ordered = []      # [(j, i0, i1, forward), ...] forward=True 表示 i0->i1
        parity = 0
        for j in sorted(by_row):
            segs = sorted(by_row[j], key=lambda s: s[1])
            if parity % 2 == 1:
                # 奇数行：从右往左。先反转段的顺序，再把每段方向也反转
                segs = list(reversed(segs))
                ordered.extend((j, i1, i0, False) for (j, i0, i1) in segs)
            else:
                ordered.extend((j, i0, i1, True) for (j, i0, i1) in segs)
            parity += 1

        # --- 逐段生成路径，段间用 BFS 绕行衔接 ---
        cells = []
        cur_cell = None
        for (j, i0, i1, forward) in ordered:
            if forward:
                cols = range(i0, i1 + 1)
            else:
                cols = range(i0, i1 - 1, -1)
            seg_cells = [(i, j) for i in cols]

            if cur_cell is None:
                # 第一段：从起点走到段首
                link = self._bfs_path(start, seg_cells[0])
                if link is None:
                    continue
                cells.extend(link[:-1])
                cells.extend(seg_cells)
            else:
                # 相邻段：若首尾直接相邻就直连，否则 BFS 绕行
                if abs(seg_cells[0][0] - cur_cell[0]) <= 1 and \
                        abs(seg_cells[0][1] - cur_cell[1]) <= 1:
                    cells.extend(seg_cells)
                else:
                    link = self._bfs_path(cur_cell, seg_cells[0])
                    if link is None:
                        continue     # 该段不可达，跳过（不破坏整体连通性）
                    cells.extend(link[1:])
                    cells.extend(seg_cells)

            for c in seg_cells:
                self.visited.add(c)
            cur_cell = seg_cells[-1]

        if not cells:
            return [], []

        # --- 抽稀输出 ---
        step = max(1, int(round(self.point_spacing / self.res)))
        picked = cells[::step]
        if cells[-1] not in picked:
            picked.append(cells[-1])

        xs, ys = [], []
        for (i, j) in picked:
            x, y = self.to_world(i, j)
            xs.append(x)
            ys.append(y)
        return xs, ys

    def _nearest_free(self, cell):
        """找离给定栅格最近的非膨胀障碍格"""
        if cell is None:
            return None
        ci, cj = cell
        best = None
        best_d = 1e18
        for j in range(max(0, cj - 30), min(self.height, cj + 30)):
            for k in range(max(0, ci - 30), min(self.width, ci + 30)):
                if self._blocked(k, j):
                    continue
                d = abs(k - ci) + abs(j - cj)
                if d < best_d:
                    best_d = d
                    best = (k, j)
        return best

    def _default_start(self):
        """默认起点：最低行中最靠左的可达栅格"""
        for j in range(self.height):
            for i in range(self.width):
                if not self._blocked(i, j):
                    return (i, j)
        return None

    # ------------------------------------------------------------------
    # 工具
    # ------------------------------------------------------------------
    @staticmethod
    def path_length(xs, ys):
        return sum(math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1])
                   for i in range(1, len(xs)))

    # ------------------------------------------------------------------
    # 可服务区口径（与 sweeper_sim/scripts/eval_v2.py 保持一致）
    # ------------------------------------------------------------------
    BODY_R = 0.1745     # 机身真实半径 [m]，与规划器膨胀半径无关
    SWEEP_W = 0.30      # 刷盘有效宽度 [m]

    def _dist_to_obstacle(self):
        """每格到最近障碍的距离 [m]，两遍 chamfer 距离变换（3-4 邻域近似）。"""
        INF = 1e18
        h, w = self.height, self.width
        d = [[INF] * w for _ in range(h)]
        for j in range(h):
            for i in range(w):
                if self._occupied(i, j):
                    d[j][i] = 0.0
        a, b = 1.0, 1.41421356
        for j in range(h):
            for i in range(w):
                v = d[j][i]
                if v == 0.0:
                    continue
                if i > 0:
                    v = min(v, d[j][i - 1] + a)
                if j > 0:
                    v = min(v, d[j - 1][i] + a)
                    if i > 0:
                        v = min(v, d[j - 1][i - 1] + b)
                    if i < w - 1:
                        v = min(v, d[j - 1][i + 1] + b)
                d[j][i] = v
        for j in range(h - 1, -1, -1):
            for i in range(w - 1, -1, -1):
                v = d[j][i]
                if v == 0.0:
                    continue
                if i < w - 1:
                    v = min(v, d[j][i + 1] + a)
                if j < h - 1:
                    v = min(v, d[j + 1][i] + a)
                    if i < w - 1:
                        v = min(v, d[j + 1][i + 1] + b)
                    if i > 0:
                        v = min(v, d[j + 1][i - 1] + b)
                d[j][i] = v
        return [[d[j][i] * self.res for i in range(w)] for j in range(h)]

    def _body_reachable(self, dist, start):
        """只看机身几何能不能到（d >= BODY_R），与规划器的膨胀半径脱钩。"""
        if start is None:
            return None
        si, sj = start
        if dist[sj][si] < self.BODY_R:
            si, sj = None, None
            for j in range(self.height):
                for i in range(self.width):
                    if dist[j][i] >= self.BODY_R:
                        si, sj = i, j
                        break
                if si is not None:
                    break
            if si is None:
                return set()
        seen = {(si, sj)}
        q = deque([(si, sj)])
        while q:
            i, j = q.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= self.width or nj >= self.height:
                    continue
                if (ni, nj) in seen or dist[nj][ni] < self.BODY_R:
                    continue
                seen.add((ni, nj))
                q.append((ni, nj))
        return seen

    def service_metrics(self, xs, ys):
        """可服务区口径的覆盖率与效率。

        为什么不用 coverage_ratio：那个口径的分母由规划器自己的膨胀半径决定，
        规划器越保守、分母越小，覆盖率反而越好看；而且把贴墙那一圈算进分母，
        逼覆盖算法去干"沿墙"这件另一类的事。

        本口径三件事：
          1. 可达判定用机身真实半径 BODY_R，不看规划器膨胀
          2. 分母扣掉贴墙贴家具的沿墙带（宽 BODY_R + SWEEP_W/2），另算 edge_coverage
          3. 效率 = 可服务面积 / 扫宽 / 实际路程，是理想无缝下界的比值
        """
        edge_w = self.BODY_R + self.SWEEP_W / 2.0
        dist = self._dist_to_obstacle()
        start = self.to_grid(xs[0], ys[0]) if xs else None
        body = self._body_reachable(dist, start)

        interior, edge = set(), set()
        for j in range(self.height):
            for i in range(self.width):
                dd = dist[j][i]
                if dd < self.BODY_R:
                    continue
                if body is not None and (i, j) not in body:
                    continue
                (edge if dd < edge_w else interior).add((i, j))

        n = int(math.ceil(self.SWEEP_W / 2.0 / self.res))
        swept = set()
        for (x, y) in zip(xs, ys):
            ci, cj = self.to_grid(x, y)
            for dj in range(-n, n + 1):
                for di in range(-n, n + 1):
                    if di * di + dj * dj > n * n:
                        continue
                    swept.add((ci + di, cj + dj))

        cell_a = self.res * self.res
        svc_a = len(interior) * cell_a
        length = self.path_length(xs, ys)
        ideal = svc_a / self.SWEEP_W if svc_a > 0 else 0.0
        return {
            'coverage': (len(swept & interior) / float(len(interior))) if interior else 0.0,
            'edge_coverage': (len(swept & edge) / float(len(edge))) if edge else 0.0,
            'service_area': svc_a,
            'interior_cells': len(interior),
            'path_length': length,
            'ideal_length': ideal,
            'turns': self._count_turns(xs, ys),
            'efficiency': (ideal / length) if length > 0 else 0.0,
        }

    @staticmethod
    def _count_turns(xs, ys, thresh_deg=25.0):
        """方向突变超过阈值的次数，掉头和转场都会计一笔。"""
        cnt = 0
        for k in range(2, len(xs)):
            a1 = math.atan2(ys[k - 1] - ys[k - 2], xs[k - 1] - xs[k - 2])
            a2 = math.atan2(ys[k] - ys[k - 1], xs[k] - xs[k - 1])
            d = abs(math.degrees(a2 - a1))
            d = min(d, 360.0 - d)
            if d > thresh_deg:
                cnt += 1
        return cnt

    def coverage_ratio(self, xs=None, ys=None):
        """[已弃用，改用 service_metrics] 距路径 robot_radius 内的可达栅格 / 全部可达栅格。

        这才是有意义的指标 —— 清扫机器人靠刷盘宽度覆盖，
        不是要求路径精确经过每一个 5cm 栅格中心。
        """
        if not self.reachable:
            return 0.0
        pts = list(zip(xs, ys)) if xs is not None else \
            [self.to_world(i, j) for (i, j) in self.visited]
        n = int(math.ceil(self.rr / self.res))
        covered = set()
        for (x, y) in pts:
            ci, cj = self.to_grid(x, y)
            for dj in range(-n, n + 1):
                for di in range(-n, n + 1):
                    if di * di + dj * dj > n * n:
                        continue
                    ii, jj = ci + di, cj + dj
                    if (ii, jj) in self.reachable:
                        covered.add((ii, jj))
        return len(covered) / float(len(self.reachable))
