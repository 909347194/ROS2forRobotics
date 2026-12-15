#include <string>
struct Base {
  void g(int) {}
  void g(double) {}
};
struct Derived : Base {
  void g(const std::string&) {}   // 派生类只声明这一个重载
};
int main() {
  Derived d;
  d.g(1);          // 错误：Base::g(int) 被 Derived::g 隐藏了
  return 0;
}
