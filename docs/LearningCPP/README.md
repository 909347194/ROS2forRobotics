# LearningCPP — C++ 课程规划

面向 **ROS2 机器人开发**的 C++ 系统课。零基础起步，终点是能独立写一个
可编译、可测试、能在实机上跑的 rclcpp 功能包。

> 本文件是**规划与制作规范**，不是课件本身。课件按 `讲次-主题.pptx` 落在本目录下。

**技术基线（已确认）**：C++17 · Ubuntu 22.04 · g++ · CMake · VSCode · ROS2 Humble

---

## 一、这门课要解决什么问题

学 ROS2 的人最终都会撞上同一堵墙：Python 能跑通 demo，但一进 Nav2、ros2_control、
点云处理、实时控制回路，官方实现和第三方包全是 C++，读不懂、改不动、写不出。

所以这门课不按「语言教材」的顺序讲，而按**读懂 ROS2 源码所需的最小知识集**倒推：

| 倒推出来的需求 | 对应模块 |
|---|---|
| 看懂 `rclcpp::Node` 的继承与虚函数 | 模块 B 继承与多态 |
| 看懂 `std::shared_ptr<Msg>` 为什么到处传 | 模块 B 智能指针与移动语义 |
| 看懂代价地图的栅格与 A* 的 open list | 模块 C 数据结构 |
| 看懂回调组、执行器、线程模型 | 模块 D 并发 |
| 看懂 `ament_cmake` 与 `find_package` | 模块 D 工程化 |
| 看懂插件 `pluginlib` 的注册宏 | 模块 E ROS2 集成 |
| 看懂 `Eigen::Isometry3d` 与 tf2 的转换 | 模块 F 机器人数学 |

**目标不是「学完 C++」，而是「能读能改能写 ROS2 的 C++ 代码」。**

---

## 二、课程结构总览

```
00 导读：这条路怎么走
│
├── 模块 A  入门        01–05   把 Python 的直觉翻译成 C++ 的语法（05 收尾带 CMake 最小子集）
├── 模块 B  核心        06–11   类、资源、多态、模板、STL —— C++ 真正的门槛
├── 模块 C  数据结构     12–13   手写环形缓冲、堆、哈希、图搜索
├── 模块 D  现代与工程   14–17   现代特性、调试、并发、CMake 依赖与导出
├── 模块 E  ROS2 实战   18–21   rclcpp、动作、执行器、tf2 与插件
└── 模块 F  进阶        22–23   Eigen 数学、性能与部署
```

共 **24 讲**，每讲 14–30 页，按每讲 50 分钟设计。

### CMake 为什么分两段讲

CMake 如果只在第 17 讲出现，会有两个问题：前面 12 讲的多文件练习只能靠
`g++ a.cpp b.cpp` 硬拼，学员不知道工程该怎么组织；等到第 17 讲再从头讲
`add_executable`，又和 C++ 主线断开了——那时候大家已经会写类了，还在学
「怎么把一个 cpp 编成可执行」，落差太大。

所以拆成两段：

| 阶段 | 位置 | 讲什么 | 目的 |
|---|---|---|---|
| **第一段** | **A05**（数组/vector 之后） | `add_executable`、`add_library`、`target_include_directories`、`target_link_libraries` 四个命令，外加 out-of-source 构建 | 从第 05 讲之后，**所有多文件练习都在 CMake 下完成**，学员一开始就形成「工程」的概念 |
| **第二段** | **D17** | 依赖管理、`install`/`export`、自定义 `find_package` 包配置、与 `colcon`/`ament_cmake` 对接 | 不再讲基础，直接进「库怎么发布给别人用、ROS2 怎么找你的包」 |

两段之间隔了 11 讲，但每讲都在用 CMake——第一段是**反复使用的工具**，
第二段才解释这个工具背后的机制。这样第 18 讲读 `ament_cmake` 的
CMakeLists 时，看到的是「熟悉的东西多了一层包装」，而不是一坨陌生语法。

---

## 三、逐讲规划

### 00 导读：这条路怎么走

| 项 | 内容 |
|---|---|
| 核心内容 | C++ 与 Python 的定位差异（编译型/静态类型/手动内存）；这门课的六段路；每段学完能做什么；工具链全景（VSCode → g++ → CMake → 可执行）；学习建议（一定要敲，不要只看） |
| 关键页 | 「同一段差速解算，Python 8 行 vs C++ 30 行」对照页 |
| 页数 | 14 |
| 产出 | 心里有一张地图，知道 23 讲各自解决什么 |

---

### 模块 A · 入门（01–05）

把「会写 Python」的人拉到 C++ 的语法地面上。这一段**不碰类、不碰模板**，
只求能读懂一段 50 行的 C++ 并改对；收尾时能用一份 `CMakeLists.txt`
把多个文件编成一个工程——**这是后面 18 讲所有练习的地基**。

#### A01 环境与第一个程序（Ubuntu + VSCode）

| 项 | 内容 |
|---|---|
| 核心内容 | 为什么机器人领域用 C++；源码→预处理→编译→汇编→链接四步；`g++` 常用参数（`-std=c++17 -Wall -Wextra -O2 -g`）；**多文件怎么用 g++ 直接编译**（`g++ main.cpp pose.cpp -o app`，`-c` 生成 `.o` 再链接）；**VSCode 基础配置**（`c_cpp_properties.json` 的 `includePath`、`launch.json` 直接调试 g++ 产物）；第一次断点、看变量、看调用栈 |
| 代码演示 | `hello.cpp` 命令行编译 → 拆成两个 cpp 用 `-c` 分别编再链接，看 `.o` 文件 → 在 VSCode 里 F5 单步 |
| 重点 | **教怎么读编译错误**：从下往上读、看第一个 error、`note:` 才是真因 |
| 页数 | 20 |
| 坑 | 把「链接错误」当「编译错误」查半天；VSCode 报红但能编译（`includePath` 没配）；改了头文件却没重编 `.o` |
| 说明 | **本讲不引入 CMake**。先用最原始的方式把「编译—链接」这件事看透，CMake 留到 A05——那时学员手上已经有多个文件，才体会得到它解决什么问题 |

#### A02 类型、变量与表达式

| 项 | 内容 |
|---|---|
| 核心内容 | 内置类型与字节数（`int` 一定 4 字节吗）；`auto` 与类型推导；`const` 三种位置；字面量与后缀（`1.0f`、`10u`）；整数溢出与无符号回绕；浮点精度与比较（`epsilon`）；四种 `cast` 中先只讲 `static_cast`；作用域与生命周期 |
| 代码演示 | 里程计累加 100 万次 `float` vs `double` 的漂移对比，打印误差 |
| 重点 | 「单位靠命名，不靠类型」——`double x_m`、`double v_mps` |
| 页数 | 22 |
| 坑 | `int / int` 得整数；`0.1 + 0.2 != 0.3` |

#### A03 流程控制与函数

| 项 | 内容 |
|---|---|
| 核心内容 | `if/switch`（含 `switch` 漏 `break`）；三种循环与 `range-for` 预告；函数声明与定义分离；**值传递 / 引用传递 / const 引用**三者的开销差异；默认参数；函数重载；`inline` 与头文件；头文件保护与 `#pragma once` |
| 代码演示 | 把「已知左右轮速求 v、ω」写成函数，分别用三种传参方式，打印耗时 |
| 重点 | **`const T&` 是默认选择**，这一条能省掉后面一半的性能问题 |
| 页数 | 22 |
| 坑 | 头文件里定义非 inline 函数 → 重复定义链接错误 |
| 说明 | 本讲开始出现**多文件**（`.h` 放声明、`.cpp` 放定义），但仍用 `g++ main.cpp pose.cpp -o app` 直接编。让学员先看见「多个 cpp 一起编」这件事，A05 再交给 CMake 管 |

#### A04 指针、引用与内存

| 项 | 内容 |
|---|---|
| 核心内容 | 栈与堆的区别（谁分配、谁释放、多快）；取地址与解引用；引用是指针的语法糖但有区别（不能为空、不能改绑）；`nullptr`；`new/delete` 以及**为什么现代 C++ 不直接用它**；数组退化；`const` 指针的两种读法；三类必崩现场：野指针、悬垂指针、越界 |
| 代码演示 | 故意写一个 use-after-free，用 gdb 看崩溃现场，再用 ASan 一秒定位 |
| 重点 | 画一张「栈上变量、堆上对象、指针指向」的内存图 |
| 页数 | 24 |
| 坑 | 返回局部变量的地址；`delete` 后继续用 |

#### A05 数组、字符串、vector 与 CMake 最小工程

一讲两段：**PART 01 容器**（数据怎么装）+ **PART 02 CMake**（工程怎么组织）。
这两件事放在一起是因为——容器一上量，代码自然就跨文件了，正好需要 CMake。

**PART 01 · 数组、字符串与 vector**

| 项 | 内容 |
|---|---|
| 核心内容 | C 数组与 `std::array`；`std::string` 与 `c_str()` 的边界；`std::vector` 的 size/capacity 与扩容代价；`reserve` 的意义；迭代器初识与 `begin/end`；`range-for` 的正确用法与「循环里改容器」的陷阱；二维数据的两种存法（`vector<vector<T>>` vs 一维 + 索引） |
| 代码演示 | 读一帧 360 点激光，存进 vector，`reserve` 前后耗时对比，求最近障碍 |
| 重点 | 「机器人里的数据几乎都是数组」，这一讲是后面所有消息类型的地基 |
| 坑 | `vector` 扩容后旧指针/迭代器全部失效 |

**PART 02 · CMake 最小必要子集（只讲四个命令）**

| 项 | 内容 |
|---|---|
| 核心内容 | 为什么需要构建系统（一条 `g++` 命令编 10 个文件已经不可维护）；`CMakeLists.txt` 的三行骨架（`cmake_minimum_required` / `project` / `add_executable`）；**四个命令**：`add_executable`、`add_library`、`target_include_directories`、`target_link_libraries`；`PRIVATE` / `PUBLIC` 的区别（先只讲「头文件要不要给下游看」这一层意思）；out-of-source 构建（`build/` 目录，为什么不能就地编）；`cmake -S . -B build && cmake --build build` 两条命令；VSCode 接上 CMake Tools（配置预设、选 target、F5 调试） |
| 代码演示 | 把 PART 01 的激光代码拆成 `laser.h` + `laser.cpp` + `main.cpp`，先手写 CMakeLists 编通，再改成 `add_library(laser)` + `add_executable` 链接它 |
| 重点 | **「CMake 不是文件列表，是 target 之间的关系」**——这句话第 17 讲还要回来说一次 |
| 页数 | 30（容器 18 + CMake 12） |
| 坑 | `target_include_directories` 写了相对路径但没写 `PUBLIC`，下游找不到头文件；就地 `cmake .` 把源码目录搞得全是缓存文件 |
| 后续约定 | **从这一讲起，所有练习一律用 CMake 组织**，后面 18 讲不再出现裸 `g++ a.cpp b.cpp` 命令（除 A01/A03 的回顾） |

---

### 模块 B · 核心（06–11）

C++ 真正的门槛在这里。这一段学完，才能看懂 ROS2 的类层次。

#### B06 类与对象

| 项 | 内容 |
|---|---|
| 核心内容 | `struct` 与 `class` 的唯一区别；成员与三种访问控制；构造函数与**成员初始化列表**（为什么必须用它）；`this`；`static` 成员与静态函数；`const` 成员函数；友元；`explicit` 与隐式转换 |
| 代码演示 | 写一个 `Pose2D` 类（x, y, theta），带构造、`norm()`、`normalize()`、`operator<<` |
| 重点 | 「类是把数据和操作它的函数绑在一起」，不是「带函数的 struct」 |
| 页数 | 24 |
| 坑 | 成员初始化顺序按声明顺序，不按列表顺序 |

#### B07 构造、析构与 RAII

| 项 | 内容 |
|---|---|
| 核心内容 | 对象生命周期与析构顺序；**RAII 是本课最重要的一页**：资源获取即初始化，析构即释放；拷贝构造与拷贝赋值；三法则；`= default` / `= delete`；用 RAII 包文件、socket、互斥锁 |
| 代码演示 | 手写一个 `FileGuard`，异常抛出时也能正确关闭；对比裸 `fopen/fclose` 的泄漏 |
| 重点 | 「C++ 没有 GC，但有 RAII，绝大多数情况比 GC 更可靠」 |
| 页数 | 26 |
| 坑 | 析构里抛异常；拷贝一个持有裸指针的类导致二次释放 |

#### B08 拷贝、移动与智能指针

| 项 | 内容 |
|---|---|
| 核心内容 | 左值/右值/将亡值；`std::move` 只是类型转换；移动构造与移动赋值；五法则；返回值优化（RVO/NRVO）；`unique_ptr` / `shared_ptr` / `weak_ptr` 的所有权语义；`make_unique/make_shared`；循环引用与 `weak_ptr` 破环；`shared_ptr` 的引用计数开销 |
| 代码演示 | 一个 10 万元素的点云在函数间传递：拷贝 vs 移动 vs `shared_ptr`，三种耗时 |
| 重点 | 为什么 ROS2 里消息都用 `shared_ptr` 传——零拷贝 + 生命周期托管 |
| 页数 | 28 |
| 坑 | `std::move` 之后继续用源对象；`shared_ptr` 循环引用永不释放 |

#### B09 继承、多态与接口

| 项 | 内容 |
|---|---|
| 核心内容 | `public` 继承的语义（is-a）；虚函数与虚表；`override` / `final`；纯虚函数与抽象类；**虚析构函数**（不写就泄漏）；对象切片；`dynamic_cast` 与 RTTI 的代价；组合优于继承；策略模式与依赖注入 |
| 代码演示 | 定义 `Controller` 抽象接口，实现 `DiffDriveController` 与 `OmniController`，用基类指针数组统一调用 |
| 重点 | 这一讲直接对应 `rclcpp::Node` 的继承写法，和第 18 讲前后呼应 |
| 页数 | 26 |
| 坑 | 基类析构不写 `virtual`；构造/析构函数里调虚函数不生效 |

#### B10 模板与泛型

| 项 | 内容 |
|---|---|
| 核心内容 | 函数模板与类型推导；类模板；模板特化与偏特化；非类型模板参数；可变参数模板（读懂即可）；SFINAE 一句话带过；`constexpr` 与编译期计算；C++20 `concepts` 约束写法；模板为什么必须写在头文件 |
| 代码演示 | 写一个 `Pid<T>` 模板，用 `concept` 约束为浮点类型；编译期算一个查找表 |
| 重点 | 目标是**能读懂** ROS2 里的模板代码，不是能写出复杂的模板元编程 |
| 页数 | 24 |
| 坑 | 模板报错信息极长——教怎么找「实例化自」那一行 |

#### B11 STL 容器与算法

| 项 | 内容 |
|---|---|
| 核心内容 | 六大容器选择表（`vector`/`deque`/`list`/`map`/`unordered_map`/`set`）与复杂度；迭代器失效规则汇总；`<algorithm>` 高频 12 个（`sort`/`find`/`find_if`/`transform`/`accumulate`/`remove_if`/`min_element`/`any_of`/`count_if`/`lower_bound`/`for_each`/`copy_if`）；lambda 的捕获列表与生命周期陷阱；`std::function` 与回调；`std::optional` |
| 代码演示 | 用 `unordered_map` 存参数表；用 `sort` + lambda 按距离排障碍物；用 `std::function` 实现可替换的回调 |
| 重点 | 「先想清楚要什么操作，再选容器」，不是一律 `vector` |
| 页数 | 26 |
| 坑 | `map` 用 `[]` 访问会插入默认值；lambda 按引用捕获局部变量后异步使用 |

---

### 模块 C · 数据结构（12–13）

STL 已经给了容器，为什么还要单独讲两讲？

因为机器人代码里真正难写的是**有界、实时、不分配内存**的结构：激光的滑动窗口、
A* 的优先队列、点云的最近邻索引。这些用 STL 现成容器往往踩坑——`std::queue`
会无界增长，`std::map` 每次插入都分配。这两讲的目标是**能自己写出一个定长、
零分配的版本**，并且知道代价在哪。

#### C12 数据结构（一）线性结构

| 项 | 内容 |
|---|---|
| 核心内容 | 数组 vs 链表：连续内存的意义、缓存命中率、链表在实时系统里的分配风险；栈与队列的语义与 `std::stack`/`std::queue` 的真实底层（`deque`）；**环形缓冲 RingBuffer**：定长、无分配、读写指针推进，激光/IMU 滑动窗口的标准做法；双端队列与滑动平均滤波；复杂度直觉：O(1)/O(log n)/O(n)，以及「常数因子在 1 kHz 控制回路里比阶数更重要」 |
| 代码演示 | 手写一个 128 长度的定长 `RingBuffer<ImuSample>`，存最近 128 帧，实时算滑动均值与方差，与 `std::deque` 版本对比内存增长 |
| 重点 | 「实时系统里，**分配内存**本身就是不可接受的操作」——这一句贯穿后面所有讲 |
| 页数 | 26 |
| 坑 | 无界队列导致内存随时间线性暴涨；链表遍历时缓存全失效，比数组慢 5–10 倍 |

#### C13 数据结构（二）树、哈希与图

| 项 | 内容 |
|---|---|
| 核心内容 | 二叉树与二叉搜索树；**堆与 `priority_queue`**（A* 的 open list 就是它）；平衡树一句话：`std::map` 是红黑树，所以有序；哈希表：哈希函数、冲突处理、负载因子、`rehash` 导致的迭代器失效；图：邻接表 vs 邻接矩阵的取舍；BFS / DFS；**Dijkstra 与 A\***（栅格地图寻路的完整流程）；空间索引三件套：KD-tree（最近邻）、八叉树（点云降采样）、栅格地图（occupancy grid） |
| 代码演示 | 在 20×20 的栅格地图上跑 A*，用 `priority_queue` 当 open list，输出路径并统计扩展节点数；再换成 Dijkstra 对比 |
| 重点 | 这一讲直接对应 Nav2 的 `NavfnPlanner` / `SmacPlanner`，学完再看源码就不是黑盒 |
| 页数 | 28 |
| 坑 | 哈希表遍历顺序不确定，不能依赖；A* 的启发函数不可采纳（高估）导致路径非最优 |

---

### 模块 D · 现代 C++ 与工程（14–17）

从「会写」到「写得像个工程师」。

#### D14 现代 C++ 特性串讲

| 项 | 内容 |
|---|---|
| 核心内容 | C++11/14/17/20 各自带来了什么（时间轴）；`auto`、`range-for`、`nullptr`、`using` 别名；结构化绑定；`optional` / `variant` / `string_view`；`if constexpr`；`std::filesystem`；C++20 的 `concepts` 与三路比较 `<=>`（本课唯一深入讲的两个 20 特性）；`modules` 只做了解；Core Guidelines 十条铁律 |
| 代码演示 | 同一段「解析配置文件」的代码，C++03 写法 60 行 → C++17 写法 24 行 → 加 `concept` 约束的泛型版 18 行，逐条对照 |
| 重点 | 「新标准不是炫技，是把容易写错的地方从语言层面堵掉」 |
| 页数 | 26 |
| 坑 | `string_view` 不拥有内存，指向临时对象就悬垂 |

#### D15 异常、错误处理与调试

| 项 | 内容 |
|---|---|
| 核心内容 | 异常机制与栈展开；`noexcept` 与移动构造的关系；错误处理三选一（异常 / 错误码 / `optional`+`expected`）；断言 `assert` 与 `static_assert`；调试工具链：gdb（断点、`bt`、`watch`、core）、valgrind、ASan / UBSan / TSan；**VSCode 图形化调试**（条件断点、监视表达式、调用栈面板）；日志分级 |
| 代码演示 | 一个内存越界 bug：先看崩溃 → 看 core → 开 ASan 精确定位到行 |
| 重点 | 「调试不是猜，是让工具告诉你」 |
| 页数 | 24 |
| 坑 | 捕获异常按值捕获导致切片；析构函数抛异常 |

#### D16 并发与多线程

| 项 | 内容 |
|---|---|
| 核心内容 | `std::thread` 与 `jthread`；`mutex` / `lock_guard` / `unique_lock` / `scoped_lock`；条件变量与生产者-消费者；`atomic` 与内存序（只讲 `relaxed`/`seq_cst` 够用）；`future` / `promise` / `async`；线程池；数据竞争与死锁的四种典型形态 |
| 代码演示 | 三线程：传感器采集 → 队列 → 控制计算，用条件变量解耦；再用 TSan 抓一次竞争 |
| 重点 | 这一讲是第 20 讲「回调组与执行器」的直接前置 |
| 页数 | 28 |
| 坑 | 加锁顺序不一致导致死锁；以为 `atomic` 能保护复合操作 |

#### D17 CMake 进阶：依赖、导出与 ament 对接

> **本讲不讲 CMake 基础。** `add_executable` / `add_library` /
> `target_include_directories` / `target_link_libraries` 四个命令在 A05 已经讲过，
> 中间 11 讲的练习一直在用。这一讲只回答一个问题：
> **「我写的库，怎么让别人的工程 `find_package` 到，怎么让 ROS2 认得？」**

| 项 | 内容 |
|---|---|
| 核心内容 | **① 依赖怎么找进来**：`find_package` 的两种模式（Config 模式 vs Module 模式，`FindXXX.cmake` 是谁写的）；`pkg-config` 与 `CMAKE_PREFIX_PATH`；`FetchContent` 直接拉源码；vcpkg / conan 两种包管理器各管什么。**② 静态库与动态库**：`.a` 与 `.so` 的区别、`POSITION_INDEPENDENT_CODE`、符号可见性、链接顺序。**③ 把自己的库导出**：`install(TARGETS ... EXPORT ...)`、`install(EXPORT ...)`、`install(DIRECTORY include/ ...)`、生成 `xxxConfig.cmake` 与 `xxxConfigVersion.cmake`（`configure_package_config_file`）、namespace 命名，最后在**另一个工程里 `find_package(你的包)` 成功链接**。**④ 与 ROS2 对接**：`ament_cmake` 与纯 CMake 的关系（就是一层封装）；`ament_target_dependencies` 到底做了什么事；`rosidl_generate_interfaces` 生成的消息库怎么被 target 链接；`colcon build --cmake-args` 怎么传参；install 空间为什么长成 `install/lib` + `install/include` 那样。**⑤ 质量工具**：gtest 单元测试、clang-format / clang-tidy、GitHub Actions 跑 CI |
| 代码演示 | 把 A05 的激光库做成**可安装的包**：`install` → 在 `/tmp/consumer` 里写一个独立工程 `find_package(laser_lib REQUIRED)` 并链接成功；再把同一个库包进一个 `ament_cmake` 功能包，用 `colcon build` 编一遍，对比两份 CMakeLists 的差异 |
| 重点 | 「**`find_package` 找不到，99% 是对方没 `install(EXPORT)`，不是你的路径写错了**」——这一句能省掉学员无数小时 |
| 页数 | 28 |
| 坑 | 只 `install` 了库没 `install` 头文件；`Config.cmake` 里写死绝对路径，换机器就崩；`PRIVATE` 链接导致下游找不到符号；`colcon` 的 install 空间没 `source` 就 `find_package` 失败 |
| 衔接 | 第 18 讲 `ament_cmake` 的 CMakeLists 在这里第一次被逐行拆开，第 19–21 讲的包都按本讲的规范组织 |

---

### 模块 E · ROS2 实战（18–21）

#### E18 rclcpp 基础

| 项 | 内容 |
|---|---|
| 核心内容 | 功能包结构（`ament_cmake` 的 CMakeLists 逐行解释——D17 已经对比过纯 CMake 与 ament 的差异，这里看 ROS2 的具体版本）；`rclcpp::Node` 的继承写法；发布者/订阅者与回调；QoS 三策略（可靠性、历史、深度）；定时器；参数声明、读取与回调；日志宏；`launch` 启动与参数注入 |
| 代码演示 | C++ 版 talker/listener，参数化发布频率，launch 文件一次拉起两个节点 |
| 重点 | 「C++ 的 ROS2 代码 = 一个类 + 一堆 `create_xxx`」 |
| 页数 | 30 |
| 坑 | 回调里做重活阻塞执行器；QoS 不匹配导致收不到消息 |

#### E19 服务、动作与生命周期

| 项 | 内容 |
|---|---|
| 核心内容 | Service server/client 与同步异步调用；Action server/client（goal / feedback / result / cancel）；生命周期节点四状态（unconfigured → inactive → active → finalized）与回调；为什么导航、机械臂都用生命周期节点 |
| 代码演示 | 一个可被 `ros2 lifecycle` 命令手动切换状态的节点；一个带进度反馈的 Action 服务端 |
| 重点 | 动作 = 服务 + 反馈 + 可取消，长任务都用它 |
| 页数 | 28 |
| 坑 | 在服务回调里等另一个服务（死锁）；生命周期节点忘了 `on_activate` 里创建发布者 |

#### E20 执行器、回调组与实时性

| 项 | 内容 |
|---|---|
| 核心内容 | 单线程 vs 多线程执行器；`MutuallyExclusive` 与 `Reentrant` 回调组；回调队列与优先级；定时器抖动来源；实时控制回路的四条约束（不分配内存、不加锁、不打印、不阻塞）；`ros2_control` 的 `update()` 为什么必须确定性 |
| 代码演示 | 一个长回调阻塞控制回路的现场 → 拆回调组 → 恢复 100 Hz |
| 重点 | 「并发模型选错，算法再好也抖」 |
| 页数 | 26 |
| 坑 | 同一回调组内互相等待；多线程执行器下忘了线程安全 |

#### E21 tf2、插件与集成

| 项 | 内容 |
|---|---|
| 核心内容 | tf2 广播与监听、`lookupTransform` 的时机与超时；坐标链与 `frame_id` 规范；`message_filters` 时间同步；`pluginlib` 插件注册宏与 `plugin_description.xml`；写一个 Nav2 控制器插件；Component 容器化与进程内通信 |
| 代码演示 | 自定义控制器插件被 Nav2 加载并生效；用 component 把三个节点装进一个进程 |
| 重点 | 插件是 ROS2 生态的扩展方式，读懂宏就看懂了整个 Nav2 |
| 页数 | 28 |
| 坑 | tf 时间戳用 `now()` 而不是消息时间；插件类没导出导致加载失败 |

---

### 模块 F · 进阶（22–23）

#### F22 Eigen 与机器人数学

| 项 | 内容 |
|---|---|
| 核心内容 | `Matrix` / `Vector` 基础；固定尺寸 vs 动态尺寸；`Isometry3d`、`Quaterniond`、`AngleAxisd` 三者互转；旋转矩阵与四元数为什么不能混用；矩阵分解与最小二乘（`colPivHouseholderQr`）；别名问题与 `.eval()`；与 tf2 的转换 |
| 代码演示 | 用 Eigen 做一次位姿复合 + 求 2 自由度雅可比 + 最小二乘拟合直线 |
| 重点 | 第 08 讲那个 4×4 矩阵，这里终于能真的算起来 |
| 页数 | 26 |
| 坑 | `auto` 接 Eigen 表达式导致悬垂；四元数未归一化 |

#### F23 性能优化与部署

| 项 | 内容 |
|---|---|
| 核心内容 | 先测量再优化：`perf` / `gprof` / 计时宏；缓存友好（连续内存 vs 链表）；减少拷贝与临时对象；内存池与预分配；`-O2` vs `-O3` vs `-march=native`；SIMD 一句话；交叉编译到 ARM / Jetson；实时内核与 `cyclictest` |
| 代码演示 | 一段 8 ms 的点云处理优化到 1 ms：换容器 → 去拷贝 → 预分配，每步测一次 |
| 重点 | 「没有 profile 的优化都是猜」 |
| 页数 | 24 |
| 坑 | 在 `-O0` 下测性能；优化后精度崩了 |

---

## 四、与 LearningROS2 的对应关系

两套课件不是并列的，是**互相咬合**的：

| LearningCPP | 对应 LearningROS2 | 咬合点 |
|---|---|---|
| A05 CMake 最小工程 | 03 核心概念 | 工作空间里每个包就是一个 CMake 工程 |
| B06–B09 类与多态 | 03 核心概念 | 节点就是一个类 |
| B11 STL 与回调 | 04 话题通信 | 回调函数与消息容器 |
| C12 环形缓冲 | 04 话题通信 | 传感器数据的滑动窗口 |
| C13 图搜索 | 11 移动机器人实战 | Nav2 的代价地图与 A* |
| D16 并发 | 06 动作与 QoS / 10 编程进阶 | 执行器与回调组 |
| D17 CMake 导出与 ament | 03 工作空间 / 09 建模 | `ament_cmake` 就是 CMake + 一层约定 |
| E18–E21 | 04–07、11 实战 | rclcpp 全部 |
| F22 Eigen | 08 运动学 | 4×4 矩阵真正算起来 |

**建议学习顺序**：LearningROS2 的 01–03 讲 → 本课 01–11 讲 → LearningROS2 04–08 讲
→ 本课 12–17 讲 → 本课 18–21 讲 → LearningROS2 09–11 讲。

也就是说：**先用 Python 把 ROS2 的概念跑通，再用 C++ 把同样的东西重写一遍。**
两边都讲同一件事，只是语言不同，这是最省力的路径。

---

## 五、技术基线（已确认）

| 项 | 约定 | 说明 |
|---|---|---|
| 语言标准 | **C++17** | 全篇默认 `-std=c++17`；C++20 只讲 `concepts` 与 `<=>` 两个特性 |
| 编译器 | **g++ 11** | Ubuntu 22.04 自带，命令统一用 `g++` |
| 构建 | **CMake 3.22** + Make | 两段式：A05 讲最小子集，D17 讲依赖与导出；与 ROS2 Humble 的 `ament_cmake` 同源 |
| 平台 | **Ubuntu 22.04 LTS** | 不覆盖 Windows / Visual Studio；需要 Windows 时走 WSL2，只作一句提示 |
| 编辑器 | **VSCode** | C/C++ 扩展 + CMake Tools，不用 CLion |
| ROS2 | **Humble Hawksbill** | 与 LearningROS2 一致 |
| 调试 | gdb + ASan/UBSan/TSan + valgrind | 图形化入口统一走 VSCode |
| 测试 | GoogleTest | 第 17 讲引入 |
| 代码风格 | Google C++ Style 简化版 | `clang-format` 统一，两空格缩进 |

**统一编译参数**（全篇示例保持一致，避免学员照抄出错）：

```bash
g++ -std=c++17 -Wall -Wextra -O2 -g main.cpp -o main
```

---

## 六、制作规范

### 6.1 版式

沿用 LearningROS2 的**学术蓝单板**，保持一致：

| 元素 | 规格 |
|---|---|
| 底色 | `#FFFFFF`，章节页 `#0F2A52` |
| 主色 | `#1E4FA8`（结构线、编号、强调） |
| 辅助 | `#8FB3E8`（次要标注）、`#6E7A8A`（页脚） |
| 强调 | `#F2A33C`（关键结论、箭头） |
| 中文 | 微软雅黑（标题 Bold / 正文 Regular） |
| 等宽 | Consolas → 回退 DejaVu Sans Mono |

### 6.2 每讲固定骨架（14–30 页）

```
01 封面（讲次 + 标题 + 一句话定位）
02 目录（4–5 个部分）
03 上一讲回顾 / 本讲目标
04 PART 01 章节页
05–xx 正文（概念 → 代码 → 坑）
xx  PART 02 …
xx  常见错误清单（3–5 条）
xx  动手任务（1–2 个，不是考试题）
xx  下一讲预告
```

> 与 LearningROS2 的差异：那套是概念课，不出题；这套是**技能课**，
> 每讲末尾必须有 1–2 个「动手任务」，否则学完不会写。

### 6.3 代码页规范（关键）

代码页是这个系列的主体，比公式页更容易翻车，定死规则：

- **每页 ≤ 22 行**，每行 ≤ 88 列，超出就拆页
- 左侧**行号列**，宽 3 字符，浅灰
- **按 token 着色**：关键字 `#1E4FA8`、类型 `#0F766E`、字符串 `#B45309`、
  注释 `#8B97A8`、数字 `#7C3AED`、普通标识符 `#1A2230`
- 输出/运行结果用浅底框（`#F5F7FA`）单独呈现，不与源码混排
- 重点行用左侧 3px 竖条 + 浅黄底标注，不用高亮整段

> 技术上需要新写一个 `code2dsl.py`：把 C++ 源码切成 token，生成绝对定位的
> Text 序列。比公式排版简单，但必须做，因为纯文本代码页在 PPT 里没有语法层次，
> 学员根本分不清哪是关键字哪是变量。

### 6.4 需要新画的图

| 图 | 用在哪 | 说明 |
|---|---|---|
| 内存布局图 | 04、06、08 | 栈 / 堆 / 指针指向，三块区域 |
| 虚表与对象布局 | 09 | 基类指针 → 虚表 → 函数地址 |
| 所有权转移图 | 08 | 拷贝 / 移动 / `shared_ptr` 三条路径对比 |
| 环形缓冲示意图 | 12 | 读写指针、覆盖、容量 |
| 栅格与 A* 搜索过程 | 13 | 20×20 栅格，open/closed 集合着色 |
| 执行器与回调组 | 20 | 线程池 → 队列 → 回调组 |
| 编译链接四步 | 01 | 源文件 → .o → .so → 可执行 |
| CMake target 依赖图 | 05、17 | 库 target 与可执行 target 的箭头；17 再加一层「导出 → 被 find_package」 |
| `install` 空间布局 | 17 | `install/lib` / `include` / `share` 三块，与 ROS2 install 空间对照 |

这些图沿用 `tools/figlib.py` 的 line/rect/circle/arrow/arc 生成，保持原生形状。

### 6.5 交付节奏

| 批次 | 讲次 | 说明 |
|---|---|---|
| 第一批 | 00–05 | 入门。先验证代码页版式与 `code2dsl.py`；05 含 CMake 最小工程，要顺带定下「工程目录模板」，后面 18 讲都照它摆 |
| 第二批 | 06–11 | 核心，页数最多，需要内存图 / 虚表图 / 所有权图 |
| 第三批 | 12–13 | 数据结构，需要环形缓冲图与 A* 搜索过程图 |
| 第四批 | 14–17 | 工程，需要终端风格的构建输出与调试截图；17 要演示「导出 → 另一个工程 find_package」的完整两条命令 |
| 第五批 | 18–21 | ROS2，与 LearningROS2 交叉引用 |
| 第六批 | 22–23 | 进阶，性能对比图 |

**每完成一批先给一次反馈**，版式问题在第一批就修掉，后面不用返工。

---

## 七、目录约定

```
docs/LearningCPP/
├── README.md                       ← 本文件（规划与规范）
├── 00-导读-学习路径.pptx
├── 01-环境与第一个程序.pptx
├── 02-类型变量与表达式.pptx
├── 03-流程控制与函数.pptx
├── 04-指针引用与内存.pptx
├── 05-数组字符串vector与CMake.pptx
├── 06-类与对象.pptx
├── 07-构造析构与RAII.pptx
├── 08-拷贝移动与智能指针.pptx
├── 09-继承多态与接口.pptx
├── 10-模板与泛型.pptx
├── 11-STL容器与算法.pptx
├── 12-数据结构-线性结构.pptx
├── 13-数据结构-树哈希与图.pptx
├── 14-现代C++特性.pptx
├── 15-异常错误处理与调试.pptx
├── 16-并发与多线程.pptx
├── 17-CMake依赖导出与ament.pptx
├── 18-rclcpp基础.pptx
├── 19-服务动作与生命周期.pptx
├── 20-执行器回调组与实时性.pptx
├── 21-tf2插件与集成.pptx
├── 22-Eigen与机器人数学.pptx
└── 23-性能优化与部署.pptx
```

命名规则与 LearningROS2 一致：`讲次-主题.pptx`，不使用空格与下划线。

---

## 附录 A · VSCode 配置清单（A01 / A05 两段）

学员环境统一按这套配，后面所有讲的演示都基于它。**配置分两步接**，
与 CMake 的两段引入同步：

**第一步 · A01 讲配完（此时还没有 CMake）**

| 文件 / 插件 | 作用 |
|---|---|
| `C/C++`（ms-vscode.cpptools） | 语法高亮、跳转、`c_cpp_properties.json` 的 `includePath` |
| `CodeLLDB` 或 `cppdbg` | 调试后端，Ubuntu 上用 `cppdbg` 即可 |
| `.vscode/c_cpp_properties.json` | 头文件搜索路径、`cStandard`/`cppStandard` 设为 `c++17` |
| `.vscode/launch.json` | F5 调试，`program` 直接指向 `g++` 编出来的可执行文件 |
| `.vscode/settings.json` | `clang-format` 保存时自动格式化 |

**第二步 · A05 讲加装（引入 CMake 之后）**

| 文件 / 插件 | 作用 |
|---|---|
| `CMake Tools`（ms-vscode.cmake-tools） | 配置预设、选 target、一键构建 |
| `.vscode/tasks.json` | `Ctrl+Shift+B` 触发 CMake 构建 |
| `launch.json` 的 `program` | 改指 `build/` 下的可执行（路径随 target 变） |

> 这样安排的好处：A01 先把「编译产物在哪、调试器怎么挂上去」讲透，
> 学员知道 F5 背后到底发生了什么；A05 换 CMake 时，只是把 `program` 的
> 路径从 `./hello` 换成 `build/hello`，不是重新学一套东西。

**远程开发**：如果学员在 Windows 上，用 `Remote - SSH` 或 `WSL` 扩展连到 Ubuntu，
VSCode 里的体验完全一致——这也是本课不单独讲 Windows 的原因。
