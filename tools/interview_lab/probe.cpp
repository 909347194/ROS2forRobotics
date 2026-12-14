// 面试 20 题里那些「数字」的实测来源。
// 构建: g++ -std=c++17 -O0 -g probe.cpp -o probe
// 运行: ./probe
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <malloc.h>
#include <memory>
#include <new>
#include <queue>
#include <stdexcept>
#include <string>
#include <vector>

// ---------------------------------------------------------------- 全局分配计数
static long g_allocs = 0;
static long g_bytes = 0;
void* operator new(std::size_t n) {
  ++g_allocs;
  g_bytes += static_cast<long>(n);
  void* p = std::malloc(n ? n : 1);
  if (!p) throw std::bad_alloc();
  return p;
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

// ---------------------------------------------------------------- 对象模型
struct Empty {};
struct OneInt { int x; };
struct TwoInt { int x, y; };
struct Poly { virtual ~Poly() {} virtual int f() { return 0; } };
struct PolyInt { virtual ~PolyInt() {} virtual int f() { return 0; } int x; };
struct CharDoubleInt { char c; double d; int i; };

struct ScanFrame {           // P1 的结构体
  int seq = 0;
  double stamp = 0.0;
  std::vector<float> ranges;
};
struct FrameStats {          // P1 的结构体
  int seq = 0, total = 0, valid = 0, dropped_zero = 0, dropped_far = 0;
  float min_range = 0, min_angle_deg = 0, mean_range = 0;
};
struct Pose { double x = 0, y = 0, theta = 0; };

// 多继承：两个多态基类
struct A {
  int a = 1;
  virtual ~A() {}
  virtual int f() { return 1; }
};
struct B {
  int b = 2;
  virtual ~B() {}
  virtual int g() { return 2; }
};
struct C : A, B {
  int c = 3;
  int f() override { return 10; }
  int g() override { return 20; }
};

// 构造期虚调用
struct CtorBase {
  CtorBase() { std::printf("    Base 构造里 who() = %s\n", who()); }
  virtual ~CtorBase() {}
  virtual const char* who() const { return "Base"; }
};
struct CtorDerived : CtorBase {
  const char* who() const override { return "Derived"; }
};

// ---------------------------------------------------------------- 拷贝/移动计数
struct Tracked {
  int v = 0;
  Tracked() = default;
  explicit Tracked(int x) : v(x) {}
  Tracked(const Tracked& o) : v(o.v) { ++copies; }
  Tracked(Tracked&& o) noexcept : v(o.v) { ++moves; }
  Tracked& operator=(const Tracked&) = default;
  Tracked& operator=(Tracked&&) = default;
  static int copies, moves;
};
int Tracked::copies = 0;
int Tracked::moves = 0;

struct ThrowMove {
  ThrowMove() = default;
  ThrowMove(const ThrowMove&) { ++copies; }
  ThrowMove(ThrowMove&&) /* 没有 noexcept */ { ++moves; }
  static int copies, moves;
};
int ThrowMove::copies = 0;
int ThrowMove::moves = 0;

Tracked make_local() {
  Tracked t(7);
  return t;                 // NRVO
}
Tracked make_move() {
  Tracked t(7);
  return std::move(t);      // 阻止 NRVO，强制移动
}

// ---------------------------------------------------------------- 智能指针
struct Widget {
  int id;
  explicit Widget(int i) : id(i) {}
  ~Widget() { std::printf("    ~Widget(%d)\n", id); }
};
struct Node {
  std::shared_ptr<Node> next;
  ~Node() { std::printf("    ~Node\n"); }
};
struct Bad : std::enable_shared_from_this<Bad> {
  Bad() {
    try {
      auto self = shared_from_this();   // 构造期调用
    } catch (const std::bad_weak_ptr&) {
      std::printf("    构造期 shared_from_this() 抛 bad_weak_ptr\n");
    }
  }
};

int main() {
  std::printf("== 1) sizeof / alignof (x86-64, g++ 13.3, libstdc++)\n");
  std::printf("  Empty            sizeof=%zu alignof=%zu\n", sizeof(Empty), alignof(Empty));
  std::printf("  OneInt           sizeof=%zu alignof=%zu\n", sizeof(OneInt), alignof(OneInt));
  std::printf("  TwoInt           sizeof=%zu alignof=%zu\n", sizeof(TwoInt), alignof(TwoInt));
  std::printf("  Poly             sizeof=%zu alignof=%zu\n", sizeof(Poly), alignof(Poly));
  std::printf("  PolyInt          sizeof=%zu alignof=%zu\n", sizeof(PolyInt), alignof(PolyInt));
  std::printf("  CharDoubleInt    sizeof=%zu alignof=%zu  (char@0 double@8 int@16)\n",
              sizeof(CharDoubleInt), alignof(CharDoubleInt));
  std::printf("  ScanFrame        sizeof=%zu\n", sizeof(ScanFrame));
  std::printf("  FrameStats       sizeof=%zu\n", sizeof(FrameStats));
  std::printf("  Pose             sizeof=%zu\n", sizeof(Pose));
  std::printf("  unique_ptr<A>    sizeof=%zu\n", sizeof(std::unique_ptr<A>));
  std::printf("  shared_ptr<A>    sizeof=%zu\n", sizeof(std::shared_ptr<A>));
  std::printf("  string           sizeof=%zu (SSO: 短串不分配)\n", sizeof(std::string));
  {
    g_allocs = 0;
    std::string short_s = "lidar";
    const long a_short = g_allocs;
    g_allocs = 0;
    std::string long_s = "a-very-long-frame-id-that-exceeds-sso";
    const long a_long = g_allocs;
    std::printf("  string \"lidar\": 分配 %ld 次;  长串: 分配 %ld 次\n", a_short, a_long);
    (void)short_s; (void)long_s;
  }

  std::printf("\n== 2) 多继承：指针调整与两张虚表\n");
  C obj;
  C* pc = &obj;
  A* pa = &obj;
  B* pb = &obj;
  std::printf("  sizeof(C)=%zu  (char*)pb-(char*)pc = %td\n", sizeof(C),
              reinterpret_cast<char*>(pb) - reinterpret_cast<char*>(pc));
  std::printf("  offsets: a=%td c=%td b=%td  (c 填进了 B 的尾部 padding)\n",
              reinterpret_cast<char*>(&obj.a) - reinterpret_cast<char*>(&obj),
              reinterpret_cast<char*>(&obj.c) - reinterpret_cast<char*>(&obj),
              reinterpret_cast<char*>(&obj.b) - reinterpret_cast<char*>(&obj));
  std::printf("  (char*)pa-(char*)pc = %td\n",
              reinterpret_cast<char*>(pa) - reinterpret_cast<char*>(pc));
  std::printf("  vptr@A = %p   vptr@B = %p  (两张不同的表)\n",
              *reinterpret_cast<void**>(pa), *reinterpret_cast<void**>(pb));
  std::printf("  pa->f()=%d  pb->g()=%d  (通过哪个基类指针调用，就走哪张表)\n",
              pa->f(), pb->g());

  std::printf("\n== 3) 构造期调用虚函数\n");
  CtorDerived d;
  (void)d;

  std::printf("\n== 4) new[] 的数组 cookie\n");
  struct WithDtor { int x; ~WithDtor() {} };
  g_allocs = g_bytes = 0;
  int* pi = new int[10];
  std::printf("  new int[10]      sizeof=%zu  向分配器要了 %ld 字节\n", sizeof(int), g_bytes);
  delete[] pi;
  g_allocs = g_bytes = 0;
  WithDtor* pd = new WithDtor[10];
  std::printf("  new WithDtor[10] sizeof=%zu  向分配器要了 %ld 字节  (多 8 字节存元素个数)\n",
              sizeof(WithDtor), g_bytes);
  delete[] pd;

  std::printf("\n== 5) vector 扩容（libstdc++）\n");
  std::vector<int> v;
  std::printf("  capacity:");
  for (int i = 0; i < 1000; ++i) {
    const auto cap = v.capacity();
    v.push_back(i);
    if (v.capacity() != cap) std::printf(" %zu", v.capacity());
  }
  std::printf("\n");

  std::printf("\n== 6) 移动构造有没有 noexcept，vector 扩容器重不一样\n");
  {
    std::vector<Tracked> v1;
    v1.reserve(64);
    for (int i = 0; i < 64; ++i) v1.emplace_back(i);
    Tracked::copies = Tracked::moves = 0;
    std::vector<Tracked> v2;
    for (int i = 0; i < 64; ++i) v2.emplace_back(i);   // 无 reserve，触发扩容
    std::printf("  noexcept 移动: copies=%d moves=%d\n", Tracked::copies, Tracked::moves);

    ThrowMove::copies = ThrowMove::moves = 0;
    std::vector<ThrowMove> v3;
    for (int i = 0; i < 64; ++i) v3.emplace_back();    // 无 reserve
    std::printf("  无 noexcept 移动: copies=%d moves=%d  (为了强异常保证，扩容改拷贝)\n",
                ThrowMove::copies, ThrowMove::moves);
  }

  std::printf("\n== 7) 返回值：NRVO 与 return std::move\n");
  Tracked::copies = Tracked::moves = 0;
  { Tracked a = make_local(); (void)a; }
  std::printf("  return t;         copies=%d moves=%d\n", Tracked::copies, Tracked::moves);
  Tracked::copies = Tracked::moves = 0;
  { Tracked b = make_move(); (void)b; }
  std::printf("  return std::move  copies=%d moves=%d\n", Tracked::copies, Tracked::moves);

  std::printf("\n== 8) shared_ptr / weak_ptr / make_shared\n");
  {
    g_allocs = 0;
    std::shared_ptr<Widget> p1(new Widget(1));
    const long a1 = g_allocs;
    std::printf("  shared_ptr(new Widget): 分配 %ld 次\n", a1);
    p1.reset();
  }
  {
    g_allocs = 0;
    std::shared_ptr<Widget> p2 = std::make_shared<Widget>(2);
    const long a2 = g_allocs;
    std::printf("  make_shared<Widget>:    分配 %ld 次\n", a2);
    std::printf("  use_count=%ld\n", p2.use_count());
    std::weak_ptr<Widget> w = p2;
    std::printf("  weak_ptr 之后 use_count=%ld expired=%d\n", p2.use_count(), w.expired());
    p2.reset();
    std::printf("  强引用归零后: weak.expired=%d (对象已析构，控制块还在)\n", w.expired());
  }
  {
    auto a = std::make_shared<Node>();
    auto b = std::make_shared<Node>();
    a->next = b;
    b->next = a;             // 循环引用
    std::printf("  循环引用: a.use_count=%ld b.use_count=%ld (离开作用域都不析构)\n",
                a.use_count(), b.use_count());
  }
  Bad bad;
  (void)bad;

  std::printf("\n== 9) priority_queue 默认比较器\n");
  {
    std::priority_queue<int> q;   // 默认 less -> 大顶堆
    for (int x : {3, 1, 4, 1, 5}) q.push(x);
    std::printf("  priority_queue<int> 依次弹出:");
    while (!q.empty()) { std::printf(" %d", q.top()); q.pop(); }
    std::printf("  (默认大顶堆)\n");
  }
  return 0;
}
