// 验证模板的局限性 + concepts 如何补救
#include <iostream>
#include <type_traits>
#include <vector>

// 1) 类型必须一致：两个形参是不同 T，推导失败
template <typename T>
T max_of(T a, T b) { return a > b ? a : b; }

// 2) 模板里不能定"具体类型"，只能定"满足什么要求"
template <typename T>
struct Box { T v; };

// 3) 用 concept 表达要求
template <typename T>
concept Arithmetic = std::is_arithmetic_v<T>;

template <Arithmetic T>
T add(T a, T b) { return a + b; }

int main() {
  std::cout << "== 1) 同类型才推得出来 ==\n";
  std::cout << "  max_of(3, 5)        = " << max_of(3, 5) << "\n";
  std::cout << "  max_of(3, 5.0)      -> 编译失败：T 推成 int 和 double 两套，冲突\n";

  std::cout << "\n== 2) 模板参数不能是「运行期才确定的值」 ==\n";
  int n = 4;
  // Box<n> v;  <- 非法：非类型模板参数必须是编译期常量
  std::cout << "  非类型模板参数要求编译期常量，n=" << n << " 是运行期值 -> 不合法\n";

  std::cout << "\n== 3) concept 把要求写成可读的约束 ==\n";
  std::cout << "  add(2, 3)     = " << add(2, 3) << "\n";
  std::cout << "  add(2.5, 3.5) = " << add(2.5, 3.5) << "\n";
  // add(std::string("a"), "b");  <- 不满足 Arithmetic，报错可读
  std::cout << "  add(string, string) -> 报错信息直接点名 Arithmetic 要求\n";

  std::cout << "\n== 4) 模板不产生运行期开销 ==\n";
  std::cout << "  max_of(3,5) 展开后就是普通函数，实例化后没有间接调用\n";
  return 0;
}
