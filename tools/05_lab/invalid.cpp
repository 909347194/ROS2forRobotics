// 05_lab/invalid.cpp —— 扩容后旧指针解引用，交给 ASan 抓
// 编译: g++ -std=c++17 -fsanitize=address -g -O0 invalid.cpp -o invalid_asan
#include <vector>
int main() {
    std::vector<int> v{1, 2, 3};
    int* p = &v[0];          // 指向旧内存
    for (int i = 4; i <= 10; ++i) v.push_back(i);  // 触发扩容
    *p = 42;                 // 旧指针悬垂，写已释放内存
    return *p;
}
