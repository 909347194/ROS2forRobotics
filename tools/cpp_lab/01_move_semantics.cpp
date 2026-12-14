// 01_move_semantics.cpp —— std::move 到底移动了什么？
// 编译: g++ -std=c++20 -O2 01_move_semantics.cpp -o /tmp/m
//
// 一句话:std::move 不做任何移动,它只是一个 static_cast<T&&>。
//        真正搬东西的是"右值引用形参匹配到的移动构造/移动赋值"。
// 三个由此推出来的事实,本程序逐条实测。

#include <cstdio>
#include <string>
#include <utility>
#include <vector>

struct Traced {
    std::string name;
    explicit Traced(std::string n) : name(std::move(n)) {}

    Traced(const Traced& o) : name(o.name) { printf("  [cpy ctor]   %s\n", name.c_str()); }
    Traced(Traced&& o) noexcept : name(std::move(o.name)) {
        o.name = "<moved>";
        printf("  [move ctor]  %s\n", name.c_str());
    }
    Traced& operator=(const Traced& o) {
        name = o.name;
        printf("  [cpy assign] %s\n", name.c_str());
        return *this;
    }
    Traced& operator=(Traced&& o) noexcept {
        name = std::move(o.name);
        o.name = "<moved>";
        printf("  [move assign] %s\n", name.c_str());
        return *this;
    }
    ~Traced() = default;
};

// ---------------------------------------------------------------- 一
// const 对象 + std::move = 拷贝。因为 const T&& 绑不上 T&&,只能绑 const T&。
static Traced make_const() {
    const Traced c{"const_obj"};
    printf("const Traced + std::move ->  期望:move,实际看下面\n");
    Traced t{std::move(c)};      // 实际调用拷贝构造
    return t;
}

// ---------------------------------------------------------------- 二
// 移动之后源对象"有效但未指定":标准只保证能析构/能赋值。
// 实测:libstdc++ 的 std::string 被搬空,size()==0,但 length() 仍合法。
static void after_move_state() {
    std::string s{"hello world, this is long enough to be heap allocated"};
    std::string d = std::move(s);
    printf("after move: s.size()=%zu  s.empty()=%d  d.size()=%zu\n",
           s.size(), (int)s.empty(), d.size());
    s = "reuse";                            // 合法:可以重新赋值
    printf("reuse ok:  s=\"%s\"\n", s.c_str());
}

// ---------------------------------------------------------------- 三
// 返回局部对象时写 std::move 反而挡住 NRVO(实测看输出里没有 move ctor)
static Traced nrvo_ok() {
    Traced a{"a"};
    return a;                 // NRVO:直接在调用方位置构造,零次拷贝/移动
}
static Traced nrvo_blocked() {
    Traced a{"a"};
    return std::move(a);      // 变成"具名右值",NRVO 失效,必然一次 move ctor
}

// ---------------------------------------------------------------- 四
// 容器里的元素:std::move 一个元素后,容器仍持有它,只是内容被掏空。
static void vector_element() {
    std::vector<std::string> v{"aaa", "bbb", "ccc"};
    std::string taken = std::move(v[1]);
    printf("v.size()=%zu v[1]=\"%s\"(空但对象还在) taken=\"%s\"\n",
           v.size(), v[1].c_str(), taken.c_str());
}

int main() {
    printf("== 一、const + std::move ==\n");
    make_const();

    printf("\n== 二、移动后的源对象 ==\n");
    after_move_state();

    printf("\n== 三、NRVO:返回时别写 std::move ==\n");
    printf("nrvo_ok(): 期望无输出\n");
    { Traced x = nrvo_ok(); }
    printf("nrvo_blocked(): 期望一次 [move ctor]\n");
    { Traced y = nrvo_blocked(); }

    printf("\n== 四、容器元素被 move 走之后 ==\n");
    vector_element();

    printf("\n结论:std::move 只是 cast;能不能真移动,取决于"
           "(1)形参是不是 T&& (2)类型有没有移动构造 (3)对象不是 const\n");
    return 0;
}