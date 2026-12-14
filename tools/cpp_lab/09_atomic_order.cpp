// 09_atomic_order.cpp —— 内存序:relaxed 为什么"丢消息"
// 编译: g++ -std=c++20 -O2 -pthread 09_atomic_order.cpp -o /tmp/ao
// 机器: 2 vCPU,cgroup 限 200000/100000(即 2 核)
//
// 实验设计(经典 store-buffer 测试):
//   线程 P: data = 42;  flag.store(true, X);
//   线程 C: while(!flag.load(X)); assert(data == 42);
// 用 relaxed 时,允许"flag 先被看见、data 还没被看见" → C 读到 data=0。
// 用 release/acquire 时,这条路径被禁止 → 永远读不到 0。
// 说明:在 x86 上 store 顺序天然不重排,所以 relaxed 也常常"看起来正确"
//      —— 真会挂的是 ARM(aarch64)。本机是 x86,实测数字见 OBSERVED.txt。

#include <atomic>
#include <cstdio>
#include <thread>
#include <vector>

static int g_data = 0;
static std::atomic<bool> g_flag{false};
static std::atomic<int> g_bad{0};

template <int MODE>
static void producer() {
    g_data = 42;
    if constexpr (MODE == 0)
        g_flag.store(true, std::memory_order_relaxed);
    else
        g_flag.store(true, std::memory_order_release);
}

template <int MODE>
static void consumer() {
    while (!g_flag.load(MODE == 0 ? std::memory_order_relaxed : std::memory_order_acquire)) {
    }
    if (g_data != 42) g_bad.fetch_add(1, std::memory_order_relaxed);
}

static void run(int rounds, bool relaxed) {
    for (int i = 0; i < rounds; ++i) {
        g_data = 0;
        g_flag.store(false);
        std::thread t1(relaxed ? producer<0> : producer<1>);
        std::thread t2(relaxed ? consumer<0> : consumer<1>);
        t1.join();
        t2.join();
    }
}

int main() {
    const int N = 200000;
    printf("== relaxed 跑 %d 轮 ==\n", N);
    g_bad = 0;
    run(N, true);
    printf("  看到 data != 42 的次数 = %d\n", g_bad.load());

    printf("\n== release/acquire 跑 %d 轮 ==\n", N);
    g_bad = 0;
    run(N, false);
    printf("  看到 data != 42 的次数 = %d\n", g_bad.load());

    printf("\n== 六种内存序的使用场合 ==\n"
           "  relaxed        只保证原子性,不保证顺序。计数器、统计量用它\n"
           "  acquire        读端:后面的读写不能上移到它前面\n"
           "  release        写端:前面的读写不能下移到它后面\n"
           "  acq_rel        读改写(RMW)用\n"
           "  seq_cst        默认,全局单一顺序。能对就用它,性能差距在 x86 上几乎为零\n"
           "  consume        事实上没人实现,别用\n");

    printf("\n== 一条实践规则 ==\n"
           "  \"数据 + 就绪标志\"这种模式,标志一定用 release/acquire(或 seq_cst);\n"
           "  只有纯粹的计数器/统计量,才用 relaxed。\n"
           "  ROS2 里的 sensor callback 到 controller 之间如果跨线程传数据,\n"
           "  用 mutex 或 std::atomic + release/acquire,绝不要裸的普通变量。\n");
    return 0;
}