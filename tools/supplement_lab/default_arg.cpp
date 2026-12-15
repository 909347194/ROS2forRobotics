// 默认参数是静态绑定，函数体是动态绑定
#include <iostream>
struct Base {
  virtual ~Base() = default;
  virtual void run(int n = 10) const { std::cout << "Base::run n=" << n << "\n"; }
};
struct Derived : Base {
  void run(int n = 20) const override { std::cout << "Derived::run n=" << n << "\n"; }
};
int main() {
  Derived d;
  Base* p = &d;
  p->run();      // n 取 Base 的 10，函数体走 Derived
  d.run();       // n 取 Derived 的 20
  return 0;
}
