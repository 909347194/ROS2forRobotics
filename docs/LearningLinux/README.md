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
01 认识 Linux            内核/发行版/shell 三个名词 + 五层结构 + 文件树 + 命令执行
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

### 01 认识 Linux：内核、文件树与命令执行（26 页）✅

组织方式是**教材式**：先定义、再分层、再逐层展开、最后排错。Windows 只作页脚的类比注记，不占版面骨架。

- **§1 定义与分层（p4–p6）**：Linux 严格说只是内核；GNU 用户空间是另一层；发行版 = 内核 + 工具 + 包管理 + 补丁策略。**五层结构**（应用 → Shell → 系统调用 → 内核 → 硬件）与"报错来自哪一层"的判据：`bash:` 开头是 Shell 在说，其余多是内核在说。内核只干五件事：调度、内存、VFS、网络、驱动；不认命令名、不认后缀、不给提示符
- **§2 文件系统（p7–p10）**：只有一个根的命名空间与**挂载**的三件事；`df -h` 看根在哪；FHS 十二行表；路径四种写法与三条硬规则（正斜杠、大小写、空格引号）；`ls -l` 逐列拆解 + 七个类型字符 + 九位三组
- **§3 命令执行（p11–p15）**：命令三段结构与短/长选项；`man` 八节与 `--help`、`TAB`、`Ctrl-R`；**六步执行链**（分词 → 展开 → 定内建/路径 → fork → exec → wait）＋ 实测 `$$` 证明子进程换 pid 而父进程不变；**内建 vs 外部**（`type -a ls` 两份路径、`type -a echo` 一份内建两份路径），以及为什么 `cd` 只能是内建；`PATH` 有序白名单、为什么不含当前目录、临时与永久两种加法
- **§4 权限与配置（p16–p21）**：九位与数字法（755/644/600/777）；`chmod +x` 前后 `ls -l` 只差一位；**脚本四种执行方式**与 `source` 的实质（同一进程，实测 `X=99` 留与不留）；三种"跑不起来"分三层（`command not found` / `Permission denied` / `bad interpreter`）；`/etc` 文本配置与改配置四步（备份 → 改 → 验语法 → reload）；`apt`/`dpkg` 与 `update ≠ upgrade`；环境变量五个与 uid 身份
- **收口**：18 条命令总表、五个坑（CRLF、空格、大小写、忘 `./`、`rm` 无回收站）、四个可自验的动手任务
- **实验**：① 画出本机五层（`uname -sr`/`bash --version`/`df -h /`）② 制造并修好三种报错 ③ 用 `bash` 与 `source` 证明变量留不留 ④ `type -a` 找同名命令
- **面试**：内核与发行版的区别、Shell 与内核的分工、`command not found` 与 `No such file` 的差别、`PATH` 里为什么没有当前目录、`source` 与 `bash` 的差别

### 02 文件、inode 与权限（29 页）✅

同样是**教材式**：先把"一个文件其实是三样东西"拆开，再讲谁能动它，最后讲"你是谁"。

- **§1 一切皆文件与 inode（p4–p10）**：**名字、inode、数据块三者分离**——名字只是目录里的一条映射，`inode` 存元数据，内容在数据块；`stat` 逐行读（`Inode`/`Links`/`Blocks`/三个时间戳各自什么时候变）；**目录也是一个文件**，内容是"名字 → inode"的表，`.` 与 `..` 是两条真实记录，`Links = 2 + 子目录数`（实测 2 与 3）；**硬链接**是同一 inode 的第二个名字（`Links` 2→1，删一个仍能读），不能跨文件系统（`Invalid cross-device link`）、不能给目录做（`Operation not permitted`）；**软链接**是只存路径字符串的小文件（类型 `l`、权限恒 `rwxrwxrwx`、相对路径**按链接所在目录**解析，实测同一条链接换个目录就 `No such file`）；**删了空间不释放**——`rm` 只减名字，fd 还捏着 inode，`/proc/PID/fd` 里能看到 `(deleted)`；**size ≠ 占用**——`truncate -s 1G` 长度 1 G、块数 0、`du` 0，`df -i` 说明 inode 也会用光
- **§2 权限位（p11–p19）**：九位逐位拆（**目录的 `r` 是能列名字、`x` 是能进去、`w` 是能改名单**，三件事互不替代）；**三类人短路判定**（命中属主就只看 `u`，不是并集）；`chmod` 数字法与符号法（`+x` 只动一位，`X` 大写只给目录）；**`umask` 是按位与取反**（`666 & ~022 = 644`），减法算错就出 633 这种不存在的值；**目录权限实战**：`chmod 644` 后 `ls` 能列名字、`ls -l` 与 `cd` 全 `Permission denied`，`666` 有 `w` 没 `x` 连文件都建不了；**SUID**（`chmod 4755` + `chown root` 后 `ruid=1234 euid=0`，`passwd` 就靠它）；**SGID**（目录新建文件继承属组）与 **sticky**（`/tmp` 双用户实测删不掉别人的文件）；**`sudo` 与 `su` 的五列对比**（密码是谁的、粒度、日志、环境变量）；**五步排错**：我是谁 → 目标是什么 → `namei -l` 逐级看 `x` → 目录有没有 `x` → ACL/`chattr`/只读挂载
- **§3 用户与组（p20–p23）**：`/etc/passwd` 七字段逐列（`uid` 才是权限判据）；**`uid`/`euid`/`groups` 三个身份字段**——判权限的是进程的 `euid`，所以 `sudo` 之后能干 root 的事，而容器里 `uid=0` 干不了是因为缺 capability；加用户六条命令（`useradd -m` → 核对 750 → `usermod -aG` → `chpasswd` → `passwd -S` → `chage -l`）；`/etc/shadow` 640 拿不到哈希；**ACL 一页**（`mask` 是上限、默认 ACL 只对目录）。**本机限制如实标注**：这台云主机 `apt` 没有 `acl` 安装候选，`getfacl`/`setfacl` 跑不了，该页只讲语义与命令、不给假输出
- **§4 收口（p24–p28）**：**权限总表**（普通文件/目录/软链接/SUID/SGID/sticky/umask/ACL 八个对象一套判据）；**命令总表 22 条**；**五个坑**（`chmod -R 777`、"删了盘还满"、"1 G 却占 0"、"能 ls 不能 cd"、"属组总是错的"）；**四个可自验任务**；一页说清"会什么、还不会什么"
- **实验（全部本机真跑，`/tmp/lx03`）**：① `stat`/`ln`/`rm` 看 `Links` 与 inode 不变；② 造跨设备硬链接与悬空软链接各一次；③ 开 fd 后 `rm`，在 `/proc/PID/fd` 看到 `(deleted)`；④ `truncate -s 1G` 对比 `ls -l`/`ls -ls`/`du`；⑤ `chmod 644` 目录后试 `ls`/`ls -l`/`cd`；⑥ 编译打印 `getuid/geteuid` 的程序，加 `4755` 前后对比；⑦ `2777` 目录验证组继承；⑧ 双用户验证 sticky；⑨ `namei -l` 定位卡在哪一级；⑩ `useradd`/`usermod`/`passwd -S`/`chage -l` 走一遍
- **面试**：inode 里有没有文件名、硬链接与软链接的五点区别、`umask 022` 下新文件是多少（**要能当场算出 644**）、目录的 `r` 与 `x` 为什么是两件事、SUID 为什么是风险点、sticky 解决什么、`sudo` 与 `su` 区别（**超高频**）、`Permission denied` 怎么一步步定位

### 03 文本处理与管道（28 页）✅

教材式，四节：**数据怎么流 → 怎么处理 → 怎么不写错 → 怎么串成一句话**。全部输出来自 `/tmp/lx04` 的 1 万行日志（10000 行、12 个 IP、8 个 URL、799 个 5xx）。

- **§1 重定向与管道（p4–p9）**：**重定向改的是 fd 表，不是命令**——`ls -l /proc/self/fd` 实测 `0 -> /dev/null`、`1 -> b.txt`、`2 -> 外层日志`，三格各指一边；`>` 截断、`>>` 追加、`: > f` 清空但**保留 inode**（实测 524872 不变）；**`2>&1` 的顺序**：`ls /nope > o 2>&1` 文件 53 字节，`ls /nope 2>&1 > o` 屏幕有错、**文件 0 字节**——因为 `2>&1` 复制的是"1 当前的目标"而不是"永远等于 1"；`&> f`、`tee`、`/dev/null`、heredoc 四种收口；**管道两侧各是一个子 shell**：`BASHPID` 从 737 变 760，但 `$$` 还是 737（`$$` 是启动时的 pid，子 shell 不更新，所以**判断子 shell 只能用 `$BASHPID`**）；**变量不回流**：`v=1` 在管道里赋值后仍是 `v=1`，三种解法实测——`shopt -s lastpipe` 得 `w=y`、`< <(echo zz)` 得 `z=zz`
- **§2 文本三件套（p10–p18）**：**grep 只有四件事**（选行/反选/数数/上下文），`-c` 503、`-v` 993、`-o` 抠 URL、`-m1 -A2` 看上下文；**BRE 与 ERE**：`grep '500|502'` 得 **0**、`grep -E` 得 **719**，`\|` `\+` `\( \)` 才是元字符；**TOP IP 四段管道** `awk → sort → uniq -c → sort -rn` 实测 874/857/844；**uniq 只认相邻**：不 sort 得 `1 a 1 b`，sort 后得 `2 b`；`sort -t' ' -k7 -n -r` 拿到最慢请求 3.188s；**sed** 的 `s///` 加不加 `g`（`OK 200 200` vs `OK OK OK`）、`\1` 反向引用、`-n '2,3p'`、`-i.bak` 原地改、`-e` 串多条；**awk 模型**（`$1/$NF/NR/NF`、模式+动作+END），一趟扫出 `5xx=799 占比=7.99%`、`avg=0.2396 s`、按 URL 与按小时两组分布；**cut 与 tr 的坑**：连续空格被当一个分隔符（`-f2` 是空字符串），`tr -s ' '` 才对；CRLF 用 `cat -A` 看成 `^M$`，`tr -d '\r'` 修
- **§3 引号与效率（p19–p23）**：**xargs 与空格**——`find | xargs ls` 把 `a b.txt` 拆成两个参数（一半文件没处理），`-print0` 配 `-0` 才对；**引号三态**（单引号原样、双引号只展开变量、不加引号还分词与 glob，实测 `2 行` vs `1 行`）；**命令替换** `$()` 可嵌套、反引号要 `\``、`$(< f)` 不 fork、`wc -l < f` 只出数字；**流式读**：22 万行全扫 0.018s，`grep -m1` 0.001s（**18 倍**），`yes` 单跑永不结束但 `yes | head -3` 秒回（SIGPIPE）；**管道排错**：每段后面接 `wc -l`，10 万 → 12 → 5 一眼看出哪一段收敛
- **§4 收口（p24–p27）**：命令总表 24 条、五个坑（`2>&1` 顺序、子 shell 赋值、uniq 相邻、cut 空格、xargs 空格）、四个可自验任务、一页说清"会什么、还不会什么"
- **实验（全部本机真跑，`/tmp/lx04`）**：① 造 1 万行日志并验四个数；② 把 `2>&1` 写反一次；③ 证明变量不回流；④ 踩一次空格文件名的坑
- **面试**：`2>&1` 什么顺序（**必问**）、为什么 `while read` 的变量出了管道就没了、`sort | uniq -c | sort -rn` 为什么是标准三连、10 G 日志怎么查（**考流式意识**）、`\|` 与 `|` 的区别

### 04 Shell 脚本（26 页）✅

教材式，四节：**脚本骨架 → 出错会不会停 → 三个能上生产的小脚本 → 收口**。全部输出来自 `/tmp/lx05`（bash 5.1.16 逐条真跑）。

- **§1 脚本骨架（p4–p9）**：**三种跑法三个进程号**——当前 shell `BASHPID=2413`、`bash hello.sh` 得 2416、`chmod +x` 后 `./hello.sh` 得 2419、`source` **还是 2413**（不开子进程），没 `x` 位时 `./x.sh` 直接 `Permission denied`；**变量**：`v = 1` 报 `v: command not found`（空格让赋值变成"前缀变量+执行命令"），`${v:-默认}` `${#v}` `${v##*/}` `${v%.*}` 四件套；**`$@` 与 `$*`**：`set -- "a b" c` 下 `"$@"` 给 `[a b] [c]` 两行、`"$*"` 给 `[a b c]` 一行；**`[ ]` 与 `[[ ]]`**：`[ -n $v ]` 报 `binary operator expected`、`[ 1 = 1 && 2 = 2 ]` 报 `missing ']'`，`[[ ]]` 全通过（它是关键字，`[` 是 `/usr/bin/[`）；**case 是 glob 不是正则**；**`while IFS= read -r` 三段各有原因**：不加 `-r` 把 `a\b` 吃成 `ab`，不写 `IFS=` 丢首尾空格，`IFS='='` 还能切字段
- **§2 出错会停吗（p10–p16）**：**`set -e` 十条边界，六停四停**——`false` 停、`||`/`if`/`&&`/`!` 包住不停、`false | true` 不停、`(false)` 与函数里失败**照样停**；**一处纠偏**：网上流传"命令替换里的失败不触发 `set -e`"，实测 `x=$(false)` **会停**（退出码 1），`echo "$(false)"` 不停，**`local x=$(false)` 不停（local 返回码恒 0，把失败吞了）**——这是最危险的一行；`false | true` 得 0、`set -o pipefail` 后得 1；`set -u` 遇未定义变量即报 `unbound variable` 退出 1，`${VAR:-默认}` 可兜；**`trap`**：`trap 'exit 143' TERM` + `trap 'rm -f $tmp' EXIT` 实测输出 `[TERM]` 后接 `[EXIT] 清理`、退出码 143，**后台进程默认忽略 SIGINT**（`kill -INT` 没反应，跑完 5 秒才清理）；**`mktemp`** 给 `/tmp/tmp.hMuzr1dv4c` 且权限 `-rw-------`（`-d` 是 700），原子性来自 `O_CREAT|O_EXCL`；**`getopts ":vf:h"`** 三种输入分流（`-x` 未知参数、`-f` 缺参数、剩余参数 `a1 a2`）；**函数与 local**：不加 `local` 变量漏到全局，`return 3` 只是退出码；**一行赋值写错能让 bash 段错误**——`g(){ v=被 g 改了; }` 被解析成"临时变量 v=被 + 执行命令 g"，自我递归 → `Segmentation fault`、退出码 **139**，加引号即好
- **§3 三个小脚本（p17–p21）**：**批量改名**——`for f in $(ls *.txt)` 把 3 个文件拆成 7 段，`for f in *.txt` 不拆；`mv -- "$f" "${f// /_}"` 加 `--` 防 `-` 开头，`c.txt` 会报 `same file`（要提前判 `[ "$f" != "$new" ]`）；**日志日报**——15 行脚本，输出 `总请求 10000 / 5xx 799 (7.99%) / TOP IP 874 203.0.113.140 / 最慢 3.188s`，不存在的路径给 `退出码=1`；**健康检查**——`curl -w '%{http_code}'` + `--max-time` + `|| code=000` + 重试，服务在 `第 1 次: HTTP 200 OK`、服务停 `重试 2 次仍失败 退出码=1`（第一版写成 `|| echo 000` 得 `000000`，实测踩过）；**并行** `xargs -P`：`-P1` 4.033s、`-P4` 1.018s；**调试四件套**：`bash -n` 报 `syntax error` 退出 2 且一行不执行、`bash -x` 配 `PS4='+ [${LINENO}] '` 看行号、**`shellcheck`（`pip install shellcheck-py` 装到 0.11.0）**对 `lint.sh` 报 SC2070/SC2086/SC2045/SC2035/SC2164、退出 1，而 `report.sh` 与 `health.sh` **零告警**
- **§4 收口（p22–p26）**：命令与语法总表 24 条、六个坑（空格赋值、`[ ]` 分词、`local` 吞异常、后台 SIGINT、`$(ls)` 拆词、赋值段错误）、四个可自验任务、一页说清"会什么、还不会什么"
- **实验（全部本机真跑，`/tmp/lx05`）**：① 十条 `set -e` 各写一个脚本逐条跑；② `mktemp` + `trap` 后 `kill -TERM` 看清理；③ 改名脚本先空跑；④ `shellcheck` 修掉自己的 SC2086
- **面试**：`$@` 与 `$*`（**必问**）、`[ ]` 与 `[[ ]]`、`source` 与 `bash` 的进程差别、`set -e` 有什么坑（能说出六停四停就是加分）、`trap` 用来干什么、`local` 不写会怎样

### 05 进程与信号（26 页）✅

教材式，四节：**进程是什么 → 信号 → 看进程的工具 → 收口**。全部输出来自 `/tmp/lx06`（Ubuntu 22.04.5 / 内核 6.6.95 / **PID 1 是 dumb-init** / 2 核，逐条真跑）。

- **§1 进程是什么（p4–p9）**：**进程 = 运行中的程序 + 一个 PID + 一个 PPID**——`bash -c` 实测 `我的 pid=1508`、`PPID=1507`，`sleep` 子进程 `1510 PPID 1508`，`--forest` 画出 `1506→1507→1512` 三层；**六种状态只有 R/S/T/Z 能亲手造**（`yes`→R、`sleep`→S、`kill -STOP`→T、父不 `wait`→`Z <defunct>`；**D 造不出**，本机 overlay 写什么都立刻返回，如实标注"不给假图"），全量分布 `21 S / 12 Sl / 7 R`；**fork/exec/wait 三步**——`fe.c` 输出 `父 1544 / 子 1545（ppid 1544）/ exec 后仍是 1545 / wait 到退出码 0`（**exec 换程序不换 PID**），`nobuf.c` 因 fork 前没 `fflush` 把同一行**打了两遍**（缓冲区被复制）；**敲一条命令的四件事**（解析→fork→exec→wait），`bash -c 'exec echo hi; echo 不打印'` 实测后一行没跑（**exec 成功不返回**），`ls /nope` 后 `$?=2` 说明 `$?` 是**父进程 wait 到的退出码**；**nice 是权重不是实时**——`top` 里 nice 0 → `PR 20`、nice 10 → `PR 30`（**PR = 20 + NI**），`renice -n 19` 自己成功但 `ps` 显示 `PRI 19−NI` 方向相反，`nice -n -5` 报 `Permission denied` **退出码仍是 0**；**作业控制**：`jobs` 得 `[1]+ Running`、`disown` 后账本空、`nohup ... &` 之后子进程 `PPID=1`
- **§2 信号（p10–p16）**：`kill -l` 共 **64 个信号 13 行**；**退出码 = 128 + 信号号**——同一个 `sleep` 实测 TERM→**143**、KILL→**137**、HUP→**129**、INT→**130**、QUIT→**131**；**一处纠偏**：不开 `set -m` 时对后台进程 `kill -INT` **退出码是 0**（非交互 shell 的后台进程默认忽略 INT/QUIT，与 04 讲 trap 页同一个坑），要复现 Ctrl-C 效果必须 `set -m`；**TERM 与 KILL 的差别只有一个：能不能拦**——自己注册 handler 的程序 `kill -TERM` 打出 `[handler] 收到信号 15，先清理再退`，`kill -KILL` 时 handler **一次都没打印**；**终端四键**：Ctrl-C=INT(130)、Ctrl-\=QUIT(131)、Ctrl-Z=TSTP（T 状态，不是杀）、关窗口=HUP(129)，`kill -STOP`/`-CONT` 是"按下/松开"一对，两者实测把 `sleep` 在 T 与 S 之间切换；**标准信号不排队**——连发 10 个 USR1，handler 只跑 **1** 次（`handler 第 1 次` / `一共收到 1 次`），要计数得用 `SIGRTMIN+n`；**僵尸与孤儿**——`z.c`（子 `_exit(7)`、父故意不 `wait`）得 `1266 Z z <defunct>`，**它不占内存只占 PID，`kill -9` 对它无效，只能杀它爹**；父进程先退则子进程被 PID 1 收养（`1592 PPID 1`）；**脚本收尾三件套**：`kill -0` 探活（活着 0、已死 1，但权限不够也返回 1）、`trap ... EXIT`、**整组杀**——`grp.sh` 里 `kill -- -PGID` 把脚本自己一起杀掉（退出码 143、"这一行永远不会打印"真没打印），`setsid` 隔离后 `kill -- -1721` 一次带走 bash + 2 个 sleep
- **§3 看进程（p17–p21）**：**VSZ 是许愿、RSS 是实际**——`--sort=-rss` 实测 chrome `VSZ 1.4 T / RSS 20 M`，别被 VSZ 吓到；**load average 是排队长度不是百分比**，`uptime` 得 `0.92 / 0.46 / 0.19`、`nproc` 得 2，`/proc/loadavg` 尾部 `2/231` 是**运行中/总任务数**；**load 里含 D 状态**，所以"load 高但 CPU 闲"要去 `wa` 和 D 进程里找；**`/proc/PID` 是内核开的窗口**——`status` 的 `State: S (sleeping)`/`PPid: 1`/`VmRSS: 0 kB`、`cmdline` 用 `\0` 分隔、`cwd` 是软链、`ls -l /proc/self/fd` 得 `0 -> /dev/null`、`1 -> pipe:[9865]`、`2 -> o14.txt`（就是 03 讲那张 fd 表）；**端口找进程**：`ss -tlnp | grep 8099` 得 `users:(("python3",pid=1614,fd=5))`、`lsof -i :8099` 同一答案、杀掉后立即"端口已释放"，**`-p` 要 root 才看得到别人的进程名**；**杀不掉的五种可能**——`sudo sleep` 的进程 `kill -9` 报 `Operation not permitted` 退出码 1（要 `sudo pkill`）、PID 已被复用（`No such process`）、被 systemd 立刻拉起、D 状态、PID 1 与内核线程
- **§4 收口（p22–p26）**：命令总表 24 条、五个坑（后台忽略 INT、僵尸杀不掉、组杀带上自己、VSZ≠内存、服务被拉起）、四个可自验任务、一页说清"会什么、还不会什么"
- **实验（全部本机真跑，`/tmp/lx06`）**：① 造 R/S/T/Z 四种状态各 `ps` 一次；② 对同一个 `sleep` 发五种信号记五个退出码；③ 写 fork 不 wait 的小程序造僵尸再杀它爹；④ 用 `ss` 抢回被占的 8099
- **面试**：`kill -9` 与 `-15` 的区别（**必问**，答"能不能拦、有没有清理机会"）、`kill` 之后退出码 143 怎么来的、僵尸怎么处理（**答"杀它爹"**）、D 状态为什么杀不掉、load 高但 CPU 闲说明什么、`Ctrl-Z` 之后进程去哪了、`nohup` 为什么能活

### 06 服务、定时与环境（24 页）✅

教材式，四节：**systemd 与 unit → 定时任务 → 环境变量 → 收口**。本机 **PID 1 是 dumb-init，没有 systemd**，所以每条命令都按"能跑 / 跑不了"如实分开记，跑不了的贴真实报错原文，不给假输出（`/tmp/lx07`）。

- **§1 systemd 与 unit（p4–p10）**：**unit 是 systemd 认的配置文件**，`/lib/systemd/system` 是本机 220 个出厂 unit（其中 212 个 `.service`）、`/etc/systemd/system` 是管理员覆盖层；拿真实 `cron.service` 逐字段读（`EnvironmentFile=-/etc/default/cron`、`ExecStart=/usr/sbin/cron -f -P $EXTRA_OPTS`、`KillMode=process`、`Restart=on-failure`）；`Type` 五种（`simple`/`notify`/`forking`/`oneshot`/`idle`）什么时候选哪个；**`enable` 与 `start` 是两件事**——本机 `systemctl status` 报 `System has not been booted with systemd as init system (PID 1). Can't operate.`，但 `systemctl enable hello.service` **真成功**，输出 `Created symlink /etc/systemd/system/multi-user.target.wants/hello.service → …`、`exit=0`，因为 `enable` 只建软链接、不需要 PID 1；`Restart=`/`RestartSec=` 用 15 行 shell 复现（`[13:07:22]`→`:24`→`:26` 严格 2 秒一次，`:28` 达 `StartLimitBurst` 放弃）；`systemd-analyze verify` 四个反例——无 `ExecStart=` 报 `Service has no ExecStart=… Refusing.` 但 **`exit=0`**、`ExecStart` 路径不存在报 `Command … is not executable` 且 `exit=1`、`EnvironmentFile` 不存在与缺 `WantedBy` **一句不报**；排错三步 `status` → `journalctl -u` → 手跑 `ExecStart`（本机 `journalctl` 报 `No journal files were found.`）
- **§2 定时任务（p11–p16）**：`cron` 五段式逐字段、`crontab -e` 与 `/etc/cron.d` 的区别；**cron 是最小环境**（`PATH=/usr/bin:/bin HOME=/home/user SHELL=/bin/sh`，`ppid=5133`，`shell=/bin/sh`）；三个坑全踩过——`%` 不转义（`date +%Y%m%d` 变 stdin，`pct_fail.log` 从不生成，改 `\%` 后 `13:05:01` 真触发得 `20261215`）、相对路径、输出丢弃（`/var/mail` 空、无 MTA）；`sudo /usr/sbin/cron` 在容器里手动起得来（`* cron is running`）；`systemd timer` 对 `cron`——真实 `apt-daily.timer`（`OnCalendar=*-*-* 6,18:00`、`RandomizedDelaySec=12h`、`Persistent=true`），`systemd-analyze calendar` 跑五种表达式拿到归一化形式与下次触发（`*:0/15`→`*-*-* *:00/15:00` Next `13:15`）；最后给一张 `cron / timer` 选型对照
- **§3 环境变量（p17–p20）**：**环境变量是进程启动时带进来的一包字符串，子继承父、反之不行**——`(export LEAK=1; …)` 子 shell 内有、外层 `LEAK=无`；`env -i bash --noprofile --norc` 后只剩 bash 自己补的默认 `PATH`、`HOME=[]`；四种 shell 调用读四个不同文件（独立 `HOME` 造三个标记文件逐个跑：`bash -c` 全无、`bash -i` 得 `MARK_BASHRC`、`bash -l` 优先 `.bash_profile`、删掉后退回 `.profile`）；服务与 cron 的 `PATH` 差十段（`sudo -i` 的 `PATH` 十几段，cron 只有 `/usr/bin:/bin`）；`Environment=` 与 `EnvironmentFile=` 两条正路 + `.env` 那套 shell 语法在 systemd 里不成立（引号会连字符一起进值、`$HOME` 不展开）
- **§4 收口（p21–p24）**：命令总表、五个坑（`enable` 成功仍不起、改了 unit 不 `reload`、cron 找不到命令、cron "成功"但没输出、服务里 `$VAR` 是空）、四个可自验任务、一页说清"会什么、还不会什么"
- **实验（全部本机真跑，`/tmp/lx07`）**：① 手写 unit 并 `enable`，用 `ls -l` 看 wants 目录里的软链接（不需要 systemd 也能验证）；② 用 15 行 shell 复现 `Restart=on-failure` + `RestartSec`；③ `systemd-analyze verify` 跑四个反例，记下"报错也可能 `exit=0`"；④ 装一条 cron 表让它在下一分钟真触发，再故意写错 `%` 与分钟位对比；⑤ 用独立 `HOME` 造三个 rc 文件，六种 shell 调用各跑一次
- **面试**：`enable` 与 `start` 区别（**必问**，答"一个建软链接、一个真起进程，前者不需要 PID 1"）、服务起不来怎么查（`status` → `journalctl -u` → 手跑 `ExecStart`）、`.bashrc` 与 `.bash_profile` 区别（**超高频**）、cron 不执行为什么（`%`、`PATH`、输出丢弃）、`systemd` 与 `cron` 怎么选

### 07 两个急救入口：连不上 / 盘满了（24 页）✅

教材式，四节：**连不上先定位断在哪一层 → 端口与连接 → 磁盘空间 → 收口**。全部输出来自本机真跑（`/tmp/lx08`，Ubuntu 22.04.5 / 内核 6.6.95 / 2 核）；本机没有 dig、tcpdump，对应位置如实标注，不给假输出。

- **§1 连不上定位（p4–p9）**：四关模型（链路路由 → 监听端口 → 绑定地址 → 应用层）；ping 实测三组——127.0.0.1 0.034ms 通、网关 169.254.112.1 100% 丢包、DNS 100.96.0.2 2.244ms 通，讲清 ping 不通的三种原因（ICMP 过滤 / 远端禁 ping / 路由不可达）；`ip addr`/`ip route` 逐列，本机三张网卡（lo、eth0 9.136.105.228 MTU 1500、eth1 169.254.112.195 MTU 1420）与默认路由；nc 三组——succeeded / Connection refused / 从 eth0 地址访问 refused；绑定地址三种（127.0.0.1 / 0.0.0.0 / 指定 IP）与本机 ss 对照（`*:10901`/`*:10900` 绑全网，其余监听 lo）；DNS 与 hosts：hosts 优先，`getent hosts` 实测 accounts.feishu.cn → 127.0.0.2
- **§2 端口与连接（p10–p13）**：ss 逐列（Netid/State/Recv-Q/Send-Q/Local/Peer/Process），本机 20 LISTEN / 17 ESTAB / 20 TIME-WAIT；端口↔进程：`ss -tulpn`、`lsof -i:8091` → python-server pid=635；TIME-WAIT 是主动方正常收尾，2MSL 自动清，短连接高并发才考虑调；UDP 看 `/proc/net/udp` 与 drops，组播/广播条件本机不具备，如实标注
- **§3 磁盘空间（p14–p19）**：块满 vs inode 满（`df -h` / `df -i`）；df 逐列本机基线（overlay 9.8G 52M 1%、inode 655360 已用 2034）；du 与 df 口径差异五种原因（已删被占 / 硬链接 / 目录块 / 稀疏文件 / 保留块）；deleted 实测——hold.py 持 20971520 字节，rm 后 lsof 标 `(deleted)`、目录项已无；write 与 fsync：dd 普通 write 263ms、conv=fdatasync 393ms；inode 耗尽症状与查法（本机不具备造满条件，不编造输出）
- **§4 收口（p20–p24）**：命令总表、五个坑、四个可自验任务、面试速答、一页预期
- **实验（本机真跑，`/tmp/lx08`）**：① 服务绑 lo 从 eth0 访问看 refused，改 0.0.0.0 再验；② ss 找端口、lsof 对回 PID；③ 复现 deleted 占用，停持有进程看 df 回落；④ df -h 与 df -i 各看一遍工作盘
- **面试**：服务外部连不上怎么查（ping → nc → ss 绑定 → 日志）、0.0.0.0 与 127.0.0.1 区别、盘满两层答案（inode + deleted）、refused 与 timeout 区别、TIME_WAIT 要不要清

### 08 内核视角：进程、fd 与内存（28 页）✅

教材式，四节：**进程生命周期 → fd 与 IO 多路复用 → 虚拟内存 → 收口**。全部输出来自本机编译真跑的 C 程序（`/tmp/lx09`，Ubuntu 22.04.5 / 内核 6.6.95 / 2 核 / 3.9G 内存 / cgroup 4G）；本机没有 gdb / strace / ltrace，内核状态全部用 `/proc`、`pmap` 与自编 C 程序取证，测不出的如实标注。

- **§1 进程生命周期（p4–p10）**：进程 = 运行中的程序 + PID + 地址空间 + fd 表，本机 PID 1 是 dumb-init；**fork 一次调用三种返回值**（`t_fork` 实测 `child pid=2471 ppid=2470`、`parent pid=2470 child=2471 status=768 exit=3`——**768 = 3 左移 8 位**，`WEXITSTATUS` 取回 3）；**写时复制**：fork 瞬间只复制页表、页标只读，一方写入才按页复制，未改页父子长期共享（代码段与常量从不复制），共享的是"未写的页"而不是变量；**exec 换地址空间不换 PID**：`execlp` 成功不返回，后面那行 `perror` 是留给失败分支的；`fork + exec` 两步才等于启动程序（exec 会毁掉自己的地址空间，没法在自己身上换程序）；**wait 回收与僵尸**：`t_zombie` 实测子进程 `2503 2502 Z [t_zombie] <defunct>`，僵尸只占 PCB 条目、不占用户内存、杀不掉只能回收它的父进程；孤儿被 PID 1 收养；**一次 ls 的五步时间线**（解析 → fork → execve → 运行 → wait）
- **§2 fd 与 IO 多路复用（p11–p18）**：**fd 三级结构**（fd 表私有 → 打开文件描述可共享 → inode 文件本体），偏移存在中间那层；**fork 后父子共享偏移**（`t_fd` 实测文件内容顺序 `000000` → `child` → `parent`，互不覆盖），要并发写不打架得靠 `O_APPEND` 或加锁；**dup / dup2** 复制 fd 表项，`2>&1` 的本质是把 fd 2 改成指向 fd 1 所指的打开文件描述；**`ulimit -n` 20480 与 EMFILE**（进程级 fd 满 vs 系统级 ENFILE）；**阻塞 vs 非阻塞**（`EAGAIN` 不是错误，是"稍后再试"）；**五种 IO 模型与 select 的 1024 天花板**（`fd_set` 位图限制 + 每次全量拷贝扫描）；**epoll 三 syscall**（`t_epoll2` 单进程 pipe 自验得 `epoll_wait 返回 1, 读到: abc`），内部红黑树管监听、就绪链表给结果；**LT 与 ET**（ET 必须非阻塞且一次读到 `EAGAIN`，否则数据滞留像卡住）；**EINTR** 是信号打断不是错误
- **§3 虚拟内存（p19–p25）**：地址空间从低到高——代码段 r-x、数据段 rw-、堆 `[anon]`（brk 向上）、映射区（向下扩）、栈 `[stack]`（向下长）；**maps 逐行读**权限位（`r--p`/`r-xp`/`rw-p`）与来源，`p` 私有 `s` 共享；**四个内存口径** VSS 预留 / RSS 驻留 / PSS 分摊 / USS 私有——报占用先讲 RSS/PSS，只报 VSS 容易把预留当泄漏；**malloc 两条路**：1KB 走 brk heap（`132K` anon 段）、1MB 走 mmap 独立映射（`1040K` anon 段），glibc 阈值默认 128KB（`M_MMAP_THRESHOLD`，是 glibc 行为不是内核强制）；**缺页才落物理页**：`t_mmap` 预留 1G 不写 VSS 1,051,368KB 而 RSS 只有 124KB，逐页写满后 RSS 1,048,700KB、Dirty 1,048,696KB，预留 512M 不写 RSS 仍是 124KB；**栈向低地址长、上限 8MB**（`ulimit -s` 8192、`Max stack size 8388608`），线程各有独立栈；**OOM**：`t_oom` 吃到 cgroup 4G 上限被 `Killed`、退出码 **137 = 128+9**，内核按 `oom_score` 在组内挑进程回收；**缺页 minor / major** 口径（微秒 vs 毫秒），overlay 环境 major 难单独复现，如实标注不编造数值
- **§4 收口（p26–p28）**：概念与命令总表（生命周期 / fd / 内存三块 8 行）；**面试速答七题**（fork 后父子共享什么、COW、exec、epoll 比 select 好在哪、LT 与 ET、VSS 与 RSS、内存不够发生什么）+ 三条加分回答；一页写清"会什么、还不会什么"与五项动手任务
- **实验（全部本机真跑，`/tmp/lx09`）**：① `t_fork` 看三种返回值与 `status=768`；② `t_zombie` 造僵尸再 `ps -o stat` 看 `Z <defunct>`；③ `t_fd` 验证 fork 后偏移共享；④ `t_epoll2` 用 pipe 自验 epoll 三调用；⑤ `t_maps` / `t_mmap` 对照 brk 与 mmap、预留与写满的 VSS/RSS；⑥ `t_oom` 触发 OOM 记录退出码 137；⑦ `t_thread` 看线程栈段
- **面试**：fork 返回值与父子共享（**必问**）、COW 省了什么、exec 做了什么、epoll 比 select 快在哪（**三点都要说：红黑树 + 就绪链表 + 不全量拷贝扫描**）、LT 与 ET、VSS/RSS/PSS/USS、brk 与 mmap、缺页 minor/major、OOM 怎么挑人、孤儿与僵尸

### 09 编译链接与动态库（24 页）✅

教材式，四节：**编译链接四步 → 运行时加载 → 故障定位 → 收口**。全部输出来自本机真跑（`06-deck/lab09`，Ubuntu 22.04.5 / gcc 11.4.0 / GNU ld 2.38 / libstdc++ 6.0.30）；本机造不出旧版 `GLIBCXX_3.4.30 not found`，该口径只讲成因、不给假输出。

- **§1 编译链接（p4–p8）**：**四步与产物**——`-E` hello.i 62004 字节、`-S` hello.s 786 字节、`-c` hello.o 1552 字节、链接后 hello 15960 字节；**ELF 结构**：`file` 认 ELF 64-bit PIE、`readelf -h` 看 Type（REL 可重定位 .o / EXEC / DYN PIE 或 .so）与 Entry 0x1060，段表 `.text/.rodata/.data/.bss/.dynsym/.plt/.got`；**符号表**：`nm hello` 得 `T main` 与 `U printf@GLIBC_2.2.5`，U 是留给链接期或 ld.so 填的占位；**静态库 .a**：`ar rcs libadd.a add.o`，`gcc main.c -L. -ladd` 后 **删掉 libadd.a 照样跑**（`add(2,3) = 5`、exit 0）——用到的 .o 被抄进可执行文件（16016 字节）；**动态库 .so**：`-shared -fPIC` 后 `readelf -d` 只有 NEEDED `[libadd.so]`，直接跑报 `error while loading shared libraries: libadd.so: cannot open shared object file`（exit 127），`LD_LIBRARY_PATH=.` 才成功（15992 字节）
- **§2 运行时加载（p9–p14）**：**两个 ld**——`readelf -l hello` 的 interpreter 是 `/lib64/ld-linux-x86-64.so.2`，ld 负责构建期合并 .o，ld.so 负责运行期找库（本机 ld 2.38）；**五级搜索顺序** RPATH → LD_LIBRARY_PATH → RUNPATH → ld.so.cache（`ldconfig -p` 944 条）→ `/lib`、`/usr/lib`；**RPATH 与 RUNPATH 实测对照**：默认 new dtags 生成 RUNPATH，`LD_LIBRARY_PATH=fake ./app_runpath` 输出 **999**（被覆盖）；加 `--disable-new-dtags` 生成 RPATH，同命令输出 **5**（覆盖不了）——这是 CMake 时代第一大坑；**soname 与三级软链**：`-Wl,-soname,libadd.so.1` 后 NEEDED 变成 `libadd.so.1`，无 soname 的库 NEEDED 记的是文件名；`libadd.so → libadd.so.1 → libadd.so.1.0.0`；**$ORIGIN**：`-Wl,-rpath,'$ORIGIN'` 后在 `/tmp` 下跑照样输出 5（绝对路径换目录就挂）；**ldd 的真相**：`head /usr/bin/ldd` 是 bash 脚本、靠 `LD_TRACE_LOADED_OBJECTS=1` 把程序执行一遍，查依赖应优先 `readelf -d` / `objdump -p`
- **§3 故障定位（p15–p20）**：**三种报错三阶段**——链接期 `undefined reference to 'add'`（ld 报、exit 1）；加载期 `error while loading shared libraries`（ld.so 报、exit 127）；解析期 `symbol lookup error: ./libbad.so: undefined symbol: missing_fn`（ld.so 报、exit 127）；**dlopen 场景**：libbad.so 竟然编译成功（共享库允许留 U），RTLD_NOW 时 dlopen 返回 NULL 并给 `undefined symbol: missing_fn`，RTLD_LAZY 时调用那一刻进程退出 127；**undefined symbol 六成因**：静态库顺序（`gcc -L. -ladd main.o` 报错、`main.o -ladd` 成功）、`-fvisibility=hidden`（nm -D 里 `T add` 计数 0）、缺 `extern "C"`（C++ 符号 `_Z3addii`）、dlopen 依赖缺失、RTLD_LOCAL 不可见、ABI 断链（GLIBCXX 版本 / inline namespace）；**名字改编与 ABI**：`nm add_cpp.o` 得 `_Z3addii`、`c++filt` 还原 `add(int, int)`，`sizeof(S)=8`、`sizeof(vector<int>)=24`、`sizeof(string)=32`，本机 libstdc++ 最高 `GLIBCXX_3.4.30`；**三件套**：`readelf -d` 看 NEEDED/RUNPATH → `nm -D` 看导出符号 → `LD_DEBUG=libs,symbols` 看 `find library=libadd.so`、`trying file=…`、`symbol=add; lookup in file=./libadd.so`；**LD_PRELOAD 劫持**：libhook.so 里 `dlsym(RTLD_NEXT, "malloc")`，`LD_PRELOAD=./libhook.so ./mem` 输出 `[hook] malloc 被调用 4 次`（程序显式 3 次 + libc 内部 1 次）
- **§4 收口（p21–p24）**：概念与命令总表（构建期 / 加载期 / 定位三块 10 行）；**五个坑**（-l 写在 .o 前、以为 RUNPATH 写死、软链没建全、C++ 头没写 extern "C"、生产靠 LD_LIBRARY_PATH）；**面试速答七题**（四步、.a 与 .so、LD_LIBRARY_PATH 之后找哪、RPATH 与 RUNPATH、undefined symbol 出在哪一步、同名库加载错版本怎么查、ABI 与 API）+ 三条加分回答；预期页
- **实验（全部本机真跑，`06-deck/lab09`）**：① 四步编译并量产物大小；② 删静态库 App 仍跑 vs 删动态库 App 起不来；③ RUNPATH 被 `LD_LIBRARY_PATH=fake` 覆盖成 999，RPATH 仍是 5；④ soname 与三级软链后 NEEDED 变 `libadd.so.1`；⑤ `$ORIGIN` 在 /tmp 下跑通；⑥ 复现顺序错、hidden、`_Z3addii`、dlopen 四种 undefined；⑦ `LD_PRELOAD` 截 malloc 计数
- **面试**：从 .c 到可执行有哪几步（**必问**）、静态库与动态库区别、**LD_LIBRARY_PATH 之后找哪（要能背顺序）**、RPATH 与 RUNPATH、undefined symbol 是哪个阶段的错、`ldd` 有什么副作用、ABI 与 API 区别、`$ORIGIN` 干什么

### 10 排障与面试收口（26 页）✅

教材式，四节加收口：**卡住 → 变慢 → 崩溃 → 起不来 → 三张一页图 + 44 题映射 + 面试四段式**。本讲新装 `strace 5.16` 与 `gdb 12.1`（apt 默认源 503，改 aliyun 源后 `curl` 取 .deb、`dpkg -i` 装入），全部输出来自本机真跑（`06-deck/lab10`，Ubuntu 22.04.5 / gcc 11.4.0）。**边界**：本机无 `perf`、无 `valgrind`、无 `coredumpctl`（容器 PID 1 是 dumb-init），`/proc/PID/stack` 即使 sudo 也 Permission denied——这些只讲口径或明写读不到，不编输出。

- **§1 卡住（p4–p7）**：**先分状态**——`ps -eo pid,stat,wchan:24,comm` 得 `3071 Sl futex_wait_queue deadlock`、`4009 S hrtimer_nanosleep sleep`、`4010 S pipe_read cat`、`4019 S fuse_setlk flock`、`332 S do_epoll_wait websocat`；STAT 表 R/S/D/Z/T/I，R 只表示可运行、D 是 IO 不可中断、Z 查父进程 wait；**五类等待对照 wchan**（定时器 / 管道 / 互斥锁 / 文件锁 / epoll）；`/proc/3071/syscall` 得 `202 0x7fa8795d5910 …`（202=futex），三线程 3071/3072/3073 的 wchan 全是 `futex_wait_queue`；**`strace -p 3071`** 挂上只打出一条 `futex(0x7fa8795d5910, FUTEX_WAIT_BITSET|FUTEX_CLOCK_REALTIME, 3072, NULL, …)` 就停住；`strace -c -f ls` 统计 openat 8 次、close 10 次、getdents64 2 次；**`gdb -p 3071 -batch -ex "thread apply all bt"`** 得 Thread 3 t2 卡在 `pthread_mutex_lock`、`at deadlock.c:6`，Thread 2 t1 `at deadlock.c:5`，Thread 1 main `at deadlock.c:7`——t1 先 a 后 b、t2 先 b 后 a，互等成死锁
- **§2 变慢（p8–p11）**：**四条账**——`/proc/PID/stat` 第 14/15 列 utime/stime（jiffies，USER_HZ=100）、`status` 的 voluntary/nonvoluntary_ctxt_switches、`VmRSS` 与 `vmstat` 的 si/so、`vmstat` 的 wa/bi/bo、`wchan=futex` 看锁竞争；**实测**——`./slow cpu` real 0.391 user 0.387 sys 0.000、`./slow sys`（500 万次 getpid）real 0.387 user 0.120 sys 0.264；采样 `/proc/PID/stat`：cpu `utime=31 stime=0`、sys `utime=6 stime=13`；`status` 得 voluntary 1、nonvoluntary 24，`vmstat` cs=937、us/sy/id=1/1/99，`uptime` load 0.58/0.17/0.05；**perf 口径**（本机没有，只讲表头）：task-clock、context-switches、cpu-migrations、page-faults、cycles/instructions（IPC）、`perf record -g` 火焰图看宽度不看高度
- **§3 崩溃（p12–p16）**：**信号与退出码**——139=128+11 SIGSEGV、134=SIGABRT、136=SIGFPE、137=SIGKILL（常见 OOM）、SIGKILL 不可捕获不 core；**core 三开关** `ulimit -c`（本机默认 0→unlimited）、`core_pattern`（本机 `core`，写在 cwd）、`coredumpctl`（本机无 systemd 没有）；**实测** `./crash` 打印 `about to deref (nil)` 后 `Segmentation fault (core dumped)`、`$?`=139、`core` 405504 字节；**`gdb ./crash core -batch -ex bt -ex 'frame 1' -ex 'info locals'`** 得 `#0 deref (p=0x0) at crash.c:4`、`#1 main … at crash.c:8`、`p = 0x0`、`v = 0`；`dmesg` 有 `crash[4487]: segfault at 0 ip 00005624d75e3199 … error 4 in crash`；ASan 版 `crash_asan` 报 `AddressSanitizer: SEGV on unknown address 0x000000000000` 并给 deref :4、main :8 两帧；内存类错表（越界、泄漏、重复释放、栈溢出、OOM）
- **§4 起不来（p17–p20）**：**四类原文**——缺库 `./app_shared: error while loading shared libraries: libadd.so: cannot open shared object file: No such file or directory`（exit 127）；`chmod -x hello` 后 `-bash: ./hello: Permission denied`（exit 126）；端口占用 `bind 失败: [Errno 98] Address already in use`；缺环境变量 `FATAL: ROBOT_IP not set`（exit 78），补 `ROBOT_IP=192.168.1.10` 后 `connect to 192.168.1.10`；**六步清单** echo `$?` → `readelf -d` → `ldd` → `ls -l`/noexec → `ss -ltnp`/`lsof -i` → `env`/`/proc/PID/environ`，补充 `dmesg | tail` 与 `journalctl -u`
- **§5 收口（p21–p26）**：**三张一页图**——四入口决策树（p3）、`/proc/PID/` 全部资源 12 个文件表（p21：cmdline/environ/status/stat/wchan/syscall/maps/fd/task/io/cgroup/stack）、一次执行全链路五格（p22：fork/execve → ld.so → 找库重定位 → main → 退出，各格对应 126/127/127/139/退出码）；**44 题映射表**（p23：1–5 → 05/08、6–12 → 08、13–19 → 08、20–23 → 07、24–30 → 05/07、31–35 → 09、36–40 → 07、41–44 → 10）；**四个完整案例**（p24：死锁 / 段错误 / 缺库 / 缺配置，按“现象 → 证据 → 结论”）；**面试速答**（p25：卡住、CPU 100%、越跑越慢、段错误、起不来、用过什么工具，配三条加分回答）；预期页
- **实验（全部本机真跑，`06-deck/lab10`）**：① deadlock.c 三线程 pthread_mutex_lock 死锁，wchan 全 futex_wait_queue；② gdb -p + thread apply all bt 定位 t1/t2 与源码行；③ 五个进程的 wchan 对照（sleep/cat/deadlock/flock/python）；④ strace -p 看 futex 原文、strace -c 统计；⑤ slow.c 两循环 time 与 utime/stime 对比；⑥ crash.c 段错误 → core 405504B → gdb bt/frame/info locals；⑦ dmesg 与 ASan 版 crash_asan；⑧ 缺库 127、无权限 126、端口 98、缺环境变量 78 四个原文
- **面试**：这一讲本身就是答案模板，统一四段式**现象 → 怀疑哪层 → 用什么验证 → 改哪个开关**；“讲一次排查经历”直接套 p24 的四个案例；必答两条：**wchan 说明在等什么、strace -p 证明确实在等 futex；ulimit -c unlimited 之后才有 core 可读**

### 加餐 11 Linux 下的 ROS2 与 C++ 开发常用知识（22 页）✅

不是第 11 讲主线，是 10 讲之后的加餐：把 01–10 讲的 Linux 机制（ld.so、/proc、ulimit、信号、/dev/shm）落到 ROS2 + C++ 日常开发最常用的那 20% 上。证据分两类并逐页标注：**本机当前真跑**（g++ 11.4 / cmake 3.22 / nm / readelf / ldd / df / ulimit / sysctl / ip / taskset / chrt）与**项目构建产物**（`sweeper_ros2/sweeper_cpp_ws` 的 plan_node、libsweeper_core.a、colcon log）。**边界**：本机 root 层重置后 `/opt/ros` 不在、packages.ros.org 超时，ros2 CLI 跑不了——p13–p18 凡 ros2 命令只讲口径与顺序，不贴输出。

- **§1 环境与工作空间（p4–p7）**：`/opt/ros/humble` 的 bin / lib / include / share / setup.bash 各是什么；source 之后多出的四个变量（AMENT_PREFIX_PATH、LD_LIBRARY_PATH、PYTHONPATH、PATH）；**实测** `readelf -d plan_node | grep -c NEEDED` = **13**（librclcpp.so、libnav_msgs__rosidl_typesupport_cpp.so、libstdc++.so.6…），`ldd plan_node` 全是 **not found**（/opt/ros 不在且没 source）——这就是“必须 source”的原文证据；工作空间四目录 src/build/install/log（build 下 libsweeper_core.a、install/…/lib/sweeper_planner_cpp/{plan_node,bench}、log 下 events.log）；package.xml 四依赖 + CMakeLists 五句骨架（find_package → add_executable → ament_target_dependencies → install(TARGETS … DESTINATION lib/${PROJECT_NAME}) → ament_package）
- **§2 C++ 工程常识（p8–p12）**：**g++ 选项实测**——`warn.cpp` 无选项 exit 0；`-Wall -Wextra -Werror` 报 `error: unused variable 'unused' [-Werror=unused-variable]` + `all warnings being treated as errors`；`-Wconversion` 报 `size_type {aka long unsigned int} to 'int' may change value`；选项表（-std=c++17 / -Wall -Wextra -Wpedantic / -Werror / -g / -O2 / -fsanitize=address）；CMake 三个词 target / include / link（`$<BUILD_INTERFACE>` 与 `$<INSTALL_INTERFACE>`、PUBLIC 传播、sweeper_core 不依赖 rclcpp 所以 bench 与单测可复用）；**nm 实测** `_ZN7sweeper5astarERKNS_7GridMapEddddbb` → `nm -C`/`c++filt` 还原 `sweeper::astar(sweeper::GridMap const&, double, …)`，`grep " T sweeper"` 共 10 个导出；库清单（libsweeper_core.a 静态库 vs plan_node 13 条 NEEDED，bench 不依赖 ROS）；plan_node 里 8 个常用 C++ 点（shared_ptr、move、override、enum class、chrono、lambda 捕获、steady_clock、size_t）
- **§3 ROS2 运行时（p13–p17）**：rclcpp 启动链 main → init → Node → create_subscription/publisher → spin（executor 在 epoll 等 DDS，对应 10 讲 wchan）；plan_node 三段真实代码结构（declare_parameter 4 个、QoS reliable+transient_local 订阅 /map、steady_clock 计毫秒、发布 coverage_path/info）；**QoS** reliable / depth / transient_local 与 /map 只发一次必须 transient_local、兼容规则；五个环境变量（ROS_DOMAIN_ID 本项目 30、ROS_LOCALHOST_ONLY、RMW_IMPLEMENTATION、FASTRTPS_DEFAULT_PROFILES_FILE、CYCLONEDDS_URI、ROS_LOG_DIR）；**资源实测** `df -h /dev/shm`=225M、`ulimit -n/-l/-s`=20480/8192/8192、`sysctl rmem_max/wmem_max`=212992、`ip -br addr` lo+eth0、`ip link` 有 MULTICAST；话题不通六步（node list → topic list → topic info -v → hz/echo → ss -unlp/ps → 域号/RMW/多播）
- **§4 排障与坑（p18–p21）**：ros2 工具表（doctor/topic/param/bag/node 各管一段，本机未装只讲口径）+ 日志 ~/.ros/log 与 ROS_LOG_DIR；**/proc 进程视角本机实测**（python http.server：wchan=do_sys_poll、S、fd=6、maps=56 行，对照 ROS2 节点的 librclcpp.so / epoll / 线程）；调度与实时（`nproc`=2、`taskset -pc $$` 亲和性 0,1、`chrt -p 1` SCHED_OTHER 优先级 0、nice 0）；**六个坑**（新终端忘 source、source 顺序反、域号不同、漏 transient_local、/dev/shm 小、CMake 忘 install(TARGETS)）
- **实验（`06-deck/lab11` 与 sweeper_cpp_ws）**：① warn.cpp 三组 g++ 选项；② nm / nm -C / c++filt 对照；③ readelf -d plan_node 数 NEEDED 与 ldd not found；④ libsweeper_core.a 的 T 符号计数；⑤ df /dev/shm、ulimit、sysctl、ip link；⑥ /proc 看 python http.server；⑦ nproc/taskset/chrt/nice
- **面试**：为什么每个新终端都要 source（ld.so 的 NEEDED + LD_LIBRARY_PATH）、transient_local 与 VOLATILE 的区别、/dev/shm 与 DDS SHM、ros2 节点与普通 Linux 进程的关系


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
6. **教材式组织，Windows 只作类比**：每讲先给定义、再分层、再逐层展开，页标题是概念而不是"Windows 习惯"。类比统一写在页脚灰字（"类比（仅帮助理解）：…"）或表下小字一行，**不占版面骨架**；确需对照时才用一列"Windows 里对应什么"。
7. **每页一个视觉主体**：一页只讲一件事，图/表/框占了版面的一半以上，正文不超过 4 行。
8. **图用 pptx 形状画，不用 AI 生图**：技术图错一个箭头就会误导，宁可朴素也要准。

---

## 六、进度

| 讲次 | 页数 | 状态 |
|---|---|---|
| 01 认识 Linux：内核、文件树与命令执行 | 26 | ✅ 已完成 |
| 02 文件、inode 与权限 | 29 | ✅ 已完成 |
| 03 文本处理与管道 | 28 | ✅ 已完成 |
| 04 Shell 脚本 | 26 | ✅ 已完成 |
| 05 进程与信号 | 26 | ✅ |
| 06 服务、定时与环境 | 24 | ✅ |
| 07 两个急救入口 | 24 | ✅ |
| 08 内核视角 | 28 | ✅ |
| 09 编译链接与动态库 | 24 | ✅ |
| 10 排障与面试收口 | 26 | ✅ |
| 加餐 11 Linux 下的 ROS2 与 C++ 开发常用知识 | 22 | ✅ |
| **合计** | **283** | |
| 附录 A 面试 44 题 | — | ✅ |
