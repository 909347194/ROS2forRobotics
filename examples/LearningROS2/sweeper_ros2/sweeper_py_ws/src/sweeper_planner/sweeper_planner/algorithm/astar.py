"""
A* grid path planning.
移植自 PythonRobotics/PathPlanning/AStar/a_star.py (Atsushi Sakai, Apache-2.0)
去掉 matplotlib 可视化，保留纯算法核心，便于在 ROS2 节点中复用与独立测试。
"""
import math
import heapq


class Node:
    def __init__(self, x, y, cost, parent_index):
        self.x = x                 # grid index
        self.y = y
        self.cost = cost           # g cost
        self.parent_index = parent_index

    def __str__(self):
        return f"{self.x}, {self.y}, {self.cost:.1f}, {self.parent_index}"


class AStarPlanner:
    def __init__(self, ox, oy, resolution, rr):
        """
        ox, oy   : 障碍物坐标列表 [m]
        resolution : 栅格分辨率 [m]
        rr       : 机器人半径 [m]
        """
        self.resolution = resolution
        self.rr = rr
        self.min_x, self.min_y = 0.0, 0.0
        self.max_x, self.max_y = 0.0, 0.0
        self.obstacle_map = None
        self.x_width, self.y_width = 0, 0
        self.motion = self._get_motion_model()
        self.calc_obstacle_map(ox, oy)

    class Motion:
        def __init__(self, dx, dy, cost):
            self.dx = dx
            self.dy = dy
            self.cost = cost

    def planning(self, sx, sy, gx, gy):
        start_node = Node(self.calc_xy_index(sx, self.min_x),
                               self.calc_xy_index(sy, self.min_y), 0.0, -1)
        goal_node = Node(self.calc_xy_index(gx, self.min_x),
                              self.calc_xy_index(gy, self.min_y), 0.0, -1)

        open_set, closed_set = dict(), dict()
        open_set[self.calc_grid_index(start_node)] = start_node
        heap = [(0.0, self.calc_grid_index(start_node))]

        while heap:
            _, current_id = heapq.heappop(heap)
            if current_id not in open_set:
                continue
            current = open_set[current_id]
            if current.x == goal_node.x and current.y == goal_node.y:
                goal_node.parent_index = current.parent_index
                goal_node.cost = current.cost
                break
            del open_set[current_id]
            closed_set[current_id] = current

            for i, _ in enumerate(self.motion):
                node = Node(current.x + self.motion[i].dx,
                                 current.y + self.motion[i].dy,
                                 current.cost + self.motion[i].cost, current_id)
                n_id = self.calc_grid_index(node)
                if not self.verify_node(node):
                    continue
                if n_id in closed_set:
                    continue
                if n_id not in open_set:
                    open_set[n_id] = node
                    heapq.heappush(heap, (self.calc_heuristic(node, goal_node) + node.cost, n_id))
                elif open_set[n_id].cost > node.cost:
                    open_set[n_id] = node
                    heapq.heappush(heap, (self.calc_heuristic(node, goal_node) + node.cost, n_id))

        rx, ry = self.calc_final_path(goal_node, closed_set)
        return rx, ry

    def calc_final_path(self, goal_node, closed_set):
        rx, ry = [self.calc_grid_position(goal_node.x, self.min_x)], \
                 [self.calc_grid_position(goal_node.y, self.min_y)]
        parent_index = goal_node.parent_index
        while parent_index != -1:
            n = closed_set[parent_index]
            rx.append(self.calc_grid_position(n.x, self.min_x))
            ry.append(self.calc_grid_position(n.y, self.min_y))
            parent_index = n.parent_index
        rx.reverse()
        ry.reverse()
        return rx, ry

    @staticmethod
    def calc_heuristic(n1, n2):
        return math.hypot(n1.x - n2.x, n1.y - n2.y)

    def calc_grid_position(self, index, min_pos):
        return index * self.resolution + min_pos

    def calc_xy_index(self, position, min_pos):
        return round((position - min_pos) / self.resolution)

    def calc_grid_index(self, node):
        return node.y * self.x_width + node.x

    def verify_node(self, node):
        if node.x < 0 or node.x >= self.x_width or node.y < 0 or node.y >= self.y_width:
            return False
        if self.obstacle_map[node.x][node.y]:
            return False
        return True

    def calc_obstacle_map(self, ox, oy):
        self.min_x = round(min(ox))
        self.min_y = round(min(oy))
        self.max_x = round(max(ox))
        self.max_y = round(max(oy))
        self.x_width = round((self.max_x - self.min_x) / self.resolution)
        self.y_width = round((self.max_y - self.min_y) / self.resolution)
        self.obstacle_map = [[False for _ in range(self.y_width)] for _ in range(self.x_width)]
        for ix in range(self.x_width):
            x = self.calc_grid_position(ix, self.min_x)
            for iy in range(self.y_width):
                y = self.calc_grid_position(iy, self.min_y)
                for iox, ioy in zip(ox, oy):
                    d = math.hypot(iox - x, ioy - y)
                    if d <= self.rr:
                        self.obstacle_map[ix][iy] = True
                        break

    @staticmethod
    def _get_motion_model():
        return [AStarPlanner.Motion(1, 0, 1), AStarPlanner.Motion(0, 1, 1),
                AStarPlanner.Motion(-1, 0, 1), AStarPlanner.Motion(0, -1, 1)]
