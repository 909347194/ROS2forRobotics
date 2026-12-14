// 用来看「一次虚函数调用」在汇编里长什么样：
//   g++ -std=c++17 -O2 -S vcall.cpp -o vcall.s
struct Base {
  virtual ~Base() = default;
  virtual int f(int x) const { return x + 1; }
};
struct Derived : Base {
  int f(int x) const override { return x * 2; }
};

__attribute__((noinline)) int call_f(const Base* p, int x) { return p->f(x); }

int main() {
  Derived d;
  return call_f(&d, 3);
}
