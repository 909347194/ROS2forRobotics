// 节点本体：订阅 /scan（sensor_msgs/LaserScan），算完发布 /scan_stats（自定义消息）
#include <chrono>
#include <cmath>
#include <memory>
#include <string>

#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/laser_scan.hpp>

#include <laserlib/stats.hpp>

#include "laser_stats_ros/msg/laser_stats.hpp"

using namespace std::chrono_literals;

class LaserStatsNode : public rclcpp::Node {
 public:
  LaserStatsNode() : Node("laser_stats") {
    publisher_ = create_publisher<laser_stats_ros::msg::LaserStats>("scan_stats", 10);

    // SensorDataQoS：传感器消息的常规选择，best effort、丢旧不排队
    subscription_ = create_subscription<sensor_msgs::msg::LaserScan>(
        "scan", rclcpp::SensorDataQoS(),
        [this](sensor_msgs::msg::LaserScan::ConstSharedPtr msg) { on_scan(*msg); });

    RCLCPP_INFO(get_logger(), "laser_stats 启动：订阅 scan，发布 scan_stats");
  }

 private:
  void on_scan(const sensor_msgs::msg::LaserScan& msg) {
    const float kRad2Deg = 180.0f / static_cast<float>(M_PI);
    const laserlib::ScanStats st = laserlib::compute_stats(
        msg.ranges, msg.angle_min * kRad2Deg, msg.angle_increment * kRad2Deg,
        msg.range_min, msg.range_max);

    laser_stats_ros::msg::LaserStats out;
    out.header = msg.header;
    out.total = static_cast<uint32_t>(st.total);
    out.valid = static_cast<uint32_t>(st.valid);
    out.dropped_zero = static_cast<uint32_t>(st.dropped_zero);
    out.dropped_far = static_cast<uint32_t>(st.dropped_far);
    out.min_range = st.min_range;
    out.min_angle_deg = st.min_angle_deg;
    out.mean_range = st.mean_range;
    publisher_->publish(out);

    ++count_;
    if (count_ % 5 == 1) {   // 每 5 帧打一行，别刷屏
      RCLCPP_INFO(get_logger(),
                  "第 %d 帧: 有效 %d/%d  最近 %.3f m @ %.0f°  平均 %.3f m",
                  count_, st.valid, st.total, st.min_range,
                  st.min_angle_deg, st.mean_range);
    }
  }

  rclcpp::Publisher<laser_stats_ros::msg::LaserStats>::SharedPtr publisher_;
  rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr subscription_;
  int count_ = 0;
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<LaserStatsNode>());
  rclcpp::shutdown();
  return 0;
}
