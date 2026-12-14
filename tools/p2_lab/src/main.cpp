// P2 主程序：读轮速日志 -> 积分成轨迹 -> 多组滤波器对比 -> 写回 CSV
//
//   ./odom_tool --log data/wheel_speeds.csv --truth data/truth.csv --out out
//   ./odom_tool ... --mask 20 21        # 扣掉 20~21 s 的打滑段再比一次
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>

#include "csv.hpp"
#include "filter.hpp"
#include "odom.hpp"
#include "pose.hpp"

using namespace odomlab;

namespace {

struct Result {
  std::string name;
  double rms = 0.0;        // 与真值的均方根偏差（只看位置）
  double closure = 0.0;    // 闭合误差 = 终点到起点距离
  Pose end;                // 终点位姿
  double yaw_err_deg = 0.0;
  double length = 0.0;
  std::vector<Pose> path;
};

// 仿函数：按 RMS 排序（B11 的 std::sort 自定义比较）
struct ByRms {
  bool operator()(const Result& a, const Result& b) const { return a.rms < b.rms; }
};

Result run_config(const std::string& spec,
                  const std::vector<WheelSample>& samples,
                  const std::vector<Pose>& truth,
                  double wheelbase) {
  // 左右轮各要一个独立实例：共用一个会让右轮读到左轮的历史
  std::unique_ptr<Filter> fl = make_filter(spec);
  std::unique_ptr<Filter> fr = make_filter(spec);

  const OdomResult od = integrate(samples, fl.get(), fr.get(), wheelbase);

  Result r;
  r.name = spec;
  r.path = od.path;
  r.length = od.length;
  r.end = od.path.back();
  r.closure = std::hypot(r.end.x, r.end.y);

  double sq = 0.0;
  const std::size_t n = std::min(truth.size(), od.path.size());
  for (std::size_t i = 0; i < n; ++i) {
    const double d = distance(od.path[i], truth[i]);
    sq += d * d;
  }
  r.rms = std::sqrt(sq / static_cast<double>(n));
  if (!truth.empty()) {
    r.yaw_err_deg = wrap_angle(r.end.theta - truth.back().theta) * 180.0 / M_PI;
  }
  return r;
}

}  // namespace

int main(int argc, char** argv) {
  std::string log_path = "data/wheel_speeds.csv";
  std::string truth_path = "data/truth.csv";
  std::string out_dir = "out";
  std::string configs = "raw,ema:0.15,ema:0.35,ma:5,ma:9";
  double mask_t0 = -1.0, mask_t1 = -1.0;
  double wheelbase = kWheelBase;

  for (int i = 1; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--log" && i + 1 < argc) log_path = argv[++i];
    else if (a == "--truth" && i + 1 < argc) truth_path = argv[++i];
    else if (a == "--out" && i + 1 < argc) out_dir = argv[++i];
    else if (a == "--configs" && i + 1 < argc) configs = argv[++i];
    else if (a == "--mask" && i + 2 < argc) { mask_t0 = std::stod(argv[++i]); mask_t1 = std::stod(argv[++i]); }
    else if (a == "--wheelbase" && i + 1 < argc) wheelbase = std::stod(argv[++i]);
  }

  std::vector<WheelSample> samples;
  std::vector<Pose> truth;
  try {
    samples = load_wheel_csv(log_path);
    truth = load_truth_csv(truth_path);
  } catch (const std::exception& e) {
    std::fprintf(stderr, "读数据失败: %s\n", e.what());
    return 2;
  }

  // 按逗号拆配置列表
  std::vector<std::string> specs;
  {
    std::size_t s = 0;
    while (true) {
      const std::size_t c = configs.find(',', s);
      if (c == std::string::npos) { specs.push_back(configs.substr(s)); break; }
      specs.push_back(configs.substr(s, c - s));
      s = c + 1;
    }
  }

  std::vector<Result> results;
  for (const std::string& spec : specs) {
    try {
      results.push_back(run_config(spec, samples, truth, wheelbase));
    } catch (const std::exception& e) {
      std::fprintf(stderr, "跳过 %s: %s\n", spec.c_str(), e.what());
    }
  }

  std::printf("日志: %s   %zu 采样 · %.2f s · 轮距 %.2f m\n",
              log_path.c_str(), samples.size(), samples.back().t - samples.front().t,
              wheelbase);
  std::printf("真值终点: (%.3f, %.3f, %.1f°)\n\n",
              truth.back().x, truth.back().y, truth.back().theta * 180.0 / M_PI);

  std::printf("%-9s %9s %9s %9s %9s %11s %8s\n",
              "配置", "RMS(m)", "闭合(m)", "终点x", "终点y", "航向误差", "路程(m)");
  for (const Result& r : results) {
    std::printf("%-9s %9.3f %9.3f %9.3f %9.3f %10.1f° %8.2f\n",
                r.name.c_str(), r.rms, r.closure, r.end.x, r.end.y,
                r.yaw_err_deg, r.length);
  }

  // 排序副本：找出 RMS 最低的一组（仿函数 + std::sort）
  std::vector<Result> ranked = results;
  std::sort(ranked.begin(), ranked.end(), ByRms{});
  if (!ranked.empty()) {
    std::printf("\nRMS 最低: %s (%.3f m)\n", ranked.front().name.c_str(), ranked.front().rms);
  }

  // 写回轨迹 CSV
  for (const Result& r : results) {
    std::string name = r.name;
    std::replace(name.begin(), name.end(), ':', '_');
    CsvWriter w(out_dir + "/traj_" + name + ".csv");
    w.row("t,x,y,yaw");
    for (std::size_t i = 0; i < r.path.size(); ++i) {
      char buf[128];
      std::snprintf(buf, sizeof(buf), "%.2f,%.5f,%.5f,%.5f",
                    samples[i].t, r.path[i].x, r.path[i].y, r.path[i].theta);
      w.row(buf);
    }
  }
  std::printf("已写出 %zu 条轨迹到 %s/traj_*.csv\n", results.size(), out_dir.c_str());

  // 扣掉打滑段再跑一次
  if (mask_t0 >= 0.0) {
    const std::vector<WheelSample> masked = mask_window(samples, mask_t0, mask_t1);
    const Result r = run_config("raw", masked, truth, wheelbase);
    std::printf("\n扣掉 [%.1f, %.1f) s 后（raw）: 闭合 %.3f m   RMS %.3f m\n",
                mask_t0, mask_t1, r.closure, r.rms);
    const Result rf = run_config("ema:0.15", masked, truth, wheelbase);
    std::printf("扣掉后（ema:0.15）:        闭合 %.3f m   RMS %.3f m\n", rf.closure, rf.rms);
  }
  return 0;
}
