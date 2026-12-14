// 10_exception_safety.cpp —— 异常安全三级保证,以及 vector 扩容时选 move 还是 copy
// 编译: g++ -std=c++20 -O2 10_exception_safety.cpp -o /tmp/es
//
// 两个重点:
//   1. 三个等级:不抛(noexcept)/ 强保证(失败就回滚)/ 基本保证(不泄漏、对象仍可用)
//   2. std::vector 扩容时,元素若"移动构造不是 noexcept",它会退回用拷贝构造
//      —— 为了满足强保证。这一条在 ROS2 里对消息容器有直接影响。

#include <cstdio>
#include <cstring>
#include <stdexcept>
#include <utility>
#include <vector>

// ------------------------------------------------------------------ 1
static int g_copy = 0, g_move = 0;

struct MayThrowMove {
    int v;
    explicit MayThrowMove(int x) : v(x) {}
    MayThrowMove(const MayThrowMove& o) : v(o.v) { ++g_copy; }
    MayThrowMove(MayThrowMove&& o) : v(o.v) { ++g_move; }      // 没有 noexcept
};

struct NoThrowMove {
    int v;
    explicit NoThrowMove(int x) : v(x) {}
    NoThrowMove(const NoThrowMove& o) : v(o.v) { ++g_copy; }
    NoThrowMove(NoThrowMove&& o) noexcept : v(o.v) { ++g_move; }
};

// ------------------------------------------------------------------ 2
// 强保证:全部算完再提交(拷贝交换惯用法)
class Buffer {
    int* data_ = nullptr;
    size_t n_ = 0;

public:
    explicit Buffer(size_t n) : data_(new int[n]()), n_(n) {}
    Buffer(const Buffer& o) : data_(new int[o.n_]), n_(o.n_) {
        std::memcpy(data_, o.data_, n_ * sizeof(int));
    }
    Buffer(Buffer&& o) noexcept : data_(o.data_), n_(o.n_) {
        o.data_ = nullptr;
        o.n_ = 0;
    }
    Buffer& operator=(Buffer o) {          // 按值传参 = 一步拿到完整副本
        swap(o);                            // 交换永不失败 → 不会半途抛出
        return *this;
    }
    void swap(Buffer& o) noexcept {
        std::swap(data_, o.data_);
        std::swap(n_, o.n_);
    }
    ~Buffer() { delete[] data_; }
    size_t size() const { return n_; }

    // 会抛的操作:先把新数据准备好,成功后再替换
    void resize(size_t n) {
        int* fresh = new int[n]();           // 可能抛 bad_alloc,此时 this 未被改动
        std::copy(data_, data_ + std::min(n_, n), fresh);
        delete[] data_;
        data_ = fresh;
        n_ = n;
    }
};

int main() {
    printf("== 一、扩容时用 move 还是 copy ==\n");
    {
        std::vector<MayThrowMove> a;
        a.reserve(1);
        a.emplace_back(1);
        g_copy = g_move = 0;
        for (int i = 0; i < 32; ++i) a.emplace_back(i);    // 触发多次扩容
        printf("  移动构造没有 noexcept: copy=%d move=%d  → 走拷贝\n", g_copy, g_move);
    }
    {
        std::vector<NoThrowMove> b;
        b.reserve(1);
        b.emplace_back(1);
        g_copy = g_move = 0;
        for (int i = 0; i < 32; ++i) b.emplace_back(i);
        printf("  移动构造标了 noexcept: copy=%d move=%d  → 走移动\n", g_copy, g_move);
    }

    printf("\n== 二、强保证:失败就回滚 ==\n");
    Buffer buf(8);
    printf("  初始 size=%zu\n", buf.size());
    try {
        buf.resize(1ull << 60);              // 一定 bad_alloc
    } catch (const std::bad_alloc&) {
        printf("  resize 抛 bad_alloc,但对象仍是 size=%zu —— 强保证成立\n", buf.size());
    }

    printf("\n== 三、拷贝交换为什么天然是强保证 ==\n"
           "  operator=(Buffer o) 先按值完成全部拷贝工作(这一步失败,this 毫发无损);\n"
           "  之后只剩 swap —— 交换指针,永不抛。\n"
           "  所以\"赋值\"这个动作要么完整成功,要么完全没发生。\n");

    printf("== 四、该怎么选 ==\n"
           "  析构、移动构造、移动赋值、swap  → 一律 noexcept(否则容器性能与保证都会退化)\n"
           "  拷贝赋值                        → 拷贝交换,拿到强保证\n"
           "  其余成员函数                    → 至少基本保证:不泄漏、不留下坏对象\n");
    return 0;
}