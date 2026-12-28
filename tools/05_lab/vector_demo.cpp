// 05_lab/vector_demo.cpp —— vector 的 size/capacity、扩容失效与 reserve 实测
// 编译: g++ -std=c++17 -Wall -Wextra -O2 vector_demo.cpp -o vector_demo
#include <chrono>
#include <cstdio>
#include <vector>

// 8 个 4 字节字段 = 32 字节，模拟一个点
struct Point {
    float x, y, z, w;
    int ring, r2, r3, r4;
};

int main() {
    std::puts("=== 1. capacity 增长轨迹（push 20 次，只列容量跳变的时刻）===");
    std::vector<int> v;
    std::size_t last_cap = 0;
    for (int i = 0; i < 20; ++i) {
        v.push_back(i);
        if (v.capacity() != last_cap) {
            std::printf("  size=%-2zu  capacity=%-2zu\n", v.size(), v.capacity());
            last_cap = v.capacity();
        }
    }

    std::puts("\n=== 2. reserve 实测：200 万个 32 字节点，5 轮合计 ===");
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
    std::printf("  B reserve(N) : %.2f ms（5 轮合计）\n", with_reserve_ms);
    std::printf("  倍数 = %.2fx（本机单次测量，随机器变化）\n",
                no_reserve_ms / with_reserve_ms);

    std::puts("\n=== 3. 扩容前后：旧指针指向的地址已经换掉 ===");
    std::vector<int> w;
    w.push_back(1);
    int* p = &w[0];
    std::printf("  扩容前: &w[0]=%p  capacity=%zu\n", (void*)&w[0], w.capacity());
    for (int i = 2; i <= 6; ++i) w.push_back(i);  // 触发多次扩容
    std::printf("  扩容后: &w[0]=%p  旧 p=%p  同一块? %s\n",
                (void*)&w[0], (void*)p, p == &w[0] ? "是" : "否 → p 已悬垂");

    std::puts("\n=== 4. emplace_back / clear / shrink_to_fit ===");
    std::vector<Point> pts;
    pts.emplace_back(Point{1.f, 2.f, 3.f, 0.f, 7, 0, 0, 0});
    std::printf("  emplace_back 后 size=%zu\n", pts.size());
    pts.clear();
    std::printf("  clear() 后 size=%zu  capacity=%zu（容量保留）\n",
                pts.size(), pts.capacity());
    pts.shrink_to_fit();
    std::printf("  shrink_to_fit 后 capacity=%zu\n", pts.capacity());
    return 0;
}