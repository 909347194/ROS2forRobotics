// P3 A*：priority_queue 存待扩展、unordered_map 存 g 值、环形缓冲存最近扩展
#pragma once

#include <string>
#include <vector>

#include "grid.hpp"

namespace gridlab {

struct PlanResult {
  bool found = false;
  std::vector<Point> path;        // 含起点与终点
  double cost = 0.0;              // 路径长度（8 邻域下对角为 √2）
  int expanded = 0;               // 从优先队列里真正取出来扩展的节点数
  int max_open = 0;               // 优先队列的峰值
  int pushed = 0;                 // 一共压入过多少个（含被更优路径覆盖的）
  int skipped = 0;                // 出队时发现「这格已经扩展过」而丢掉的旧条目
  std::vector<std::string> frames;  // 每 snapshot_every 次扩展拍一张 ASCII 快照
};

// 八邻域（默认）或四邻域；snapshot_every>0 时按步数拍快照
PlanResult plan(const Grid& grid, int snapshot_every = 0, bool four_connected = false);

}  // namespace gridlab
