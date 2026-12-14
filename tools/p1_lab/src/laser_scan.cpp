#include "laser_scan.hpp"

#include <cmath>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>

namespace laserlab {

namespace {

// 把 "inf" / "-inf" / "nan" 这些文本也当成数读进来 —— 真机日志里它们很常见
float parse_range(const std::string& tok) {
  if (tok == "inf" || tok == "Inf" || tok == "+inf") {
    return std::numeric_limits<float>::infinity();
  }
  if (tok == "nan" || tok == "NaN") {
    return std::numeric_limits<float>::quiet_NaN();
  }
  return std::stof(tok);
}

}  // namespace

bool is_valid(float r, float range_min, float range_max) {
  // 写成「同时满足」而不是「不满足的取反」：NaN 会让取反逻辑全票通过
  return std::isfinite(r) && r >= range_min && r <= range_max;
}

ScanLog load_scan_log(const std::string& path) {
  std::ifstream in(path);
  if (!in) {
    throw std::runtime_error("打不开文件: " + path);
  }

  ScanLog log;
  std::string line;
  std::getline(in, line);  // 表头

  // 用 seq 找帧：日志可能乱序，也可能中间缺帧
  std::vector<int> index;   // index[frame_no] = frames 里的下标
  while (std::getline(in, line)) {
    if (line.empty()) continue;
    std::istringstream ss(line);
    std::string cell;
    std::vector<std::string> cols;
    while (std::getline(ss, cell, ',')) cols.push_back(cell);
    if (cols.size() < 5) continue;          // 半行就丢掉，不崩

    const int seq = std::stoi(cols[0]);
    const int beam = std::stoi(cols[2]);
    const float r = parse_range(cols[4]);

    if (seq >= static_cast<int>(index.size())) {
      index.resize(seq + 1, -1);
    }
    if (index[seq] < 0) {
      index[seq] = static_cast<int>(log.frames.size());
      ScanFrame f;
      f.seq = seq;
      f.stamp = std::stod(cols[1]);
      log.frames.push_back(std::move(f));
    }
    ScanFrame& f = log.frames[index[seq]];
    if (beam >= static_cast<int>(f.ranges.size())) {
      f.ranges.resize(beam + 1, std::numeric_limits<float>::quiet_NaN());
    }
    f.ranges[beam] = r;
  }
  return log;
}

FrameStats analyze(const ScanFrame& frame, const ScanLog& log) {
  FrameStats st;
  st.seq = frame.seq;
  st.total = static_cast<int>(frame.ranges.size());

  double sum = 0.0;
  for (int i = 0; i < st.total; ++i) {
    const float r = frame.ranges[i];
    if (is_valid(r, log.range_min, log.range_max)) {
      ++st.valid;
      sum += r;
      if (st.valid == 1 || r < st.min_range) {
        st.min_range = r;
        st.min_angle_deg = log.angle_min_deg + i * log.angle_increment_deg;
      }
    } else if (r == 0.0f || !std::isfinite(r)) {
      if (r == 0.0f) ++st.dropped_zero; else ++st.dropped_far;
    } else {
      ++st.dropped_far;   // 小于 range_min 或大于 range_max
    }
  }
  st.mean_range = st.valid > 0 ? static_cast<float>(sum / st.valid) : 0.0f;
  return st;
}

std::vector<int> histogram(const ScanLog& log, int bins, float lo, float hi) {
  std::vector<int> hist(bins, 0);
  if (bins <= 0 || hi <= lo) return hist;
  const float step = (hi - lo) / bins;
  for (const ScanFrame& f : log.frames) {
    for (float r : f.ranges) {
      if (!is_valid(r, log.range_min, log.range_max)) continue;
      int b = static_cast<int>((r - lo) / step);
      if (b < 0) b = 0;
      if (b >= bins) b = bins - 1;   // 最后一格右闭
      ++hist[b];
    }
  }
  return hist;
}

}  // namespace laserlab
