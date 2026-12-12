#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "action_tutorials_interfaces/action/fibonacci.hpp"
using Fibonacci = action_tutorials_interfaces::action::Fibonacci;
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("fib_client");
  auto client = rclcpp_action::create_client<Fibonacci>(node, "fibonacci");
  if (!client->wait_for_action_server(std::chrono::seconds(5))) {
    RCLCPP_ERROR(node->get_logger(), "action server not available");
    return 1;
  }
  auto goal = Fibonacci::Goal();
  goal.order = 10;
  auto opt = rclcpp_action::Client<Fibonacci>::SendGoalOptions();
  opt.goal_response_callback = [node](auto future) {
    auto gh = future.get();
    if (gh) RCLCPP_INFO(node->get_logger(), "Goal accepted");
    else RCLCPP_ERROR(node->get_logger(), "Goal rejected");
  };
  opt.feedback_callback = [node](auto, auto fb) {
    RCLCPP_INFO(node->get_logger(), "Feedback: [%zu steps]",
                fb->partial_sequence.size());
  };
  opt.result_callback = [node](const auto &result) {
    RCLCPP_INFO(node->get_logger(), "Result code=%d, sequence size=%zu",
                static_cast<int>(result.code), result.result->sequence.size());
  };
  client->async_send_goal(goal, opt);
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
