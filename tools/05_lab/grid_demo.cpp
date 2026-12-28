// 05_lab/grid_demo.cpp —— 二维数据两种存法实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 grid_demo.cpp -o grid_demo
#include <cstdio>
#include <vector>

int main() {
    constexpr int ROWS = 3, COLS = 4;

    std::puts("=== A. 嵌套 vector<vector<float>>：每行单独分配 ===");
    std::vector<std::vector<float>> grid(ROWS, std::vector<float>(COLS, 0.f));
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c) grid[r][c] = static_cast<float>(r * 10 + c);
    long long d01 = reinterpret_cast<char*>(grid[1].data()) -
                    reinterpret_cast<char*>(grid[0].data());
    long long d12 = reinterpret_cast<char*>(grid[2].data()) -
                    reinterpret_cast<char*>(grid[1].data());
    std::printf("  第0行=%p  第1行=%p  第2行=%p\n",
                (void*)grid[0].data(), (void*)grid[1].data(), (void*)grid[2].data());
    std::printf("  行间地址差: %lld 字节 / %lld 字节（行宽只有 16 字节）\n", d01, d12);
    std::puts("  行与行不连续：1 个外层 + 3 个行数组 = 共 4 次分配");

    std::puts("\n=== B. 一维 + 索引：一整块连续内存 ===");
    std::vector<float> flat(ROWS * COLS, 0.f);
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c) flat[r * COLS + c] = static_cast<float>(r * 10 + c);
    long long span = reinterpret_cast<char*>(&flat.back()) -
                     reinterpret_cast<char*>(&flat.front());
    std::printf("  首元素=%p  末元素=%p\n", (void*)&flat.front(), (void*)&flat.back());
    std::printf("  首尾差 = %lld 字节 = %d × sizeof(float) → 完全连续\n",
                span, ROWS * COLS - 1);
    std::printf("  第1行起点 = 首地址 + %zu 字节（= COLS × 4）\n", COLS * sizeof(float));

    double sum_a = 0, sum_b = 0;
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c) {
            sum_a += grid[r][c];
            sum_b += flat[r * COLS + c];
        }
    std::printf("\n  两种存法求和一致: %s（%.0f）\n",
                sum_a == sum_b ? "是" : "否", sum_a);
    return 0;
}