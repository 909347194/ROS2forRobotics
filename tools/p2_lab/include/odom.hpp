// P2 里程计：轮速 -> 位姿轨迹
#pragma once

#include <string>
#include <vector>

#include "filter.hpp"
#include "pose.hpp"

namespace odomlab {

struct WheelSample {
  double t = 0.0;
  double v_left = 0.0;
  double v_right = 0.0;
};

// 轮距 L：差速底盘左右轮中心的距离，ω = (v_r - v_l) / L 就靠它
constexpr double kWheelBase = 0.30;

std::vector<WheelSample> load_wheel_csv(const std::string& path);
std::vector<Pose> load_truth_csv(const std::string& path);

struct OdomResult {
  std::vector<Pose> path;
  double length = 0.0;   // 走过的路程（m）
};

// 积分：v = (vl+vr)/2，ω = (vr-vl)/L，中值法更新位姿
// fl / fr 允许为 nullptr（不滤波），左右轮各一个滤波器实例 —— 别共用，否则会串状态
OdomResult integrate(const std::vector<WheelSample>& samples,
                     Filter* fl, Filter* fr, double wheelbase = kWheelBase);

// 把 [t0, t1) 内的采样替换成窗口开始前的最后一个值（用于「扣掉打滑段」）
std::vector<WheelSample> mask_window(const std::vector<WheelSample>& in,
                                     double t0, double t1);

}  // namespace odomlab
