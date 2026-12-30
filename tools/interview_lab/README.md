# interview_lab — 面试 20 题里的「实测数字」

课件 `25-C++核心面试20题.pptx` 里引用的 sizeof、偏移、扩容次数、分配次数，
以及 `26-小林C++面试题速答.pptx` 里的基础 sizeof / 布局数字，都来自这里，可用下面的命令复现。

## 跑法

```bash
cd tools/interview_lab
g++ -std=c++17 -O0 -g probe.cpp -o probe && ./probe
g++ -std=c++17 -O2 -S vcall.cpp -o vcall.s     # 看虚函数调用的两条指令
g++ -std=c++17 -O0 rtti.cpp -o rtti && ./rtti  # typeid 的修饰名与还原
g++ -std=c++17 -O2 basics_probe.cpp -o basics && ./basics   # 26 讲：空类/对齐/lambda 大小
gcc -std=c11 basics_probe.c -o basics_c && ./basics_c        # 26 讲：C 里 sizeof(1==1)=4
```

输出已存 `out/OBSERVED.txt` 与 `out/BASICS_OBSERVED.txt`（26 讲）。

## 环境

- g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0，x86-64，libstdc++
- 所有尺寸都是 64 位下的结果；换编译器/平台，布局可能不同，但**方法**不变

## 实测到的关键数字

| 项 | 结果 |
|---|---|
| `sizeof(Empty)` | 1 |
| `sizeof(Poly)`（一个虚函数） | 8（vptr） |
| `sizeof(PolyInt)` | 16（vptr 8 + int 4 + pad 4） |
| `sizeof(char,double,int)` | 24（重排后 16） |
| `sizeof(C : A, B)` | 32；`B*` 比 `C*` 偏移 16；两张虚表 |
| `new int[10]` / `new X[10]` | 40 字节 / 48 字节（8 字节 cookie） |
| `vector` 扩容 | 1 2 4 8 … 1024（libstdc++ 2 倍） |
| 64 元素扩容：noexcept 移动 / 无 noexcept | 63 moves / 63 copies |
| `return t` / `return std::move(t)` | 0 移动 / 1 移动 |
| `shared_ptr(new)` / `make_shared` | 2 次分配 / 1 次分配 |
| `sizeof(unique_ptr)` / `sizeof(shared_ptr)` | 8 / 16 |
| 循环引用 | 强计数各 2，离开作用域都不析构 |

## 注意

- `malloc_usable_size` 不能对 `new[]` 返回的指针调用（它在 cookie 之后，是块内偏移），
  所以第 4 节改成统计 `operator new` 收到的字节数。
- 多继承里 `c` 落在 `B` 的尾部 padding（offset 28），所以 `sizeof(C)=32` 而不是 40；
  这是 Itanium ABI 允许的「尾部填充复用」，不是写错了。
