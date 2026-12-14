// f23_lab/opt.cpp —— 同一份源码,五个编译选项;顺便演示「基准被优化掉」
//
// 用法: ./opt sum | sumvol | dead | branch | heavy
//
//   sum    对 400 万点算 x²+y²,结果写进 volatile —— 编译器必须真算
//   sumvol 同 sum(其实就是 sum)
//   dead   同样算一遍,但结果没人要 —— 整个循环会被删掉,于是测出 ~0 ms
//   branch 同一个循环里加了数据相关分支 —— 自动向量化失效,变慢
//   branchless 把 if 改成 select —— 让分支不再挡向量化
//   heavy  计算密集(小数组常驻 L1,只做运算不访存)—— 这才是 SIMD 该赢的地方
//
// 编译(驱动脚本会分别编五次):
//   g++ -std=c++17 -O0/-O1/-O2/-O3/-O2 -march=native opt.cpp -o opt_x
#include <chrono>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <random>
#include <vector>

static const std::size_t N = 4'000'000;

struct Point { float x, y, z, w; };

static std::vector<Point> g_pts;

double now_ms() {
    using clk = std::chrono::steady_clock;
    return std::chrono::duration<double, std::milli>(clk::now().time_since_epoch()).count();
}

int main(int argc, char** argv) {
    std::mt19937 rng(3);
    std::uniform_real_distribution<float> u(-1.f, 1.f);
    g_pts.resize(N);
    for (auto& p : g_pts) p = {u(rng), u(rng), u(rng), 0.f};

    std::size_t rounds = 10;
    double best = 1e9;
    volatile float sink = 0;

    for (std::size_t r = 0; r < rounds; ++r) {
        double t0 = now_ms();
        if (std::strcmp(argv[1], "dead") == 0) {
            float s = 0;
            for (const auto& p : g_pts) s += p.x * p.x + p.y * p.y;   // 结果没人要
            (void)s;                                                  // 优化器:整段删除
        } else if (std::strcmp(argv[1], "heavy") == 0) {
            // 1024 个 float 常驻 L1(4 KB),x[i] = sqrt(x[i]*x[i]+c) 反复算
            // 两个 1024 的数组常驻 L1;每个元素的计算只依赖自己 → 可以整段向量化
            static std::vector<float> x(1024), y(1024);
            if (r == 0) { for (auto& v : x) v = 0.9f; }
            float c = 0.37f;
            for (int it = 0; it < 20000; ++it)
                for (std::size_t i = 0; i < x.size(); ++i) {
                    y[i] = std::sqrt(x[i] * x[i] + c);            // 只算不访存(数据在 L1)
                    x[i] = x[i] * 0.999f + y[i] * 0.001f;   // 阻尼,别让它发散成 inf
                }
            sink = y[7];
        } else if (std::strcmp(argv[1], "branchless") == 0) {
            float s = 0;
            for (const auto& p : g_pts) {
                float m = (p.z > 0.0f) ? 1.0f : 0.0f;               // 掩码代替分支
                s += m * (p.x * p.x + p.y * p.y) + (1.0f - m) * (p.x * p.y);
            }
            sink = s;
        } else if (std::strcmp(argv[1], "branch") == 0) {
            float s = 0;
            for (const auto& p : g_pts) {
                if (p.z > 0.0f) s += p.x * p.x + p.y * p.y;           // 分支挡住的向量化
                else            s += p.x * p.y;
            }
            sink = s;
        } else {
            float s = 0;
            for (const auto& p : g_pts) s += p.x * p.x + p.y * p.y;   // 干净的归约
            sink = s;
        }
        double t1 = now_ms();
        if (t1 - t0 < best) best = t1 - t0;
    }
    std::printf("%-8s %7.2f ms   (sink=%.3f)\n", argv[1], best, (double)sink);
    return 0;
}
