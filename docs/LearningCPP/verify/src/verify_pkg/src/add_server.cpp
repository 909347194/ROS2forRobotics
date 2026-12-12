#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/srv/add_two_ints.hpp"
using Add = example_interfaces::srv::AddTwoInts;
class AddServer : public rclcpp::Node {
public:
  AddServer() : Node("add_server") {
    srv_ = create_service<Add>("add_two_ints",
      [this](std::shared_ptr<Add::Request> req,
             std::shared_ptr<Add::Response> res) {
        res->sum = req->a + req->b;
        RCLCPP_INFO(get_logger(), "%ld + %ld = %ld", req->a, req->b, res->sum);
      });
    RCLCPP_INFO(get_logger(), "add_server ready on /add_two_ints");
  }
private:
  rclcpp::Service<Add>::SharedPtr srv_;
};
int main(int argc, char** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<AddServer>());
  rclcpp::shutdown();
  return 0;
}
