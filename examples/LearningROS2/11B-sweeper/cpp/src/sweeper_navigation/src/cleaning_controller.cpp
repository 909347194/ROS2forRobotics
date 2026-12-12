// 清扫调度器（C++ 对照版）—— 与 Python cleaning_controller.py 一一对应
#include "rclcpp/rclcpp.hpp"
#include "rclcpp/qos.hpp"
#include "sweeper_msgs/msg/clean_zone.hpp"
#include "sweeper_msgs/msg/robot_status.hpp"
#include "sweeper_msgs/srv/start_clean.hpp"
#include <chrono>
#include <string>
#include <vector>

using namespace std::chrono_literals;
using CleanZone = sweeper_msgs::msg::CleanZone;
using RobotStatus = sweeper_msgs::msg::RobotStatus;
using StartClean = sweeper_msgs::srv::StartClean;

class CleaningController : public rclcpp::Node {
public:
  CleaningController() : Node("cleaning_controller") {
    // 参数声明（与 Python 版同名同默认值）
    this->declare_parameter<std::vector<std::string>>("zones",
      {"living_room,0.0,0.0,2.0,2.0,1.0", "kitchen,2.0,1.0,1.5,1.5,0.8"});
    this->declare_parameter<double>("battery_low_pct", 20.0);
    this->declare_parameter<double>("task_interval_sec", 8.0);
    battery_low_ = this->get_parameter("battery_low_pct").as_double();
    parse_zones(this->get_parameter("zones").as_string_array());

    // QoS：状态用 best_effort
    auto qos = rclcpp::QoS(10)
      .reliability(rclcpp::ReliabilityPolicy::BestEffort)
      .durability(rclcpp::DurabilityPolicy::Volatile);
    status_sub_ = this->create_subscription<RobotStatus>(
      "/robot_status", qos,
      [this](const RobotStatus::SharedPtr msg) { on_status(msg); });
    zone_pub_ = this->create_publisher<CleanZone>("/clean_zone", 10);
    client_ = this->create_client<StartClean>("/start_clean");

    double interval = this->get_parameter("task_interval_sec").as_double();
    timer_ = this->create_wall_timer(
      std::chrono::milliseconds(static_cast<int>(interval * 1000)),
      [this]() { dispatch_next(); });
    RCLCPP_INFO(this->get_logger(), "cleaning_controller up: %zu zones, low=%f%%",
                zones_.size(), battery_low_);
  }

private:
  void parse_zones(const std::vector<std::string>& rows) {
    for (const auto& row : rows) {
      std::vector<std::string> p;
      std::stringstream ss(row); std::string item;
      while (std::getline(ss, item, ',')) p.push_back(item);
      if (p.size() != 6) { RCLCPP_WARN(this->get_logger(), "bad zone: %s", row.c_str()); continue; }
      CleanZone z;
      z.zone_id = p[0];
      z.x = std::stof(p[1]); z.y = std::stof(p[2]);
      z.width = std::stof(p[3]); z.height = std::stof(p[4]);
      z.priority = std::stof(p[5]);
      zones_.push_back(z);
    }
  }
  void on_status(const RobotStatus::SharedPtr msg) {
    status_ = msg;
    RCLCPP_DEBUG(this->get_logger(), "status: (%.2f,%.2f) batt=%.0f%%",
                 msg->x, msg->y, msg->battery_pct);
  }
  void dispatch_next() {
    if (zones_.empty()) return;
    if (status_ && status_->battery_pct < battery_low_) {
      RCLCPP_WARN(this->get_logger(), "battery low: skip");
      return;
    }
    if (!client_->wait_for_service(1s)) {
      RCLCPP_WARN(this->get_logger(), "StartClean not available");
      return;
    }
    auto zone = zones_[idx_ % zones_.size()];
    idx_++;
    zone_pub_->publish(zone);
    auto req = std::make_shared<StartClean::Request>();
    req->zone_id = zone.zone_id;
    // 异步调用，回调里不阻塞
    auto future = client_->async_send_request(req,
      [this, id = zone.zone_id](rclcpp::Client<StartClean>::SharedFuture f) {
        auto res = f.get();
        if (res->accepted)
          RCLCPP_INFO(this->get_logger(), "zone %s accepted: %s", id.c_str(), res->message.c_str());
        else
          RCLCPP_WARN(this->get_logger(), "zone %s rejected: %s", id.c_str(), res->message.c_str());
      });
    RCLCPP_INFO(this->get_logger(), "dispatched zone: %s", zone.zone_id.c_str());
  }

  rclcpp::Subscription<RobotStatus>::SharedPtr status_sub_;
  rclcpp::Publisher<CleanZone>::SharedPtr zone_pub_;
  rclcpp::Client<StartClean>::SharedPtr client_;
  rclcpp::TimerBase::SharedPtr timer_;
  std::vector<CleanZone> zones_;
  RobotStatus::SharedPtr status_;
  size_t idx_ = 0;
  double battery_low_ = 20.0;
};

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<CleaningController>());
  rclcpp::shutdown();
  return 0;
}
