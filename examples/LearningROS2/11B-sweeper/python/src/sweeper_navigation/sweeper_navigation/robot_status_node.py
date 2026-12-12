"""机器人状态发布节点（Python）。

把 /odom 与 /battery 聚合为自定义 RobotStatus 消息，供清扫调度器监控。
演示：订阅 + 定时器 + 自定义消息 + QoS。
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from nav_msgs.msg import Odometry
from std_msgs.msg import Float32
from sweeper_msgs.msg import RobotStatus


def yaw_from_quaternion(q):
    """四元数 -> 偏航角（z 轴旋转），教学用展开写法。"""
    import math
    siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)


class RobotStatusNode(Node):
    def __init__(self):
        super().__init__('robot_status_node')
        self.declare_parameter('robot_id', 'sweeper-01')
        self.robot_id = self.get_parameter('robot_id').value
        self.odom = None
        self.battery = 100.0
        self.cleaning = False

        best_effort = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.create_subscription(Odometry, '/odom', self.on_odom, best_effort)
        self.create_subscription(Float32, '/battery', self.on_battery, 10)
        self.create_subscription(Float32, '/cleaning_active', self.on_cleaning, 10)
        self.pub = self.create_publisher(RobotStatus, '/robot_status', best_effort)
        self.create_timer(0.2, self.publish_status)   # 5 Hz

    def on_odom(self, msg):
        self.odom = msg

    def on_battery(self, msg):
        self.battery = max(0.0, min(100.0, msg.data))

    def on_cleaning(self, msg):
        self.cleaning = msg.data > 0.5

    def publish_status(self):
        msg = RobotStatus()
        msg.robot_id = self.robot_id
        msg.battery_pct = self.battery
        msg.cleaning = self.cleaning
        msg.stamp = self.get_clock().now().to_msg()
        if self.odom:
            p = self.odom.pose.pose.position
            msg.x, msg.y = float(p.x), float(p.y)
            msg.yaw = yaw_from_quaternion(self.odom.pose.pose.orientation)
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = RobotStatusNode()
    try:
        rclpy.spin(node)
    except rclpy.executors.ExternalShutdownException:
        return                    # SIGTERM 时上下文已 shutdown，直接返回
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
