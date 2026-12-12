#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/lifecycle_node.hpp"
#include "std_msgs/msg/string.hpp"
#include <chrono>
using namespace std::chrono_literals;
using CallbackReturn = rclcpp_lifecycle::node_interfaces::LifecycleNodeInterface::CallbackReturn;
using State = rclcpp_lifecycle::State;
class LifeNode : public rclcpp_lifecycle::LifecycleNode {
public:
  LifeNode() : LifecycleNode("life_node") {}
  CallbackReturn on_configure(const State &) override {
    pub_ = create_publisher<std_msgs::msg::String>("life_chatter", 10);
    RCLCPP_INFO(get_logger(), "on_configure: publisher created");
    return CallbackReturn::SUCCESS;
  }
  CallbackReturn on_activate(const State &) override {
    pub_->on_activate();
    timer_ = create_wall_timer(1s, [this](){
      std_msgs::msg::String msg;
      msg.data = "alive";
      pub_->publish(msg);
      RCLCPP_INFO(get_logger(), "publishing on life_chatter");
    });
    RCLCPP_INFO(get_logger(), "on_activate: timer started");
    return CallbackReturn::SUCCESS;
  }
  CallbackReturn on_deactivate(const State &) override {
    timer_->cancel();
    pub_->on_deactivate();
    RCLCPP_INFO(get_logger(), "on_deactivate: timer stopped");
    return CallbackReturn::SUCCESS;
  }
  CallbackReturn on_cleanup(const State &) override {
    pub_.reset();
    RCLCPP_INFO(get_logger(), "on_cleanup: publisher reset");
    return CallbackReturn::SUCCESS;
  }
  CallbackReturn on_shutdown(const State &) override {
    RCLCPP_INFO(get_logger(), "on_shutdown");
    return CallbackReturn::SUCCESS;
  }
private:
  rclcpp_lifecycle::LifecyclePublisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  auto node = std::make_shared<LifeNode>();
  rclcpp::spin(node->get_node_base_interface());
  rclcpp::shutdown();
  return 0;
}
