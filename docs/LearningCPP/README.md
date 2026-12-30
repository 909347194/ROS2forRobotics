# LearningCPP — C++ 课程规划

面向 **ROS2 机器人开发**的 C++ 系统课。零基础起步，终点是能独立写出可编译、可测试、可在实机运行的 rclcpp 功能包。按"读懂 ROS2 源码所需的最小知识集"组织，而非语言教材顺序。

> 本文件是**规划与制作规范**，课件按 `讲次-主题.pptx` 落在本目录。

**技术基线**：C++17（局部 C++20）· Ubuntu 24.04 · g++ 13 · CMake 3.28 · VSCode · ROS2 Jazzy

---

## 一、课程结构

```
00 导读：这条路怎么走
├── 模块 A  入门        01–05   语法基础；05 收尾带 CMake 最小子集
├── 模块 B  核心        06–11   类、资源、多态、模板、STL
├── 模块 C  数据结构     12–13   环形缓冲、堆、哈希、图搜索
├── 模块 D  现代与工程   14–17   现代特性、调试、并发、CMake 导出与 ament
├── 模块 E  ROS2 实战   18–21   rclcpp、服务动作、执行器、tf2 与插件
├── 模块 F  进阶        22–23   Eigen 数学、性能与部署
最后一讲               25     C++ 核心面试 20 题（5 组 × 4 题，逐题实测与追问）
面试加餐               26     小林 C++ 面试题 66 问速答（9 板块 × 6 问 + 1 页纠偏）
附录 A                   24     前 24 讲的代码审查 + 13 个坑实测
```

共 **24 讲**（00–23，629 页）+ **最后一讲**（25，40 页）+ **面试加餐**（26，15 页）+ **附录 A**（23 页）+ **4 个实战项目**（P1–P4，60 页），每讲按 50 分钟设计。累计 767 页，均为 `python-pptx` 逐文件实测。

> 页数为 `python-pptx` 逐文件实测，此前 README 写的 727 页是历次累加漂移，已按实测改正。

CMake 分两段：**A05** 讲四个常用命令，此后所有练习都用 CMake 组织；**D17** 讲依赖、导出与 `find_package`。

| 需求（读懂 ROS2 所需） | 对应模块 |
|---|---|
| `rclcpp::Node` 的继承与虚函数 | B 继承与多态 |
| `std::shared_ptr<Msg>` 的传递 | B 智能指针与移动语义 |
| 代价地图栅格、A* open list | C 数据结构 |
| 回调组、执行器、线程模型 | D 并发 |
| `ament_cmake` 与 `find_package` | D 工程化 |
| `pluginlib` 注册宏 | E ROS2 集成 |
| `Eigen::Isometry3d` 与 tf2 | F 机器人数学 |

---

## 二、逐讲规划

### 00 导读：这条路怎么走

| 项 | 内容 |
|---|---|
| 核心内容 | C++ 与 Python 的定位差异（编译型/静态类型/手动内存）；六段路线与各段产出；工具链全景（VSCode → g++ → CMake → 可执行）；学习建议（一定要敲） |
| 关键页 | 「同一段差速解算，Python 8 行 vs C++ 30 行」对照页 |
| 页数 | 14 |

### 模块 A · 入门（01–05）

不碰类、不碰模板，目标：读懂并改对一段 50 行 C++，能用 `CMakeLists.txt` 把多个文件编成工程。

#### A01 环境与第一个程序（Ubuntu + VSCode）

| 项 | 内容 |
|---|---|
| 核心内容 | 为什么机器人领域用 C++；源码→预处理→编译→汇编→链接四步；`g++` 常用参数（`-std=c++17 -Wall -Wextra -O2 -g`）；多文件直接编译（`g++ main.cpp pose.cpp -o app`、`-c` 生成 `.o` 再链接）；**VSCode 基础配置**（`c_cpp_properties.json` 的 `includePath`、`launch.json` 调试 g++ 产物）；第一次断点、看变量、看调用栈。**本讲不引入 CMake** |
| 代码演示 | `hello.cpp` 编译 → 拆两个 cpp 分别 `-c` 编译再链接 → VSCode 里 F5 单步 |
| 重点 | 教怎么读编译错误：从下往上读、看第一个 error、`note:` 才是真因 |
| 页数 | 20 |
| 坑 | 把链接错误当编译错误查；VSCode 报红但能编译（`includePath` 没配）；改头文件没重编 `.o` |

#### A02 类型、变量与表达式

| 项 | 内容 |
|---|---|
| 核心内容 | 内置类型与字节数；`auto` 与类型推导；`const` 三种位置；字面量与后缀（`1.0f`、`10u`）；整数溢出与无符号回绕；浮点精度与比较（`epsilon`）；先只讲 `static_cast`；作用域与生命周期 |
| 代码演示 | 里程计累加 100 万次 `float` vs `double` 的漂移对比，打印误差 |
| 重点 | 单位靠命名，不靠类型（`double x_m`、`double v_mps`） |
| 页数 | 22 |
| 坑 | `int / int` 得整数；`0.1 + 0.2 != 0.3` |

#### A03 流程控制与函数

| 项 | 内容 |
|---|---|
| 核心内容 | `if/switch`（含 `switch` 漏 `break`）；三种循环与 `range-for`；函数声明与定义分离；**值传递 / 引用传递 / const 引用**三者开销差异；默认参数；函数重载；`inline` 与头文件；`#pragma once`。**开始出现多文件**（`.h` 声明、`.cpp` 定义），仍用 g++ 直接编 |
| 代码演示 | 把「已知左右轮速求 v、ω」写成函数，三种传参方式打印耗时 |
| 重点 | `const T&` 是默认选择 |
| 页数 | 22 |
| 坑 | 头文件里定义非 inline 函数导致重复定义链接错误 |

#### A04 指针、引用与内存分区

| 项 | 内容 |
|---|---|
| 核心内容 | **内存四区**（代码/全局/栈/堆，各自分配者与生命周期）；栈与堆的区别；取地址与解引用；**引用本质**（编译期是指针常量，不能为空、不能改绑、占 8 字节）；`const` 引用与 `const` 指针四种组合读法；`nullptr`；`new/delete` 及现代 C++ 为何不直接用；数组退化；三类必崩现场：野指针、悬垂指针、越界 |
| 代码演示 | ① 打印四区变量地址看分段；② 故意 use-after-free，gdb 看现场，ASan 定位 |
| 重点 | 一张内存四区图贯穿全讲，后续 RAII、智能指针、生命周期都挂在这张图上 |
| 页数 | 26 |
| 坑 | 返回局部变量地址；`delete` 后继续用；误以为引用不占内存 |

#### A05 数组、字符串、vector 与 CMake 最小工程

一讲两段：**PART 01 容器**（数据怎么装）+ **PART 02 CMake**（工程怎么组织）。

**PART 01 · 数组、字符串与 vector**

| 项 | 内容 |
|---|---|
| 核心内容 | C 数组与 `std::array`；`std::string` 与 `c_str()`；`std::vector` 的 size/capacity 与扩容代价、`reserve`；迭代器与 `begin/end`；`range-for` 与「循环里改容器」陷阱；二维数据两种存法（`vector<vector<T>>` vs 一维 + 索引） |
| 代码演示 | 读一帧 360 点激光存进 vector，`reserve` 前后耗时对比，求最近障碍 |
| 重点 | 机器人里的数据几乎都是数组，这一讲是后面所有消息类型的地基 |
| 坑 | `vector` 扩容后旧指针/迭代器全部失效 |

**PART 02 · CMake 最小必要子集（只讲四个命令）**

| 项 | 内容 |
|---|---|
| 核心内容 | 为什么需要构建系统；三行骨架（`cmake_minimum_required` / `project` / `add_executable`）；**四个命令**：`add_executable`、`add_library`、`target_include_directories`、`target_link_libraries`；`PRIVATE` / `PUBLIC`；out-of-source 构建（`build/`）；`cmake -S . -B build && cmake --build build`；VSCode 接 CMake Tools |
| 代码演示 | 激光代码拆成 `laser.h` + `laser.cpp` + `main.cpp`，手写 CMakeLists 编通，再改成 `add_library` + `add_executable` 链接 |
| 重点 | CMake 不是文件列表，是 target 之间的关系 |
| 页数 | 37（容器 22 + CMake 15） |
| 实测证据 | 代码在 `tools/05_lab/` 真实编译运行（g++ 11.4 / cmake 3.22 / -O2）：array/string/vector/grid/laser 六个小程序输出；ASan 抓扩容后 heap-use-after-free；PUBLIC→PRIVATE 编译报错；reserve benchmark 200 万点 ×5 轮，本机 297.15 vs 212.39 ms（1.40x，倍数随机器变化） |
| 坑 | `target_include_directories` 没写 `PUBLIC` 导致下游找不到头文件；就地 `cmake .` 污染源码目录 |
| 后续约定 | 从本讲起所有练习一律用 CMake 组织，后面 18 讲不再出现裸 `g++ a.cpp b.cpp`（除 A01/A03 回顾） |

### 模块 B · 核心（06–11）

学完才能看懂 ROS2 的类层次。

#### B06 类与对象

| 项 | 内容 |
|---|---|
| 核心内容 | `struct` 与 `class` 的唯一区别；成员与三种访问控制；构造函数与**成员初始化列表**；**对象模型**（成员变量与成员函数分开存放、空对象占 1 字节、`this` 与链式调用）；`static` 成员与静态函数；`const` 成员函数；友元；`explicit` 与隐式转换；**运算符重载**：`+`、`<<`、`++`、`=`、`[]`、`()` 六种写法的语义与返回值约定 |
| 代码演示 | 写 `Pose2D` 类：`operator+` 位姿复合、`operator<<` 打印、`operator[]` 取分量、`operator()` 归一化，最后链式调用 |
| 重点 | 运算符重载是接口设计——Eigen 的 `a*b`、tf2 的 `t1*t2` 全靠它 |
| 页数 | 28 |
| 坑 | 成员按声明顺序初始化；`operator=` 没处理自赋值；`operator+` 返回引用导致悬垂 |

#### B07 构造、析构与 RAII

| 项 | 内容 |
|---|---|
| 核心内容 | 对象生命周期与析构顺序；**RAII 是本课最重要的一页**：资源获取即初始化，析构即释放；拷贝构造与拷贝赋值；三法则；`= default` / `= delete`；用 RAII 包文件、socket、互斥锁；**文件读写**：`ifstream`/`ofstream`/`fstream` 三种模式、文本 vs 二进制、`<<`/`>>` 与 `read`/`write` 的选择、流状态位与失败检测 |
| 代码演示 | 手写 `FileGuard`，异常时能正确关闭；对比裸 `fopen/fclose` 泄漏；写「读标定 YAML → 存轨迹 CSV」小工具 |
| 重点 | C++ 没有 GC，但有 RAII；文件句柄是最典型的 RAII 场景，ROS2 读 URDF、参数文件全靠它 |
| 页数 | 28 |
| 坑 | 析构里抛异常；拷贝持有裸指针的类导致二次释放；二进制读写忘了 `ios::binary` |

#### B08 拷贝、移动与智能指针

| 项 | 内容 |
|---|---|
| 核心内容 | 左值/右值/将亡值；`std::move` 只是类型转换；移动构造与移动赋值；五法则；返回值优化（RVO/NRVO）；`unique_ptr` / `shared_ptr` / `weak_ptr` 所有权语义；`make_unique/make_shared`；循环引用与 `weak_ptr` 破环；`shared_ptr` 引用计数开销 |
| 代码演示 | 10 万元素点云在函数间传递：拷贝 vs 移动 vs `shared_ptr`，三种耗时 |
| 重点 | ROS2 消息都用 `shared_ptr` 传——零拷贝 + 生命周期托管 |
| 页数 | 28 |
| 坑 | `std::move` 之后继续用源对象；`shared_ptr` 循环引用永不释放 |

#### B09 继承、多态与接口

| 项 | 内容 |
|---|---|
| 核心内容 | `public` 继承（is-a）；虚函数与虚表；`override` / `final`；纯虚函数与抽象类；**虚析构函数**；对象切片；`dynamic_cast` 与 RTTI 的代价；组合优于继承；策略模式与依赖注入 |
| 代码演示 | 定义 `Controller` 抽象接口，实现 `DiffDriveController` 与 `OmniController`，用基类指针数组统一调用 |
| 重点 | 直接对应 `rclcpp::Node` 的继承写法，与 E18 呼应 |
| 页数 | 26 |
| 坑 | 基类析构不写 `virtual`；构造/析构里调虚函数不生效 |

#### B10 模板与泛型

| 项 | 内容 |
|---|---|
| 核心内容 | 函数模板与类型推导；类模板；模板特化与偏特化；非类型模板参数；可变参数模板（读懂即可）；SFINAE 一句话带过；`constexpr` 与编译期计算；C++20 `concepts`；模板为什么必须写在头文件 |
| 代码演示 | 写 `Pid<T>` 模板，用 `concept` 约束为浮点类型；编译期算查找表。**含 concept 的页用 `-std=c++20` 并在页脚标注** |
| 重点 | 目标是能读懂 ROS2 的模板代码，不是写复杂模板元编程 |
| 页数 | 24 |
| 坑 | 模板报错信息极长——教怎么找「实例化自」那一行 |

#### B11 STL 容器与算法

| 项 | 内容 |
|---|---|
| 核心内容 | 六大容器选择表（`vector`/`deque`/`list`/`map`/`unordered_map`/`set`）与复杂度；迭代器失效规则汇总；`<algorithm>` 高频 12 个（`sort`/`find`/`find_if`/`transform`/`accumulate`/`remove_if`/`min_element`/`any_of`/`count_if`/`lower_bound`/`for_each`/`copy_if`）；lambda 捕获列表与生命周期陷阱；**函数对象与谓词**（仿函数为何比函数指针快、谓词怎么传给算法）；`std::function` 与回调；`std::optional` |
| 代码演示 | `unordered_map` 存参数表；`sort` + lambda 按距离排障碍物；仿函数写带阈值的谓词；`std::function` 实现可替换回调 |
| 重点 | 先想清楚要什么操作，再选容器，不是一律 `vector` |
| 页数 | 28 |
| 坑 | `map` 用 `[]` 访问会插入默认值；lambda 按引用捕获局部变量后异步使用；谓词写成非 `const` 成员函数编译不过 |

### 模块 C · 数据结构（12–13）

目标：能写出定长、零分配的结构。机器人代码里难写的是有界、实时、不分配内存的结构（激光滑动窗口、A* open list、点云最近邻），STL 现成容器常踩坑（`std::queue` 无界增长、`std::map` 每次插入都分配）。

#### C12 数据结构（一）线性结构

| 项 | 内容 |
|---|---|
| 核心内容 | 数组 vs 链表：连续内存、缓存命中率、链表在实时系统的分配风险；栈与队列语义及 `std::stack`/`std::queue` 底层（`deque`）；**环形缓冲 RingBuffer**：定长、无分配、读写指针推进，激光/IMU 滑动窗口标准做法；双端队列与滑动平均；复杂度直觉 O(1)/O(log n)/O(n)，常数因子在 1 kHz 回路里比阶数更重要 |
| 代码演示 | 手写 128 长度定长 `RingBuffer<ImuSample>`，存最近 128 帧，实时算滑动均值与方差，与 `std::deque` 版本对比内存增长 |
| 重点 | 实时系统里分配内存本身就是不可接受的操作 |
| 页数 | 26 |
| 坑 | 无界队列导致内存线性暴涨；链表遍历缓存全失效，比数组慢 5–10 倍 |

#### C13 数据结构（二）树、哈希与图

| 项 | 内容 |
|---|---|
| 核心内容 | 二叉树与二叉搜索树；**堆与 `priority_queue`**（A* 的 open list）；平衡树一句话：`std::map` 是红黑树所以有序；哈希表：哈希函数、冲突处理、负载因子、`rehash` 导致迭代器失效；图：邻接表 vs 邻接矩阵；BFS / DFS；**Dijkstra 与 A\***；空间索引三件套：KD-tree、八叉树、栅格地图 |
| 代码演示 | 20×20 栅格地图上跑 A*，`priority_queue` 当 open list，输出路径并统计扩展节点数；再换 Dijkstra 对比 |
| 重点 | 对应 Nav2 的 `NavfnPlanner` / `SmacPlanner`，学完再看源码不再是黑盒 |
| 页数 | 28 |
| 坑 | 哈希表遍历顺序不确定；A* 启发函数高估导致路径非最优 |

### 模块 D · 现代 C++ 与工程（14–17）

#### D14 现代 C++ 特性串讲

| 项 | 内容 |
|---|---|
| 核心内容 | C++11/14/17/20 各自带来什么（时间轴）；`auto`、`range-for`、`nullptr`、`using` 别名；结构化绑定；`optional` / `variant` / `string_view`；`if constexpr`；`std::filesystem`；C++20 `concepts` 与三路比较 `<=>`（本课唯一深入的两个 20 特性）；`modules` 只做了解；Core Guidelines 十条铁律 |
| 代码演示 | 同一段「解析配置文件」代码，C++03 写法 60 行 → C++17 写法 24 行 → 加 `concept` 约束的泛型版 18 行，逐条对照。**后两段用 `-std=c++20`，页脚标注** |
| 重点 | 新标准把容易写错的地方从语言层面堵掉 |
| 页数 | 26 |
| 坑 | `string_view` 不拥有内存，指向临时对象就悬垂 |

#### D15 异常、错误处理与调试

| 项 | 内容 |
|---|---|
| 核心内容 | 异常机制与栈展开；`noexcept` 与移动构造的关系；错误处理三选一（异常 / 错误码 / `optional`+`expected`）；断言 `assert` 与 `static_assert`；调试工具链：gdb（断点、`bt`、`watch`、core）、valgrind、ASan / UBSan / TSan；**VSCode 图形化调试**（条件断点、监视表达式、调用栈面板）；日志分级 |
| 代码演示 | 一个内存越界 bug：先看崩溃 → 看 core → 开 ASan 精确定位到行 |
| 重点 | 调试不是猜，是让工具告诉你 |
| 页数 | 24 |
| 坑 | 捕获异常按值导致切片；析构函数抛异常 |

#### D16 并发与多线程

| 项 | 内容 |
|---|---|
| 核心内容 | `std::thread` 与 `jthread`；`mutex` / `lock_guard` / `unique_lock` / `scoped_lock`；条件变量与生产者-消费者；`atomic` 与内存序（只讲 `relaxed`/`seq_cst`）；`future` / `promise` / `async`；线程池；数据竞争与死锁四种典型形态 |
| 代码演示 | 三线程：传感器采集 → 队列 → 控制计算，用条件变量解耦；再用 TSan 抓一次竞争 |
| 重点 | E20「回调组与执行器」的直接前置 |
| 页数 | 28 |
| 坑 | 加锁顺序不一致导致死锁；以为 `atomic` 能保护复合操作 |

#### D17 CMake 进阶：依赖、导出与 ament 对接

> 本讲不讲 CMake 基础（四个命令在 A05 已讲，此后一直在用）。只回答：**「我写的库怎么让别人 `find_package` 到，怎么让 ROS2 认得？」**

| 项 | 内容 |
|---|---|
| 核心内容 | **① 依赖怎么找进来**：`find_package` 两种模式（Config / Module）、`pkg-config`、`CMAKE_PREFIX_PATH`、`FetchContent`、vcpkg/conan。**② 静态库与动态库**：`.a` 与 `.so`、`POSITION_INDEPENDENT_CODE`、符号可见性、链接顺序。**③ 导出自己的库**：`install(TARGETS ... EXPORT ...)`、`install(EXPORT ...)`、`install(DIRECTORY include/ ...)`、`xxxConfig.cmake` / `xxxConfigVersion.cmake`（`configure_package_config_file`）、namespace，最后在另一工程 `find_package` 成功链接。**④ 与 ROS2 对接**：`ament_cmake` 就是 CMake 加一层封装；依赖写法新旧两版（`ament_target_dependencies` vs `target_link_libraries(... PUBLIC rclcpp::rclcpp)`），两种都给出并说明适用场景；`rosidl_generate_interfaces` 生成的消息库怎么被链接；`colcon build --cmake-args`；install 空间布局。**⑤ 质量工具**：gtest、clang-format / clang-tidy、GitHub Actions |
| 代码演示 | 把 A05 激光库做成可安装包：`install` → 在 `/tmp/consumer` 独立工程 `find_package(laser_lib REQUIRED)` 并链接成功；再包进 `ament_cmake` 功能包用 `colcon build` 编一遍，对比两份 CMakeLists |
| 重点 | `find_package` 找不到，99% 是对方没 `install(EXPORT)`，不是你的路径写错了 |
| 页数 | 28 |
| 坑 | 只 `install` 库没 `install` 头文件；`Config.cmake` 写死绝对路径；`PRIVATE` 链接导致下游找不到符号；install 空间没 `source` 就 `find_package` 失败 |
| 衔接 | E18 的 `ament_cmake` CMakeLists 在这里首次逐行拆开，E19–E21 的包都按本讲规范组织 |

### 模块 E · ROS2 实战（18–21）

#### E18 rclcpp 基础

| 项 | 内容 |
|---|---|
| 核心内容 | 功能包结构（`ament_cmake` CMakeLists 逐行解释）；`rclcpp::Node` 继承写法；发布者/订阅者与回调；QoS 三策略（可靠性、历史、深度）；定时器；参数声明、读取与回调；日志宏；`launch` 启动与参数注入 |
| 代码演示 | C++ 版 talker/listener，参数化发布频率，launch 文件一次拉起两个节点 |
| 重点 | C++ 的 ROS2 代码 = 一个类 + 一堆 `create_xxx` |
| 页数 | 30 |
| 坑 | 回调里做重活阻塞执行器；QoS 不匹配导致收不到消息 |

#### E19 服务、动作与生命周期

| 项 | 内容 |
|---|---|
| 核心内容 | Service server/client 与同步异步调用；Action server/client（goal / feedback / result / cancel）；生命周期节点四状态（unconfigured → inactive → active → finalized）与回调 |
| 代码演示 | 一个可被 `ros2 lifecycle` 命令手动切换状态的节点；一个带进度反馈的 Action 服务端 |
| 重点 | 动作 = 服务 + 反馈 + 可取消，长任务都用它 |
| 页数 | 28 |
| 坑 | 在服务回调里等另一个服务（死锁）；生命周期节点忘了 `on_activate` 里创建发布者 |

#### E20 执行器、回调组与实时性

| 项 | 内容 |
|---|---|
| 核心内容 | 单线程 vs 多线程执行器；`MutuallyExclusive` 与 `Reentrant` 回调组；定时器抖动三个来源；**四条约束分两级**（硬：阻塞、加锁 → 直接吃掉周期；软：分配、打印 → 抬高尾部延迟）；`ros2_control` 的 `update()` 为什么必须确定性；**重活躲不开时的三种手段**（时间预算、状态机切片、显式降频） |
| 代码演示 | 一个 200 ms 慢回调把 100 Hz 打成 28 Hz → 加线程反而更糟 → 拆组回到 100 Hz、丢周期归零；三个无 ROS 依赖的等价实验（`tools/e20_lab/`：`executor_lab`、`jitter_lab`、`planning_timing.py`），含本项目的规划 20 ms / 指标复算 90 ms 实测 |
| 重点 | 定时器不补跑 —— 「慢」的代价是「少」，不是「晚」 |
| 页数 | 27 |
| 坑 | 同一回调组内互相等待；只加线程不加组（执行次数没变、平均延误更差）；把「周期丢了多少」看成「延迟多少」 |

#### E21 tf2、插件与集成

| 项 | 内容 |
|---|---|
| 核心内容 | tf2 是「一棵树 + 两条时间轴」：`Buffer` 只留 10 s，断链（`Connectivity`）与过期（`Extrapolation`）是两类完全不同的错；`lookupTransform` 第三参数（0 / `stamp` / `stamp`+timeout）分别对应「最新 / 那一刻 / 等一等」；四段坐标链的负责人；`message_filters` 的 `ApproximateTime` 与 `ExactTime`。pluginlib 三件套（基类、实现+宏、`plugin_description.xml`）与 `package.xml` 的 `<export>`；六步加载链与四类日志关键词的对应；`nav2_core::Controller` 的五个钩子。component 容器的机制、零拷贝三个必要条件、合进程的三件代价 |
| 代码演示 | 输出参数换一个 `plugin` 字段就在两种控制器之间切换（同一份 `.so`）；`tools/e21_lab/intra_process_lab.cpp` 量出「进程间两趟 memcpy vs 进程内移交」：2 MB 消息在 30 Hz 下占 4.7% 周期，8 MB 到 19.3%，而 28 KB 栅格地图不到 0.01 ms |
| 重点 | 前二十讲都是「我调用别人」，这一讲开始「别人来加载我」；三样东西都是**约定**（坐标、名字、进程边界），不是算法 |
| 页数 | 28 |
| 坑 | tf 时间戳用 `now()` 而不是消息时间（查的是还没发生的变换）；插件宏写在匿名 namespace 里导致注册对象不导出；`path` 写成 `.so` 文件名；容器里所有节点用默认回调组 → 串行；`intra-process` 只开一端 |
| 实测边界 | 本机装不了 ROS2，tf2 / pluginlib / component 的内容是接口与排错行为，未编数字；唯一实测是零拷贝搬运成本（`tools/e21_lab/`，三次运行波动 < 1%） |

### 模块 F · 进阶（22–23）

#### F22 Eigen 与机器人数学

| 项 | 内容 |
|---|---|
| 核心内容 | 列优先存储与访问顺序（`MatrixXd` = `i + j*rows`）；表达式模板与 `auto` 的引用陷阱；别名问题的三种结局（断言 / 静默错 / 乘积豁免）；`Map` 零拷贝与三件自负责任；四种旋转表示的字节数与 `Isometry3d` 96 B；四元数归一化与半球对齐；`q→R→q` 往返与正交性漂移（double vs float）；最小二乘与条件数（正规方程把 κ 平方）；六种分解选型表；协方差传播 `Σ_y = JΣ_xJᵀ` 与 SE(3) 6×6 伴随 |
| 代码演示 | `tools/f22_lab/` 三份可复现脚本：九组微基准（访存 / 表达式 / 别名 / 四元数 / 正交性 / 最小二乘 / 复合 / Map / 旋转平均 + 编译开关）、别名断言复现、块重叠数值复核 |
| 重点 | 三件事实测：**访问顺序 5.8 倍、`auto` 接表达式 200 倍、动态矩阵比固定慢 2.4 倍**（最后一条与直觉相反：`Matrix4d` 复合比 `Isometry3d` 还快 2.2 倍）；正交性漂移不是公式错，是数据类型错 |
| 页数 | 28 |
| 坑 | `m = m.transpose()` 被断言拦下、`X = X.inverse()` 同理，但 `A = A*A` 正确 —— 乘积内部先落临时是唯一豁免；`middleRows(1,2) = topRows(2)` 不报错但数据错 2.6；`-O0` 下测性能差两个数量级；把 Eigen 的 `.adjoint()`（adjugate）当成李群伴随 |
| 实测边界 | 本机无 `apt`（`libeigen3-dev` 装不上），Eigen 3.4.0 走 `git clone --branch 3.4.0` 取头文件，`g++ 11.4.0 -O2` 单机 2 核实测；2 核机器计时抖动可达 20%，所以页内一律写**倍率**、不写绝对毫秒；未测 `-march=native` 收益、未测 OpenMP、未测对齐惩罚、未测 `Matrix3d` 参与 |

#### F23 性能优化与部署

| 项 | 内容 |
|---|---|
| 核心内容 | 先量化（计时三规矩、gprof 能答什么与答不了什么）；一条点云流水线的四版（去拷贝 → 换容器 → 预分配）；AoS vs SoA、`new` vs 对象池、随机访存与预取/批处理；编译选项五档与自动向量化报告、掩码消除分支；多线程扩展曲线与假共享机制；19–20 ms 预算三分法；aarch64 toolchain 文件与验证清单；1 ms 定时的抖动与 PREEMPT_RT 四件事 |
| 代码演示 | `tools/f23_lab/` 七组可复现实验（`run_all.sh` 一条命令）：流水线四版 `pipeline.cpp`、布局 `layout.cpp`、分配 `alloc.cpp`、访存 `chase.cpp`、编译选项 `opt.cpp`、线程 `threads.cpp`、抖动 `jitter.cpp` |
| 重点 | 三个实测：**同算法换写法 16.4×**（191.8 → 11.7 ms，四版校验和逐位相同）、**同一个加法换访问顺序 126×**（18.8 vs 2379 ms）、**`-O2` 会把没人要的循环删掉**（dead 测出 0.00 ms）。外加一条反直觉：`-march=native` 在四个内核上全都没赢 |
| 页数 | 26 |
| 坑 | 在 `-O0` 下测性能；基准结果没人用被整段删除；拿平均耗时（而不是最小值/最大值）做判断；哈希函数不混匀就上平表（探测链退化，比原实现更慢）；平表容量估小了线性探测死循环 |
| 实测边界 | 本机无 `perf`/`valgrind`/`clang`/交叉工具链/`docker`，也无 PREEMPT_RT，故 cache miss 计数、aarch64 产物、`cyclictest`、假共享、PGO、hugepage 一律只讲机制、页内标「未实测」；L3 有 195 MB，小于它的工作集测不出缓存效应（布局实验做到 320 MB）；2 vCPU 上 2 线程实测 0.93–1.00×，扩展曲线不可按核数折算 |

#### 附录 A C++ 十三个坑实测（24-附录-C++十三个坑实测.pptx）

| 项 | 内容 |
|---|---|
| 核心内容 | 不是新知识,是对前 24 讲的一次取证：① 413 个代码块的编译审查（分档 OK / ROS / NUZ / CTX / SYN,把「片段」与「错误」分开）；② 13 个最容易被讲成口号的点,各写一个可复现程序（move 语义、万能引用与 forward、切片与虚析构、初始化/析构顺序、悬垂四来源、UB 与优化档、严格别名、shared_ptr 成环、内存序、noexcept 与 vector、模板推导、数字类型、数据竞争）；③ 每条结论配本机真实输出,末尾给一份 9 条自查清单 |
| 代码演示 | `tools/audit_code.py`（抽 pptx 代码块 → 真编译 → 分档）+ `tools/cpp_lab/` 13 个 cpp 与 `run_all.sh`（约 4 分钟,写 `OBSERVED.txt`） |
| 重点 | 三个实测：**const + `std::move` 打印的是 `[cpy ctor]`**；**`return std::move(a)` 掐掉 NRVO,反而多一次移动**；**普通 `int` 双线程自增在 `-O2` 下丢失 0 次**（循环被折成一条 `addl $0xf4240`,反汇编为证）,换成 `volatile` 立刻丢 69 万次 |
| 页数 | 23 |
| 审查结论 | 413 块中 30 处编不过:26 处不是源码（JSON / 命令行 / 输出块 / 概念标签）、3 处是有意的教学片段、1 处真错（14 讲 p11 `if (eq == npos)` 缺 `std::string::`）—— 已回改生成器并重出片 |
| 实测边界 | 本机 x86 + g++ 11.4,严格别名与 `relaxed` 重排**测不出**（页内明写并解释原因,不编数据）；ROS 相关 56 块本地无 ROS2 无法编译；ASan 的 case 1 表现为 SEGV 而非 stack-use-after-return,已如实记录 |

#### 面试加餐 · 小林 C++ 面试题 66 问速答（26-小林C++面试题速答.pptx）

| 项 | 内容 |
|---|---|
| 题单来源 | [xiaolincoding.com/interview/cpp.html](https://www.xiaolincoding.com/interview/cpp.html)（2026-12 检索）：基础 → 编译链接 → 面向对象 → 类特性 → 语言特性 → STL → 智能指针 → 内存管理 → C++ 新特性 → 问题排查 |
| 核心内容 | 9 大板块 × 6 问 = 54 问，加上 1 页地图、1 页纠偏、1 页 12 题自测；每题三列：**问题 → 一句话答案（可背）→ 追问 / 边界 + 本课出处**（回指 04/05/06/08/09/11/14/16/17/25 讲） |
| 关键页 | 地图（9 板块 × 66 问落点）；P14「面经里六个说绝对的说法」：struct 不能做模板参数、引用不占内存、shared_ptr 线程安全、volatile 替代 atomic、inline 一定展开 / 虚函数不能内联、vtable 运行期建立——逐条给出更准确的说法与边界 |
| 实测 | `sizeof(1==1)` C=4 / C++=1；`sizeof(Empty)=1`、`sizeof(Poly)=8`、`sizeof(PolyInt)=16`、`S{char,int,double}=16`、`union=16`、`string=32`、`shared_ptr=16`、`unique_ptr=8`；vector 容量 1 2 4 8 16 32；无捕获 lambda=1、捕获 int 的 lambda=4 —— 命令与输出见 `tools/interview_lab/basics_probe.cpp` 与 `out/BASICS_OBSERVED.txt` |
| 页数 | 15 |
| 与 25 讲分工 | 25 讲讲深（20 道核心大题 + 机制图 + 追问），26 讲铺面（66 问速答 + 本课落点）；两套题不重复，面试前用 25 讲的评分标准（知道 / 讲清 / 有取舍）自测 26 讲 |

#### 最后一讲 C++ 核心面试 20 题（25-C++核心面试20题.pptx）

| 项 | 内容 |
|---|---|
| 核心内容 | 20 道题按 5 组编排：对象与内存（sizeof / 多继承偏移 / new[] cookie / 对齐）、构造拷贝移动（Rule of 3/5 / std::move / RVO / noexcept）、多态与类型（虚函数汇编 / 虚析构 / 重载隐藏 / dynamic_cast）、模板与 STL（头文件定义 / ODR / 容器选型 / priority_queue / 迭代器失效）、资源并发工程（智能指针控制块 / atomic 与内存序 / 条件变量 / 头文件与 ABI）。每题固定结构：题面 → 答案骨架 → 追问 → 在本课（回指 P1–P4 那一行代码）→ 常见错答 → 一句话结论 |
| 关键页 | 「同一问题三种回答、三个档」评分页（知道 / 讲清 / 有取舍）；两组加分项（虚表布局、手写题）；30 秒答题模板与 8 周自测计划 |
| 页数 | 40 |
| 重点 | 考的是机制与边界，不是背答案：能画出布局、说清为什么会这样、知道什么时候不用；每题都能落回课程里的一处实测 |
| 实测边界 | `tools/interview_lab/` 用 g++ 13.3 / x86-64 复现 sizeof、偏移、cookie、扩容、移动次数、分配次数、虚调用反汇编；换编译器或平台数值可能不同，页内强调**方法不变**。面试评分、追问口径属经验整理，不是实测数据 |

`tools/interview_lab/` 的复现命令与 `25` 讲引用到的每个数字见该目录 `README.md`，实测输出留在 `out/OBSERVED.txt`。

#### 附录 C · 与 AnkerLeng 讲义对照分析（附录C-与AnkerLeng讲义对照分析.md）

| 项 | 内容 |
|---|---|
| 核心内容 | 逐条核对 AnkerLeng《C++ 核心编程》《C++ 提高编程》两份讲义（13.5k 行）的全部小节，产出覆盖度实测矩阵；识别出 6 项值得吸收的补漏点，同时列出明确不吸收的内容（`random_shuffle` 已移除、教材套路案例、背诵式四区组织、无取舍的接口罗列） |
| 落地结果 | 6 项已全部补进课件：① B09 补「同名成员的三种命运」2 页（隐藏 / 重写 / 重载 + `using` 解法 + 同名静态成员）；② B11 补「算法返回值陷阱」「二分与集合算法」「内建函数对象」3 页，算法总览从 12 个扩到 22 个；③ A05 补「string 九组接口速查」1 页；④ B10 补「模板的三个局限」1 页；⑤ 25 讲 Q11 回指 B09，形成前后呼应 |
| 实测依据 | `tools/supplement_lab/` 五个可编译程序 + 两份编译错误原文（g++ 13.3 -std=c++17），覆盖 `remove_if` 不删元素、`replace` 返回 void、`binary_search` 的排序前提、集合三件套、内建函数对象、名字隐藏、默认参数静态绑定、`string::npos` 真实值、`substr` 越界抛异常等 |
| 原则 | **目录不对齐，讲义只当查漏清单**——Anker 是「知识清单 + 可抄代码」，我们是「问题清单 + 取证」，数字全部来自真机复现 |

---

## 三、阶段实战：四个项目

每学完一段配一个完整可运行的小项目，用机器人语境（不用"通讯录/职工管理"套路题）。固定四段结构：**需求 → 拆解（画模块图）→ 逐步实现（每步可运行）→ 验收清单**。验收清单可执行（如「P2 能说出 0.401 m 闭合误差里 0.149 m 来自打滑」）。

| 项目 | 放在 | 做什么 | 用到的知识 | 页数 |
|---|---|---|---|---|
| **P1** 激光扫描统计器 | A05 后 | 读 CSV 激光扫描（360 点 × N 帧），输出最近障碍、平均距离、距离直方图 | 类型与表达式、函数传参、vector、文件读、CMake 多文件 | 14 |
| **P2** 里程计轨迹记录器 | B11 后 | 读轮速 CSV，积分成位姿轨迹，两种滤波器对比，写回 CSV 算闭合误差 | 类与运算符重载、RAII 文件、智能指针、继承多态、STL 算法、仿函数 | 16 |
| **P3** 栅格 A* 寻路工具 | C13 后 | 读 20×20 栅格地图，A* 求最短路，输出路径与扩展节点统计，打印搜索过程 | RingBuffer、priority_queue、哈希表、A*、CMake 拆库 | 16 |
| **P4** 可复用激光库 + ROS2 包 | D17 后 | 把 P1/P2 抽成库，`install`/`export` 后由另一工程 `find_package`；再包成 `ament_cmake` 功能包用 `colcon build` | 库设计、导出、find_package、ament、gtest | 14 |

四个项目的代码与实测都在 `tools/` 下，每个目录一份 `README.md` 记录怎么跑与实测输出（`out/OBSERVED.txt`）：

| 目录 | 怎么验 | 关键实测 |
|---|---|---|
| `tools/p1_lab/` | `cmake -S . -B build && cmake --build build && ./build/scan_stats data/scan_room.csv` | 12 帧 × 360 束，有效 4136/4320（95.7%），最近障碍 0.809 m @ −91° |
| `tools/p2_lab/` | `./build/odom_tool --mask 20 21` | raw 闭合 0.401 m / RMS 0.187 m；ema:0.15 RMS 0.120 m 但航向 −20.4°；轮距 0.32 时闭合 0.992 m |
| `tools/p3_lab/` | `./build/astar maps/room20.txt --every 40` | 八邻域 22 步 / 26.38 / 扩展 82；四邻域 35 步 / 34.00 / 扩展 109 |
| `tools/p4_lab/` | `colcon build` + `ros2 run laser_stats_ros laser_stats_node` | 4 条 gtest 全绿；节点与 P1 对同一帧数值逐位一致（344 / 1.134 m @ −52° / 3.174 m） |

---

## 四、与 LearningROS2 的对应关系

| LearningCPP | LearningROS2 | 咬合点 |
|---|---|---|
| A05 CMake 最小工程 | 03 核心概念 | 工作空间里每个包就是一个 CMake 工程 |
| B06–B09 类与多态 | 03 核心概念 | 节点就是一个类 |
| B11 STL 与回调 | 04 话题通信 | 回调函数与消息容器 |
| C12 环形缓冲 | 04 话题通信 | 传感器数据的滑动窗口 |
| C13 图搜索 | 11B DWA / 11C RRT | 代价地图、速度采样、碰撞检测 |
| D16 并发 | 06 动作与 QoS / 10 编程进阶 | 执行器与回调组 |
| D17 CMake 导出与 ament | 03 / 09 建模与仿真 | `ament_cmake` 就是 CMake 加一层约定 |
| E18–E21 | 04–07、11A–11C | rclcpp 全部 |
| F22 Eigen | 08 运动学 | 4×4 矩阵真正算起来 |

**建议学习顺序**：LearningROS2 01–03 → 本课 01–11 → LearningROS2 04–08 → 本课 12–17 → 本课 18–21 → LearningROS2 09–11。

---

## 五、技术基线

| 项 | 约定 |
|---|---|
| 语言标准 | **C++17**（局部 C++20）；仅 B10 的 `concepts`、D14 的 `concepts` 与 `<=>` 用 `-std=c++20`，示例页页脚必须标注 |
| 编译器 | **g++ 13**（Ubuntu 24.04 自带），命令统一用 `g++` |
| 构建 | **CMake 3.28** + Make；A05 讲最小子集，D17 讲依赖与导出 |
| 平台 | **Ubuntu 24.04 LTS**；Windows 走 WSL2，只作一句提示 |
| 编辑器 | **VSCode** + C/C++ 扩展 + CMake Tools，不用 CLion |
| ROS2 | **Jazzy Jalisco**，与 LearningROS2 一致 |
| Python | 3.12（24.04 自带） |
| 调试 | gdb + ASan/UBSan/TSan + valgrind，图形化统一走 VSCode |
| 测试 | GoogleTest（D17 引入） |
| 代码风格 | Google C++ Style 简化版，`clang-format` 统一，两空格缩进 |

**统一编译参数**（全篇示例保持一致）：

```bash
g++ -std=c++17 -Wall -Wextra -O2 -g main.cpp -o main   # 默认
g++ -std=c++20 -Wall -Wextra -O2 -g main.cpp -o main   # 仅 concepts / <=>
```

---

## 六、制作规范

### 6.1 视觉基线（全课统一，与 LearningROS2 一致）

统一一套「暖白纸感 · 墨绿主线」版式：底色是暖白纸，标题墨绿，强调只用陶土橙；分区靠留白和 1 px 细线，不靠卡片堆叠。

| 用途 | 色值 | 用在哪 |
|---|---|---|
| 页面底色 | `#FAF8F4` | 全篇铺满，不用纯白 |
| 主文字 | `#22201C` | 标题与正文 |
| 次级文字 | `#7A7368` | 说明、图注、数据口径 |
| 主色 · 墨绿 | `#2F5D50` | 标题、层级名、结构与结论 |
| 强调 · 陶土橙 | `#C4611F` | 关键数字、风险、对照组 |
| 辅助 | `#4A6FA5`　`#3F8F6B` | 第二序列、路径与正向 |
| 弱化 | `#8A8378` | 兜底、禁用、次要 |
| 细线 | `#D8D2C8`　`#E8E3DA` | 1 px 分隔、表头下缘 |

- **字体**：思源黑体，标题 Bold、正文 Regular；代码用等宽（Menlo / Consolas → 回退 DejaVu Sans Mono）。
- **字号**：标题 32–44 px，副标与正文 18–21 px，图注 17–18 px；**正文不低于 18 px**。
- **一页一个论点**：标题写成陈述句（"算法跑通 ≠ 机器人会动"），不写「概述」「介绍」。
- **不堆卡片**：分区用 1 px 细线和留白；并列条目用左侧 3 px 竖色条 + 编号，而不是圆角卡片铺满整页。
- **数字放大**：关键指标 40 px 以上、用强调色，紧跟一行小字交代口径。
- **配图示**：白底、不带图内标题（页面标题已给出信息）、缩到 800 px 宽后字号仍可读、图注放图下；数据必须是跑出来的，不拿示意图冒充结果。
- **公式**：一律 LaTeX、行内嵌正文，不降级成 Unicode 上下标。
- **封面**：左侧大标题 + 一条橙色短线 + 一句定位；右侧用四层色块或主视觉，不放小字装饰。

与代码页的两条衔接约定：

- 代码页仍用 6.3 的 `light` 浅底（`#F5F7FA`），它与暖白纸底兼容；`dark` 只在故障 / 崩溃演示页用，且整讲最多一两页。
- 强调色（陶土橙）只给「关键数字」和「风险」，**不给代码关键字**；语法着色按 6.3 的 token 色走，两套色不混用。

### 6.2 每讲骨架（轻形式，约 14–30 页）

骨架只承担导航。**封面与目录合并为一页，之后直接进正文**。每页页眉标出「本讲 · 当前标题」。

```
01 封面 + 目录（合一）：讲次 + 标题 + 一句话定位 + 本讲 4–5 个部分
02–xx 正文：概念 → 代码 → 坑；每页页眉标注所属标题
xx–xx 收尾：常见错误清单（3–5 条）+ 动手任务（1–2 个）+ 下一讲一句话
```

- 不单列「回顾 / 目标」页：回顾并入封面或正文第一页的一句话。
- 章节过渡页非必需，直接用正文页 + 页眉切换即可。
- 必须保留「常见错误清单 + 动手任务」收尾：这是技能课，每讲 1–2 个动手任务。

### 6.3 代码页规范（关键）

- **每页 ≤ 22 行**，每行 ≤ 88 列，超出拆页
- 左侧**行号列**，宽 3 字符，浅灰
- **按 token 着色**（色值为参考，同讲内一致即可）：关键字 `#1E4FA8`、类型 `#0F766E`、字符串 `#B45309`、注释 `#8B97A8`、数字 `#7C3AED`、普通标识符 `#1A2230`
- **代码底色不必是黑色**，深浅两套都可，优先浅色；同讲内选定一套后保持一致：

  | 主题 | 底色 | 行号 | 适用 |
  |---|---|---|---|
  | `light`（推荐） | 浅灰 `#F5F7FA` + 细边框 | `#9AA5B1` | 正文代码页，默认优先 |
  | `dark` | 深黑 `#0E1116` | `#5A6675` | 强对比演示页，少量使用 |

- 输出/运行结果用浅底框单独呈现，不与源码混排
- 重点行用左侧 3px 竖条 + 浅色强调标注，不高亮整段

> 新版式用 `tools/decklib_paper.py`（暖白纸感皮肤，几何 API 与 `decklib` 一致）；实现见 `tools/decklib.py` 的 `code_block(..., theme="light")`：`light` 浅底深字，`dark`（默认）深底浅字，都按 token 着色并生成行号列与重点行标注。

### 6.4 画图与图文密度

「图文并茂」落成可检查的做法。核心原则：**图为理解服务，不为装饰**。

#### 配图动机与取舍

- **什么时候配图**：概念的核心是结构关系——归属与所有权、类与层次、内存布局、执行时序、结构选型、调用机制——文字描述绕、容易混的时候，用一张图把关系直接摆出来。
- **什么时候不上图**：纯语法、类型推导、模板展开、代码推导类页面以代码为主；能靠对照表、要点讲清的，不硬凑结构图。**配图数量服从概念需要，不设「每讲几幅」的指标。**
- **一图一事**：一张图只讲一个概念；信息装不下就拆成两页，或换一个角度画，不在一张图里塞多层关系。
- **图要可编辑、可复用**：默认用原生形状 / 连线绘制，改字改位都方便、文件轻；同类图只维护一份绘制函数，跨讲传入不同数据复用，保证全课视觉一致。
- **不借图改结论**：配图是视觉重排，原有代码、要点、结论逐字保留；图里的数字、地址、引用计数、先后顺序必须来自真实编译 / 运行结果，不估算、不杜撰。

#### 图型与场景对照

先判断概念属于哪一类，再选绘制方式：

| 图型 | 表达的关系 | 典型页 |
|---|---|---|
| 所有权 / 归属图 | 持有者 → 所管资源；共享时标注引用计数与弱引用 | B08 unique / shared / weak |
| 层次树 | 基类 → 派生、树节点的父子关系 | B09 继承多态、C13 树 |
| 内存布局 | 连续相邻单元 vs 分散独立节点 | A04、B06 对象模型、B11、C12 |
| 时序 / 顺序图 | 构造析构、入队出队、读写指针回绕的先后 | B07、C12 栈 / 队列 / 环形缓冲 |
| 结构选型图 | 数组 / 分块连续 / 链表 / 红黑树 / 哈希桶 | B11 容器、C12 线性结构 |
| 机制图 | 对象 → vptr → 虚表 → 虚函数地址 | B09 虚表 |
| 流程 / 对比图 | 编译链接步骤；指针 vs 引用；裸指针 vs RAII | A01、A04、B07 |

#### 两条绘制路径

- **原生形状（默认）**：归属、层次、布局、时序、对比等，用 `decklib` 的 `rect`/`line`/`arrow`/`text` 直接画，可编辑、文件轻。
- **SVG 矢量源（复杂图）**：时序图、栅格 / A* 搜索、虚表布局等结构强的图，在 Inkscape / VS Code 画成 `.svg`（源文件随仓库保存），交付时用 `decklib.add_svg()` 经 `cairosvg` 渲染成约 384dpi 的 PNG 插入。**python-pptx 1.0.2 不能直插 SVG，插进 PPT 的是渲染 PNG，务必保留 SVG 源文件，不贴位图截图。**

#### 公式与计数关系

引用计数、读写指针回绕这类带公式的关系，用原生公式块（LaTeX）呈现，例如 `head_new = (head + 1) mod N`；不用纯文本或 Unicode 上下标拼公式。

#### `decklib.py` 现成绘图函数

直接调用并传入本讲数据，不从零拼形状：

| 函数 | 画什么 | 用在哪 |
|---|---|---|
| `memory_map()` | 内存四区纵向分段 + 变量落位 | A04、B06、B08 |
| `pointer_ref_compare()` | 指针（盒子）vs 引用（贴纸）对比 | A04 |
| `cmake_target_graph()` | 库 target → 可执行 target 的箭头关系 | A05、D17 |
| `code_block()` | 代码框 + token 着色 + 行号 + 重点行 | 所有代码页 |
| `table()` / `bullet_card()` / `callout()` | 表格 / 编号卡片 / 提示条 | 通用 |
| `dtor_timeline()` / `stream_state_machine()` | 构造析构时序 / 文件流状态机 | B07 |
| `add_svg()` | 外部 SVG 渲染成高分辨率 PNG 插入 | 复杂结构图 |

#### 画新图的步骤

1. 先定图型：归属 / 层次 / 布局 / 时序 / 选型 / 机制 / 流程对比？对上表哪一行。
2. 判断绘制路径：原生形状还是 SVG；只用一套原语，保留可编辑源，不贴位图截图。
3. 图里的数字、地址、行号、计数、顺序必须是**真实编译 / 运行结果**（如四区地址、ASan 报错行、reserve 耗时、引用计数），不能估算。
4. 一张图只讲一件事；装不下就拆两页或换个角度画。
5. 同类图在多讲出现只维护一份函数，各讲传不同数据调用，保证全课一致。
6. 交付前跑 `python3.11 tools/audit.py <pptx>` 检查碰撞与超密页；再截图人工确认：代码框不溢出、元素不越界、标签不重叠。

#### 需要备料的图（按讲次）

| 图 | 用在哪 |
|---|---|
| 编译链接四步流程 | A01 |
| 内存四区底图（全课复用） | A04、B06、B08 |
| 指针与引用对比 | A04 |
| 对象内存布局 / this 指向 | B06 |
| 构造析构时序 / 文件流状态机 | B07 |
| 所有权与引用计数图 | B08 |
| 继承层次树 / 对象-vptr-虚表机制图 | B09 |
| 容器底层结构（数组 / 分块 / 链表 / 树 / 桶） | B11 |
| 栈 / 队列 / 环形缓冲时序与回绕 | C12 |
| 栅格与 A* 搜索过程（4 个中间状态） | C13 |
| CMake target 依赖图 / install 空间布局 | A05、D17 |
| 执行器与回调组 / 插件加载时序 | E20、E21 |

#### 密度与版式

不设配图数量指标，以概念需要为准；纯文字页 ≤ 10%；代码页 35%–50%；表格 ≥ 2 张。版式在左文右图 / 上图下文 / 全幅图 + 一行结论 / 代码 + 右侧标注 / 表格间轮换，连续同版式不超过 2 页，零装饰性元素，每页只讲一件事。

**交付节奏**：按批次（A 入门 / B 核心 / C 数据结构 / D 工程 / E ROS2 / F 进阶）每完成一批先给一次反馈，版式问题在第一批修掉，后面不返工。

---

## 七、目录约定

```
docs/LearningCPP/
├── README.md                       ← 本文件
├── 00-导读-学习路径.pptx
├── 01-环境与第一个程序.pptx
├── 02-类型变量与表达式.pptx
├── 03-流程控制与函数.pptx
├── 04-指针引用与内存分区.pptx
├── 05-数组字符串vector与CMake.pptx
├── 06-类与对象与运算符重载.pptx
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
├── 23-性能优化与部署.pptx
├── 24-附录-C++十三个坑实测.pptx
├── 25-C++核心面试20题.pptx
├── 26-小林C++面试题速答.pptx
├── P1-实战-激光扫描统计器.pptx
├── P2-实战-里程计轨迹记录器.pptx
├── P3-实战-栅格A星寻路工具.pptx
└── P4-实战-可复用激光库与ROS2包.pptx
```

命名：`讲次-主题.pptx`，不用空格与下划线；实战项目用 `P` 前缀，不占讲次。

---

## 附录 A · VSCode 配置清单（A01 / A05 两段）

学员环境统一按这套配，配置分两步接（与 CMake 两段引入同步）。

**第一步 · A01 配完（此时还没有 CMake）**

| 文件 / 插件 | 作用 |
|---|---|
| `C/C++`（ms-vscode.cpptools） | 语法高亮、跳转、`c_cpp_properties.json` 的 `includePath` |
| `CodeLLDB` 或 `cppdbg` | 调试后端，Ubuntu 用 `cppdbg` |
| `.vscode/c_cpp_properties.json` | 头文件搜索路径、`cStandard`/`cppStandard` 设为 `c++17` |
| `.vscode/launch.json` | F5 调试，`program` 指向 `g++` 编出的可执行文件 |
| `.vscode/settings.json` | `clang-format` 保存时自动格式化 |

**第二步 · A05 加装（引入 CMake 后）**

| 文件 / 插件 | 作用 |
|---|---|
| `CMake Tools`（ms-vscode.cmake-tools） | 配置预设、选 target、一键构建 |
| `.vscode/tasks.json` | `Ctrl+Shift+B` 触发 CMake 构建 |
| `launch.json` 的 `program` | 改指 `build/` 下的可执行 |

**远程开发**：Windows 上用 `Remote - SSH` 或 `WSL` 扩展连到 Ubuntu，体验一致。

---

## 附录 B · Jazzy 基线要点

写课件与示例时对照以下四条。

**B.1 依赖写法：用导出 target**

```cmake
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
add_executable(talker src/talker.cpp)
target_link_libraries(talker PUBLIC
  rclcpp::rclcpp
  std_msgs::std_msgs)
```

`ament_target_dependencies(talker rclcpp std_msgs)` 仍能编过但不作为标准写法；D17 讲它只为读懂存量代码。

**B.2 仿真：Gazebo Harmonic**

| 用途 | 包名 / 命令 |
|---|---|
| 启动仿真 | `ros_gz_sim`（`gz sim`） |
| 话题桥接 | `ros_gz_bridge`（`parameter_bridge`） |
| 资源路径 | `GZ_SIM_RESOURCE_PATH` |

不用 `ros_ign_*` 与 Gazebo Classic。

**B.3 Python 包**

`ament_python` 入口写在 `setup.cfg`，不用 `setup.py`：

```ini
[options.entry_points]
console_scripts =
    talker = my_pkg.talker:main
```

**B.4 编译参数**

```bash
g++ -std=c++17 -Wall -Wextra -O2 -g main.cpp -o main   # 默认
g++ -std=c++20 -Wall -Wextra -O2 -g main.cpp -o main   # 仅 concepts / <=>
```

用 `-std=c++20` 的页（B10、D14）页脚必须标注。
