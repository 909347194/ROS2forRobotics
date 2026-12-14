// f23_lab/threads.cpp —— 两个核能拿到多少,以及 cache line 上的假共享
//
// A 1 线程 vs 2 线程做同一个归约(40 M float,160 MB → 带宽受限)
// B 假共享:两个线程各自累加自己的变量 —— 变量挨在一起 vs 相隔一条 cache line
//
// 编译: g++ -std=c++17 -O2 -pthread threads.cpp -o threads && taskset -c 0,1 ./threads
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <random>
#include <thread>
#include <vector>

static const std::size_t NF = 40'000'000;

double now_ms() {
    using clk = std::chrono::steady_clock;
    return std::chrono::duration<double, std::milli>(clk::now().time_since_epoch()).count();
}

template <class F> double best(F&& f, int rounds = 5) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = now_ms();
        volatile double sink = f();
        (void)sink;
        auto t1 = now_ms();
        t.push_back(t1 - t0);
    }
    std::sort(t.begin(), t.end());
    return t.front();
}

int main() {
    std::vector<float> data(NF);
    std::mt19937 rng(11);
    std::uniform_real_distribution<float> u(-1.f, 1.f);
    for (auto& v : data) v = u(rng);

    auto scan = [&](std::size_t lo, std::size_t hi) {
        double s = 0;
        for (std::size_t i = lo; i < hi; ++i) s += data[i];
        return s;
    };

    double t1 = best([&] { return scan(0, NF); });
    double t2 = best([&] {
        double a = 0, b = 0;
        std::thread ta([&] { a = scan(0, NF / 2); });
        std::thread tb([&] { b = scan(NF / 2, NF); });
        ta.join(); tb.join();
        return a + b;
    });
    std::printf("A 归约 160 MB : 1 线程 %.2f ms | 2 线程 %.2f ms → 加速 %.2f×（带宽受限,拿不到 2×）\n",
                t1, t2, t1 / t2);

    // B 假共享:两个 8 字节变量放在同一条 cache line 上,两个核反复写 → 每次写都要抢线
    struct Aligned { long long v; char pad[56]; };      // 64 B:一个变量独占一条线
    auto hammer = [&](bool padded) {
        return [&, padded] {
            if (padded) {
                static Aligned a, b;
                a.v = b.v = 0;
                std::thread ta([&] { for (long long i = 0; i < 20'000'000; ++i) a.v = a.v * 1000003 + i; });
                std::thread tb([&] { for (long long i = 0; i < 20'000'000; ++i) b.v = b.v * 1000003 + i; });
                ta.join(); tb.join();
                return double(a.v + b.v);
            }
            static long long a, b;                       // 紧挨着:同一条 cache line
            a = b = 0;
            std::thread ta([&] { for (long long i = 0; i < 20'000'000; ++i) a = a * 1000003 + i; });
            std::thread tb([&] { for (long long i = 0; i < 20'000'000; ++i) b = b * 1000003 + i; });
            ta.join(); tb.join();
            return double(a + b);
        };
    };
    double tp = best(hammer(true)), tn = best(hammer(false));
    std::printf("B 两核各自累加: 分开放 %.2f ms | 挨着放 %.2f ms → 假共享慢 %.2f×\n",
                tp, tn, tn / tp);
    std::printf("硬件并发 %u（这台云主机的 cgroup 配额是 2.0 CPU,但真并行度见上）\n",
                std::thread::hardware_concurrency());
    return 0;
}
