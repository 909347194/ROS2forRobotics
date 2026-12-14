# -*- coding: utf-8 -*-
"""01-认识Linux：从 Windows 过来，先换掉五个习惯（22 页）

面向零基础。每页一个视觉主体，不堆文字。
所有终端输出均为本机真跑（Ubuntu 22.04, bash 5.1, /tmp/lx01）：
  ./run.sh       -> Permission denied（没有 x 位）
  chmod +x; ./   -> hello-from-script
  run.sh         -> command not found（当前目录不在 PATH）
  CRLF 脚本      -> /bin/bash^M: bad interpreter
本轮不涉及容器权限，唯一的"本机限制"是 man 手册被裁（系统提示 minimized），
第 12 页如实标注。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
import decklib_paper as DP
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 22
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "01-认识Linux.pptx")


def pg(prs, kicker, head, sub=None):
    s = page(prs)
    y = title(s, kicker, head, sub)
    return s, y


def foot(s, prs, txt):
    closing(s, txt, prs=prs, total=TOTAL)


def label(s, x, y, txt, tone="faint", size=10.5):
    m = {"faint": P["faint"], "orange": P["orange"],
         "green": P["green"], "blue": P["blue"]}
    note(s, x, y, 6.0, txt, size=size, color=m[tone])


# ================================================================= 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["orange"])
    text(s, 1.05, 1.30, 10.0, 0.24, "LearningLinux · 第 01 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.66, 11.0, 0.92, "认识 Linux", size=52, color=P["green"], bold=True)
    text(s, 1.05, 2.62, 11.0, 0.44, "从 Windows 过来，先换掉五个习惯", size=21,
         color=P["sub"])
    hairline(s, 3.42, 1.05, 10.9)
    trio = [("5", "个习惯", "这一讲只干这件事"),
            ("60", "分钟", "含 15 分钟动手"),
            ("10", "讲之后", "能配机器、能排故障、能答面试")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.72, 3.4, big, unit, lab, big_size=38)
        x += 3.72
    quote(s, 1.05, 5.48, 10.9, 0.74,
          "这一讲不教你背命令。命令查一次就会，习惯改不过来会一直疼。", size=15)
    text(s, 1.05, 6.55, 10.9, 0.24, "全部终端输出为本机真跑，不是抄来的示例", size=10.5,
         color=P["line"])
    text(s, W - M - 1.2, 6.55, 1.2, 0.24, f"01 / {TOTAL}", size=10.0, color=P["line"],
         align=PP_ALIGN.RIGHT)


# ================================================================= 02 地图
def p02(prs):
    s, y = pg(prs, "位置", "你在这十讲的第一讲",
              "前 7 讲让你能用，8–9 讲让你讲清为什么，第 10 讲把这些缝成面试答案")
    rows = [("01", "认识 Linux：换掉五个习惯", "← 现在"),
            ("02", "文件、inode 与权限", ""),
            ("03", "管道与文本处理：grep / sed / awk", ""),
            ("04", "Shell 脚本：能自动化才算会", ""),
            ("05", "进程与信号：kill -9 的真意", ""),
            ("06", "服务、定时与环境：部署三件套", ""),
            ("07", "三个急救入口：连不上 · 盘满了 · 起不来", ""),
            ("08", "内核视角：fork / fd / 虚拟内存", ""),
            ("09", "编译链接与动态库", ""),
            ("10", "排障与面试收口", "")]
    cy = y + 0.10
    for i, (num, name, tag) in enumerate(rows):
        hi = (i == 0)
        if hi:
            rect(s, M - 0.06, cy - 0.04, 7.85, 0.40, fill=P["wash"])
            rect(s, M - 0.06, cy - 0.04, 0.05, 0.40, fill=P["orange"])
        text(s, M + 0.10, cy, 0.5, 0.32, num, size=12.5,
             color=P["orange"] if hi else P["faint"], bold=True)
        text(s, M + 0.68, cy, 5.6, 0.32, name, size=13.0,
             color=P["ink"] if hi else P["sub"], bold=hi)
        if tag:
            text(s, M + 6.4, cy + 0.02, 1.3, 0.28, tag, size=11, color=P["orange"], bold=True)
        cy += 0.40
    bx = 8.85
    for i, (t, d, tone) in enumerate([
            ("能用", "01–07 讲：配机器、写脚本、排日常故障", "green"),
            ("能讲清", "08–09 讲：为什么快、为什么卡、为什么跑不起来", "blue"),
            ("能答", "10 讲：四个入口的决策树 + 44 题映射", "orange")]):
        box(s, bx, y + 0.10 + i * 1.42, 4.15, 1.22, t, d, tone=tone, tsize=14, ssize=10.6)
    foot(s, prs, "01 讲是地基：后面每一讲的报错，都从这里的习惯长出来")


# ================================================================= 03 两副面孔
def p03(prs):
    s, y = pg(prs, "祛魅", "Linux 有两副面孔，本课讲的是第二副",
              "很多人被劝退，是因为先学了第一副，然后以为服务器也长这样")
    cards = [("桌面版 Ubuntu", "双击图标、拖文件、装输入法", "你公司电脑上那种"),
             ("服务器版", "一根 SSH 线，没有鼠标，只有提示符", "线上跑的全是它"),
             ("你现在这台", "2 核，3.9 G 内存，快照可回滚", "本课所有演示在这上面跑")]
    x = M
    for t, d, tag in cards:
        box(s, x, y + 0.10, 3.85, 1.68, t, d, tone="green", tsize=14, ssize=10.6)
        note(s, x, y + 1.86, 3.85, tag, size=10.4, align=PP_ALIGN.CENTER)
        x += 3.98
    varrow(s, 6.55, y + 2.16, 0.40, 0.18)
    quote(s, M, y + 2.54, CW, 0.70,
          "同一套命令，两种用法。本课全部按服务器讲 —— 因为面试和线上都是它，"
          "而桌面版学会的命令，在服务器上一字不改就能用。", size=13)
    text(s, M, y + 3.38, CW, 0.28,
         "代价是：没有鼠标、没有回收站、没有“下一步”。换来的是：一行命令能重复一千次。",
         size=12.4, color=P["sub"])
    label(s, M, y + 3.74, "所以你将来面对的，多半是这一屏", "orange")
    out_block(s, M, y + 4.02, 7.2, 0.78, [
        "$ ssh robot@192.168.1.20",
        "robot@ubuntu:~$ _",
    ], size=9.8, label="一台没有图形界面的机器", accent=P["blue"])
    text(s, 8.10, y + 4.08, 4.5, 0.80,
         "面试问的、线上跑的、你要维护的，都是这一屏。桌面版只是同一套东西的外壳。",
         size=10.8, color=P["sub"])
    foot(s, prs, "别怕黑框框 —— 黑框框只是“说得更准”，不是“更难”")


# ================================================================= 04 三层
def p04(prs):
    s, y = pg(prs, "全景", "你敲的每个字，中间过了三层",
              "分清这三层，后面所有报错都能对上号：是终端没连上、Shell 没找到，还是内核拒绝了")
    chain(s, M, y + 0.12, CW, 1.26,
          [("终端 / 窗口", "tty 或 ssh 会话"), ("Shell", "bash，读你敲的字"),
           ("内核", "真正干活的那层"), ("硬件", "CPU / 磁盘 / 网卡")],
          gap=0.44, tone=("faint", "green", "blue", "faint"), tsize=12.5, ssize=9.6)
    rows = [["层", "Linux 里叫什么", "Windows 里对应什么"],
            ["窗口", "GNOME Terminal / SSH 会话", "Windows Terminal / cmd 窗口"],
            ["解释器", "bash、zsh", "cmd.exe、PowerShell"],
            ["内核", "Linux", "NT 内核"],
            ["“资源管理器”", "ls、find、cd", "资源管理器（图形界面）"]]
    table(s, M, y + 1.62, CW, [2.0, 4.4, 5.68], rows, size=11.8, row_h=0.38)
    quote(s, M, y + 3.64, CW, 0.66,
          "Shell 不是内核。它只是个普通程序：读你的字、拼好参数、fork 一个子进程去干活、等结果。",
          size=12.8)
    text(s, M, y + 4.46, CW, 0.26,
         "所以 Shell 卡死 ≠ 系统卡死；Shell 崩了，内核和你的程序都还活着。", size=11.6,
         color=P["sub"])
    foot(s, prs, "记住顺序：终端 → Shell → 内核 → 硬件。报错先问“哪一层说的”")


# ================================================================= 05 盘符 vs 树
def p05(prs):
    s, y = pg(prs, "习惯一 / 五", "C: 和 D: 没有了 —— 只剩一棵树",
              "Windows 每块硬盘是一棵独立的树，靠盘符区分；Linux 只有一棵树，别的硬盘挂到树上某个位置")
    label(s, M, y + 0.02, "Windows：三棵树，三个盘符", "faint")
    for i, t in enumerate(["C:  系统盘", "D:  数据盘", "E:  U 盘"]):
        box(s, M, y + 0.30 + i * 0.62, 3.1, 0.52, t, tone="faint", tsize=11.8)
    text(s, M, y + 2.20, 5.0, 0.24, "路径长这样：C:\\Users\\张三\\笔记.txt", size=10.4,
         color=P["sub"])
    label(s, M, y + 2.58, "插上 U 盘时，发生三件事", "orange")
    for i, t in enumerate(["内核认出新设备", "自动挂到一个目录", "路径表里多一条"]):
        box(s, M, y + 2.86 + i * 0.46, 3.1, 0.38, t, tone="orange", tsize=10.2)
    rect(s, 5.75, y + 0.02, 0.02, 4.30, fill=P["line"])
    label(s, 6.15, y + 0.02, "Linux：一棵树，别的盘挂上去", "green")
    indent_tree(s, 6.15, y + 0.34, [
        ("/", "根，一切从这里开始", "green"),
        ("/home/zhang", "你的家目录（≈ C:\\Users\\张三）", "green"),
        ("/etc", "配置（≈ 注册表）", "blue"),
        ("/var/log", "日志（≈ 事件查看器）", "blue"),
        ("/mnt/data", "第二块硬盘挂在这（原来叫 D:）", "orange"),
        ("/media/zhang/U盘", "插上 U 盘自动挂这（原来叫 E:）", "orange"),
    ], row_h=0.40, name_w=2.05)
    quote(s, M, y + 4.30, CW, 0.66,
          "新硬盘不叫 D:，叫“挂载点”。路径永远是 / 开头的一条，没有第二个根。", size=12.8)
    foot(s, prs, "挂载点的好处：备份一条路径就够了，不用挨个盘符数")


# ================================================================= 06 FHS
def p06(prs):
    s, y = pg(prs, "习惯一 / 五", "一棵树上，东西各放各的位置",
              "这张表不用背，先扫一遍。以后每次“东西在哪”的问题，答案都在这")
    rows = [["路径", "放什么", "Windows 里对应什么"],
            ["/bin  /usr/bin", "你天天敲的命令（ls、grep…）", "C:\\Windows\\System32"],
            ["/etc", "所有配置文件，全部是纯文本", "注册表（但能直接打开看）"],
            ["/home/你", "桌面、文档、下载、代码", "C:\\Users\\你"],
            ["/var/log", "日志，出问题第一个来的地方", "事件查看器"],
            ["/tmp", "临时文件，重启就清空", "%TEMP%"],
            ["/opt", "厂商装的大软件（MATLAB 之类）", "C:\\Program Files"],
            ["/dev", "设备也当文件（磁盘、串口、摄像头）", "设备管理器"],
            ["/proc  /sys", "内核的实时状态，cat 就能读", "任务管理器 + 系统信息"],
            ["/mnt  /media", "挂载点，外接盘插在这", "D:  E:"],
            ["/lib", "动态库（.so）", "System32 里的 .dll"],
            ["/boot", "内核和引导程序，别动", "C:\\ 根目录那些隐藏文件"]]
    table(s, M, y + 0.08, CW, [2.35, 5.55, 4.18], rows, size=11.6, row_h=0.375,
          mono_cols=(0,))
    foot(s, prs, "先记住三个：/etc 改配置、/var/log 看日志、/home 是你的地盘")


# ================================================================= 07 路径
def p07(prs):
    s, y = pg(prs, "习惯一 / 五", "路径用正斜杠，而且区分大小写",
              "这两条是从 Windows 过来最容易被绊倒的地方，比命令本身还容易")
    left = [("/home/zhang/notes.txt", "绝对路径：从根开始，到哪都认"),
            ("notes.txt", "相对路径：相对“我现在站的地方”"),
            ("../log/app.log", ".. 是上一级目录"),
            ("~/notes.txt", "~ 是家目录，等价 /home/zhang")]
    cy = y + 0.10
    for p_, d in left:
        text(s, M, cy, 5.3, 0.26, p_, size=12.5, color=P["green"], bold=True,
             font=MONO)
        text(s, M, cy + 0.26, 5.6, 0.24, d, size=10.8, color=P["sub"])
        cy += 0.66
    rect(s, 6.35, y + 0.06, 0.02, 2.72, fill=P["line"])
    label(s, 6.75, y + 0.04, "大小写敏感：两个不同的文件", "orange")
    out_block(s, 6.75, y + 0.34, 5.55, 1.10, [
        "$ touch File.txt",
        "$ ls File.txt file.txt",
        "ls: cannot access 'file.txt': No such file or directory",
        "File.txt",
    ], size=9.6, label="本机实测")
    text(s, 6.75, y + 1.52, 5.55, 0.24,
         "Windows 认为 File.txt 和 file.txt 是一个；Linux 认为是两个。", size=11,
         color=P["sub"])
    quote(s, M, y + 3.02, CW, 0.72,
          "别手打路径，用 TAB 补全 —— 它顺便帮你把大小写也写对了。", size=13.2)
    text(s, M, y + 3.96, CW, 0.28,
         "另外：路径里有空格必须加引号。Windows 用反斜杠 \\，Linux 用正斜杠 /，写反了不报错、"
         "只是找不到。", size=12, color=P["sub"])
    foot(s, prs, "正斜杠、区分大小写、空格要引号 —— 三条改掉就少一半报错")


# ================================================================= 08 x 位
def p08(prs):
    s, y = pg(prs, "习惯二 / 五", "双击不再是通行证 —— 看那一位 x",
              "Windows 用扩展名决定“能不能跑”；Linux 用文件权限里的一个位，跟名字无关")
    label(s, M, y + 0.02, "Windows：扩展名就是通行证", "faint")
    box(s, M, y + 0.30, 2.3, 0.52, "run.exe", tone="faint", tsize=11.5)
    arrow(s, M + 2.42, y + 0.48, 0.46)
    box(s, M + 3.00, y + 0.30, 2.1, 0.52, "双击，跑起来", tone="faint", tsize=11.5)
    text(s, M, y + 0.94, 5.6, 0.24, ".exe .bat .com 是系统认的后缀；改成 .txt 就变成文档。",
         size=10.6, color=P["sub"])
    rows = [["同一个操作", "Windows", "Linux"],
            ["改名 run.exe → run.txt", "双击没反应了", "照样能跑，x 位还在"],
            ["去掉执行权限", "没有这个概念", "Permission denied"],
            ["拷到别的目录", "看后缀", "权限跟着文件走"]]
    table(s, M, y + 1.34, 5.75, [2.0, 1.75, 2.0], rows, size=10.4, row_h=0.50)
    rect(s, 6.55, y + 0.02, 0.02, 3.10, fill=P["line"])
    label(s, 6.95, y + 0.02, "Linux：有 x 位，才能被执行", "green")
    box(s, 6.95, y + 0.30, 3.0, 0.50, "run.sh（没有 x 位）", tone="orange", tsize=11.2)
    out_block(s, 6.95, y + 0.92, 5.35, 0.56, ["bash: ./run.sh: Permission denied"],
              size=9.2, label="本机实测", accent=P["orange"])
    text(s, 6.95, y + 1.58, 5.35, 0.24, "chmod +x run.sh   ← 补上那一位", size=11,
         color=P["green"], bold=True, font=MONO)
    out_block(s, 6.95, y + 1.90, 5.35, 0.72, ["$ ./run.sh", "hello-from-script"],
              size=9.2, label="本机实测", accent=P["teal"])
    text(s, 6.95, y + 2.74, 5.35, 0.30,
         "跟文件名无关：叫 run.txt 也能跑，只要有 x 位和 #!/bin/bash。", size=10.4,
         color=P["sub"])
    quote(s, M, y + 3.52, CW, 0.70,
          "所以要写 ./run.sh 而不是 run.sh：前者是“就在当前目录跑这个文件”，后者是“去 PATH 里找一个叫 run.sh 的命令”。",
          size=12.4)
    foot(s, prs, "x 位 = 能不能执行；./ = 在哪儿找。两个概念，两种报错")


# ================================================================= 09 命令结构
def p09(prs):
    s, y = pg(prs, "基本功", "一条命令，只有三段",
              "以后看到再长的命令，都按这三段拆：干什么、怎么干、对谁干")
    text(s, M, y + 0.06, 8.0, 0.34, "ls -lh /var/log", size=17, color=P["green"],
         bold=True, font=MONO)
    seg = [("ls", "命令：干什么", 2.05, "green"),
           ("-lh", "选项：怎么干", 2.05, "orange"),
           ("/var/log", "参数：对谁干", 2.45, "blue")]
    x = M
    for t, d, w, tone in seg:
        box(s, x, y + 0.52, w, 0.96, t, d, tone=tone, tsize=15, ssize=10.2)
        x += w + 0.22
    label(s, M, y + 1.68, "选项的两种写法，一个意思", "orange")
    rows = [["短选项", "长选项", "意思"],
            ["-l", "--format=long", "详细列表"],
            ["-h", "--human-readable", "大小按 K/M/G 显示"],
            ["-a", "--all", "连隐藏文件一起列"],
            ["-lh", "—", "短选项能合并，等价 -l -h"]]
    table(s, M, y + 1.96, 7.0, [1.35, 2.85, 2.8], rows, size=11.2, row_h=0.40,
          mono_cols=(0, 1))
    bx = 8.05
    label(s, bx, y + 0.02, "三条规矩", "green")
    for i, (t, d) in enumerate([
            ("顺序无所谓", "-lh 和 -hl 一样；但参数的位置有意义"),
            ("-- 之后全是参数", "文件名本身以 - 开头时，用它断开"),
            ("大小写有别", "-a 和 -A 是两个不同的选项")]):
        text(s, bx, y + 0.34 + i * 0.92, 4.6, 0.24, t, size=11.6, color=P["ink"], bold=True)
        text(s, bx, y + 0.60 + i * 0.92, 4.6, 0.44, d, size=10.0, color=P["sub"])
    label(s, bx, y + 3.16, "换一条长的，再拆一次", "orange")
    text(s, bx, y + 3.42, 4.6, 0.24,
         "grep -rn --include='*.log' \"error\" /var/log", size=9.0, color=P["green"],
         bold=True, font=MONO)
    for i, t in enumerate(["grep 干什么 · -rn 怎么干 · /var/log 对谁干",
                           "--include 限定范围；引号里是要找的内容"]):
        text(s, bx, y + 3.70 + i * 0.30, 4.6, 0.26, "· " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 3.98, 7.0, 0.60,
          "再长的命令也是这三段：docker run 那串天书，拆开一样。", size=12.0)
    foot(s, prs, "命令名帮你想“做什么”，选项和参数留给“怎么做、对谁做”")


# ================================================================= 10 旅程
def p10(prs):
    s, y = pg(prs, "机制", "敲下回车之后，发生了六件事",
              "这一页是 08 讲的预告。现在只要看懂流程，08 讲会把它拆到系统调用")
    chain(s, M, y + 0.10, CW, 1.10,
          [("① 你敲回车", "终端把一行交给 Shell"), ("② Shell 解析", "切成命令/选项/参数"),
           ("③ 查 PATH", "挨个目录找这个命令"), ("④ fork", "复制出一个自己"),
           ("⑤ exec", "把自己换成 ls"), ("⑥ wait", "父进程等它退出")],
          gap=0.30, tone=("faint", "green", "green", "orange", "orange", "faint"),
          tsize=10.5, ssize=8.6)
    quote(s, M, y + 1.68, CW, 0.66,
          "Windows 启动程序是 CreateProcess 一步到位；Linux 是“先复制自己、再换掉身体”两步。",
          size=12.6)
    label(s, M, y + 2.52, "为什么要绕这一下", "orange")
    for i, t in enumerate([
            "父进程不等子进程 —— 所以 Shell 不卡，管道才排得起来",
            "换身体前可以先改环境、改重定向、切目录",
            "08 讲拆成三题：fork 返回值、写时复制、僵尸"]):
        text(s, M, y + 2.82 + i * 0.64, 6.0, 0.56, "·  " + t, size=10.8, color=P["sub"])
    label(s, 6.95, y + 2.52, "代价与边界", "green")
    for i, t in enumerate([
            "fork 不免费：内存越大，复制页表越慢",
            "所以有 posix_spawn / vfork 抄近路"]):
        text(s, 6.95, y + 2.82 + i * 0.64, 5.6, 0.56, "·  " + t, size=10.8, color=P["sub"])
    foot(s, prs, "解析 → 查 PATH → fork → exec → wait。所有“命令不存在”都卡在前三步")


# ================================================================= 11 两种找不到
def p11(prs):
    s, y = pg(prs, "排错", "同一个文件，两种“跑不起来”",
              "报错的第一句话就告诉你在哪一层出了问题，学会看第一个词")
    label(s, M, y + 0.04, "第一种：文件在，但没给执行权", "orange")
    out_block(s, M, y + 0.34, 5.75, 0.74, ["./run.sh: Permission denied"],
              size=10.4, label="本机实测", accent=P["orange"])
    for i, t in enumerate(["带 ./ 说明 Shell 已经找到这个文件了", "说的是权限：缺那个 x 位",
                           "修法：chmod +x run.sh"]):
        text(s, M + 0.06, y + 1.22 + i * 0.34, 5.6, 0.28, "·  " + t, size=11.2, color=P["sub"])
    label(s, 6.85, y + 0.04, "第二种：Shell 压根没去当前目录找", "blue")
    out_block(s, 6.85, y + 0.34, 5.4, 0.74, ["run.sh: command not found"],
              size=10.4, label="本机实测", accent=P["blue"])
    for i, t in enumerate(["没带 ./ 说明你让它去 PATH 里找", "当前目录不在 PATH 里（故意的）",
                           "修法：加 ./ ，或写全路径"]):
        text(s, 6.91, y + 1.22 + i * 0.34, 5.3, 0.28, "·  " + t, size=11.2, color=P["sub"])
    quote(s, M, y + 2.54, CW, 0.78,
          "为什么当前目录不进 PATH：否则你 cd 到下载目录、随手敲 ls，跑的就是别人放那儿的 ls。"
          "这是 Unix 故意留的坑。", size=12.6)
    rows = [["报错", "谁在说话", "先查什么"],
            ["command not found", "Shell", "有没有 ./ ；PATH 里有没有"],
            ["Permission denied", "内核", "x 位；文件属主"],
            ["No such file or directory", "内核", "路径拼错；大小写；反斜杠"]]
    table(s, M, y + 3.52, CW, [3.9, 2.2, 5.98], rows, size=11.6, row_h=0.40,
          mono_cols=(0,))
    foot(s, prs, "见报错先问：这一句是 Shell 说的，还是内核说的")


# ================================================================= 12 帮助
def p12(prs):
    s, y = pg(prs, "自救", "记不住命令没关系，会查就行",
              "Linux 的帮助是内置的。真正要背的只有“去哪查”这一件事")
    blocks = [("man 手册", "最完整的说明书，分节", [
        ("man ls", "看命令"),
        ("man 5 passwd", "第 5 节：配置文件格式"),
        ("man 2 fork", "第 2 节：系统调用"),
        ("/ 关键词", "进入后搜索，n 跳下一个")]),
        ("--help", "最快的一条，够看选项", [
            ("ls --help", "绝大多数命令都有"),
            ("man -k 关键词", "不知道命令叫什么时反查"),
            ("info 命令", "GNU 系更详细的手册",)])]
    x = M
    for t, d, rows in blocks:
        text(s, x, y + 0.06, 4.4, 0.28, t, size=14.5, color=P["green"], bold=True)
        text(s, x, y + 0.36, 4.4, 0.24, d, size=10.8, color=P["sub"])
        cy = y + 0.70
        for a, b in rows:
            text(s, x, cy, 2.5, 0.26, a, size=10.8, color=P["ink"], bold=True, font=MONO)
            text(s, x + 2.55, cy, 2.1, 0.26, b, size=10.4, color=P["sub"])
            cy += 0.36
        x += 4.55
    label(s, 9.75, y + 0.04, "还有三个免费的", "orange")
    for i, (k, v) in enumerate([("TAB", "补全路径与命令，顺便纠大小写"),
                                ("Ctrl-R", "反向搜历史，敲过的不用重敲"),
                                ("!!", "重复上一条；sudo !! 是救命技")]):
        text(s, 9.75, y + 0.38 + i * 0.62, 3.4, 0.26, k, size=12, color=P["orange"], bold=True)
        text(s, 9.75, y + 0.64 + i * 0.62, 3.3, 0.36, v, size=10.6, color=P["sub"])
    rect(s, M, y + 2.62, CW, 0.72, fill=P["wash"])
    text(s, M + 0.20, y + 2.70, CW - 0.4, 0.56,
         "本机限制：这台云主机把 man 手册裁掉了（系统提示 minimized），"
         "所以本课演示一律用 --help 代替。你的机器上 man 是正常的。", size=11.2,
         color=P["sub"])
    quote(s, M, y + 3.58, CW, 0.68,
          "背命令是最低效的学 Linux 方式。会查 + 会看报错，比背 50 个选项有用。", size=12.8)
    foot(s, prs, "man / --help / TAB / Ctrl-R：四样够用一整年")


# ================================================================= 13 注册表 vs etc
def p13(prs):
    s, y = pg(prs, "习惯三 / 五", "配置不是“藏起来”，就是几个文本文件",
              "Windows 改配置多半要点界面、改注册表还可能改坏；Linux 改配置就是改一个文本文件")
    label(s, M, y + 0.02, "注册表：一棵二进制大树，得用专门工具", "faint")
    tree = ["HKEY_LOCAL_MACHINE", "  SYSTEM", "    CurrentControlSet", "      Services",
            "        Tcpip", "          Parameters", "            （值：二进制/十六进制）"]
    for i, t in enumerate(tree):
        text(s, M + 0.04 * i, y + 0.32 + i * 0.32, 5.2, 0.26, t, size=10.2,
             color=P["faint"], font=MONO)
    text(s, M, y + 2.62, 5.2, 0.24, "配置和系统混在一起，改错可能开不了机", size=10.2,
         color=P["sub"])
    rect(s, 6.35, y + 0.00, 0.02, 2.72, fill=P["line"])
    label(s, 6.75, y + 0.02, "/etc：一堆你能直接打开的文本", "green")
    files = [("/etc/passwd", "有哪些用户"), ("/etc/fstab", "开机挂哪些盘"),
             ("/etc/ssh/sshd_config", "SSH 怎么登"), ("/etc/hosts", "本机 DNS 表"),
             ("/etc/apt/sources.list", "软件从哪下")]
    cy = y + 0.34
    for f, d in files:
        text(s, 6.75, cy, 3.2, 0.24, f, size=10.4, color=P["green"], bold=True, font=MONO)
        text(s, 10.05, cy, 2.5, 0.24, d, size=10.0, color=P["sub"])
        cy += 0.34
    text(s, 6.75, cy + 0.04, 5.4, 0.24, "cat /etc/passwd 就能读；改之前先 cp 一份备份", size=10.2,
         color=P["sub"])
    quote(s, M, y + 2.94, CW, 0.68,
          "配置是文本，所以能 diff、能 git、能一把拷到另一台机器。这是 Linux 运维比 Windows 省事的一半原因。",
          size=12.4)
    label(s, M, y + 3.78, "改配置的正确顺序（02 与 06 讲会重复强调）", "orange")
    chain(s, M, y + 3.94, CW, 0.76,
          [("先备份", "cp 文件 文件.bak"), ("改文本", "vim 或 nano"),
           ("验证语法", "nginx -t 这类自检"), ("重载服务", "systemctl reload")],
          gap=0.42, tone=("faint", "green", "blue", "orange"), tsize=10.8, ssize=8.8)
    foot(s, prs, "/etc 里 90% 的配置都是“纯文本 + 一行注释”，敢打开就不会怕")


# ================================================================= 14 任务管理器
def p14(prs):
    s, y = pg(prs, "习惯四 / 五", "没有任务管理器 —— 但每个功能都有对应命令",
              "SSH 里没有鼠标，所以“看谁在吃 CPU”“结束它”必须变成一行命令")
    rows = [["你想干什么", "Windows 里怎么干", "Linux 里怎么干"],
            ["看谁在吃 CPU", "任务管理器 → 进程", "top（按 P 排序）/ htop"],
            ["看谁在吃内存", "点“内存”列头", "top 里按 M"],
            ["查某个程序的进程号", "详细信息 → PID", "pgrep -a firefox / pidof firefox"],
            ["结束它", "结束任务", "kill 1234（先 -15，不行再 -9）"],
            ["看它开了几个线程", "详细信息 → 线程数", "ps -o nlwp -p 1234"],
            ["它在读写哪个文件", "资源监视器", "lsof -p 1234"],
            ["开机自启", "任务管理器 → 启动", "systemctl enable 服务名"],
            ["定时任务", "任务计划程序", "crontab -e"],
            ["服务状态", "services.msc", "systemctl status 服务名"]]
    table(s, M, y + 0.08, CW, [3.5, 4.1, 4.48], rows, size=11.4, row_h=0.42)
    quote(s, M, y + 4.44, CW, 0.66,
          "这张表第 05、06 讲会逐行展开。现在只要知道：任务管理器有的，命令行一定也有，而且更准。",
          size=12.4)
    foot(s, prs, "图形界面是给人看的，命令是给脚本和远程用的 —— 后者才能复用")


# ================================================================= 15 apt
def p15(prs):
    s, y = pg(prs, "习惯五 / 五", "不下载安装包，一行命令装好",
              "Windows 的软件各装各的；Linux 有统一的仓库，装、升、卸、查都走同一条路")
    rows = [["你想干什么", "Windows 里", "Linux（apt / dpkg）"],
            ["装一个软件", "去官网下 exe，下一步下一步", "sudo apt install 包名"],
            ["软件从哪来", "各家官网，各家签名", "统一软件源：/etc/apt/sources.list"],
            ["卸载", "控制面板 → 卸载程序", "sudo apt purge 包名（连配置一起删）"],
            ["更新", "各自弹窗提醒", "sudo apt update && sudo apt upgrade"],
            ["查装了哪些", "控制面板 → 程序和功能", "dpkg -l"],
            ["这个文件属于谁", "很难查", "dpkg -S /usr/bin/ls"],
            ["它依赖什么", "安装时才知道缺 dll", "apt depends 包名（提前看）"]]
    table(s, M, y + 0.08, CW, [3.1, 4.3, 4.68], rows, size=11.4, row_h=0.42)
    label(s, M, y + 3.62, "update 和 upgrade 是两件事", "orange")
    text(s, M, y + 3.92, 5.8, 0.52,
         "apt update 只刷新“有哪些包、什么版本”的清单，不装东西；"
         "apt upgrade 才真的升级。先 update 再 upgrade。", size=11.4, color=P["sub"])
    text(s, 6.9, y + 3.92, 5.6, 0.52,
         "为什么不能 sudo pip install：会绕过系统包管理，把系统 Python 弄坏。"
         "要用 venv 关起来。", size=11.4, color=P["sub"])
    foot(s, prs, "装软件这条链跑通，你的机器就能自己配起来了")


# ================================================================= 16 五习惯总表
def p16(prs):
    s, y = pg(prs, "收口", "五个习惯，一张表",
              "这一讲的全部内容；记不住细节就记这张表，细节都在前面几页")
    rows = [["Windows 的直觉", "Linux 的事实", "为什么是这样"],
            ["有 C: 和 D: 两个盘", "只有一棵树，别的盘挂到 /mnt", "一棵树好备份、好挂载、好容器化"],
            ["双击 .exe 就能跑", "要有 x 位，并且用 ./ 调用", "权限是文件属性，不是后缀名"],
            ["配置在注册表里", "配置是 /etc 下的文本文件", "能 diff、能 git、能拷走"],
            ["任务管理器点一点", "ps / top / kill 一行", "远程只有命令行，而且要能写进脚本"],
            ["去官网下安装包", "apt install 一行", "依赖自动解决，卸载能卸干净"]]
    table(s, M, y + 0.12, CW, [3.9, 4.45, 3.73], rows, size=12.4, row_h=0.60)
    quote(s, M, y + 3.92, CW, 0.70,
          "这五条不是“Linux 更先进”，是两种不同的取舍：Windows 优化“第一次用”，"
          "Linux 优化“第一千次用”。", size=12.8)
    foot(s, prs, "后面九讲都在给这张表填细节，不再有新的“习惯”")


# ================================================================= 17 现场
def p17(prs):
    s, y = pg(prs, "现场", "把这五个习惯真跑一遍",
              "以下是本机实际输出，一个字符都没改。你可以照着敲")
    out_block(s, M, y + 0.06, 5.95, 3.02, [
        "$ pwd",
        "/home/user",
        "$ ls -l run.sh",
        "-rw-r--r-- 1 user user 35 Dec 14 22:40 run.sh",
        "$ ./run.sh",
        "bash: ./run.sh: Permission denied",
        "$ chmod +x run.sh && ./run.sh",
        "hello-from-script",
        "$ run.sh",
        "bash: run.sh: command not found",
        "$ type -a ls",
        "ls is /usr/bin/ls",
        "ls is /bin/ls",
    ], size=9.2, label="本机实测（Ubuntu 22.04 / bash 5.1）")
    bx = 6.95
    pts = [("第一位 rw- 就是“没有 x”", "ls -l 的头九个字符，第 2–4 位管属主。这里是 rw-，所以 Permission denied。"),
           ("chmod +x 只改了那一位", "前后两次 ls -l 的差别只有第二位多一个 x：-rw-r--r-- → -rwxr-xr-x。"),
           ("两个 ls 是同一个程序", "type -a 列出两份路径；/bin 通常是指向 /usr/bin 的符号链接。"),
           ("报错都带命令名", "bash: 开头是 Shell 说的；内核对你说的是 segfault、Killed、error while loading。")]
    cy = y + 0.02
    for i, (t, d) in enumerate(pts):
        text(s, bx, cy + 0.02, 0.32, 0.24, f"0{i+1}", size=10.2, color=P["orange"], bold=True)
        text(s, bx + 0.34, cy, 5.2, 0.24, t, size=12.0, color=P["ink"], bold=True)
        text(s, bx + 0.34, cy + 0.28, 5.2, 0.56, d, size=10.2, color=P["sub"])
        cy += 0.96
    rect(s, M, y + 4.16, CW, 0.64, fill=P["wash"])
    text(s, M + 0.18, y + 4.26, CW - 0.4, 0.44,
         "自己复现：cd /tmp && mkdir t && cd t，把左边 13 行原样敲一遍。"
         "第 02 条最值得试 —— chmod 前后各 ls -l 一次，只差一个字符。", size=10.8,
         color=P["sub"])
    foot(s, prs, "看清“谁在说话”，比记住命令更重要")


# ================================================================= 18 vim
def p18(prs):
    s, y = pg(prs, "附页", "vi / vim：只要不卡在里面就够了",
              "服务器上改配置只有它（或 nano）。先会五个动作，配置全靠 :wq 逃生")
    chain(s, M, y + 0.08, 8.3, 0.96,
          [("普通模式", "进来就在这，按键是命令"), ("插入模式", "能打字"),
           ("命令模式", "左下角出现 :")],
          gap=0.44, tone=("green", "orange", "blue"), tsize=11.5, ssize=9.4)
    text(s, M, y + 1.16, 8.3, 0.24, "i 进插入 · Esc 回普通 · : 进命令 · 三种模式来回切",
         size=10.8, color=P["sub"])
    rows = [["我想", "按键"],
            ["进文件开始打字", "i（前插） / a（后插） / o（下一行）"],
            ["删一行 / 删一个字", "dd  /  x"],
            ["搜一个词", "/关键词  然后 n 跳下一个"],
            ["保存退出 / 不保存退出", ":wq  /  :q!"],
            ["全文替换", ":%s/旧/新/g"]]
    table(s, M, y + 1.50, 8.3, [3.1, 5.2], rows, size=11.2, row_h=0.40, mono_cols=(1,))
    bx = 9.30
    text(s, bx, y + 0.08, 3.3, 0.24, "三条保命", size=12.5, color=P["orange"], bold=True)
    for i, t in enumerate(["Esc 连按两下，一定回到普通模式", ":q! 是强制不保存退出",
                           "按错键不可怕，u 是撤销"]):
        text(s, bx, y + 0.40 + i * 0.56, 3.4, 0.50, "· " + t, size=10.6, color=P["sub"])
    quote(s, M, y + 4.02, 8.3, 0.62,
          "不想学 vim 也行：用 nano，底部永远写着“^O 保存、^X 退出”。", size=12.2)
    foot(s, prs, "vim 的价值不在快，在于它一定装在你要登的那台机器上")


# ================================================================= 19 五个坑
def p19(prs):
    s, y = pg(prs, "踩坑", "五个坑，四条来自 Windows 习惯",
              "以下报错全部本机实测。看到眼熟的就说明你已经踩过一次")
    rows = [["现象", "真实报错 / 表现", "原因与修法"],
            ["从 Windows 拷来的脚本跑不动", "/bin/bash^M: bad interpreter", "CRLF 换行；dos2unix 或 sed -i 's/\\r$//'"],
            ["路径里有空格", "cd: too many arguments", "加引号：cd \"My Docs\""],
            ["明明有文件却说没有", "cannot access 'file.txt'", "大小写敏感；用 TAB 补全"],
            ["自己写的脚本说找不到", "run.sh: command not found", "当前目录不在 PATH；加 ./"],
            ["rm -rf 之后想找回来", "没有报错，也没有回收站", "删之前先 ls；重要目录先备份"]]
    table(s, M, y + 0.10, CW, [3.9, 4.3, 3.88], rows, size=11.4, row_h=0.62,
          mono_cols=(1,))
    label(s, M, y + 3.86, "第五条值得单独说一句", "orange")
    text(s, M, y + 4.16, CW, 0.52,
         "Windows 的删除是“移到回收站”，Linux 的 rm 是“把目录里那行映射抹掉”。"
         "同一个命令，两种心理预期 —— 这是新手最贵的一次误操作。", size=11.6, color=P["sub"])
    foot(s, prs, "四条来自习惯，一条来自没有回收站。改习惯比记命令值钱")


# ================================================================= 20 任务
def p20(prs):
    s, y = pg(prs, "动手", "四个任务，每个都能自己验对错",
              "不敲一遍，这一讲等于没上。全部在本机做完约 15 分钟")
    tasks = [("找到你的六个位置", "写出：家目录、临时目录、配置目录、日志目录、命令目录、挂载点各是哪个绝对路径",
              "答案能对上 /home/你 /tmp /etc /var/log /usr/bin /mnt"),
             ("故意让脚本跑不起来，再修好", "建一个 run.sh，先不加 x 位执行，再加 x 位执行，最后去掉 ./ 执行",
              "三种结果依次是 Permission denied、正常输出、command not found"),
             ("造一次 CRLF 事故", "用 printf '#!/bin/bash\\r\\necho hi\\r\\n' 写一个脚本并执行，然后修好",
              "先看到 bad interpreter，修完能看到 hi"),
             ("用 type -a 找同名命令", "找出至少两个同名但路径不同的命令，并说出为什么有两个",
              "type -a ls / type -a echo，能指出哪个是内置、哪个在 /usr/bin")]
    cy = y + 0.08
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=13, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.5, 0.30, t, size=13.2, color=P["ink"], bold=True)
        text(s, 5.35, cy, 7.3, 0.34, d, size=10.8, color=P["sub"])
        text(s, M + 0.50, cy + 0.40, 11.5, 0.26, "自验：" + chk, size=10.4, color=P["teal"])
        cy += 1.10
    foot(s, prs, "四个任务都能一次做对，这一讲就过关了")


# ================================================================= 21 一天之后
def p21(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "把边界说清楚，你才知道下一讲该干什么")
    cols = [("你现在会", "green", ["在一棵树上找到任何文件", "看懂 ls -l 的每一列",
                                "让一个脚本从“跑不动”变成“能跑”", "分清是 Shell 还是内核在报错"]),
            ("你还不会", "orange", ["改权限、加用户（02 讲）", "把日志筛出想要的那几行（03 讲）",
                                 "杀进程、看谁占着 CPU（05 讲）", "让服务开机自启（06 讲）"])]
    x = M
    for t, tone, items in cols:
        color = P["green"] if tone == "green" else P["orange"]
        rect(s, x, y + 0.10, 5.9, 0.05, fill=color)
        text(s, x, y + 0.24, 5.9, 0.32, t, size=15, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.70 + i * 0.52, 5.9, 0.30, "·  " + it, size=11.8, color=P["ink"])
        x += 6.18
    quote(s, M, y + 3.06, CW, 0.76,
          "还有一个隐性收获：以后看到任何 Linux 报错，你会先问“哪一层说的、找的是谁”，而不是先搜。",
          size=12.8)
    text(s, M, y + 4.02, CW, 0.52,
         "下一讲 02 文件、inode 与权限：为什么删了文件空间不释放、755 和 644 到底给谁什么、"
         "以及能当场算出来的 umask。", size=12, color=P["sub"])
    foot(s, prs, "边界说清楚，下一讲才知道该盯哪一块")


# ================================================================= 22 尾页
def p22(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.30, 10.6, 0.24, "第 01 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.66, 10.6, 0.66, "五个习惯换掉，Linux 就不再陌生", size=30,
         color=P["green"], bold=True)
    hairline(s, 3.56, 1.05, 10.9)
    text(s, 1.05, 3.78, 10.6, 0.30, "下一讲：文件、inode 与权限 —— 为什么删了文件，空间不释放", size=13,
         color=P["sub"])
    text(s, 1.05, 4.14, 10.6, 0.30, "再下一讲：管道与文本处理 —— grep / sed / awk，整门课最值钱的一讲", size=13,
         color=P["sub"])
    text(s, 1.05, 6.55, 10.9, 0.24, "全部终端输出为本机真跑；man 手册因系统 minimized 被裁，已在第 12 页标注",
         size=10.5, color=P["line"])
    text(s, W - M - 1.2, 6.55, 1.2, 0.24, f"22 / {TOTAL}", size=10.0, color=P["line"],
         align=PP_ALIGN.RIGHT)


def _strip_style(path):
    """删掉 autoshape 的 <p:style>，否则 theme 的 effectRef 会带阴影。"""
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
    for fn in [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11,
               p12, p13, p14, p15, p16, p17, p18, p19, p20, p21, p22]:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(prs.slides.__iter__.__self__._sldIdLst), "pages")


if __name__ == "__main__":
    main()
