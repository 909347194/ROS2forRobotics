// E20 实测二：控制回调里加一个坏习惯，到底损失什么
// 编译：g++ -std=c++17 -O2 -pthread jitter_lab.cpp -o jit
//
// 与 executor_lab 用同一套定时器语义：100 Hz 触发；若一次触发距到期已超一个周期，
// 直接丢弃并重新对时（不补跑）。因此每个坏习惯都可能在两个地方留下痕迹：
//   1. 单次耗时（平均 / P99 / 最大）—— 软约束：抬尾部
//   2. 丢周期（实际执行次数 / 应执行次数）—— 硬约束：直接吃掉周期
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <thread>
#include <vector>
#include <algorithm>

using clk = std::chrono::steady_clock;
using namespace std::chrono_literals;

static std::mutex g_lock;
static std::atomic<bool> stop{false};
static double g_sink = 0;

static void body_ok() {
  volatile double s = 0; for (int i = 0; i < 300; ++i) s += i * 0.5; g_sink += s;
}

enum Kind { BASE, PRINTF_, NEW4K, LOCK, SLEEP1, SLEEP12, PREALLOC };

static void run(const char* name, Kind kind, int seconds = 3) {
  const auto period = 10ms;
  stop = false;                                     // 上一轮结束时置了 true，这里必须复位
  std::vector<double> cost;
  long expect = 0, dropped = 0;

  std::thread noise;
  if (kind == LOCK) {
    noise = std::thread([] {                       // 另一个线程一直抢这把锁
      while (!stop) {                              // 另一个线程频繁地动同一份数据
        { std::lock_guard<std::mutex> lk(g_lock);
          auto a = clk::now();
          while (clk::now() - a < 80us) { volatile int k = 0; (void)k; } }
        std::this_thread::sleep_for(120us);
      }
    });
  }

  static double buf[64];                            // 预分配缓冲
  auto t0 = clk::now(), next = t0;
  while (clk::now() - t0 < std::chrono::seconds(seconds)) {
    auto now = clk::now();
    if (now < next) { std::this_thread::sleep_for(200us); continue; }
    if (now - next >= period) {                     // 已经晚了一个周期以上：丢弃，重新对时
      long k = (long)std::chrono::duration<double, std::milli>(now - next).count() / 10;
      if (k < 1) k = 1;
      dropped += k;
      next += period * k;
      continue;
    }
    ++expect;
    auto a = clk::now();
    switch (kind) {
      case BASE: body_ok(); break;
      case PRINTF_: std::printf("tick\n"); break;
      case NEW4K: { char* p = new char[4096]; std::memset(p, 1, 4096); delete[] p; body_ok(); } break;
      case LOCK: { std::lock_guard<std::mutex> lk(g_lock); body_ok(); } break;
      case SLEEP1: std::this_thread::sleep_for(1ms); break;
      case SLEEP12: std::this_thread::sleep_for(12ms); break;
      case PREALLOC: for (int i = 0; i < 64; ++i) buf[i] = i; g_sink += buf[63]; body_ok(); break;
    }
    cost.push_back(std::chrono::duration<double, std::milli>(clk::now() - a).count());
    next += period;
  }
  stop = true;
  if (noise.joinable()) noise.join();

  std::sort(cost.begin(), cost.end());
  double sum = 0; for (double v : cost) sum += v;
  double avg = cost.empty() ? 0 : sum / cost.size();
  double p99 = cost.empty() ? 0 : cost[(size_t)(cost.size() * 0.99)];
  double mx  = cost.empty() ? 0 : cost.back();
  long total = expect + dropped;   // 应执行 = seconds / period
  std::printf("%-18s 执行 %3ld / 应 %3ld (%5.1f Hz) | 均值 %6.3f ms | P99 %6.3f ms | 最大 %6.3f ms | 丢 %3ld\n",
              name, expect, total, expect / (seconds * 1.0), avg, p99, mx, dropped);
}

int main() {
  std::printf("=== E20 实测：100 Hz 控制回调里加一个坏习惯（%u 核，3 秒）===\n",
              std::thread::hardware_concurrency());
  std::printf("    软约束看耗时，硬约束看丢周期 —— 同一个坏习惯可能只碰一样\n");
  run("空回调（基准）", BASE);
  run("+ printf 一行", PRINTF_);
  run("+ new/delete 4 KB", NEW4K);
  run("+ 争用一把全局锁", LOCK);
  run("+ sleep 1 ms", SLEEP1);
  run("+ sleep 12 ms", SLEEP12);
  std::printf("--- 改法：预分配缓冲，只写不申请 ---\n");
  run("+ 预分配 64 double", PREALLOC);
  return 0;
}
