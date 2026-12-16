# -*- coding: utf-8 -*-
"""08-内核视角：进程、fd 与内存（28 页，教材式）

四节：进程怎么跑起来 → 文件描述符与 IO 多路复用 → 虚拟内存 → 收口。

本机实测证据（/tmp/lx09，Ubuntu 22.04.5 / 内核 6.6.95 / gcc 11.4 / 2 核 / 3.9G 内存，swap 0）：
  fork : child pid=2471 ppid=2470；parent 2470；wait 到 status=768 exit=3
  僵尸 : 子进程 2503 STAT Z [t_zombie] <defunct>，父 2502 不 wait
  fd   : 继承同一 open file description，偏移共享：000000 → child → parent 顺序追加
  epoll: epoll_create1 ok，epoll_wait 返回 1，读到 abc（pipe 单进程自验）
  maps : 段类型 r--p / r-xp / rw-p / r--s；pmap 列 Address/Kbytes/RSS/Dirty/Mode
  malloc: 1MB 大块走 mmap（1040KB 独立 anon 段）；1KB 小块进 brk heap（132KB anon）
  mmap : 预留 1G 不写 VSS 1,051,368KB / RSS 124KB；写满 RSS 1,048,700KB；512M 预留 RSS 124KB
  栈   : ulimit -s 8192KB；Max stack 8388608 bytes
  OOM  : 进程被 Killed，exit=137（128+9）；cgroup memory.max=4G
  边界 : 无 gdb / strace / ltrace；epoll 跨进程连接在后台被清理，改用 pipe 单进程自验。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 28
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "08-内核视角.pptx")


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
    rect(s, 0, 0, 0.14, H, fill=P["blue"])
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 第 08 讲 / 共 10 讲", size=11.5,
         color=P["blue"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "内核视角：进程、fd 与内存", size=38, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         "fork 之后父子到底共享什么；地址空间里每一段是什么；内存什么时候才真被占",
         size=17, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("3", "块知识", "生命周期 / 文件描述符 / 虚拟内存"),
            ("28", "页", "C 程序本机编译真跑，maps 与 pmap 逐行对照"),
            ("70", "分钟", "正文 50 + 动手 20")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "这一讲把“命令看到的现象”往下钻一层：进程、fd、内存在内核里分别是什么对象。",
          size=13.4)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "本机无 gdb / strace / ltrace；内核内部状态用 /proc、pmap 与自编 C 程序取证。",
         size=9.6, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"08 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "本讲三节：从进程出生到内存落地",
              "§1 生命周期、§2 fd 与多路复用、§3 虚拟内存、§4 收口")
    secs = [("§1", "进程生命周期", "p4–p10", "fork / COW / exec / wait / 一次 ls", "green"),
            ("§2", "fd 与 IO", "p11–p18", "三级结构、共享偏移、阻塞、select、epoll", "orange"),
            ("§3", "虚拟内存", "p19–p25", "maps 布局、brk/mmap、缺页、栈、OOM", "blue"),
            ("§4", "收口", "p26–p28", "总表、面试速答、预期", "teal")]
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
            "§1 回答“一个程序从被敲回车到退出，内核做了哪几步”：fork 复制、exec 换人、wait 回收。",
            "§2 回答“进程怎么跟外面交换数据”：fd 三级结构、阻塞与非阻塞、select 为什么不够用、epoll 怎么等。",
            "§3 回答“内存什么时候真占”：虚拟地址是预留，缺页才分配物理页；栈、堆、共享库各占哪一段。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=10.2, color=P["sub"])
    quote(s, M, y + 2.86, CW, 0.66,
          "接上一讲：07 讲用 ss/lsof 看到进程占端口；这一讲往下看进程内部的 fd 表与地址空间。",
          size=11.2)
    label(s, M, y + 3.68, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "fork 之后父子共享哪些东西、各有哪些独立？（p6、p12：COW 共享页，fd 偏移共享，变量私有）",
            "为什么 mmap 一大块内存，RSS 却几乎不涨？（p23：预留是虚拟映射，写到时才缺页分配）",
            "select 为什么有 1024 上限，epoll 怎么绕开？（p16、p17：fd_set 位图 vs 红黑树+就绪链表）"]):
        text(s, M, y + 3.96 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "三节 = 出生过程、交换数据、内存落地")


# ============================================================ 03 地图
def p03(prs):
    s, y = pg(prs, "地图", "本讲两条线：进程怎么出生，内存怎么落地",
              "上半讲进程从 fork 到 wait；下半讲地址空间每一段与缺页")
    label(s, M, y + 0.02, "主线 A · 进程生命周期", "green")
    flow_a = [("fork", "复制进程"), ("exec", "换人跑"), ("wait", "回收退出")]
    cx = M
    for t, sub in flow_a:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y + 0.34, 2.30, 0.72,
              fill=None, line=_c("green"), line_w=1.0)
        text(s, cx + 0.06, y + 0.42, 2.18, 0.24, t, size=9.4, color=_c("green"),
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.06, y + 0.68, 2.18, 0.24, sub, size=8.0, color=P["sub"],
             align=PP_ALIGN.CENTER)
        cx += 2.45
    for i, t in enumerate([
            "fork：父进程得到子 PID，子进程得到 0；失败返回 -1。",
            "exec：子进程把自己的地址空间换成新程序，PID 不变。",
            "wait：父进程等子退出，取退出码；不 wait 就留僵尸。"]):
        text(s, M, y + 1.30 + i * 0.36, 7.45, 0.30, "·  " + t, size=9.8, color=P["sub"])
    rx = 8.30
    label(s, rx, y + 0.02, "主线 B · 内存落地", "blue")
    flow_b = [("虚拟地址", "预留映射"), ("缺页", "分配物理页"), ("释放", "归还内核")]
    cx = rx
    for t, sub in flow_b:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y + 0.34, 1.30, 0.72,
              fill=None, line=_c("blue"), line_w=1.0)
        text(s, cx + 0.04, y + 0.42, 1.22, 0.24, t, size=8.6, color=_c("blue"),
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.04, y + 0.68, 1.22, 0.24, sub, size=7.6, color=P["sub"],
             align=PP_ALIGN.CENTER)
        cx += 1.40
    for i, t in enumerate([
            "malloc/mmap 先给虚拟地址，不占物理内存。",
            "第一次写到某页触发缺页，内核才分配物理页。",
            "进程退出后所有页归还；OOM 是内核按分数挑进程杀。"]):
        text(s, rx, y + 1.30 + i * 0.36, 4.40, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 2.90, CW, 0.66,
          "记忆锚点：进程侧记“fork → exec → wait”；内存侧记“预留 → 缺页 → 释放”。",
          size=11.2)
    analogy(s, y + 3.70, "进程出生像复印一份文件再换人签字；内存预订像订座位，人到了才真正落座。")
    foot(s, prs, "两条线：出生过程三步，内存落地三步")


# ============================================================ 04 进程定义回顾
def p04(prs):
    s, y = pg(prs, "§1 进程", "进程 = 运行中的程序 + PID + 地址空间",
              "接 05 讲：这里把“地址空间”这一项展开讲清")
    rows = [["概念", "内核里的对象", "你能看到的"],
            ["程序", "磁盘上的可执行文件（代码 + 数据）", "文件大小、权限、路径"],
            ["进程", "运行实例：PID、PPID、地址空间、fd 表、状态", "ps / /proc/<pid>"],
            ["线程", "进程内的执行流，共享同一地址空间", "同一进程内多段栈"]]
    table(s, M, y + 0.02, CW, [1.60, 5.20, 5.28], rows, size=8.6, row_h=0.42)
    label(s, M, y + 1.96, "进程的身份三件套", "orange")
    for i, t in enumerate([
            "PID：内核给每个进程的编号；PPID：父进程编号。本机 PID 1 是 dumb-init。",
            "地址空间：私有虚拟地址表，代码、堆、栈、共享库各占一段（§3 展开）。",
            "fd 表：进程打开的文件/套接字/管道编号（§2 展开）。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.44, 7.45, 1.10, [
        "$ ps -p 1 -o pid,comm",
        "1  dumb-init",
        "$ cat /proc/self/status | grep -E 'Name|PPid|State'",
        "→ Name/PPid/State 是进程身份的内核记录"],
        size=8.6, label="本机基线：PID 1 与 /proc/self")
    quote(s, 8.30, y + 3.44, 4.40, 1.10,
          "一个程序被启动一次，就有一个进程；启动十次就是十个进程，各自独立的 PID 与地址空间。",
          size=10.6)
    analogy(s, y + 4.86, "程序是乐谱，进程是此刻正在演奏的那场；同一份乐谱可以同时演很多场。")
    foot(s, prs, "进程 = 程序的运行实例；PID + 地址空间 + fd 表")


# ============================================================ 05 fork 三种返回
def p05(prs):
    s, y = pg(prs, "§1 fork", "fork 一次调用，三种返回值",
              "本机编译 t_fork.c 真跑：父得子 PID、子得 0、失败得 -1")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ ./t_fork",
        "child:  pid=2471 ppid=2470",
        "parent: pid=2470 child=2471 status=768 exit=3",
        "pid_t p = fork();",
        "if (p < 0) { perror(\"fork\"); return 1; }  /* 失败 */",
        "if (p == 0) { exit(3); }                  /* 子进程 */",
        "wait(&st);                                /* 父进程收子 PID */"],
        size=8.4, label="本机真跑：fork 返回")
    rows = [["返回值", "谁收到", "含义"],
            ["> 0", "父进程", "这个数是新建子进程的 PID"],
            ["= 0", "子进程", "自己是刚被复制出来的那个"],
            ["-1", "调用者", "复制失败：进程数/内存达上限"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 1.30, 2.00], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.82, "fork 之后两边各自继续跑", "orange")
    for i, t in enumerate([
            "父子从 fork 之后的下一行开始各自执行，谁先谁后不保证（调度决定）。",
            "子进程是父进程的副本：地址空间、fd 表先复制一份（COW 见下一页）。",
            "退出码 3 由父进程 wait 到；status=768 即 3 左移 8 位，WEXITSTATUS 取出来。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "常见错把 fork 当成“启动新程序”：fork 只复制自己，新程序要靠后面的 exec 换进去。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "判断在父还是在子：用返回值分叉——",
        "父看 p>0 拿到子 PID；子看 p==0 走自己的分支。"],
        size=8.6, label="代码分叉点")
    analogy(s, y + 5.30, "fork 像复印机按下开始：原稿一份、复印件一份，两份接下来各自翻页。")
    foot(s, prs, "fork 返回：父得子 PID、子得 0、失败 -1；之后各自跑")


# ============================================================ 06 写时复制 COW
def p06(prs):
    s, y = pg(prs, "§1 COW", "写时复制：先共享，谁写谁才复制",
              "fork 不立刻整份拷贝内存；页标记只读，一方改时才复制那一页")
    rows = [["阶段", "父子关系", "代价"],
            ["fork 瞬间", "共享同一物理页，页表标只读", "只复制页表，不复制数据"],
            ["一方写入", "触发缺页，内核复制该页给写方", "按页复制，不整份地址空间"],
            ["写入后", "该页父子各持一份", "未改的页继续共享"]]
    table(s, M, y + 0.02, 7.45, [1.70, 3.35, 2.40], rows, size=8.4, row_h=0.42)
    label(s, 8.30, y + 0.02, "为什么这样设计", "orange")
    for i, t in enumerate([
            "很多 fork 后立刻 exec 跑新程序，整份拷贝纯浪费。",
            "COW 把拷贝推迟到真正写入的那一页，省内存也省时间。",
            "只读数据（代码段、常量）父子长期共享，从不复制。"]):
        text(s, 8.30, y + 0.34 + i * 0.50, 4.40, 0.44, "·  " + t, size=9.6, color=P["sub"])
    label(s, M, y + 1.82, "COW 之后父子各自独立的是什么", "orange")
    for i, t in enumerate([
            "各自的变量：写入后落在自己的私有页，改子不影响父。",
            "各自的栈、寄存器；各自的进程身份（PID/PPID）。",
            "继续共享的：未被改写的页、打开文件的偏移（见 p12）。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "口径：COW 共享的是“未写的页”；不要把它理解成父子变量共用一份——写入即分叉。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "进程内存占用看 RSS：fork 初期父子 RSS 重叠共享部分；",
        "pmap -x <pid> 的 RSS 列反映实际驻留物理页。"],
        size=8.6, label="怎么观察")
    analogy(s, y + 5.30, "像两人先看同一份草稿，谁要改哪一页，才把那一页复印给自己。")
    foot(s, prs, "COW：先共享只读页，写时按页复制；未改页长期共享")


# ============================================================ 07 exec
def p07(prs):
    s, y = pg(prs, "§1 exec", "exec 把地址空间换成新程序，PID 不变",
              "fork 复制自己，exec 换人；两者合起来才等于“启动一个程序”")
    out_block(s, M, y + 0.02, 7.45, 1.52, [
        "pid_t p = fork();",
        "if (p == 0) {",
        "    execlp(\"ls\", \"ls\", \"-l\", NULL);",
        "    perror(\"exec\"); exit(1);  /* 失败才回到这里 */",
        "}",
        "wait(NULL);",
        "→ exec 成功不返回；子 PID 还是 fork 出来的那个"],
        size=8.6, label="fork + exec 骨架")
    rows = [["事项", "exec 之后"],
            ["PID", "不变：还是 fork 出来的子 PID"],
            ["代码/数据", "换成新程序，旧地址空间被丢弃"],
            ["栈/堆", "新程序从入口开始建自己的栈"],
            ["打开的 fd", "默认继承（除非设了 close-on-exec）"],
            ["信号处理", "重置为默认，部分行为按新程序设置"]]
    table(s, 8.30, y + 0.02, 4.40, [1.50, 2.90], rows, size=8.2, row_h=0.38)
    label(s, M, y + 1.74, "为什么必须 fork + exec 两步", "orange")
    for i, t in enumerate([
            "exec 会毁掉自己的地址空间，没法在自己身上“启动新程序”。",
            "先 fork 出副本，再让副本 exec 换人；父进程保持原样继续管。",
            "shell 敲一条命令、systemd 起服务，内部都是这一套。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "exec 成功后原代码不再执行；看到 exec 后面还跟着 perror，那是留给失败分支的。",
          size=11.0)
    out_block(s, M, y + 4.02, 7.45, 0.80, [
        "常见 exec 族：execl / execlp / execv / execvp；",
        "p 后缀会按 PATH 找程序；v 后缀用参数数组传命令行。"],
        size=8.6, label="exec 族区别")
    analogy(s, y + 5.30, "fork 是复印，exec 是把复印件上的字全部擦掉、改写另一本书；纸张（PID）还是那张。")
    foot(s, prs, "exec 换程序不换 PID；fork + exec 才是启动程序")


# ============================================================ 08 wait 与僵尸
def p08(prs):
    s, y = pg(prs, "§1 wait", "wait 回收子进程：退出码、僵尸、孤儿",
              "本机 t_zombie.c 实测：子退出后父不 wait，ps 里留 Z <defunct>")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ ./t_zombie",
        "parent 2502 child 2503; 不 wait，保持 3 秒",
        "$ ps -o pid,ppid,stat,cmd -p 2503",
        "2503  2502  Z  [t_zombie] <defunct>",
        "→ 子已退出，PCB 残留等父回收；wait 后消失"],
        size=8.6, label="本机真跑：僵尸状态")
    rows = [["概念", "说明"],
            ["退出码", "子 exit(n) 或 _exit(n)，父 wait 到 n"],
            ["僵尸 Z", "子已退出、父尚未回收，PCB 残留"],
            ["孤儿", "父先退出，子被 PID 1 收养"],
            ["回收", "父 wait 取走退出码，PCB 才真正释放"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.78, "两个容易混的点", "orange")
    for i, t in enumerate([
            "僵尸占的是 PCB 条目，不占用户内存；杀不掉僵尸，要回收它的父进程。",
            "孤儿不是故障：父没了，init（PID 1）收养，子继续跑完再退出。",
            "退出码看 WEXITSTATUS(status)；信号终止的进程用 WIFSIGNALED/WTERMSIG。"]):
        text(s, M, y + 2.10 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "规律：只要父进程一直 wait 子进程，就不会留僵尸；父退出后子自然被 init 接走。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "05 讲已测：六种状态 R/S/D/T/Z；",
        "本讲补 Z 是怎么产生、由谁回收。"],
        size=8.6, label="衔接 05 讲")
    analogy(s, y + 5.30, "僵尸像办完手续没销号的窗口：人走了牌子还在，等父进程来销号才撤。")
    foot(s, prs, "wait 回收；僵尸要等父回收，孤儿由 init 收养")


# ============================================================ 09 一次 ls 的生命周期
def p09(prs):
    s, y = pg(prs, "§1 生命周期", "敲下 ls：内核走了哪几步",
              "从 shell 解析到进程退出，把前几页串成一条时间线")
    steps = [
        ("① 解析", "shell 把 ls 切成命令名与参数，按 PATH 找到可执行文件"),
        ("② fork", "shell 复制出子进程，父子从这里分叉"),
        ("③ execve", "子进程地址空间换成 ls 程序，PID 不变"),
        ("④ 运行", "ls 读目录、组织输出，写回 stdout（fd 1）"),
        ("⑤ wait", "shell 阻塞等子退出，取退出码决定下一步")]
    y0 = y + 0.02
    for i, (t, d) in enumerate(steps):
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, y0, 0.10, 0.50, fill=None,
              line=_c("green"), line_w=0.9)
        text(s, M + 0.28, y0 + 0.12, 1.4, 0.24, t, size=10.2, color=_c("green"), bold=True)
        text(s, M + 1.70, y0 + 0.12, 10.0, 0.30, d, size=9.8, color=P["sub"])
        y0 += 0.56
    quote(s, M, y0 + 0.02, CW, 0.56,
          "对照 07 讲：ss 看到的 ls 监听/连接，就是这一步 ④ 里进程打开的 fd。",
          size=11.0)
    label(s, M, y0 + 0.70, "这条链上能出错的地方", "orange")
    for i, t in enumerate([
            "PATH 找不到程序：解析步就失败（命令 not found）。",
            "exec 失败：权限不足、文件格式错、动态链接器缺失。",
            "运行中失败：目录没权限、输出管道被对端关闭。"]):
        text(s, M, y0 + 0.98 + i * 0.30, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "ls 生命周期：解析 → fork → execve → 运行 → wait")


# ============================================================ 10 内存视角引入
def p10(prs):
    s, y = pg(prs, "§3 引入", "怎么看一个进程的内存：maps 与 pmap",
              "先认两个入口，下一节逐段拆解地址空间")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ cat /proc/<pid>/maps",
        "55c3b7ddf000-55c3b7ffe000 rw-p 00000000 … [ anon ]",
        "7f…ea37b000-7f…ea3a3000 r-xp 00000000 … libc.so.6",
        "7ffc…9000-7ffc…d000 rw-p 00000000 … [ stack ]",
        "$ pmap -x <pid>",
        "Address  Kbytes  RSS  Dirty  Mode  Mapping",
        "→ 每行一段映射；Mode 是权限，Mapping 是来源"],
        size=8.4, label="本机真跑：maps / pmap 样貌")
    rows = [["工具", "看什么"],
            ["/proc/<pid>/maps", "每段映射的起止、权限、来源文件/匿名"],
            ["pmap -x", "每段虚拟大小 Kbytes、驻留 RSS、脏页 Dirty"],
            ["ps -o vsz,rss", "进程整体 VSS / RSS 两个汇总值"]]
    table(s, 8.30, y + 0.02, 4.40, [1.70, 2.70], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.78, "maps 一行的六个字段", "orange")
    for i, t in enumerate([
            "起止地址：这段虚拟空间的范围；Mode：r/w/x 权限。",
            "偏移：在映射文件里的位置；设备/inode：来源文件。",
            "Mapping：可执行文件、共享库、anon（匿名段）、stack、heap。"]):
        text(s, M, y + 2.10 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "先建立“一段一段映射”的概念；§3 后面把代码段、堆、栈、共享库各是什么逐一拆开。",
          size=11.0)
    analogy(s, y + 4.30, "maps 像一套楼层图纸：哪层给谁用、有没有读写权限、是自己的还是共享库的。")
    foot(s, prs, "maps 看段与权限，pmap 看 VSS/RSS；下一节逐段拆")


# ============================================================ 11 fd 三级结构
def p11(prs):
    s, y = pg(prs, "§2 fd", "fd 三级结构：fd 表 → 打开文件描述 → inode",
              "fd 是进程内编号；真正共享的是中间那层“打开文件描述”")
    rows = [["层级", "对象", "存什么", "归属"],
            ["① fd 表", "进程文件描述符表", "编号 0/1/2… 指向哪项", "每个进程私有"],
            ["② 打开文件描述", "open file description", "偏移、状态、访问模式、flags", "可被多个 fd 共享"],
            ["③ inode", "磁盘文件本体", "文件内容、元数据、权限", "文件系统级"]]
    table(s, M, y + 0.02, CW, [1.50, 2.50, 4.00, 3.08], rows, size=8.4, row_h=0.44)
    label(s, M, y + 1.96, "三级各回答什么问题", "orange")
    for i, t in enumerate([
            "fd 表：这个进程把第几号编号映射到哪个打开文件描述。",
            "打开文件描述：读写偏移到哪了、怎么打开的、阻塞还是非阻塞。",
            "inode：文件本身在哪、内容是什么；多个进程打开的是同一个 inode。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.44, 7.45, 1.10, [
        "标准三件套：",
        "0 stdin  → 输入；1 stdout → 输出；2 stderr → 错误",
        "shell 里 2>&1 就是把 fd 2 指向 fd 1 的打开文件描述"],
        size=8.6, label="本机基线：0/1/2")
    quote(s, 8.30, y + 3.44, 4.40, 1.10,
          "记住这层划分：fork 复制的是 fd 表；父子共享的是同一个打开文件描述，所以偏移共享（下一页）。",
          size=10.6)
    analogy(s, y + 4.86, "fd 像客房门牌号，打开文件描述像房间，inode 像楼里的家具；门牌各管各，房间可以共用。")
    foot(s, prs, "fd 表私有；打开文件描述可共享；inode 是文件本体")


# ============================================================ 12 父子共享偏移
def p12(prs):
    s, y = pg(prs, "§2 共享偏移", "fork 后父子共享文件偏移，不会各写各的",
              "本机 t_fd.c：同一 fd 继承，父子依次追加，互相接着写")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ ./t_fd && cat shared.txt",
        "000000",
        "child",
        "parent",
        "fd = open(\"shared.txt\", O_RDWR|O_CREAT|O_TRUNC, 0644);",
        "write(fd, \"000000\\n\", 7);",
        "fork();  子写 child；wait 后父写 parent"],
        size=8.4, label="本机真跑：顺序追加")
    rows = [["现象", "原因"],
            ["偏移接着写", "共享同一打开文件描述，offset 是那份描述里的"],
            ["不会覆盖", "父子都在同一 offset 上推进，不各自重置"],
            ["各自 open 则不然", "各开一份打开文件描述，偏移独立"]]
    table(s, 8.30, y + 0.02, 4.40, [1.85, 2.55], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.82, "为什么共享偏移", "orange")
    for i, t in enumerate([
            "fork 复制 fd 表，表里的项指向同一个打开文件描述，offset 就在那层。",
            "多个进程打开同一文件，默认也各有打开文件描述；共享偏移靠同一描述。",
            "要并发写不打架：要么靠追加模式 O_APPEND，要么加锁，别假设偏移独立。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "口径：fork 父子共享的是打开文件描述与偏移；变量是私有的（COW 后各写各页）。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "对照：两个进程各自 open 同一文件，",
        "各自 offset 独立，写同一位置会互相覆盖。"],
        size=8.6, label="不共享的情形")
    analogy(s, y + 5.30, "共用一支笔在同一张纸上写，接着上次的位置；各拿一张纸才各写各的。")
    foot(s, prs, "父子共享打开文件描述与偏移；变量私有；并发写要追加或加锁")


# ============================================================ 13 dup 与 dup2
def p13(prs):
    s, y = pg(prs, "§2 重定向", "dup / dup2：让一个 fd 指向另一个",
              "重定向的内核动作：复制 fd 表项，把目标编号指到同一打开文件描述")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "/* 把 stdout 重定向到文件 */",
        "int fd = open(\"out.log\", O_WRONLY|O_CREAT, 0644);",
        "dup2(fd, 1);          /* fd 1 指向 out.log */",
        "printf(\"hello\\n\");   /* 写进 out.log，不再到终端 */",
        "",
        "dup(oldfd)  →  取最小空闲编号复制一份",
        "dup2(oldfd, newfd) → 先关 newfd，再指过去"],
        size=8.6, label="dup2 骨架")
    rows = [["调用", "行为"],
            ["dup(oldfd)", "返回最小空闲 fd，指向同一描述"],
            ["dup2(oldfd, newfd)", "关闭 newfd，复制 oldfd 到该编号"],
            ["fcntl F_DUPFD", "可指定不小于某值的空闲编号"]]
    table(s, 8.30, y + 0.02, 4.40, [1.95, 2.45], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.78, "重定向在什么时候发生", "orange")
    for i, t in enumerate([
            "shell 解析 > file 时，在 fork 之后、exec 之前做 dup2。",
            "服务把日志写文件：就是把 fd 1/2 指到日志文件的打开文件描述。",
            "dup2 后旧编号被覆盖，记得及时 close 多余 fd，避免泄漏。"]):
        text(s, M, y + 2.10 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "2>&1 的本质：把 fd 2 的表项改成指向 fd 1 所指的打开文件描述。",
          size=11.0)
    analogy(s, y + 4.30, "dup 像把同一个房间再挂一块门牌；dup2 是把旧门牌摘下来、换成指向这个房间。")
    foot(s, prs, "dup2 复制 fd 表项；重定向就是改 fd 指向哪个描述")


# ============================================================ 14 打开文件数上限
def p14(prs):
    s, y = pg(prs, "§2 上限", "一个进程能打开多少 fd：ulimit -n 与 EMFILE",
              "本机软/硬上限 20480；达到上限再 open 报 EMFILE")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ ulimit -n",
        "20480",
        "$ cat /proc/self/limits | grep 'open files'",
        "Max open files  20480  20480  files",
        "",
        "open 达到上限：",
        "EMFILE  Too many open files（进程 fd 表满）"],
        size=8.6, label="本机基线：fd 上限")
    rows = [["层次", "说明"],
            ["软上限", "当前生效值，进程可自己调高到硬上限"],
            ["硬上限", "天花板，普通用户不能往上超"],
            ["全局", "系统还有文件句柄总量上限（fs.file-nr）"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.74, "常见现场：Too many open files", "orange")
    for i, t in enumerate([
            "连接/文件打开后没 close，fd 泄漏堆积到上限。",
            "排查：ls /proc/<pid>/fd | wc -l 数占用，对照 ulimit -n。",
            "短期调大上限要同时改软/硬限制；长期还是要修 fd 泄漏。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "EMFILE 是进程级 fd 满；ENFILE 才是系统级句柄满，两者报错来源不同。",
          size=11.0)
    out_block(s, M, y + 4.02, 7.45, 0.80, [
        "07 讲用 lsof -i:PORT 找占用进程；",
        "这里补：进程能挂多少 fd，由 ulimit -n 限定。"],
        size=8.6, label="衔接 07 讲")
    analogy(s, y + 5.30, "fd 像手牌：一人手里最多握这么多张，打完要还（close），不还就再也摸不到。")
    foot(s, prs, "ulimit -n 限进程 fd；EMFILE 是 fd 表满，先查泄漏")


# ============================================================ 15 阻塞与非阻塞
def p15(prs):
    s, y = pg(prs, "§2 阻塞", "阻塞 vs 非阻塞：没数据时怎么办",
              "阻塞调用一直等到有数据；非阻塞立刻返回，没数据报 EAGAIN")
    rows = [["", "阻塞（默认）", "非阻塞 O_NONBLOCK"],
            ["没数据时", "挂起等待，直到有数据/出错", "立刻返回 -1，errno=EAGAIN"],
            ["谁在等", "调用进程睡眠让出 CPU", "调用方自己轮询再试"],
            ["适用", "简单读取、后台 worker", "事件循环、多路复用"]]
    table(s, M, y + 0.02, CW, [1.70, 4.69, 4.69], rows, size=8.4, row_h=0.42)
    label(s, M, y + 1.96, "怎么设非阻塞", "orange")
    for i, t in enumerate([
            "socket(…, SOCK_NONBLOCK, 0) 创建时带；或 fcntl(fd, F_SETFL, O_NONBLOCK)。",
            "非阻塞读返回 EAGAIN：不是错误，稍后再试；循环里要让出 CPU。",
            "connect 设非阻塞后，完成情况用可写事件 + getsockopt 查 SO_ERROR。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.44, 7.45, 1.10, [
        "常见返回值对照：",
        "EAGAIN / EWOULDBLOCK  现在没数据，稍后再试",
        "EINTR  被信号打断，重试要看业务口径",
        "EIO  底层 I/O 错误，不能简单重试"],
        size=8.6, label="errno 速查")
    quote(s, 8.30, y + 3.44, 4.40, 1.10,
          "非阻塞不等于“立刻拿到数据”：它把等待的责任从内核挪回调用方，配合事件循环反复检查。",
          size=10.6)
    analogy(s, y + 4.86, "阻塞像等奶茶站着不走；非阻塞像问好了没，没有就先逛，过会儿再回来问。")
    foot(s, prs, "阻塞等到有数据；非阻塞返回 EAGAIN 再试；事件循环靠后者")


# ============================================================ 16 IO 模型与 select
def p16(prs):
    s, y = pg(prs, "§2 多路复用", "五种 IO 模型，select 的 1024 天花板",
              "一个线程同时盯多个 fd：复用是主线；select 受 fd_set 位图大小限制")
    rows = [["模型", "怎么等数据", "特点"],
            ["阻塞 IO", "read 挂起等", "最简单，一进程一连接"],
            ["非阻塞 IO", "轮询内核问", "占 CPU，不单独用"],
            ["IO 复用", "select/epoll 一次盯多个", "事件循环基础"],
            ["信号驱动", "SIGIO 通知可读", "用得少"],
            ["异步 IO", "内核完成后回调", "aio_*，本机不深入"]]
    table(s, M, y + 0.02, 7.45, [1.55, 3.05, 2.85], rows, size=8.2, row_h=0.34)
    label(s, 8.30, y + 0.02, "select 的两个限制", "orange")
    for i, t in enumerate([
            "FD_SETSIZE=1024：fd_set 是位图，编号超过 1023 不能加入。",
            "每次调用要把 fd 集合从用户态拷进内核，再全量扫描，fd 多了慢。",
            "返回后还要遍历集合找出就绪的那个。"]):
        text(s, 8.30, y + 0.34 + i * 0.48, 4.40, 0.44, "·  " + t, size=9.6, color=P["sub"])
    label(s, M, y + 2.10, "为什么需要 epoll", "orange")
    for i, t in enumerate([
            "fd 数量大时，select 全量扫描与拷贝成本高；epoll 只返回就绪集合。",
            "epoll 没有 1024 编号限制，内部用红黑树管监听、就绪链表给结果。",
            "连接成千上万的服务（网关、推送）基本都走 epoll，而不是 select。"]):
        text(s, M, y + 2.40 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "口径：select 限制来自 fd_set 位图大小；epoll 绕开的是“全量扫描 + 每次拷贝”。",
          size=11.0)
    analogy(s, y + 4.30, "select 像每来一个人都把所有人名单念一遍；epoll 只把举手的人递过来。")
    foot(s, prs, "复用是一个线程盯多 fd；select 有 1024 上限，epoll 看就绪集")


# ============================================================ 17 epoll 三 syscall
def p17(prs):
    s, y = pg(prs, "§2 epoll", "epoll 三个系统调用：建、加、等",
              "本机 t_epoll2.c 真跑：create1 → ctl ADD → wait 返回 1，读到 abc")
    out_block(s, M, y + 0.02, 7.45, 1.56, [
        "$ ./t_epoll2",
        "epoll_create1 ok, epoll_wait 返回 1, 读到: abc",
        "",
        "int ep = epoll_create1(EPOLL_CLOEXEC);   /* ① 建实例 */",
        "struct epoll_event ev = {.events = EPOLLIN};",
        "ev.data.fd = fds[0];",
        "epoll_ctl(ep, EPOLL_CTL_ADD, fds[0], &ev); /* ② 加监听 */",
        "int r = epoll_wait(ep, out, 4, 1000);       /* ③ 等就绪 */"],
        size=8.4, label="本机真跑：epoll 三调用")
    rows = [["调用", "作用"],
            ["epoll_create1", "建 epoll 实例，返回 epoll fd"],
            ["epoll_ctl", "ADD/MOD/DEL 增删改监听的 fd"],
            ["epoll_wait", "阻塞等到有就绪 fd，返回就绪集合"]]
    table(s, 8.30, y + 0.02, 4.40, [1.85, 2.55], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.82, "epoll 内部结构", "orange")
    for i, t in enumerate([
            "红黑树：登记所有被监听的 fd，增删查 O(log n)。",
            "就绪链表：有数据的 fd 挂上这条链，wait 只返回链上的。",
            "比 select 省在：不用每次全量传集合、不全量扫描。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "程序骨架：create1 建实例 → ctl 把连接 fd 加进去 → 循环 wait 处理就绪事件。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "本机用 pipe 单进程自验（跨进程连接在后台被清理）；",
        "三 syscall 与线上 TCP 服务用法一致。"],
        size=8.6, label="测量说明")
    analogy(s, y + 5.30, "epoll 像前台接待：只把轮到办理的客人叫到窗口，不用一个个问谁有事。")
    foot(s, prs, "epoll：create1 建、ctl 加、wait 等；红黑树 + 就绪链表")


# ============================================================ 18 LT 与 ET、EINTR
def p18(prs):
    s, y = pg(prs, "§2 边缘", "LT 与 ET：水平触发与边缘触发",
              "LT 没读完下次还通知；ET 只在状态变化时通知一次，必须读到 EAGAIN")
    rows = [["", "LT 水平触发（默认）", "ET 边缘触发"],
            ["通知时机", "只要还有数据可读就通知", "仅状态变化那一刻通知一次"],
            ["读不读完", "没读完下次 wait 还会提醒", "漏读就不再提醒，数据滞留"],
            ["要求", "可分次读", "必须非阻塞，读到 EAGAIN 为止"],
            ["性能", "稳妥，事件可能重复", "事件更少，实现更严"]]
    table(s, M, y + 0.02, CW, [1.50, 5.29, 5.29], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.96, "信号打断：EINTR", "orange")
    for i, t in enumerate([
            "慢系统调用被信号打断会返回 -1、errno=EINTR；不是真错误。",
            "重试口径：读类调用可重跑；要注意业务是否允许被打断后重复执行。",
            "epoll_wait 被打断返回 EINTR 属正常，循环里继续等即可。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "选 ET 的前提：非阻塞 fd + 一次读到 EAGAIN；做不到就用 LT，别为了“更高级”硬上 ET。",
          size=11.0)
    out_block(s, M, y + 4.30, 7.45, 0.86, [
        "常见错：ET 模式下只读一次就回到 wait，",
        "剩下的字节永远没人读，连接像“卡住”。"],
        size=8.6, label="ET 最容易踩的坑")
    analogy(s, y + 5.30, "LT 像桌上有菜就一直提醒；ET 像上菜那一刻敲一下铃，没吃完不再喊。")
    foot(s, prs, "LT 反复提醒到读完；ET 只通知一次，须读到 EAGAIN")


# ============================================================ 19 地址布局总览
def p19(prs):
    s, y = pg(prs, "§3 布局", "一个进程的地址空间，从低到高排这些段",
              "代码段、数据段、堆、映射区、栈；每个段在 maps 里对应一行")
    rows = [["段", "放什么", "增长方向"],
            ["代码段 r-x", "可执行指令（只读共享）", "固定，不增长"],
            ["数据段 rw-", "已初始化/未初始化的全局变量", "brk 向上扩"],
            ["堆 [anon]", "malloc 小块从这里来", "向高地址增长"],
            ["映射区", "共享库、mmap 大块内存", "向低地址方向扩"],
            ["栈 [stack]", "函数调用帧、局部变量", "向低地址增长"]]
    table(s, M, y + 0.02, 7.45, [1.85, 3.30, 2.30], rows, size=8.4, row_h=0.34)
    label(s, 8.30, y + 0.02, "地址为什么是虚拟的", "orange")
    for i, t in enumerate([
            "每个进程看到独立的 0 起始地址空间，内核页表映射到物理页。",
            "进程间地址隔离：改自己的页不碰别人；COW 后各持私有页。",
            "物理内存碎片被隐藏：按需分配物理页，不用连续大块。"]):
        text(s, 8.30, y + 0.34 + i * 0.48, 4.40, 0.44, "·  " + t, size=9.6, color=P["sub"])
    label(s, M, y + 2.10, "段的权限从 maps 的 Mode 看", "orange")
    for i, t in enumerate([
            "r 可读、w 可写、x 可执行；- 表示该位关闭。",
            "代码段 r-x 不可写，改指令会触发段错误。",
            "匿名段 [anon] 没有对应文件：堆、mmap 私有段都在这里。"]):
        text(s, M, y + 2.40 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "记住顺序：低地址代码/数据/堆 → 中间映射区 → 高地址栈；堆向上、栈向下。",
          size=11.0)
    analogy(s, y + 4.30, "地址空间像一栋楼：底层是程序正文，中间是共享库与临时储物，顶层是每间办公室的栈。")
    foot(s, prs, "代码/数据/堆/映射/栈；堆向上栈向下，权限看 Mode")


# ============================================================ 20 maps 逐行
def p20(prs):
    s, y = pg(prs, "§3 maps", "maps 逐行读：权限、偏移、来源",
              "本机空进程 maps 段类型：r--p、r-xp、rw-p、r--s 等")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ cat /proc/<pid>/maps",
        "562ff3988000  188K  r----  bash",
        "562ff39b7000  892K  r-x--  bash",
        "562ff3ad5000   36K  rw---  bash",
        "562ff3ade000   44K  rw---  [ anon ]",
        "7f…ea37b000  160K  r----  libc.so.6",
        "7f…ea3a3000 1620K  r-x--  libc.so.6",
        "7ffc…9000    148K  rw---  [ stack ]"],
        size=8.4, label="本机真跑：段类型")
    rows = [["字段", "含义"],
            ["起止地址", "这段虚拟映射的范围"],
            ["Mode", "r/w/x 权限；p 私有、s 共享"],
            ["偏移", "在映射文件内的位置"],
            ["设备/inode", "来源文件；anon 段无文件"],
            ["Mapping", "可执行/库/anon/stack/heap 名"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=8.2, row_h=0.34)
    label(s, M, y + 2.06, "看 maps 先找三类段", "orange")
    for i, t in enumerate([
            "可执行文件段：自己程序的代码与数据，低地址 0x55…。",
            "共享库段：0x7f… 起，libc、libtinfo 等，只读/可执行/数据各一段。",
            "栈与匿名段：高地址 [stack]；堆与 mmap 是 [ anon ]。"]):
        text(s, M, y + 2.36 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "排查内存问题：先在 maps 找异常大的段，再用 pmap 看它的 RSS 与 Dirty。",
          size=11.0)
    analogy(s, y + 4.30, "maps 每行是一张租约：谁租的、多大、能不能改、挂在哪。")
    foot(s, prs, "maps 行 = 起止 + 权限 + 来源；先找可执行/库/栈三类段")


# ============================================================ 21 VSS/RSS/PSS/USS
def p21(prs):
    s, y = pg(prs, "§3 内存口径", "VSS、RSS、PSS、USS 各是什么",
              "pmap 与 ps 给的四个口径，判断“真占多少内存”别只看 VSS")
    rows = [["口径", "定义", "看它判断什么"],
            ["VSS", "进程申请的虚拟空间总量", "上限，不等于实际占用"],
            ["RSS", "实际驻留物理内存（含共享库）", "当前占了多少物理页"],
            ["PSS", "共享页按进程数均摊后之和", "多进程共享时的真实分摊"],
            ["USS", "进程私有、不共享的物理页", "进程退出才归还的部分"]]
    table(s, M, y + 0.02, CW, [1.40, 4.40, 4.28], rows, size=8.4, row_h=0.34)
    label(s, M, y + 2.06, "四个口径怎么用", "orange")
    for i, t in enumerate([
            "VSS 很大不一定有问题：mmap 预留、共享库都会撑大 VSS。",
            "RSS 含共享库；多个进程共享同一 libc，RSS 相加会重复计算。",
            "PSS 用于算“这台机器上这些进程真实占了多少内存”；USS 看退出能还多少。"]):
        text(s, M, y + 2.36 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.44, 7.45, 1.10, [
        "$ pmap -x <pid> | tail -1",
        "total kB  1051368  124  120",
        "           VSS      RSS  Dirty",
        "→ 预留 1G 不写：VSS 1G，RSS 只有 124KB"],
        size=8.6, label="本机基线：预留与驻留")
    quote(s, 8.30, y + 3.44, 4.40, 1.10,
          "面试口径：说占用内存先讲 RSS/PSS；只报 VSS 容易把预留当成泄漏。",
          size=10.6)
    analogy(s, y + 4.86, "VSS 是订了多少座，RSS 是来了多少人，USS 是只属于你的座位。")
    foot(s, prs, "VSS 预留、RSS 驻留、PSS 分摊、USS 私有；报占用先讲 RSS")


# ============================================================ 22 malloc 两条路
def p22(prs):
    s, y = pg(prs, "§3 malloc", "malloc 两条路：小块 brk，大块 mmap",
              "本机对照：1KB 进 brk heap，1MB 走 mmap 独立匿名段；阈值约 128KB")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ pmap -x <小块 1KB>",
        "55c3b7ddf000  132K  rw-p  [ anon ]   ← brk heap",
        "$ pmap -x <大块 1MB>",
        "7f98f791b000 1040K  rw-p  [ anon ]   ← mmap 段",
        "",
        "glibc 阈值：默认 128KB（M_MMAP_THRESHOLD）",
        "小于走 brk 扩堆；大于走 mmap 独立映射"],
        size=8.4, label="本机真跑：brk / mmap 对照")
    rows = [["路径", "特点"],
            ["brk 扩堆", "小块连续复用，释放后堆顶不一定还给系统"],
            ["mmap 段", "大块独立映射，free 后可立刻归还内核"],
            ["阈值", "glibc 默认 128KB，可动态调整"],
            ["碎片", "大块 mmap 归还快；频繁小块易留堆碎片"]]
    table(s, 8.30, y + 0.02, 4.40, [1.40, 3.00], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.78, "为什么这么分", "orange")
    for i, t in enumerate([
            "小块频繁申请：brk 连续复用，避免一堆零散 mmap 段。",
            "大块一次性：mmap 独立，free 后马上归还，不撑大堆。",
            "堆碎片是小块反复申请释放留下的；大对象用 mmap 归还更干净。"]):
        text(s, M, y + 2.10 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "口径：malloc 选 brk 还是 mmap 由大小与阈值决定；这是 glibc 行为，不是内核强制。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "查看阈值：getconf 或 mallopt；",
        "业务大对象考虑池化复用，减少反复 malloc/free。"],
        size=8.6, label="补充")
    analogy(s, y + 5.30, "brk 像自家储物间，小东西堆一起；mmap 像临时租个仓库，用完就退。")
    foot(s, prs, "小块 brk 复用，大块 mmap 独立；阈值约 128KB")


# ============================================================ 23 mmap 预留与缺页
def p23(prs):
    s, y = pg(prs, "§3 缺页", "mmap 一大块，为什么 RSS 几乎不涨",
              "本机 t_mmap.c：预留 1G 不写 RSS 124KB；写满才占到 1G")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ ./t_mmap 1024            # 预留 1G 不写",
        "total kB  1051368  124  120   # VSS≈1G，RSS 124KB",
        "$ ./t_mmap 1024 touch      # 逐页写满",
        "total kB  1051368  1048700 1048696  # RSS≈1G",
        "$ ./t_mmap 512             # 预留 512M 不写",
        "total kB   527080  124  120   # RSS 仍是 124KB"],
        size=8.4, label="本机真跑：预留 vs 写满")
    rows = [["概念", "说明"],
            ["虚拟映射", "先登记一段地址范围，不占物理页"],
            ["缺页", "首次访问某页，内核分配物理页并建页表"],
            ["写时复制", "私有映射写入时复制该页（COW）"],
            ["释放", "进程退出后映射撤销，页归还内核"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.82, "所以内存“什么时候才算用了”", "orange")
    for i, t in enumerate([
            "malloc/mmap 成功只代表地址登记好；物理页在第一次写到该页时才分配。",
            "预留大块不写，RSS 几乎不动；判断泄漏要看 RSS 增长趋势，不是 VSS。",
            "稀疏文件/稀疏分配同理：逻辑大小大，实际占块少。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "关键结论：虚拟地址是预订，缺页才落座；没写到的页，物理内存一直没占。",
          size=11.0)
    analogy(s, y + 4.30, "预订座位不等于人到场；空着的位置不算占用，坐下来才占一个。")
    foot(s, prs, "预留只建映射；缺页才分物理页；RSS 反映真占用")


# ============================================================ 24 栈与线程栈
def p24(prs):
    s, y = pg(prs, "§3 栈", "栈：函数帧往低地址长，上限 8MB",
              "本机 ulimit -s 8192KB；主线程栈与线程栈都在映射区预留")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ ulimit -s",
        "8192",
        "$ cat /proc/self/limits | grep 'stack'",
        "Max stack size  8388608  unlimited  bytes",
        "",
        "maps 里：7ffc…9000-…d000  rw-p  [ stack ]"],
        size=8.6, label="本机基线：栈上限")
    rows = [["事项", "说明"],
            ["增长方向", "向低地址；调用越深帧越多"],
            ["大小上限", "主线程栈默认 8MB（ulimit -s）"],
            ["线程栈", "pthread 各有独立栈，默认大小也有上限"],
            ["溢出", "栈过深/大局部变量 → 栈溢出，段错误"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.74, "栈上放什么", "orange")
    for i, t in enumerate([
            "函数参数、返回地址、局部变量、保存的寄存器。",
            "大数组/大对象别放栈上：栈空间有限，放堆里更稳。",
            "递归过深先撞栈上限；尾递归与迭代可降低栈深。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "线程共享堆与代码，各有自己的栈；栈溢出是线程内局部问题，不直接拖垮别的线程。",
          size=11.0)
    out_block(s, M, y + 4.02, 7.45, 0.80, [
        "05 讲进程状态里的栈；这里补栈的大小、方向与内容。",
        "本机线程栈段在 maps 里标匿名段，主线程栈标 [ stack ]。"],
        size=8.6, label="衔接")
    analogy(s, y + 5.30, "栈像一摞盘子：函数调用往上摞，返回就撤下；摞太高会掉地上（溢出）。")
    foot(s, prs, "栈向低地址长，上限 8MB；线程各有栈，大对象放堆")


# ============================================================ 25 OOM 与缺页类型
def p25(prs):
    s, y = pg(prs, "§3 OOM", "内存不够时：内核按分数挑进程杀",
              "本机 t_oom.c：吃到上限被 Killed，退出码 137（128+9）")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ ./t_oom",
        "alloc 256 MB … 累计到上限",
        "2838 Killed",
        "exit=137",
        "→ 137 = 128 + 9（SIGKILL）；cgroup memory.max=4G"],
        size=8.6, label="本机真跑：OOM 实测")
    rows = [["概念", "说明"],
            ["oom_score", "按内存占用、运行时间等算的杀进程分数"],
            ["SIGKILL", "OOM 直接发 9 号信号，进程无法拦截"],
            ["退出码", "137 = 128 + 9；dmesg/日志能看到 OOM 记录"],
            ["缺页类型", "major：从磁盘/文件读入；minor：零页/已有页"]]
    table(s, 8.30, y + 0.02, 4.40, [1.40, 3.00], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.74, "缺页 minor 与 major", "orange")
    for i, t in enumerate([
            "minor fault：分配零页或复用已有页，成本微秒级。",
            "major fault：要从可执行文件/交换区读入，成本毫秒级，启动慢常看它。",
            "本机 overlay 环境，major 缺页难单独复现；口径讲清，不编造数值。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "判断方向：进程被杀看退出码 137；服务卡慢先区分 minor/major 缺页与 IO 等待。",
          size=11.0)
    out_block(s, M, y + 4.02, 7.45, 0.80, [
        "cgroup 限额：memory.max 是该组内存上限；",
        "超限时内核在组内挑 oom_score 最高的进程回收。"],
        size=8.6, label="容器口径")
    analogy(s, y + 5.30, "OOM 像房间塞不下时，按占地方多少先请最占的出去；被请走的没法抗议。")
    foot(s, prs, "OOM 按 oom_score 杀，退出码 137；major 缺页比 minor 贵得多")


# ============================================================ 26 总表
def p26(prs):
    s, y = pg(prs, "§4 总表", "概念与命令总表",
              "进程、fd、内存三块各列要点，现场对照查")
    rows = [["块", "要点", "命令/工具"],
            ["生命周期", "fork 三种返回；COW 按页复制；exec 换程序不换 PID；wait 回收", "ps /proc/<pid>"],
            ["fd 结构", "fd 表 → 打开文件描述 → inode；父子共享偏移；dup2 重定向", "ls /proc/<pid>/fd"],
            ["fd 上限", "ulimit -n 限进程 fd；EMFILE 是 fd 表满", "ulimit -n"],
            ["多路复用", "阻塞/非阻塞；select 1024 上限；epoll create/ctl/wait", "epoll 程序"],
            ["地址空间", "代码/数据/堆/映射/栈；权限看 Mode；段类型看 Mapping", "maps / pmap -x"],
            ["内存口径", "VSS 预留、RSS 驻留、PSS 分摊、USS 私有", "pmap -x / ps -o vsz,rss"],
            ["malloc", "小块 brk、大块 mmap；阈值约 128KB", "pmap 对照"],
            ["缺页/OOM", "预留不占物理页；OOM 退出码 137；major 比 minor 贵", "dmesg / pmap"]]
    table(s, M, y + 0.02, CW, [1.50, 6.58, 3.00], rows, size=8.2, row_h=0.31)
    label(s, M, y + 2.96, "记忆主线", "orange")
    for i, t in enumerate([
            "进程：fork → exec → wait；复制靠 COW，回收靠 wait。",
            "fd：表私有、描述共享；重定向是改指向，多路复用等就绪。",
            "内存：虚拟是预留，缺页才落物理；报占用先讲 RSS/PSS。"]):
        text(s, M, y + 3.24 + i * 0.30, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 4.24, CW, 0.60,
          "本机无 gdb/strace/ltrace；内核状态用 /proc、pmap 与自编 C 程序取证。",
          size=11.0)
    foot(s, prs, "三块：生命周期、fd 与复用、虚拟内存；命令对照总表")


# ============================================================ 27 面试速答
def p27(prs):
    s, y = pg(prs, "§4 面试", "面试速答：七个高频问题的口径",
              "答到“内核对象 + 行为 + 判断标准”三层，比背概念稳")
    rows = [["问题", "标准口径"],
            ["fork 之后父子共享什么", "COW 共享未改写页；共享打开文件描述与偏移；变量、栈、寄存器私有"],
            ["写时复制是什么", "fork 不整份拷贝，页标只读；写入时按页复制给写方，未改页长期共享"],
            ["exec 做了什么", "替换地址空间为新程序，PID 不变；成功不返回；fork+exec 才是启动程序"],
            ["epoll 比 select 好在哪", "红黑树管监听、就绪链表给结果，无 1024 上限，不全量扫描与拷贝"],
            ["LT 与 ET 区别", "LT 有数据就反复通知；ET 状态变化通知一次，必须非阻塞读到 EAGAIN"],
            ["VSS 与 RSS 区别", "VSS 是预留虚拟量，RSS 是实际驻留物理页；报占用先讲 RSS/PSS"],
            ["内存不够发生什么", "内核按 oom_score 挑进程发 SIGKILL，退出码 137；cgroup 组内回收"]]
    table(s, M, y + 0.02, CW, [3.10, 8.88], rows, size=8.2, row_h=0.33)
    label(s, M, y + 3.00, "加分回答", "orange")
    for i, t in enumerate([
            "讲清 fd 三级结构：fd 表私有，打开文件描述可共享，inode 是文件本体。",
            "讲清 brk 与 mmap：小块扩堆复用，大块独立映射 free 即归还。",
            "讲清缺页：minor 分配零页微秒级，major 读文件毫秒级，卡慢先区分。"]):
        text(s, M, y + 3.30 + i * 0.32, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 4.30, CW, 0.60,
          "收口：进程看出生与回收，fd 看共享与复用，内存看预留与缺页。",
          size=11.0)
    foot(s, prs, "答内核对象 + 行为 + 判断标准；COW/epoll/内存口径必须分清")


# ============================================================ 28 预期 + 尾页
def p28(prs):
    s = page(prs)
    text(s, M, 0.52, CW, 0.20, "收尾", size=11.0, color=P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, "学完本讲，你已经能做什么", size=25.5, color=P["green"], bold=True)
    hairline(s, 1.56)
    label(s, M, 1.86, "本讲掌握", "green")
    for i, t in enumerate([
            "说清 fork/COW/exec/wait 各做什么，父子共享与私有分别是什么。",
            "画出 fd 三级结构，解释父子共享偏移与 dup2 重定向。",
            "用 maps/pmap 读地址布局，区分 VSS/RSS/PSS/USS 与 brk/mmap。",
            "解释预留不占物理内存、缺页才分配；OOM 为何退出码 137。"]):
        text(s, M, 2.18 + i * 0.38, CW, 0.32, "·  " + t, size=10.4, color=P["ink"])
    label(s, M, 3.90, "本讲还没覆盖（后续讲）", "blue")
    for i, t in enumerate([
            "编译链接：源码怎么变成可执行文件、动态库怎么加载（第 09 讲）。",
            "综合排障决策树与更多面试案例（第 10 讲）。"]):
        text(s, M, 4.22 + i * 0.36, CW, 0.30, "·  " + t, size=10.0, color=P["sub"])
    quote(s, M, 5.10, CW, 0.76,
          "下一步：在本机把 t_fork / t_fd / t_epoll2 / t_mmap / t_oom 各跑一遍，对照 maps 与 pmap 留一份自己的笔记。",
          size=12.0)
    text(s, M, 6.30, CW, 0.24, "LearningLinux · 第 08 讲完 · 共 10 讲", size=10.0, color=P["faint"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"28 / {TOTAL}", size=10.0,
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
    fns = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p13, p14,
           p15, p16, p17, p18, p19, p20, p21, p22, p23, p24, p25, p26, p27, p28]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()
