// P3 主程序：读地图 -> 跑 A* -> 打印路径、扩展统计与搜索过程
//
//   ./astar maps/room20.txt --every 40
//   ./astar maps/room20.txt --four        # 只允许上下左右
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "astar.hpp"
#include "grid.hpp"

using namespace gridlab;

namespace {

void print_frame(const std::string& frame, int w, int h, int expanded) {
  std::printf("--- 扩展 %d 个节点 ---\n", expanded);
  for (int y = 0; y < h; ++y) {
    std::printf("%s\n", frame.substr(static_cast<size_t>(y * w), static_cast<size_t>(w)).c_str());
  }
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 2) {
    std::fprintf(stderr, "用法: %s <map.txt> [--every N] [--four] [--path]\n", argv[0]);
    return 1;
  }
  const std::string map_path = argv[1];
  int every = 0;
  bool four = false, show_path = false;
  for (int i = 2; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--every" && i + 1 < argc) every = std::stoi(argv[++i]);
    else if (a == "--four") four = true;
    else if (a == "--path") show_path = true;
  }

  Grid grid;
  try {
    grid = Grid::load(map_path);
  } catch (const std::exception& e) {
    std::fprintf(stderr, "读地图失败: %s\n", e.what());
    return 2;
  }

  std::printf("地图: %s   %d×%d   起点 (%d,%d)  终点 (%d,%d)\n\n",
              map_path.c_str(), grid.width(), grid.height(),
              grid.start().x, grid.start().y, grid.goal().x, grid.goal().y);

  const PlanResult eight = plan(grid, four ? 0 : every, false);
  const PlanResult four_r = plan(grid, four ? every : 0, true);
  const PlanResult& primary = four ? four_r : eight;

  std::printf("%-8s %9s %6s %9s %8s %8s %9s\n",
              "邻域", "路径长", "步数", "扩展节点", "入队", "旧条目", "峰值open");
  std::printf("%-8s %9.2f %6zu %9d %8d %8d %9d\n", "八邻域", eight.cost, eight.path.size(),
              eight.expanded, eight.pushed, eight.skipped, eight.max_open);
  std::printf("%-8s %9.2f %6zu %9d %8d %8d %9d\n", "四邻域", four_r.cost, four_r.path.size(),
              four_r.expanded, four_r.pushed, four_r.skipped, four_r.max_open);

  if (!primary.found) {
    std::printf("\n没找到路径（八邻域）。\n");
    return 0;
  }

  if (show_path) {
    std::printf("\n路径（%zu 步）:\n", primary.path.size());
    for (std::size_t i = 0; i < primary.path.size(); ++i) {
      std::printf("(%2d,%2d)%s", primary.path[i].x, primary.path[i].y,
                  (i + 1) % 6 == 0 || i + 1 == primary.path.size() ? "\n" : " ");
    }
  }

  if (!primary.frames.empty()) {
    std::printf("\n%s 搜索过程（每 %d 次扩展一张）\n", four ? "四邻域" : "八邻域", every);
    std::printf("图例: # 墙   . 空地   o 开放集   x 已扩展   * 最近 24 个   S/G 起终点\n\n");
    for (std::size_t i = 0; i < primary.frames.size(); ++i) {
      print_frame(primary.frames[i], grid.width(), grid.height(), every * static_cast<int>(i + 1));
      std::printf("\n");
    }
  }

  // 终点处的最后一张快照：把最终路径画上去，看清「搜过的」和「走通的」差多少
  std::printf("结论: %s走了 %.1f 步，扩展了 %d 个节点（全图 %d 格，占 %.0f%%）\n",
              four ? "四邻域" : "八邻域", primary.cost, primary.expanded, grid.size(),
              100.0 * primary.expanded / grid.size());
  return 0;
}
