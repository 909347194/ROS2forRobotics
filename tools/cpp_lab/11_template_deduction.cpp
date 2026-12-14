// 11_template_deduction.cpp —— 模板推导、decltype、if constexpr
// 编译: g++ -std=c++20 -O2 11_template_deduction.cpp -o /tmp/td
//
// 五个最容易记错的推导结果,用 typeid/编译期断言逐个钉住:
//   ① 按值形参 T:丢掉 const、丢掉引用、数组退化成指针
//   ② 转发引用 T&&:左值 → T=U&,右值 → T=U
//   ③ auto 与 decltype 不一致:auto 按值推导,decltype(expr) 原样保留
//   ④ decltype(auto) 才能把引用带回来
//   ⑤ if constexpr 丢弃的分支不实例化,但语法必须正确

#include <cstdio>
#include <string>
#include <type_traits>
#include <typeinfo>

// ① 按值:const/引用/数组全部被剥掉
template <typename T>
const char* by_value(T) { return typeid(T).name(); }

// ② 转发引用
template <typename T>
const char* fwd(T&&) {
    if (std::is_lvalue_reference_v<T>) return "T = U&";
    return "T = U";
}

// ③④ 返回类型
template <typename C>
auto first_by_auto(C& c) { return c[0]; }            // 按值,丢掉引用

template <typename C>
decltype(auto) first_by_decltype(C& c) { return c[0]; } // 带引用回来

// ⑤ if constexpr:丢弃分支不求值,但必须能解析
template <typename T>
std::string describe(const T& v) {
    if constexpr (std::is_integral_v<T>) {
        return "integral:" + std::to_string(v);
    } else if constexpr (std::is_floating_point_v<T>) {
        return "float:" + std::to_string(v);
    } else {
        return std::string("other:") + v.c_str();       // 只在 T 无 c_str 时才被检验
    }
}

// 数组退化实测
template <typename T, size_t N>
constexpr size_t arr_size(T (&)[N]) { return N; }

int main() {
    printf("== 一、按值形参 T 的推导 ==\n");
    const int ci = 1;
    int arr[5] = {};
    printf("  by_value(ci)      -> T=%s (const 被剥掉)\n", by_value(ci));
    printf("  by_value(arr)     -> T=%s (数组退化成指针)\n", by_value(arr));
    printf("  by_value(\"lit\")   -> T=%s (const char*)\n", by_value("lit"));

    printf("\n== 二、T&& 的推导 ==\n");
    int x = 1;
    printf("  fwd(x)           -> %s\n", fwd(x));
    printf("  fwd(1)           -> %s\n", fwd(1));

    printf("\n== 三、auto 丢掉引用 ==\n");
    std::string s = "abc";
    std::string& rs = s;
    auto a1 = rs;
    a1 += "X";
    printf("  auto a1 = rs; a1 += \"X\";  s=\"%s\" -> auto 是拷贝,原串不动\n", s.c_str());
    decltype(auto) a2 = rs;
    a2 += "Y";
    printf("  decltype(auto) a2 = rs; a2 += \"Y\"; s=\"%s\" -> 是引用,改了原串\n",
           s.c_str());

    printf("\n== 四、auto 与 decltype 的对照 ==\n");
    printf("  first_by_auto     是引用吗? %d  (期望 0:返回的是拷贝)\n",
           (int)std::is_reference_v<decltype(first_by_auto(s))>);
    printf("  first_by_decltype 是引用吗? %d  (期望 1)\n",
           (int)std::is_reference_v<decltype(first_by_decltype(s))>);
    printf("  注意 typeid 会把引用剥掉,所以不能用 typeid 区分这两者\n");

    printf("\n== 五、数组长度:只有引用形参能保住 N ==\n");
    printf("  arr_size(arr) = %zu  sizeof(arr)/sizeof(arr[0]) = %zu\n",
           arr_size(arr), sizeof(arr) / sizeof(arr[0]));

    printf("\n== 六、if constexpr ==\n");
    printf("  %s\n", describe(7).c_str());
    printf("  %s\n", describe(1.5).c_str());
    printf("  %s\n", describe(std::string("str")).c_str());

    printf("\n结论:① 想做\"原样转发\"只有 T&& + std::forward 一条路\n"
           "      ② 想返回引用必须 decltype(auto) 或显式写 &\n"
           "      ③ 模板里判断类型用 if constexpr,不要用重载加 SFINAE 硬凑\n");
    return 0;
}