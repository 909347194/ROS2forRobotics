// laserlib：从 P1 抽出来的可复用激光统计库
//
// 这里不放 main、不读 argv、不打印 —— 只做计算。谁来调用都行：
// 命令行工具（consumer/）或 ROS2 节点（ws/src/laser_stats_ros/）。
#pragma once

#include <string>
#include <vector>

namespace laserlib {

struct ScanStats {
  int total = 0;
  int valid = 0;
  int dropped_zero = 0;
  int dropped_far = 0;
  float min_range = 0.0f;
  float min_angle_deg = 0.0f;
  float mean_range = 0.0f;
};

// 一个测距值算不算「量得到」：必须有限、且落在 [range_min, range_max] 内
bool is_valid(float r, float range_min, float range_max);

// 核心计算：与 ROS 无关，纯函数
ScanStats compute_stats(const std::vector<float>& ranges,
                        float angle_min_deg, float angle_increment_deg,
                        float range_min, float range_max);

// 直方图：把有效距离按 [lo, hi) 等宽分 bins 格
std::vector<int> histogram(const std::vector<float>& ranges,
                           float range_min, float range_max,
                           int bins, float lo, float hi);

// 读 P1 那种 CSV（frame,stamp,beam,angle_deg,range_m），返回指定帧的 ranges
std::vector<float> load_frame(const std::string& path, int frame_seq);

}  // namespace laserlib
