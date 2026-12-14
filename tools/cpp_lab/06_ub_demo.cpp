// 06_ub_demo.cpp —— 未定义行为在优化前后的差别
// 编译两次:
//   g++ -std=c++20 -O0 06_ub_demo.cpp -o /tmp/ub0 && /tmp/ub0
//   g++ -std=c++20 -O2 06_ub_demo.cpp -o /tmp/ub2 && /tmp/ub2
// 同一个源文件,同一个 libc,只有优化档不同 —— 结果会不一样。
// 这道题的价值:让你看到"能跑"和"正确"是两件事。

#include <cstdio>
#include <climits>
#include <cstdint>

// ① 有符号溢出是 UB,不是"回绕"
static int overflow(int x) {
    return x + 1 > x;              // 编译器可假设不发生溢出,把整个判断优化成 true
}

// ② 空指针解引用前的判空,可能被优化掉
static int deref_or_zero(int* p) {
    int v = *p;                    // 编译器可以由"这里解引用了"推出 p != nullptr
    if (p == nullptr) return 0;    // 于是这次判断成为死代码
    return v;
}

// ③ 移位宽度超限是 UB
static unsigned shift_wide(unsigned v, int n) {
    return v << n;                 // n 必须 < 32
}

// ④ 未初始化读取:值是"不确定"的
static void uninit_read() {
    int arr[4];
    int s = 0;
    for (int i = 0; i < 4; ++i) s += arr[i];
    printf("  未初始化数组求和 = %d (任意值)\n", s);
}

// ⑤ 用 UB 写"靠溢出结束的循环" —— 一旦假设不溢出,它就没有出口
// 为了能跑完,这里加了一个纯观察用的步数上限;真实代码里没有这个上限,
// 结果就是 -O2 下永久挂住。
static unsigned long long loop_until_overflow() {
    int i = 0;
    unsigned long long steps = 0;
    while (i >= 0) {               // 期望在 i 溢出成负数时退出 —— 但那是 UB
        ++i;
        if (++steps > 500000000ull) {
            printf("  跑了 5 亿步仍未退出:优化器已按\"不会溢出\"处理,循环没有出口\n");
            break;
        }
    }
    return steps;
}

int main() {
    printf("== ① 有符号溢出 ==\n");
    printf("  INT_MAX+1 > INT_MAX 判断结果 = %d\n", overflow(INT_MAX));

    printf("\n== ② 解引用后的判空 ==\n");
    int dummy = 7;
    printf("  正常指针 = %d\n", deref_or_zero(&dummy));

    printf("\n== ③ 移位宽度超限 ==\n");
    printf("  1u << 32 = 0x%x\n", shift_wide(1u, 32));

    printf("\n== ④ 未初始化读取 ==\n");
    uninit_read();

    printf("\n== ⑤ 依赖 UB 的循环 ==\n");
    unsigned long long st = loop_until_overflow();
    printf("  实际步数 = %llu\n", st);

    printf("\n== 正确的写法 ==\n");
    printf("  溢出用 __builtin_add_overflow: ");
    int out = 0;
    bool ovf = __builtin_add_overflow(INT_MAX, 1, &out);
    printf("ovf=%d out=%d\n", (int)ovf, out);
    printf("  无符号溢出用 uint32_t(defined,按 2^32 回绕)\n");
    printf("  判空放在解引用之前;变量声明时就初始化\n");
    return 0;
}