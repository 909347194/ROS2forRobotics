#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"
#include <chrono>
using namespace std::chrono_literals;
class Talker : public rclcpp::Node {
public:
  Talker() : Node("talker") {
    this->declare_parameter<double>("rate_hz", 2.0);
    double hz = this->get_parameter("rate_hz").as_double();
    auto period = std::chrono::milliseconds(static_cast<int>(1000.0 / hz));
    pub_ = this->create_publisher<std_msgs::msg::String>("chatter", 10);
    timer_ = this->create_wall_timer(period, [this](){
      auto msg = std_msgs::msg::String();
      msg.data = "hello " + std::to_string(count_++);
      pub_->publish(msg);
      RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", msg.data.c_str());
    });
    RCLCPP_INFO(this->get_logger(), "talker up: %.1f Hz", hz);
  }
private:
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  size_t count_ = 0;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Talker>());
  rclcpp::shutdown();
  return 0;
}
