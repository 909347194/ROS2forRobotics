# -*- coding: utf-8 -*-
"""05-进程与信号（26 页，教材式）

四节：进程是什么 → 信号 → 看进程的工具 → 收口。
所有输出本机真跑（Ubuntu 22.04.5，内核 6.6.95，实验目录 /tmp/lx06，PID 1 = dumb-init）。

关键实测（页面逐字引用）：
  bash -c 我的 pid=1508 / PPID=1507 / sleep 子进程 1510 PPID 1508
  yes  -> STAT R；sleep -> S；kill -STOP -> T；父不 wait -> Z <defunct>
  fe.c -> 父 1544 / 子 1545 ppid 1544 / exec 后还是 1545 / wait 退出码 0
  nobuf -> fork 前未 fflush，输出被打了两遍（缓冲区被复制）
  top  -> nice 0 时 PR 20 / nice 10 时 PR 30（PR = 20 + NI）
  renice 自己 0 -> 19 成功；nice -n -5 报 Permission denied 但退出码仍是 0
  jobs -> [1]+ Running；disown 后消失；nohup 的子进程 PPID=1
  kill -l -> 64 个信号 / 13 行
  set -m 下：TERM 143、KILL 137、HUP 129、INT 130、QUIT 131（= 128 + 信号号）
  不加 set -m：kill -INT 的退出码是 0（后台进程默认忽略 INT/QUIT）
  handler -> TERM 打印后退出；KILL 完全没机会打印
  连发 10 个 USR1 -> handler 只跑 1 次（标准信号不排队）
  z.c -> 子进程 Z <defunct>PPID 是父；父退出后子进程被 PID 1 收养，PPID=1
  kill -0 -> 活着 0 / 已死 1；kill -- -PGID 会把同组的自己一起杀掉（退出码 143）
  setsid 隔离后 kill -- -1721 一次带走 bash + 2 个 sleep
  ss -tlnp -> users:(("python3",pid=1614,fd=5))；lsof -i :8099 同一答案
  kill -9 root 的进程 -> Operation not permitted，退出码 1
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
import decklib_paper as DP
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 26
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "05-进程与信号.pptx")


def pg(prs, kicker, head, sub=None):
    s = page(prs)
    y = title(s, kicker, head, sub)
    return s, y


def foot(s, prs, txt):
    closing(s, txt, prs=prs, total=TOTAL)


def _c(tone):
    return {"green": P["green"], "orange": P["orange"], "blue": P["blue"],
            "teal": P["teal"], "faint": P["faint"]}.get(tone, P["green"])


def label(s, x, y, txt, tone="faint", size=10.5, w=6.0):
    note(s, x, y, w, txt, size=size, color=_c(tone) if tone != "faint" else P["faint"])


def analogy(s, y, txt, x=None, w=None):
    text(s, x or M, y, w or CW, 0.24, "类比（仅帮助理解）：" + txt,
         size=9.6, color=P["line"])


# ================================================================= 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["orange"])
    text(s, 1.05, 1.24, 10.0, 0.24, "LearningLinux · 第 05 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.58, 11.4, 0.92, "进程与信号", size=44, color=P["green"], bold=True)
    text(s, 1.05, 2.56, 11.6, 0.40,
         "kill -9 为什么“什么都能杀”，又为什么“千万别乱用”",
         size=20, color=P["sub"])
    hairline(s, 3.30, 1.05, 10.9)
    trio = [("4", "节", "进程是什么 → 信号 → 看进程 → 收口"),
            ("26", "页", "六种进程状态、退出码 128+n 全部实测"),
            ("70", "分钟", "正文 50 + 动手 20")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.58, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.14, 10.9, 0.76,
          "进程死了不是最麻烦的；麻烦的是它没死干净，留一个僵尸，或者杀十次都杀不掉。", size=13.6)
    text(s, 1.05, 6.22, 10.9, 0.24,
         "输出为本机真跑（Ubuntu 22.04.5 / 内核 6.6.95 / PID 1 = dumb-init），实验在 /tmp/lx06",
         size=10.0, color=P["line"])
    text(s, 1.05, 6.50, 9.4, 0.24,
         "Windows 只作页脚类比，不作讲解主线。", size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.50, 1.2, 0.24, f"05 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ================================================================= 02 路线
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：先建立“进程是一棵树”的图像，再学怎么跟它说话",
              "§1 内核视角的进程、§2 信号、§3 工具、§4 收口")
    secs = [("§1", "进程是什么", "p4–p9", "PID/PPID、六种状态、fork/exec/wait、优先级、作业", "green"),
            ("§2", "信号", "p10–p16", "kill 三种写法、TERM 与 KILL、handler、僵尸与孤儿", "orange"),
            ("§3", "看进程", "p17–p21", "ps 字段、top 与负载、/proc、端口找进程、杀不掉", "blue"),
            ("§4", "收口", "p22–p26", "总表、五个坑、四个任务", "teal")]
    x = M
    for num, name, pgno, desc, tone in secs:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.86, 1.22,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.10, 1.0, 0.24, num, size=10.5, color=_c(tone), bold=True)
        text(s, x + 1.90, y + 0.10, 0.80, 0.22, pgno, size=9.2, color=P["faint"],
             align=PP_ALIGN.RIGHT)
        text(s, x + 0.16, y + 0.40, 2.55, 0.30, name, size=12.0, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.74, 2.56, 0.46, desc, size=8.4, color=P["sub"])
        x += 3.06
    label(s, M, y + 1.40, "读法", "orange")
    for i, t in enumerate([
            "§1 只讲内核真正记着的那几件事：PID、父进程、状态、退出码。其余都是它们的组合。",
            "§2 的重点是“能不能拦”。能拦的（TERM/INT）给程序留清理时间，不能拦的（KILL）是最后手段。",
            "§3 全是排障用的：进程占了多少内存、谁占了端口、为什么杀不掉。"]):
        text(s, M, y + 1.68 + i * 0.32, CW, 0.28, "·  " + t, size=10.4, color=P["sub"])
    quote(s, M, y + 2.76, CW, 0.62,
          "本讲所有进程都是本机真起的：两个 CPU、PID 1 是 dumb-init，所以孤儿进程的 PPID 会变成 1。",
          size=11.6)
    label(s, M, y + 3.54, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "kill <pid> 之后那条命令的退出码是多少，为什么？（p11：128 + 信号号）",
            "为什么 kill -9 之后磁盘上还会留一个 <defunct>？（p15：僵尸不是“没死”，是“没人收尸”）",
            "同一个服务，为什么 systemctl stop 能停，kill -9 就停不下来？（p21：谁在重启它）"]):
        text(s, M, y + 3.82 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=10.0, color=P["sub"])
    foot(s, prs, "四节 = 进程长什么样、怎么跟它说话、怎么看它、怎么记")


# ================================================================= 03 地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "第 05 讲接住 04 讲 trap 的另一半：信号是谁发的、谁能拦住")
    rows = [["", "讲次", "状态"],
            ["01", "认识 Linux：内核、文件树与命令执行", "完成 26 页"],
            ["02", "文件、inode 与权限", "完成 29 页"],
            ["03", "文本处理与管道", "完成 28 页"],
            ["04", "Shell 脚本", "完成 26 页"],
            ["05", "进程与信号", "← 本讲 26 页"],
            ["06", "服务、定时与环境", "systemd 管进程"],
            ["07", "两个急救入口", "24 页"],
            ["08", "内核视角", "28 页"],
            ["09", "编译链接与动态库", "24 页"],
            ["10", "排障与面试收口", "26 页"]]
    table(s, M, y + 0.02, 7.4, [0.9, 4.7, 1.8], rows, size=9.4, row_h=0.34,
          mono_cols=(0,), bold_first=False)
    rx = 8.35
    label(s, rx, y + 0.02, "为什么紧接 04 讲", "orange")
    for i, t in enumerate([
            "04 讲的 trap 就是 signal handler，只是写在 shell 里；这一讲把它讲透",
            "06 讲的 systemd 是 PID 1 的替身：它的工作就是收发信号、收尸",
            "07、10 讲排障时，“服务起不来”八成是进程和信号问题",
            "面试里 kill -9 与 -15 的差别，是区分“用过 Linux”和“懂 Linux”的分水岭"]):
        text(s, rx, y + 0.30 + i * 0.52, 4.35, 0.44, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.94, CW, 0.56,
          "往前接：04 讲写的脚本，最终是以进程身份被调度、被杀的；往后接：06 讲把这些进程交给 systemd 托管。",
          size=11.2)
    foot(s, prs, "第 5 讲：从“写脚本”跨到“管进程”")


# ================================================================= 04 进程是什么
def p04(prs):
    s, y = pg(prs, "§1 进程", "进程 = 运行中的程序，内核给它两样东西：一个 PID，一个父进程",
              "ps 输出的每一行都是一个进程；PPID 告诉你它是谁起的")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "$ bash -c 'echo 我的 pid=$$; ps -o pid,ppid,comm -p $$; sleep 5 &'",
        "我的 pid=1508",
        "  PID  PPID COMMAND",
        " 1508  1507 bash          ← 这个 bash 自己的父是 1507",
        "$ ps -o pid,ppid,comm --ppid 1508",
        "  PID  PPID COMMAND",
        " 1510  1508 sleep         ← sleep 的父就是 1508",
    ], size=7.4, label="实测：每个进程都能往上追一代")
    out_block(s, M, y + 1.80, 7.45, 0.90, [
        "$ ps -eo pid,ppid,stat,comm --forest | grep -A2 'bash$'",
        " 1506    33 S  \\_ bash",
        " 1507  1506 S      \\_ bash",
        " 1512  1507 R          \\_ ps",
    ], size=7.4, label="实测：--forest 把父子关系画成树", accent=P["blue"])
    rows = [["字段", "含义", "实测值"],
            ["PID", "进程号，内核分配，会复用", "1508"],
            ["PPID", "父进程号", "1507"],
            ["STAT", "状态字母（p5 讲全）", "S / R / T / Z"],
            ["COMMAND", "可执行文件名", "bash / sleep"],
            ["PID 1", "所有孤儿的收容所", "dumb-init"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 2.10, 1.20], rows, size=8.4, row_h=0.32, mono_cols=(2,))
    label(s, 8.30, y + 2.02, "三句话建立图像", "green")
    for i, t in enumerate([
            "进程是“程序 + 一堆资源”：内存、打开的文件、信号处理表、子进程列表",
            "PID 会复用：进程退得多了，号码会被后来者捡走，所以别拿旧 PID 当身份",
            "PPID 是“谁起的我”。父进程先死，子进程被 PID 1 收养（p15 实测）"]):
        text(s, 8.30, y + 2.30 + i * 0.46, 4.40, 0.42, "·  " + t, size=8.4, color=P["sub"])
    out_block(s, M, y + 2.92, 7.45, 1.06, [
        "$ ps -p 1 -o pid,user,comm",
        "  PID USER COMMAND",
        "    1 root dumb-init      ← 容器里的 PID 1 不是 systemd",
    ], size=7.4, label="实测：本机的 PID 1 是谁", accent=P["orange"])
    text(s, M, y + 4.06, 7.45, 0.50,
         "dumb-init 只干两件事：把信号转发给真正的程序、把跑掉的孤儿收尸（wait）。所以本讲所有孤儿的 PPID 都是 1。",
         size=8.6, color=P["sub"])
    analogy(s, y + 4.64, "Windows 任务管理器里也有 PID 和父进程列；只是 Linux 把“父子”当成一等公民，进程树能一直往上追到 PID 1。")
    foot(s, prs, "进程两大身份：PID（我是谁）和 PPID（谁起的我）")


# ================================================================= 05 进程状态
def p05(prs):
    s, y = pg(prs, "§1 状态", "六种状态：能杀、杀不动、已经死了但还在，看 STAT 第一位",
              "Z 不是“半死不活”，是“已经死了，等父进程来收尸”——这点后面 p15 展开")
    out_block(s, M, y + 0.02, 7.45, 1.84, [
        "$ yes > /dev/null &   ps -o pid,stat,comm -C yes",
        " 1516 R    yes           ← 真在吃 CPU 就是 R",
        "$ sleep 30 &           ps -o pid,stat,comm -C sleep",
        " 1521 S    sleep         ← 等事件（时间/IO）是 S",
        "$ kill -STOP <pid>     ps -o pid,stat,comm -C sleep",
        " 1526 T    sleep         ← 被人按住了是 T",
        "$ ./z &                ps -o pid,ppid,stat,comm -C z",
        " 1265 S   z   /  1266 Z  z <defunct>   ← 子进程已成僵尸",
    ], size=7.4, label="实测：本机四种状态都能亲手造出来")
    rows = [["状态", "名字", "怎么来的", "本机能造吗"],
            ["R", "Running", "正在 CPU 上跑或就绪排队", "能（yes）"],
            ["S", "Interruptible", "等事件，可被信号唤醒", "能（sleep）"],
            ["D", "Uninterruptible", "等磁盘/NFS 等硬 IO，KILL 也不理", "造不出（见下）"],
            ["T", "Stopped", "收到 STOP 或被调试器停住", "能（kill -STOP）"],
            ["Z", "Zombie", "已退出，等父进程收尸", "能（父不 wait）"]]
    table(s, M, y + 1.96, 7.45, [0.85, 1.70, 3.30, 1.60], rows, size=8.6, row_h=0.30)
    rx = 8.30
    label(s, rx, y + 1.86, "为什么 D 造不出", "orange")
    text(s, rx, y + 2.14, 4.40, 1.30,
         "D 要等一块“不会返回的 IO”（坏盘、卡死的 NFS）。本机是 overlay 文件系统，写什么都立刻返回，"
         "所以我给不了你真输出——不给假图。D 进程的特点是：kill -9 也杀不掉，只能等 IO 超时或重启。",
         size=8.2, color=P["sub"])
    out_block(s, M, y + 4.02, 7.45, 0.80, [
        "$ ps -eo stat | sort | uniq -c | sort -rn | head -5",
        " 21 S   12 Sl   7 R   2 Ss   1 Ssl     ← S 最多，R 只有 7 个",
    ], size=7.2, label="实测：机器闲的时候，绝大多数进程都在 S", accent=P["green"])
    quote(s, rx, y + 4.02, 4.40, 0.80,
          "STAT 的第二、三个字母也有用：l=多线程、s=会话首进程、+=前台进程组。看一眼就知道它是什么角色。",
          size=8.6)
    foot(s, prs, "R 跑 / S 等 / D 卡死在 IO / T 被停 / Z 已死等收尸")


# ================================================================= 06 fork exec wait
def p06(prs):
    s, y = pg(prs, "§1 三个动作", "fork、exec、wait：一个新进程诞生的全部戏份",
              "fork 复制出一个自己，exec 把自己换成别的程序，wait 回收并拿退出码")
    code_s = """#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
int main(void){
    printf("父  pid=%d\\n", getpid());
    fflush(stdout);              // fork 会复制缓冲区！
    pid_t p = fork();            // ① fork：复制
    if (p == 0){
        printf("子  fork 后 pid=%d ppid=%d\\n", getpid(), getppid());
        fflush(stdout);
        execlp("sh","sh","-c",
               "echo 子 exec 后 pid=$$", (char*)0);   // ② exec：替换
        _exit(1);
    }
    int st; waitpid(p, &st, 0);  // ③ wait：回收
    printf("父  wait 到退出码=%d\\n", WEXITSTATUS(st));
    return 0;
}"""
    code(s, M, y + 0.02, 6.85, code_s, size=7.2)
    out_block(s, 7.75, y + 0.02, 4.95, 1.34, [
        "$ g++ -O2 -o fe fe.c && ./fe",
        "父  pid=1544",
        "子  fork 之后 pid=1545 ppid=1544",
        "子  exec 之后 pid=1545",
        "父  wait 到子进程退出码=0",
    ], size=7.2, label="实测：exec 前后 pid 不变")
    out_block(s, 7.75, y + 1.50, 4.95, 1.10, [
        "$ ./nobuf      ← fork 前没 fflush",
        "这一行在 fork 之前，但没 fflush这一行……",
        "  ← 打了两遍：缓冲区被 fork 复制了",
    ], size=7.2, label="实测：不 fflush 的经典事故", accent=P["orange"])
    rows = [["动作", "做了什么", "不做什么"],
            ["fork", "复制地址空间、fd 表、信号处理表", "不复制父的线程、锁状态"],
            ["exec", "把当前进程的内存换成新程序", "不换 PID、不换父进程、不换 fd"],
            ["wait", "回收子进程，拿退出码，释放僵尸", "不杀子进程，只是等它"]]
    table(s, M, y + 3.06, CW, [1.20, 5.50, 5.38], rows, size=8.8, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 4.32, CW, 0.52,
          "所以“一条命令”在内核眼里是：父进程 fork 出子进程 → 子进程 exec 成目标程序 → 父进程 wait 它。",
          size=10.6)
    foot(s, prs, "fork 复制、exec 替换、wait 收尸；exec 之后 PID 不变，这是管道的根基")


# ================================================================= 07 敲一条命令
def p07(prs):
    s, y = pg(prs, "§1 命令的一生", "你在终端敲一条命令，内核做了四件事",
              "理解这四步，就能解释“为什么 ls 立刻消失，而服务能一直活着”")
    steps = [("① 解析", "shell 拆词、展开变量与通配，判断是内建还是外部命令", "cd、echo 是内建，不 fork"),
             ("② fork", "shell 复制自己，得到一个子进程（脚本里的 $$ 就是这时候变的）", "子进程先继承一切"),
             ("③ exec", "子进程把内存换成 /bin/ls，PID 不变，磁盘上的程序变成内存里的进程", "exec 成功就不返回"),
             ("④ wait", "shell 等子进程退出，拿退出码存进 $?，然后收尸", "不 wait 就成僵尸")]
    cy = y + 0.02
    for i, (t, d, tip) in enumerate(steps):
        text(s, M, cy, 1.10, 0.30, t, size=12.0, color=P["orange"], bold=True)
        text(s, M + 1.16, cy - 0.02, 5.30, 0.30, d, size=9.4, color=P["ink"])
        text(s, M + 1.16, cy + 0.32, 5.30, 0.26, "·  " + tip, size=8.4, color=P["sub"])
        cy += 0.72
    out_block(s, 7.30, y + 0.02, 5.40, 1.10, [
        "$ bash -c 'exec echo 我是 exec 之后的 echo'",
        "我是 exec 之后的 echo",
        "$ bash -c 'exec echo hi; echo 这行不会打印'",
        "hi                      ← 后一行没机会跑",
    ], size=7.2, label="实测：exec 会把 shell 自己换掉", accent=P["orange"])
    out_block(s, 7.30, y + 1.24, 5.40, 1.10, [
        "$ bash -c 'ls /nope; echo 退出码=$?'",
        "ls: cannot access '/nope': No such file",
        "退出码=2                ← 子进程的退出码，被父进程 wait 到",
    ], size=7.2, label="实测：$? 就是子进程的退出码")
    quote(s, M, y + 3.02, 6.40, 0.70,
          "关键一句：$? 不是“上一条命令自己报的错”，是父进程 wait 到的退出码。所以命令本身不打印退出码，"
          "也能被脚本判断。", size=9.2)
    rows = [["现象", "用小节解释"],
            ["服务能用 systemctl start 一直活着", "父进程不等它（脱离 wait），交给 PID 1 / systemd"],
            ["nohup cmd & 关了终端还活", "父进程退出，它被 PID 1 收养（PPID=1）"],
            ["子进程死了但 ps 还能看到", "父进程没 wait，留下僵尸（p15）"]]
    table(s, M, y + 3.86, CW, [4.20, 7.88], rows, size=8.2, row_h=0.26)
    foot(s, prs, "解析 → fork → exec → wait；四步解释清楚，后面所有现象都能推出来")


# ================================================================= 08 优先级
def p08(prs):
    s, y = pg(prs, "§1 优先级", "nice 值是“谦让程度”：0 是默认，19 最谦让，-20 最霸道",
              "本机 PR = 20 + NI，实测 nice 0 时 PR 20、nice 10 时 PR 30")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ top -b -n1 -p $p0 -p $p1        # 一个默认、一个 nice 10",
        "  PID USER   PR  NI    VIRT    RES  S  %CPU  TIME+ COMMAND",
        " 1658 user   20   0    8872      0  S   0.0  0:00.00 sleep",
        " 1659 user   30  10    8872      0  S   0.0  0:00.00 sleep",
    ], size=7.4, label="实测：top 里 PR 与 NI 同步变化（PR = 20 + NI）")
    out_block(s, M, y + 1.38, 7.45, 1.12, [
        "$ renice -n 19 -p 1556",
        "1556 (process ID) old priority 0, new priority 19",
        "$ nice -n -5 sleep 1",
        "nice: cannot set niceness: Permission denied        ← 报错，但退出码仍是 0",
    ], size=7.4, label="实测：降低优先级随便改，提高要 root", accent=P["orange"])
    rows = [["写法", "谁可以", "说明"],
            ["nice -n 10 cmd", "所有人（只能改低）", "启动时就带上 niced 值"],
            ["renice -n 19 -p PID", "所有者或 root", "改正在跑的进程"],
            ["renice -n -5 -p PID", "只有 root / CAP_SYS_NICE", "提高优先级必须特权"],
            ["ps -o pid,ni,pri", "—", "本机 PRI = 19 − NI，与 top 的 PR 相反"]]
    table(s, M, y + 2.54, 7.45, [2.35, 2.40, 2.70], rows, size=8.0, row_h=0.30, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 2.54, "什么时候真的要用", "green")
    for i, t in enumerate([
            "备份、编译、转码这类“能吃满 CPU”的任务，nice -n 19 之后不抢前台",
            "不要用 renice 去“救”卡住的服务：卡住的进程通常已放弃 CPU",
            "真正需要实时性的场景用 chrt（SCHED_FIFO/RR），那是另一套机制",
            "nice 失败时退出码是 0：脚本里判断“有没有生效”要看 stderr 或事后查 NI"]):
        text(s, rx, y + 2.82 + i * 0.50, 4.40, 0.46, "·  " + t, size=8.4, color=P["sub"])
    text(s, M, y + 4.56, 7.45, 0.24,
         "类比（仅帮助理解）：相当于 Windows 任务管理器的“设置优先级”，只是 Linux 数字越大越谦让，方向相反。",
         size=8.6, color=P["line"])
    foot(s, prs, "NI 越小越霸道（-20..19）；降优先级自由，升要 root；top 的 PR = 20 + NI")


# ================================================================= 09 作业控制
def p09(prs):
    s, y = pg(prs, "§1 作业", "&、jobs、fg、bg、disown、nohup：前台后台的六件套",
              "作业是 shell 自己记账的概念，不是内核概念——所以换个终端就看不见了")
    out_block(s, M, y + 0.02, 6.85, 1.04, [
        "$ bash -c 'set -m; sleep 60 & jobs; kill %1'",
        "[1]+  Running                 sleep 60 &",
        "$ bash -c 'set -m; sleep 60 & disown; jobs'",
        "（空）            ← disown 之后 shell 不再记账",
    ], size=7.4, label="实测：jobs 列的是 shell 的账本")
    out_block(s, M, y + 1.16, 6.85, 1.00, [
        "$ nohup sleep 2 >/dev/null 2>&1 &",
        "$ ps -o pid,ppid,stat,comm -C sleep",
        "  PID  PPID STAT COMMAND",
        " 1299     1 S    sleep      ← 父已经是 PID 1",
    ], size=7.4, label="实测：nohup + & 之后，父进程变成了 1", accent=P["green"])
    rows = [["写法", "干什么", "终端关了会怎样"],
            ["cmd &", "丢到后台，继续用终端", "收到 HUP，通常被杀"],
            ["jobs / fg %1 / bg %1", "看账本 / 拿回前台 / 让它在后台继续跑", "—"],
            ["nohup cmd &", "忽略 HUP，输出重定向到 nohup.out", "继续跑，被 PID 1 收养"],
            ["disown %1", "从 shell 账本里删掉（还在跑）", "继续跑，但 jobs 看不见"],
            ["setsid cmd", "新会话新进程组，彻底脱离终端", "继续跑，且能整组杀（p16）"]]
    table(s, M, y + 2.24, 6.85, [2.10, 3.05, 1.70], rows, size=8.2, row_h=0.30, mono_cols=(0,))
    rx = 7.75
    label(s, rx, y + 2.24, "三条实战经验", "orange")
    for i, t in enumerate([
            "跑长任务一律 nohup cmd > log 2>&1 &：不然终端一断就没",
            "要“整组杀”就用 setsid 起：否则后台作业各自一个进程组",
            "别指望 disown 能防误杀：它只是删账本，进程还在，kill 照样杀得掉",
            "Ctrl-Z 再 bg = 先暂停（T 状态）再转后台，作业号不变"]):
        text(s, rx, y + 2.52 + i * 0.52, 4.95, 0.48, "·  " + t, size=8.4, color=P["sub"])
    quote(s, M, y + 4.14, 6.85, 0.56,
          "为什么 nohup 之后 PPID 是 1：父进程（你的 shell）退出了，它成了孤儿，被 PID 1 收养——这条在 p15 会再验证一次。",
          size=10.2)
    foot(s, prs, "& 后台、jobs 看账、fg/bg 前后台、nohup 抗 HUP、setsid 彻底脱终端")


# ================================================================= 10 信号是什么
def p10(prs):
    s, y = pg(prs, "§2 信号", "信号是内核替别人递的一张纸条：编号 1–64，一共 64 张",
              "发信号的人可以是内核（段错误、Ctrl-C），也可以是另一个进程（kill）")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ kill -l | head -3",
        " 1) SIGHUP   2) SIGINT   3) SIGQUIT  4) SIGILL   5) SIGTRAP",
        " 6) SIGABRT  7) SIGBUS   8) SIGFPE   9) SIGKILL 10) SIGUSR1",
        "11) SIGSEGV 12) SIGUSR2 13) SIGPIPE 14) SIGALRM 15) SIGTERM",
        "$ kill -l | wc -l        → 13 行，共 64 个信号",
    ], size=7.4, label="实测：kill -l 列出全部编号")
    rows = [["编号", "名字", "谁发它", "默认行为"],
            ["1", "SIGHUP", "终端断开 / 服务重载配置", "终止"],
            ["2", "SIGINT", "Ctrl-C", "终止"],
            ["3", "SIGQUIT", "Ctrl-\\", "终止 + core"],
            ["9", "SIGKILL", "kill -9", "强杀，不可拦不可忽略"],
            ["11", "SIGSEGV", "非法内存访问（内核发）", "终止 + core"],
            ["13", "SIGPIPE", "往已关闭的管道写（03 讲的 yes|head）", "终止"],
            ["15", "SIGTERM", "kill 默认", "终止（可拦）"],
            ["17", "SIGCHLD", "子进程状态变化", "忽略"],
            ["18/19", "SIGCONT / SIGSTOP", "继续 / 暂停", "继续 / 停止"],
            ["20", "SIGTSTP", "Ctrl-Z", "停止"]]
    table(s, M, y + 1.44, 7.45, [0.75, 1.90, 3.60, 1.20], rows, size=8.4, row_h=0.29, mono_cols=(1,))
    rx = 8.30
    label(s, rx, y + 1.44, "三个必须记住的编号", "orange")
    for i, (n, t) in enumerate([
            ("2", "INT：你按的 Ctrl-C，程序可以拦下来做清理"),
            ("15", "TERM：kill 的默认，程序同样可以拦——先试它"),
            ("9", "KILL：既不能拦也不能忽略，内核直接收走")]):
        text(s, rx, y + 1.72 + i * 0.60, 0.50, 0.26, n, size=15, color=P["orange"], bold=True)
        text(s, rx + 0.52, y + 1.74 + i * 0.60, 3.85, 0.50, t, size=8.4, color=P["sub"])
    quote(s, rx, y + 3.66, 4.40, 0.86,
          "信号不是“命令”，是内核在进程的信号表上打一个标记，等它下次从内核态回到用户态时处理。"
          "所以卡在 D 状态的进程读到不这个标记。", size=8.4)
    foot(s, prs, "64 个信号，日常只需要 2 / 15 / 9 三个；13 号 SIGPIPE 是 03 讲那个 yes|head 的幕后")


# ================================================================= 11 退出码 128+n
def p11(prs):
    s, y = pg(prs, "§2 kill", "被信号杀死的进程，退出码是 128 + 信号号——这是能背下来的",
              "同一条 sleep，换不同信号，退出码严格对应：TERM 143、KILL 137、HUP 129、INT 130、QUIT 131")
    out_block(s, M, y + 0.02, 7.45, 1.16, [
        "$ bash -c 'set -m; sleep 60 & p=$!; kill -TERM $p; wait $p; echo $?'",
        "143          ← 128 + 15",
        "$ ... kill -KILL $p ...   → 137      （128 + 9）",
        "$ ... kill -HUP  $p ...   → 129      （128 + 1）",
        "$ ... kill -INT  $p ...   → 130      （128 + 2）",
        "$ ... kill -QUIT $p ...   → 131      （128 + 3）",
    ], size=7.4, label="实测：五个信号，五个可预测的退出码")
    out_block(s, M, y + 1.54, 7.45, 0.94, [
        "$ bash -c 'sleep 60 & p=$!; kill -INT $p; wait $p; echo $?'",
        "0            ← 没开 set -m，后台进程默认忽略 INT/QUIT",
    ], size=7.4, label="实测：一个把人坑很久的例外", accent=P["orange"])
    rows = [["退出码", "含义", "怎么记住"],
            ["0", "成功", "—"],
            ["1", "通用失败 / 脚本自己 exit 1", "业务失败"],
            ["2", "用法错（自己约定的）", "04 讲：参数校验 exit 2"],
            ["126", "找到命令但不能执行（没 x 位）", "126 权限"],
            ["127", "命令不存在", "127 找不到"],
            ["128+n", "被第 n 号信号杀死", "143=TERM 137=KILL"]]
    table(s, 8.30, y + 0.02, 4.40, [1.00, 2.10, 1.30], rows, size=8.4, row_h=0.32, mono_cols=(0,))
    label(s, 8.30, y + 2.24, "为什么值得记", "green")
    text(s, 8.30, y + 2.52, 4.40, 1.10,
         "看一个服务的退出码是 143 还是 1，就能判断它是“被人停的”还是“自己崩的”。"
         "137 说明有人动用了 -9，通常意味着它已经不听 TERM 了。", size=8.4, color=P["sub"])
    quote(s, M, y + 2.60, 7.45, 0.80,
          "那个例外要单独记：非交互 shell 的后台进程默认忽略 SIGINT/SIGQUIT（没有作业控制），"
          "所以 04 讲里 kill -INT 没反应、这里退出码是 0。想复现“Ctrl-C 效果”必须 set -m。", size=9.0)
    quote(s, M, y + 3.48, 7.45, 0.80,
          "为什么偏偏是 128：exit 的退出码只有 8 位，0–127 留给程序自己用，128 以上就规定给“被信号打断”。"
          "所以 128 不是随便定的常数，是位宽留下的边界。", size=9.4)
    foot(s, prs, "128 + 信号号；143 被 TERM、137 被 KILL；后台进程默认不理 INT")


# ================================================================= 12 TERM vs KILL
def p12(prs):
    s, y = pg(prs, "§2 TERM vs KILL", "kill -15 是“请你退出”，kill -9 是“现在就没了”",
              "区别只有一个：能不能拦。但这一点决定了数据会不会写坏、锁会不会没释放")
    out_block(s, M, y + 0.02, 7.45, 0.98, [
        "$ ./sig &   kill -TERM $!      # 程序注册了 handler",
        "pid=1343 已注册 TERM/INT handler，等待信号",
        "[handler] 收到信号 15，先清理再退        ← 有机会收尾",
    ], size=7.4, label="实测：TERM 被拦下来了，清理逻辑跑完才退")
    out_block(s, M, y + 1.12, 7.45, 0.94, [
        "$ ./sig &   kill -KILL $!      # 同一个程序，换 9 号",
        "pid=1351 已注册 TERM/INT handler，等待信号",
        "（没有 handler 输出）                     ← 内核直接收走",
    ], size=7.4, label="实测：KILL 完全不给机会", accent=P["orange"])
    rows = [["对比项", "SIGTERM（15）", "SIGKILL（9）"],
            ["能被 handler 捕获", "能", "不能"],
            ["能忽略 / 阻塞", "能", "不能"],
            ["来得及删临时文件、解锁、落盘", "能", "不能"],
            ["对 D 状态进程", "也杀不掉", "也杀不掉"],
            ["该不该先试", "应该，先 TERM 再等几秒", "最后手段"]]
    table(s, M, y + 2.16, 7.45, [3.10, 2.20, 2.15], rows, size=8.4, row_h=0.32)
    rx = 8.30
    label(s, rx, y + 2.16, "标准停机顺序", "green")
    for i, t in enumerate([
            "① kill -TERM，等 5–10 秒（给它时间写盘、关连接）",
            "② 还在？kill -TERM 再来一次，很多程序第二次才退",
            "③ 只能到这一步：kill -9，然后接受“可能丢数据”",
            "④ 用 systemctl stop 代替手动 kill：它自带这套顺序和超时"]):
        text(s, rx, y + 2.44 + i * 0.48, 4.40, 0.44, t, size=8.4, color=P["sub"])
    label(s, M, y + 4.10, "为什么 -9 危险", "orange")
    text(s, M, y + 4.38, 7.45, 0.62,
         "进程持有的文件锁、共享内存、写了一半的文件都不会被清，下一次启动可能直接起不来。数据库尤其明显。",
         size=9.0, color=P["sub"])
    foot(s, prs, "TERM 能拦能做清理，KILL 不能；停机顺序 TERM → 再 TERM → 最后 KILL")


# ================================================================= 13 INT QUIT HUP TSTP
def p13(prs):
    s, y = pg(prs, "§2 终端信号", "Ctrl-C、Ctrl-\\、Ctrl-Z、关窗口：四个按键四个信号",
              "它们都不是终端“发命令”，而是终端把你的按键翻译成一个信号，送给前台进程组")
    rows = [["你做的动作", "信号", "默认结果", "实测退出码"],
            ["Ctrl-C", "SIGINT (2)", "终止", "130"],
            ["Ctrl-\\", "SIGQUIT (3)", "终止 + 生成 core", "131"],
            ["Ctrl-Z", "SIGTSTP (20)", "暂停（T 状态）", "—"],
            ["关闭终端 / SSH 断开", "SIGHUP (1)", "终止", "129"],
            ["kill -STOP", "SIGSTOP (19)", "暂停，不可捕获", "—"],
            ["kill -CONT", "SIGCONT (18)", "从 T 恢复", "—"]]
    table(s, M, y + 0.02, 7.45, [2.25, 1.80, 2.15, 1.25], rows, size=8.6, row_h=0.34)
    out_block(s, M, y + 2.56, 7.45, 1.02, [
        "$ kill -STOP <pid>;  ps -o pid,stat,comm -C sleep",
        " 1526 T    sleep          ← T 就是被按住了",
        "$ kill -CONT <pid>;  ps -o pid,stat,comm -C sleep",
        " 1526 S    sleep          ← 恢复了，回到等事件的 S",
    ], size=7.4, label="实测：STOP/CONT 是“按下/松开”一对", accent=P["blue"])
    rx = 8.30
    label(s, rx, y + 0.02, "三条容易忽略", "orange")
    for i, t in enumerate([
            "Ctrl-Z 只是暂停，进程还在、还占内存；要么 fg 继续，要么 kill 掉",
            "Ctrl-\\ 会生成 core dump（本机 ulimit -c 0，所以只看到退出码 131）",
            "关窗口杀的是“前台进程组”，所以 nohup/setsid 才能活（p9）"]):
        text(s, rx, y + 0.30 + i * 0.48, 4.40, 0.44, "·  " + t, size=8.4, color=P["sub"])
    quote(s, M, y + 3.70, 7.45, 0.76,
          "服务进程通常把 HUP 重新定义成“重载配置”（nginx、sshd 都是），所以 kill -HUP 有时不是杀它，是让它 reread。"
          "这是 HUP 最容易被误解的地方。", size=9.2)
    analogy(s, y + 4.60, "Windows 的 Ctrl-C 也能被程序接管，但没有 Ctrl-Z 暂停这类作业控制，也没有 HUP 这个“终端断了”的信号。")
    foot(s, prs, "INT 2 / QUIT 3 / TSTP 20 / HUP 1；STOP 与 CONT 是一对，且 STOP 不可捕获")


# ================================================================= 14 写 handler
def p14(prs):
    s, y = pg(prs, "§2 handler", "自己写 handler：能拦，但标准信号不排队，发十次只收到一次",
              "这是新手最容易踩的一个坑：以为信号是消息队列，其实只是一个位标记")
    code_s = """#include <stdio.h>
#include <signal.h>
#include <unistd.h>
static int n = 0;
static void on(int s){ n++; printf("handler 第 %d 次\\n", n); }
int main(void){
    signal(SIGUSR1, on);          // 老接口，语义不完整
    printf("pid=%d 准备连发 10 个 USR1\\n", getpid());
    sleep(3);
    printf("一共收到 %d 次\\n", n);
    return 0;
}"""
    code(s, M, y + 0.02, 6.85, code_s, size=7.4)
    out_block(s, 7.75, y + 0.02, 4.95, 1.10, [
        "$ for i in $(seq 1 10); do kill -USR1 $p; done",
        "pid=1367 准备连发 10 个 USR1",
        "handler 第 1 次",
        "一共收到 1 次                ← 十发只中一",
    ], size=7.2, label="实测：标准信号会被合并", accent=P["orange"])
    rows = [["接口", "差别", "建议"],
            ["signal()", "老接口，行为依实现而异，处理期间信号可能被重置", "只在玩具代码里用"],
            ["sigaction()", "能设屏蔽字、SA_RESTART、附带信息", "生产代码用它"],
            ["实时信号 SIGRTMIN+n", "会排队，不丢", "真需要“计数”时才用"],
            ["handler 里能干什么", "只能调用 async-signal-safe 函数（write、_exit）", "别 printf、别 malloc"]]
    table(s, M, y + 1.98, 6.85, [2.05, 3.00, 1.80], rows, size=8.4, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 4.02, 6.85, 0.80,
          "所以 shell 里写 trap 也一样：trap 处理函数在“下一个命令边界”才跑，连发多个 TERM 只处理一次。"
          "要计数就得自己用文件或计数器补。", size=9.0)
    rx = 7.75
    label(s, rx, y + 1.98, "handler 里绝对不能做的", "orange")
    for i, t in enumerate([
            "printf / malloc / free：不是信号安全的，可能死锁",
            "访问全局变量不加 volatile sig_atomic_t：可能被优化掉",
            "在 handler 里做重活：信号会嵌套，主流程会被打断",
            "改 n 却不声明 volatile：sleep 返回后 n 可能读到旧值"]):
        text(s, rx, y + 2.26 + i * 0.56, 4.95, 0.52, "·  " + t, size=8.4, color=P["sub"])
    foot(s, prs, "能拦 ≠ 能收全；标准信号是位标记会合并，要排队用 SIGRTMIN+n")


# ================================================================= 15 僵尸与孤儿
def p15(prs):
    s, y = pg(prs, "§2 僵尸与孤儿", "僵尸：已经死了，但还在 ps 里；孤儿：活着，但爹没了",
              "两个词的共同点是都跟“父进程”有关，跟进程活没活没关系")
    out_block(s, M, y + 0.02, 7.45, 1.36, [
        "$ ./z &      # 子进程立刻 _exit(7)，父进程故意不 wait",
        "child=1266 父进程故意不 wait，睡 8 秒",
        "$ ps -o pid,ppid,stat,comm -C z",
        " 1265  1263 S    z",
        " 1266  1265 Z    z <defunct>     ← 死了，但占着 PID",
    ], size=7.4, label="实测：Z 状态 + <defunct> 就是僵尸")
    out_block(s, M, y + 1.44, 7.45, 1.04, [
        "$ bash -c 'sleep 20 & exit 0'    # 父立刻退出",
        "$ ps -o pid,ppid,stat,comm -C sleep",
        " 1592     1 S    sleep           ← 孤儿被 PID 1 收养",
    ], size=7.4, label="实测：孤儿不占名额，会被 PID 1 接管", accent=P["green"])
    rows = [["", "僵尸 Z", "孤儿"],
            ["是什么", "已退出，但父进程没 wait，进程表项还占着", "还活着，父进程先退出了"],
            ["会不会占资源", "不占内存/CPU，只占一个 PID 槽位", "正常占资源，正常跑"],
            ["怎么处理", "让父进程 wait / 父进程退出 / 重启父进程", "无需处理，PID 1 会接手"],
            ["kill -9 有用吗", "没用：它已经死了，没有可杀的东西", "有用，正常杀"],
            ["危害", "PID 耗尽后新进程起不来（fork 失败）", "几乎无危害"]]
    table(s, M, y + 2.56, 7.45, [1.75, 3.35, 2.35], rows, size=8.2, row_h=0.28)
    rx = 8.30
    label(s, rx, y + 2.56, "怎么发现、怎么清", "green")
    for i, t in enumerate([
            "查：ps -eo stat,pid,ppid,comm | awk '$1 ~ /Z/'",
            "查：ps -eo stat | grep -c Z 一直涨就是有 bug",
            "清：杀掉它的父进程，僵尸被 PID 1 收走",
            "根治：父进程必须 wait / waitpid，或用 SIGCHLD + wait 循环"]):
        text(s, rx, y + 2.84 + i * 0.50, 4.40, 0.46, "·  " + t, size=8.2, color=P["sub"])
    quote(s, M, y + 4.42, 7.45, 0.44,
          "僵尸是“死给你看但没人埋”，孤儿是“爹没了但活得挺好”。被问“僵尸怎么杀”，答案是“杀不掉，要杀它爹”。",
          size=9.4)
    foot(s, prs, "Z 已死不占资源只占 PID；孤儿不需要管；清僵尸只能动它的爹")


# ================================================================= 16 脚本里的信号
def p16(prs):
    s, y = pg(prs, "§2 脚本里", "脚本收尾的三件套：kill -0 探活、trap 清理、按进程组杀",
              "04 讲讲过 trap，这里补两个更实战的：怎么判断一个 PID 还活着、怎么一次杀一组")
    out_block(s, M, y + 0.02, 7.45, 0.92, [
        "$ sleep 30 & p=$!;  kill -0 $p; echo $?   → 0    活着",
        "$ kill $p; sleep 0.2;  kill -0 $p; echo $?   → 1  已死",
    ], size=7.4, label="实测：kill -0 不发信号，只探活（权限不够时返回 1，不是 0）")
    out_block(s, M, y + 1.02, 7.45, 1.34, [
        "$ bash grp.sh        # 脚本里两个 sleep，kill -- -PGID",
        " 1714  1713 bash     ← 脚本自己也在这一组里",
        " 1715  1713 sleep",
        " 1716  1713 sleep",
        "Terminated      脚本退出码=143     ← 连自己一起杀了",
    ], size=7.4, label="实测：同组的脚本会被自己一起杀掉", accent=P["orange"])
    out_block(s, M, y + 2.46, 7.45, 1.00, [
        "$ setsid bash -c 'sleep 60 & sleep 60 & wait' &",
        "$ kill -- -1721     # 1721 是这个新会话的进程组",
        "$ ps -o pid,comm -g 1721  →  空    三个一起没了",
    ], size=7.4, label="实测：setsid 隔离之后才能安全地整组杀", accent=P["green"])
    rx = 8.30
    label(s, rx, y + 0.02, "三段标准写法", "green")
    code(s, rx, y + 0.30, 4.40, '''trap 'kill $child 2>/dev/null; rm -f $tmp' EXIT
setsid ./worker > log 2>&1 &
pgid=$!
wait $pgid || echo 异常退出''', size=7.2)
    quote(s, M, y + 3.52, CW, 0.76,
          "顺序很重要：先 trap 再起子进程。反过来的话，子进程还没起来就崩，trap 里的 $child 是空的。"
          "另外 kill -0 返回 1 有两种原因：进程没了，或者不是你的进程（权限）。", size=9.6)
    text(s, rx, y + 1.72, 4.40, 0.86,
         "pgid=$! 拿到的就是 setsid 新建的会话首进程，它同时也是新进程组的 PGID；所以 kill -- -$pgid 正好是整组。",
         size=8.4, color=P["sub"])
    foot(s, prs, "kill -0 探活、trap EXIT 清理、setsid + kill -- -PGID 整组收")


# ================================================================= 17 ps 字段
def p17(prs):
    s, y = pg(prs, "§3 ps", "ps 怎么读：先看 VSZ 会被吓到，真正要看的是 RSS",
              "VSZ 是虚拟地址空间（可以几 G），RSS 才是真正压在物理内存上的")
    out_block(s, M, y + 0.02, 7.45, 1.46, [
        "$ ps -eo pid,ppid,stat,ni,pri,vsz,rss,etime,comm --sort=-rss | head -6",
        "  PID  PPID STAT NI PRI     VSZ   RSS   ELAPSED COMMAND",
        "  582   280 Sl    0  19  311960 77788     04:40 python-server",
        "  326    62 Ssl   0  19 51160168 51568   04:42 chrome",
        "  722   385 Sl    0  19 1459914232 20472 04:39 chrome",
        " 1227  1226 S     0  19    11196   920    10:00 bash",
    ], size=7.2, label="实测：chrome 的 VSZ 1.4 T，RSS 只有 20 M")
    rows = [["列", "含义", "怎么用"],
            ["VSZ", "虚拟地址空间（KB）", "大不代表占内存，别慌"],
            ["RSS", "实际占的物理内存（KB）", "看内存就看它"],
            ["STAT", "状态 + 修饰（l 多线程 / s 会话首 / + 前台）", "判断角色"],
            ["NI / PRI", "nice 值 / 优先级", "本机 PRI = 19 − NI"],
            ["ETIME", "已运行时长", "和日志时间对得上"],
            ["TIME", "累计占用 CPU 时间", "高 = 真在算，不只是活着"]]
    table(s, M, y + 1.52, 7.45, [1.15, 3.60, 2.70], rows, size=8.4, row_h=0.26, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 1.52, "四种常用组合", "orange")
    for i, (t, d) in enumerate([
            ("ps aux", "BSD 风格，带 %CPU/%MEM 和完整命令"),
            ("ps -ef", "System V 风格，带 UID 和完整命令"),
            ("ps -eo pid,ppid,stat,comm --forest", "看进程树，判断谁起的谁"),
            ("ps -eo ... --sort=-rss | head", "按内存排序找大户")]):
        text(s, rx, y + 1.80 + i * 0.56, 4.40, 0.24, t, size=8.4, color=P["ink"], bold=True)
        text(s, rx, y + 2.02 + i * 0.56, 4.40, 0.30, d, size=8.0, color=P["sub"])
    quote(s, M, y + 4.02, 7.45, 0.76,
          "一个排障习惯：先 ps -eo pid,ppid,stat,etime,comm 看现状，再决定要不要看 /proc（p19）。"
          "别一上来就 top，它会动、会误导。", size=9.2)
    foot(s, prs, "VSZ 是许愿、RSS 是实际；--sort=-rss 找内存大户，--forest 看父子")


# ================================================================= 18 top 与负载
def p18(prs):
    s, y = pg(prs, "§3 top / 负载", "load average 三个数：1/5/15 分钟的平均排队长度",
              "它不是 CPU 百分比，是“有多少个活要干”。对比核数才知道高不高")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ uptime",
        " 12:47:34 up 10 min, 0 users, load average: 0.92, 0.46, 0.19",
        "$ nproc; cat /proc/loadavg",
        "2",
        "0.92 0.46 0.19 2/231 1404       ← 2 个核，最近 1 分钟 0.92 在排队",
    ], size=7.4, label="实测：本机 2 核，load 0.92 大约是半忙")
    rows = [["指标", "含义", "判断标准"],
            ["load 1/5/15", "平均“可运行 + 不可中断”的任务数", "持续 > 核数 就要查"],
            ["%CPU（top）", "单核口径，多核可超 100%", "400% = 吃满 4 核"],
            ["us / sy / wa", "用户态 / 内核态 / 等 IO", "wa 高 = 卡在磁盘"],
            ["si / hi", "软/硬中断", "网络打满时高"],
            ["zombie 数", "top 第二行", "不降就是父进程有 bug"]]
    table(s, M, y + 1.50, 7.45, [1.55, 3.55, 2.35], rows, size=8.6, row_h=0.30)
    rx = 8.30
    label(s, rx, y + 1.50, "三条读法", "green")
    for i, t in enumerate([
            "load 高但 CPU 空：大概率 wa 高，卡在 IO（p5 的 D 状态）",
            "load 高、us 也高：真的是算力不够，加核或优化",
            "load 不高但很卡：看单个进程的 TIME+ 和是否 D 状态"]):
        text(s, rx, y + 1.78 + i * 0.56, 4.40, 0.52, "·  " + t, size=8.4, color=P["sub"])
    quote(s, M, y + 3.68, 7.45, 0.76,
          "load 里包含 D 状态的任务，这是它常被误读的地方：一个卡在坏盘上的进程会让 load 涨，但 CPU 一点没忙。"
          "所以 load 高先看 wa 和 D 进程。", size=9.2)
    analogy(s, y + 4.58, "相当于 Windows 任务管理器里的“处理器队列长度”，只是 Linux 把它按 1/5/15 分钟做了平滑。")
    foot(s, prs, "load 是排队长度不是百分比；和 nproc 比；高而 CPU 空就是 IO 卡住")


# ================================================================= 19 /proc
def p19(prs):
    s, y = pg(prs, "§3 /proc", "/proc/<pid>/ 是内核给你开的窗口：不用装任何工具就能看进程",
              "ps、top、lsof 全都是读这些文件拼出来的；会读 /proc，就等于会自己写 ps")
    out_block(s, M, y + 0.02, 7.45, 1.44, [
        "$ p=$(pgrep -x sleep | head -1); grep -E '^(Name|State|Pid|PPid|Threads|VmRSS)' /proc/$p/status",
        "Name:    sleep",
        "State:   S (sleeping)",
        "Pid:     1390",
        "PPid:    1",
        "Threads: 1",
        "VmRSS:   0 kB",
    ], size=7.2, label="实测：status 里是 ps 那几列的原始字段")
    out_block(s, M, y + 1.58, 7.45, 0.96, [
        "$ tr '\\0' ' ' < /proc/$p/cmdline;  readlink /proc/$p/cwd",
        "sleep 30",
        "/tmp/lx06                  ← 它启动时在哪个目录",
    ], size=7.4, label="实测：cmdline 用 \\0 分隔，cwd 是软链", accent=P["blue"])
    out_block(s, M, y + 2.66, 7.45, 0.96, [
        "$ ls -l /proc/self/fd",
        "0 -> /dev/null   1 -> pipe:[9865]   2 -> o14.txt",
    ], size=7.4, label="实测：fd 就是 03 讲那张 fd 表（0/1/2 各指一边）", accent=P["green"])
    rows = [["看什么", "文件", "用途"],
            ["命令、参数", "cmdline", "确认它到底在跑什么"],
            ["环境变量", "environ", "查 PATH/密钥泄漏"],
            ["工作目录", "cwd（软链）", "查相对路径错乱"],
            ["开了哪些文件", "fd/", "查句柄泄漏、被谁占着"],
            ["内存映射", "maps", "查加载了哪些 so（09 讲）"],
            ["线程", "task/", "看每个线程的状态"]]
    table(s, 8.30, y + 0.02, 4.40, [1.20, 1.30, 1.90], rows, size=8.2, row_h=0.30, mono_cols=(1,))
    rx = 8.30
    label(s, rx, y + 2.66, "两个无需工具的绝活", "orange")
    for i, t in enumerate([
            "/proc/self/ 永远指向“当前读它的那个进程”，写脚本特别方便",
            "进程删了但没退出：ls /proc/PID/fd 会看到 (deleted)，空间要等它退出才释放"]):
        text(s, rx, y + 2.94 + i * 0.62, 4.40, 0.58, "·  " + t, size=8.2, color=P["sub"])
    quote(s, M, y + 3.86, CW, 0.66,
          "/proc 的另一个用法是“按需现查”：不用装任何工具，cat 一次就知道它读的什么配置、开的哪些连接。"
          "容器里没有 ps 的时候，这就是唯一的路。", size=9.6)
    foot(s, prs, "status / cmdline / cwd / fd / environ / maps——ps 与 lsof 全是这些文件拼的")


# ================================================================= 20 端口找进程
def p20(prs):
    s, y = pg(prs, "§3 端口", "端口被占：ss 一条命令给出 PID，lsof 给同一个答案",
              "线上最常问的两个问题之一（另一个是“谁把内存吃了”）")
    out_block(s, M, y + 0.02, 7.45, 0.96, [
        "$ python3 -m http.server 8099 --bind 127.0.0.1 &",
        "$ ss -tlnp | grep 8099",
        "LISTEN 0 5 127.0.0.1:8099 0.0.0.0:* users:((\"python3\",pid=1614,fd=5))",
    ], size=7.4, label="实测：ss 的 users 字段直接给出 pid 和 fd")
    out_block(s, M, y + 1.10, 7.45, 0.82, [
        "$ lsof -i :8099",
        "COMMAND  PID USER FD TYPE DEVICE SIZE/OFF NODE NAME",
        "python3 1614 user  5u IPv4  12097    0t0  TCP localhost:8099 (LISTEN)",
    ], size=7.4, label="实测：lsof 给 PID/USER/FD，信息更全", accent=P["blue"])
    out_block(s, M, y + 2.04, 7.45, 0.82, [
        "$ kill 1614; sleep 0.3; ss -tlnp | grep 8099 || echo 端口已释放",
        "端口已释放",
    ], size=7.4, label="实测：进程一退，端口立刻释放", accent=P["green"])
    rows = [["工具", "命令", "优点 / 缺点"],
            ["ss", "ss -tlnp | grep :80", "最快，系统自带；-l 只听 -t tcp -n 数字 -p 进程"],
            ["lsof", "lsof -i :80", "信息最全，能按文件反查"],
            ["fuser", "fuser -n tcp 80", "直接给 PID，配合 -k 直接杀"],
            ["netstat", "netstat -tlnp", "老工具，很多新系统已不预装"]]
    table(s, M, y + 3.00, 7.45, [1.10, 2.30, 4.05], rows, size=8.6, row_h=0.30, mono_cols=(1,))
    rx = 8.30
    label(s, rx, y + 1.12, "顺序建议", "orange")
    for i, t in enumerate([
            "① ss -tlnp 拿到 PID",
            "② ps -o pid,ppid,stat,comm,etime -p PID 看它是什么",
            "③ 确认不是关键服务，再 kill -TERM",
            "④ 起不来的老服务用 systemctl，别手动抢端口"]):
        text(s, rx, y + 1.40 + i * 0.46, 4.40, 0.42, t, size=8.2, color=P["sub"])
    label(s, rx, y + 3.34, "一个坑", "orange")
    text(s, rx, y + 3.62, 4.40, 0.78,
         "ss -p 只有 root 才看得到别人的进程名；普通用户看到的 users 字段是空的，那时用 sudo ss -tlnp。",
         size=8.2, color=P["sub"])
    foot(s, prs, "ss -tlnp | grep :端口 是标准动作；-p 要 root 才全；杀之前先 ps 看一眼")


# ================================================================= 21 杀不掉
def p21(prs):
    s, y = pg(prs, "§3 杀不掉", "kill -9 都杀不掉？只有五种可能，逐个排",
              "先看错误信息：Operation not permitted 是权限，No such process 是 PID 变了，没报错但还在是别的原因")
    out_block(s, M, y + 0.02, 7.45, 1.14, [
        "$ sudo sleep 60 &      # 起一个 root 的进程",
        "$ kill -9 <root 的 pid>",
        "kill: (1626) - Operation not permitted     退出码=1",
        "$ sudo pkill -x sleep  →  才杀得掉",
    ], size=7.4, label="实测：不是自己的进程，-9 也动不了")
    rows = [["现象", "真相", "怎么办"],
            ["Operation not permitted", "不是你的进程，也不是 root", "sudo 或找 owner"],
            ["No such process", "PID 已经被回收/复用，你打的是旧号", "重新 ps 找"],
            ["没报错，进程还在", "被 systemd / supervisor 立刻重启", "systemctl stop 而不是 kill"],
            ["状态是 D", "卡在内核 IO，信号要等它回到用户态", "等 IO 超时 / 重启机器"],
            ["是内核线程（方括号名）", "没有用户态，杀不了也不该杀", "别动"],
            ["PID 1", "init/systemd，内核不允许", "它死了系统就崩"]]
    table(s, M, y + 1.28, 7.45, [2.55, 3.00, 1.90], rows, size=8.4, row_h=0.34)
    rx = 8.30
    label(s, rx, y + 1.28, "一条排错链", "green")
    for i, t in enumerate([
            "① ps -p PID -o pid,ppid,stat,comm：还在不在、什么状态",
            "② ps -o user= -p PID：是不是我的进程",
            "③ ps -o ppid= -p PID：谁在拉起它（p6 的父进程）",
            "④ systemctl status 名字：是不是被托管",
            "⑤ dmesg | tail：D 状态通常是 IO 报错"]):
        text(s, rx, y + 1.56 + i * 0.54, 4.40, 0.50, t, size=8.2, color=P["sub"])
    label(s, rx, y + 4.32, "最常见的一种“杀不掉”", "orange")
    text(s, rx, y + 4.60, 4.40, 0.90,
         "其实不是杀不掉：kill 完它立刻又起来了，PPID 变成了 systemd。这时该做的是 systemctl stop，或把 Restart= 改掉。",
         size=8.2, color=P["sub"])
    text(s, M, y + 4.22, 7.45, 0.24, "类比（仅帮助理解）：就像 Windows 结束进程后服务又自动重启，得去“服务”里停。",
         size=8.8, color=P["line"])
    foot(s, prs, "EPERM 是权限、No such 是号过期、没报错还在是被重启、D 是 IO、PID 1 不能杀")


# ================================================================= 22 总表
def p22(prs):
    s, y = pg(prs, "小结", "本讲命令总表",
              "▲ = 本讲新增；01–04 讲讲过的命令不再重复")
    left = [["▲ 命令 / 语法", "干什么 / 最容易错的地方"],
            ["▲ ps -eo pid,ppid,stat,comm", "最常用的一行，自己挑列"],
            ["▲ ps --forest", "画进程树，判断谁起的谁"],
            ["▲ ps --sort=-rss", "按内存排序找大户"],
            ["▲ kill PID", "默认发 TERM，不是 9"],
            ["▲ kill -9 / -15 / -2 / -1", "KILL / TERM / INT / HUP"],
            ["▲ kill -0 PID", "只探活不发信号"],
            ["▲ kill -- -PGID", "杀整个进程组（小心自己也在组里）"],
            ["▲ kill -l", "列出全部 64 个信号"],
            ["▲ pkill -x 名字", "按进程名杀，-x 精确匹配"],
            ["▲ pgrep -x 名字", "按名字找 PID"],
            ["▲ jobs / fg %1 / bg %1", "作业控制的账本与前后台"]]
    right = [["▲ 命令 / 语法", "干什么 / 最容易错的地方"],
             ["▲ cmd & / nohup cmd &", "后台跑 / 抗 HUP"],
             ["▲ disown %1", "从 shell 账本删掉，进程还在"],
             ["▲ setsid cmd", "新会话，能整组杀"],
             ["▲ Ctrl-C / -\\ / -Z", "INT / QUIT / TSTP"],
             ["▲ nice -n N cmd", "启动时降优先级（只能降）"],
             ["▲ renice -n N -p PID", "改运行中的（升要 root）"],
             ["▲ top -b -n1 -p PID", "非交互看一眼某进程"],
             ["▲ uptime / /proc/loadavg", "三个负载数"],
             ["▲ ss -tlnp | grep :端口", "端口找进程（-p 要 root）"],
             ["▲ lsof -i :端口", "同上，信息更全"],
             ["▲ /proc/PID/{status,fd,cwd}", "不用工具看进程"]]
    table(s, M, y + 0.02, 5.90, [2.15, 3.75], left, size=8.2, row_h=0.315, mono_cols=(0,))
    table(s, 6.80, y + 0.02, 5.90, [2.15, 3.75], right, size=8.2, row_h=0.315, mono_cols=(0,))
    quote(s, M, y + 4.10, CW, 0.72,
          "只背三行：kill 默认是 15 不是 9、退出码 128+信号号、僵尸要杀它爹。这三条覆盖本讲一半的面试题。",
          size=10.8)
    foot(s, prs, "ps 看现状、kill 说话、/proc 深挖、ss 找端口——四件事撑起进程排障")


# ================================================================= 23 五个坑
def p23(prs):
    s, y = pg(prs, "踩坑", "五个坑，全部有本讲实测支撑",
              "四个是“看起来正常”，一个是“根本杀不掉”")
    rows = [["现象", "真相", "怎么避免"],
            ["kill -INT 后台进程，没反应", "非交互 shell 的后台进程默认忽略 INT/QUIT（退出码 0）", "用 TERM，或 set -m"],
            ["kill -9 后 ps 里还有 <defunct>", "那是僵尸，已经死了，没有可杀的实体", "杀它的父进程"],
            ["kill -- -PGID 把脚本自己也杀了", "脚本和子进程在同一进程组", "setsid 隔离后再整组杀"],
            ["VSZ 显示 1.4 T，以为内存爆了", "VSZ 是虚拟地址空间，看 RSS", "ps --sort=-rss"],
            ["kill 掉了但服务又起来了", "systemd / supervisor 在拉起它", "systemctl stop，或改 Restart="]]
    table(s, M, y + 0.06, CW, [3.75, 4.85, 3.48], rows, size=9.0, row_h=0.56)
    label(s, M, y + 3.44, "最反直觉的一条", "orange")
    text(s, M, y + 3.72, CW, 0.62,
         "kill -9 不是“最强”，只是“最不给面子”。它对付不了 D 状态、对付不了僵尸、对付不了别人的进程，"
         "也对付不了 PID 1。真正的“最强”是搞清楚谁在重启它。", size=9.6, color=P["sub"])
    quote(s, M, y + 4.44, CW, 0.62,
          "规律：进程类问题几乎都能用“先 ps 看清楚，再决定发什么信号”解决；一上来就 -9 的人，通常在制造新问题。",
          size=10.2)
    foot(s, prs, "INT 被忽略、僵尸杀不掉、组杀带上自己、VSZ 不等于内存、服务被拉起")


# ================================================================= 24 任务
def p24(prs):
    s, y = pg(prs, "动手", "四个任务，都能自己验对错",
              "全部做完约 20 分钟；都在 /tmp/lx06 下，不需要 root")
    tasks = [("把六种状态里能造的造一遍", "用 yes / sleep / kill -STOP / 父不 wait 造出 R、S、T、Z，各 ps 一次",
              "四种状态字母都对上；能说出 D 为什么造不出"),
             ("验证 128+n", "对同一个 sleep 分别发 TERM/KILL/HUP/INT/QUIT，记五个退出码",
              "143/137/129/130/131；再试试不开 set -m 发 INT，退出码是 0"),
             ("亲手做一个僵尸再清掉", "写个 fork 后父进程不 wait 的小程序，ps 看到 Z，然后杀父进程",
              "Z 消失；能解释“为什么 kill -9 那个 Z 没用”"),
             ("用 ss 抢回被占的端口", "起一个 http.server 占 8099，用 ss 找到 PID，ps 看它，再 kill",
              "三步都成功；能说出 ss 的 -p 为什么在普通用户下没有 users 字段")]
    cy = y + 0.10
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.4, 0.30, t, size=12.0, color=P["ink"], bold=True)
        text(s, 5.15, cy, 7.5, 0.44, d, size=9.4, color=P["sub"])
        text(s, M + 0.50, cy + 0.50, 11.8, 0.26, "自验：" + chk, size=9.0, color=P["teal"])
        cy += 1.16
    foot(s, prs, "四个任务做完，进程与信号的常见现象你都能自己推出来")


# ================================================================= 25 预期
def p25(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "第 05 讲的分水岭：从“会敲 kill”到“知道该发哪个信号、发完会发生什么”")
    cols = [("你现在会", "green", ["看 ps 的 STAT 判断进程在干什么",
                                "解释 kill 之后退出码 143 / 137 的来历",
                                "说清 TERM 与 KILL 的差别，并按顺序停机",
                                "造出并清掉僵尸，解释为什么 -9 对它没用"]),
            ("你还不会", "orange", ["让进程开机自启、定时跑（06 讲）",
                                 "机器起不来时怎么进去救（07 讲）",
                                 "进程为什么慢，是 CPU 还是 IO（08 讲）",
                                 "程序崩了怎么定位到哪一行（10 讲）"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=14.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.60 + i * 0.52, 5.9, 0.40, "·  " + it, size=10.2, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.86, CW, 0.72,
          "隐性收获：以后看到“服务挂了”，你的第一反应会是“谁给它发的信号、退出码是多少”，而不是“重启一下”。",
          size=11.6)
    text(s, M, y + 3.74, CW, 0.52,
         "下一讲 06 服务、定时与环境：把本讲的“父进程是 PID 1”接上 systemd，让进程真正被托管。",
         size=10.6, color=P["sub"])
    foot(s, prs, "过关标志：看到退出码 143 就知道是 TERM，看到 Z 就知道要去动它爹")


# ================================================================= 26 尾页
def p26(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.24, 10.6, 0.24, "第 05 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.60, 10.8, 0.66, "先看清楚，再决定发哪个信号", size=28,
         color=P["green"], bold=True)
    hairline(s, 3.50, 1.05, 10.9)
    text(s, 1.05, 3.72, 10.6, 0.30,
         "下一讲 06 服务、定时与环境 —— 让进程被 systemd 托管，而不是靠 nohup 硬撑", size=12.4, color=P["sub"])
    text(s, 1.05, 4.08, 10.6, 0.30,
         "再下一讲 07 两个急救入口 —— 系统起不来时，谁还能救你", size=12.4, color=P["sub"])
    text(s, 1.05, 6.30, 10.6, 0.24,
         "输出为本机真跑：六种状态 / 退出码 143-137-129-130-131 / 僵尸 Z / 十发一收，实验在 /tmp/lx06",
         size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"{TOTAL} / {TOTAL}", size=10.0,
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
    fns = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p13,
           p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24, p25, p26]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()