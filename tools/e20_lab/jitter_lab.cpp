// E20 实测二：控制回路里的四条禁忌，各自带来多少抖动
// 编译：g++ -std=c++17 -O2 -pthread jitter_lab.cpp -o jit
// 基准：100 Hz 控制定时器，回调本体 ~20 us；逐项加入一个坏习惯，看抖动怎么变。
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

static std::mutex g_lock;      // 与另一个线程争用
static std::atomic<bool> stop{false};

static double g_sink = 0;
static std::vector<char*> g_garbage;

static void body_ok() {
  volatile double s = 0; for (int i = 0; i < 300; ++i) s += i * 0.5; g_sink += s;
}

static void run(const char* name, int kind, int seconds = 3) {
  std::vector<double> cost;
  std::thread noise;                       // 模拟另一个高频线程一起抢锁
  if (kind == 3) {
    noise = std::thread([] {
      while (!stop) {
        std::lock_guard<std::mutex> lk(g_lock);
        std::this_thread::sleep_for(50us);
      }
    });
  }
  auto t0 = clk::now(), next = t0;
  while (clk::now() - t0 < std::chrono::seconds(seconds)) {
    std::this_thread::sleep_until(next);
    auto a = clk::now();
    switch (kind) {
      case 0: body_ok(); break;
      case 1: std::printf("ctrl tick\n"); break;                       // 打印
      case 2: { char* p = new char[4096]; std::memset(p, 1, 4096);     // 分配内存
                delete[] p; body_ok(); } break;
      case 3: { std::lock_guard<std::mutex> lk(g_lock); body_ok(); } break;   // 加锁
      case 4: std::this_thread::sleep_for(1ms); break;                 // 阻塞
      case 5: { double* v = new double[64];                            // 预分配替代
                for (int i = 0; i < 64; ++i) v[i] = i; g_sink += v[63];
                delete[] v; body_ok(); } break;
    }
    cost.push_back(std::chrono::duration<double, std::milli>(clk::now() - a).count());
    next += 10ms;
  }
  stop = true;
  if (noise.joinable()) noise.join();

  std::sort(cost.begin(), cost.end());
  double sum = 0; for (double v : cost) sum += v;
  std::printf("%-22s 次数 %3zu | 平均 %7.3f ms | P99 %7.3f ms | 最大 %7.3f ms\n",
              name, cost.size(), sum / cost.size(),
              cost[(size_t)(cost.size() * 0.99)], cost.back());
}

int main() {
  std::printf("=== E20 实测：控制回调里加一个坏习惯，代价多少（100 Hz / 3 s）===\n");
  run("空回调（基准）", 0);
  run("+ printf 一行", 1);
  run("+ new/delete 4 KB", 2);
  run("+ 争用一把全局锁", 3);
  run("+ 回调里 sleep 1 ms", 4);
  std::printf("--- 改法：预分配缓冲，只写不申请 ---\n");
  run("+ 预分配 64 double", 5);
  return 0;
}
