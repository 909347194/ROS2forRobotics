// P1 主程序：读一段扫描日志，按帧出统计，最后给一张全段直方图
//
//   ./scan_stats data/scan_room.csv
//   ./scan_stats data/scan_room.csv --bins 16 --csv out/stats.csv
#include "laser_scan.hpp"

#include <cmath>
#include <cstdio>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using laserlab::FrameStats;
using laserlab::ScanLog;

namespace {

void print_table(const std::vector<FrameStats>& stats) {
  std::printf("%-6s %6s %6s %8s %10s %9s %11s\n",
              "frame", "valid", "drop0", "dropFar", "min_range", "@angle", "mean_range");
  for (const FrameStats& st : stats) {
    std::printf("%-6d %6d %6d %8d %10.3f %8.0f° %11.3f\n",
                st.seq, st.valid, st.dropped_zero, st.dropped_far,
                st.min_range, st.min_angle_deg, st.mean_range);
  }
}

void print_histogram(const std::vector<int>& hist, float lo, float hi) {
  const int bins = static_cast<int>(hist.size());
  const float step = (hi - lo) / bins;
  int peak = 1;
  for (int v : hist) peak = std::max(peak, v);

  for (int i = 0; i < bins; ++i) {
    const float a = lo + i * step;
    const float b = a + step;
    const int bar = static_cast<int>(std::lround(40.0 * hist[i] / peak));
    std::string s(static_cast<size_t>(bar), '#');
    std::printf("  %4.1f-%4.1f m  %-40s %5d\n", a, b, s.c_str(), hist[i]);
  }
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "用法: %s <scan.csv> [--bins N] [--csv out.csv]\n", argv[0]);
    return 1;
  }
  std::string path = argv[1];
  int bins = 16;
  std::string out_csv;
  for (int i = 2; i < argc; ++i) {
    const std::string arg = argv[i];
    if (arg == "--bins" && i + 1 < argc) bins = std::stoi(argv[++i]);
    else if (arg == "--csv" && i + 1 < argc) out_csv = argv[++i];
  }

  ScanLog log;
  try {
    log = laserlab::load_scan_log(path);
  } catch (const std::exception& e) {
    std::fprintf(stderr, "读日志失败: %s\n", e.what());
    return 2;
  }
  if (log.frames.empty()) {
    std::fprintf(stderr, "日志里没有帧\n");
    return 2;
  }

  // 几何参数从第一帧的束数反推：真机就是 angle_increment = (max-min)/(n-1)
  const int beams = static_cast<int>(log.frames.front().ranges.size());

  std::vector<FrameStats> stats;
  stats.reserve(log.frames.size());
  int total_beams = 0, total_valid = 0, total_zero = 0, total_far = 0;
  float global_min = 1e9f, global_min_angle = 0.0f;
  for (const auto& f : log.frames) {
    const FrameStats st = laserlab::analyze(f, log);
    stats.push_back(st);
    total_beams += st.total;
    total_valid += st.valid;
    total_zero += st.dropped_zero;
    total_far += st.dropped_far;
    if (st.valid > 0 && st.min_range < global_min) {
      global_min = st.min_range;
      global_min_angle = st.min_angle_deg;
    }
  }

  std::printf("日志: %s\n", path.c_str());
  std::printf("规模: %zu 帧 × %d 束   角度 %.0f°..%.0f° 步进 %.0f°   量程 %.2f..%.2f m\n\n",
              log.frames.size(), beams, log.angle_min_deg,
              log.angle_min_deg + (beams - 1) * log.angle_increment_deg,
              log.angle_increment_deg, log.range_min, log.range_max);
  print_table(stats);

  std::printf("\n汇总: 有效 %d / %d (%.1f%%)   掉线 %d   超量程 %d\n",
              total_valid, total_beams, 100.0 * total_valid / total_beams,
              total_zero, total_far);
  std::printf("最近障碍: %.3f m @ %.0f°   全段平均: %.3f m\n\n",
              global_min, global_min_angle,
              total_valid ? [&] {
                double s = 0.0;
                for (const auto& f : log.frames)
                  for (float r : f.ranges)
                    if (laserlab::is_valid(r, log.range_min, log.range_max)) s += r;
                return s / total_valid;
              }() : 0.0);

  const std::vector<int> hist = laserlab::histogram(log, bins, 0.0f, log.range_max);
  std::printf("距离直方图（%d 格，0..%.1f m，每格 %.2f m）\n", bins, log.range_max,
              log.range_max / bins);
  print_histogram(hist, 0.0f, log.range_max);

  if (!out_csv.empty()) {
    std::ofstream out(out_csv);
    out << "frame,valid,drop0,drop_far,min_range,min_angle_deg,mean_range\n";
    for (const FrameStats& st : stats) {
      out << st.seq << ',' << st.valid << ',' << st.dropped_zero << ','
          << st.dropped_far << ',' << st.min_range << ','
          << st.min_angle_deg << ',' << st.mean_range << '\n';
    }
    std::printf("\n已写出 %s（%zu 行）\n", out_csv.c_str(), stats.size());
  }
  return 0;
}
