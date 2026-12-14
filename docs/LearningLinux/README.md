# LearningLinux — 10 讲 · 核心速成

从零讲到面试，**10 讲，每讲 90 分钟（含实验），共约 15 小时**。

不追求覆盖全，只保证三件事：**天天用的会敲、面试问的会答、出事了能定位**。

**技术基线**：Ubuntu 22.04 / 24.04 · bash 5.x · 内核 6.x · g++ 11+

---

## 一、为什么是这 10 讲

Linux 的知识点能拆出 200 个，但真正决定你干活快慢和面试成败的只有一小块。筛选标准两条，**同时满足才留下**：

1. 面试问到的频率高（`kill -9` 和 `-15` 的区别、`2>&1` 的顺序、`umask` 算出 644）
2. 日常敲错的代价高（权限改错上不了线、`rm` 少个 `ls` 就没了、盘满找不到原因）

按这个标准，**vim 的 30 个快捷键、LVM、RAID、PREEMPT_RT、容器原理都进不了 10 讲** —— 它们是"知道有这回事就行"的东西，用时查一次就会，不值得占你的时间。

### 砍掉了什么，去哪补

| 砍掉 | 处理方式 |
|---|---|
| vim 快捷键 | 第 01 讲附**一页最小操作卡**（进、删、搜、存、退五个动作） |
| `apt` / 源码编译 / `pip` | 第 01 讲附**一页包管理速查** |
| 磁盘分区、LVM、RAID、`fstab` 细节 | 第 07 讲只留"盘满了怎么查"，其余一句带过 |
| 调度器原理、`SCHED_FIFO`、实时调优、`PREEMPT_RT` | 第 05 讲一页 `nice`、第 07 讲一节"周期性卡顿"（`cgroup` 限流） |
| 容器、namespace | 第 07 讲 cgroup 一节提一句，不单独讲 |
| SSH 安全加固、日志审计 | 不讲了，需要时按官方文档做 |
| Shell 高级（`getopts`、数组技巧、awk 函数） | 第 04 讲只留够用的，其余 `man` |

### 10 讲怎么排序

```
01 认识 Linux            五个 Windows 习惯 + 命令三段 + 一条命令的旅程
02 文件、inode 与权限    硬/软链接、九个位、umask、sudo（面试最高频）
03 文本处理与管道        grep / sed / awk + 重定向（日常最值钱）
04 Shell 脚本            能自动化，才算真会 Linux
05 进程与信号            ps / 状态 / kill / 作业控制
06 服务、定时与环境      部署三件套：systemd + cron + 环境变量
07 两个急救入口          连不上 / 盘满了（现场最常用的两条）
08 内核视角              fork / fd / epoll / 虚拟内存（面试深度全在这）
09 编译链接与动态库      undefined symbol 的六种成因
10 排障与面试收口        四入口决策树 + 三张图 + 44 题映射
```

前 7 讲是"能用"，第 8、9 讲是"能讲清为什么"，第 10 讲把两者缝成面试答案。

---

## 二、时间预算

| 你有多少时间 | 读哪些 | 到什么程度 |
|---|---|---|
| **6 小时**（明天就面） | 02 03 05 07 + 第 10 讲的决策树 + 附录 A | 高频题能答，现场问题能说清第一步 |
| **15 小时**（完整） | 全部 10 讲，每讲配实验 | 独立配机器、写脚本、排故障、讲原理 |

每讲 **60 分钟正文 + 30 分钟实验**。实验不能跳 —— 这一门课的价值有一半在"你亲手把盘搞满、把 fd 耗光、把链接搞坏"。

---

## 三、逐讲规划

### 01 认识 Linux：从 Windows 过来（22 页）✅

- **讲什么**：Linux 是内核、发行版只是外壳；桌面版与服务器版两副面孔（本课按服务器讲）；**三层结构**：终端 → Shell → 内核 → 硬件，以及 Windows 的对应（cmd/PowerShell/资源管理器）；**五个要换掉的 Windows 习惯**：① 盘符 → 一棵树（挂载点）② 双击 .exe → x 位 + `./` ③ 注册表 → `/etc` 文本 ④ 任务管理器 → `ps`/`top`/`kill` ⑤ 安装向导 → `apt`；命令只有三段（命令/选项/参数）与 `-lh` 合并；一条命令的六步旅程（解析 → 查 PATH → fork → exec → wait）；两种"跑不起来"（`Permission denied` vs `command not found`）；帮助怎么查（`man` 分节、`--help`、`TAB`、`Ctrl-R`）；附 vim 最小操作卡
- **实验**：① `ls -li` 看硬/软链接的 inode，`rm` 源文件看差别 ② 不加 x 位执行脚本 → 加 x 位 → 去掉 `./`，三种报错对照 ③ 造一次 CRLF 事故（`bad interpreter`）再修好 ④ `type -a` 找同名命令
- **面试**：`kill -9` 与 `-15` 之后的报错分层、Shell 与内核的分工、`command not found` 的两种原因、`PATH` 里为什么没有当前目录

### 02 文件、inode 与权限（28 页）

- **讲什么**：**一切皆文件**（`/proc` 里读内核）；**文件名只是目录里的一条映射，文件体在 inode 上**；`ls -i`、硬链接与软链接、删掉源文件后两者的不同表现、软链接失效；`ls -l` 逐列读；`ls -l` 那九个位怎么断；**`rwx` 对文件和对目录含义完全不同**（目录 `x` 是能进去、`r` 是能列名字、`w` 是能增删条目）；`chmod` 数字法与符号法；`umask` 是"扣掉"（文件 `666-umask`、目录 `777-umask`）；`chown`/`chgrp`；三个特殊位：**SUID**（`passwd` 为什么普通人能改密码）、**SGID**（目录继承组）、**sticky**（`/tmp` 为什么删不掉别人的文件）；`/etc/passwd`、`/etc/shadow`、`/etc/group`；`useradd`/`usermod`/`passwd`/`id`/`groups`；**`sudo` 与 `su` 的区别**、`visudo`、`sudo -l`；ACL 一页（多人协作）
- **实验**：① 组共享目录（`chmod 2775` + `umask 002`），验证同组能改、外人不能；② 演示 sticky；③ `sudo -l` 看自己能干什么；④ 用 `setfacl` 单独给一个用户开权限
- **面试**：`755` 与 `644` 分别给谁什么；`umask 022` 下新建文件是多少（**要能当场算出 644**）；SUID 的风险；`sudo` 与 `su` 区别（**超高频**）；为什么不该长期用 root

### 03 文本处理与管道（28 页）

- **讲什么**：**这一讲是整门课最值钱的**。fd 0/1/2 三兄弟；`>` `>>` `2>` `2>&1` `&>`；**顺序有意义**：`cmd > f 2>&1` 与 `cmd 2>&1 > f` 结果相反；`<`、heredoc、`tee`、`/dev/null`；管道两侧在子 Shell 里跑（**变量不回流**）；命令替换 `$()`；**引号三态**（`''` 原样、`""` 认变量、不加会分词 + glob）；`less`（`/` 搜、`F` 跟日志）、`tail -f`、`wc -l`；**grep**（`-i -r -n -v -c -o -E -A/-B/-C --include`、BRE 与 ERE）；**sed**（`s///g`、`-i.bak`、地址范围、`\1`）；**awk**（`$1`/`$NF`、`-F`、`NR`/`NF`、`模式{动作}`、`END{sum}`）；`sort -k -n -r -u`、`uniq -c`（**必须先 sort**）、`cut`、`tr`、`xargs -0 -n -P`
- **实验**：造 1 万行假日志，四问：① TOP10 IP；② 按小时聚合；③ 5xx 的 URL 去重计数；④ 错误率一行算出来。再用两种 `2>&1` 顺序对比日志
- **面试**：`2>&1` 什么顺序（**几乎必问**）、为什么 `while read` 的变量出了管道就没了、`sort | uniq -c | sort -rn` 为什么是标准三连、10 G 日志怎么查（**考流式意识**）

### 04 Shell 脚本（26 页）

- **讲什么**：shebang 与三种执行方式（`bash x.sh` / `./x.sh` 要 `chmod +x` / `source` **在当前 Shell 跑**）；变量（等号两边不能有空格）与参数展开（`${v:-默认}` `${#v}` `${v%.*}`）；条件：`[ ]` 与 `[[ ]]` 的差别（后者支持 `&&`、模式匹配、不分词）、文件/数值/字符串测试；`if`/`case`；循环 `for`/`while read -r`/`until`；函数与 `local`；位置参数 `$@` `$*` `$#` `$?` `shift`；**`set -euo pipefail` 逐个拆**（`-e` 在 `if`/`&&`/管道/命令替换里的失效边界）；`trap` 清理、`mktemp`、日志函数；`shellcheck`
- **实验**：写"批量改名并归档"脚本（含空格文件名、跳过非目标、打印进度）；再写"日志日报"脚本，用 `shellcheck` 挑出问题并逐条修
- **面试**：`$@` 与 `$*` 区别、`[ ]` 与 `[[ ]]` 区别、`source` 与 `bash` 区别、`set -e` 有什么坑

### 05 进程与信号（26 页）

- **讲什么**：程序/进程/线程；`PID`/`PPID`/`PGID`；`ps aux` 与 `ps -ef` 逐列（`VSZ` 与 `RSS` 差在哪）；状态 `R`/`S`/**`D`（kill 不动的那种）**/`Z`/`T`；`top`/`htop`；**`load average` 要和核数比，且含 `D`**；`nice`/`renice`（**只是权重，给不了实时**）；前台后台、`jobs`/`fg`/`bg`；**`Ctrl-C`（INT）/`Ctrl-Z`（TSTP 暂停不是杀）/`Ctrl-\`（QUIT 带 core）**；信号表；**`TERM` 与 `KILL` 的区别**（前者可捕获可清理，后者内核直接抹掉）；`killall`/`pkill -f`/`kill -0`；`nohup` 与 `disown`（关终端为什么死：`SIGHUP`）；**Ctrl-C 发给整个前台进程组**；`/proc/<pid>/` 初识（`status`/`stat`/`wchan`/`fd/`）
- **实验**：① 造 `Z` 与 `D`，用 `ps -o pid,stat,wchan,cmd` 认出来；② `sleep 300` → `Ctrl-Z` → `jobs` → `bg`/`fg`；③ 写一个捕获 `TERM` 打印"正在清理"的程序，分别用 `TERM` 与 `KILL` 验证；④ `nohup` 后关终端再回来看还在不在
- **面试**：`kill -9` 与 `-15` 区别（**必问**）、`D` 状态是什么、`Ctrl-Z` 之后程序去哪了、load 高但 CPU 闲、僵尸怎么处理

### 06 服务、定时与环境（24 页）

- **讲什么**：systemd 是 1 号进程；`systemctl` 六命令；**`enable` 与 `start` 是两件事**；手写 unit 三节（`Type`/`ExecStart`/`Restart`/`RestartSec`/`User`/`Environment`/`WantedBy`）；**改完必须 `daemon-reload`**；`journalctl -u -f --since`；`cron` 五段式、`@reboot`、**cron 是最小环境**；**环境变量四问**：`export` 做了什么、四种 Shell 各读哪个文件、`.bash_profile` 与 `.bashrc` 谁读、`ssh host "cmd"` 为什么不读 `.bashrc`；**systemd 不读 `.bashrc`** 的三条解法
- **实验**：① 写 unit 每分钟写一行日志，`enable --now` 后用 `status` 与 `journalctl -u` 确认；② `kill -9` 它，看 `Restart` 拉起与 `RestartSec` 生效；③ 把程序改成依赖一个环境变量，故意不配，复现失败再修
- **面试**：`enable` 与 `start` 区别（**必问**）、服务起不来怎么查（`status` → `journalctl -u` → 手跑 `ExecStart`）、`.bashrc` 与 `.bash_profile` 区别（**超高频**）、cron 不执行为什么

### 07 两个急救入口：连不上 / 盘满了（24 页）

- **讲什么**：**网络四步**：`ping`（ICMP 通不通）→ `nc -zv`（端口开不开）→ `curl -v`（应用层说了什么）→ `tcpdump`（线上到底有没有包）；`ip addr`/`ip route`；`ss -tulpn` 逐列、`lsof -i:8080`；**`0.0.0.0:80` 与 `127.0.0.1:80` 的区别**（"外面连不上"第一名原因）；DNS（`/etc/hosts` 优先于 DNS）、`dig`；`ufw` 三条；`TIME_WAIT`；**Nagle + 延迟 ACK 的 40 ms**；UDP 组播发现失败、超 MTU 分片、`/proc/net/udp` 的 `drops`；**磁盘**：`df -h` 与 `du -sh` 为什么对不上、**`df -i` 看 inode 耗尽**、**`lsof | grep deleted` 看被删但被占住的文件**、`write` 只进 page cache、`fsync` 的代价、`dd` 加 `oflag=direct` 才准；`fstab` 写错开不了机（`nofail`）；**周期性卡顿看 cgroup**：`cpu.max` 用完被压到窗口结束、`cpu.stat` 的 `nr_throttled` 是证据
- **实验**：① 服务只听 `127.0.0.1`，从另一网卡访问失败，改 `0.0.0.0` 就好；② `ss -tulpn` 找占着 8080 的进程并 kill；③ `tcpdump` 抓一次 `curl`，看到握手与明文；④ 造 10 万小文件吃满 inode；⑤ `rm` 大文件但保持进程持有 fd，证明 `df` 不降；⑥ 写 200 MB 量 `write` 与 `fsync` 的差距
- **面试**：服务连不上怎么排（**按四步答**）、`0.0.0.0` 与 `127.0.0.1`、**磁盘满了两层答案**（inode + deleted）、`TIME_WAIT`、40 ms 从哪来

### 08 内核视角：进程、fd 与内存（28 页）

- **讲什么**：`fork` 三种返回值；**写时复制**（共享页、谁写谁复制）；`exec` 替换地址空间（**`fork` + `exec` 才等于启动程序**）；`wait` 回收、僵尸与孤儿；**一次 `ls` 的完整生命周期**；`fd` 三级结构（fd 表 → 打开文件描述 → inode）、**`fork` 后父子共享偏移**、`dup2`；`ulimit -n` 与 `EMFILE`；阻塞/非阻塞/`EAGAIN`；`select` 的 1024 天花板 → `epoll` 三 syscall；**LT 与 ET**（ET 必须非阻塞且读到 `EAGAIN`，否则假死）；`EINTR`；虚拟地址布局（对 `/proc/<pid>/maps` 逐行）；**缺页 minor/major**（微秒 vs 毫秒）；`malloc` 两条路（**小块 `brk`、大块 `mmap`，阈值 128 KB**）、线程栈 8 MB；`/dev/shm` 与 `mlockall`；**OOM 按 `oom_score` 挑人**、退出码 137；VSS/RSS/PSS/USS
- **实验**：① 三级 `fork` 链 + `pstree -p` 对照，故意不 `wait` 造僵尸；② `malloc` 1 KB 与 1 MB 各 1000 次，`pmap -x` 看 brk 与 mmap 段变化；③ `mmap` 1 GB 不写证明 RSS 不涨，再逐页写量 fault；④ 阻塞 server 被第二个客户端卡死 → 改 `epoll` LT → 改 ET 少读一次看假死
- **面试**：`fork` 返回值、COW 省了什么、`fork` 与 `exec` 各做什么（**必问**）、`epoll` 比 `select` 快在哪（**三点都要说**）、LT 与 ET、虚拟内存解决什么、RSS 与 VSZ、`malloc` 何时 `mmap`、缺页代价、OOM 怎么挑人

### 09 编译链接与动态库（24 页）

- **讲什么**：四步（预处理/编译/汇编/链接）；`.o` → `.a`（代码抄进可执行文件）vs `.so`（只留 `NEEDED`）；**`ld.so` 搜索顺序**：`DT_RPATH`（无 `RUNPATH` 时）→ `LD_LIBRARY_PATH` → `DT_RUNPATH` → `/etc/ld.so.cache` → `/lib`、`/usr/lib`；**`RPATH` 与 `RUNPATH` 优先级不同**（CMake 时代第一大坑）；`ldd` 其实是"运行程序"→ 改用 `readelf -d`/`objdump -p`；**`undefined symbol` 六成因**（`-fvisibility=hidden`、名字改编、静态库顺序、`dlopen` 的 `RTLD_LOCAL`、内联命名空间、ABI 断链）；`nm -D` 与 `LD_DEBUG=libs,symbols`；`GLIBCXX_3.4.x not found` 的本质与三个解法；`LD_PRELOAD` + `dlsym(RTLD_NEXT)`；`$ORIGIN`
- **实验**：① 造一个 `undefined symbol`，用 `nm -D` → `readelf -d` → `LD_DEBUG` 三步定位；② `LD_PRELOAD` 劫持 `malloc` 统计分配次数；③ 用 `$ORIGIN` 让程序在任意目录都能跑
- **面试**：静态库与动态库取舍、**`LD_LIBRARY_PATH` 之后找哪（要能背顺序）**、`undefined symbol` 是哪个阶段的错、ABI 与 API 区别、`$ORIGIN` 干什么

### 10 排障与面试收口（26 页）

- **讲什么**：**四入口决策树**（卡住 / 变慢 / 崩溃 / 起不来，各自三步）。卡住：`ps -o stat,wchan` → `strace -p` → `gdb -p` + `thread apply all bt`；变慢：`perf stat` 五个数分"算得多/等得多" → `perf record -g` 火焰图（**看宽度不看高度**）；崩溃：core 三开关（`ulimit -c`、`core_pattern`、`coredumpctl`）→ `bt` → `frame` → `info locals`；起不来：`readelf -d` / 环境变量 / 权限 / 端口占用。**三张一页图**：一次执行的全链路、一个进程的全部资源表、排障决策树。**44 题映射表**（哪题在哪讲）。三个完整案例。**面试四段式**：现象 → 怀疑哪层 → 用什么验证 → 改哪个开关
- **实验**：① 制造锁等待、磁盘等待、网络等待三个进程，各用 `wchan` 一句话判死因；② 造死锁用 `gdb -p` + `thread apply all bt` 定位；③ 两个循环（一个 cache miss 主导、一个分支预测主导）用 `perf stat` 区分；④ 生成 core 离线出栈
- **面试**：这一讲本身就是答案模板。"讲一次排查经历"直接套案例

---

## 四、覆盖检查

10 讲砍掉了很多东西，但**附录 A 的 44 题全部落在 10 讲之内**，没有一题无家可归：

| 题号 | 归到 |
|---|---|
| 1–5（进程与僵尸） | 05 / 08 |
| 6–12（fd 与 IO） | 08 |
| 13–19（内存） | 08（20–22 的持久化归 07） |
| 20–23（落盘） | 07 |
| 24–30（CPU 与调度） | 05（`nice`、load）/ 07（cgroup 限流） |
| 31–35（链接） | 09 |
| 36–40（网络） | 07 |
| 41–44（工具） | 10 |

---

## 五、制作规范

1. 每讲配一个能一条命令跑完的实验（`labs/lNN/`），输出可对照。
2. 页内数字全部本机实测，输出原文进 `OBSERVED.txt`，正文逐字引用。
3. **测不出的写"测不出"**：容器里没权限（`systemd` 的 `enable`、`mount`、`perf`）、云主机的 `SMI` 与 `steal`，都要明写并说原因。
4. 版式 `tools/decklib_paper.py`，13.33×7.5，左原理右终端输出。
5. 每讲末尾一页"五个坑" + 一页"动手任务"，任务要能自己验对错。
6. **每讲必须有三种对照**：一张**生活类比图**（盘符 vs 一棵树、双击 vs x 位）、一张 **Windows 对照表**、一页**本机真实终端输出**。三者缺一，这一讲算没写完。
7. **每页一个视觉主体**：一页只讲一件事，图/表/框占了版面的一半以上，正文不超过 4 行。
8. **图用 pptx 形状画，不用 AI 生图**：技术图错一个箭头就会误导，宁可朴素也要准。

---

## 六、进度

| 讲次 | 页数 | 状态 |
|---|---|---|
| 01 认识 Linux：五个习惯 | 22 | ✅ 已完成 |
| 02 文件、inode 与权限 | 28 | 待做 |
| 03 文本处理与管道 | 28 | 待做 |
| 04 Shell 脚本 | 26 | 待做 |
| 05 进程与信号 | 26 | 待做 |
| 06 服务、定时与环境 | 24 | 待做 |
| 07 两个急救入口 | 24 | 待做 |
| 08 内核视角 | 28 | 待做 |
| 09 编译链接与动态库 | 24 | 待做 |
| 10 排障与面试收口 | 26 | 待做 |
| **合计** | **256** | |
| 附录 A 面试 44 题 | — | ✅ |
