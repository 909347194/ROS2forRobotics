"""
coverage_bridge —— 把覆盖算法产出的 waypoint 喂给 Nav2 导航栈。

这是整个工程的"接缝"节点：上游是我们的纯算法层（algorithm/coverage_grid.py），
下游是 Nav2 的导航栈。三种喂法（参数 mode 切换）：

  mode = "navigate_through_poses" （默认，推荐）
      把覆盖路径上的关键点作为一串 PoseStamped，通过
      /navigate_through_poses action 交给 bt_navigator。
      Nav2 会对每一段做全局规划、再交给控制器跟踪，最贴近真实导航。

  mode = "follow_path"
      把整条覆盖路径打包成 nav_msgs/Path，通过
      /follow_path action 交给 controller_server（DWB），
      即"让 DWA 直接跟随弓字形路径"，教学上最直观。

  mode = "direct"
      完全不经过 Nav2：本节点自己用 DWA 算速度并发布 /cmd_vel，
      用于在 Nav2 没起来时也能验证覆盖算法本身。

同时本节点还负责：
  - 订阅 /map，把 OccupancyGrid 转成覆盖规划器的输入
  - 发布 /plan（nav_msgs/Path）给 rviz 显示覆盖路径
  - 发布 /coverage_waypoints（Path）标记导航目标点
  - 发布 /coverage_marker（MarkerArray）画覆盖栅格
"""
import math

import numpy as np
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
import tf2_ros
from rclpy.qos import (QoSProfile, QoSDurabilityPolicy, QoSReliabilityPolicy,
                       qos_profile_sensor_data)

from geometry_msgs.msg import PoseStamped, Twist
from nav2_msgs.action import FollowPath, NavigateThroughPoses
from nav_msgs.msg import OccupancyGrid, Path, Odometry
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray

from sweeper_planner.algorithm.coverage_grid import GridCoveragePlanner


class CoverageBridge(Node):
    def __init__(self):
        super().__init__('sweeper_coverage_bridge')

        # ---------------- 参数 ----------------
        self.declare_parameter('mode', 'navigate_through_poses')
        self.declare_parameter('planner', 'coverage')
        self.declare_parameter('map_topic', '/map')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('plan_topic', '/plan')
        self.declare_parameter('waypoints_topic', '/coverage_waypoints')
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('nav2_action', '/navigate_through_poses')
        self.declare_parameter('follow_path_action', '/follow_path')
        self.declare_parameter('auto_start', True)
        self.declare_parameter('robot_radius', 0.22)
        self.declare_parameter('waypoint_spacing', 0.6)
        self.declare_parameter('goal_tolerance', 0.25)
        self.declare_parameter('max_speed', 0.3)
        self.declare_parameter('publish_marker', True)
        self.declare_parameter('sweep_resolution', 0.4)
        self.declare_parameter('max_nav_poses', 60)
        self.declare_parameter('frame_id', 'map')

        self.mode = self.get_parameter('mode').value
        self.planner_name = self.get_parameter('planner').value
        self.robot_radius = float(self.get_parameter('robot_radius').value)
        self.spacing = float(self.get_parameter('waypoint_spacing').value)
        self.max_nav_poses = int(self.get_parameter('max_nav_poses').value)
        self.frame_id = self.get_parameter('frame_id').value
        self.map_topic = self.get_parameter('map_topic').value
        self.odom_topic = self.get_parameter('odom_topic').value

        # ---------------- 状态 ----------------
        self.map_msg = None
        self.robot_pose = None
        # direct 模式的运动状态：DWA 需要当前朝向与当前速度才能算出
        # 正确的动态窗口，否则每周期都从 (yaw=0, v=0) 重新开始。
        self.robot_yaw = 0.0
        self.current_v = 0.0
        self.current_w = 0.0
        self._tick = 0
        self._anchor = None
        self._recover = 0
        self._turn_sign = 1
        self.plan_path = None            # nav_msgs/Path
        self.nav_poses = []              # 送给 Nav2 的 PoseStamped 列表
        self.nav_goal_handle = None
        self.nav_client = ActionClient(self, NavigateThroughPoses,
                                       self.get_parameter('nav2_action').value)
        self.follow_client = ActionClient(self, FollowPath,
                                          self.get_parameter('follow_path_action').value)

        # map->odom 平移：用于把 odom 位姿换算到 map 帧（覆盖规划在 map 帧进行）
        self.declare_parameter('map_odom_x', -3.0)
        self.declare_parameter('map_odom_y', -3.0)
        self.map_odom_xy = (float(self.get_parameter('map_odom_x').value),
                            float(self.get_parameter('map_odom_y').value))
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        # ---------------- 发布/订阅 ----------------
        qos_map = QoSProfile(depth=1)
        qos_map.reliability = QoSReliabilityPolicy.RELIABLE
        qos_map.durability = QoSDurabilityPolicy.TRANSIENT_LOCAL
        self.create_subscription(OccupancyGrid, self.map_topic, self._map_cb, qos_map)
        # odom 是高频传感器数据，gz bridge 侧为 VOLATILE。必须用 BEST_EFFORT
        # 传感器 QoS，否则 RELIABLE 订阅在桥接惰性建立时收不到消息，
        # robot_pose 永远为 None，_try_plan 便永不触发覆盖规划。
        self.create_subscription(Odometry, self.odom_topic, self._odom_cb,
                                 qos_profile_sensor_data)

        # 路径只在规划完成时发一次。用 TRANSIENT_LOCAL（latched）发布，
        # 后启动的 rviz / 录包工具也能立刻拿到完整路径；否则 Volatile 下
        # 只有恰好在发布瞬间连上的订阅者才收得到，rviz 里路径时有时无。
        qos_latched = QoSProfile(depth=1)
        qos_latched.reliability = QoSReliabilityPolicy.RELIABLE
        qos_latched.durability = QoSDurabilityPolicy.TRANSIENT_LOCAL
        # direct 模式要真正避障，必须把激光点喂给 DWA；否则它只认目标方向，
        # 一头撞到墙上还在给前进速度。
        self.scan_obs = None
        self.create_subscription(LaserScan, '/scan', self._scan_cb,
                                 qos_profile_sensor_data)

        self.plan_pub = self.create_publisher(
            Path, self.get_parameter('plan_topic').value, qos_latched)
        self.wp_pub = self.create_publisher(
            Path, self.get_parameter('waypoints_topic').value, qos_latched)
        self.cmd_pub = self.create_publisher(Twist, self.get_parameter('cmd_vel_topic').value, 10)
        if self.get_parameter('publish_marker').value:
            self.marker_pub = self.create_publisher(
                MarkerArray, '/coverage_marker', qos_latched)

        # direct 模式用的 DWA 参数
        from sweeper_planner.algorithm.dwa import DWAConfig, dwa_control
        # 采样分辨率必须调粗：默认 v_resolution=0.01、yaw_rate_resolution=0.1°
        # 会枚举出上千条轨迹，Python 在 10 Hz 定时器里根本跑不完。
        # 0.05 m/s × 2° 约 20 条轨迹，够用且实时。
        # robot_radius 用 0.16 而不是参数里的 0.22：0.22 是覆盖算法做栅格
        # 膨胀用的保守值，直接拿来当 DWA 的碰撞半径会让机器人在离墙 0.2m 时
        # 所有轨迹都判碰撞（连原地转都不行），表现就是贴墙卡死。
        self.dwa_cfg = DWAConfig(robot_radius=0.16, max_speed=0.3,
                                 max_accel=1.2, predict_time=2.0,
                                 v_resolution=0.05,
                                 yaw_rate_resolution=math.radians(2.0),
                                 # 目标吸引力调强、速度偏好调弱：
                                 # 否则 DWA 偏爱"跑得快"而不是"朝着下一个扫线点"
                                 to_goal_cost_gain=0.35,
                                 speed_cost_gain=0.5)
        self.dwa_control = dwa_control

        self.get_logger().info(
            f'coverage_bridge 启动: mode={self.mode}, planner={self.planner_name}')

        # direct 模式：起一个 10Hz 控制定时器，用自带 DWA 沿覆盖路径行走
        if self.mode == 'direct':
            self._drive_timer = self.create_timer(0.1, self.direct_drive)
            self.get_logger().info('direct 模式：10Hz 控制定时器已启动')

        if self.get_parameter('auto_start').value:
            self._auto_start()

    # ------------------------------------------------------------------
    def _auto_start(self):
        # 等地图和 odom 都到齐再规划
        self._start_timer = self.create_timer(1.0, self._try_plan)

    def _try_plan(self):
        self.get_logger().info(
            f'_try_plan: map={self.map_msg is not None}, '
            f'odom={self.robot_pose is not None}', throttle_duration_sec=3.0)
        if self.map_msg is None:
            return
        if self.robot_pose is None:
            return
        self._start_timer.cancel()
        self.plan_coverage()

    # ------------------------------------------------------------------
    def _map_cb(self, msg):
        self.map_msg = msg
        self.get_logger().info(
            f'收到地图 {msg.info.width}x{msg.info.height} '
            f'@{msg.info.resolution:.3f}m origin=({msg.info.origin.position.x:.2f},'
            f'{msg.info.origin.position.y:.2f})')

    def _odom_cb(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        if self.robot_pose is None:
            self.get_logger().info(f'首次收到 odom: ({p.x:.3f}, {p.y:.3f})')
        self.robot_pose = (p.x, p.y)
        # 偏航角：DWA 预测轨迹必须知道机器人当前朝向，否则所有预测都从 yaw=0
        # 出发，转向前进方向全错，速度被压到接近 0。
        self.robot_yaw = 2.0 * math.atan2(q.z, q.w)
        # 同时记录 odom 实测速度，作为下一周期动态窗口的中心
        self.current_v = msg.twist.twist.linear.x
        self.current_w = msg.twist.twist.angular.z

    def _scan_cb(self, msg):
        """激光 -> base_link 帧下的障碍点（降采样 + 只留 2m 内）。"""
        pts = []
        n = len(msg.ranges)
        step = max(1, n // 24)          # 360 点降到约 24 个方向
        for i in range(0, n, step):
            r = msg.ranges[i]
            if math.isfinite(r) and msg.range_min < r < min(msg.range_max, 2.0):
                a = msg.angle_min + i * msg.angle_increment
                pts.append((r * math.cos(a), r * math.sin(a)))
        self.scan_obs = np.array(pts) if pts else np.empty((0, 2))

    # ------------------------------------------------------------------
    def _odom_to_map(self, odom_xy):
        """把 odom 帧的 (x,y) 换算到 map 帧。

        优先用 TF 里真实的 map->odom 平移（更通用，AMCL/不同 spawn 都适配），
        查不到时回退到 launch 传入的 spawn 参数。
        """
        if odom_xy is None:
            return None
        ox, oy = self.map_odom_xy
        try:
            tf = self.tf_buffer.lookup_transform('map', 'odom', rclpy.time.Time())
            t = tf.transform.translation
            ox, oy = t.x, t.y
        except Exception:
            pass
        return (odom_xy[0] + ox, odom_xy[1] + oy)

    # ------------------------------------------------------------------
    def plan_coverage(self):
        """核心：跑覆盖算法 -> 生成 path -> 喂给下游"""
        if self.map_msg is None:
            self.get_logger().warn('还没有地图，无法规划')
            return None

        msg = self.map_msg
        w, h = msg.info.width, msg.info.height
        grid = []
        for j in range(h):
            row = msg.data[j * w:(j + 1) * w]
            grid.append(list(row))

        origin = (msg.info.origin.position.x, msg.info.origin.position.y)
        planner = GridCoveragePlanner(
            grid, msg.info.resolution, origin,
            robot_radius=self.robot_radius,
            sweep_resolution=float(self.get_parameter('sweep_resolution').value))

        # 起点换算：odom 以 spawn 点为原点，覆盖路径却在 map 坐标系下规划。
        # map->odom 的平移就是 spawn 位置，因此要把 odom 位姿加上这个平移
        # 才是机器人在 map 帧里的真实坐标。不换算的话路径起点与机器人差几米，
        # DWB 转到位后会判 Failed to make progress 而中止。
        start = self._odom_to_map(self.robot_pose)
        xs, ys = planner.planning(start)
        if not xs:
            self.get_logger().error('覆盖规划失败：没有可达栅格')
            return None

        length = planner.path_length(xs, ys)
        # 覆盖率按「可服务区」口径：分母用机身真实半径判可达，
        # 并扣掉贴墙的沿墙带；效率 = 理想无缝下界 / 实际路程。
        m = planner.service_metrics(xs, ys)
        self.get_logger().info(
            f'覆盖规划完成: {len(xs)} 点, 路径长 {length:.2f}m, '
            f'覆盖率 {m["coverage"]*100:.1f}% (可服务区 {m["service_area"]:.2f} m2), '
            f'沿墙带 {m["edge_coverage"]*100:.1f}%, '
            f'效率 {m["efficiency"]:.2f}, 转弯 {m["turns"]} 次, '
            f'起点=({xs[0]:.2f}, {ys[0]:.2f})')

        # ---- 打包成 nav_msgs/Path ----
        path = Path()
        path.header.frame_id = self.frame_id
        path.header.stamp = self.get_clock().now().to_msg()
        for x, y in zip(xs, ys):
            ps = PoseStamped()
            ps.header = path.header
            ps.pose.position.x = x
            ps.pose.position.y = y
            ps.pose.orientation.w = 1.0
            path.poses.append(ps)
        self.plan_path = path
        self.plan_pub.publish(path)

        # ---- 抽稀出导航目标点 ----
        self.nav_poses = self._subsample(path.poses)
        wp_path = Path()
        wp_path.header = path.header
        wp_path.poses = self.nav_poses
        self.wp_pub.publish(wp_path)

        if self.get_parameter('publish_marker').value:
            self._publish_marker(path)

        # ---- 喂给下游 ----
        if self.mode == 'navigate_through_poses':
            self._send_navigate_through_poses()
        elif self.mode == 'follow_path':
            self._send_follow_path(path)
        elif self.mode == 'direct':
            self.get_logger().info('direct 模式：由本节点直接驱动 /cmd_vel')
        else:
            self.get_logger().warn(f'未知 mode={self.mode}，仅发布路径')

        return path

    def _subsample(self, poses):
        """按弧长抽稀，避免给 Nav2 塞几百个点导致规划超时"""
        if not poses:
            return []
        out = [poses[0]]
        acc = 0.0
        for k in range(1, len(poses)):
            prev = out[-1].pose.position
            cur = poses[k].pose.position
            acc += math.hypot(cur.x - prev.x, cur.y - prev.y)
            if acc >= self.spacing:
                out.append(poses[k])
                acc = 0.0
        # 末尾一定要保留
        if out[-1] is not poses[-1]:
            out.append(poses[-1])
        # 总量上限保护
        if len(out) > self.max_nav_poses:
            step = len(out) / float(self.max_nav_poses)
            picked = [out[int(k * step)] for k in range(self.max_nav_poses)]
            picked[-1] = out[-1]
            out = picked
        return out

    # ------------------------------------------------------------------
    def _send_navigate_through_poses(self):
        if not self.nav_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('NavigateThroughPoses 服务不可用')
            return
        goal = NavigateThroughPoses.Goal()
        goal.poses = self.nav_poses
        self.get_logger().info(
            f'发送 NavigateThroughPoses: {len(self.nav_poses)} 个 waypoint')
        self.nav_goal_handle = self.nav_client.send_goal_async(
            goal, feedback_callback=self._nav_feedback)

    def _nav_feedback(self, feedback_msg):
        fb = feedback_msg.feedback
        self.get_logger().info(
            f'导航反馈: 剩余 {fb.number_of_poses_remaining} 个 waypoint, '
            f'剩余距离 {fb.distance_remaining:.2f}m', throttle_duration_sec=5.0)

    def _send_follow_path(self, path):
        if not self.follow_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('FollowPath 服务不可用')
            return
        goal = FollowPath.Goal()
        goal.path = path
        goal.controller_id = 'FollowPath'
        goal.goal_checker_id = 'general_goal_checker'
        goal.progress_checker_id = 'progress_checker'
        self.get_logger().info(f'发送 FollowPath: {len(path.poses)} 个路径点')
        self.follow_goal_handle = self.follow_client.send_goal_async(
            goal, feedback_callback=self._follow_feedback)

    def _follow_feedback(self, feedback_msg):
        fb = feedback_msg.feedback
        self.get_logger().info(
            f'DWB 跟踪: 距目标 {fb.distance_to_goal:.2f}m, 速度 {fb.speed:.2f}m/s',
            throttle_duration_sec=5.0)

    # ------------------------------------------------------------------
    def _publish_marker(self, path):
        """把覆盖路径画成一条粗线 marker，方便 rviz 里醒目显示"""
        mk = Marker()
        mk.header = path.header
        mk.ns = 'coverage_path'
        mk.id = 0
        mk.type = Marker.LINE_STRIP
        mk.action = Marker.ADD
        mk.scale.x = 0.06
        mk.color.r = 0.10
        mk.color.g = 0.55
        mk.color.b = 0.80
        mk.color.a = 0.95
        mk.pose.orientation.w = 1.0
        mk.points = [p.pose.position for p in path.poses]
        arr = MarkerArray()
        arr.markers.append(mk)
        self.marker_pub.publish(arr)

    # ------------------------------------------------------------------
    def direct_drive(self):
        """direct 模式：用自己的 DWA 沿覆盖路径走（不依赖 Nav2）。

        关键：目标取"沿路径向前 lookahead 距离"的点，而不是最近点。
        若取最近点，机器人一开始最近点就是脚下，目标≈当前位置，
        DWA 会输出 0 速度原地卡住。前视点保证一直有前进动力。
        """
        if self.plan_path is None or self.robot_pose is None:
            return
        # 用抽稀后的 waypoint（约 60 个、间距 0.6m）而不是 1617 点原始路径。
        # 密集路径在拐角处会让 DWA 的 lookahead 目标频繁跳变，机器人反复
        # 左右摆；稀疏点相当于给了 DWA 一个"路标序列"，跟踪稳定得多。
        poses = self.nav_poses if len(self.nav_poses) > 1 else self.plan_path.poses
        rx, ry = self.robot_pose
        # 1) 找最近点索引
        nearest = 0
        best_d = 1e18
        for k, p in enumerate(poses):
            d = math.hypot(p.pose.position.x - rx, p.pose.position.y - ry)
            if d < best_d:
                best_d, nearest = d, k
        # 2) 从最近点沿路径向前推进 lookahead（米），取前视点为目标
        # 前视距离：太大会冲过扫线终点、贴到墙上转不出来；太小则容易原地摆。
        # 0.35 在 0.4m 扫线间距下跟踪最稳。
        lookahead = 0.35
        acc = 0.0
        target = poses[nearest]
        for k in range(nearest + 1, len(poses)):
            p0 = poses[k - 1].pose.position
            p1 = poses[k].pose.position
            acc += math.hypot(p1.x - p0.x, p1.y - p0.y)
            if acc >= lookahead:
                target = poses[k]
                break
        else:
            target = poses[-1]

        # 用真实位姿 (x, y, yaw) 和实测速度作为 DWA 起点。
        # 之前这里固定写 0，导致动态窗口永远是 [v-acc*dt, v+acc*dt] = ±0.02，
        # 机器人爬行到 0.007m/s；yaw 也恒为 0，转向判断全错。
        x = np.array([rx, ry, self.robot_yaw,
                      self.current_v, self.current_w])
        # 路径点是 map 帧，DWA 的机器人状态是 odom 帧。map 与 odom 之间只有
        # 平移（无旋转），所以目标点减掉同一个平移即可，速度方向不受影响。
        # 若不做这一步，DWA 会以为目标在 3m 开外，前视控制彻底失真。
        ox, oy = self.map_odom_xy
        try:
            tf = self.tf_buffer.lookup_transform('map', 'odom', rclpy.time.Time())
            ox, oy = tf.transform.translation.x, tf.transform.translation.y
        except Exception:
            pass
        goal = np.array([target.pose.position.x - ox,
                         target.pose.position.y - oy])
        # 激光点从 base_link 转到 odom 帧，作为 DWA 的障碍输入
        if self.scan_obs is not None and len(self.scan_obs):
            c, sn = math.cos(self.robot_yaw), math.sin(self.robot_yaw)
            ob = np.column_stack([
                rx + self.scan_obs[:, 0] * c - self.scan_obs[:, 1] * sn,
                ry + self.scan_obs[:, 0] * sn + self.scan_obs[:, 1] * c,
            ])
        else:
            ob = np.empty((0, 2))
        u, _ = self.dwa_control(x, self.dwa_cfg, goal, ob)
        # DWA 输出的是 odom 帧下的 (v, w)，而 map 帧相对 odom 只差平移
        # （无旋转），所以速度方向不需要再变换，可直接下发给底盘。
        # 卡住恢复：用「位移」判断而不是「速度」。贴墙时 DWA 可能仍在输出
        # 不小的前进速度，但机器人被墙顶住纹丝不动——只看速度永远判不出来。
        # 每 2 秒（20 个 10Hz 周期）比一次实际位移，位移过小就强制倒车转向。
        t = Twist()
        if self._recover > 0:
            self._recover -= 1
            t.linear.x = -0.20
            t.angular.z = 0.8 * self._turn_sign
            self.get_logger().info('倒车恢复中', throttle_duration_sec=1.0)
        else:
            self._tick += 1
            if self._tick % 20 == 0:
                if self._anchor is not None:
                    moved = math.hypot(rx - self._anchor[0], ry - self._anchor[1])
                    if moved < 0.08:
                        self._recover = 14      # 倒车 1.4 秒
                        self._turn_sign = -self._turn_sign
                        self.get_logger().warn(
                            f'2 秒只走了 {moved:.3f}m，判定卡住 -> 倒车转向')
                self._anchor = (rx, ry)
            t.linear.x = float(u[0])
            t.angular.z = float(u[1])
        self.cmd_pub.publish(t)
        self.current_v, self.current_w = float(t.linear.x), float(t.angular.z)


def main(args=None):
    rclpy.init(args=args)
    node = CoverageBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
