# cpp_lab —— 附录 A「十三个坑」的可复现实验

13 个独立小程序，每个只讲一件事，全部自带打印。跑一遍就能看到附录 A 每一页右侧的"实测输出"。

```bash
./run_all.sh          # 约 4 分钟，结果写进 OBSERVED.txt
```

环境：`g++ (Ubuntu 11.4.0) -std=c++20`，x86_64，2 vCPU（cgroup 限 2 核）。
编译器版本不同时，几处**故意 UB** 的输出会变（见下面"不要当契约"）。

## 清单

| 文件 | 讲什么 | 附录 A 页 | 关键结论（本机实测） |
|---|---|---|---|
| `01_move_semantics.cpp` | `std::move` 只是 cast | 05–06 | const 对象 + move → `[cpy ctor]`；`return std::move(a)` 反而多一次移动 |
| `02_forwarding.cpp` | 万能引用、引用折叠、`std::forward` | 07–08 | 少一次 forward，两层包装全退化成拷贝 |
| `03_slicing_virtual.cpp` | 切片、非虚析构、构造期虚调用 | 03 | `delete 基类指针` 跳过 `~Derived`；构造期 `who()` 打 Base |
| `04_raii_order.cpp` | 初始化顺序、析构逆序、构造抛异常 | 04 | 声明序 a→b→c，析构 c→b→a；`~Thrower()` 不执行 |
| `05_dangling.cpp` | 悬垂四来源（逐例跑） | 05 | ②heap-use-after-free ③stack-use-after-return ④heap-use-after-free ①SEGV |
| `06_ub_demo.cpp` | UB 与优化档 | 06 | `1u<<32`：-O0 得 `0x1`、-O2 得 `0x0`；未初始化和：880837068 vs 0 |
| `07_strict_alias.cpp` | 严格别名 | 07 | **本机 -O2 与 -fno-strict-aliasing 输出相同** —— x86 测不出 |
| `08_smart_ptr_trap.cpp` | 循环引用、`shared_from_this`、双控制块 | 08 | 环 → 一个析构都不打印；`weak_ptr` 后正常 |
| `09_atomic_order.cpp` | 内存序（store-buffer 测试） | 09 | **relaxed 20 万轮 0 次坏** —— x86 不乱序 store，测不出 |
| `10_exception_safety.cpp` | noexcept 与强保证 | 10 | 移动构造没 noexcept：copy=63 move=0 |
| `11_template_deduction.cpp` | 推导、`decltype(auto)`、`if constexpr` | 11 | `by_value(arr)` → `T=Pi`；`typeid` 会把引用剥掉 |
| `12_number_trap.cpp` | 无符号回绕、`size_t` 相减、浮点 | 12 | `1u+(-2)`=4294967295；`0.1+0.2 != 0.3` |
| `13_race_tsan.cpp` | 数据竞争三版对照 | 13 | plain 丢 0（循环被折成 `addl $0xf4240`）、volatile 丢 69 万、atomic 丢 0 |

## 不要当契约的输出

以下几处是**未定义行为**，换机器/换编译器就会变，附录 A 里也只当"现象"讲，不当"结果"承诺：

- `06_ub_demo.cpp` 的 ③ 移位与 ④ 未初始化求和（`-O0` 的 880837068 只是这台机器栈上的残留）
- `06_ub_demo.cpp` 的 ⑤：本程序加了 5 亿步的观察上限才没挂死；真实代码里它会挂住
- `07_strict_alias.cpp`：x86 上不现形，别据此认为"这样写没事"
- `09_atomic_order.cpp`：x86 上 relaxed 也不重排，别据此认为"relaxed 够用"
- `13_race_tsan.cpp` 的 plain 版"丢失 0"：这是编译器把循环折成一条指令的结果，不是没有竞争

## 单独跑某一个

```bash
g++ -std=c++20 -O2 01_move_semantics.cpp -o /tmp/m && /tmp/m

# 悬垂逐例（每例单独一个进程）
g++ -std=c++20 -O1 -g -fsanitize=address 05_dangling.cpp -o /tmp/d
ASAN_OPTIONS=detect_stack_use_after_return=1 /tmp/d 2

# 数据竞争（两种编译）
g++ -std=c++20 -O2 -pthread 13_race_tsan.cpp -o /tmp/r && /tmp/r volatile
g++ -std=c++20 -O1 -g -fsanitize=thread -pthread 13_race_tsan.cpp -o /tmp/rt && /tmp/rt plain
```

## 配套：课件代码审查

`../audit_code.py` 把 `docs/LearningCPP/*.pptx` 里所有等宽字体文本块抽出来，补上通用头文件真编译，分档：

```
python3 audit_code.py            # 全部 24 讲
python3 audit_code.py 04 08 14   # 只查这几讲
python3 audit_code.py 04 --show  # 连通过的一起打印
```

分档含义见脚本头注释：`OK / OK(f) / ROS / NUZ / CTX / SYN / SEM`。
只有 `SYN` 与 `SEM` 是需要改的。审查那一轮全 24 讲共 30 处落在 `SYN`，
逐条重读后只有 1 处是真错（14 讲 p11 的 `npos`，已修）；其余是片段与非源码。
分档用的是「最宽容那一档」的报错定性 —— 包一层函数体还报语法错，才算语法错。