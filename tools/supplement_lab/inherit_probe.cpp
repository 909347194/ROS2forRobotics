// 验证继承中「同名成员」的三种命运：隐藏 / 重写 / 重载
// 编译器：g++ 13.3 -std=c++17
#include <iostream>
#include <string>

struct Base {
  virtual ~Base() = default;
  virtual void speak() const { std::cout << "Base::speak\n"; }
  void g(int) { std::cout << "Base::g(int)\n"; }
  void g(double) { std::cout << "Base::g(double)\n"; }
  static int counter;
};
int Base::counter = 0;

struct Derived : Base {
  // 1) 同名非虚函数 -> 隐藏：Base::g(int) 与 Base::g(double) 都被挡住
  void g(double) { std::cout << "Derived::g(double)\n"; }
  // 2) 同名虚函数 -> 重写：走动态绑定
  void speak() const override { std::cout << "Derived::speak\n"; }
  // 3) 同名静态成员 -> 隐藏基类静态成员
  static int counter;
};
int Derived::counter = 100;

struct Fixed : Base {
  // using 让基类重载重新可见
  using Base::g;
  void g(double) { std::cout << "Fixed::g(double)\n"; }
};

int main() {
  std::cout << "== 1) 隐藏：派生类同名函数挡住基类全部重载 ==\n";
  Base* pb = new Derived();
  pb->g(1);        // 走 Base::g(int)——因为 pb 是 Base*，名字查找在 Base 里完成
  Derived d;
  d.g(1);          // 编译错误：Derived 里没有 g(int)，g(int) 被 g(double) 隐藏了
  (void)pb;

  std::cout << "\n== 2) 重写：虚函数走动态绑定 ==\n";
  Base* p2 = new Derived();
  p2->speak();     // Derived::speak

  std::cout << "\n== 3) using Base::g 解除隐藏 ==\n";
  Fixed f;
  f.g(1);          // Base::g(int)——using 让它重新可见
  f.g(1.5);        // Fixed::g(double)

  std::cout << "\n== 4) 同名静态成员是隐藏，不是继承 ==\n";
  std::cout << "  Base::counter    = " << Base::counter << "\n";
  std::cout << "  Derived::counter = " << Derived::counter << "\n";
  std::cout << "  Derived::counter += Base::counter;  // 两个独立计数器\n";
  Derived::counter += Base::counter;
  std::cout << "  Derived::counter = " << Derived::counter << "\n";
  std::cout << "  Base::counter    = " << Base::counter << "（没被改）\n";

  std::cout << "\n== 5) 默认参数静态绑定、函数体动态绑定 ==\n";
  Base* p3 = new Derived();
  p3->speak();
  return 0;
}
