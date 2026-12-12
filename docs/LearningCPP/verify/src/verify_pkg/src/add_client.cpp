#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/srv/add_two_ints.hpp"
#include <chrono>
using namespace std::chrono_literals;
using Add = example_interfaces::srv::AddTwoInts;
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("add_client");
  auto client = node->create_client<Add>("add_two_ints");
  while (!client->wait_for_service(1s)) {
    if (!rclcpp::ok()) return 1;
    RCLCPP_INFO(node->get_logger(), "waiting for service...");
  }
  auto req = std::make_shared<Add::Request>();
  req->a = 2; req->b = 3;
  auto future = client->async_send_request(req);
  if (rclcpp::spin_until_future_complete(node, future) ==
      rclcpp::FutureReturnCode::SUCCESS) {
    RCLCPP_INFO(node->get_logger(), "sum: %ld", future.get()->sum);
  } else {
    RCLCPP_ERROR(node->get_logger(), "failed to call service");
  }
  rclcpp::shutdown();
  return 0;
}
