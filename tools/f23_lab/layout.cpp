// f23_lab/layout.cpp —— AoS 与 SoA:只读 x,y,z 的时候,布局决定带宽
//
// AoS: struct Point {x,y,z,intensity} —— 读 z 要跨过 16 字节一步
// SoA: 三条 float 数组 —— 读 z 是连续扫描,带宽全用在 z 上
//
// 编译: g++ -std=c++17 -O2 layout.cpp -o layout && taskset -c 0 ./layout
#include <chrono>
#include <cstdio>
#include <random>
#include <vector>
#include <algorithm>

static const std::size_t N = 20'000'000;

struct Point { float x, y, z, intensity; };

template <class F> double best(F&& f, int rounds = 7) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        volatile float sink = f();
        (void)sink;
        auto t1 = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    std::sort(t.begin(), t.end());
    return t.front();
}

int main() {
    std::mt19937 rng(7);
    std::uniform_real_distribution<float> u(-1.0f, 1.0f);

    std::vector<Point> aos(N);
    std::vector<float> soa_x(N), soa_y(N), soa_z(N);
    for (std::size_t i = 0; i < N; ++i) {
        aos[i] = {u(rng), u(rng), u(rng), 0.5f};
        soa_x[i] = aos[i].x; soa_y[i] = aos[i].y; soa_z[i] = aos[i].z;
    }

    // 只累加 z:其余字段一个都不碰
    auto scan_aos = [&] {
        float s = 0;
        for (const auto& p : aos) s += p.z;      // 跨 16 字节,只用 4 字节
        return s;
    };
    auto scan_soa = [&] {
        float s = 0;
        for (float v : soa_z) s += v;            // 连续,一个 cache line 装 16 个
        return s;
    };
    // 流式全字段:三个字段都要,看谁省带宽
    auto scan_aos_xyz = [&] {
        float s = 0;
        for (const auto& p : aos) s += p.x + p.y + p.z;
        return s;
    };
    auto scan_soa_xyz = [&] {
        float s = 0;
        for (std::size_t i = 0; i < N; ++i) s += soa_x[i] + soa_y[i] + soa_z[i];
        return s;
    };

    // 随机按对象取:索引打乱,每次只碰一个点,但要把三个字段都读出来
    std::vector<std::uint32_t> idx(2'000'000);
    for (std::size_t i = 0; i < idx.size(); ++i) idx[i] = static_cast<std::uint32_t>(rng() % N);
    auto touch_aos = [&] {
        float s = 0;
        for (std::uint32_t i : idx) s += aos[i].x + aos[i].y + aos[i].z;
        return s;
    };
    auto touch_soa = [&] {
        float s = 0;
        for (std::uint32_t i : idx) s += soa_x[i] + soa_y[i] + soa_z[i];
        return s;
    };

    double ta = best(scan_aos), ts = best(scan_soa);
    double tax = best(scan_aos_xyz), tsx = best(scan_soa_xyz);
    double tt_a = best(touch_aos), tt_s = best(touch_soa);

    std::printf("点数 %zu,每种布局 %.1f MB\n", N, N * sizeof(Point) / 1e6);
    std::printf("只读 z    : AoS %.2f ms | SoA %.2f ms  → SoA 快 %.2f×\n", ta, ts, ta / ts);
    std::printf("流式读 xyz: AoS %.2f ms | SoA %.2f ms  → SoA 快 %.2f×（AoS 还要拖进用不到的 intensity）\n",
                tax, tsx, tax / tsx);
    std::printf("随机取一点: AoS %.2f ms | SoA %.2f ms  → AoS 快 %.2f×（一个点 = 1 条 line 对 3 条）\n",
                tt_a, tt_s, tt_s / tt_a);
    std::printf("结论: 布局要跟着「最热的那个循环读什么」走,不是跟着「结构体好不好看」走\n");
    return 0;
}
