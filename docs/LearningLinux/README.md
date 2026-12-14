# LearningLinux — Linux 课程规划

面向 **ROS2 机器人开发**的 Linux 系统课。不讲"命令怎么用"，只讲**内核怎么做事**，以及**出问题时你怎么在两分钟内定位**。

> 本文件是**规划与制作规范**，课件按 `讲次-主题.pptx` 落在本目录。

**技术基线**：Ubuntu 22.04 / 24.04 · glibc 2.35 · 内核 6.x · g++ 11+ · x86_64（部分结论标注 ARM/实时补丁差异）

---

## 一、为什么这门课不从 `ls` 开始

已有两套课件覆盖了"会用"的层面，重复讲就是浪费你的时间：

| 已讲完 | 在哪 | 讲了什么 |
|---|---|---|
| 终端、文件系统、路径、`rwx`、`apt`、`~/.bashrc`、命令速查 | ROS2 第 01 讲 | 入门够用 |
| gdb 七个动作、ASan/UBSan/TSan、日志分级 | CPP 第 15 讲 | 用户态崩溃 |
| 线程、锁、条件变量、四种死锁、伪共享 | CPP 第 16 讲 | 并发编程 |
| 1 ms 定时器实测 55 µs 系统性迟到、部署九条 | CPP 第 23 讲 | 优化与上机 |

所以本课的定位只有一句话：

> **同一批现象，换到内核视角重讲一遍，并把"猜"变成"测"。**

那 55 µs 迟到是**结果**。它由缺页、cache miss、SMI、中断、频率调节、CPU 节流各出一点拼成 —— 这门课负责把它拆成六份，每份给出一个可关掉、可测量的开关。

四个必须回答的问题，贯穿 17 讲：

1. **杀不掉** —— `kill -9` 都杀不掉的进程，卡在哪一层？
2. **卡住** —— 机器人不动了，是死锁、是 IO、还是被调度器饿着？
3. **吃满** —— 内存去哪了、CPU 去哪了、2 个 vCPU 为什么只能跑出 1.6 个的量？
4. **搬不走** —— build 目录能跑，装到别的机器就 `undefined symbol` / `GLIBCXX not found`。

---

## 二、课程结构

```
00 导读：Linux 在机器人栈里的真实位置
├── 模块 A  进程与 IO        01–05   进程模型、fd 与 epoll、虚拟内存、页缓存、IPC
├── 模块 B  中断与实时        06–08   信号、调度、实时性（把 55 µs 拆开）
├── 模块 C  构建与观测        09–12   动态链接、CMake/ament、/proc+strace、perf+core
├── 模块 D  部署与网络        13–15   systemd/udev、socket 与组播、容器
└── 模块 E  收口              16      三张图 + 四十题速答
附录 A                         —       面试 44 题（按"现象"分，不按学科分）
```

共 **17 讲**（预估 376 页），每讲按 **50 分钟正文 + 30 分钟实验**设计。

### 优先级（时间有限时按这个砍）

| 级别 | 讲次 | 理由 |
|---|---|---|
| **P0 必看**（6 讲，约 9 h） | 01 02 06 11 12 16 | 面试问得最多、日常天天用；这六讲看完能答八成的 Linux 题 |
| **P1 核心**（5 讲，约 8 h） | 03 04 05 07 09 | 定级往上的分水岭：内存、持久化、IPC、调度、链接 |
| **P2 加分**（6 讲，约 9 h） | 08 10 13 14 15 00 | 实机部署与联调才会疼的部分 |

### 三条路径

| 你有多少时间 | 看哪些 | 能到什么程度 |
|---|---|---|
| **8 小时**（面试前一周） | 01 02 06 11 12 + 附录 A | 现象级问题能当场给排查路径，不会露怯 |
| **20 小时**（面试前一个月） | 上面 6 讲 + 03 04 05 07 09 | 能讲清"为什么"，能手写 epoll 与共享内存 demo |
| **40 小时**（完整） | 全部 17 讲 + 附录 | 能独立给机器人做实时性与部署调优 |

> 建议顺序就是编号顺序。01→02 是递进的（fd 是进程的资源表），06→07→08 是递进的（信号打断谁、调度器选谁、实时怎么保）。

---

## 三、逐讲规划

### 00 导读：Linux 在机器人栈里的真实位置

| 项 | 内容 |
|---|---|
| 一句话现象 | 你在终端敲 `ros2 run`，中间到底发生了什么 |
| 核心内容 | 三层结构：硬件 → 内核（进程/内存/文件/网络四个抽象）→ 用户态（glibc → rclcpp → 你的节点）；**一次 `ros2 topic pub` 的完整 syscall 快照**（socket/sendto/epoll_wait 的实际序列）；本课四条主线与四个必答问题；17 讲地图与三条路径 |
| 关键页 | 左：ROS2 概念图；右：同一次通信的 `strace` 输出。同一件事的两种画法 |
| 实验 | `strace -f -e trace=network,epoll_wait ros2 topic pub ...` 数一次发布有几个 syscall |
| 页数 | 16 |

### 模块 A · 进程与 IO（01–05）

#### 01 进程：fork 之后谁在跑

| 项 | 内容 |
|---|---|
| 一句话现象 | `ros2 launch` 按了 Ctrl-C，三个节点活下来两个 |
| 核心内容 | 进程 = 地址空间 + 资源表 + 一个执行流；`fork` 的写时复制（父子共享物理页，写才复制）；`fork` 后立刻 `exec` 会替换整个地址空间，glibc 因此用 `posix_spawn`/`vfork` 抄近路；`wait/waitpid` 与僵尸（**已死的进程 kill 不动，只能由父进程回收**）；孤儿被 `systemd` 收养；进程组 / 会话 / `setsid` —— **Ctrl-C 是发给前台进程组，不是发给某个进程**；`ros2 launch` 的三段式关停（SIGINT → 超时 SIGTERM → SIGKILL） |
| 关键页 | 「Ctrl-C 到底发给了谁」一张图：终端 → 进程组 → 每个子进程 |
| 实验 | ① 写 fork 链，`ps -o pid,ppid,stat,wchan,cmd` 看 Z 与 R；② 写一个不响应 SIGINT 的节点丢进 launch，用 `time` 量出第几秒被 SIGKILL；③ `kill -9` 一个 D 状态进程（读 NFS/坏块），证明信号只在返回用户态前才被处理 |
| 面试高频 | 僵尸怎么回收；`kill -9` 为什么有时无效；孤儿与守护进程；fork 的 COW 省了什么 |
| 页数 | 24 |

#### 02 文件描述符与 IO 模型：从 read 到 epoll

| 项 | 内容 |
|---|---|
| 一句话现象 | 一个客户端卡住，整个服务不响应了 |
| 核心内容 | fd 只是进程 fd 表的下标 → 指向打开文件描述（共享偏移）→ 指向 inode。`fork` 后父子**共享偏移**，所以两边都写会交错；`dup2` 与重定向；`ulimit -n` 与 DDS 开几百个 socket 的现实；阻塞 / `O_NONBLOCK` / `EAGAIN`；`select` 的 `FD_SETSIZE=1024` 天花板 → `poll` → `epoll` 的三个 syscall；**LT 与 ET**：ET 不读到 `EAGAIN` 就再也不通知（连接假死的第一名原因）；`epoll_wait` 返回 `EINTR` 必须循环 |
| 关键页 | 三种模型的同一段伪代码三栏对照 + 各自的 syscall 次数 |
| 实验 | ① 单线程阻塞 echo server，用第二个客户端证明"一个卡住全卡住"；② 改成 epoll ET，故意少读一次，观察假死；③ `ulimit -n 64` 后跑 DDS 节点，看哪个 syscall 先 `EMFILE` |
| 面试高频 | epoll 为什么快；ET 必须配非阻塞的原因；fd 泄漏怎么查；`select` 的 1024 从哪来 |
| 页数 | 26 |

#### 03 虚拟内存：地址、页、mmap

| 项 | 内容 |
|---|---|
| 一句话现象 | `top` 显示用了 3 GB，`ps` 的 RSS 只有 400 MB |
| 核心内容 | 虚拟地址空间布局（text / rodata / data / bss / heap / mmap 区 / stack，`/proc/pid/maps` 逐行读懂）；四级页表与 TLB；**缺页中断**：minor（分配物理页）vs major（读盘）；`malloc` 的两条路 —— 小块走 `brk`/arena（阈值默认 128 KB，动态调整），大块走 `mmap`；线程栈默认 8 MB（`ulimit -s`），为什么 100 个线程就吃掉 800 MB 虚拟空间；`mmap` 共享内存与 `/dev/shm`（tmpfs）；**FastDDS 的 SHM 传输就走这里**，`ros2 topic hz` 大消息时 `/dev/shm` 会看到段文件；`mlockall` 把页钉住防缺页 |
| 关键页 | VSS / RSS / PSS / USS 四个数各自在算什么（面试常问、实际最易混） |
| 实验 | ① 同一程序 `malloc` 1 KB 与 1 MB 各 1000 次，`pmap -x` 看 brk 与 mmap 段条数；② 打印 `/proc/self/status` 的 `VmSize/VmRSS/VmSwap`，再 `mmap` 1 GB 不写，证明 RSS 不涨；③ 触摸 1 GB 前后测耗时，量与 major fault |
| 面试高频 | 虚拟内存解决什么；RSS 与 VSS 区别；malloc 何时用 mmap；共享内存为什么快；缺页的代价 |
| 页数 | 24 |

#### 04 页缓存与持久化：write 之后数据在哪

| 项 | 内容 |
|---|---|
| 一句话现象 | rosbag2 录了两小时，拔电源，包打不开 |
| 核心内容 | `write` 只把数据交给 page cache 就返回；脏页由内核回写线程按 `dirty_expire_centisecs`（默认 30 s）、`dirty_ratio`（默认 20%）刷盘；`fsync` / `fdatasync`（不刷 mtime）/ `O_SYNC` / `O_DSYNC` 的区别与代价；`O_DIRECT` 的对齐要求；`/proc/meminfo` 的 `Dirty` 是在刷多少；**顺序写 vs 随机写**在 SSD 上的数量级差异与队列深度；sqlite 的 journal/WAL 与 rosbag2 掉电损坏的真实链路 |
| 关键页 | 「write 返回到数据落盘」的时间轴：一次 fsync 把 200 µs 变成 4 ms |
| 实验 | ① 写 200 MB 测 `write` 耗时，再 `fsync` 计时，差两个数量级；② 循环写的同时读 `/proc/meminfo` 的 `Dirty`，看它涨到阈值才掉；③ `dd` 带 `oflag=direct` 与不带，量出 page cache 的假象 |
| 面试高频 | write 成功就安全吗；fsync 与 fdatasync；为什么数据库要 WAL；page cache 与 buffer cache 的关系 |
| 页数 | 20 |

#### 05 进程间通信：pipe / socket / shm 的取舍

| 项 | 内容 |
|---|---|
| 一句话现象 | 同一个话题，同机两个节点 8 µs，跨机 400 µs |
| 核心内容 | 五种手段的**拷贝次数与上下文切换次数**对照：pipe（`PIPE_BUF=4096` 以下原子）、FIFO、Unix domain socket（`AF_UNIX`，比 TCP 回环少一趟协议栈）、共享内存 + 信号量、`eventfd`/`signalfd`；POSIX `shm_open` + `ftruncate` + `mmap` 的完整流程与"谁负责 `shm_unlink`"；**DDS 为什么同机走 SHM、跨机走 UDP** —— 这是 ROS2 通信性能的分水岭；`SO_RCVBUF` 与背压 |
| 关键页 | 一张"数据从 A 到 B 被拷了几次"的表，五种手段五行 |
| 实验 | ① 同一份 1 MB 数据走 pipe / UDS / shm 各 1000 次，测吞吐与延迟；② 只改传输方式跑 `ros2 topic hz`，对比 SHM 开关（`FASTRTPS_DEFAULT_PROFILES_FILE`）；③ 写一个 `shm_unlink` 漏掉导致 `/dev/shm` 塞满 64 MB 的程序 |
| 面试高频 | 共享内存为什么最快、代价是什么；UDS 与 TCP 回环的区别；DDS 的传输选择；管道为什么有 64 KB |
| 页数 | 22 |

### 模块 B · 中断与实时（06–08）

#### 06 信号：唯一能打断你的东西

| 项 | 内容 |
|---|---|
| 一句话现象 | 程序里 `printf` 一行进度，Ctrl-C 之后整个进程挂住了 |
| 核心内容 | 信号是**异步的、只有一位 pending 标志、标准信号不排队**（连发 10 个 SIGUSR1 可能只处理 1 次）；`signal` 与 `sigaction` 的差别（`SA_RESTART`、`SA_NODEFER`）；**handler 里只能调 async-signal-safe 函数** —— `printf`/`malloc` 在 handler 里会死锁，因为主线程正持着它们的内部锁；`EINTR` 与 `SA_RESTART` 的边界（`epoll_wait`/`nanosleep` 不自动重启）；SIGSEGV/SIGABRT → core dump 的开关（`ulimit -c`、`core_pattern`）；rclcpp 的 SIGINT 与 `rclcpp::shutdown()` |
| 关键页 | 「handler 里调 printf 为什么死」的锁时序图 |
| 实验 | ① handler 里 `printf` 与 `write(2)` 两版，前者在特定时序下卡死（可复现，附时序说明）；② 循环里连发 100 个 SIGUSR1，计数器只涨几次；③ `epoll_wait` 被定时信号打断，观察 `EINTR` 返回 |
| 面试高频 | 信号与中断的区别；为什么 handler 要短；`EINTR` 处理；`kill -9` 为什么不可捕获；core 怎么开 |
| 页数 | 22 |

#### 07 调度：CFS、优先级与绑核

| 项 | 内容 |
|---|---|
| 一句话现象 | `nice -n -20` 改完，控制环还是偶尔迟到 20 ms |
| 核心内容 | CFS 的 `vruntime` 与权重表（`nice` 差 1 级≈权重差 1.25 倍，不是线性）；`sched_latency` 与 `min_granularity`；`SCHED_FIFO`/`SCHED_RR` 需要 `CAP_SYS_NICE` 或 `RLIMIT_RTPRIO`（`/etc/security/limits.conf` 的 `rtprio`）；**FIFO 用满一个核会饿死 sshd**；优先级反转与 `PTHREAD_PRIO_INHERIT`；`sched_setaffinity` + `isolcpus` + cgroup `cpuset`；上下文切换的真实成本（几 µs）与会造成它的东西（锁、`sched_yield`、优先级抢占） |
| 关键页 | 「一个核上同时要跑 FIFO 控制线程和 sshd」会发生什么 |
| 实验 | ① 同负载下 `nice -20 / 0 / 19` 各跑 10 s，量完成量比例，验证 1.25 倍而非 20 倍；② `chrt -f 50` 跑忙循环，另开终端看能不能 ssh 进来；③ `taskset -c 0` 绑核前后测缓存命中差异 |
| 面试高频 | CFS 怎么选下一个进程；nice 与 rtprio 的区别；为什么要绑核与隔离核；优先级反转怎么破 |
| 页数 | 24 |

#### 08 实时性：把 55 µs 拆开看

| 项 | 内容 |
|---|---|
| 一句话现象 | CPP 23 实测：1 ms 定时器系统性迟到 55 µs，但偶尔跳到 3 ms |
| 核心内容 | 延迟的六个来源逐条给开关：**缺页**（`mlockall(MCL_CURRENT|MCL_FUTURE)`）、**cache/TLB 冷启动**（预热 + 绑核）、**SMI/固件**（关不掉，只能承认）、**中断与软中断**（`/proc/interrupts`、IRQ 亲和）、**频率调节**（`cpufreq` governor `performance`）、**cgroup CPU 限流**（`cpu.max = 200000 100000` 意味着每 100 ms 窗口只能跑 200 ms，打满后被节流的那个 Task 会看到成百毫秒的停顿 —— **云主机上这是最隐蔽的一类"卡顿"**）；`PREEMPT_RT` 已并入 6.12 主线；1 kHz 控制环的十条 checklist |
| 关键页 | 一张"迟到 55 µs 的构成"瀑布图，六个来源各占多少 |
| 实验 | ① 同一 1 kHz 循环，开/关 `mlockall`、`performance`/`powersave` 各跑 30 s，量 max 与 p99.9；② 人为把 cgroup 限额降到半核，观察周期性 100 ms 停顿；③ `cyclictest` 普通 vs `SCHED_FIFO`（权限不足时如实标注"本机测不出"） |
| 面试高频 | 实时 Linux 要改什么；`mlockall` 干什么；为什么绑核；抖动怎么量（max 与 p99 都要看） |
| 页数 | 22 |

### 模块 C · 构建与观测（09–12）

#### 09 动态链接：ld.so 到底在找什么

| 项 | 内容 |
|---|---|
| 一句话现象 | build 目录能跑，`colcon` 装完就 `error while loading shared libraries` |
| 核心内容 | 编译 / 链接 / **加载**三段，报错分别长什么样；`.o` → `.a`（静态，把代码抄进可执行文件）vs `.so`（动态，只留 `NEEDED` 记录）；`ld.so` 的搜索顺序（`DT_RPATH` → `LD_LIBRARY_PATH` → `DT_RUNPATH` → `/etc/ld.so.cache` → `/lib /usr/lib`），**`RUNPATH` 与 `RPATH` 的优先级不同**是 CMake 时代最常见的坑；`ldd` 其实是"运行程序"，危险，正确姿势是 `objdump -p` / `readelf -d`；`undefined symbol` 的六种成因（符号被 `-fvisibility=hidden` 藏了、C++ 名字改编版本不符、静态库顺序、`dlopen` 的 `RTLD_LOCAL`、内联命名空间、ABI 断链）；`GLIBCXX_3.4.32 not found` 的本质；`LD_PRELOAD` + `dlsym(RTLD_NEXT)` 劫持 |
| 关键页 | 一张"找一个 .so"的决策路径图，六个岔口六种报错 |
| 实验 | ① 造一个 `undefined symbol`，用 `nm -D` 与 `readelf -d` 定位；② `LD_PRELOAD` 劫持 `malloc` 统计分配次数，对照 CPP 23 的"20 万次 new"；③ 两个 libstdc++ 版本下同一个二进制，复现 `GLIBCXX not found` |
| 面试高频 | 静态库与动态库取舍；`LD_LIBRARY_PATH` 之后找哪；`undefined symbol` 是哪个阶段的错；ABI 与 API 的区别 |
| 页数 | 24 |

#### 10 CMake 与 ament：install 之后为什么跑不起来

| 项 | 内容 |
|---|---|
| 一句话现象 | `find_package(rclcpp)` 到底找到了什么文件 |
| 核心内容 | target / 属性 / 生成器三件套；`install(TARGETS ... LIBRARY DESTINATION lib)` 与 install 布局；**CMake 在 install 时会清空构建期 RPATH** —— 这一条解释了 90% 的"装完跑不起来"；`package.xml` 的 `depend` 家族与 `ament_target_dependencies`；`local_setup.bash` 在拼 `AMENT_PREFIX_PATH`，`source` 的顺序会决定加载哪个版本；`pluginlib` 的 `dlopen` 路径来自 plugin 描述 XML，`ClassLoader` 报错的读法 |
| 关键页 | 从 `find_package` 到 `dlopen` 的完整文件路径追踪图 |
| 实验 | ① 手写最小 CMake 工程（不依赖 ROS2），`install` 后 `ldd` 看 `not found`，再加 `INSTALL_RPATH` 修好；② 两个 workspace 都装同名包，故意反序 `source`，看 `ros2 pkg prefix` 指错 |
| 面试高频 | `find_package` 找的是 `.cmake` 还是 `.so`；RPATH 与 `LD_LIBRARY_PATH` 谁优先；为什么要 `source` 两次（`setup.bash` 与 `local_setup.bash`） |
| 页数 | 22 |

#### 11 观测（上）：`/proc`、`strace` 与"卡在哪"

| 项 | 内容 |
|---|---|
| 一句话现象 | 节点没输出，也不知道它在等什么 |
| 核心内容 | `/proc/pid/` 目录里真正有用的九个文件：`status`（`VmRSS`/`Threads`/`SigQ`）、`stat`（第 14/15 字段是用户/内核态时间）、`wchan`（**它正睡在哪个内核函数上**，一眼看出是等锁还是等 IO）、`stack`、`fd/`（句柄泄漏一眼看穿）、`io`、`limits`、`maps`、`task/`；进程状态 `R/S/D/Z/T` 与 **`D` 不可中断睡眠**的含义；`load average` 为什么包含 `D`；`%wa` 与 `steal`（**云主机的 steal 高就是被邻居偷了 CPU**，你这台就是 2 vCPU 的 cgroup）；`ss -tulpn`、`lsof -p`；`strace -f -T -e trace=` 的正确用法与 `-c` 统计 |
| 关键页 | 一个进程"到底在等什么"的判定树：先看状态，再看 `wchan`，再上 `strace` |
| 实验 | ① 制造锁等待、磁盘等待、网络等待三个进程，各用 `wchan` 一句话判死因；② `strace -c` 跑一段 ROS2 节点，看时间花在哪个 syscall；③ 泄漏 fd 到 `EMFILE`，用 `/proc/pid/fd` 数出来 |
| 面试高频 | `D` 状态是什么；load 高但 CPU 空；怎么找 fd 泄漏；strace 对性能的影响 |
| 页数 | 24 |

#### 12 观测（下）：`perf` 与 coredump 与"为什么慢"

| 项 | 内容 |
|---|---|
| 一句话现象 | CPU 100%，但代码里找不到热点 |
| 核心内容 | `perf stat` 五个数：`IPC`、`cache-misses`、`branch-misses`、`context-switches`、`page-faults` —— 先判断是"算得多"还是"等得多"；`perf record -g` + 火焰图的读法（**看宽度不看高度**）；`perf` 权限（`perf_event_paranoid`）与容器里的现实；`coredump` 全流程：`ulimit -c`、`core_pattern`、`coredumpctl`；`gdb` 处理 core 的四个命令（`bt`、`thread apply all bt`、`frame N`、`info locals`）；**attach 活进程**排查死锁（承 CPP 16 的四种死锁形态，这次从内核视角看 `futex`） |
| 关键页 | 火焰图一页 + 同一份程序 `perf stat` 改善前后的五个数对照 |
| 实验 | ① 造一个 cache miss 主导 vs 分支预测主导的两个循环，用 `perf stat` 区分；② 造死锁，`gdb -p` + `thread apply all bt` 定位到两个 `pthread_mutex_lock`；③ 生成 core，离线 `bt` 出崩溃栈 |
| 面试高频 | 怎么定位 CPU 热点；IPC 低说明什么；core 文件怎么产生与使用；死锁现场怎么取证 |
| 页数 | 24 |

### 模块 D · 部署与网络（13–15）

#### 13 shell 与自启：systemd、udev 与环境变量的三个陷阱

| 项 | 内容 |
|---|---|
| 一句话现象 | SSH 里手动跑正常，做成开机自启就 `command not found` |
| 核心内容 | 退出码与 `$?`；`set -e` 在 `if`/`管道`/`&&` 里的失效边界；`pipefail`；`xargs -0` 与 `find -print0`；`systemd` unit 的六个关键字段（`Type`/`ExecStart`/`Restart`/`Environment`/`After`/`WantedBy`）；**systemd 不读 `.bashrc`**，环境变量三条路（`Environment=`、`EnvironmentFile=`、`source setup.bash` 包一层）；`udev` 规则给串口/相机固定名字（`/dev/ttyUSB0` 变 `ttyUSB1` 是机器人第一大部署事故）；日志 `journalctl -u` |
| 关键页 | 「同一个程序，三种启动方式，三套环境变量」三栏对照 |
| 实验 | ① 写 unit 跑一个依赖 `AMENT_PREFIX_PATH` 的程序，故意漏环境变量复现失败再修；② 写 udev 规则给 USB 串口固定 `ttyROBOT`（无 USB 设备时用 `net` 子系统举例并标注） |
| 面试高频 | 开机自启怎么做；为什么 `.bashrc` 不生效；怎么给设备固定名字；`Restart=` 的几种策略 |
| 页数 | 20 |

#### 14 网络：DDS 为什么跨机能通不能通

| 项 | 内容 |
|---|---|
| 一句话现象 | 两台机器 `ros2 topic list` 互相看不见，但 `ping` 通 |
| 核心内容 | socket 生命周期与 `bind/listen/accept`；TCP 三次握手、四次挥手、`TIME_WAIT` 与 `SO_REUSEADDR`；**Nagle + 延迟 ACK 造成的 40 ms 小包延迟**与 `TCP_NODELAY`；UDP 无连接、无重传 —— **QoS 的 `RELIABLE` 是 DDS 自己在 UDP 之上做的重传**（这就是 ROS2 06 讲的底层）；**组播**：`IGMP`、`/proc/net/igmp`、为什么 VPN/容器/云主机常把组播掐掉 → 改 `Discovery Server` 单播；MTU 与分片（**一个 UDP 包超 MTU 就被切片，丢一片整包丢**）；`/proc/net/udp` 的 `drops` 列就是接收缓冲溢出；`SO_RCVBUF` 调大与背压 |
| 关键页 | 「两台机器发现失败」的排查树：组播 → 防火墙 → 网卡多张 → 域 ID(`ROS_DOMAIN_ID`) |
| 实验 | ① 用 `ss` 观察 `TIME_WAIT` 堆积与 `SO_REUSEADDR` 的作用；② 故意不开 `TCP_NODELAY` 量那个 40 ms；③ 发一个 2000 字节 UDP 包看 `IP` 分片计数；④ 禁用组播后切 `ROS_DOMAIN_ID`/Discovery Server 的差别 |
| 面试高频 | TCP 与 UDP 取舍；`TIME_WAIT` 为什么存在；组播怎么工作；为什么 QoS reliable 在无线网上会堵 |
| 页数 | 24 |

#### 15 容器与部署：namespace + cgroup 拼出来的 docker

| 项 | 内容 |
|---|---|
| 一句话现象 | 容器里 `ros2 topic list` 是空的 |
| 核心内容 | 六种 namespace（`pid/mnt/net/ipc/uts/user`）各隔离什么；cgroup v2 的 `cpu.max`/`memory.max`/`pids.max` 与 `cpu.stat` 的 `throttled` 计数（**被限流的证据就在这里**）；`chroot` 与 `pivot_root`；镜像分层与 `--privileged` 的代价；**ROS2 容器化三条必知**：`--ipc=host` 才能用 SHM 传输、`--network=host` 才能用组播、`/dev` 直通 GPU 与串口；`/sys/fs/cgroup` 里读自己的配额（本机 `cpu.max = 200000 100000`，即 2 核） |
| 关键页 | 「容器不是虚拟机」一张图：同一内核，只是换了视野 |
| 实验 | ① 读自身 cgroup 的 `cpu.max`、`memory.max`、`cpu.stat`；② 在 cgroup 里跑满 CPU，看 `nr_throttled` 增长与延迟毛刺的相关性（承 08 讲） |
| 面试高频 | 容器和虚拟机的区别；cgroup 和 namespace 各管什么；为什么 ROS2 容器要 `--network=host`；被限流怎么看出来 |
| 页数 | 20 |

### 模块 E · 收口（16）

#### 16 面试冲刺：三张图，44 题

| 项 | 内容 |
|---|---|
| 核心内容 | 三张"一页打通"的图：① 一次 `ros2 topic pub` 的全链路（从 `publish()` 到对端回调，标出每一层与可能出错的位置）；② 一个进程的全部资源表（fd、内存映射、信号、线程、cgroup）；③ 排障决策树（卡住 / 变慢 / 崩溃 / 通信不通 / 跑不起来 五个入口，各自三步）。44 题速答，每题一句结论 + 一句追问 |
| 关键页 | 三张图各占一整页，可单独打印 |
| 页数 | 18 |

### 附录

- **附录 A · 面试 44 题**（`A-面试44题.md`）—— 按"现象"分组，不按学科分组，因为面试官也是从现象问起的
- 附录 B · 命令速查（按场景组织，不按字母）—— 待逐讲落盘后汇总

---

## 四、与既有课件的咬合点

这张表是本课存在的理由：每一讲都接在别人留下的半句话后面。

| 已有课件 | 讲到了哪 | LearningLinux 接手 |
|---|---|---|
| CPP 04 指针与内存分区 | 栈/堆/全局区在哪 | **03** 那四个区在内核侧长什么样（`/proc/pid/maps`） |
| CPP 15 gdb / ASan | 用户态崩溃、插桩检测 | **06** core 怎么产生、**12** 进程死后的取证 |
| CPP 16 线程与死锁 | 四种死锁形态 | **07** 谁被调度、**12** `futex` 视角的现场 |
| CPP 23 55 µs 抖动 | 量到了，没拆开 | **08** 拆成六个来源，各给一个开关 |
| CPP 17 CMake / ament | 会写 `find_package` | **09** 它在磁盘上找的到底是哪个文件 |
| ROS2 01 入门 | 命令、路径、权限 | 不重复；**11** 直接进 `/proc` |
| ROS2 06 QoS | RELIABLE / BEST_EFFORT 语义 | **14** 它在 UDP 之上怎么重传、为什么无线会堵 |
| ROS2 07 工具链 | `ros2 topic hz` | **00** 一次发布有几个 syscall、**05** 同机为什么走 SHM |

---

## 五、制作规范

1. **每讲必须有真实验**。沿用 `tools/cpp_lab/` 的做法：一个 `l*_*.cpp` 或 shell 脚本，自带打印，`run_all.sh` 一条命令跑完。
2. **页内所有数字来自本机实测**，输出原文进 `OBSERVED.txt`，正文逐字引用，不估算。
3. **测不出的要写"测不出"**。权限不足（`SCHED_FIFO`、`perf`、`systemd`）、平台差异（严格别名、ARM 内存序）、环境限制（云主机 SMI）都要在页内明写并解释原因 —— 这一条在 CPP 附录 A 里已经立过规矩，继续保持。
4. **版式**：`tools/decklib_paper.py`，13.33×7.5，左原理右实测输出。不用图片装饰，用真实终端截图或代码块。
5. **每讲末尾一页"五个坑"** + 一页"动手任务"，任务的标准是**能自己验对错**。

---

## 六、进度

| 讲次 | 状态 |
|---|---|
| 00–16 | 大纲已定，待逐讲制作 |
| 附录 A | ✅ 已完成（`A-面试44题.md`，44 题 + 三个完整案例） |

制作顺序建议：先 01、02（P0 里最基础），再 11、12（最实用），最后 06（最容易被问倒）。08 与 15 需要 cgroup 权限，做的时候先验一次。