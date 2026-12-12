// DWA 速度监视器（C++ 对照版）—— 对应 Python dwa_monitor.py
#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include <chrono>
using namespace std::chrono_literals;
using Twist = geometry_msgs::msg::Twist;

class DWAMonitor : public rclcpp::Node {
public:
  DWAMonitor() : Node("dwa_monitor") {
    sub_ = this->create_subscription<Twist>("/cmd_vel", 10,
      [this](const Twist::SharedPtr msg) { on_cmd(msg); });
    timer_ = this->create_wall_timer(5s, [this]() { report(); });
  }
private:
  void on_cmd(const Twist::SharedPtr msg) {
    double v = msg->linear.x, w = msg->angular.z;
    n_++; sum_lin_ += v; sum_ang_ += std::abs(w);
    max_lin_ = std::max(max_lin_, std::abs(v));
    if (v * last_lin_ < -1e-6) flips_++;
    last_lin_ = v;
  }
  void report() {
    if (n_ == 0) { RCLCPP_WARN(this->get_logger(), "no /cmd_vel — is DWA running?"); return; }
    RCLCPP_INFO(this->get_logger(),
      "DWA: %zu cmds, avg v=%.3f m/s, max|v|=%.3f, avg|w|=%.3f, flips=%zu",
      n_, sum_lin_/n_, max_lin_, sum_ang_/n_, flips_);
    n_ = 0; sum_lin_ = 0; sum_ang_ = 0; max_lin_ = 0; flips_ = 0;
  }
  rclcpp::Subscription<Twist>::SharedPtr sub_;
  rclcpp::TimerBase::SharedPtr timer_;
  size_t n_ = 0, flips_ = 0;
  double sum_lin_ = 0, sum_ang_ = 0, max_lin_ = 0, last_lin_ = 0;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DWAMonitor>());
  rclcpp::shutdown();
  return 0;
}
