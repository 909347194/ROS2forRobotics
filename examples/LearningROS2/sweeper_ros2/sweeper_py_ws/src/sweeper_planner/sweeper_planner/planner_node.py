"""
Planner node: wraps four PythonRobotics-style algorithms as a ROS2 node.
- Global planners (A*, Bug, Coverage): PlanPath service -> /plan (Path2D)
- Local planner (DWA): subscribes /odom + /goal, publishes /cmd_vel + /local_plan
"""
import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy

from sweeper_interfaces.srv import PlanPath
from sweeper_interfaces.msg import Path2D, Waypoint
from nav_msgs.msg import OccupancyGrid, Odometry
from geometry_msgs.msg import PoseStamped, Twist

from sweeper_planner.algorithm import (AStarPlanner, BugPlanner,
                                       CoveragePlanner, DWAConfig, dwa_control)


class PlannerNode(Node):
    def __init__(self):
        super().__init__('sweeper_planner')
        self.declare_parameter('planner', 'astar')          # astar|bug|coverage|dwa
        self.declare_parameter('robot_radius', 0.2)
        self.declare_parameter('grid_resolution', 0.25)
        self.planner = self.get_parameter('planner').value
        self.rr = self.get_parameter('robot_radius').value
        self.res = self.get_parameter('grid_resolution').value

        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.srv = self.create_service(PlanPath, 'plan_path', self.on_plan)
        self.plan_pub = self.create_publisher(Path2D, 'plan', 10)
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.goal_sub = self.create_subscription(PoseStamped, 'goal_pose',
                                                 self.on_goal, 10)
        self.odom_sub = self.create_subscription(Odometry, 'odom', self.on_odom, qos)
        self.map_sub = self.create_subscription(OccupancyGrid, 'map', self.on_map, 10)

        self.obstacles = []          # [(x, y, r)] 由 map 或参数填充
        self.map_info = None
        self.goal = None
        self.odom = None
        self.x = np.array([0.0, 0.0, 0.0, 0.0, 0.0])  # x,y,yaw,v,w
        self.cfg = DWAConfig(robot_radius=self.rr, max_speed=0.4,
                             min_speed=-0.1, max_accel=0.2)

        if self.planner == 'dwa':
            self.timer = self.create_timer(0.1, self.dwa_tick)
        self.get_logger().info(f'planner node ready, algorithm={self.planner}')

    def on_map(self, msg):
        """从 OccupancyGrid 提取障碍中心（简化：占据栅格聚类为点）"""
        self.map_info = msg.info
        obstacles = []
        w, h = msg.info.width, msg.info.height
        res = msg.info.resolution
        ox, oy = msg.info.origin.position.x, msg.info.origin.position.y
        step = max(1, w // 60)
        for iy in range(0, h, step):
            for ix in range(0, w, step):
                if msg.data[iy * w + ix] > 50:
                    obstacles.append((ox + ix * res, oy + iy * res, self.rr))
        if obstacles:
            self.obstacles = obstacles

    def on_odom(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        yaw = math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y*q.y + q.z*q.z))
        self.x = np.array([p.x, p.y, yaw,
                           msg.twist.twist.linear.x, msg.twist.twist.angular.z])

    def on_goal(self, msg):
        self.goal = np.array([msg.pose.position.x, msg.pose.position.y])

    def dwa_tick(self):
        if self.goal is None or len(self.obstacles) == 0:
            return
        ob = np.array([[x, y] for (x, y, _) in self.obstacles])
        u, traj = dwa_control(self.x, self.cfg, self.goal, ob)
        self.x[3], self.x[4] = u
        cmd = Twist()
        cmd.linear.x = float(u[0])
        cmd.angular.z = float(u[1])
        self.cmd_pub.publish(cmd)
        # 发布局部轨迹
        path = Path2D()
        path.planner = 'dwa'
        for pt in traj:
            path.waypoints.append(Waypoint(x=float(pt[0]), y=float(pt[1])))
        self.plan_pub.publish(path)

    def on_plan(self, request, response):
        planner = request.planner or self.planner
        sx, sy = request.sx, request.sy
        gx, gy = request.gx, request.gy
        rx, ry = [], []
        if planner == 'astar':
            ox = [o[0] for o in self.obstacles] + [self.xmin, self.xmax, self.xmin, self.xmax]
            oy = [o[1] for o in self.obstacles] + [self.ymin, self.ymax, self.ymax, self.ymin]
            planner_obj = AStarPlanner(ox, oy, self.res, self.rr)
            rx, ry = planner_obj.planning(sx, sy, gx, gy)
        elif planner == 'bug':
            planner_obj = BugPlanner((sx, sy), (gx, gy), self.obstacles,
                                     step=self.res * 2, robot_radius=self.rr)
            rx, ry = planner_obj.planning()
        elif planner == 'coverage':
            planner_obj = CoveragePlanner((self.xmin, self.xmax, self.ymin, self.ymax),
                                          self.obstacles, resolution=self.res * 2,
                                          robot_radius=self.rr)
            rx, ry = planner_obj.planning()
        else:
            response.success = False
            response.message = f'unknown planner: {planner}'
            return response

        path = Path2D()
        path.planner = planner
        length = 0.0
        for i, (x, y) in enumerate(zip(rx, ry)):
            wp = Waypoint(x=float(x), y=float(y))
            if i > 0:
                length += math.hypot(x - rx[i-1], y - ry[i-1])
            path.waypoints.append(wp)
        path.length = float(length)
        response.success = len(rx) > 0
        response.message = f'{planner}: {len(rx)} waypoints'
        response.path = path
        self.plan_pub.publish(path)
        return response

    @property
    def xmin(self):
        return self.map_info.origin.position.x if self.map_info else -4.0

    @property
    def xmax(self):
        return self.xmin + (self.map_info.width * self.map_info.resolution) if self.map_info else 4.0

    @property
    def ymin(self):
        return self.map_info.origin.position.y if self.map_info else -4.0

    @property
    def ymax(self):
        return self.ymin + (self.map_info.height * self.map_info.resolution) if self.map_info else 4.0


def main(args=None):
    rclpy.init(args=args)
    node = PlannerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
