#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "action_tutorials_interfaces/action/fibonacci.hpp"
#include <thread>
#include <chrono>
using namespace std::chrono_literals;
using Fibonacci = action_tutorials_interfaces::action::Fibonacci;
using GoalHandleFib = rclcpp_action::ServerGoalHandle<Fibonacci>;
class FibServer : public rclcpp::Node {
public:
  FibServer() : Node("fib_server") {
    using namespace std::placeholders;
    server_ = rclcpp_action::create_server<Fibonacci>(
      this, "fibonacci",
      std::bind(&FibServer::handle_goal, this, _1, _2),
      std::bind(&FibServer::handle_cancel, this, _1),
      std::bind(&FibServer::handle_accepted, this, _1));
    RCLCPP_INFO(get_logger(), "fib_server ready on /fibonacci");
  }
private:
  rclcpp_action::GoalResponse handle_goal(
      const rclcpp_action::GoalUUID &, std::shared_ptr<const Fibonacci::Goal> goal) {
    RCLCPP_INFO(get_logger(), "Received goal order=%d", goal->order);
    if (goal->order > 40) return rclcpp_action::GoalResponse::REJECT;
    return rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE;
  }
  rclcpp_action::CancelResponse handle_cancel(
      const std::shared_ptr<GoalHandleFib>) {
    RCLCPP_INFO(get_logger(), "Received cancel request");
    return rclcpp_action::CancelResponse::ACCEPT;
  }
  void handle_accepted(const std::shared_ptr<GoalHandleFib> gh) {
    std::thread{[this, gh](){ execute(gh); }}.detach();
  }
  void execute(const std::shared_ptr<GoalHandleFib> gh) {
    auto feedback = std::make_shared<Fibonacci::Feedback>();
    auto result = std::make_shared<Fibonacci::Result>();
    rclcpp::Rate rate(500ms);
    for (int i = 1; i <= gh->get_goal()->order && rclcpp::ok(); ++i) {
      if (gh->is_canceling()) {
        result->sequence = feedback->partial_sequence;
        gh->canceled(result);
        RCLCPP_INFO(get_logger(), "Goal canceled at step %d", i);
        return;
      }
      feedback->partial_sequence.push_back(i);
      gh->publish_feedback(feedback);
      rate.sleep();
    }
    result->sequence = feedback->partial_sequence;
    gh->succeed(result);
    RCLCPP_INFO(get_logger(), "Goal succeeded, %zu steps",
                result->sequence.size());
  }
  rclcpp_action::Server<Fibonacci>::SharedPtr server_;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<FibServer>());
  rclcpp::shutdown();
  return 0;
}
