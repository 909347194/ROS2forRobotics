// 12_number_trap.cpp —— 数字类型的坑:提升、回绕、浮点
// 编译: g++ -std=c++20 -O2 -Wall -Wextra 12_number_trap.cpp -o /tmp/nt
//
// 五个每天都可能踩的:
//   ① 无符号遇到负数 → 巨大值
//   ② size_t 与 int 比较 / 相减
//   ③ 浮点不能用 == 比
//   ④ 0.1+0.2
//   ⑤ int 与 double 混合运算,大整数被静默截断

#include <cmath>
#include <cstdint>
#include <cstdio>

int main() {
    printf("== ① 无符号 + 负数 ==\n");
    {
        unsigned u = 1;
        int i = -2;
        printf("  1u + (-2) = %u  (int 被转成 unsigned)\n", u + i);
        printf("  if (u + i > 0) 成立吗? %s  <- 永远成立\n", (u + i > 0) ? "成立" : "不成立");
    }

    printf("\n== ② size_t 与 int ==\n");
    {
        int n = 3;
        size_t len = 5;
        printf("  len - n = %zu (1..5 都正常)\n", len - static_cast<size_t>(n));
        printf("  n - len 会写成 size_t 相减 → %zu(不是 -2)\n",
               static_cast<size_t>(n) - len);
        printf("  倒序循环写 i >= 0 而 i 是 size_t → 死循环\n");
        for (size_t k = 3; k-- > 0;) printf("    k=%zu ", k);
        printf("\n  上面这种写法(k-- > 0)才是安全的倒序\n");
    }

    printf("\n== ③ 浮点相等 ==\n");
    {
        double a = 0.1 + 0.2;
        double b = 0.3;
        printf("  0.1+0.2 == 0.3 ? %s\n", (a == b) ? "true" : "false");
        printf("  0.1+0.2 = %.17f\n", a);
        printf("  0.3     = %.17f\n", b);
        printf("  用容差: |a-b| < 1e-9 -> %s\n", (std::fabs(a - b) < 1e-9) ? "true" : "false");
        printf("  printf 只印 6 位,所以 .6f 看起来\"相等\" —— 显示屏会骗人\n");
    }

    printf("\n== ④ 整数与浮点混合 ==\n");
    {
        long long big = (1LL << 53) + 1;          // 超过 double 的整数精度
        double d = big;
        printf("  (2^53+1) 转 double 再转回 = %lld  (丢了 1)\n", (long long)d);
        int i = 7, j = 2;
        printf("  i/j = %d   (int 除法)\n", i / j);
        printf("  i/2.0 = %f (混合运算结果按 double)\n", i / 2.0);
        printf("  (double)i/j = %f\n", (double)i / j);
    }

    printf("\n== ⑤ char 的符号性 ==\n");
    {
        char c = static_cast<char>(200);
        printf("  (char)200 当整数打印 = %d  (x86 上 char 有符号 → -56)\n", c);
        uint8_t u8 = static_cast<uint8_t>(200);
        printf("  (uint8_t)200 = %u  <- 处理字节流一律用 uint8_t/std::byte\n", u8);
    }

    printf("\n== ⑥ 怎么让编译器帮你查 ==\n"
           "  -Wall -Wextra -Wconversion -Wsign-compare -Wshadow\n"
           "  -fsanitize=undefined,address  运行期抓溢出/越界/悬垂\n"
           "  机器人工程里还有一条:时间戳一律 int64_t 纳秒,不用 double 秒\n"
           "  (double 只有 53 位尾数,纳秒时间戳在第 104 天左右就开始掉精度)\n");
    return 0;
}