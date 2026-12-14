// f23_lab/chase.cpp —— 链表的真正代价不是指针,是「访存不可预测」
//
// 三组用同一批数据(同样的 1200 万个点),只有「访问顺序」不同:
//   S 顺序数组       : 预取器提前 10 步就把数据拉进来了
//   R 随机链         : 每个 next 都指向随机位置,硬件预取器失效 → 每次付一次延迟
//   P 随机链 + 预取  : 手动 __builtin_prefetch 提前 1 步,把延迟藏起来一部分
//
// 编译: g++ -std=c++17 -O2 chase.cpp -o chase && taskset -c 0 ./chase
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdint>
#include <random>
#include <vector>

static const std::size_t N = 12'000'000;

struct Node { float x; Node* next; };     // 16 字节对齐后正好 16:一半是数据一半是链接

template <class F> double best(F&& f, int rounds = 5) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        volatile double sink = f();
        (void)sink;
        auto t1 = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    std::sort(t.begin(), t.end());
    return t.front();
}

int main() {
    std::vector<Node> nodes(N);
    for (std::size_t i = 0; i < N; ++i) nodes[i].x = float(i) * 0.5f;

    // 随机置换:第 i 个被访问的节点是 perm[i]
    std::vector<std::uint32_t> perm(N);
    for (std::size_t i = 0; i < N; ++i) perm[i] = static_cast<std::uint32_t>(i);
    std::mt19937 rng(20261214);
    std::shuffle(perm.begin(), perm.end(), rng);
    for (std::size_t i = 0; i + 1 < N; ++i)
        nodes[perm[i]].next = &nodes[perm[i + 1]];   // 链:一次走一个随机位置
    nodes[perm[N - 1]].next = nullptr;
    Node* head = &nodes[perm[0]];

    auto seq = [&] {                              // S: 顺序
        double s = 0;
        for (const auto& n : nodes) s += n.x;
        return s;
    };
    auto rand_chain = [&] {                       // R: 随机链
        double s = 0;
        for (Node* p = head; p; p = p->next) s += p->x;
        return s;
    };
    auto rand_prefetch = [&] {                     // P: 随机链 + 提前 1 步预取
        double s = 0;
        Node* p = head;
        if (p) __builtin_prefetch(p->next, 0, 3);
        for (; p; p = p->next) {
            if (p->next) __builtin_prefetch(p->next->next, 0, 3);
            s += p->x;
        }
        return s;
    };

    // M 批处理:不用指针链,把顺序存成索引表(4 B 步进,预取器友好),
    //   一次取 8 个索引 → 8 次数据访存彼此独立,可以同时在途(MLP=8)
    auto batch = [&] {
        double s = 0;
        for (std::size_t i = 0; i + 8 <= N; i += 8) {
            s += nodes[perm[i]].x +     nodes[perm[i + 1]].x + nodes[perm[i + 2]].x +
                 nodes[perm[i + 3]].x + nodes[perm[i + 4]].x + nodes[perm[i + 5]].x +
                 nodes[perm[i + 6]].x + nodes[perm[i + 7]].x;
        }
        return s;
    };

    double t1 = best(seq), t2 = best(rand_chain), t3 = best(rand_prefetch), t4 = best(batch);
    std::printf("节点 %zu,工作集 %.0f MB(单节点 %zu B)\n", N, N * sizeof(Node) / 1e6, sizeof(Node));
    std::printf("S 顺序数组        : %7.2f ms\n", t1);
    std::printf("R 随机链          : %7.2f ms  → 慢 %.1f×（同一个加法,只是地址不可预测）\n", t2, t2 / t1);
    std::printf("P 随机链+预取     : %7.2f ms  → 比 R 快 %.2f×（只提前 1 步,也够藏一次 DRAM 延迟）\n",
                t3, t2 / t3);
    std::printf("M 索引表+批 8     : %7.2f ms  → 比 R 快 %.1f×（把一条依赖链拆成 8 条独立访问）\n",
                t4, t2 / t4);
    std::printf("换算: 每节点 S=%.1f ns, R=%.1f ns  —— 差的那部分是等内存,不是算\n",
                t1 * 1e6 / N, t2 * 1e6 / N);
    return 0;
}
