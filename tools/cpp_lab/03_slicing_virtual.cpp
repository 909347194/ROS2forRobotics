// 03_slicing_virtual.cpp —— 切片、虚析构、构造/析构中的虚调用
// 编译: g++ -std=c++20 -O2 -Wall 03_slicing_virtual.cpp -o /tmp/s
//
// 四件事全部实测:
//   1. 切片:按值传基类 → 派生部分被"切掉",虚派发失效
//   2. 没有虚析构时 delete 基类指针 → 派生析构函数根本不跑(标准说是 UB)
//   3. 构造/析构期间调虚函数 → 只派发到当前构造层,不是最派生类
//   4. 有虚函数 + 有状态 → sizeof 里多出一个 vptr

#include <cstdio>
#include <memory>
#include <string>

struct Base {
    std::string tag = "Base";
    Base() { printf("  Base() 构造中,调虚函数 who(): "); who(); }   // 只派发到 Base
    virtual ~Base() { printf("  ~Base()\n"); }
    virtual void who() const { printf("  who(): Base\n"); }
    // 只在构造/析构期能看到的真相:此时动态类型就是 Base
};

struct Derived : Base {
    std::string extra{"derived-only-state"};   // 派生自己的状态
    Derived() { printf("  Derived()\n"); }
    ~Derived() override { printf("  ~Derived()\n"); }
    void who() const override { printf("  who(): Derived\n"); }
};

// 危险形态:基类没有虚析构
struct BadBase {
    BadBase() { printf("  BadBase()\n"); }
    ~BadBase() { printf("  ~BadBase()\n"); }          // 非虚
    int* buf = new int[4]{};
};
struct BadDerived : BadBase {
    BadDerived() { printf("  BadDerived()\n"); }
    ~BadDerived() { printf("  ~BadDerived()  <- 会被跳过(泄漏/UB)\n"); }
};

static void take_by_value(Base b) { b.who(); }        // 切片现场

int main() {
    printf("== 一、切片 ==\n");
    Derived d;
    printf("按值传参后:\n");
    take_by_value(d);                                  // 打 Base
    printf("传引用后:\n");
    const Base& r = d;
    r.who();                                           // 打 Derived
    printf("sizeof(Base)=%zu sizeof(Derived)=%zu(有虚函数 → 多一个 vptr)\n",
           sizeof(Base), sizeof(Derived));

    printf("\n== 二、delete 基类指针,而基类析构不是虚的 ==\n");
    {
        BadBase* p = new BadDerived;
        delete p;                                      // 少一次 ~BadDerived
    }

    printf("\n== 三、构造/析构期间调虚函数 ==\n");
    printf("构造 Derived 的 d 期间,Base() 里调 virtual who() 会是谁?看上面第一行输出\n");

    printf("\n== 四、正确写法 ==\n");
    {
        std::unique_ptr<Base> up = std::make_unique<Derived>();
        up->who();                                     // 虚析构 → 两段都跑
    }

    printf("\n结论:①多态基类必须有 virtual ~Base()\n"
           "      ②容器/函数参数按引用或指针,别按值\n"
           "      ③构造/析构里不要调虚函数做初始化,那时派生部分还不存在\n");
    return 0;
}