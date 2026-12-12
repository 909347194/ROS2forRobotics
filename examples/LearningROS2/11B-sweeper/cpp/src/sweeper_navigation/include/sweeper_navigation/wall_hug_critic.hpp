#ifndef SWEEPER_NAVIGATION__WALL_HUG_CRITIC_HPP_
#define SWEEPER_NAVIGATION__WALL_HUG_CRITIC_HPP_

#include <memory>
#include <string>
#include "dwb_core/trajectory_critic.hpp"
#include "nav2_util/lifecycle_node.hpp"
#include "nav2_util/node_utils.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"

namespace sweeper_navigation {

/**
 * 沿墙 critic：给「离墙距离接近期望值」的轨迹打低分（cost 小 = 好）。
 * 继承 dwb_core::TrajectoryCritic，由 pluginlib 动态加载进 DWBLocalPlanner。
 */
class WallHugCritic : public dwb_core::TrajectoryCritic {
public:
  // Jazzy 基类：initialize() 非虚，派生类覆盖 onInit() 读参数
  void onInit() override;
  double scoreTrajectory(const dwb_msgs::msg::Trajectory2D &traj) override;

private:
  double desired_wall_dist_{0.3};   // 期望离墙 0.3 m
  double weight_{1.0};
};

}  // namespace sweeper_navigation
#endif
