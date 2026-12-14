// 另一个工程：只写 find_package(laserlib)，不碰 P1 的任何源码
//
//   ./scan_report ../../p1_lab/data/scan_room.csv 3
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include <laserlib/stats.hpp>

int main(int argc, char** argv) {
  const std::string path = argc > 1 ? argv[1] : "../../p1_lab/data/scan_room.csv";
  const int frame = argc > 2 ? std::atoi(argv[2]) : 0;

  std::vector<float> ranges;
  try {
    ranges = laserlib::load_frame(path, frame);
  } catch (const std::exception& e) {
    std::fprintf(stderr, "读帧失败: %s\n", e.what());
    return 2;
  }

  const laserlib::ScanStats st = laserlib::compute_stats(ranges, -180.0f, 1.0f, 0.12f, 8.0f);
  std::printf("帧 %d: 束数 %d  有效 %d  掉线 %d  超量程 %d\n",
              frame, st.total, st.valid, st.dropped_zero, st.dropped_far);
  std::printf("  最近障碍 %.3f m @ %.0f°   平均 %.3f m\n",
              st.min_range, st.min_angle_deg, st.mean_range);

  const std::vector<int> hist = laserlib::histogram(ranges, 0.12f, 8.0f, 8, 0.0f, 8.0f);
  std::printf("  直方图(8 格, 1 m/格):");
  for (int v : hist) std::printf(" %d", v);
  std::printf("\n");
  return 0;
}
