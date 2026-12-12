"""清扫调度器（Python 主线核心节点）。

职责：
  1. 维护一张待清扫区域列表（CleanZone）；
  2. 通过 StartClean 服务把区域交给导航栈执行；
  3. 订阅 RobotStatus 监控进度与电量，低电量时暂停清扫。

知识点对应课件：服务调用 / 参数 / 定时器 / QoS / 生命周期（LearningROS2 05-06、10）。
"""
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy

from sweeper_msgs.msg import CleanZone, RobotStatus
from sweeper_msgs.srv import StartClean


class CleaningController(Node):
    def __init__(self):
        super().__init__('cleaning_controller')

        # ---- 参数：区域列表与低电量阈值 ----
        self.declare_parameter('zones', [
            'living_room,0.0,0.0,2.0,2.0,1.0',
            'kitchen,2.0,1.0,1.5,1.5,0.8',
        ])
        self.declare_parameter('battery_low_pct', 20.0)
        self.declare_parameter('task_interval_sec', 8.0)

        self.zones = self._parse_zones(
            self.get_parameter('zones').get_parameter_value().string_array_value)
        self.battery_low = self.get_parameter('battery_low_pct').value
        self.idx = 0
        self.status = None

        # ---- QoS：状态用 best_effort（高频、可丢帧）----
        status_qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.status_sub = self.create_subscription(
            RobotStatus, '/robot_status', self.on_status, status_qos)
        self.zone_pub = self.create_publisher(CleanZone, '/clean_zone', 10)
        self.start_client = self.create_client(StartClean, '/start_clean')

        # ---- 定时器：周期派发下一块区域 ----
        interval = self.get_parameter('task_interval_sec').value
        self.timer = self.create_timer(interval, self.dispatch_next)
        self.get_logger().info(
            f'cleaning_controller up: {len(self.zones)} zones, '
            f'low battery threshold {self.battery_low}%')

    def _parse_zones(self, rows):
        zones = []
        for row in rows:
            parts = row.split(',')
            if len(parts) != 6:
                self.get_logger().warn(f'bad zone spec: {row}')
                continue
            zones.append(CleanZone(
                zone_id=parts[0],
                x=float(parts[1]), y=float(parts[2]),
                width=float(parts[3]), height=float(parts[4]),
                priority=float(parts[5])))
        return zones

    def on_status(self, msg):
        self.status = msg
        self.get_logger().debug(
            f'status: pos=({msg.x:.2f},{msg.y:.2f}) batt={msg.battery_pct:.0f}%')

    def dispatch_next(self):
        if not self.zones:
            self.get_logger().warn('no zones configured')
            return
        if self.status and self.status.battery_pct < self.battery_low:
            self.get_logger().warn(
                f'battery {self.status.battery_pct:.0f}% < {self.battery_low}%: skip')
            return
        if not self.start_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn('StartClean service not available')
            return
        zone = self.zones[self.idx % len(self.zones)]
        self.idx += 1
        self.zone_pub.publish(zone)
        req = StartClean.Request()
        req.zone_id = zone.zone_id
        future = self.start_client.call_async(req)     # 异步调用：回调里不阻塞
        future.add_done_callback(
            lambda f: self.on_clean_result(f, zone.zone_id))
        self.get_logger().info(f'dispatched zone: {zone.zone_id}')

    def on_clean_result(self, future, zone_id):
        try:
            res = future.result()
        except Exception as e:
            self.get_logger().error(f'service failed: {e}')
            return
        if res.accepted:
            self.get_logger().info(f'zone {zone_id} accepted: {res.message}')
        else:
            self.get_logger().warn(f'zone {zone_id} rejected: {res.message}')


def main(args=None):
    rclpy.init(args=args)
    node = CleaningController()
    try:
        rclpy.spin(node)
    except rclpy.executors.ExternalShutdownException:
        return                    # SIGTERM 时上下文已 shutdown，直接返回
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
