// 05_lab/grid_demo.cpp —— 二维数据两种存法实测
// 编译: g++ -std=c++17 -Wall -Wextra -O0 grid_demo.cpp -o grid_demo
#include <cstdio>
#include <vector>

int main() {
    constexpr int ROWS = 3, COLS = 4;

    std::puts("=== A. 嵌套 vector<vector<float>>：每行单独分配 ===");
    std::vector<std::vector<float>> grid(ROWS, std::vector<float>(COLS, 0.f));
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c)
            grid[r][c] = static_cast<float>(r * 10 + c);
    for (int r = 0; r < ROWS; ++r) {
        std::printf("  第%d行 地址=%p: ", r, (void*)grid[r].data());
        for (int c = 0; c < COLS; ++c) std::printf("%5.1f", grid[r][c]);
        std::puts("");
    }
    std::printf("  行地址互不相同 = 每次分配一块；整表不是连续内存\n");

    std::puts("\n=== B. 一维 + 索引：一整块连续内存 ===");
    std::vector<float> flat(ROWS * COLS, 0.f);
    for (int r = 0; r < ROWS; ++r)
        for (int c = 0; c < COLS; ++c)
            flat[r * COLS + c] = static_cast<float>(r * 10 + c);
    std::printf("  整块首地址=%p, 末元素地址=%p, 总字节=%zu\n",
                (void*)flat.data(), (void*)(flat.data() + ROWS * COLS - 1),
                flat.size() * sizeof(float));
    for (int r = 0; r < ROWS; ++r) {
        std::printf("  第%d行: ", r);
        for (int c = 0; c < COLS; ++c)
            std::printf("%5.1f", flat[r * COLS + c]);
        std::puts("");
    }
    return 0;
}
