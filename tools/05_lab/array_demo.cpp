// 05_lab/array_demo.cpp —— C 数组 vs std::array 实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 array_demo.cpp -o array_demo
#include <array>
#include <cstddef>
#include <cstdio>
#include <iostream>

// C 数组传进函数后，长度信息就丢了：参数退化成指针
int sum_c_array(int p[], int n) {
    int s = 0;
    for (int i = 0; i < n; ++i) s += p[i];
    // sizeof(p) 在这里是指针大小，再也不是数组大小
    std::printf("  [函数内] sizeof(p) = %zu 字节（指针，不是数组）\n", sizeof(p));
    return s;
}

// std::array 传引用，长度跟着类型走，不退化
int sum_std_array(const std::array<int, 3>& a) {
    int s = 0;
    for (int x : a) s += x;
    std::printf("  [函数内] a.size() = %zu\n", a.size());
    return s;
}

int main() {
    std::puts("=== 1. C 数组 ===");
    int a[3] = {1, 2, 3};
    std::printf("  sizeof(a) = %zu, sizeof(a[0]) = %zu, 元素个数 = %zu\n",
                sizeof(a), sizeof(a[0]), sizeof(a) / sizeof(a[0]));
    std::printf("  求和 = %d\n", sum_c_array(a, 3));

    std::puts("\n=== 2. std::array ===");
    std::array<int, 3> b{4, 5, 6};
    std::printf("  b.size() = %zu, b[1] = %d, b.at(1) = %d\n",
                b.size(), b[1], b.at(1));
    std::printf("  求和 = %d\n", sum_std_array(b));

    std::puts("\n=== 3. 两种越界访问的区别 ===");
    // [] 不做检查：越界是未定义行为，程序不报错
    std::cout << "  b[10] (无检查) = " << b[10] << "  // 未定义行为，结果不可预测\n";
    // at() 带检查：越界抛 std::out_of_range，运行期能被捕获
    try {
        std::cout << "  b.at(10) = " << b.at(10) << "\n";
    } catch (const std::exception& e) {
        std::cout << "  捕获异常: " << e.what() << "\n";
    }

    std::puts("\n=== 4. 默认初始化 vs 零初始化 ====");
    std::array<int, 3> x;      // 栈上未初始化，值是垃圾
    std::array<int, 3> y{};    // {} 强制零初始化
    std::printf("  x[0] = %d (未初始化)   y[0] = %d (零初始化)\n", x[0], y[0]);

    std::puts("\n=== 5. 遍历：下标 / 范围-for / 迭代器 三种写法 ===");
    for (std::size_t i = 0; i < b.size(); ++i) std::cout << "  [" << i << "] " << b[i] << "\n";
    for (int v : b) std::cout << "  range-for: " << v << "\n";
    for (auto it = b.begin(); it != b.end(); ++it) std::cout << "  迭代器: " << *it << "\n";
    return 0;
}
