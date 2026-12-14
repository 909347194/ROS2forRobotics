#include "laserlib/stats.hpp"

#include <cmath>
#include <fstream>
#include <limits>
#include <sstream>
#include <stdexcept>

namespace laserlib {

namespace {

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
  return std::isfinite(r) && r >= range_min && r <= range_max;
}

ScanStats compute_stats(const std::vector<float>& ranges,
                        float angle_min_deg, float angle_increment_deg,
                        float range_min, float range_max) {
  ScanStats st;
  st.total = static_cast<int>(ranges.size());

  double sum = 0.0;
  for (int i = 0; i < st.total; ++i) {
    const float r = ranges[static_cast<size_t>(i)];
    if (is_valid(r, range_min, range_max)) {
      ++st.valid;
      sum += r;
      if (st.valid == 1 || r < st.min_range) {
        st.min_range = r;
        st.min_angle_deg = angle_min_deg + i * angle_increment_deg;
      }
    } else if (r == 0.0f) {
      ++st.dropped_zero;
    } else {
      ++st.dropped_far;   // inf、NaN、超量程、小于 range_min
    }
  }
  st.mean_range = st.valid > 0 ? static_cast<float>(sum / st.valid) : 0.0f;
  return st;
}

std::vector<int> histogram(const std::vector<float>& ranges,
                           float range_min, float range_max,
                           int bins, float lo, float hi) {
  std::vector<int> hist(static_cast<size_t>(bins > 0 ? bins : 0), 0);
  if (bins <= 0 || hi <= lo) return hist;
  const float step = (hi - lo) / bins;
  for (float r : ranges) {
    if (!is_valid(r, range_min, range_max)) continue;
    int b = static_cast<int>((r - lo) / step);
    if (b < 0) b = 0;
    if (b >= bins) b = bins - 1;
    ++hist[static_cast<size_t>(b)];
  }
  return hist;
}

std::vector<float> load_frame(const std::string& path, int frame_seq) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("打不开文件: " + path);

  std::vector<float> ranges;
  std::string line;
  std::getline(in, line);   // 表头
  while (std::getline(in, line)) {
    if (line.empty()) continue;
    std::istringstream ss(line);
    std::string cell;
    std::vector<std::string> cols;
    while (std::getline(ss, cell, ',')) cols.push_back(cell);
    if (cols.size() < 5) continue;
    if (std::stoi(cols[0]) != frame_seq) continue;

    const int beam = std::stoi(cols[2]);
    if (beam >= static_cast<int>(ranges.size())) {
      ranges.resize(static_cast<size_t>(beam) + 1,
                    std::numeric_limits<float>::quiet_NaN());
    }
    ranges[static_cast<size_t>(beam)] = parse_range(cols[4]);
  }
  if (ranges.empty()) throw std::runtime_error("没有第 " + std::to_string(frame_seq) + " 帧");
  return ranges;
}

}  // namespace laserlib
