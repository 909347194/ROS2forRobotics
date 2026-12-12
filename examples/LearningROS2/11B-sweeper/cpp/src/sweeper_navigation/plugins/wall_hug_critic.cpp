#include "sweeper_navigation/wall_hug_critic.hpp"
#include <cmath>

namespace sweeper_navigation {

void WallHugCritic::onInit() {
  // node_ 是基类的 WeakPtr，先 lock 拿到 LifecycleNode
  auto nh = node_.lock();
  if (!nh) return;
  const std::string prefix = dwb_plugin_name_ + "." + name_;
  // scale 已被基类声明；这里声明本 critic 的两个自定义参数
  if (!nh->has_parameter(prefix + ".desired_wall_dist"))
    nh->declare_parameter(prefix + ".desired_wall_dist", 0.3);
  if (!nh->has_parameter(prefix + ".weight"))
    nh->declare_parameter(prefix + ".weight", 1.0);
  desired_wall_dist_ = nh->get_parameter(prefix + ".desired_wall_dist").as_double();
  weight_ = nh->get_parameter(prefix + ".weight").as_double();
  RCLCPP_INFO(nh->get_logger(), "WallHugCritic onInit: dist=%.2f weight=%.2f",
              desired_wall_dist_, weight_);
}

double WallHugCritic::scoreTrajectory(const dwb_msgs::msg::Trajectory2D &traj) {
  // 教学版：以轨迹中点相对原点的距离为「离墙程度」近似。
  // 真实实现应查询 costmap 中每个轨迹点到最近障碍的距离。
  if (traj.poses.empty()) return 0.0;
  // Trajectory2D.poses 是 Pose2D 数组，直接 .x/.y（不是 .pose.position）
  const auto &p = traj.poses[traj.poses.size() / 2];
  double dist = std::hypot(p.x, p.y);
  // 越接近期望距离代价越低（二次函数，平滑）
  double cost = weight_ * std::pow(dist - desired_wall_dist_, 2);
  return cost;   // Nav2 约定：cost 越小越好
}

}  // namespace sweeper_navigation

PLUGINLIB_EXPORT_CLASS(sweeper_navigation::WallHugCritic, dwb_core::TrajectoryCritic)
