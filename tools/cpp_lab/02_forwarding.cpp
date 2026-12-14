// 02_forwarding.cpp —— 万能引用、引用折叠、std::forward
// 编译: g++ -std=c++20 -O2 02_forwarding.cpp -o /tmp/f
//
// 三个必须分清的写法:
//   T&&   形参  : T 由实参推导 → 万能引用(转发引用)
//   Foo&&        : 没有推导 → 纯右值引用
//   auto&&       : 万能引用,规则同 T&&
// 关键规则(引用折叠):
//   &  + &  = &        &  + && = &        && + & = &        && + && = &&
// 所以实参是左值时 T 推导成 Foo&,T&& 折叠成 Foo& —— 左值不会被人偷走。

#include <cstdio>
#include <string>
#include <type_traits>
#include <utility>

template <typename T>
const char* kind_of(T&&) {
    if (std::is_lvalue_reference_v<T&&>) return "lvalue-ref";
    if (std::is_rvalue_reference_v<T&&>) return "rvalue-ref";
    return "value";
}

struct Probe {
    Probe() = default;
    Probe(const Probe&) { printf("      [copy]\n"); }
    Probe(Probe&&) noexcept { printf("      [move]\n"); }
};

// ① 只写成 T&& 但不转发:名字 v 本身是左值 → 下一层永远收到左值
template <typename T>
void layer_bad(T&& v) {
    printf("    传到下一层(没用 forward): ");
    Probe p = v;                 // 拷贝!
    (void)p;
}

// ② 正确转发
template <typename T>
void layer_good(T&& v) {
    printf("    传到下一层(用了 forward): ");
    Probe p = std::forward<T>(v);
    (void)p;
}

template <typename T>
void relay_bad(T&& v) { layer_bad(v); }         // 二次转发丢掉右值性

template <typename T>
void relay_good(T&& v) { layer_good(std::forward<T>(v)); }

int main() {
    printf("== 一、推导结果 ==\n");
    int x = 1;
    const int cx = 2;
    printf("f(x)        -> %s\n", kind_of(x));
    printf("f(cx)       -> %s\n", kind_of(cx));
    printf("f(3)        -> %s\n", kind_of(3));
    printf("f(std::move(x)) -> %s\n", kind_of(std::move(x)));
    auto&& u = x;               // 折叠成 int&
    printf("auto&& u = x;  is_lvalue_ref=%d\n", (int)std::is_lvalue_reference_v<decltype(u)>);

    printf("\n== 二、进到函数体后,右值引用形参是左值 ==\n");
    printf("  layer_bad(Probe{}):\n");
    layer_bad(Probe{});
    printf("  layer_good(Probe{}):\n");
    layer_good(Probe{});

    printf("\n== 三、多层转发:漏一次 forward,后面全变拷贝 ==\n");
    printf("  relay_bad(Probe{}):\n");
    relay_bad(Probe{});
    printf("  relay_good(Probe{}):\n");
    relay_good(Probe{});

    printf("\n== 四、写错的两种形态 ==\n");
    printf("  const T&&  → 不是万能引用,实参必须是右值,且转发出去仍是 const\n");
    printf("  T&& + 给 T 显式指定 → 也不是万能引用,变成固定类型\n");
    const Probe cp;
    // layer_good<const Probe&>(cp);   // 显式指定 T 后 T&& = const Probe& ,仍是引用
    printf("  (这两条只写在注释里,因为写错就直接编不过 —— 正是它们的危险之处:\n"
           "   能编过的那部分悄悄退化成拷贝)\n");
    return 0;
}