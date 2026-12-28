// 05_lab/array_demo.cpp —— C 数组 vs std::array 实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 array_demo.cpp -o array_demo
#include <array>
#include <cstdio>
#include <exception>

// C 数组传进函数后长度信息就丢了：形参退化成指针
int sum_c_array(int p[], int n) {
    int s = 0;
    for (int i = 0; i < n; ++i) s += p[i];
    std::printf("  [函数内] sizeof(p) = %zu 字节（指针，不是数组）\n", sizeof(p));
    return s;
}

// std::array 按 const 引用传：长度跟着类型走，不退化
int sum_std_array(const std::array<int, 3>& a) {
    int s = 0;
    for (int x : a) s += x;
    return s;
}

int main() {
    std::puts("=== 1. C 数组：长度写在类型里 ===");
    int a[3] = {1, 2, 3};
    a[0] = 10;  // 下标改元素
    int sum = 0;
    for (int i = 0; i < 3; ++i) sum += a[i];  // 下标遍历
    std::printf("  sizeof(a)=%zu  sizeof(a[0])=%zu  元素个数=%zu\n",
                sizeof(a), sizeof(a[0]), sizeof(a) / sizeof(a[0]));
    std::printf("  a = {%d, %d, %d}  求和 = %d\n", a[0], a[1], a[2], sum);

    std::puts("\n=== 2. C 数组传函数：退化成指针 ===");
    std::printf("  [main] sizeof(a) = %zu 字节（数组）\n", sizeof(a));
    std::printf("  求和 = %d\n", sum_c_array(a, 3));

    std::puts("\n=== 3. std::array：长度跟类型走 ===");
    std::array<int, 3> b{4, 5, 6};
    std::printf("  b.size()=%zu  b[1]=%d  b.at(1)=%d  求和=%d\n",
                b.size(), b[1], b.at(1), sum_std_array(b));
    try {
        std::printf("  b.at(10) = %d\n", b.at(10));
    } catch (const std::exception& e) {
        std::printf("  b.at(10) 抛出: %s\n", e.what());
    }

    std::puts("\n=== 4. 默认初始化 vs 零初始化 ===");
    std::array<int, 3> x;    // 未初始化：值时垃圾值，不读它
    std::array<int, 3> y{};  // {} 强制零初始化
    (void)x;
    std::printf("  y = {%d, %d, %d}\n", y[0], y[1], y[2]);
    return 0;
}