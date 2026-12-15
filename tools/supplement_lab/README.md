# supplement_lab — 附录 C 补漏点的实测依据

《附录 C · 与 AnkerLeng 讲义对照分析》列出 6 项需要补进课件的知识点，
本目录提供这些页面上每个数字与结论的复现方式。

编译器：g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0，x86-64，libstdc++

## 跑法

```bash
cd tools/supplement_lab

# STL：算法返回值陷阱 / 二分 / 集合算法 / 内建函数对象
g++ -std=c++17 -O0 -g stl_probe.cpp -o stl_probe && ./stl_probe

# 继承：同名成员的隐藏 / 重写 / using 解法 / 同名静态成员
g++ -std=c++17 -O0 -g inherit_probe.cpp -o inherit_probe && ./inherit_probe

# 继承：默认参数静态绑定、函数体动态绑定
g++ -std=c++17 -O0 -g default_arg.cpp -o default_arg && ./default_arg

# string：九组接口的返回类型与边界
g++ -std=c++17 -O0 -g string_probe.cpp -o string_probe && ./string_probe

# 模板：三个局限 + concepts 的补救（C++20）
g++ -std=c++20 -O0 -g template_probe.cpp -o template_probe && ./template_probe
```

实测输出已存 `out/`：`OBSERVED.txt`（STL）、`INHERIT.txt`（继承）、
`DEFAULT_ARG.txt`（默认参数）、`STRING.txt`（string）、`TEMPLATE.txt`（模板）。

## 三份编译错误原文（也是课件素材）

```bash
g++ -std=c++17 -c hide_err.cpp -o /dev/null    # 隐藏导致的报错
g++ -std=c++17 -c deduce_err.cpp -o /dev/null  # 模板推导失败
```

- `out/HIDE_ERR.txt`：`d.g(1)` 报 `cannot convert 'int' to 'const std::string&'`，
  只提派生类的 `g`，**一个字都不提被隐藏的 `Base::g(int)`**——这正是「隐藏」最像 bug 的地方。
- `out/DEDUCE_ERR.txt`：`no matching function for call to 'max_of(int, double)'`，
  后面跟 `deduction/substitution failed`——说的是「推导失败」，不是「参数不匹配」。

## 实测到的关键结论

| 项 | 结果 |
|---|---|
| `remove_if` | size 仍是 6，新 end 在位置 3；不 `erase` 就没删 |
| `replace` | 返回 `void`，接它的写法直接编译不过 |
| `binary_search` | 未排序数组上是未定义行为，本机返回 false |
| `lower_bound` | 查 1.0 → 位置 3、`*it = 1.5` |
| 集合三件套 | 交集 {3,5}、并集 {1,2,3,5,7,8,9}、差集 {1,7,9} |
| `greater<int>()` | 降序得 5 4 3 1 1 |
| `plus<int>()` | 得 11 22 33 |
| `not1` | C++17 已弃用，改用 `not_fn`；本机实测 `not_fn(is_positive)(-5) = true` |
| 隐藏 | `d.g(1)` 编译错误；`using Base::g;` 后 `f.g(1) → Base::g(int)` |
| 同名静态成员 | `Base::counter = 0`、`Derived::counter = 100`，互不影响 |
| 默认参数 | `p->run()` → `Derived::run n=10`（参数取 Base，函数体取 Derived） |
| `string::npos` | 真实值 18446744073709551615，不能跟 -1 比 |
| `substr(99)` | 抛 `std::out_of_range`，不静默截断 |
| `compare` | `"base_link".compare("odom") = -13`（三态，不是 bool） |
| `string_view` | 指向已析构临时串时 size 仍是 9，但内存已释放 |

## 注意

- 本目录只放源码与文本输出，编译产物（可执行文件、`.o`）不入库。
- 换编译器或平台，`npos` 以外的数值可能不同；**方法**（比较返回类型、看报错原文）不变。
