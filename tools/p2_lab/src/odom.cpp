#include "odom.hpp"

#include <cmath>
#include <stdexcept>
#include <vector>

#include "csv.hpp"

namespace odomlab {

std::vector<WheelSample> load_wheel_csv(const std::string& path) {
  CsvReader reader(path);
  std::vector<std::string> cols;
  std::vector<WheelSample> out;

  reader.next(cols);   // 表头 t,v_left,v_right
  while (reader.next(cols)) {
    if (cols.size() < 3) continue;
    WheelSample s;
    s.t = std::stod(cols[0]);
    s.v_left = std::stod(cols[1]);
    s.v_right = std::stod(cols[2]);
    out.push_back(s);
  }
  if (out.empty()) throw std::runtime_error("轮速日志是空的: " + path);
  return out;
}

std::vector<Pose> load_truth_csv(const std::string& path) {
  CsvReader reader(path);
  std::vector<std::string> cols;
  std::vector<Pose> out;

  reader.next(cols);   // 表头 t,x,y,yaw
  while (reader.next(cols)) {
    if (cols.size() < 4) continue;
    out.push_back({std::stod(cols[1]), std::stod(cols[2]), std::stod(cols[3])});
  }
  return out;
}

OdomResult integrate(const std::vector<WheelSample>& samples,
                     Filter* fl, Filter* fr, double wheelbase) {
  OdomResult res;
  res.path.reserve(samples.size());

  Pose p;
  double prev_t = samples.front().t;
  for (const WheelSample& s : samples) {
    const double dt = s.t - prev_t;
    prev_t = s.t;

    const double vl = fl ? fl->push(s.v_left) : s.v_left;
    const double vr = fr ? fr->push(s.v_right) : s.v_right;

    const double v = 0.5 * (vl + vr);
    const double w = (vr - vl) / wheelbase;

    // 中值法：先用旧朝向走半步，再用新朝向走半步 —— 比直接 x += v*cos(th)*dt 更稳
    const double th_mid = p.theta + 0.5 * w * dt;
    const Pose d{v * std::cos(th_mid) * dt, v * std::sin(th_mid) * dt, w * dt};
    p = p + d;
    res.length += std::fabs(v) * dt;
    res.path.push_back(p);
  }
  return res;
}

std::vector<WheelSample> mask_window(const std::vector<WheelSample>& in,
                                     double t0, double t1) {
  std::vector<WheelSample> out = in;
  double hold_l = in.front().v_left;
  double hold_r = in.front().v_right;
  for (WheelSample& s : out) {
    if (s.t < t0) {
      hold_l = s.v_left;
      hold_r = s.v_right;
    } else if (s.t < t1) {
      s.v_left = hold_l;
      s.v_right = hold_r;
    }
  }
  return out;
}

}  // namespace odomlab
