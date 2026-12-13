// E20 实测：执行器模型对 100 Hz 控制回路的影响
// 编译：g++ -std=c++17 -O2 -pthread executor_lab.cpp -o lab
//
// 模型的三个语义（页面脚注逐条写明，不宣称复现 rclcpp 全部内部实现）：
//   1. 定时器不补偿积压：上一次触发还没开始跑，这一次到期就直接丢弃
//      （ROS2 的 Timer 是「到点调用一次、然后从现在重新对时」，不会补跑）
//   2. 回调组互斥：同一组内任何时刻只有一个回调在跑，其余线程等锁
//   3. 延迟 = 回调真正开始执行的时刻 − 它本该执行的时刻
//
// 三种配置：
//   serial  单线程执行器：慢回调就在唯一线程里跑
//   locked  双线程执行器 + 两个回调同属一个 MutuallyExclusive 组
//   split   双线程执行器 + 两个回调分属不同组
//
// 场景：控制定时器 10 ms（100 Hz）；慢回调默认 200 ms，每 250 ms 一次。
// 用法：./lab            → 200 ms 慢回调（本讲主数字）
//       ./lab 50 250     → 慢回调改 50 ms，练习 1 用
// 于是每 250 ms 里只有 50 ms 是空出来的 —— 本讲所有数字的来源。
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <condition_variable>
#include <cstdio>
#include <deque>
#include <mutex>
#include <thread>
#include <vector>
#include <algorithm>

using clk = std::chrono::steady_clock;
using namespace std::chrono_literals;

static std::chrono::milliseconds g_slow_ms{200};     // 慢回调耗时
static std::chrono::milliseconds g_slow_every{250};  // 慢回调周期

struct Task {
  int group = 0;
  bool ctrl = false;
  clk::time_point due{};
};

struct Exec {
  std::deque<Task> q;
  std::mutex qm;
  std::condition_variable cv;
  std::mutex gm[4];
  std::vector<std::thread> th;
  bool run = true;

  std::mutex rm;
  std::vector<double> late;          // 每次控制回调的延误 ms
  long ctrl_run = 0, ctrl_drop = 0;
  std::atomic<bool> ctrl_queued{false};

  void spawn(int n) { for (int i = 0; i < n; ++i) th.emplace_back([this] { loop(); }); }

  void loop() {
    while (true) {
      Task t;
      {
        std::unique_lock<std::mutex> l(qm);
        cv.wait_for(l, 1ms, [this] { return !q.empty() || !run; });
        if (!run && q.empty()) return;
        if (q.empty()) continue;
        t = q.front();
        q.pop_front();
      }
      if (t.ctrl) ctrl_queued = false;
      std::lock_guard<std::mutex> g(gm[t.group]);       // 组内串行
      auto start = clk::now();
      if (t.ctrl) {
        double d = std::chrono::duration<double, std::milli>(start - t.due).count();
        {
          std::lock_guard<std::mutex> r(rm);
          late.push_back(d);
          ++ctrl_run;
        }
        volatile double s = 0;                           // 控制回调本体 ~20 us
        for (int i = 0; i < 300; ++i) s += i * 0.5;
        (void)s;
      } else {
        std::this_thread::sleep_for(g_slow_ms);          // 慢回调：发点云 / 规划
      }
    }
  }

  void push_ctrl(clk::time_point due) {
    std::lock_guard<std::mutex> l(qm);
    if (ctrl_queued) { ++ctrl_drop; return; }            // 定时器不补跑
    ctrl_queued = true;
    q.push_back(Task{0, true, due});
  }
  void push_slow(int group, clk::time_point due) {
    std::lock_guard<std::mutex> l(qm);
    q.push_back(Task{group, false, due});
  }
};

void run_case(const char* name, int nthreads, bool split, int seconds = 3) {
  Exec ex;
  ex.spawn(nthreads);
  int g_slow = split ? 1 : 0;

  auto t0 = clk::now();
  long expect = 0;
  auto next_ctrl = t0, next_slow = t0 + 150ms;
  while (clk::now() - t0 < std::chrono::seconds(seconds)) {
    auto now = clk::now();
    while (now >= next_ctrl) {
      ex.push_ctrl(next_ctrl);
      ++expect;
      next_ctrl += 10ms;
    }
    if (now >= next_slow) { ex.push_slow(g_slow, next_slow); next_slow += g_slow_every; }
    std::this_thread::sleep_for(200us);
  }
  { std::lock_guard<std::mutex> l(ex.qm); ex.run = false; }
  ex.cv.notify_all();
  for (auto& t : ex.th) t.join();

  auto& v = ex.late;
  std::sort(v.begin(), v.end());
  double sum = 0; for (double x : v) sum += x;
  double avg = v.empty() ? 0 : sum / v.size();
  double p99 = v.empty() ? 0 : v[(size_t)(v.size() * 0.99)];
  double mx  = v.empty() ? 0 : v.back();
  std::printf("%-16s 执行 %3ld / 应 %3ld (%5.1f Hz, 丢 %3ld) | 平均 %7.3f ms | P99 %7.3f ms | 最大 %7.3f ms\n",
              name, ex.ctrl_run, expect, ex.ctrl_run / (seconds * 1.0),
              expect - ex.ctrl_run, avg, p99, mx);
}

int main(int argc, char** argv) {
  if (argc > 1) g_slow_ms = std::chrono::milliseconds(std::atoi(argv[1]));
  if (argc > 2) g_slow_every = std::chrono::milliseconds(std::atoi(argv[2]));
  std::printf("=== E20 实测：100 Hz 控制回路 vs %ld ms 慢回调（%u 核，3 秒）===\n",
              (long)g_slow_ms.count(),
              std::thread::hardware_concurrency());
  std::printf("    慢回调每 %ld ms 一次、每次 %ld ms\n",
              (long)g_slow_every.count(), (long)g_slow_ms.count());
  run_case("单线程执行器", 1, false);
  run_case("双线程·同一组", 2, false);
  run_case("双线程·拆两组", 2, true);
  return 0;
}
