// P1 激光扫描统计器 —— 数据层
//
// 字段照抄 sensor_msgs::msg::LaserScan：真机上这几个量就是消息里的那几个量，
// 只是这里用 std::vector 代替了 ROS 的定长数组，用不到 ROS 也能跑。
#pragma once

#include <string>
#include <vector>

namespace laserlab {

// 一帧扫描：seq + 时间戳 + 360 个测距值（m）
struct ScanFrame {
  int seq = 0;
  double stamp = 0.0;
  std::vector<float> ranges;
};

// 一整段日志：帧序列 + 所有帧共用的几何参数
struct ScanLog {
  float angle_min_deg = -180.0f;
  float angle_increment_deg = 1.0f;
  float range_min = 0.12f;   // 小于它算「贴脸」，量不到
  float range_max = 8.0f;    // 大于它算「没回波」
  std::vector<ScanFrame> frames;
};

// 一帧的统计结果
struct FrameStats {
  int seq = 0;
  int total = 0;
  int valid = 0;
  int dropped_zero = 0;      // 0.0：掉线 / 遮到镜头
  int dropped_far = 0;       // inf 或 > range_max：超出量程
  float min_range = 0.0f;    // 最近障碍
  float min_angle_deg = 0.0f;
  float mean_range = 0.0f;
};

// 读 CSV：frame,stamp,beam,angle_deg,range_m
ScanLog load_scan_log(const std::string& path);

// 有效值判定：一个束要同时满足「量得到」和「在量程内」
bool is_valid(float r, float range_min, float range_max);

// 单帧统计（空帧返回 total=0 的全零结果，不抛异常）
FrameStats analyze(const ScanFrame& frame, const ScanLog& log);

// 全部帧的直方图：把有效距离按 [lo, hi) 等宽分 bins 格
std::vector<int> histogram(const ScanLog& log, int bins, float lo, float hi);

}  // namespace laserlab
