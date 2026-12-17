// 05_lab/vector_demo.cpp —— vector size/capacity/reserve 实测
// 编译: g++ -std=c++17 -Wall -Wextra -O2 vector_demo.cpp -o vector_demo
#include <chrono>
#include <cstdio>
#include <iostream>
#include <vector>

struct Point {
    float x, y, z, w;
    int ring, r2, r3, r4;
};

int main() {
    std::puts("=== 1. capacity 增长轨迹（push 20 次）===");
    std::vector<int> v;
    for (int i = 0; i < 20; ++i) {
        v.push_back(i);
        std::printf("  size=%-2zu  capacity=%-2zu\n", v.size(), v.capacity());
    }

    std::puts("\n=== 2. reserve 提速实测：200 万个 32 字节点，重复 5 轮 ===");
    constexpr int N = 2'000'000;
    constexpr int ROUNDS = 5;
    double no_reserve_ms = 0.0, with_reserve_ms = 0.0;

    for (int r = 0; r < ROUNDS; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        std::vector<Point> a;  // A: 不 reserve
        for (int i = 0; i < N; ++i) a.push_back(Point{1.f, 2.f, 3.f, 0.f, i, 0, 0, 0});
        auto t1 = std::chrono::steady_clock::now();
        no_reserve_ms += std::chrono::duration<double, std::milli>(t1 - t0).count();

        t0 = std::chrono::steady_clock::now();
        std::vector<Point> b;  // B: 先 reserve
        b.reserve(N);
        for (int i = 0; i < N; ++i) b.push_back(Point{1.f, 2.f, 3.f, 0.f, i, 0, 0, 0});
        t1 = std::chrono::steady_clock::now();
        with_reserve_ms += std::chrono::duration<double, std::milli>(t1 - t0).count();
    }
    std::printf("  A 不 reserve : %.2f ms（5 轮合计）\n", no_reserve_ms);
    std::printf("  B reserve(%d): %.2f ms（5 轮合计）\n", N, with_reserve_ms);
    std::printf("  倍数 = %.2fx\n", no_reserve_ms / with_reserve_ms);

    std::puts("\n=== 3. 扩容前后指针地址变化（悬垂现场）===");
    std::vector<int> w;
    w.push_back(1);
    int* p = &w[0];
    std::printf("  扩容前: p = %p, *p = %d, capacity=%zu\n", (void*)p, *p, w.capacity());
    for (int i = 2; i <= 6; ++i) w.push_back(i);
    std::printf("  扩容后: p = %p（旧值）, &w[0] = %p, *p = %d\n",
                (void*)p, (void*)&w[0], *p);
    std::printf("  若新地址 != 旧地址，旧 p 就是悬垂指针；继续写 *p 是未定义行为。\n");

    std::puts("\n=== 4. 常用操作：emplace_back / clear / data / shrink ===");
    std::vector<Point> pts;
    pts.emplace_back(Point{1.f, 2.f, 3.f, 0.f, 7, 0, 0, 0});  // 就地构造
    std::cout << "  emplace_back 后 size=" << pts.size()
              << " data()=" << pts.data() << "\n";
    pts.clear();
    std::cout << "  clear() 后 size=" << pts.size() << " capacity=" << pts.capacity()
              << "（容量保留）\n";
    pts.shrink_to_fit();
    std::cout << "  shrink_to_fit 后 capacity=" << pts.capacity() << "\n";
    return 0;
}
