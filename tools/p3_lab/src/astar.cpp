#include "astar.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <queue>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

#include "ring_buffer.hpp"

namespace gridlab {

namespace {

struct Node {
  int idx;
  double g;   // 从起点走到这里的已知代价
  double f;   // f = g + h，优先队列按它排序
};

// 仿函数：优先队列默认是大顶堆，这里要小顶堆（f 小的先出）
struct GreaterF {
  bool operator()(const Node& a, const Node& b) const { return a.f > b.f; }
};

struct Snapshot {
  int expanded;
  std::vector<char> state;   // '#' 墙 / '.' 空地 / 'o' 开放 / 'x' 已扩展 / '*' 最近扩展
};

}  // namespace

PlanResult plan(const Grid& grid, int snapshot_every, bool four_connected) {
  PlanResult res;
  const int W = grid.width();
  const Point s = grid.start();
  const Point g = grid.goal();
  if (!grid.passable(s.x, s.y) || !grid.passable(g.x, g.y)) return res;

  const double kDiag = std::sqrt(2.0);

  auto heuristic = [&](const Point& p) {
    const double dx = std::fabs(p.x - g.x);
    const double dy = std::fabs(p.y - g.y);
    if (four_connected) return dx + dy;                  // 四邻域：曼哈顿
    return (dx + dy) + (kDiag - 2.0) * std::min(dx, dy);  // 八邻域：octile
  };

  // g 值表：哈希表，键是 index，值是已发现的最小代价
  std::unordered_map<int, double> g_score;
  std::unordered_map<int, int> parent;
  std::vector<std::uint8_t> closed(static_cast<size_t>(grid.size()), 0);
  std::priority_queue<Node, std::vector<Node>, GreaterF> open;

  const int s_idx = grid.index(s.x, s.y);
  g_score[s_idx] = 0.0;
  open.push({s_idx, 0.0, heuristic(s)});
  ++res.pushed;

  // 飞行记录仪：最近 24 个扩展过的节点
  RingBuffer<int, 24> recent;

  const int dx8[8] = {1, -1, 0, 0, 1, 1, -1, -1};
  const int dy8[8] = {0, 0, 1, -1, 1, -1, 1, -1};
  const int n_dirs = four_connected ? 4 : 8;

  auto snapshot = [&]() {
    std::vector<char> st(static_cast<size_t>(grid.size()), '.');
    for (int y = 0; y < grid.height(); ++y)
      for (int x = 0; x < W; ++x)
        if (!grid.passable(x, y)) st[static_cast<size_t>(grid.index(x, y))] = '#';
    for (const auto& kv : g_score)
      if (!closed[static_cast<size_t>(kv.first)]) st[static_cast<size_t>(kv.first)] = 'o';
    for (int i = 0; i < static_cast<int>(closed.size()); ++i)
      if (closed[static_cast<size_t>(i)]) st[static_cast<size_t>(i)] = 'x';
    for (std::size_t i = 0; i < recent.size(); ++i) {
      st[static_cast<size_t>(recent[i])] = '*';
    }
    st[static_cast<size_t>(grid.index(s.x, s.y))] = 'S';
    st[static_cast<size_t>(grid.index(g.x, g.y))] = 'G';
    res.frames.push_back(std::string(st.begin(), st.end()));
  };

  while (!open.empty()) {
    const Node cur = open.top();
    open.pop();
    if (closed[static_cast<size_t>(cur.idx)]) { ++res.skipped; continue; }   // 旧条目，跳过

    closed[static_cast<size_t>(cur.idx)] = 1;
    recent.push(cur.idx);
    ++res.expanded;

    const Point p = grid.to_point(cur.idx);
    if (p == g) {
      res.found = true;
      // 回溯路径
      int at = cur.idx;
      while (true) {
        res.path.push_back(grid.to_point(at));
        auto it = parent.find(at);
        if (it == parent.end()) break;
        at = it->second;
      }
      std::reverse(res.path.begin(), res.path.end());
      res.cost = g_score[cur.idx];
      break;
    }

    if (snapshot_every > 0 && res.expanded % snapshot_every == 0) {
      snapshot();
    }

    for (int d = 0; d < n_dirs; ++d) {
      const int nx = p.x + dx8[d];
      const int ny = p.y + dy8[d];
      if (!grid.passable(nx, ny)) continue;
      const bool diag = (d >= 4);
      if (diag && !(grid.passable(p.x + dx8[d], p.y) &&
                    grid.passable(p.x, p.y + dy8[d]))) {
        continue;   // 斜着不许「切墙角」
      }
      const int n_idx = grid.index(nx, ny);
      if (closed[static_cast<size_t>(n_idx)]) continue;

      const double step = diag ? kDiag : 1.0;
      const double ng = cur.g + step;
      auto it = g_score.find(n_idx);
      if (it != g_score.end() && it->second <= ng) continue;

      g_score[n_idx] = ng;
      parent[n_idx] = cur.idx;
      open.push({n_idx, ng, ng + heuristic({nx, ny})});
      ++res.pushed;
    }
    res.max_open = std::max(res.max_open, static_cast<int>(open.size()));
  }
  return res;
}

}  // namespace gridlab
