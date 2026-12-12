// 机器人状态发布节点（C++ 对照版）—— 对应 Python robot_status_node.py
#include "rclcpp/rclcpp.hpp"
#include "rclcpp/qos.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "std_msgs/msg/float32.hpp"
#include "sweeper_msgs/msg/robot_status.hpp"
#include <cmath>
#include <chrono>
using namespace std::chrono_literals;
using RobotStatus = sweeper_msgs::msg::RobotStatus;
using Odometry = nav_msgs::msg::Odometry;

class RobotStatusNode : public rclcpp::Node {
public:
  RobotStatusNode() : Node("robot_status_node") {
    this->declare_parameter<std::string>("robot_id", "sweeper-01");
    robot_id_ = this->get_parameter("robot_id").as_string();
    battery_ = 100.0; cleaning_ = false;
    auto qos = rclcpp::QoS(10).reliability(rclcpp::ReliabilityPolicy::BestEffort);
    odom_sub_ = this->create_subscription<Odometry>("/odom", qos,
      [this](const Odometry::SharedPtr msg) { odom_ = msg; });
    batt_sub_ = this->create_subscription<std_msgs::msg::Float32>("/battery", 10,
      [this](const std_msgs::msg::Float32::SharedPtr msg) { battery_ = msg->data; });
    clean_sub_ = this->create_subscription<std_msgs::msg::Float32>("/cleaning_active", 10,
      [this](const std_msgs::msg::Float32::SharedPtr msg) { cleaning_ = msg->data > 0.5; });
    pub_ = this->create_publisher<RobotStatus>("/robot_status", qos);
    timer_ = this->create_wall_timer(200ms, [this]() { publish_status(); });
  }
private:
  void publish_status() {
    RobotStatus msg;
    msg.robot_id = robot_id_;
    msg.battery_pct = battery_;
    msg.cleaning = cleaning_;
    msg.stamp = this->get_clock()->now();
    if (odom_) {
      msg.x = static_cast<float>(odom_->pose.pose.position.x);
      msg.y = static_cast<float>(odom_->pose.pose.position.y);
      // 四元数 -> yaw（与 Python 版同一公式，去掉 tf2 链接依赖）
      const auto &q = odom_->pose.pose.orientation;
      double siny = 2.0 * (q.w * q.z + q.x * q.y);
      double cosy = 1.0 - 2.0 * (q.y * q.y + q.z * q.z);
      msg.yaw = static_cast<float>(std::atan2(siny, cosy));
    }
    pub_->publish(msg);
  }
  rclcpp::Subscription<Odometry>::SharedPtr odom_sub_;
  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr batt_sub_, clean_sub_;
  rclcpp::Publisher<RobotStatus>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  Odometry::SharedPtr odom_;
  std::string robot_id_;
  float battery_ = 100.0;
  bool cleaning_ = false;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<RobotStatusNode>());
  rclcpp::shutdown();
  return 0;
}
