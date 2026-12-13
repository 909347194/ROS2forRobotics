// E20 实测：执行器模型对 100 Hz 控制回路的抖动影响
// 编译：g++ -std=c++17 -O2 -pthread executor_lab.cpp -o lab
//
// 三种执行方式，慢回调固定 200 ms、每 250 ms 一次（占空比 80%）：
//   serial —— 单线程执行器：慢回调就在唯一的线程里跑，控制定时器只能等
//   locked —— 多线程执行器 + 两个回调在同一 MutuallyExclusive 组：控制回调拿不到锁
//   split  —— 多线程执行器 + 两个回调分属不同组（或 Reentrant）：互不阻塞
// 指标：控制回调真正开始执行的时刻 - 它本该执行的时刻。
#include <atomic>
#include <chrono>
#include <cstdio>
#include <mutex>
#include <thread>
#include <vector>
#include <algorithm>

using clk = std::chrono::steady_clock;
using namespace std::chrono_literals;

struct Res { long n = 0; double avg = 0, p99 = 0, mx = 0; int over5 = 0; };

static void work_ctrl() {           // 控制回调本体：算一次速度，约 20 us
  volatile double s = 0; for (int i = 0; i < 300; ++i) s += i * 0.5; (void)s;
}
static void work_slow() {           // 慢回调：发一帧点云 / 算一次覆盖，200 ms
  std::this_thread::sleep_for(200ms);
}

static Res measure(int mode, int seconds = 3) {
  const auto T0 = clk::now();
  std::vector<double> late;
  std::mutex g;                     // 回调组锁
  std::atomic<bool> stop{false};
  std::atomic<clk::time_point> busy_until{T0};   // serial 模式的占用窗口

  std::thread slow;
  if (mode == 0) {
    slow = std::thread([&] {                     // 慢回调占住这唯一的线程
      auto next = T0 + 150ms;
      while (!stop) {
        std::this_thread::sleep_until(next);
        busy_until = clk::now() + 200ms;
        work_slow();
        next += 250ms;
      }
    });
  } else if (mode == 1) {
    slow = std::thread([&] {
      auto next = T0 + 150ms;
      while (!stop) {
        std::this_thread::sleep_until(next);
        std::lock_guard<std::mutex> lk(g);       // 同一回调组 = 串行
        work_slow();
        next += 250ms;
      }
    });
  } else {
    slow = std::thread([&] {
      auto next = T0 + 150ms;
      while (!stop) {
        std::this_thread::sleep_until(next);
        work_slow();                             // 不同组，不拿这把锁
        next += 250ms;
      }
    });
  }

  auto next = T0;
  while (clk::now() - T0 < std::chrono::seconds(seconds)) {
    std::this_thread::sleep_until(next);
    if (mode == 0) {                             // 线程被慢回调占着，只能等它跑完
      auto b = busy_until.load();
      if (clk::now() < b) std::this_thread::sleep_until(b);
    }
    auto before = clk::now();
    if (mode == 1) { std::lock_guard<std::mutex> lk(g); work_ctrl(); }
    else work_ctrl();
    late.push_back(std::chrono::duration<double, std::milli>(before - next).count());
    next += 10ms;
  }
  stop = true; slow.join();

  std::sort(late.begin(), late.end());
  Res r; r.n = (long)late.size();
  double sum = 0; for (double v : late) { sum += v; if (v > 5.0) ++r.over5; }
  r.avg = sum / std::max<size_t>(1, late.size());
  r.p99 = late.empty() ? 0 : late[(size_t)(late.size() * 0.99)];
  r.mx  = late.empty() ? 0 : late.back();
  return r;
}

int main() {
  std::printf("=== E20 执行器实测：100 Hz 控制回路 vs 200 ms 慢回调（本机 %u 核）===\n",
              std::thread::hardware_concurrency());
  const char* name[] = {"单线程执行器", "多线程·同一回调组", "多线程·拆到不同组"};
  for (int mode = 0; mode < 3; ++mode) {
    Res r = measure(mode);
    std::printf("%-20s 执行 %3ld 次/3s (%5.1f Hz) | 平均 %7.3f ms | P99 %7.3f ms | 最大 %7.3f ms | 超 5ms %3d 次\n",
                name[mode], r.n, r.n / 3.0, r.avg, r.p99, r.mx, r.over5);
  }
  return 0;
}
