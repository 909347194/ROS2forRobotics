// 13_race_tsan.cpp —— 数据竞争:同一个计数器,三种写法,三种结果
// 编译:
//   g++ -std=c++20 -O2 -pthread 13_race_tsan.cpp -o /tmp/r   && /tmp/r plain
//   g++ -std=c++20 -O1 -g -fsanitize=thread -pthread 13_race_tsan.cpp -o /tmp/rt && /tmp/rt plain
// 三种写法:
//   plain    普通 int      —— -O2 下编译器把整个循环折叠成一次 += 1000000,看起来"一次都没丢"
//   volatile 普通 int + volatile —— 循环折不动了,竞争现形:丢 40%~50%
//   atomic   std::atomic  —— 一次不丢,TSan 也不报
//
// 关键:plain 版本"结果正确"不是因为没竞争,而是 UB 给了编译器优化它的权利。
//      数据竞争的判据只有 TSan 能给你,肉眼和结果都靠不住。

#include <atomic>
#include <cstdio>
#include <cstring>
#include <thread>
#include <vector>

static int g_plain = 0;                     // 有竞争(UB)
static volatile int g_vol = 0;              // 有竞争,但没被优化掉
static std::atomic<int> g_atomic{0};        // 无竞争

static void bump_plain() {
    for (int i = 0; i < 1000000; ++i) ++g_plain;
}
static void bump_vol() {
    for (int i = 0; i < 1000000; ++i) g_vol = g_vol + 1;
}
static void bump_atomic() {
    for (int i = 0; i < 1000000; ++i)
        g_atomic.fetch_add(1, std::memory_order_relaxed);
}

int main(int argc, char** argv) {
    const char* mode = (argc > 1) ? argv[1] : "plain";
    std::vector<std::thread> ts;
    for (int i = 0; i < 2; ++i) {
        if (!std::strcmp(mode, "atomic"))      ts.emplace_back(bump_atomic);
        else if (!std::strcmp(mode, "volatile")) ts.emplace_back(bump_vol);
        else                                    ts.emplace_back(bump_plain);
    }
    for (auto& t : ts) t.join();

    if (!std::strcmp(mode, "atomic")) {
        printf("atomic   : 总数 = %d,丢失 = %d\n", g_atomic.load(), 2000000 - g_atomic.load());
    } else if (!std::strcmp(mode, "volatile")) {
        printf("volatile : 总数 = %d,丢失 = %d\n", g_vol, 2000000 - g_vol);
    } else {
        printf("plain    : 总数 = %d,丢失 = %d\n", g_plain, 2000000 - g_plain);
        printf("           若丢失 = 0,先别高兴:看反汇编,2e6 次自增已经被折成一次加法\n");
    }
    return 0;
}