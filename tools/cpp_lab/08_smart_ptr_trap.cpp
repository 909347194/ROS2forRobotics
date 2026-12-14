// 08_smart_ptr_trap.cpp —— 智能指针的四个坑
// 编译: g++ -std=c++20 -O2 08_smart_ptr_trap.cpp -o /tmp/sp
//
// ① share_ptr 循环引用 → 两个对象都永不析构(实测看析构函数不打印)
// ② enable_shared_from_this 在构造/栈对象上调用 → 抛 bad_weak_ptr
// ③ unique_ptr 转 shared_ptr 时,如果原 unique_ptr 还活着 → 双删
// ④ 用裸指针构造两个 shared_ptr → 两个独立控制块 → 双删

#include <cstdio>
#include <memory>
#include <string>

struct Node {
    std::string name;
    std::shared_ptr<Node> peer;          // 相互持有 → 环
    explicit Node(std::string n) : name(std::move(n)) { printf("  + Node(%s) use_count 之后再看\n", name.c_str()); }
    ~Node() { printf("  - ~Node(%s)  析构了\n", name.c_str()); }
};

struct WeakNode {
    std::string name;
    std::weak_ptr<WeakNode> peer;        // 弱引用打断环
    explicit WeakNode(std::string n) : name(std::move(n)) {}
    ~WeakNode() { printf("  - ~WeakNode(%s) 析构了\n", name.c_str()); }
};

struct SelfAware : std::enable_shared_from_this<SelfAware> {
    void hello() {
        auto me = shared_from_this();    // 必须有现成的 shared_ptr 管理者
        printf("   shared_from_this ok, use_count=%ld\n", me.use_count());
    }
};

int main() {
    printf("== ① 循环引用 ==\n");
    {
        auto a = std::make_shared<Node>("a");
        auto b = std::make_shared<Node>("b");
        a->peer = b;
        b->peer = a;
        printf("  a.use_count=%ld b.use_count=%ld\n", a.use_count(), b.use_count());
    }
    printf("  作用域结束,如果上面没有打印 ~Node,就是泄漏\n");

    printf("\n== ①修正:weak_ptr 打断环 ==\n");
    {
        auto a = std::make_shared<WeakNode>("A");
        auto b = std::make_shared<WeakNode>("B");
        a->peer = b;
        b->peer = a;
        printf("  a.use_count=%ld(引用计数只有外部那一个)\n", a.use_count());
    }

    printf("\n== ② shared_from_this 用错 ==\n");
    {
        SelfAware stack_obj;             // 不在 shared_ptr 里
        try {
            stack_obj.hello();
        } catch (const std::bad_weak_ptr& e) {
            printf("  栈对象调用 -> bad_weak_ptr: %s\n", e.what());
        }
        auto heap_obj = std::make_shared<SelfAware>();
        heap_obj->hello();
    }

    printf("\n== ③ unique_ptr 的指针被 shared_ptr 接管后再被 delete ==\n");
    {
        printf("  正确做法: std::shared_ptr<T> s = std::move(u);  所有权转移\n");
        auto u = std::make_unique<int>(5);
        std::shared_ptr<int> s = std::move(u);
        printf("  s 接管后 u.get()=%p s.use_count=%ld\n", (void*)u.get(), s.use_count());
    }

    printf("\n== ④ 同一裸指针造两个控制块 ==\n");
    {
        int* raw = new int(9);
        std::shared_ptr<int> p1(raw);
        // std::shared_ptr<int> p2(raw);   // 两个控制块,各自会 delete → 双删
        printf("  p1.use_count=%ld(若再造一个 p2,就是两个独立控制块)\n", p1.use_count());
        std::shared_ptr<int> p3 = p1;      // 正确:拷贝共享同一控制块
        printf("  拷贝共享之后 use_count=%ld\n", p1.use_count());
    }

    printf("\n结论:① 有环就用 weak_ptr;② shared_from_this 只在 make_shared/new 之后用;\n"
           "      ③ 转移一律 std::move,绝不两个智能指针管同一块裸内存;\n"
           "      ④ 绝不用裸指针构造 shared_ptr —— 用 make_shared\n");
    return 0;
}