// 04_raii_order.cpp —— 初始化顺序、析构顺序、异常时谁被析构
// 编译: g++ -std=c++20 -O2 -Wall 04_raii_order.cpp -o /tmp/r
//
// 三条铁律:
//   1. 成员初始化顺序 = **声明顺序**,与初始化列表书写顺序无关(-Wreorder 会警告)
//   2. 析构顺序 = 构造完成顺序的逆序
//   3. 构造函数抛异常时,**已经构造完成的成员**会被析构,**没构造的不析构**,
//      而当前类的析构函数不执行 —— 所以构造失败只能靠成员自己的 RAII 收尾

#include <cstdio>
#include <stdexcept>
#include <string>

struct Noisy {
    std::string n;
    explicit Noisy(std::string name) : n(std::move(name)) { printf("  + %s\n", n.c_str()); }
    ~Noisy() { printf("  - %s\n", n.c_str()); }
};

struct Order {
    Noisy a{"a-first-declared"};
    Noisy b{"b-second-declared"};
    Noisy c{"c-third-declared"};

    // 故意按相反顺序写初始化列表:实际仍按声明顺序 a→b→c
    Order() : c("c-third-declared"), b("b-second-declared"), a("a-first-declared") {
        printf("  == Order() 函数体开始(此时三个成员都已构造)\n");
    }
    ~Order() { printf("  == ~Order() 函数体(之后成员逆序析构 c→b→a)\n"); }
};

// 初始化列表里"拿 b 算 a"的真实陷阱
struct BadOrder {
    int a;
    int b;
    BadOrder() : a(b + 1), b(10) {}     // a 用的是未初始化的 b
};

struct GoodOrder {
    int b;
    int a;
    GoodOrder() : b(10), a(b + 1) {}    // 声明 b 在 a 前,才安全
};

// 构造函数中途抛异常
struct Thrower {
    Noisy first{"first"};
    Noisy second{"second"};
    Thrower(bool boom) {
        if (boom) throw std::runtime_error("构造失败");
        printf("  Thrower 构造完成\n");
    }
    ~Thrower() { printf("  ~Thrower()\n"); }
};

int main() {
    printf("== 一、声明顺序 vs 初始化列表顺序 ==\n");
    { Order o; }

    printf("\n== 二、初始化列表引用未初始化成员 ==\n");
    BadOrder bo;
    GoodOrder go;
    printf("BadOrder: a=%d b=%d  (a 期望 11,实际是垃圾+1)\n", bo.a, bo.b);
    printf("GoodOrder: a=%d b=%d\n", go.a, go.b);

    printf("\n== 三、构造抛异常,谁被析构 ==\n");
    try {
        Thrower t(true);
    } catch (const std::exception& e) {
        printf("  caught: %s\n", e.what());
        printf("  注意:~Thrower() 没有打印 —— 对象从未构造完成\n"
               "        但 first/second 打印了析构 —— 成员自己的 RAII 兜住了\n");
    }

    printf("\n结论:资源一律放进成员的 RAII 类型里,构造函数只做\"能失败的事\"\n"
           "      而且失败时不做手工清理 —— 清理已经在成员的析构里了\n");
    return 0;
}