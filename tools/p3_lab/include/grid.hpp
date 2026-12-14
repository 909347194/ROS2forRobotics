// P3 栅格地图：读文本地图，回答「这格能不能走」
#pragma once

#include <string>
#include <vector>

namespace gridlab {

struct Point {
  int x = 0;
  int y = 0;
  bool operator==(const Point& o) const { return x == o.x && y == o.y; }
};

class Grid {
 public:
  // 地图格式：每行等宽，'#' 障碍，'.' 可走，'S' 起点，'G' 终点
  static Grid load(const std::string& path);

  int width() const { return width_; }
  int height() const { return height_; }
  int size() const { return width_ * height_; }

  char at(int x, int y) const { return cells_[static_cast<size_t>(y) * width_ + x]; }
  bool passable(int x, int y) const;
  int index(int x, int y) const { return y * width_ + x; }
  Point to_point(int idx) const { return {idx % width_, idx / width_}; }

  Point start() const { return start_; }
  Point goal() const { return goal_; }

 private:
  int width_ = 0;
  int height_ = 0;
  std::vector<char> cells_;
  Point start_;
  Point goal_;
};

}  // namespace gridlab
