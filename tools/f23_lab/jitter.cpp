// f23_lab/jitter.cpp —— 「实时」这个词在普通内核上到底值多少
//
// 做法: 每 1 ms 醒一次,记录「实际醒来的时刻比预定晚多少」。这就是 cyclictest 测的东西,
//       只不过 cyclictest 还额外做了 RTT 与优先级实验。
//
// 三组: sleep_for(1ms) 普通线程 / sleep_until 绝对时刻 / 自旋等待(忙等)
//
// 编译: g++ -std=c++17 -O2 -pthread jitter.cpp -o jitter && taskset -c 0 ./jitter
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <thread>
#include <vector>

using clk = std::chrono::steady_clock;

static void report(const char* tag, std::vector<double>& v, double period_ms) {
    std::sort(v.begin(), v.end());
    auto pct = [&](double p) { return v[static_cast<std::size_t>(p * (v.size() - 1))]; };
    std::size_t over2 = 0;
    for (double x : v) if (x > 2.0) ++over2;
    std::printf("%-22s p50 %6.0f µs  p95 %6.0f µs  p99 %6.0f µs  max %6.0f µs  超 2×周期 %zu/%zu\n",
                tag, pct(0.50) * 1000, pct(0.95) * 1000, pct(0.99) * 1000,
                v.back() * 1000, over2, v.size());
    (void)period_ms;
}

int main() {
    const int N = 1000;
    const double period = 1.0;   // ms

    // 1) sleep_for:相对睡眠,每次的误差会累积
    {
        std::vector<double> late;
        for (int i = 0; i < N; ++i) {
            auto t0 = clk::now();
            std::this_thread::sleep_for(std::chrono::microseconds(1000));
            late.push_back(std::chrono::duration<double, std::milli>(clk::now() - t0).count() - period);
        }
        report("sleep_for(1ms)", late, period);
    }
    // 2) sleep_until:对准绝对时刻,误差不累积
    {
        std::vector<double> late;
        auto next = clk::now();
        for (int i = 0; i < N; ++i) {
            next += std::chrono::microseconds(1000);
            std::this_thread::sleep_until(next);
            late.push_back(std::chrono::duration<double, std::milli>(clk::now() - next).count());
        }
        report("sleep_until(+1ms)", late, period);
    }
    // 3) 自旋:忙等,不睡 —— 周期最准,代价是占满一个核
    {
        std::vector<double> late;
        auto next = clk::now();
        for (int i = 0; i < N; ++i) {
            next += std::chrono::microseconds(1000);
            while (clk::now() < next) { /* spin */ }
            late.push_back(std::chrono::duration<double, std::milli>(clk::now() - next).count());
        }
        report("自旋等待(忙等)", late, period);
    }
    std::printf("口径: 1000 个周期,1 ms 定时,单核绑核运行;普通内核 + 云主机,非 PREEMPT_RT\n");
    return 0;
}
