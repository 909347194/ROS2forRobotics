"""DWA 速度监视器（Python）。

订阅 /cmd_vel（DWA 局部规划器的输出），统计线速度/角速度，
帮助调参时判断 DWA 是否在抖（速度频繁正负跳变）。
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class DWAMonitor(Node):
    def __init__(self):
        super().__init__('dwa_monitor')
        self.create_subscription(Twist, '/cmd_vel', self.on_cmd, 10)
        self.n = 0
        self.sum_linear = 0.0
        self.sum_angular = 0.0
        self.max_linear = 0.0
        self.last_linear = 0.0
        self.sign_flips = 0
        self.create_timer(5.0, self.report)

    def on_cmd(self, msg):
        v = msg.linear.x
        w = msg.angular.z
        self.n += 1
        self.sum_linear += v
        self.sum_angular += abs(w)
        self.max_linear = max(self.max_linear, abs(v))
        if v * self.last_linear < -1e-6:
            self.sign_flips += 1
        self.last_linear = v

    def report(self):
        if self.n == 0:
            self.get_logger().warn('no /cmd_vel received — is DWA running?')
            return
        self.get_logger().info(
            f'DWA: {self.n} cmds, avg v={self.sum_linear/self.n:.3f} m/s, '
            f'max |v|={self.max_linear:.3f}, avg |w|={self.sum_angular/self.n:.3f}, '
            f'direction flips={self.sign_flips}')
        self.n = 0; self.sum_linear = 0.0; self.sum_angular = 0.0
        self.max_linear = 0.0; self.sign_flips = 0


def main(args=None):
    rclpy.init(args=args)
    node = DWAMonitor()
    try:
        rclpy.spin(node)
    except rclpy.executors.ExternalShutdownException:
        return                    # SIGTERM 时上下文已 shutdown，直接返回
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
