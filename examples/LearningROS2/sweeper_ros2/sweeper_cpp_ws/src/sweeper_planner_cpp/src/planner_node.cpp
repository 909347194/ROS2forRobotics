// Planner node (C++): wraps four algorithms, mirrors the Python node interface.
#include "rclcpp/rclcpp.hpp"
#include "sweeper_interfaces/srv/plan_path.hpp"
#include "sweeper_interfaces/msg/waypoint.hpp"
#include "sweeper_interfaces/msg/path2_d.hpp"
#include "nav_msgs/msg/occupancy_grid.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "algorithm/astar.hpp"
#include "algorithm/bug.hpp"
#include "algorithm/coverage.hpp"
#include "algorithm/dwa.hpp"
#include <cmath>
#include <memory>

using namespace sweeper::algo;
using PlanPath = sweeper_interfaces::srv::PlanPath;
using Path2D = sweeper_interfaces::msg::Path2D;

class PlannerNode : public rclcpp::Node {
public:
    PlannerNode() : Node("sweeper_planner_cpp") {
        planner_ = this->declare_parameter<std::string>("planner", "astar");
        rr_ = this->declare_parameter<double>("robot_radius", 0.2);
        res_ = this->declare_parameter<double>("grid_resolution", 0.25);
        srv_ = this->create_service<PlanPath>("plan_path",
                   std::bind(&PlannerNode::on_plan, this,
                             std::placeholders::_1, std::placeholders::_2));
        plan_pub_ = this->create_publisher<Path2D>("plan", 10);
        cmd_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("cmd_vel", 10);
        odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
            "odom", 10, std::bind(&PlannerNode::on_odom, this, std::placeholders::_1));
        map_sub_ = this->create_subscription<nav_msgs::msg::OccupancyGrid>(
            "map", 10, std::bind(&PlannerNode::on_map, this, std::placeholders::_1));
        RCLCPP_INFO(this->get_logger(), "C++ planner ready, algorithm=%s", planner_.c_str());
    }
private:
    void on_map(const nav_msgs::msg::OccupancyGrid::SharedPtr msg) {
        double ox = msg->info.origin.position.x, oy = msg->info.origin.position.y;
        double res = msg->info.resolution;
        int w = msg->info.width, h = msg->info.height, step = std::max(1, w/60);
        obs_.clear();
        for (int iy = 0; iy < h; iy += step)
            for (int ix = 0; ix < w; ix += step)
                if (msg->data[iy*w+ix] > 50)
                    obs_.push_back({ox+ix*res, oy+iy*res, rr_});
    }
    void on_odom(const nav_msgs::msg::Odometry::SharedPtr msg) {
        x_[0] = msg->pose.pose.position.x;
        x_[1] = msg->pose.pose.position.y;
        x_[3] = msg->twist.twist.linear.x;
        x_[4] = msg->twist.twist.angular.z;
    }
    void on_plan(const std::shared_ptr<PlanPath::Request> req,
                 std::shared_ptr<PlanPath::Response> resp) {
        std::string planner = req->planner.empty() ? planner_ : req->planner;
        std::vector<double> rx, ry;
        if (planner == "astar") {
            std::vector<double> ox, oy;
            for (auto& o : obs_) { ox.push_back(o.x); oy.push_back(o.y); }
            ox.push_back(xmin()); ox.push_back(xmax()); ox.push_back(xmin()); ox.push_back(xmax());
            oy.push_back(ymin()); oy.push_back(ymax()); oy.push_back(ymax()); oy.push_back(ymin());
            AStarPlanner p(ox, oy, res_, rr_);
            auto r = p.planning(req->sx, req->sy, req->gx, req->gy);
            rx = r.first; ry = r.second;
        } else if (planner == "bug") {
            BugPlanner p({req->sx, req->sy}, {req->gx, req->gy}, obs_, res_*2, rr_);
            auto r = p.planning(); rx = r.first; ry = r.second;
        } else if (planner == "coverage") {
            CoveragePlanner p(xmin(), xmax(), ymin(), ymax(), obs_, res_*2, rr_);
            auto r = p.planning(); rx = r.first; ry = r.second;
        } else {
            resp->success = false;
            resp->message = "unknown planner: " + planner;
            return;
        }
        Path2D path;
        path.planner = planner;
        double len = 0.0;
        for (size_t i = 0; i < rx.size(); ++i) {
            sweeper_interfaces::msg::Waypoint wp;
            wp.x = rx[i]; wp.y = ry[i];
            if (i > 0) len += std::hypot(rx[i]-rx[i-1], ry[i]-ry[i-1]);
            path.waypoints.push_back(wp);
        }
        path.length = len;
        resp->success = !rx.empty();
        resp->message = planner + ": " + std::to_string(rx.size()) + " waypoints";
        resp->path = path;
        plan_pub_->publish(path);
    }
    double xmin() const { return -4.0; }
    double xmax() const { return 4.0; }
    double ymin() const { return -4.0; }
    double ymax() const { return 4.0; }

    std::string planner_;
    double rr_, res_;
    State x_{0,0,0,0,0};
    std::vector<CircleObstacle> obs_;
    rclcpp::Service<PlanPath>::SharedPtr srv_;
    rclcpp::Publisher<Path2D>::SharedPtr plan_pub_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_pub_;
    rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;
    rclcpp::Subscription<nav_msgs::msg::OccupancyGrid>::SharedPtr map_sub_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<PlannerNode>());
    rclcpp::shutdown();
    return 0;
}
