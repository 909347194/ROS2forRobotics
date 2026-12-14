// P2 里程计轨迹记录器 —— 位姿与它的运算符
//
// 位姿不是「三个 double 的集合」，它有自己的运算：两个位姿能相加（合成一段位移）、
// 能整体缩放（把一段增量按比例摊开）、能相减（求两点差）、能直接打印。
// 这些运算符重载就是本讲 B06 的落点。
#pragma once

#include <cmath>
#include <ostream>

namespace odomlab {

struct Pose {
  double x = 0.0;
  double y = 0.0;
  double theta = 0.0;   // 朝向，弧度
};

// 位姿合成：a 之后再走 b（小角度下按分量相加，够用且不会骗人）
inline Pose operator+(const Pose& a, const Pose& b) {
  return {a.x + b.x, a.y + b.y, a.theta + b.theta};
}

// 位姿缩放：把一段位移增量按比例摊开（积分时 ds = v*dt 就是这么用的）
inline Pose operator*(const Pose& p, double k) {
  return {p.x * k, p.y * k, p.theta * k};
}

inline Pose operator*(double k, const Pose& p) { return p * k; }

inline std::ostream& operator<<(std::ostream& os, const Pose& p) {
  os << "(" << p.x << ", " << p.y << ", " << p.theta << ")";
  return os;
}

// 两点间距离（只看位置，不看朝向）
inline double distance(const Pose& a, const Pose& b) {
  return std::hypot(a.x - b.x, a.y - b.y);
}

// 把角度折到 (-pi, pi]
double wrap_angle(double a);

}  // namespace odomlab
