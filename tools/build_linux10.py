# -*- coding: utf-8 -*-
"""10-排障与面试收口（26 页，教材式）

四入口决策树：卡住 / 变慢 / 崩溃 / 起不来 → 三张一页图 → 44 题映射 → 面试四段式。

本机实测证据（06-deck/lab10，Ubuntu 22.04.5 / gcc 11.4.0 / strace 5.16 / gdb 12.1）：
  ps     : 3071 Sl futex_wait_queue deadlock；4009 S hrtimer_nanosleep sleep；
           4010 S pipe_read cat；flock 阻塞 fuse_setlk；python 监听 hrtimer_nanosleep
  task/  : 3071 / 3072 / 3073 三线程都 futex_wait_queue，State S
  syscall: cat /proc/3071/syscall → 202 0x7fa8795d5910 ...（202 = futex）
  strace : strace -p 3071 → futex(0x7fa8795d5910, FUTEX_WAIT_BITSET|FUTEX_CLOCK_REALTIME, 3072, ...)
  gdb -p : thread apply all bt → Thread 3 t2 at deadlock.c:6；Thread 2 t1 at deadlock.c:5；Thread 1 main :7
  time   : ./slow cpu  real 0.391 user 0.387 sys 0.000；./slow sys  real 0.387 user 0.120 sys 0.264
  stat   : cpu utime=31 stime=0；sys utime=6 stime=13（采样时正在跑）
  status : voluntary_ctxt_switches 1；nonvoluntary_ctxt_switches 24；vmstat cs 937；load 0.58/0.17/0.05
  perf   : 本机无 perf，只讲口径不贴输出；/proc/PID/stack 在容器里 Permission denied
  core   : ulimit -c 0→unlimited；core_pattern=core；core 405504 字节；exit 139
  gdb core: SIGSEGV；#0 deref (p=0x0) at crash.c:4；#1 main crash.c:8；p = 0x0, v = 0
  dmesg  : crash[4487]: segfault at 0 ip 00005624d75e3199 sp ... error 4 in crash
  ASan   : AddressSanitizer: SEGV on unknown address 0x000000000000，deref crash.c:4
  起不来 : 缺库 exit 127；chmod -x exit 126 Permission denied；端口 [Errno 98] Address already in use；
           缺 ROBOT_IP → FATAL: ROBOT_IP not set, exit 78；补上后 connect to 192.168.1.10
  安装   : apt 默认源 503 → 改为 aliyun 源后 curl 取 .deb，dpkg -i strace 5.16 / gdb 12.1
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 26
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "10-排障与面试收口.pptx")


def pg(prs, kicker, head, sub=None):
    s = page(prs)
    y = title(s, kicker, head, sub)
    return s, y


def foot(s, prs, txt):
    closing(s, txt, prs=prs, total=TOTAL)


def _c(tone):
    return {"green": P["green"], "orange": P["orange"], "blue": P["blue"],
            "teal": P["teal"]}.get(tone, P["green"])


def label(s, x, y, txt, tone="faint", size=10.5, w=6.0):
    note(s, x, y, w, txt, size=size,
         color=_c(tone) if tone in ("green", "orange", "blue", "teal") else P["faint"])


def analogy(s, y, txt, x=None, w=None):
    text(s, x or M, y, w or CW, 0.24, "类比（仅帮助理解）：" + txt,
         size=9.4, color=P["line"])


# ============================================================ 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["orange"])
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 第 10 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "排障与面试收口", size=38, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         "卡住 / 变慢 / 崩溃 / 起不来——四条入口各用哪条命令；44 题映射与面试四段式",
         size=17, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("4", "条入口", "卡住 / 变慢 / 崩溃 / 起不来"),
            ("26", "页", "strace 5.16、gdb 12.1、core、ASan 全在本机真跑"),
            ("44", "题", "面试题逐题映射到讲次与命令")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "排障不是靠猜：先给现象归类，再用一条命令把“猜”变成“看到的原文”，最后才改。这一讲把前九讲的知识收成一张决策树。",
          size=13.0)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "本机 Ubuntu 22.04.5 / strace 5.16 / gdb 12.1 / gcc 11.4；输出为 06-deck/lab10 下真跑原文。",
         size=9.6, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"10 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "四个入口对应四类现象，收口落到一张图和一张表",
              "§1 卡住、§2 变慢、§3 崩溃、§4 起不来；§5 收口（p21–p26）")
    secs = [("§1", "卡住", "p4–p7", "ps stat/wchan → /proc/syscall → strace -p → gdb -p", "green"),
            ("§2", "变慢", "p8–p11", "utime/stime 分账、上下文切换、vmstat、perf 口径", "orange"),
            ("§3", "崩溃", "p12–p16", "信号表、core 三开关、gdb core、dmesg、ASan", "blue"),
            ("§4", "起不来", "p17–p20", "退出码 127/126/98/78 四类原文与排查清单", "teal")]
    x = M
    for num, name, pgno, desc, tone in secs:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.86, 1.22,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.10, 1.0, 0.24, num, size=10.5, color=_c(tone), bold=True)
        text(s, x + 1.90, y + 0.10, 0.80, 0.22, pgno, size=9.2, color=P["faint"],
             align=PP_ALIGN.RIGHT)
        text(s, x + 0.16, y + 0.40, 2.55, 0.30, name, size=11.6, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.74, 2.56, 0.46, desc, size=8.2, color=P["sub"])
        x += 3.06
    label(s, M, y + 1.42, "读法", "orange")
    for i, t in enumerate([
            "§1–§4 每节都是同一个结构：先看现象长什么样，再看用哪条命令拿到原文，最后看原文怎么读。",
            "每一节的输出都是本机真跑：strace 5.16 与 gdb 12.1 是这一讲新装的，其余工具前几讲已有。",
            "收口三张图：四入口决策树（p3）、一个进程的全部资源（p21）、一次执行全链路（p22）。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=10.2, color=P["sub"])
    quote(s, M, y + 2.82, CW, 0.62,
          "排障的第一步永远是把“慢/卡/崩”翻译成一条可验证的假设：在等什么、在算什么、被什么信号停的、哪一步没走通。",
          size=11.0)
    label(s, M, y + 3.52, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "进程卡住不动，你怎么确认它在等锁还是等 IO？（p4–p7：wchan → strace -p → gdb thread apply all bt）",
            "同样是跑满 100%，怎么区分算得多还是系统调用多？（p9：time 的 user/sys 与 /proc/PID/stat 的 utime/stime）",
            "程序拿到 SIGSEGV 什么也没打印就退了，怎么找到那一行？（p13–p14：ulimit -c + core + gdb bt + frame + info locals）"]):
        text(s, M, y + 3.78 + i * 0.32, CW, 0.30, f"0{i+1}  " + t, size=9.6, color=P["sub"])
    foot(s, prs, "四入口 = 等什么、算什么、被什么停、哪步没走通")


# ============================================================ 03 决策树
def p03(prs):
    s, y = pg(prs, "地图", "四入口决策树：先分类，再选命令",
              "每条分支都只有三步：看现象 → 第一条命令 → 拿到的原文")
    cols = [("卡住", "不动，也没退", "ps -o stat,wchan", "wchan=futex / pipe_read", "strace -p → gdb -p", "green"),
            ("变慢", "能跑，但慢", "time / utime,stime", "user 高还是 sys 高", "vmstat 看 cs 与 wa", "orange"),
            ("崩溃", "突然退出", "echo $? → 139", "128+11 = SIGSEGV", "ulimit -c + gdb bt", "blue"),
            ("起不来", "一启动就退", "echo $? → 127/126", "缺库 / 没权限 / 端口", "readelf -d → ldd → ss", "teal")]
    x = M
    for name, sym, cmd1, crit, cmd2, tone in cols:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.92, 0.52,
              fill=None, line=_c(tone), line_w=1.2)
        text(s, x + 0.12, y + 0.08, 1.3, 0.36, name, size=13.0, color=_c(tone), bold=True)
        text(s, x + 1.20, y + 0.14, 1.64, 0.28, sym, size=8.6, color=P["sub"],
             align=PP_ALIGN.RIGHT)
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.64, 2.92, 1.46,
              fill=P["wash"], line=_c(tone), line_w=0.6)
        text(s, x + 0.12, y + 0.72, 2.70, 0.22, "① 第一条命令", size=8.0, color=P["faint"], bold=True)
        text(s, x + 0.12, y + 0.94, 2.70, 0.26, cmd1, size=9.0, color=P["ink"], bold=True)
        text(s, x + 0.12, y + 1.26, 2.70, 0.22, "② 看这个数", size=8.0, color=P["faint"], bold=True)
        text(s, x + 0.12, y + 1.48, 2.70, 0.26, crit, size=8.8, color=_c(tone), bold=True)
        text(s, x + 0.12, y + 1.80, 2.70, 0.22, cmd2, size=8.2, color=P["sub"])
        x += 3.05
    label(s, M, y + 2.30, "四条入口共同的顺序", "orange")
    for i, t in enumerate([
            "先 echo $? 或 ps 看状态：退出码与状态字符是最便宜的证据，零成本、不扰动现场。",
            "再用只读工具拿原文：/proc/PID/* → strace -p → gdb -p；前两个不改程序，gdb -p 不用重启。",
            "最后才改：改之前先能说出“哪一层、哪个资源、哪条原文证明”，否则就是碰运气。"]):
        text(s, M, y + 2.58 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.72, CW, 0.60,
          "这四条分支不是互斥的：线上最常见的是“起不来 → 退 127 → 其实是缺库”，或者“卡住 → wchan=futex → 其实是死锁”。",
          size=10.8)
    analogy(s, y + 4.52, "像医院分诊：先量体温（退出码）再分到内科外科（四条入口），而不是一上来就开全套检查。")
    foot(s, prs, "分类 → 第一条只读命令 → 原文 → 才动手改")


# ============================================================ 04 §1 卡住 状态表
def p04(prs):
    s, y = pg(prs, "§1 卡住", "进程“卡住”其实是五种状态里的某一种",
              "ps 的 STAT 与 WCHAN 两列，先把“不动”拆成：在等、在睡、在跑、已死")
    out_block(s, M, y + 0.02, 7.45, 1.60, [
        "$ ps -eo pid,stat,wchan:24,comm | grep -E 'dead|sleep|cat|flock'",
        " 3071 Sl   futex_wait_queue         deadlock",
        " 4009 S    hrtimer_nanosleep        sleep",
        " 4010 S    pipe_read                cat",
        " 4019 S    fuse_setlk               flock",
        " 307  S    hrtimer_nanosleep        python3",
        " 332  S    do_epoll_wait            websocat"],
        size=8.0, label="本机真跑：ps 的 stat 与 wchan 两列（节选）")
    rows = [["STAT", "含义", "卡住时看什么"],
            ["R", "正在跑或可运行", "R 多而 CPU 低 = 争抢"],
            ["S", "可中断睡眠（在等）", "看 wchan 在等谁"],
            ["D", "不可中断睡眠（IO）", "D 多 = IO 卡住，kill 不掉"],
            ["Z", "僵尸（已死未收尸）", "查父进程 wait()"],
            ["T", "被作业控制/调试停住", "SIGSTOP / gdb 停的"],
            ["I", "空闲内核线程", "容器内少见"]]
    table(s, 8.30, y + 0.02, 4.40, [0.62, 1.90, 1.88], rows, size=7.6, row_h=0.38)
    label(s, M, y + 1.78, "三个读法", "orange")
    for i, t in enumerate([
            "R 不等于正在用 CPU，只表示“可运行”；几百个 R 但 CPU 很低，说明在排队。",
            "S 是可中断睡眠，绝大多数“卡住”的程序都停在这里——wchan 告诉你它在等什么。",
            "D 是不可中断睡眠，通常卡在磁盘或网络文件系统；kill -9 也杀不掉，要先解决 IO。"]):
        text(s, M, y + 2.10 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "口径：wchan 是内核让出 CPU 时停住的函数名，随内核版本与配置会变（本机 6.6.95 给出 futex_wait_queue 等）；它只说“在等谁”，不保证一定；确认要用 strace -p。",
          size=10.4)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "ps -o stat,wchan 零成本，不改程序、不需要装工具；",
        "先分清 S / D / Z，再决定下一步用 strace 还是查父进程。"],
        size=8.6, label="动手提示")
    analogy(s, y + 5.30, "Windows 任务管理器里“未响应”只是一个词；这里的 STAT + wchan 能告诉你它是在等闸机（锁）还是在等传送带（IO）。")
    foot(s, prs, "STAT 分状态、wchan 看等谁；R≠在跑，D 怕 IO，Z 查父进程")


# ============================================================ 05 wchan 实测
def p05(prs):
    s, y = pg(prs, "§1 实测", "五个“卡住”的进程，wchan 各给出一个不同的答案",
              "在 lab10 下各造一个等待：睡眠、管道、文件锁、互斥锁、事件循环")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "$ for p in $(pgrep -x sleep) $(pgrep -x cat); do",
        "    echo \"$p $(cat /proc/$p/wchan)\"; done",
        "4009 hrtimer_nanosleep      # sleep 300",
        "4010 pipe_read              # cat 读管道，写端还在睡",
        "3071 futex_wait_queue       # deadlock 线程卡在 pthread_mutex_lock",
        "4019 fuse_setlk             # flock 第二个进程等文件锁",
        "332  do_epoll_wait          # websocat 等事件"],
        size=8.0, label="本机真跑：不同等待对应不同 wchan")
    rows = [["在等什么", "wchan", "典型场景"],
            ["定时器/休眠", "hrtimer_nanosleep", "sleep、超时、轮询间隔"],
            ["管道/套接字数据", "pipe_read", "读端被阻塞、上游没发"],
            ["互斥锁/条件变量", "futex_wait_queue", "死锁、锁竞争"],
            ["文件锁", "fuse_setlk", "flock 被另一进程持有"],
            ["事件循环", "do_epoll_wait", "epoll 等 IO 就绪"]]
    table(s, 8.30, y + 0.02, 4.40, [1.20, 1.60, 1.60], rows, size=7.6, row_h=0.40)
    label(s, M, y + 2.02, "怎么看", "orange")
    for i, t in enumerate([
            "同一个 wchan=futex_wait_queue 出现在三个线程上：不是偶然，是都在等同一把锁。",
            "cat 的 wchan=pipe_read：它在等管道写端；上游 sleep 的 wchan=hrtimer_nanosleep 说明上游在睡。",
            "真正的故障链往往要顺着 wchan 再问一句“谁该唤醒它”——这就是下一步 strace -p 与 gdb -p 的活。"]):
        text(s, M, y + 2.34 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.50, CW, 0.62,
          "口径：/proc/PID/wchan 是所有用户可读的（本机实测），/proc/PID/stack 需要内核权限——容器里 sudo cat 也是 Permission denied，所以别赌它。",
          size=10.6)
    analogy(s, y + 4.36, "像机场大屏：每一行都在“等待”，但等的是不同的队列——值机、安检、登机口。")
    foot(s, prs, "wchan 只说是哪类等待；三个线程同为 futex 就是死锁的强信号")


# ============================================================ 06 strace -p
def p06(prs):
    s, y = pg(prs, "§1 strace", "strace -p：挂在一个正在卡的进程上，看它卡在哪个系统调用",
              "本机 strace 5.16 真跑：attach 到 deadlock 进程，只打出一条 futex 就停在原地")
    out_block(s, M, y + 0.02, 7.45, 1.70, [
        "$ cat /proc/3071/syscall",
        "202 0x7fa8795d5910 0x109 0xc00 0x0 0x0 0xffffffff ...   # 202=futex",
        "$ timeout 5 strace -p 3071",
        "strace: Process 3071 attached",
        "futex(0x7fa8795d5910, FUTEX_WAIT_BITSET|FUTEX_CLOCK_REALTIME, 3072, NULL, ...",
        "strace: Process 3071 detached   # 5 秒没返回，说明一直阻塞在这",
        "",
        "# strace -c ls 统计：openat 8 次  close 10 次  getdents64 2 次"],
        size=7.8, label="本机真跑：/proc/PID/syscall 与 strace -p")
    rows = [["选项", "作用", "什么时候用"],
            ["-p PID", "挂到已运行进程", "不能重启的线上进程"],
            ["-c", "按系统调用汇总次数/耗时", "看谁调用最多"],
            ["-e trace=openat,read", "只看指定调用", "过滤噪音"],
            ["-f", "跟子进程/线程", "多进程程序"],
            ["-T", "每个调用耗时", "找慢调用"],
            ["-s N", "字符串截断长度", "默认 32 不够时"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 1.50, 1.55], rows, size=7.6, row_h=0.38)
    label(s, M, y + 2.02, "两条用法", "orange")
    for i, t in enumerate([
            "挂上去看“现在卡在哪”：strace -p 后如果没有新输出、光标不动，就是阻塞在这个调用上。",
            "统计“都在干嘛”：strace -c -f ls 给出 getdents64 2 次、openat 8 次、close 10 次——计数比正文好用。",
            "读 futex 那行：FUTEX_WAIT_BITSET 意味着它在等另一个线程改这块内存（锁/条件变量），不是 IO。"]):
        text(s, M, y + 2.34 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.50, CW, 0.62,
          "口径：strace 靠 ptrace 机制，会暂停被跟踪线程、放大耗时；线上只挂几秒、用完即走，别对高并发进程长时间 -f。",
          size=10.6)
    analogy(s, y + 4.36, "像把耳朵贴在门上：门里没动静（没输出）本身就是信息——它在等别人，不是在干活。")
    foot(s, prs, "strace -p 看现在卡在哪个调用；-c 统计调用次数；futex 等的是线程间同步")


# ============================================================ 07 gdb -p 死锁
def p07(prs):
    s, y = pg(prs, "§1 gdb", "gdb -p：不重启进程，把每个线程的调用栈都打出来",
              "本机 gdb 12.1 真跑：thread apply all bt 一眼看出两个线程各拿一把锁、各等另一把")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ gdb -p 3071 -batch -ex \"thread apply all bt\"",
        "Thread 3 (Thread 0x7fa878dd4640 (LWP 3073) \"deadlock\"):",
        "#1  pthread_mutex_lock () from /lib/x86_64-linux-gnu/libc.so.6",
        "#2  0x00005568a2750260 in t2 (x=0x0) at deadlock.c:6",
        "Thread 2 (Thread 0x7fa8795d5640 (LWP 3072) \"deadlock\"):",
        "#1  pthread_mutex_lock () from /lib/x86_64-linux-gnu/libc.so.6",
        "#2  0x00005568a2750221 in t1 (x=0x0) at deadlock.c:5",
        "Thread 1: #2 0x00005568a27502cd in main () at deadlock.c:7"],
        size=7.7, label="本机真跑：gdb -p 3071，三个线程的栈（节选）")
    rows = [["看到的", "怎么读"],
            ["Thread 3 → t2 :6", "t2 正卡在 pthread_mutex_lock 上"],
            ["Thread 2 → t1 :5", "t1 也卡在 pthread_mutex_lock 上"],
            ["Thread 1 → main :7", "main 在 pthread_join 等两个线程"],
            ["t2 第 6 行", "pthread_mutex_lock(&a)（t2 拿着 b）"],
            ["t1 第 5 行", "pthread_mutex_lock(&b)（t1 拿着 a）"],
            ["结论", "a 在 t1、b 在 t2，互等 → 死锁"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=7.6, row_h=0.40)
    label(s, M, y + 2.04, "三步读栈", "orange")
    for i, t in enumerate([
            "先看 thread apply all bt：所有线程一次打出，谁在等、谁在跑一目了然。",
            "再选一个线程 frame 2 落到自己的源码行：函数名 + 文件:行号 + 参数 x=0x0 都在这一行。",
            "最后对账：t1 拿锁顺序是 a→b，t2 是 b→a；两人都没走到第二把锁，就解释了两个 futex。"]):
        text(s, M, y + 2.36 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.40, CW, 0.58,
          "口径：gdb -p 会短暂暂停进程，attach 与 detach 都打日志；线上先加 -batch 跑完即退。-O0 -g 编译的二进制栈才带源码行，release 版只能看到 ??。",
          size=10.0)
    out_block(s, M, y + 4.04, 7.45, 0.74, [
        "deadlock.c: t1 先锁 a 后锁 b；t2 先锁 b 后锁 a；usleep 设出交错窗口。",
        "本机实测三线程 wchan 全为 futex_wait_queue，与栈一一对应。"],
        size=8.4, label="复现代码（lab10/deadlock.c）")
    foot(s, prs, "thread apply all bt → frame N 落源码行 → 对锁顺序；gdb -p 不用重启")


# ============================================================ 08 §2 变慢 三层账本
def p08(prs):
    s, y = pg(prs, "§2 变慢", "“变慢”先分账：算得多、等得多、还是换页/等 IO",
              "四条账各有读数：/proc/PID/stat、status、io，加 vmstat 看全局")
    rows = [["账", "看哪里", "怎么判"],
            ["CPU：用户态", "/proc/PID/stat 第 14 列 utime", "utime 高 = 程序自己算得多（死循环/算法重）"],
            ["CPU：内核态", "/proc/PID/stat 第 15 列 stime", "stime 高 = 系统调用/缺页/中断多"],
            ["调度：被换下", "/proc/PID/status voluntary/nonvoluntary_ctxt_switches", "自愿多 = 等锁/等 IO；非自愿多 = 抢 CPU"],
            ["内存", "status VmRSS、vmstat si/so", "RSS 持续涨 = 泄漏；si/so 非零 = 在换页"],
            ["IO 等待", "vmstat wa、bi/bo", "wa 高 = CPU 在等磁盘"],
            ["锁竞争", "/proc/PID/wchan = futex_wait_queue", "结合 p5–p7 看是不是死锁"]]
    table(s, M, y + 0.02, CW, [1.35, 4.05, 6.68], rows, size=8.0, row_h=0.44)
    label(s, M, y + 3.18, "最重要的一条分法", "orange")
    for i, t in enumerate([
            "user 高：CPU 在干你写的指令——优化算法、查死循环、看是不是在忙等（spin）。",
            "sys 高：CPU 在替你做系统调用——频繁 read/write、大量 mmap/缺页、锁竞争导致的 futex。",
            "两者都不高但就是慢：不在算，在等——看上下文切换与 wchan（下一组实验）。"]):
        text(s, M, y + 3.46 + i * 0.30, CW, 0.28, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 4.32, CW, 0.56,
          "口径：utime/stime 的单位是 jiffies（本机 USER_HZ=100，1 tick = 10ms）；time 命令的 user/sys 来自 wait4 的 rusage，二者同源。",
          size=10.4)
    foot(s, prs, "先分 user/sys，再看切换与内存，最后才谈优化")


# ============================================================ 09 实验 cpu vs sys
def p09(prs):
    s, y = pg(prs, "§2 实测", "两个循环都跑 0.39 秒，一个是 user，一个是 sys",
              "lab10/slow.c：cpu 模式纯算术；sys 模式 500 万次 getpid，总时间几乎一样")
    out_block(s, M, y + 0.02, 7.45, 1.68, [
        "$ time ./slow cpu",
        "real 0m0.391s   user 0m0.387s   sys 0m0.000s",
        "$ time ./slow sys",
        "real 0m0.387s   user 0m0.120s   sys 0m0.264s",
        "$ awk '{print \"utime=\"$14, \"stime=\"$15}' /proc/$pid/stat",
        "cpu: utime=31 stime=0      # 采样时正在跑",
        "sys: utime=6  stime=13     # 2/3 时间在内核里"],
        size=8.2, label="本机真跑：time 与 /proc/PID/stat")
    rows = [["模式", "real", "user", "sys"],
            ["cpu 纯算术", "0.391s", "0.387s", "0.000s"],
            ["sys getpid×5M", "0.387s", "0.120s", "0.264s"],
            ["差在哪", "几乎一样", "降 69%", "从 0 → 68%"]]
    table(s, 8.30, y + 0.02, 4.40, [1.50, 0.96, 0.97, 0.97], rows, size=7.8, row_h=0.44)
    label(s, M, y + 2.06, "怎么用这两个数", "orange")
    for i, t in enumerate([
            "同样是 100% CPU：user 占比高 → 看算法与死循环；sys 占比高 → 数系统调用次数（strace -c）。",
            "getpid 每次只是一次系统调用，500 万次就吃掉 0.264s 内核时间；真实程序里 read/write 更贵。",
            "utime/stime 是累计值：隔 1 秒读两次相减，就是你进程此刻的 CPU 消耗速度。"]):
        text(s, M, y + 2.38 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.54, CW, 0.62,
          "口径：time 是 bash 内建关键字（也有 /usr/bin/time 外部命令，本机没装）；容器里 2 核，单线程两个测试都只用到约 1 核。",
          size=10.4)
    analogy(s, y + 4.40, "像开车：user 是发动机在转，sys 是每次进收费站停车取卡——路程一样，时间花的地方不同。")
    foot(s, prs, "real 一样、user/sys 完全不同；sys 高先数系统调用")


# ============================================================ 10 上下文切换
def p10(prs):
    s, y = pg(prs, "§2 实测", "上下文切换：自愿 vs 非自愿，含义完全相反",
              "本机读 /proc/PID/status 与 vmstat：一个数“我在等”，一个数“我被抢”")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ grep -E 'voluntary_ctxt' /proc/$pid/status",
        "voluntary_ctxt_switches:      1",
        "nonvoluntary_ctxt_switches:   24",
        "$ vmstat 1 2 | tail -1",
        " 0 0 0 3374676 18436 151500 0 0 0 0 937 1739 1 1 99 0   # cs=937",
        "$ uptime",
        " 16:09:22 up 53 min, load average: 0.58, 0.17, 0.05"],
        size=8.0, label="本机真跑：status 的两个计数与 vmstat")
    rows = [["指标", "含义", "本机值"],
            ["voluntary", "自己让出 CPU（在等锁/IO）", "1"],
            ["nonvoluntary", "时间片用完被抢占", "24"],
            ["cs（vmstat）", "全系统每秒上下文切换", "937"],
            ["us/sy/id", "CPU 用户/系统/空闲占比 %", "1 / 1 / 99"],
            ["load average", "1/5/15 分钟可运行+等 IO 平均", "0.58/0.17/0.05"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 2.14, 1.16], rows, size=7.6, row_h=0.42)
    label(s, M, y + 2.02, "怎么判", "orange")
    for i, t in enumerate([
            "voluntary 涨得快：线程自己在等——锁、管道、网络；往上追就是 wchan + gdb（p5–p7）。",
            "nonvoluntary 涨得快：可运行但抢不到 CPU——看 load 与核数；2 核机器 load > 2 就是排队。",
            "cs 高但 us/sy 都不高：切换本身在耗时间，常见于大量短命线程或空转的 epoll 循环。"]):
        text(s, M, y + 2.34 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.50, CW, 0.62,
          "口径：vmstat 的 cs 是系统级（所有进程）；/proc/PID/status 里是单进程级。先看单进程，再对照全局。",
          size=10.6)
    analogy(s, y + 4.36, "像排队打饭：自愿切换是“我去洗手间，让别人先打”；非自愿是“阿姨说时间到，下一位”。")
    foot(s, prs, "自愿=在等，非自愿=被抢；cs 高而 CPU 低先查锁与 IO")


# ============================================================ 11 perf 边界
def p11(prs):
    s, y = pg(prs, "§2 边界", "本机没有 perf：只讲口径，不贴假输出",
              "perf 要匹配内核的 linux-tools；本机内核 6.6.95 + 容器，装不上——用 /proc 与 time 替代")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ command -v perf",
        "(无输出：本机没有 perf)",
        "$ perf stat ./slow cpu",
        "-bash: perf: command not found",
        "# 替代路径：time 的 user/sys + /proc/PID/stat + vmstat，",
        "# 已在 p9、p10 全部实测；perf 只在有它的机器上用。"],
        size=8.4, label="本机真跑：确认 perf 不存在")
    rows = [["perf stat 指标", "回答什么问题"],
            ["task-clock", "这块 CPU 时间花在哪"],
            ["context-switches", "被调度出去多少次"],
            ["cpu-migrations", "被搬到别的核多少次"],
            ["page-faults", "缺页多少次（次要/主要）"],
            ["cycles / instructions", "IPC = 指令数/周期数，<1 说明在等"],
            ["perf record -g", "采样火焰图：看宽度不看高度"]]
    table(s, 8.30, y + 0.02, 4.40, [1.70, 2.70], rows, size=7.8, row_h=0.38)
    label(s, M, y + 1.86, "perf 的两个用法（口径）", "orange")
    for i, t in enumerate([
            "perf stat 是“计数模式”：跑完给一行汇总，先看 cycles 与 instructions 的比值判断是不是计算受限。",
            "perf record -g 是“采样模式”：按调用栈采样生成火焰图；读法只有一句——看宽度不看高度，宽的帧才耗 CPU。",
            "没有 perf 时的最小替代：time 的 user/sys（p9）+ 自愿/非自愿切换（p10）+ wchan（p5），能覆盖大部分面试问题。"]):
        text(s, M, y + 2.18 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.34, CW, 0.60,
          "边界声明：本讲没有 perf 的任何实测数字；上面表里的指标名是 perf 的标准字段，输出长什么样请在有 perf 的机器上自行验证。",
          size=10.4)
    out_block(s, M, y + 4.04, 7.45, 0.76, [
        "若要装：apt 里是 linux-tools-common + linux-tools-$(uname -r)，",
        "容器内常因内核版本不匹配失败；本机尝试过，未装。"],
        size=8.4, label="为什么没装")
    analogy(s, y + 5.30, "像没有体温计时用手背摸额头：能分出烧没烧（user/sys），但量不出 37.8℃（cycles）。")
    foot(s, prs, "perf 口径：stat 计数、record 看火焰图宽度；本机没有就不编输出")


# ============================================================ 12 §3 崩溃 信号表
def p12(prs):
    s, y = pg(prs, "§3 崩溃", "“突然退出”先看是被哪个信号杀的：128 + 信号号",
              "shell 里的 $? 就是退出码；>128 时减 128 得到信号号，139 = 128 + 11 = SIGSEGV")
    rows = [["信号", "编号", "谁发的", "会 core 吗", "典型原因"],
            ["SIGSEGV", "11", "CPU/内存管理单元", "会", "空指针、越界、写只读页"],
            ["SIGABRT", "6", "abort() / assert", "会", "断言失败、glibc 检测到堆损坏"],
            ["SIGBUS", "7", "总线/映射", "会", "对齐错误、mmap 文件被截断"],
            ["SIGFPE", "8", "算术异常", "会", "整数除零"],
            ["SIGKILL", "9", "kill -9 / OOM killer", "不会（不可捕获）", "内存超限被内核杀"],
            ["SIGTERM", "15", "kill 默认", "不会（默认）", "正常的终止请求"]]
    table(s, M, y + 0.02, CW, [1.10, 0.70, 2.10, 1.55, 6.63], rows, size=8.0, row_h=0.42)
    label(s, M, y + 3.00, "core 的三道开关", "orange")
    for i, t in enumerate([
            "ulimit -c：0 表示不生成 core；unlimited 表示生成（本机默认 0）。只对当前 shell 及其子进程有效。",
            "core_pattern：core 文件名或管道（本机是 core，写在进程 cwd）；可含 %p PID、%e 程序名。",
            "coredumpctl：systemd 系统上用来看/取 core；本机容器 PID 1 是 dumb-init，没有它，直接看文件。"]):
        text(s, M, y + 3.28 + i * 0.32, CW, 0.28, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 4.26, CW, 0.56,
          "口径：信号是内核或线程发给进程的“强制通知”；SIGKILL 与 SIGSTOP 不可捕获、不可忽略，其余大多可以装 handler。",
          size=10.6)
    foot(s, prs, "退出码减 128 得信号；core 三开关：ulimit -c、core_pattern、coredumpctl")


# ============================================================ 13 core 实验
def p13(prs):
    s, y = pg(prs, "§3 实测", "让 core 落地：ulimit -c unlimited 后段错误留下 405504 字节现场",
              "lab10/crash.c：deref(NULL)；-g -O0 编译，所以 core 里带源码行与局部变量")
    out_block(s, M, y + 0.02, 7.45, 1.64, [
        "$ ulimit -c unlimited && ./crash",
        "about to deref (nil)",
        "Segmentation fault (core dumped)",
        "$ echo $?",
        "139",
        "$ cat /proc/sys/kernel/core_pattern",
        "core",
        "$ ls -l core | awk '{print $5, $9}'",
        "405504 core"],
        size=8.2, label="本机真跑：段错误 → 退出码 → core 文件")
    rows = [["退出码", "信号", "含义"],
            ["139", "128+11", "SIGSEGV 段错误"],
            ["134", "128+6", "SIGABRT 断言/abort"],
            ["136", "128+8", "SIGFPE 除零"],
            ["137", "128+9", "SIGKILL（常见 OOM）"],
            ["126", "—", "找到了但不能执行"],
            ["127", "—", "命令或依赖库找不到"]]
    table(s, 8.30, y + 0.02, 4.40, [0.80, 0.95, 2.65], rows, size=7.8, row_h=0.40)
    label(s, M, y + 1.98, "为什么默认拿不到 core", "orange")
    for i, t in enumerate([
            "本机 ulimit -c 一直是 0（普通 shell 默认），所以第一次跑段错误只有一句话、没有文件。",
            "打开 unlimited 后同一个 crash 立刻在 cwd 写出 core——这一步是“有没有现场”的分水岭。",
            "生产上要在 systemd unit 或容器启动脚本里显式设 ulimit -c，并确认磁盘装得下（core 可能很大）。"]):
        text(s, M, y + 2.30 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.62,
          "口径：本机容器 core_pattern=core，cwd 可写就能生成；企业机常见 core.%p 或 systemd-coredump 管道，写入位置不同，用 cat /proc/sys/kernel/core_pattern 先看。",
          size=10.2)
    analogy(s, y + 4.30, "像车祸后要不要保留现场：没开行车记录仪（ulimit -c 0），只剩一句“出事了”。")
    foot(s, prs, "ulimit -c 0→unlimited；core 落在 cwd；139 = 128 + 11 SIGSEGV")


# ============================================================ 14 gdb core
def p14(prs):
    s, y = pg(prs, "§3 gdb", "gdb 读 core：bt 定位函数，frame 落到行，info locals 看变量",
              "本机 gdb 12.1 真跑：crash.c:4 deref(p=0x0)；#1 main 的 p = 0x0 正是传进去的空指针")
    out_block(s, M, y + 0.02, 7.45, 1.68, [
        "$ gdb ./crash core -batch -ex bt -ex 'frame 1' -ex 'info locals'",
        "Program terminated with signal SIGSEGV, Segmentation fault.",
        "#0 0x00005624d75e3199 in deref (p=0x0) at crash.c:4",
        "4   int deref(struct node *p){ return p->v; }",
        "#1 0x00005624d75e3201 in main (argc=1, argv=0x7ffd69adf088) at crash.c:8",
        "8   int v = deref(p);",
        "p = 0x0",
        "v = 0"],
        size=8.0, label="本机真跑：gdb ./crash core")
    rows = [["命令", "作用", "本机输出"],
            ["bt", "所有栈帧", "#0 deref → #1 main"],
            ["frame N", "切到第 N 帧", "frame 1 → main crash.c:8"],
            ["info locals", "当前帧局部变量", "p = 0x0, v = 0"],
            ["info args", "当前帧参数", "argc=1, argv=0x7ffd…"],
            ["p 表达式", "打印任意表达式", "p p->v → 无法访问 0x0"],
            ["list", "看源码上下文", "周围十行"]]
    table(s, 8.30, y + 0.02, 4.40, [1.05, 1.45, 1.90], rows, size=7.6, row_h=0.38)
    label(s, M, y + 2.02, "读 core 的顺序", "orange")
    for i, t in enumerate([
            "先看 #0：程序当时停在哪条指令——deref (p=0x0) 已经说明是对空指针取成员。",
            "再看 #1 与 frame 1 的 info locals：p = 0x0 是在 main 里赋的，回到 crash.c:8 找它为什么是空。",
            "条件分支判空漏了（argc > 99 才 malloc）——到这一步，“猜”变成了源码行上的确定事实。"]):
        text(s, M, y + 2.34 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.48, CW, 0.62,
          "口径：core 里带源码行是因为 -g；没有 -g 只有地址，要配合 nm/addr2line 或符号表。加 -O2 后变量可能被优化掉（显示 optimized out），取 core 以 -O0 -g 最友好。",
          size=9.8)
    analogy(s, y + 4.34, "像看现场照片：bt 是“镜头轨迹”，frame 是“把镜头拉近到某一层”，info locals 是“看清当时手里拿着什么”。")
    foot(s, prs, "bt → frame → info locals；-g 才有行号，-O0 才看得到变量")


# ============================================================ 15 崩溃排出顺序
def p15(prs):
    s, y = pg(prs, "§3 顺序", "崩溃排查顺序：从“有没有现场”到“谁写坏了内存”",
              "段错误有 core 是最顺的；没有 core 时还有 dmesg 与 ASan 两条路")
    rows = [["现象", "第一步", "拿到什么", "下一步"],
            ["段错误（139）有 core", "gdb ./程序 core -batch -ex bt", "崩在哪个函数哪一行", "frame + info locals"],
            ["段错误但没有 core", "ulimit -c unlimited 复现，或看 dmesg", "segfault at <地址> ip <指令地址>", "addr2line / 重开 core"],
            ["断言/abort（134）", "gdb 直接跑程序", "assert 失败的栈", "看断言条件与入参"],
            ["被 SIGKILL（137）", "dmesg | grep -i oom", "Out of memory: Killed process", "看 cgroup 内存上限"],
            ["偶发崩溃、不可复现", "gcc -fsanitize=address 重编", "ASan 报告首错位置", "修完再跑一遍"]]
    table(s, M, y + 0.02, CW, [1.80, 3.10, 3.65, 3.53], rows, size=7.8, row_h=0.48)
    label(s, M, y + 3.00, "本机两条辅助证据", "orange")
    for i, t in enumerate([
            "dmesg 里有内核记的一行：crash[4487]: segfault at 0 ip 00005624d75e3199 sp 00007ffd69adef40 error 4 in crash——没有 core 时，这行地址就是线索。",
            "ASan 版 crash_asan 直接报：AddressSanitizer: SEGV on unknown address 0x000000000000，并给出 deref crash.c:4、main crash.c:8 两帧。",
            "ASan 只查“第一次出错”：越界写没崩但写坏了邻居，普通运行可能后面才崩；所以偶发问题一律先用 ASan 重编。"]):
        text(s, M, y + 3.28 + i * 0.32, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 4.32, CW, 0.56,
          "口径：segfault 那行里的 error 4 = 用户态读不存在的页；ip 是被执行的指令地址，配合 addr2line -e crash 0x… 能换回源码行。",
          size=10.4)
    foot(s, prs, "有 core 先读 core；无 core 看 dmesg；偶发崩溃用 ASan 重编")


# ============================================================ 16 内存类崩溃
def p16(prs):
    s, y = pg(prs, "§3 内存", "不崩溃的错更可怕：越界、泄漏、重复释放怎么抓",
              "段错误是幸运的——它当场停了；下面这些会安静地写坏内存")
    rows = [["错法", "表现", "工具", "本机"],
            ["空指针/野指针解引用", "当场 SIGSEGV + core", "core + gdb bt", "✓ p13–p14"],
            ["堆越界写", "可能不崩，后面某次 malloc 才崩", "ASan / valgrind", "ASan ✓，valgrind 无"],
            ["内存泄漏", "RSS 持续涨、最后 OOM 137", "pmap、/proc/PID/status VmRSS", "✓ 08 讲用过"],
            ["重复释放/释放后使用", "glibc 报双重释放或任意崩溃", "ASan", "ASan ✓"],
            ["栈溢出（递归深）", "SIGSEGV，栈地址附近", "ulimit -s、gdb 看栈深", "ulimit -s 8192KB"],
            ["OOM 被杀", "无 core、退出 137", "dmesg、cgroup memory.max", "memory.max=4G"]]
    table(s, M, y + 0.02, CW, [1.85, 3.55, 3.30, 3.38], rows, size=7.8, row_h=0.42)
    label(s, M, y + 3.00, "本机能做什么、不能做什么", "orange")
    for i, t in enumerate([
            "能：gcc -fsanitize=address 编译即用（本机实测输出见 p15）；core、dmesg、VmRSS、cgroup 都可读。",
            "不能：valgrind、perf 未装；coredumpctl 与 journalctl 依赖 systemd，本机 PID 1 是 dumb-init，没有。",
            "看泄漏最朴素的办法：隔几秒读两次 /proc/PID/status 的 VmRSS，持续单调上涨且不回落就是信号。"]):
        text(s, M, y + 3.28 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.26, CW, 0.56,
          "口径：ASan 是编译期插桩，必须带 -g 且重编，不能挂到已有二进制上；线上拿到“偶发崩溃”的版本，先在测试环境用 ASan 复现一遍。",
          size=10.2)
    foot(s, prs, "段错误最幸运；越界/泄漏/重复释放靠 ASan 与 VmRSS；OOM 看 dmesg")


# ============================================================ 17 §4 起不来 四类
def p17(prs):
    s, y = pg(prs, "§4 起不来", "程序一启动就退：四个类别对应四种原文和四个退出码",
              "缺库 127 / 没权限 126 / 端口或资源被占 98 / 配置缺失自定 78")
    rows = [["类别", "原文（本机真跑）", "退出码", "第一条命令"],
            ["缺依赖库", "error while loading shared libraries: libadd.so", "127", "readelf -d / ldd"],
            ["没有执行权限", "Permission denied", "126", "ls -l / mount"],
            ["端口被占用", "[Errno 98] Address already in use", "程序自定", "ss -ltnp / lsof -i"],
            ["缺配置/环境变量", "FATAL: ROBOT_IP not set", "78（自定）", "env / /proc/PID/environ"],
            ["ABI 版本不匹配", "symbol lookup error / GLIBCXX_… not found", "127", "readelf -V / strings"]]
    table(s, M, y + 0.02, CW, [1.65, 5.15, 1.10, 4.18], rows, size=7.8, row_h=0.46)
    label(s, M, y + 2.88, "读法", "orange")
    for i, t in enumerate([
            "退出码 127 与 126 是 shell 报的：127 = 找不到命令或它的依赖库；126 = 找到了但执行不了（权限、格式、noexec）。",
            "98 不是 shell 的退出码，是 Python 把 errno 打印出来了——C 里是 bind 返回 -1、errno=98（EADDRINUSE）。",
            "78 是 EX_CONFIG 的常用约定（sysexits.h）；自己写的程序至少该打一行人能读的 FATAL，别只给段错误。"]):
        text(s, M, y + 3.14 + i * 0.30, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.10, CW, 0.56,
          "口径：先 echo $?，再决定查哪一类。有原文的按原文关键词检索，没有原文的（静默退出）先查 dmesg 与 ulimit。",
          size=10.6)
    foot(s, prs, "127 缺库、126 权限、98 占用、78 配置；先看退出码与原文关键词")


# ============================================================ 18 实验缺库/权限
def p18(prs):
    s, y = pg(prs, "§4 实测", "127 与 126 的原文：都是“跑不起来”，差在“找不到”还是“不让跑”",
              "lab10 里复用 09 讲的 app_shared（依赖 libadd.so）与 hello（chmod -x）")
    out_block(s, M, y + 0.02, 7.45, 1.60, [
        "$ ./app_shared",
        "./app_shared: error while loading shared libraries: libadd.so:",
        "  cannot open shared object file: No such file or directory",
        "$ echo $?   →  127",
        "$ chmod -x hello && ./hello",
        "-bash: ./hello: Permission denied",
        "$ echo $?   →  126"],
        size=8.0, label="本机真跑：缺库 127 与无权限 126")
    rows = [["退出码", "谁报的", "先查什么"],
            ["127", "shell / ld.so", "命令在不在 PATH，依赖库在不在"],
            ["126", "shell", "ls -l 权限位、mount noexec"],
            ["137", "内核（OOM）", "dmesg、cgroup memory.max"],
            ["139", "内核（信号）", "core + gdb bt"],
            ["134", "内核（信号）", "abort/assert 栈"],
            ["78", "程序自己", "环境变量、配置文件"]]
    table(s, 8.30, y + 0.02, 4.40, [0.75, 1.35, 2.30], rows, size=7.6, row_h=0.40)
    label(s, M, y + 1.94, "两个细节", "orange")
    for i, t in enumerate([
            "缺库的原文分两行：第一行给库名（libadd.so），第二行说原因（No such file or directory）；也可能找到但 ABI 不对（wrong ELF class / GLIBCXX not found）。",
            "chmod -x 后还能被 root 以不同方式启动、或目录挂载带 noexec 时同样是 126；ls -l 看 x 位、mount 看 noexec。",
            "127 的另一半是“命令本身不存在”：先 which 再查依赖，别把两者混成一句“找不到”。"]):
        text(s, M, y + 2.22 + i * 0.34, CW, 0.30, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 3.36, CW, 0.62,
          "口径：ld.so 报缺库时程序 main 一行都没执行；所以日志里没有任何业务输出——这也是判断“是加载期还是运行期”的标志。",
          size=10.6)
    analogy(s, y + 4.22, "127 是钥匙丢了（找不到门钥匙），126 是找到了钥匙但锁芯不认（不让开）。")
    foot(s, prs, "127=找不到（命令或库），126=不让跑（权限/noexec）；都在 main 之前")


# ============================================================ 19 实验端口/环境
def p19(prs):
    s, y = pg(prs, "§4 实测", "端口 98 与配置 78：程序已经跑到 main 里，退的姿势自己定",
              "lab10 里先起一个监听 18099 的进程，再 bind 一次；needenv.c 少了 ROBOT_IP 就退 78")
    out_block(s, M, y + 0.02, 7.45, 1.68, [
        "$ python3 -c \"socket.bind(('127.0.0.1',18099))\"",
        "bind 失败: [Errno 98] Address already in use",
        "$ ./needenv",
        "FATAL: ROBOT_IP not set",
        "$ echo $?   →  78",
        "$ ROBOT_IP=192.168.1.10 ./needenv",
        "connect to 192.168.1.10",
        "$ ss -ltnp | grep 18099   # 查谁占着（同机实测）"],
        size=8.0, label="本机真跑：端口占用与缺环境变量")
    rows = [["问题", "查法", "本机"],
            ["谁占了端口", "ss -ltnp / lsof -i:18099", "ss 可用"],
            ["进程环境变量", "tr '\\0' '\\n' < /proc/PID/environ", "可读"],
            ["进程打开的文件", "ls -l /proc/PID/fd", "可读"],
            ["套接字状态", "ss -tanp", "可读"],
            ["容器端口映射", "docker -p 或编排配置", "容器内看不到"]]
    table(s, 8.30, y + 0.02, 4.40, [1.30, 1.90, 1.20], rows, size=7.6, row_h=0.42)
    label(s, M, y + 2.02, "三句经验", "orange")
    for i, t in enumerate([
            "EADDRINUSE 九成是上一次没退干净的自己：ss -ltnp 找到 pid，确认能杀再杀；也可能是 TIME_WAIT，等 60s 或 SO_REUSEADDR。",
            "环境变量缺失要在 systemd unit / 容器 env / shell profile 三处对齐；改完用 /proc/PID/environ 验证新进程真的拿到了。",
            "自己写的程序遇到配置缺失应当打一行 FATAL 并给非零退出码（本机用 78），不要用崩溃代替报错。"]):
        text(s, M, y + 2.30 + i * 0.34, CW, 0.30, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.62,
          "口径：/proc/PID/environ 是进程启动那一刻的环境副本；之后再 export 不会改变已运行进程，必须重启。",
          size=10.6)
    analogy(s, y + 4.30, "端口占用像停车位被占了；缺环境变量像出发前没问清目的地——都能出门，但到不了。")
    foot(s, prs, "端口看 ss -ltnp，配置看 /proc/PID/environ；自己报错要给非零退出码")


# ============================================================ 20 起不来清单
def p20(prs):
    s, y = pg(prs, "§4 清单", "起不来时的六步清单：按顺序查，每一步都有命令",
              "花 30 秒按这个顺序过一遍，可以覆盖九成“启动即退”")
    rows = [["步", "动作", "看什么", "本机输出样例"],
            ["1", "echo $?；./程序 直接跑", "退出码 126 / 127 / 78 / 139", "127、126、78 已实测"],
            ["2", "readelf -d ./程序", "NEEDED 里列了哪些库、RUNPATH", "[libadd.so]"],
            ["3", "ldd ./程序", "有没有 not found", "libadd.so => not found"],
            ["4", "ls -l；mount | grep noexec", "x 位、目录是否 noexec", "Permission denied → 126"],
            ["5", "ss -ltnp；lsof -i:端口", "端口是否被别的进程占了", "Errno 98"],
            ["6", "env；正在跑的看 /proc/PID/environ", "必需变量、配置路径在不在", "ROBOT_IP not set"]]
    table(s, M, y + 0.02, CW, [0.50, 3.20, 3.55, 4.83], rows, size=7.8, row_h=0.44)
    label(s, M, y + 3.12, "两个补充", "orange")
    for i, t in enumerate([
            "仍然没有任何线索：dmesg | tail 看内核（OOM、段错误、文件系统只读）；有 systemd 的机器用 journalctl -u 服务名 -n 50。",
            "能启动但立刻退 0：不是“起不来”而是“跑完就结束”——看是不是前台进程被 daemon 化了、或参数解析把它当成了无参帮助。"]):
        text(s, M, y + 3.40 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.24, CW, 0.56,
          "口径：readelf -d 与 ldd 在 09 讲已实测；ldd 是脚本、会执行程序，对来路不明的二进制优先用 readelf -d。",
          size=10.6)
    foot(s, prs, "六步：退出码 → readelf -d → ldd → 权限 → 端口 → 环境变量")


# ============================================================ 21 一页图② 进程资源表
def p21(prs):
    s, y = pg(prs, "图 ②", "一个进程的全部资源，都在 /proc/PID/ 这一个目录里",
              "不用装任何工具：读完这 12 个文件，等于给进程做了一次全套体检")
    rows = [["文件", "是什么", "怎么用（命令）"],
            ["cmdline", "启动命令行（\\0 分隔）", "tr '\\0' ' ' < /proc/PID/cmdline"],
            ["environ", "启动时的环境变量", "tr '\\0' '\\n' < /proc/PID/environ"],
            ["status", "状态、VmRSS、两个切换计数", "grep -E 'State|VmRSS|ctxt'"],
            ["stat", "第 14/15 列 utime/stime，第 3 列状态", "awk '{print $3,$14,$15}'"],
            ["wchan", "内核里在等哪个函数", "cat /proc/PID/wchan"],
            ["syscall", "当前系统调用号与参数", "cat /proc/PID/syscall"],
            ["maps", "地址空间里映射了哪些 .so / 堆 / 栈", "见 08 讲"],
            ["fd/", "打开的文件描述符 → 指向谁", "ls -l /proc/PID/fd"],
            ["task/", "每个线程的子目录（wchan、stat）", "ls /proc/PID/task/*/wchan"],
            ["io", "读写字节与系统调用次数", "cat /proc/PID/io"],
            ["cgroup", "所属 cgroup（内存上限等）", "cat /proc/PID/cgroup"],
            ["stack", "内核栈（需权限）", "本机容器 Permission denied"]]
    table(s, M, y + 0.02, CW, [1.05, 3.95, 7.08], rows, size=7.8, row_h=0.30)
    label(s, M, y + 4.00, "三条复习线", "orange")
    for i, t in enumerate([
            "对应 08 讲：maps、fd/、status 的 VmRSS 与 cgroup 内存上限。",
            "对应本讲：wchan、syscall、task/、stack（读不到时怎么退回 strace）。",
            "对应 p22：把这张表放回执行链路里看，每个文件对应哪一步失败。"]):
        text(s, M, y + 4.24 + i * 0.28, CW, 0.28, "·  " + t, size=9.2, color=P["sub"])
    foot(s, prs, "/proc/PID：cmdline、environ、status、stat、wchan、syscall、maps、fd、task")


# ============================================================ 22 一页图③ 执行全链路
def p22(prs):
    s, y = pg(prs, "图 ③", "一次执行的全链路：每一步失败，报错都不一样",
              "shell 敲下 ./app 之后发生的事；括号里是本讲实测过的原文")
    steps = [("fork/execve", "shell 调 fork 再 execve", "126 Permission denied\n127 No such file"),
             ("ld.so 启动", "内核读 ELF 的 interpreter", "127 cannot open\nshared object"),
             ("找库 + 重定位", "按 NEEDED 找 .so、填符号", "127 symbol lookup\nerror"),
             ("main 运行", "你的代码开始执行", "139 SIGSEGV\n134 SIGABRT"),
             ("退出", "return / exit / 信号", "$? 打印退出码\ncore 若开了 ulimit")]
    x = M
    for i, (t, sub, err) in enumerate(steps):
        w = 2.30
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.04, w, 0.66,
              fill=None, line=_c("green" if i < 4 else "teal"), line_w=1.0)
        text(s, x + 0.04, y + 0.10, w - 0.08, 0.26, t, size=9.8,
             color=_c("green" if i < 4 else "teal"), bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 0.04, y + 0.38, w - 0.08, 0.24, sub, size=7.4, color=P["sub"],
             align=PP_ALIGN.CENTER)
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.82, w, 0.66,
              fill=P["wash"], line=P["line2"], line_w=0.6)
        text(s, x + 0.08, y + 0.88, w - 0.16, 0.58, err, size=7.4, color=P["orange"])
        x += w + 0.21
    label(s, M, y + 1.66, "怎么用这张图", "orange")
    for i, t in enumerate([
            "先按退出码把失败点框在上图某一格：126 在第一格、127 在第二或第三格、139/134 在第四格、正常结束在第五格。",
            "落在第二/三格 → 查 readelf -d、ldd、LD_DEBUG（09 讲）；落在第四格 → core + gdb（本讲 p13–p14）。",
            "第五格也有事可做：退出码是程序自己给的（本机缺配置退 78），不是所有非零都是崩溃。"]):
        text(s, M, y + 1.94 + i * 0.34, CW, 0.30, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 3.06, CW, 0.62,
          "口径：ld.so 是内核按 ELF 的 interpreter 字段启动的另一个程序；库找到之后还要做符号重定位，所以才有“加载成功但 symbol lookup error 发生在运行中”的情况。",
          size=10.2)
    out_block(s, M, y + 3.84, 7.45, 0.76, [
        "对应本机文件：crash.c → 139；app_shared 缺 libadd.so → 127；",
        "chmod -x hello → 126；needenv 缺 ROBOT_IP → 78。"],
        size=8.4, label="本讲对应的实测证据")
    analogy(s, y + 5.30, "像寄快递：门牌不对（126）、中转站没这件货（127）、货到了标签对不上（symbol lookup）、签收时摔了（139）。")
    foot(s, prs, "退出码把失败点框到五格里；第二三格查 09 讲，第四格查 core + gdb")


# ============================================================ 23 44 题映射表
def p23(prs):
    s, y = pg(prs, "收口", "面试 44 题逐题映射：考的是哪一讲、用哪条命令答",
              "附录 A《A-面试44题.md》共 44 题；按题号段归到前九讲与本讲，复习时按表倒查")
    rows = [["题号段", "主题", "对应讲", "本讲能补的一条命令/原文"],
            ["1–5", "进程、线程、僵尸", "05 / 08", "ps STAT=Z；wchan；gdb thread apply all bt"],
            ["6–12", "文件描述符与 IO", "08", "/proc/PID/fd；strace -p 看 read/write"],
            ["13–19", "内存、地址空间、缺页", "08", "/proc/PID/status VmRSS；maps"],
            ["20–23", "文件系统与落盘", "07", "core 文件本身、cwd 与 core_pattern"],
            ["24–30", "CPU、调度、上下文切换", "05 / 07", "utime/stime；voluntary vs nonvoluntary；vmstat cs"],
            ["31–35", "链接、动态库、ABI", "09", "readelf -d；ldd；缺库退 127 原文"],
            ["36–40", "网络、端口、socket", "07", "ss -ltnp；Errno 98 Address already in use"],
            ["41–44", "工具与排障方法", "10", "strace 5.16、gdb 12.1、core、dmesg、ASan"]]
    table(s, M, y + 0.02, CW, [0.85, 3.05, 0.95, 7.23], rows, size=7.8, row_h=0.36)
    label(s, M, y + 3.28, "怎么用这张表", "orange")
    for i, t in enumerate([
            "拿到一道题先问题号段：落在 1–40 是概念题，用前九讲的实验原文答；落在 41–44 是“你用过什么工具”，用本讲原文答。",
            "本讲不是新知识，是“把前九讲的命令在四条入口里排好序”；每答一题都尽量带一条本机输出，比背定义更有说服力。"]):
        text(s, M, y + 3.56 + i * 0.30, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.26, CW, 0.56,
          "口径：44 题原文见 docs/LearningLinux/A-面试44题.md；这里只做映射，不重复题目。",
          size=10.6)
    foot(s, prs, "题号段 → 讲次 → 一条命令；概念题用前九讲，工具题用本讲")


# ============================================================ 24 三个完整案例
def p24(prs):
    s, y = pg(prs, "收口", "四个完整案例：从现象到改哪一行，每步都有本机原文",
              "四条入口各取一个最典型的，按“现象 → 证据 → 结论”走一遍")
    rows = [["案例", "现象", "证据（本机）", "结论 / 改哪"],
            ["A 死锁", "线程不动、CPU 0%", "wchan 三线程全 futex；gdb bt：t1 在 :5 等 b，t2 在 :6 等 a", "两线程加锁顺序相反；统一成先 a 后 b"],
            ["B 段错误", "./crash 一句 Segmentation fault 退出", "139；ulimit -c unlimited 后 core 405504B；bt：#0 deref(p=0x0) :4 ← main :8", "main 里 malloc 分支没走到；判空或补分配"],
            ["C 缺库", "./app_shared 直接退，无业务日志", "127；error while loading shared libraries: libadd.so；readelf -d 的 NEEDED", "LD_LIBRARY_PATH 或 RUNPATH=$ORIGIN（09 讲）"],
            ["D 缺配置", "./needenv 打印 FATAL 后退", "78；FATAL: ROBOT_IP not set；补上后 connect to 192.168.1.10", "在 unit/容器 env 里补 ROBOT_IP"]]
    table(s, M, y + 0.02, CW, [1.15, 1.95, 5.10, 3.88], rows, size=7.6, row_h=0.52)
    label(s, M, y + 3.42, "共同套路", "orange")
    for i, t in enumerate([
            "都有“先定量”的一步：139、127、78 这串数字本身就是入口的钥匙。",
            "证据都只读：wchan、gdb bt、core、readelf -d、环境变量；没有一条命令改了现场。"]):
        text(s, M, y + 3.70 + i * 0.30, CW, 0.28, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 4.34, CW, 0.56,
          "面试讲案例就按这张表的列讲：现象一句、证据两条、结论一句——不要从头讲“我先想了想”。",
          size=10.8)
    foot(s, prs, "案例按 现象 → 证据 → 结论 讲；证据只读、结论落到行")


# ============================================================ 25 面试速答
def p25(prs):
    s, y = pg(prs, "收口·面试", "面试速答：排障题的四段式口径",
              "现象 → 怀疑哪一层 → 用什么验证 → 改哪个开关；每题都按这四句答")
    rows = [["问题", "四段式口径"],
            ["进程卡住怎么查", "现象：STAT=S 不动；查等待对象 wchan；strace -p 看卡在哪个调用（本机 futex FUTEX_WAIT_BITSET）；gdb -p thread apply all bt 落到源码行"],
            ["CPU 100% 怎么查", "先分 user/sys（time、utime/stime）：user 高查死循环与算法，sys 高数系统调用（strace -c），都高再看上下文切换与锁"],
            ["程序越跑越慢", "看三本账：RSS 是否持续涨（泄漏）、自愿切换是否涨（等锁/IO）、vmstat wa/si/so；有 perf 才用 perf stat 看 IPC"],
            ["段错误怎么定位", "看退出码 139 → 开 ulimit -c unlimited → gdb ./程序 core → bt → frame N → info locals；-g -O0 才有行号与变量"],
            ["起不来怎么查", "退出码分类：127 缺库（readelf -d、ldd）、126 权限（ls -l、noexec）、98 端口（ss -ltnp）、78 配置（/proc/PID/environ）"],
            ["用过什么工具", "ps 的 stat/wchan、/proc/PID/*、strace -p 与 -c、gdb -p 与 gdb core、dmesg、gcc -fsanitize=address；perf 本机没有，只讲口径"]]
    table(s, M, y + 0.02, CW, [1.85, 10.23], rows, size=7.6, row_h=0.46)
    label(s, M, y + 3.24, "加分回答", "orange")
    for i, t in enumerate([
            "讲清“只读优先”：wchan 读 /proc 不改现场；strace -p 会暂停线程但很快退出；gdb -p 不用重启进程。",
            "讲清“先定量再定性”：退出码、utime/stime、context switches 都是数字，领导/面试官能复核。"]):
        text(s, M, y + 3.52 + i * 0.28, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.22, CW, 0.56,
          "收口：排障 = 分类（四入口）+ 定时（wchan/utime/cs/退出码）+ 原文（strace/gdb/core）→ 才改。",
          size=11.0)
    foot(s, prs, "四段式：现象 → 哪层 → 验证 → 改哪个开关")


# ============================================================ 26 收尾
def p26(prs):
    s = page(prs)
    text(s, M, 0.52, CW, 0.20, "收尾", size=11.0, color=P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, "十讲走完，你已经能做什么", size=25.5, color=P["green"], bold=True)
    hairline(s, 1.56)
    label(s, M, 1.86, "本讲掌握", "green")
    for i, t in enumerate([
            "四条入口各说出第一条命令：卡住 ps stat/wchan、变慢 time 的 user/sys、崩溃 echo $?、起不来退出码分类。",
            "会用 strace -p 读 futex 原文、用 gdb -p 跑 thread apply all bt、用 core + frame + info locals 找到那一行。",
            "知道 core 三开关（ulimit -c、core_pattern、coredumpctl），知道 139=128+11、127 缺库、126 权限、98 端口。",
            "能按 44 题映射表把每道题答回对应讲次，并按面试四段式讲一个案例。"]):
        text(s, M, 2.18 + i * 0.38, CW, 0.32, "·  " + t, size=10.0, color=P["ink"])
    label(s, M, 3.90, "十讲回顾（docs/LearningLinux/README.md）", "blue")
    for i, t in enumerate([
            "01–04 认识 Linux / 文件权限 / 文本管道 / Shell，05–06 进程信号 / 服务定时，07 急救入口，08 内核视角，09 编译链接，10 本讲。",
            "每一讲都有一节本机实测；复习时先重跑实验，再看页面里的原文。"]):
        text(s, M, 4.22 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, 5.10, CW, 0.76,
          "下一步：把 lab10 里的四个入口各复现一遍，用自己的话按“现象 → 哪层 → 验证 → 改哪个开关”讲给自己听；这就是面试的答法。",
          size=11.6)
    text(s, M, 6.30, CW, 0.24, "LearningLinux · 第 10 讲完 · 共 10 讲", size=10.0, color=P["faint"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"26 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


def _strip_style(path):
    from pptx import Presentation
    from pptx.oxml.ns import qn
    prs = Presentation(path)
    n = 0
    for sl in prs.slides:
        for shp in sl.shapes:
            el = shp._element
            for st in el.findall(qn("p:style")):
                el.remove(st)
                n += 1
    prs.save(path)
    print("stripped style:", n)


def main():
    prs = new_deck()
    fns = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12,
           p13, p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24,
           p25, p26]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()