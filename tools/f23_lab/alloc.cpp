// f23_lab/alloc.cpp —— 每帧 new 一次,和一次分配一辈子的差别
//
// 场景: 一个 20 万点的点云装进「链表式」容器(真实代码里常见:
//        每点 new 一个 Node,节点里带 next 指针,便于插删)
//
// A 每点 new/delete(裸指针链表)
// B unique_ptr 链表(一样一次一个,但多了 RAII)
// C 一次 vector 分配 + 索引当下一个(对象池:memory pool)
// D vector 边 push_back 边长(看 realloc 的代价) vs 预留后 push_back
//
// 编译: g++ -std=c++17 -O2 alloc.cpp -o alloc && taskset -c 0 ./alloc
#include <chrono>
#include <cstdio>
#include <memory>
#include <numeric>
#include <vector>
#include <algorithm>

static const std::size_t N = 200'000;

template <class F> double best(F&& f, int rounds = 5) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        volatile double sink = f();
        (void)sink;
        auto t1 = std::chrono::steady_clock::now();
        t.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    }
    std::sort(t.begin(), t.end());
    return t.front();
}

struct Node { float x, y, z; Node* next; };

int main() {
    std::printf("点数 %zu\n", N);

    // A 每点 new + delete
    double ta = best([] {
        Node* head = nullptr;
        for (std::size_t i = 0; i < N; ++i) {
            Node* n = new Node{float(i), float(i) * 0.5f, 0.1f, head};
            head = n;
        }
        double s = 0;
        for (Node* p = head; p; p = p->next) s += p->x;
        while (head) { Node* n = head->next; delete head; head = n; }
        return s;
    });

    // B unique_ptr: 同样的分配次数,只是包了 RAII
    double tb = best([] {
        std::unique_ptr<Node> head;
        for (std::size_t i = 0; i < N; ++i)
            head = std::make_unique<Node>(Node{float(i), float(i) * 0.5f, 0.1f, head.release()});
        double s = 0;
        for (const Node* p = head.get(); p; p = p->next) s += p->x;
        return s;
    });

    // C 对象池:一次分配,用索引当下一个 —— 没有 20 万次 malloc
    struct Pool { std::vector<Node> nodes; std::vector<std::uint32_t> next; };
    double tc = best([] {
        Pool p;
        p.nodes.resize(N); p.next.assign(N, 0xFFFFFFFFu);
        std::uint32_t head = 0xFFFFFFFFu;
        for (std::size_t i = 0; i < N; ++i) {
            p.nodes[i] = Node{float(i), float(i) * 0.5f, 0.1f, nullptr};
            p.next[i] = head; head = static_cast<std::uint32_t>(i);
        }
        double s = 0;
        for (std::uint32_t i = head; i != 0xFFFFFFFFu; i = p.next[i]) s += p.nodes[i].x;
        return s;
    });

    // D vector 增长:不 reserve vs reserve
    double td1 = best([] {
        std::vector<Node> v;
        for (std::size_t i = 0; i < N; ++i) v.push_back(Node{float(i), 0.0f, 0.1f, nullptr});
        double s = 0;
        for (const auto& n : v) s += n.x;
        return s;
    });
    double td2 = best([] {
        std::vector<Node> v;
        v.reserve(N);
        for (std::size_t i = 0; i < N; ++i) v.push_back(Node{float(i), 0.0f, 0.1f, nullptr});
        double s = 0;
        for (const auto& n : v) s += n.x;
        return s;
    });

    std::printf("A 每点 new/delete   : %7.2f ms\n", ta);
    std::printf("B unique_ptr 链表   : %7.2f ms  (%.2f× vs A —— 同样是 20 万次分配)\n", tb, ta / tb);
    std::printf("C 对象池(一次分配): %7.2f ms  (%.2f× vs A)\n", tc, ta / tc);
    std::printf("D push_back 不预留  : %7.2f ms\n", td1);
    std::printf("D push_back 预留    : %7.2f ms  (%.2f× —— 差的那部分是 18 次 realloc + 搬 3.2 MB×n)\n",
                td2, td1 / td2);
    return 0;
}
