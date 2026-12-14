#include <cxxabi.h>
#include <cstdio>
#include <cstdlib>
#include <typeinfo>

struct Base { virtual ~Base() = default; virtual int f() const { return 1; } };
struct Derived : Base { int f() const override { return 2; } };

static void dump(const Base& b) {
  const std::type_info& ti = typeid(b);
  int status = 0;
  char* name = abi::__cxa_demangle(ti.name(), nullptr, nullptr, &status);
  std::printf("  typeid(b).name() = %-8s -> %s\n", ti.name(), status == 0 ? name : "?");
  std::free(name);
}

int main() {
  Base b; Derived d;
  dump(b); dump(d);
  std::printf("  sizeof(Base)=%zu sizeof(Derived)=%zu\n", sizeof(Base), sizeof(Derived));
  return 0;
}
