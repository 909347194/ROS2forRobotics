#include "grid.hpp"

#include <fstream>
#include <stdexcept>
#include <string>

namespace gridlab {

Grid Grid::load(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("打不开地图: " + path);

  Grid g;
  std::string line;
  while (std::getline(in, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    if (line.empty()) continue;
    if (g.width_ == 0) g.width_ = static_cast<int>(line.size());
    if (static_cast<int>(line.size()) != g.width_) {
      throw std::runtime_error("第 " + std::to_string(g.height_ + 1) + " 行宽度不一致");
    }
    for (int x = 0; x < g.width_; ++x) {
      const char c = line[static_cast<size_t>(x)];
      if (c == 'S') g.start_ = {x, g.height_};
      if (c == 'G') g.goal_ = {x, g.height_};
      g.cells_.push_back(c);
    }
    ++g.height_;
  }
  if (g.height_ == 0) throw std::runtime_error("地图是空的: " + path);
  return g;
}

bool Grid::passable(int x, int y) const {
  if (x < 0 || y < 0 || x >= width_ || y >= height_) return false;
  return cells_[static_cast<size_t>(y) * width_ + x] != '#';
}

}  // namespace gridlab
