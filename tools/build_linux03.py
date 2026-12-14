# -*- coding: utf-8 -*-
"""03-文本处理与管道（28 页，教材式）

四节：重定向与管道 → 文本三件套（grep/sed/awk）→ 效率与引号 → 收口。
所有输出为本机真跑（Ubuntu 22.04.5，实验目录 /tmp/lx04，日志 1 万行 10000 条）。

关键实测：
  /proc/self/fd            -> 0 /dev/null、1 b.txt、2 外层日志
  ls /nope > o 2>&1        -> 53 字节（错误进了文件）
  ls /nope 2>&1 > o        -> 屏幕有错、文件 0 字节
  echo x | { BASHPID }     -> 737 -> 760 变了，$$ 还是 737
  管道里 while 赋值         -> v=1（不回流）；lastpipe 与 < <() 两种解法
  uniq -c 未 sort          -> 1 b / 1 a / 1 b（白做）
  grep '500|502' (BRE)     -> 0；grep -E 同串 -> 719
  awk 错误率                -> 5xx=799 占比 7.99%；avg=0.2396 s
  cut -d' ' -f2 多空格      -> 空；tr -s ' ' 后 -> b
  find | xargs ls          -> 空格文件名被拆开；-print0 + -0 才对
  grep -c 全扫 vs -m1      -> 0.018s vs 0.001s（22 万行）
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
import decklib_paper as DP
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 28
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "03-文本处理与管道.pptx")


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
    text(s, x or M, y, w or CW, 0.26, "类比（仅帮助理解）：" + txt,
         size=10.0, color=P["faint"])


# ================================================================= 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["orange"])
    text(s, 1.05, 1.24, 10.0, 0.24, "LearningLinux · 第 03 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.58, 11.4, 0.92, "文本处理与管道", size=44, color=P["green"], bold=True)
    text(s, 1.05, 2.56, 11.2, 0.40, "这一讲最值钱：把 1 万行、10 G 的文本压成一两个数",
         size=20, color=P["sub"])
    hairline(s, 3.30, 1.05, 10.9)
    trio = [("4", "节", "fd → 三件套 → 引号与效率 → 收口"),
            ("28", "页", "1 万行日志 / 22 万行对比"),
            ("75", "分钟", "正文 50 + 动手 25")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.58, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.14, 10.9, 0.76,
          "判断你会不会 Linux，最省事的办法是看你会不会写一条管道。", size=14)
    text(s, 1.05, 6.22, 10.9, 0.24,
         "输出为本机真跑（Ubuntu 22.04.5 / bash 5.1.16），实验在 /tmp/lx04，日志 1 万行",
         size=10.0, color=P["line"])
    text(s, 1.05, 6.50, 9.4, 0.24,
         "Windows 只作页脚类比，不作讲解主线。", size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.50, 1.2, 0.24, f"03 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ================================================================= 02 路线
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：先讲数据怎么流，再讲怎么处理", 
              "§1 是三根管子，§2 是三把工具，§3 是别写错，§4 收口")
    secs = [("§1", "重定向与管道", "p4–p9", "fd 0/1/2、> >> 2>&1、|、变量不回流", "green"),
            ("§2", "文本三件套", "p10–p18", "grep 选行、sed 改行、awk 算数", "blue"),
            ("§3", "引号与效率", "p19–p23", "xargs 空格坑、三态引号、流式读", "orange"),
            ("§4", "收口", "p24–p27", "命令总表、五个坑、四个任务", "teal")]
    x = M
    for num, name, pgno, desc, tone in secs:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.86, 1.22,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.10, 1.0, 0.24, num, size=10.5, color=_c(tone), bold=True)
        text(s, x + 1.90, y + 0.10, 0.80, 0.22, pgno, size=9.2, color=P["faint"],
             align=PP_ALIGN.RIGHT)
        text(s, x + 0.16, y + 0.40, 2.55, 0.30, name, size=12.0, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.74, 2.56, 0.46, desc, size=8.6, color=P["sub"])
        x += 3.06
    label(s, M, y + 1.42, "读法", "orange")
    for i, t in enumerate([
            "§1 必须先在脑子里跑通：命令不知道自己在跟谁说话，是 fd 表决定的。",
            "§2 三件套分工背下来：grep 决定“留哪行”，sed 决定“这行长什么样”，awk 决定“怎么算”。",
            "§3 的两件事最容易被忽略，但它们是脚本崩掉的真凶：不加引号、文件名带空格。"]):
        text(s, M, y + 1.72 + i * 0.34, CW, 0.28, "·  " + t, size=10.8, color=P["sub"])
    quote(s, M, y + 2.96, CW, 0.66,
          "本讲所有数字都来自同一份 1 万行日志：10000 行、12 个 IP、8 个 URL、799 个 5xx。", size=12.4)
    foot(s, prs, "四节 = 数据怎么流、怎么改、怎么不写错、怎么串成一句话")


# ================================================================= 03 地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "第 03 讲是“日常最值钱”的一讲：前面学会看，这里学会算")
    rows = [["", "讲次", "状态"],
            ["01", "认识 Linux：内核、文件树与命令执行", "完成 26 页"],
            ["02", "文件、inode 与权限", "完成 29 页"],
            ["03", "文本处理与管道", "← 本讲 28 页"],
            ["04", "Shell 脚本", "能自动化"],
            ["05", "进程与信号", "26 页"],
            ["06", "服务、定时与环境", "24 页"],
            ["07", "两个急救入口", "24 页"],
            ["08", "内核视角", "28 页"],
            ["09", "编译链接与动态库", "24 页"],
            ["10", "排障与面试收口", "26 页"]]
    table(s, M, y + 0.02, 7.4, [0.9, 4.7, 1.8], rows, size=9.4, row_h=0.34,
          mono_cols=(0,), bold_first=False)
    rx = 8.35
    label(s, rx, y + 0.02, "为什么它排第三", "orange")
    for i, t in enumerate([
            "01、02 讲的是“看”与“改”，还没算过任何东西",
            "这一讲的工具是后面所有讲的基础：04 写脚本、07 查日志、10 排障全靠它",
            "面试里“10 G 日志怎么查”考的就是这一讲，答案是流式 + 三件套"]):
        text(s, rx, y + 0.32 + i * 0.62, 4.35, 0.56, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.02, CW, 0.56,
          "往前接：02 讲的权限决定你能不能读这个日志；往后接：04 讲把这些命令写进脚本。", size=11.6)
    foot(s, prs, "第 3 讲：从“会看文件”跨到“会算数据”")


# ================================================================= 04 fd
def p04(prs):
    s, y = pg(prs, "§1 重定向", "重定向改的是 fd 表，不是命令",
              "同一条命令，输出去哪完全由 0/1/2 三格指向谁决定")
    out_block(s, M, y + 0.02, 7.5, 1.98, [
        "$ bash -c 'echo 这一行去了文件; ls -l /proc/self/fd' > b.txt",
        "这一行去了文件",
        "lr-x 1 user user 64 Dec 15 00:53 0 -> /dev/null",
        "l-wx 1 user user 64 Dec 15 00:53 1 -> /tmp/lx04/b.txt",
        "l-wx 1 user user 64 Dec 15 00:53 2 -> /tmp/lx04/o1b.txt",
        "                    ↑ 2 号还指着外层日志，没跟着 1 走",
    ], size=7.6, label="实测：重定向那一刻，1 号 fd 换了个目标")
    rx = 8.45
    label(s, rx, y + 0.02, "三个 fd 是三根独立的管子", "green")
    for i, (n, t) in enumerate([("0", "标准输入：默认键盘，读 < 或 |"),
                                ("1", "标准输出：默认终端，写 > 或 |"),
                                ("2", "标准错误：默认也是终端，但和 1 不共用")]):
        text(s, rx, y + 0.30 + i * 0.52, 4.2, 0.24, f"fd {n}", size=10.2, color=_c("teal"),
             bold=True, font=MONO)
        text(s, rx + 0.66, y + 0.30 + i * 0.52, 3.55, 0.24, t, size=9.0, color=P["sub"])
    quote(s, M, y + 2.14, CW, 0.72,
          "内核里每个进程有一张 fd 表，“重定向”就是在 fork 之后、exec 之前，把某一格改成另一个打开的文件。"
          "所以命令自己根本不知道输出去了文件。", size=10.4)
    rows = [["你写的", "内核做的事", "结果"],
            ["cmd > f", "open f，把 fd1 指过去", "正常输出进文件，错误仍在屏幕"],
            ["cmd 2> f", "把 fd2 指过去", "只有错误进文件"],
            ["cmd < f", "把 fd0 指过去", "命令从文件读，像人键入"],
            ["cmd | cmd2", "pipe() 造两个口，fd1 与 cmd2 的 fd0 各指一头", "左边不写 flushes 也会被读方拿到"]]
    table(s, M, y + 3.02, CW, [2.2, 5.4, 4.48], rows, size=9.6, row_h=0.36)
    foot(s, prs, "重定向只改 fd 表；1 和 2 是两条路，不写 2>&1 就永远分开")


# ================================================================= 05 > 与 >>
def p05(prs):
    s, y = pg(prs, "§1 重定向", "> 是截断后写，>> 是接着写",
              "两者都不管 inode：只有 : > 截断能保留同一个文件，这一点在日志场景很关键")
    out_block(s, M, y + 0.02, 7.3, 2.50, [
        "$ echo aa > f.txt; echo bb >> f.txt; wc -c f.txt; cat f.txt",
        "6 f.txt",
        "aa",
        "bb",
        "$ echo cc > f.txt; wc -c f.txt; cat f.txt",
        "3 f.txt",
        "cc",
        "$ ls -i f.txt; : > f.txt; wc -c f.txt; ls -i f.txt",
        "524872 f.txt",
        "0 f.txt",
        "524872 f.txt",
    ], size=7.4, label="实测：同一个文件，三种写法三种结果")
    rx = 8.25
    label(s, rx, y + 0.02, "三个要点", "green")
    for i, (t, d) in enumerate([
            ("> 先截断再写", "不是“追加替换”，原来 6 字节直接没了；重跑一次就清空一次"),
            (">> 从头就在末尾写", "同一次重定向里，日志一直长；但两行 >> 是两次 open，靠 O_APPEND 保证不打架"),
            (": > f 清空但保留文件", "inode 不变（实测 524872），正写在里面的进程还能继续用")]):
        text(s, rx, y + 0.30 + i * 0.86, 4.45, 0.24, t, size=9.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.86, 4.45, 0.46, d, size=8.6, color=P["sub"])
    quote(s, M, y + 2.66, 7.3, 0.86,
          "为什么日志要 : > app.log 而不是 rm app.log？rm 之后 inode 换了，进程还写进旧 inode，"
          "空间不释放（02 讲 p9 的 (deleted)）。", size=10.0)
    analogy(s, y + 3.72, "Windows 的 cmd 里 > 也是覆盖、>> 也是追加，语义一样；差别在 Windows 上没有 fd 编号这一层。")
    foot(s, prs, "> 截断、>> 追加、: > 清空；三者都保留 inode，rm 才会换 inode")


# ================================================================= 06 2>&1
def p06(prs):
    s, y = pg(prs, "§1 重定向", "2>&1 的顺序：写反了就是白写",
              "这是面试出现最多的一条，也是手写脚本最容易错的一条")
    out_block(s, M, y + 0.02, 7.4, 1.72, [
        "$ ls /nope > out1.txt 2>&1; wc -c out1.txt; cat out1.txt",
        "53 out1.txt",
        "ls: cannot access '/nope': No such file or directory",
        "$ ls /nope 2>&1 > out2.txt; wc -c out2.txt",
        "ls: cannot access '/nope': No such file or directory",
        "0 out2.txt",
    ], size=7.6, label="实测：同一条命令，两个顺序，文件一个 53 字节一个 0 字节")
    rx = 8.35
    label(s, rx, y + 0.02, "为什么", "orange")
    text(s, rx, y + 0.30, 4.35, 1.20,
         "重定向是从左往右执行的。2>&1 的意思是“把 2 指向 1 现在指的地方”，"
         "不是“让 2 永远等于 1”。所以要看执行到这一步时 1 已经指哪儿了。",
         size=9.4, color=P["sub"])
    rows = [["顺序", "执行后 1 号", "执行后 2 号", "结果"],
            ["> f 2>&1", "文件", "文件（跟着 1）", "全进文件 53 B"],
            ["2>&1 > f", "文件", "终端（1 当时还是终端）", "错误在屏幕，文件 0 B"],
            ["&> f", "文件", "文件", "等价于第一种"],
            ["2> /dev/null", "终端", "空设备", "只把错误丢掉"]]
    table(s, M, y + 2.10, CW, [2.4, 2.6, 3.6, 3.48], rows, size=9.4, row_h=0.34,
          mono_cols=(0,))
    quote(s, M, y + 3.84, CW, 0.52,
          "口诀：想让两条都进文件，> f 一定写在 2>&1 前面；想只丢错误，2>/dev/null 就够。", size=11.2)
    foot(s, prs, "从左往右执行；2>&1 复制的是“1 当前的目标”，写反就只有一半生效")


# ================================================================= 07 &> tee heredoc
def p07(prs):
    s, y = pg(prs, "§1 重定向", "&>、tee、heredoc：三个每天都要用的东西",
              "&> 一次收两条；tee 既进管道又落盘；heredoc 把多行文本塞进标准输入")
    out_block(s, M, y + 0.02, 7.2, 2.30, [
        "$ echo hello | tee t1.txt; cat t1.txt",
        "hello",
        "hello",
        "$ ls /nope 2>&1 | tee t2.txt >/dev/null; wc -l t2.txt",
        "1 t2.txt",
        "$ cat <<EOF",
        "第一行",
        "第二行 \\$HOME 会展开",
        "EOF",
        "第一行",
        "第二行 $HOME 会展开",
    ], size=7.4, label="实测：tee 与 heredoc")
    rx = 8.15
    label(s, rx, y + 0.02, "三句话记住", "green")
    for i, (t, d) in enumerate([
            ("&> f 等于 > f 2>&1", "bash 专有写法，sh 里没有，脚本首行写 bash 才敢用"),
            ("cmd 2>&1 | tee run.log", "排障标配：屏幕上能看、文件里也有，事后还能翻"),
            ("<<'EOF' 不展开变量", "加了引号就是原样文本，写脚本模板时用它")]):
        text(s, rx, y + 0.30 + i * 0.86, 4.55, 0.24, t, size=9.6, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.86, 4.55, 0.46, d, size=8.6, color=P["sub"])
    quote(s, M, y + 2.46, CW, 0.60,
          "tee 的位置很关键：写在管道中间是分叉，写在最后才落盘；tee > /dev/null 等于“只留文件不留屏”。",
          size=10.6)
    foot(s, prs, "&> 收两条、tee 分叉、heredoc 送多行；三个都是“把 fd 接对”的具体做法")


# ================================================================= 08 管道子 shell
def p08(prs):
    s, y = pg(prs, "§1 管道", "管道两侧各是一个子 shell：BASHPID 变了，$$ 没变",
              "这条实测解释了后面所有“变量怎么没了”的怪事")
    out_block(s, M, y + 0.02, 7.4, 1.86, [
        "$ echo \"shell BASHPID=$BASHPID\"",
        "shell BASHPID=737",
        "$ echo x | { echo \"pipe  BASHPID=$BASHPID\"; }",
        "pipe  BASHPID=760",
        "$ echo x | { echo \"pipe  \\$\\$=$$\"; }",
        "pipe  $$=737",
    ], size=7.4, label="实测：同一个脚本里，两个 pid 变量给出两个答案")
    rx = 8.35
    label(s, rx, y + 0.02, "为什么会这样", "orange")
    for i, t in enumerate([
            "| 让两边各 fork 一个子进程，中间是内核的环形缓冲区",
            "BASHPID 每次都读真实 pid，所以 737 变 760 —— 右边确实在新进程里",
            "$$ 是 bash 启动时记下的那个 pid，子 shell 里不更新，所以两个都是 737",
            "所以判断子 shell 只能用 $BASHPID"]):
        text(s, rx, y + 0.30 + i * 0.50, 4.55, 0.46, "·  " + t, size=8.6, color=P["sub"])
    quote(s, M, y + 2.02, CW, 0.66,
          "缓冲区满，写方阻塞；缓冲区空，读方阻塞。这就是“流式”：两边速度不同也能接上，不需要谁等谁跑完。",
          size=10.6)
    rows = [["", "左边（生产）", "右边（消费）"],
            ["谁在跑", "子 shell 里的 cmd1", "子 shell 里的 cmd2"],
            ["fd 接法", "fd1 指向管道写端", "fd0 指向管道读端"],
            ["退出码", "$? 只反映最后一个命令", "前面的错了也看不见（要 set -o pipefail）"]]
    table(s, M, y + 2.86, CW, [2.0, 5.0, 5.08], rows, size=9.4, row_h=0.36)
    foot(s, prs, "管道 = 两个子 shell + 一个内核缓冲区；$$ 不更新，BASHPID 才准")


# ================================================================= 09 变量不回流
def p09(prs):
    s, y = pg(prs, "§1 管道", "变量不回流：管道里赋的值出了管道就没了",
              "这是写脚本第一个坑，也是面试里“while read 为什么会丢变量”的标准答案")
    out_block(s, M, y + 0.02, 7.4, 1.86, [
        "$ v=1; echo x | while read l; do v=$l; done; echo \"v=$v\"",
        "v=1                              ← 没变成 x",
        "$ shopt -s lastpipe; echo y | while read l; do w=$l; done; echo \"w=$w\"",
        "w=y                              ← 打开了就好",
        "$ while read l; do z=$l; done < <(echo zz); echo \"z=$z\"",
        "z=zz                             ← 进程替换，最通用",
    ], size=7.4, label="实测：同一个赋值，三种写法三个结果")
    rx = 8.35
    label(s, rx, y + 0.02, "四种解法，按推荐顺序", "green")
    for i, (t, d) in enumerate([
            ("① < <(cmd) 进程替换", "最通用、最可读，bash 3 以上都有"),
            ("② shopt -s lastpipe", "让管道最后一节在当前 shell 跑；要求关掉 job control"),
            ("③ 先写文件再读", "最土但最稳，跨 shell 版本都行"),
            ("④ 干脆用 awk 算", "多数场景根本不需要变量，直接在 awk 里累加")]):
        text(s, rx, y + 0.30 + i * 0.50, 4.55, 0.22, t, size=9.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.50, 4.55, 0.30, d, size=8.2, color=P["sub"])
    quote(s, M, y + 2.02, CW, 0.66,
          "记忆法：管道 = 新进程 = 新变量空间。想让数据回来，就把它从子进程里“读回来”而不是“赋值出来”。",
          size=10.6)
    analogy(s, y + 2.86, "Windows 的管道（cmd / PowerShell）也是新进程，语义一样；PowerShell 用 $x = ... 接返回值才显得不一样。")
    foot(s, prs, "管道两侧是新进程，赋值只留在那边；要回传就换进程替换或写文件")


# ================================================================= 10 grep 四维
def p10(prs):
    s, y = pg(prs, "§2 grep", "grep 只有四件事：选行、反选、数数、看上下文",
              "先把这四件事分清，二十个开关就都有了位置")
    out_block(s, M, y + 0.02, 7.6, 2.30, [
        "$ grep -c ' 500 ' access.log",
        "503",
        "$ grep -v ' 200 ' access.log | wc -l",
        "993",
        "$ grep -o '/api/v1/[a-z]*' access.log | sort -u | head -3",
        "/api/v1/cart",
        "/api/v1/login",
        "/api/v1/orders",
        "$ grep -m1 -A2 ' 502 ' access.log",
        "2026-12-14 03:29:23 203.0.113.140 GET /metrics 502 0.306",
        "2026-12-14 04:18:55 198.51.100.23 GET /api/v1/cart 200 0.364",
    ], size=7.2, label="实测：四类用法各一句")
    rx = 8.55
    label(s, rx, y + 0.02, "四组开关", "green")
    for i, (t, d) in enumerate([
            ("选行", "-i 忽略大小写、-w 整词、-m N 够了就停"),
            ("反选", "-v 留下不匹配的行（数“非 200”用它）"),
            ("数数", "-c 计数、-l 只给文件名、-L 给没有匹配的文件"),
            ("上下文", "-A2 后两行、-B1 前一行、-C3 前后三行"),
            ("去哪找", "-r 递归、--include='*.log' 只搜这类文件")]):
        text(s, rx, y + 0.30 + i * 0.44, 4.15, 0.22, t, size=9.0, color=P["ink"], bold=True)
        text(s, rx + 0.62, y + 0.30 + i * 0.44, 3.55, 0.26, d, size=8.2, color=P["sub"])
    out_block(s, M, y + 2.44, 7.6, 0.94, [
        "$ grep -oE '([0-9]{1,3}\\.){3}[0-9]{1,3}' access.log | sort -u | wc -l",
        "12                            ← 和 awk 取第 3 列得到的 12 个 IP 完全一致",
    ], size=7.4, label="实测：用正则把 IP 抠出来，口径与 p12 对得上", accent=P["blue"])
    quote(s, M, y + 3.54, CW, 0.66,
          "grep 是子串匹配，不是字段匹配：grep -c '0.50' 也能命中 31 行（那是耗时列）。"
          "所以用空格把状态码夹起来写 ' 500 '，或者干脆交给 awk 按列判。", size=10.4)
    foot(s, prs, "grep 只负责“留哪行”；要按列判、要算数，交给 awk")


# ================================================================= 11 BRE ERE
def p11(prs):
    s, y = pg(prs, "§2 grep", "BRE 与 ERE：同一串正则，加不加 -E 结果不同",
              "|、+、() 在 grep 里默认不是元字符，这是“正则明明写对了却匹配不到”的第一原因")
    out_block(s, M, y + 0.02, 7.3, 1.72, [
        "$ grep -c '500|502' access.log",
        "0",
        "$ grep -E -c '500|502' access.log",
        "719",
        "$ grep -c '50[0-3]\\+' access.log",
        "801",
        "$ grep -E -c '50[0-3]+' access.log",
        "801",
    ], size=7.4, label="实测：BRE 下 | 就是个普通竖线，E 下才是“或”")
    rx = 8.25
    label(s, rx, y + 0.02, "差异表（只需记这一张）", "green")
    rows = [["想表达", "BRE（grep）", "ERE（grep -E）"],
            ["或", "\\|", "|"],
            ["一个或多个", "\\+", "+"],
            ["零个或一个", "\\?", "?"],
            ["重复 n 次", "\\{n,m\\}", "{n,m}"],
            ["分组", "\\( \\)", "( )"],
            ["字符类 [0-3]", "一样", "一样"]]
    table(s, rx, y + 0.26, 4.45, [1.55, 1.45, 1.45], rows, size=8.4, row_h=0.26,
          mono_cols=(1, 2))
    quote(s, M, y + 2.10, CW, 0.60,
          "记法：BRE 是“想当元字符就得加反斜杠”，ERE 是“本来就是元字符”。日常一律 grep -E，别纠结。",
          size=10.6)
    text(s, M, y + 2.82, CW, 0.50,
         "顺带一个反例：801 而不是 799，是因为 '50[0-3]' 也会命中耗时列里的 0.502 这类值 —— 正则写得越短，越容易误伤。",
         size=9.6, color=P["faint"])
    foot(s, prs, "BRE 里 | + ( ) 要转义才是元字符；一律用 grep -E 省心")


# ================================================================= 12 TOP IP
def p12(prs):
    s, y = pg(prs, "§2 实战", "TOP IP：四段管道，缺一段就错",
              "awk 取列 → sort 排序 → uniq -c 计数 → sort -rn 排序，这是最标准的组合")
    out_block(s, M, y + 0.02, 7.3, 1.60, [
        "$ awk '{print $3}' access.log | sort | uniq -c | sort -rn | head -5",
        "874 203.0.113.140",
        "857 198.51.100.77",
        "844 203.0.113.55",
        "839 203.0.113.33",
        "839 192.0.2.201",
    ], size=7.4, label="实测：1 万行日志里，访问最多的 5 个 IP")
    rx = 8.25
    label(s, rx, y + 0.02, "每段在干什么", "green")
    for i, (t, d) in enumerate([
            ("awk '{print $3}'", "把每行第 3 列（IP）取出来，一行一个"),
            ("sort", "排好序，让相同的 IP 挨在一起"),
            ("uniq -c", "只合并相邻的相同行，并数出次数"),
            ("sort -rn", "按次数数值倒序（-n 必须有，否则 10 排在 9 前面）"),
            ("head -5", "只看前 5 个")]):
        text(s, rx, y + 0.30 + i * 0.42, 4.45, 0.22, t, size=8.8, color=P["ink"], bold=True,
             font=MONO)
        text(s, rx, y + 0.52 + i * 0.42, 4.45, 0.24, d, size=8.2, color=P["sub"])
    quote(s, M, y + 1.78, CW, 0.66,
          "顺序不能换：sort | uniq -c 是“相邻去重计数”，uniq 不排序就是白做（下一页实测）；"
          "最后的 sort -rn 和第一个 sort 是两回事，别合并。", size=10.4)
    rows = [["同一份日志的其它三问", "命令"],
            ["每小时请求数", "awk '{print $2}' access.log | cut -d: -f1 | sort | uniq -c"],
            ["5xx 涉及哪些 URL", "awk '$6>=500{print $5}' access.log | sort -u"],
            ["最慢的 3 个请求", "sort -t' ' -k7 -n -r access.log | head -3"]]
    table(s, M, y + 2.62, CW, [3.4, 8.68], rows, size=9.2, row_h=0.34, mono_cols=(1,))
    foot(s, prs, "取列 → 排序 → 计数 → 排序，四段管道的顺序就是答案的一半")


# ================================================================= 13 sort uniq
def p13(prs):
    s, y = pg(prs, "§2 sort", "uniq 只认相邻：不 sort 就是白做",
              "这条坑每年都能坑到人，而且症状很隐蔽：结果不报错，只是数错了")
    out_block(s, M, y + 0.02, 7.0, 1.86, [
        "$ printf 'b\\na\\nb\\n' | uniq -c",
        "1 b",
        "1 a",
        "1 b          ← 两个 b 没合并",
        "$ printf 'b\\na\\nb\\n' | sort | uniq -c",
        "1 a",
        "2 b          ← 排完序才合并",
    ], size=7.4, label="实测：同样三行，加不加 sort 两个结果")
    rx = 7.95
    label(s, rx, y + 0.02, "sort 的六个开关", "green")
    for i, (t, d) in enumerate([
            ("-t' ' 指定分隔符", "不写就按整行比，-k 也没意义"),
            ("-k7 按第 7 列排", "-k7,7 只认这一列，-k7 会带上后面所有列"),
            ("-n 按数值", "不加就是字典序：10 < 9"),
            ("-r 倒序、-u 去重", "-u 等价于 sort | uniq"),
            ("-h 人类可读大小", "1K < 1M < 1G，处理 du -h 的输出")]):
        text(s, rx, y + 0.30 + i * 0.40, 4.75, 0.22, t, size=8.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.50 + i * 0.40, 4.75, 0.22, d, size=8.2, color=P["sub"])
    quote(s, M, y + 2.02, 7.0, 0.82,
          "真实用法：sort -t' ' -k7 -n -r access.log | head -3 拿到最慢的请求 3.188s / 3.170s / 3.161s。",
          size=9.8)
    rows = [["命令", "容易错在哪"],
            ["uniq 不 sort", "只合并相邻，重复但不相邻就各算一份"],
            ["sort -n 漏了", "字典序把 100 排在 99 前面"],
            ["-k 没写死列", "-k7 会把 7 列之后的内容也参与比较"]]
    table(s, rx, y + 2.42, 4.75, [1.75, 3.0], rows, size=8.4, row_h=0.34, mono_cols=(0,))
    out_block(s, M, y + 3.00, 7.0, 0.94, [
        "$ sort -t' ' -k7 -n -r access.log | head -3",
        "2026-12-14 05:43:25 203.0.113.140 GET /api/v1/login 200 3.188",
        "2026-12-14 19:35:07 198.51.100.9 GET /health 200 3.170",
    ], size=7.0, label="实测：最慢的三个请求（第 7 列是耗时）", accent=P["blue"])
    foot(s, prs, "uniq 只合并相邻；要计数先 sort，要数值先 -n")


# ================================================================= 14 sed 的 s
def p14(prs):
    s, y = pg(prs, "§2 sed", "sed 的 s：不加 g 只换第一个",
              "替换、分组、反向引用，这三件事占 sed 日常用法的九成")
    out_block(s, M, y + 0.02, 7.4, 2.02, [
        "$ echo '200 200 200' | sed 's/200/OK/'",
        "OK 200 200",
        "$ echo '200 200 200' | sed 's/200/OK/g'",
        "OK OK OK",
        "$ echo 'a=1 b=2' | sed -E 's/([a-z])=([0-9])/\\2=\\1/g'",
        "1=a 2=b",
        "$ sed -E 's#/api/v1/([a-z]+)#/v1/\\1#' access.log | head -1",
        "2026-12-14 02:25:13 203.0.113.55 GET /v1/orders 200 0.237",
    ], size=7.4, label="实测：四个最常用的替换")
    rx = 8.35
    label(s, rx, y + 0.02, "四条规则", "green")
    for i, (t, d) in enumerate([
            ("s/旧/新/ 只换每行第一个", "99% 的“替换没生效”都是忘了 g"),
            ("分组 () 与反向引用 \\1", "-E 下直接写 ()，BRE 下要 \\( \\)"),
            ("分隔符可以换", "路径里有 / 时用 s#a/b#c#，省一堆转义"),
            ("单引号里 \\1 不会被 shell 吃", "写成 \"\\1\" 反而可能出错，sed 脚本一律单引号")]):
        text(s, rx, y + 0.30 + i * 0.56, 4.45, 0.22, t, size=9.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.56, 4.45, 0.28, d, size=8.2, color=P["sub"])
    quote(s, M, y + 2.18, CW, 0.66,
          "看到“替换了但只替换了一处”，先数 g；看到“路径里的斜杠太多”，先换分隔符。这两句能省掉一半调试时间。",
          size=10.6)
    foot(s, prs, "s/// 默认只换第一个；要全部加 g，要分组用 () 与 \\1")


# ================================================================= 15 sed 地址与原地改
def p15(prs):
    s, y = pg(prs, "§2 sed", "按行选、按行删、原地改：sed 的另一半",
              "地址决定“改哪些行”，-i 决定“改原文件”，这两件事必须同时会")
    out_block(s, M, y + 0.02, 7.5, 2.30, [
        "$ sed -n '2,3p' access.log",
        "2026-12-14 14:21:18 192.0.2.201 GET /api/v1/pay 200 0.279",
        "2026-12-14 02:21:00 203.0.113.91 GET /api/v1/user 200 0.050",
        "$ sed -n '/ 503 /p' access.log | head -2",
        "2026-12-14 21:57:58 192.0.2.88 GET /api/v1/orders 503 0.277",
        "2026-12-14 13:20:09 203.0.113.7 GET /metrics 503 0.219",
        "$ sed '/health/d' access.log | wc -l",
        "8730                              ← 删掉 1270 行 health 探针",
        "$ cp access.log s.log; sed -i.bak 's#/api/v1/orders#/orders#' s.log; ls s.log*",
        "s.log  s.log.bak                  ← 原文件改了，备份还在",
    ], size=7.0, label="实测：选行、按内容删、原地改")
    rx = 8.55
    label(s, rx, y + 0.02, "地址怎么写", "orange")
    for i, (t, d) in enumerate([
            ("5p 第 5 行", "2,3p 第 2 到 3 行；$p 最后一行"),
            ("/正则/p", "引号里写什么就匹配什么"),
            ("5,10d 删范围", "d 删整行，不是删字符（那还是 s）"),
            ("-n 关掉默认输出", "不写 -n 会把所有行都打印一遍，p 就白写了")]):
        text(s, rx, y + 0.30 + i * 0.42, 4.15, 0.22, t, size=8.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.42, 4.15, 0.26, d, size=8.2, color=P["sub"])
    out_block(s, M, y + 2.48, 7.5, 0.94, [
        "$ sed -e 's/ 200 / OK /g' -e 's/ 50[0-9] / ERR /g' access.log | head -2",
        "2026-12-14 02:25:13 203.0.113.55 GET /api/v1/orders OK 0.237",
        "2026-12-14 14:21:18 192.0.2.201 GET /api/v1/pay OK 0.279",
    ], size=7.0, label="实测：-e 串多条，按顺序执行", accent=P["teal"])
    quote(s, M, y + 3.66, CW, 0.52,
          "-i 一定要带 .bak：sed 改错不会报错，只会把文件改坏。先 -i.bak 再验证，是最便宜的保险。",
          size=10.6)
    foot(s, prs, "地址选行、d 删行、-i.bak 改原文件；-n 与 p 是一对")


# ================================================================= 16 awk 模型
def p16(prs):
    s, y = pg(prs, "§2 awk", "awk 的模型：一行一条记录，空格切字段",
              "awk 不是“更复杂的 grep”，它是一门小语言：模式 + 动作 + END")
    out_block(s, M, y + 0.02, 7.6, 1.72, [
        "$ awk '{print NR, NF, $1, $NF}' access.log | head -3",
        "1 7 2026-12-14 0.237",
        "2 7 2026-12-14 0.279",
        "3 7 2026-12-14 0.050",
        "$ awk -F' ' '{print $5}' access.log | head -3",
        "/api/v1/orders",
        "/api/v1/pay",
        "/api/v1/user",
    ], size=7.4, label="实测：NR 是行号、NF 是本行字段数、$NF 是最后一列")
    rx = 8.55
    label(s, rx, y + 0.02, "五个内置量", "green")
    for i, (t, d) in enumerate([
            ("$0", "整行原文"),
            ("$1 … $NF", "第 1 列到最后一列"),
            ("NR", "当前行号（END 里是总行数）"),
            ("NF", "本行字段数，$NF 就是最后一列"),
            ("FS / OFS", "-F 就是设 FS；OFS 是输出分隔符")]):
        text(s, rx, y + 0.26 + i * 0.34, 1.05, 0.22, t, size=8.6, color=_c("teal"), bold=True,
             font=MONO)
        text(s, rx + 1.05, y + 0.26 + i * 0.34, 3.4, 0.24, d, size=8.2, color=P["sub"])
    quote(s, M, y + 1.90, CW, 0.66,
          "和 cut 的关键差别：awk 默认按“一段连续空白”切，一行里有几个空格都算一个分隔符；"
          "cut 严格按一个分隔符切，所以多空格会切出空字段（p18 实测）。", size=10.2)
    rows = [["写法", "含义"],
            ["awk '{print $3}'", "只写动作：每行都执行"],
            ["awk '$6>=500'", "只写模式：为真才默认打印整行"],
            ["awk '$6>=500{n++} END{print n}'", "模式 + 变量 + END：最常见"],
            ["awk -v t=1.2 '$7>t'", "-v 从 shell 传变量进去（引号里 $7 不会被 shell 吃）"]]
    table(s, M, y + 2.74, CW, [4.0, 8.08], rows, size=9.2, row_h=0.34, mono_cols=(0,))
    foot(s, prs, "一行一条记录、空白切字段；模式筛行、动作算数、END 收尾")


# ================================================================= 17 awk 聚合
def p17(prs):
    s, y = pg(prs, "§2 awk", "awk 的三个标准动作：计数、占比、平均",
              "面试让“算一下错误率”，正确姿势是一趟扫完，不是 grep 三次")
    out_block(s, M, y + 0.02, 7.6, 2.30, [
        "$ awk '$6>=500{n++} END{printf \"5xx=%d  占比=%.2f%%\\n\", n, n/NR*100}' access.log",
        "5xx=799  占比=7.99%",
        "$ awk '{c[$5]++} END{for(k in c) print c[k], k}' access.log | sort -rn | head -3",
        "1327 /api/v1/login",
        "1272 /api/v1/orders",
        "1270 /health",
        "$ awk '{sum+=$7} END{printf \"avg=%.4f s\\n\", sum/NR}' access.log",
        "avg=0.2396 s",
        "$ awk -v t=1.2 '$7>t{n++} END{print \"慢请求(>1.2s)=\" n}' access.log",
        "慢请求(>1.2s)=188",
    ], size=7.0, label="实测：四个问题，四条 awk 命令")
    rx = 8.55
    label(s, rx, y + 0.02, "三件套", "green")
    for i, (t, d) in enumerate([
            ("计数 n++", "满足模式就加一，END 里才输出"),
            ("数组 c[$5]++", "数组就是“计数表”，键是列值"),
            ("总和 sum+=$7", "累加；END 里除以 NR 就是平均"),
            ("printf 控格式", "%d 整数、%.2f 两位、%% 输出百分号")]):
        text(s, rx, y + 0.30 + i * 0.56, 4.15, 0.22, t, size=9.0, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.56, 4.15, 0.30, d, size=8.2, color=P["sub"])
    out_block(s, M, y + 2.44, 7.6, 0.98, [
        "$ awk '$6>=500{print $2}' access.log | cut -d: -f1 | sort | uniq -c | head -3",
        "45 00",
        "33 01",
    ], size=7.2, label="实测：5xx 按小时分布（再往前走一步就是分组报表）", accent=P["blue"])
    quote(s, M, y + 3.56, CW, 0.60,
          "为什么不用 grep -c 算错误率？那要跑两次 grep 再相除，还得处理除零；awk 一趟扫完，"
          "顺便能按小时、按 URL 分组。", size=10.2)
    foot(s, prs, "一趟扫描同时算总数、分组、平均；这就是 awk 比 grep 值钱的地方")


# ================================================================= 18 cut tr
def p18(prs):
    s, y = pg(prs, "§2 文本", "cut 和 tr：两个“看起来简单、一定会踩”的命令",
              "cut 严格按分隔符切，tr 只做字符级替换；用错就是空结果和不报错的错")
    out_block(s, M, y + 0.02, 7.2, 2.02, [
        "$ printf 'a%3sb\\n' '' | cat -A",
        "a   b$                       ← 中间是三个空格",
        "$ printf 'a%3sb\\n' '' | cut -d' ' -f2 | cat -A",
        "$                            ← cut 取到的是空字符串",
        "$ printf 'a%3sb\\n' '' | tr -s ' ' | cut -d' ' -f2",
        "b                            ← 压缩之后才是 b",
        "$ printf 'a\\r\\nb\\r\\n' | tr -d '\\r' | cat -A",
        "a$",
        "b$",
    ], size=7.4, label="实测：多空格与 CRLF 两个经典坑")
    rx = 8.15
    label(s, rx, y + 0.02, "两个坑的真相", "orange")
    for i, t in enumerate([
            "cut -d' ' 把每个空格都当一个分隔符，连续三个空格 = 两个空字段，所以 -f2 是空的",
            "修法一：tr -s ' ' 先把连续空格压成一个；修法二：直接用 awk '{print $2}'",
            "CRLF：Windows 文件行尾多一个 \\r，cat -A 显示成 ^M$，脚本报 bad interpreter 就是它",
            "tr -d '\\r' 一行修好；tr 是字符级替换，不能做 s/abc/xyz/（那是 sed）"]):
        text(s, rx, y + 0.30 + i * 0.52, 4.55, 0.48, "·  " + t, size=8.6, color=P["sub"])
    out_block(s, M, y + 2.10, 7.2, 1.06, [
        "$ echo 'Hello Linux' | tr 'a-z' 'A-Z'",
        "HELLO LINUX",
        "$ echo 'a1b2c3' | tr -d '0-9'",
        "abc",
    ], size=7.4, label="实测：tr 的两个常见用法", accent=P["teal"])
    quote(s, M, y + 3.28, CW, 0.56,
          "判断该用谁：按“字段”取用 cut 或 awk，按“字符”改用 tr，按“模式”改用 sed。三者不互相替代。",
          size=10.4)
    analogy(s, y + 3.98, "Windows 的记事本另存为“UTF-8”时也可能带 \\r，用 VS Code 右下角改 LF 是同一件事。")
    foot(s, prs, "cut 一个分隔符算一个空字段；tr 只管字符，两件事别混")


# ================================================================= 19 xargs
def p19(prs):
    s, y = pg(prs, "§3 效率", "xargs 与空格：文件名带空格，一半脚本会崩",
              "这条坑不报语法错误，只会“少删了文件”或“删错文件”，所以更危险")
    out_block(s, M, y + 0.02, 7.5, 1.98, [
        "$ find . -name \"*.txt\" | xargs ls",
        "ls: cannot access './a': No such file or directory",
        "ls: cannot access 'b.txt': No such file or directory",
        "./c.txt",
        "$ find . -name \"*.txt\" -print0 | xargs -0 ls",
        "./a b.txt",
        "./c.txt",
    ], size=7.4, label="实测：a b.txt 被拆成两个参数，只有 c.txt 成功")
    rx = 8.55
    label(s, rx, y + 0.02, "四个参数", "green")
    for i, (t, d) in enumerate([
            ("-0", "按 \\0 切分，配合 find -print0，唯一可靠的搭配"),
            ("-n2", "每次喂两个参数给命令"),
            ("-P4", "并行 4 个；输出会交错，别并发写同一个文件"),
            ("-r", "没有输入就不执行（GNU 默认已带，老系统要写）")]):
        text(s, rx, y + 0.30 + i * 0.52, 4.15, 0.22, t, size=9.0, color=_c("teal"), bold=True,
             font=MONO)
        text(s, rx + 0.62, y + 0.30 + i * 0.52, 3.5, 0.26, d, size=8.2, color=P["sub"])
    quote(s, M, y + 2.14, CW, 0.72,
          "xargs 的默认行为是“按空白切开再拼成参数”，而文件名允许带空格 —— 这两件事天生冲突，"
          "-print0 与 -0 就是为此存在的。", size=10.4)
    rows = [["场景", "安全写法"],
            ["批量删临时文件", "find . -name '*.tmp' -print0 | xargs -0 rm -f"],
            ["批量 grep", "find . -name '*.log' -print0 | xargs -0 grep -l ERROR"],
            ["先看清楚再动手", "把命令换成 echo，跑一遍看参数对不对"]]
    table(s, M, y + 2.98, CW, [3.0, 9.08], rows, size=9.2, row_h=0.34, mono_cols=(1,))
    foot(s, prs, "xargs 按空白切参数；文件名带空格就必须 -print0 配 -0")


# ================================================================= 20 引号三态
def p20(prs):
    s, y = pg(prs, "§3 引号", "引号三态：单引号、双引号、不加引号",
              "这三态决定“谁解释这段文字”，也是脚本崩掉的第一大来源")
    out_block(s, M, y + 0.02, 7.4, 1.86, [
        "$ v=\"a b\"; printf \"%s\\n\" $v | wc -l",
        "2                            ← 不加引号：被拆成两个参数",
        "$ v=\"a b\"; printf \"%s\\n\" \"$v\" | wc -l",
        "1                            ← 加双引号：一个参数",
        "$ v=\"a b\"; for x in $v; do echo \"[$x]\"; done",
        "[a]",
        "[b]",
        "$ echo q*.txt; echo \"q*.txt\"",
        "q1.txt q2.txt",
        "q*.txt",
    ], size=7.2, label="实测：同一个变量，加不加引号两个结果")
    rx = 8.55
    label(s, rx, y + 0.02, "三态各干什么", "green")
    rows = [["写法", "变量", "通配符", "空格分词"],
            ["'...'", "原样", "原样", "原样"],
            ["\"...\"", "展开", "原样", "不分词"],
            ["不加", "展开", "展开", "分词"]]
    table(s, rx, y + 0.26, 4.15, [0.95, 1.05, 1.05, 1.1], rows, size=8.2, row_h=0.30,
          mono_cols=(0,))
    for i, t in enumerate([
            "铁律：变量永远写 \"$v\"，除非你就是要它分词。",
            "路径、文件名、参数，一律双引号；这是 shellcheck 最常提醒的一条。",
            "单引号里什么都不解释，写 sed/awk 脚本用它最安全。"]):
        text(s, rx, y + 1.62 + i * 0.46, 4.15, 0.42, "·  " + t, size=8.4, color=P["sub"])
    quote(s, M, y + 2.20, 7.4, 0.80,
          "为什么会分词？因为在 shell 里，没加引号的变量展开后还会再做一次“分词 + 通配符展开”。"
          "加了双引号，这一步就跳过了。", size=9.8)
    analogy(s, y + 3.20, "Windows 的 PowerShell 默认不分词，所以同一个脚本照搬过来反而“能跑”，"
                          "迁回 bash 就又崩 —— 差别就在这一步。")
    foot(s, prs, "单引号原样、双引号只展开变量、不加引号还分词和 glob")


# ================================================================= 21 命令替换
def p21(prs):
    s, y = pg(prs, "§3 替换", "命令替换：$() 与反引号，用前者",
              "把一条命令的输出当成字符串插到另一条命令里，这是 shell 最常用的组合手段")
    out_block(s, M, y + 0.02, 7.4, 1.86, [
        "$ now=$(date +%H:%M:%S); echo \"现在 $now\"",
        "现在 00:52:48",
        "$ echo \"$(echo \"$(echo 深层嵌套)\")\"",
        "深层嵌套",
        "$ echo \"行数=$(wc -l < access.log)\"",
        "行数=10000",
        "$ echo \"反引号嵌套要转义: `echo \\`echo x\\``\"",
        "反引号嵌套要转义: x",
    ], size=7.2, label="实测：$() 能直接嵌套，反引号要一层层转义")
    rx = 8.55
    label(s, rx, y + 0.02, "四个要点", "green")
    for i, (t, d) in enumerate([
            ("$() 可嵌套", "反引号嵌套要 \\`，可读性差，一律用 $()"),
            ("去掉结尾换行", "所以 $(cat f) 拿到的字符串末尾没有 \\n"),
            ("$(< f) 更快", "bash 内建，不 fork 一个 cat"),
            ("计数用重定向", "wc -l < f 只出数字；wc -l f 会带文件名")]):
        text(s, rx, y + 0.30 + i * 0.56, 4.15, 0.22, t, size=9.0, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.56, 4.15, 0.28, d, size=8.2, color=P["sub"])
    quote(s, M, y + 2.02, CW, 0.66,
          "命令替换是“先算再拼”：里层命令先跑完，结果替换进外层。所以 $( ) 里的命令错了，外层拿到的就是空串。",
          size=10.6)
    foot(s, prs, "$() 优先、能嵌套、会去掉结尾换行；计数用 < 重定向")


# ================================================================= 22 流式
def p22(prs):
    s, y = pg(prs, "§3 流式", "流式读：为什么 -m1 比全量扫快 18 倍",
              "10 G 日志不能“放进内存再看”，三条命令告诉你该怎么读")
    out_block(s, M, y + 0.02, 7.4, 1.86, [
        "$ ls -lh huge.log; wc -l huge.log",
        "-rw-r--r-- 1 user user 13M Dec 15 00:53 huge.log",
        "220000 huge.log",
        "$ time grep -c ' 500 ' huge.log",
        "real 0m0.018s                    ← 全量扫 22 万行",
        "$ time grep -m1 ' 503 ' huge.log",
        "real 0m0.001s                    ← 找到第一条就退",
    ], size=7.2, label="实测：同一份文件，0.018s 与 0.001s")
    rx = 8.55
    label(s, rx, y + 0.02, "三条命令", "green")
    for i, (t, d) in enumerate([
            ("grep -m1 找到就走", "日志里找“第一次出现”用它，别等全扫完"),
            ("less +F 边看边等", "像 tail -f，但能按 Ctrl-C 停下来翻历史"),
            ("tail -f 只跟新增", "配 --line-buffered 才不卡缓冲")]):
        text(s, rx, y + 0.30 + i * 0.52, 4.15, 0.22, t, size=9.0, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.52, 4.15, 0.26, d, size=8.2, color=P["sub"])
    quote(s, M, y + 1.98, CW, 0.72,
          "为什么管道能“立刻返回”：yes 单独跑永远不结束（3 秒后仍在写，被 timeout 杀掉退出码 124），"
          "但 yes | head -3 瞬间结束 —— 读方一退，写方收到 SIGPIPE。", size=10.2)
    rows = [["想做的事", "命令", "为什么不是 cat"],
            ["找第一次报错", "grep -m1 ERROR app.log", "cat 会把 10 G 全读进管道"],
            ["跟着看新日志", "less +F app.log", "cat 只读一次，不跟新内容"],
            ["统计某个状态码", "grep -c ' 500 ' app.log", "这个必须全扫，但也不要 cat"]]
    table(s, M, y + 2.86, CW, [3.0, 4.4, 4.68], rows, size=9.2, row_h=0.34, mono_cols=(1,))
    foot(s, prs, "流式 = 边读边处理；能停就停（-m1），能跟就跟（tail -f）")


# ================================================================= 23 管道排错
def p23(prs):
    s, y = pg(prs, "§3 排错", "管道错了怎么查：在每一段后面数一次行数",
              "管道不报错，只会结果不对；最省时间的办法是看“哪一段开始变少”")
    out_block(s, M, y + 0.02, 7.5, 1.86, [
        "$ awk '{print $3}' access.log | wc -l",
        "10000",
        "$ awk '{print $3}' access.log | sort | wc -l",
        "10000",
        "$ awk '{print $3}' access.log | sort | uniq -c | wc -l",
        "12                            ← 1 万个 IP 收敛成 12 个",
        "$ ... | sort -rn | head -5 | wc -l",
        "5",
    ], size=7.2, label="实测：同一根管道，逐段数行数就能定位")
    rx = 8.55
    label(s, rx, y + 0.02, "三个动作", "green")
    for i, t in enumerate([
            "① 每段后面接 wc -l，看行数在哪一段掉了",
            "② 中间结果用 tee mid.txt 存下来，别反复重跑",
            "③ 先 head -10 小样本试通，再上全量",
            "④ 怀疑编码用 cat -A，怀疑字段用 awk '{print NF}'"]):
        text(s, rx, y + 0.30 + i * 0.44, 4.55, 0.40, "·  " + t, size=8.4, color=P["sub"])
    quote(s, M, y + 2.16, CW, 0.60,
          "反例：直接跑完整管道再“看结果对不对”，错了也说不清是哪一段的锅；逐段数行，30 秒能定位。",
          size=10.4)
    rows = [["症状", "先查什么"],
            ["结果为空", "第一个 wc -l 是不是就 0（输入就没进来）"],
            ["结果偏少", "中间某段的行数在哪掉下去"],
            ["结果偏多", "grep 是不是子串误伤（p10）、uniq 是不是没排序（p13）"],
            ["顺序不对", "最后一个 sort 是不是漏了 -n"]]
    table(s, M, y + 2.82, CW, [3.2, 8.88], rows, size=9.2, row_h=0.34)
    foot(s, prs, "逐段 wc -l 是管道排错的第一手段；tee 存中间结果，别重跑全量")


# ================================================================= 24 命令总表
def p24(prs):
    s, y = pg(prs, "小结", "本讲命令总表：24 条",
              "▲ 是本讲新增；01、02 讲已经用过的不再重复解释")
    rows = [["命令（▲ = 本讲新增）", "干什么 / 最容易错的地方"],
            ["▲ > 与 >>", "截断写 / 追加写；都会保留 inode"],
            ["▲ 2> 与 2>&1", "把错误另存；2>&1 要写在 > 后面"],
            ["▲ < 与 <<EOF", "从文件读 / heredoc 送多行；加引号不展开"],
            ["▲ | 与 tee", "管道 / 分叉落盘；cat 大文件别进管道"],
            ["▲ /dev/null", "丢弃；2>/dev/null 只丢错误"],
            ["▲ grep -c -v -o -m -A/B/C", "数数 / 反选 / 只取匹配段 / 够了就停 / 上下文"],
            ["▲ grep -E -r --include", "ERE / 递归 / 限后缀"],
            ["▲ sed 's/a/b/g'", "替换；忘了 g 只换第一个"],
            ["▲ sed -n '2,3p' 与 -i.bak", "选行打印 / 原地改带备份"],
            ["▲ awk '{print $1}'", "取列；$0 整行、$NF 最后一列"],
            ["▲ awk '$6>=500{n++} END{print n}'", "筛行 + 计数；一趟扫完"],
            ["sort -t -k -n -r -u", "指定分隔符 / 列 / 数值 / 倒序 / 去重"],
            ["▲ uniq -c", "相邻去重计数；必须先 sort"],
            ["cut -d -f / -c", "按字段 / 按字符；多空格会切出空字段"],
            ["▲ tr -s -d", "压缩重复字符 / 删字符；不能做字符串替换"],
            ["▲ xargs -0 -n -P", "按 \\0 切 / 每次几个 / 并行"],
            ["▲ find -print0", "与 xargs -0 搭配，处理带空格的文件名"],
            ["▲ wc -l -c", "行数 / 字节数"],
            ["▲ head -n / tail -f -n", "前几行 / 跟新增"],
            ["▲ less +F", "边跟边看，Ctrl-C 停下翻历史"],
            ["▲ yes / timeout", "造无限流 / 限时跑（验证 SIGPIPE 用）"],
            ["▲ printf '%s\\n'", "逐行输出，比 echo 可控"],
            ["▲ $(< f) 与 $(cmd)", "读文件 / 取命令输出；会去掉结尾换行"],
            ["▲ awk -F ':' 指定分隔符", "不写就按连续空白切；csv 要 -F,"]]
    table(s, M, y + 0.02, CW, [4.65, 7.43], rows, size=8.4, row_h=0.186, mono_cols=(0,))
    foot(s, prs, "24 条里最常用 8 条：> 2>&1 | grep -E awk sed sort uniq xargs")


# ================================================================= 25 五个坑
def p25(prs):
    s, y = pg(prs, "踩坑", "五个坑，全部有本讲实测支撑",
              "四个是“不报错但结果错”，这种最费时间")
    rows = [["现象", "真相", "怎么避免"],
            ["重定向后错误还在屏幕上", "2>&1 写在了 > 的前面（实测文件 0 字节）", "> f 2>&1，顺序不能反"],
            ["while read 里赋的值没了", "管道右侧是子 shell，赋值留在那边", "< <(cmd) 或 shopt -s lastpipe"],
            ["uniq -c 数出来的数不对", "uniq 只合并相邻行", "先 sort 再 uniq -c"],
            ["cut -f2 拿到空字符串", "连续空格被当成多个分隔符", "tr -s ' ' 或改用 awk"],
            ["批量处理少了一部分文件", "文件名带空格被 xargs 拆开", "find -print0 | xargs -0"]]
    table(s, M, y + 0.06, CW, [3.7, 4.7, 3.68], rows, size=9.8, row_h=0.60)
    label(s, M, y + 3.72, "第五个最危险", "orange")
    text(s, M, y + 4.00, CW, 0.52,
         "前四个你能看出来（文件是空的、数是错的），第五个是“悄无声息地少处理了几个文件”，"
         "删错文件时根本不会报错。所以 find 后面永远配 -print0。", size=9.8, color=P["sub"])
    foot(s, prs, "2>&1 顺序、子 shell 赋值、uniq 相邻、cut 空格、xargs 空格")


# ================================================================= 26 任务
def p26(prs):
    s, y = pg(prs, "动手", "四个任务，都能自己验对错",
              "全部做完约 25 分钟；不需要 root，全在自己的目录里")
    tasks = [("造日志并验四个数", "自己造 1 万行日志（IP/时间/URL/状态/耗时），算出：TOP3 IP、每小时条数、5xx 占比、平均耗时",
              "答案要和你 awk 的一行命令对上；5xx 占比再用手算两遍核对"),
             ("把 2>&1 写反一次", "跑 ls /nope > a.txt 2>&1 与 ls /nope 2>&1 > b.txt，比两个文件大小",
              "a.txt 有内容、b.txt 是 0 字节；能说清“2>&1 复制的是 1 当前的目标”"),
             ("证明变量不回流", "用 echo x | while read 赋值，再用 < <(echo x) 赋值，各打印一次",
              "第一种打印空或旧值，第二种打印 x；能说出为什么"),
             ("踩一次空格文件名的坑", "建 a b.txt 与 c.txt，用 find | xargs ls 与 find -print0 | xargs -0 ls 各跑一次",
              "第一次报 No such file、第二次两个都列出来")]
    cy = y + 0.10
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.4, 0.30, t, size=12.0, color=P["ink"], bold=True)
        text(s, 5.15, cy, 7.5, 0.44, d, size=9.4, color=P["sub"])
        text(s, M + 0.50, cy + 0.50, 11.8, 0.26, "自验：" + chk, size=9.0, color=P["teal"])
        cy += 1.16
    foot(s, prs, "四个任务都做完，管道这一块就不用背命令了")


# ================================================================= 27 预期
def p27(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "第 03 讲是分水岭：从这里开始，你能“算”而不只是“看”")
    cols = [("你现在会", "green", ["说清 0/1/2 三根管子与重定向的实质",
                                "把 2>&1 的顺序讲对，并解释为什么",
                                "用一条管道算出 TOP IP、错误率、最慢请求",
                                "知道 uniq 要先 sort、cut 会切出空字段、xargs 怕空格"]),
            ("你还不会", "orange", ["把这一串命令写成带判断的脚本（04 讲）",
                                 "用 ps/信号去看进程在干什么（05 讲）",
                                 "把服务装成开机自启（06 讲）",
                                 "在 10 G 日志里定位一次事故（07、10 讲）"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=14.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.60 + i * 0.52, 5.9, 0.40, "·  " + it, size=10.2, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.86, CW, 0.72,
          "隐性收获：看到一堆输出，你不再用眼睛扫，而是想“哪一列是关键、怎么一趟算出来”。", size=12.0)
    text(s, M, y + 3.74, CW, 0.52,
         "下一讲 04 Shell 脚本：把这四节的命令串成能重复跑的东西，重点讲 set -e 的七个失效边界。",
         size=10.8, color=P["sub"])
    foot(s, prs, "过关标志：给你一份日志，你第一反应是设计管道，而不是打开看")


# ================================================================= 28 尾页
def p28(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.24, 10.6, 0.24, "第 03 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.60, 10.8, 0.66, "能算的，才算会", size=30,
         color=P["green"], bold=True)
    hairline(s, 3.50, 1.05, 10.9)
    text(s, 1.05, 3.72, 10.6, 0.30,
         "下一讲 04 Shell 脚本 —— 能自动化，才算真的会 Linux", size=12.4, color=P["sub"])
    text(s, 1.05, 4.08, 10.6, 0.30,
         "再下一讲 05 进程与信号 —— kill -9 和 -15 到底差在哪", size=12.4, color=P["sub"])
    text(s, 1.05, 6.30, 10.6, 0.24,
         "输出为本机真跑：1 万行日志 / 22 万行对比 / 空格文件名事故，实验在 /tmp/lx04",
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
           p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24, p25, p26,
           p27, p28]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()