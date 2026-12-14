# -*- coding: utf-8 -*-
"""01-认识 Linux：内核、文件树与命令执行（26 页，教材式）

组织方式是传统教材式：先定义，再分层，再逐个展开，最后排错与动手。
Windows 只作「类比注记」出现在页脚或表下小字，不作为页面骨架。

所有终端输出为本机真跑（Ubuntu 22.04.5 / kernel 6.6.95 / bash 5.1.16，/tmp/lx02）：
  ./run.sh              -> bash: ./run.sh: Permission denied
  chmod +x; ./run.sh    -> hello-from-script
  run.sh                -> bash: run.sh: command not found
  CRLF 脚本             -> /bin/bash: ./win.sh: /bin/bash^M: bad interpreter
  bash v.sh / source v.sh -> X=99 留不留
  type -a ls / echo     -> 内建与外部同名
已知本机限制：man 手册被裁（系统提示 minimized），p12 如实标注。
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


def _c(tone):
    return {"green": P["green"], "orange": P["orange"], "blue": P["blue"],
            "teal": P["teal"], "faint": P["faint"]}.get(tone, P["green"])


def analogy(s, y, txt, x=None, w=None):
    """Windows 类比注记：统一放内容底部，灰字一行。"""
    text(s, x or M, y, w or CW, 0.26, "类比（仅帮助理解）：" + txt,
         size=10.0, color=P["faint"])


# ================================================================= 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["orange"])
    text(s, 1.05, 1.24, 10.0, 0.24, "LearningLinux · 第 01 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.58, 11.2, 0.92, "认识 Linux", size=50, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.2, 0.40, "内核、文件树与命令执行：概念先讲清，再动手",
         size=20, color=P["sub"])
    hairline(s, 3.30, 1.05, 10.9)
    trio = [("4", "节", "定义 → 文件系统 → 命令执行 → 权限"),
            ("26", "页", "含命令总表、五个坑、四个动手任务"),
            ("60", "分钟", "正文 45 分钟 + 动手 15 分钟")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.58, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.78,
          "这一讲不背命令。它只回答三个问题：Linux 是什么、文件怎么组织、"
          "一条命令为什么跑得起来。", size=14)
    text(s, 1.05, 6.24, 10.9, 0.24,
         "全部终端输出为本机真跑（Ubuntu 22.04.5 / kernel 6.6.95 / bash 5.1.16）",
         size=10.2, color=P["line"])
    text(s, 1.05, 6.52, 9.6, 0.24,
         "Windows 只作类比注记，帮助你定位概念，不作讲解主线。",
         size=10.2, color=P["line"])
    text(s, W - M - 1.2, 6.52, 1.2, 0.24, f"01 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ================================================================= 02 本讲路线
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：先定义，再逐层展开",
              "四节有依赖关系：不理解分层，后面所有报错都对不上号")
    secs = [("§1", "定义与分层", "p4–p6", "Linux 是什么、内核到底管什么", "green"),
            ("§2", "文件系统", "p7–p10", "一棵树、FHS、路径、文件类型", "blue"),
            ("§3", "命令执行", "p11–p15", "语法、帮助、fork/exec、内建、PATH", "orange"),
            ("§4", "权限与配置", "p16–p21", "x 位、脚本、报错分层、/etc、apt、环境变量", "teal")]
    x = M
    for num, name, pgno, desc, tone in secs:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.86, 1.22,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.10, 1.0, 0.24, num, size=10.5, color=_c(tone), bold=True)
        text(s, x + 1.90, y + 0.10, 0.80, 0.22, pgno, size=9.2, color=P["faint"],
             align=PP_ALIGN.RIGHT)
        text(s, x + 0.16, y + 0.42, 2.55, 0.30, name, size=13.0, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.78, 2.56, 0.42, desc, size=8.6, color=P["sub"])
        x += 3.06
    label(s, M, y + 1.42, "读法", "orange")
    for i, t in enumerate([
            "每节末尾有一页小结，只留结论，不复述过程。",
            "页脚的灰字是 Windows 类比，看不懂可以直接跳过，不影响后面。",
            "§3 和 §4 是本讲重心：面试问的、日常踩的坑，九成在这两节。"]):
        text(s, M, y + 1.72 + i * 0.34, CW, 0.28, "·  " + t, size=11.0, color=P["sub"])
    quote(s, M, y + 2.96, CW, 0.70,
          "顺序很重要：先知道“谁在说话”，再学命令。反过来学，永远是死记硬背。",
          size=12.6)
    analogy(s, y + 3.84, "本节结构与任何一本 Linux 教材一致：概念 → 组织 → 机制 → 约束。")
    foot(s, prs, "四节 = 四个层次：概念 → 组织 → 机制 → 约束")


# ================================================================= 03 十讲地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "前 7 讲让你能用，8–9 讲让你讲清为什么，第 10 讲缝成面试答案")
    rows = [("01", "认识 Linux：内核、文件树与命令执行", "← 现在"),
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
        text(s, M + 0.68, cy, 5.9, 0.32, name, size=12.4,
             color=P["ink"] if hi else P["sub"], bold=hi)
        if tag:
            text(s, M + 6.55, cy + 0.02, 1.3, 0.28, tag, size=10.6,
                 color=P["orange"], bold=True)
        cy += 0.40
    bx = 8.85
    for i, (t, d, tone) in enumerate([
            ("能用", "01–07 讲：配机器、写脚本、排日常故障", "green"),
            ("能讲清", "08–09 讲：为什么快、为什么卡、为什么跑不起来", "blue"),
            ("能答", "10 讲：四个入口的决策树 + 44 题映射", "orange")]):
        box(s, bx, y + 0.10 + i * 1.42, 4.15, 1.22, t, d, tone=tone, tsize=14, ssize=10.4)
    foot(s, prs, "01 讲是地基：后面每一讲的报错，都从这里的三层结构长出来")


# ================================================================= 04 定义
def p04(prs):
    s, y = pg(prs, "§1 定义", "Linux 是什么：先分清三个名词",
              "严格说 Linux 只是内核；你装的是发行版。这层区别是面试的第一道题")
    cols = [("内核 Kernel", "调度进程、管内存、读写磁盘、跑网络协议栈。一个常驻内存的二进制。", "green"),
            ("用户空间工具 GNU", "ls、grep、bash、gcc 都在这一层。内核不认命令名，只认系统调用。", "blue"),
            ("发行版 Distribution", "内核 + 工具 + 包管理 + 桌面 + 补丁策略。Ubuntu、Debian 都是它。", "orange")]
    x = M
    for t, d, tone in cols:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 3.86, 1.16,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.12, 3.54, 0.26, t, size=12.2, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.44, 3.54, 0.66, d, size=9.4, color=P["sub"])
        x += 3.98
    rows = [["名词", "准确含义", "你在哪儿碰到它"],
            ["Linux", "内核（kernel），一个程序", "/proc/version、dmesg、uname -r"],
            ["GNU/Linux", "内核 + GNU 用户空间", "严格意义的“操作系统”"],
            ["Ubuntu 22.04", "发行版，自带某个内核版本", "apt 源、版本号、支持周期"],
            ["shell / bash", "用户空间的普通程序", "你敲命令的那个界面"]]
    table(s, M, y + 1.24, CW, [2.2, 4.5, 5.38], rows, size=10.8, row_h=0.36)
    out_block(s, M, y + 3.14, 7.05, 1.10, [
        "$ uname -sr",
        "Linux 6.6.95.bck.4-rc6-amd64",
        "$ bash --version | head -1",
        "GNU bash, version 5.1.16(1)-release (x86_64-pc-linux-gnu)",
    ], size=8.6, label="本机实测：内核版本与 shell 版本是两回事")
    text(s, 7.85, y + 3.24, 4.25, 0.78,
         "内核版本由发行版决定、可单独升级；bash 版本与内核无关，换内核不会换 bash。",
         size=10.0, color=P["sub"])
    analogy(s, y + 4.36, "NT 内核 ≈ Linux 内核，Windows 11 ≈ 发行版，cmd.exe / PowerShell ≈ bash。")
    foot(s, prs, "说清“内核 / 发行版 / shell”三个词，就拿到了这一层的地图")


# ================================================================= 05 分层
def p05(prs):
    s, y = pg(prs, "§1 分层", "五层结构：报错来自哪一层，看它怎么说",
              "这一页是本讲最重要的一页。后面所有“跑不起来”，都在这五层里找位置")
    layers = [("应用 / 命令", "ls、grep、你的程序", "faint"),
              ("Shell", "bash：读你的字、拼参数、起子进程", "green"),
              ("系统调用接口", "open / read / fork / execve，约 350 个", "blue"),
              ("内核", "调度、内存、VFS、网络、驱动", "orange"),
              ("硬件", "CPU、内存、磁盘、网卡", "faint")]
    cy = y + 0.02
    for t, d, tone in layers:
        box(s, M, cy, 5.45, 0.70, t, d, tone=tone, tsize=11.6, ssize=9.0)
        cy += 0.76
    rows = [["报错长什么样", "谁在说", "该查哪一层"],
            ["command not found", "Shell", "第 2 层：PATH、有没有 ./"],
            ["syntax error near unexpected token", "Shell", "第 2 层：引号括号没闭合"],
            ["Permission denied", "内核", "第 4 层：x 位、属主"],
            ["No space left on device", "内核", "第 4 层：磁盘或 inode 满"],
            ["Killed（退出码 137）", "内核", "第 4 层：OOM（08 讲）"]]
    table(s, 6.35, y + 0.02, 6.35, [2.95, 1.05, 2.35], rows, size=9.2, row_h=0.56)
    quote(s, M, y + 3.86, CW, 0.62,
          "判据只有一条：报错开头写的是 bash: / sh: ，还是别的。写 bash: 就是 Shell 在跟你说话。",
          size=12.0)
    analogy(s, y + 4.52, "Windows 的“找不到文件”弹窗是资源管理器在说；"
                          "Linux 的 command not found 是 Shell 在说，位置不同。")
    foot(s, prs, "五层：应用 → Shell → 系统调用 → 内核 → 硬件；报错先定位层")


# ================================================================= 06 内核职责
def p06(prs):
    s, y = pg(prs, "§1 分层", "内核只管五件事，其余都是用户空间的事",
              "知道边界，就不会再问“为什么 Linux 没有回收站”“为什么没有注册表”")
    items = [("进程调度", "谁先跑、跑多久、几个核怎么分", "green"),
             ("内存管理", "虚拟地址、页表、换页、OOM", "green"),
             ("虚拟文件系统 VFS", "把 ext4 / xfs / proc 都变成“文件”", "blue"),
             ("网络协议栈", "socket、TCP/IP、netfilter", "blue"),
             ("设备驱动", "磁盘、网卡、串口、摄像头", "orange"),
             ("系统调用接口", "用户空间唯一能进来的门", "orange")]
    for i, (t, d, tone) in enumerate(items):
        cx = M + (i % 3) * 4.02
        cy = y + 0.04 + (i // 3) * 1.04
        box(s, cx, cy, 3.86, 0.90, t, d, tone=tone, tsize=11.8, ssize=9.0)
    label(s, M, y + 2.18, "内核不做什么（这些都在用户空间）", "orange")
    for i, t in enumerate([
            "不认命令名：没有“ls 这个命令”，只有 execve 一个可执行文件",
            "不认后缀名：.exe / .sh 对内核没有意义（只认可执行位与文件头魔数）",
            "不提供提示符、不管回收站、不记“最近打开的文件”",
            "不提供“服务”概念：systemd 是用户空间程序（06 讲）"]):
        text(s, M, y + 2.48 + i * 0.32, CW, 0.28, "·  " + t, size=10.8, color=P["sub"])
    quote(s, M, y + 3.90, CW, 0.66,
          "一句话：内核提供“机制”，用户空间决定“策略”。发行版之间的差异，八成在用户空间。",
          size=12.4)
    foot(s, prs, "内核五件事：调度、内存、VFS、网络、驱动。其余都是程序的事")


# ================================================================= 07 单根树
def p07(prs):
    s, y = pg(prs, "§2 文件系统", "文件系统只有一个根：/ 与“挂载”",
              "所有路径都从一个 / 出发；别的磁盘不是“另一个根”，而是接到树上的某个空目录")
    indent_tree(s, M, y + 0.06, [
        ("/", "根目录，唯一的起点", "green"),
        ("/home/user", "你的家目录（登录后默认在这）", "green"),
        ("/etc", "配置", "blue"),
        ("/var/log", "日志", "blue"),
        ("/mnt/data", "第二块盘挂在这（原本是空目录）", "orange"),
        ("/media/user/U盘", "外接盘自动挂在这", "orange"),
    ], row_h=0.44, name_w=2.35, size=11.2, desc_size=10.0)
    rx = 6.55
    label(s, rx, y + 0.02, "挂载（mount）就是三件事", "orange")
    for i, t in enumerate(["内核认出一个文件系统（ext4 / vfat / nfs）",
                           "把它接到树上某个已存在的空目录",
                           "从此那个目录的路径，就是那块盘的内容"]):
        text(s, rx, y + 0.34 + i * 0.50, 5.9, 0.44, "·  " + t, size=10.4, color=P["sub"])
    out_block(s, rx, y + 2.02, 5.85, 1.10, [
        "$ df -h /",
        "Filesystem  Size Used Avail Use% Mounted on",
        "/dev/vda1   40G  12G   26G  32% /",
    ], size=8.4, label="实测：-h 让人看得懂")
    quote(s, M, y + 3.34, CW, 0.70,
          "为什么坚持一棵树：备份只要一条路径、容器只要切一个目录、权限只要一套规则。"
          "盘符方案做不到这三点。", size=12.0)
    analogy(s, y + 4.22, "Windows 的 C:、D: 是各自独立的命名空间；Linux 把它们压成"
                          " /mnt/c、/mnt/d 这样的子目录，全系统只有一个命名空间。")
    foot(s, prs, "路径永远从 / 开始；新磁盘先找一个空目录，再挂上去")


# ================================================================= 08 FHS
def p08(prs):
    s, y = pg(prs, "§2 文件系统", "FHS：一棵树上，每层放什么是有规定的",
              "发行版之间的约定（Filesystem Hierarchy Standard）。不用背，先扫一遍")
    rows = [["路径", "放什么", "记住它的理由"],
            ["/bin  /usr/bin", "你天天敲的命令（ls、grep…）", "PATH 默认就在这；查命令先来"],
            ["/etc", "所有配置，全是纯文本", "改配置只来这一个地方"],
            ["/home/你", "文档、代码、下载", "你的东西只在这，备份就备它"],
            ["/var/log", "日志", "出问题第一个来的地方（07 讲）"],
            ["/tmp", "临时文件，重启清空", "谁都能写，所以有 sticky 位（02 讲）"],
            ["/opt", "厂商装的大软件", "MATLAB、Chrome 这类自带依赖的"],
            ["/dev", "设备也当文件", "串口 /dev/ttyUSB0、磁盘 /dev/vda"],
            ["/proc  /sys", "内核的实时状态", "cat 就能读，不用任何工具"],
            ["/mnt  /media", "挂载点", "外接盘、第二块盘接在这"],
            ["/lib", "动态库 .so", "程序启动找不到库就报错（09 讲）"],
            ["/boot", "内核与引导器", "空间满了会开不了机，别乱动"]]
    table(s, M, y + 0.02, CW, [2.35, 5.45, 4.28], rows, size=11.0, row_h=0.362,
          mono_cols=(0,))
    analogy(s, y + 4.44, "C:\\Windows\\System32 ≈ /usr/bin，%TEMP% ≈ /tmp，C:\\Users\\你 ≈ /home/你。")
    foot(s, prs, "先记三个：/etc 改配置、/var/log 看日志、/home 是你的地盘")


# ================================================================= 09 路径
def p09(prs):
    s, y = pg(prs, "§2 文件系统", "路径的四种写法与三条硬规则",
              "路径写错是新手最高频的错误，比记不住命令更常见")
    left = [("/home/user/notes.txt", "绝对路径：从 / 开始，在哪执行都指同一个文件"),
            ("notes.txt", "相对路径：相对当前工作目录（pwd 看）"),
            ("../log/app.log", ". 当前目录，.. 上一级"),
            ("~/notes.txt  /  cd -", "~ 是家目录；cd - 回到上一个目录")]
    cy = y + 0.06
    for p_, d in left:
        text(s, M, cy, 6.0, 0.26, p_, size=11.8, color=P["green"], bold=True, font=MONO)
        text(s, M, cy + 0.26, 6.0, 0.24, d, size=10.0, color=P["sub"])
        cy += 0.70
    rx = 6.95
    out_block(s, rx, y + 0.02, 5.35, 1.24, [
        "$ touch File.txt",
        "$ ls File.txt file.txt",
        "ls: cannot access 'file.txt': No such file or directory",
        "File.txt",
    ], size=8.6, label="实测：大小写敏感")
    out_block(s, rx, y + 1.42, 5.35, 0.90, [
        "$ cd My Docs",
        "cd: too many arguments",
        "$ cd \"My Docs\"     ← 空格要引号",
    ], size=8.6, label="实测：空格必须加引号", accent=P["orange"])
    text(s, rx, y + 2.42, 5.35, 0.24, "Windows 认为是一条路径，Linux 当成两个参数。",
         size=9.8, color=P["sub"])
    quote(s, M, y + 2.86, CW, 0.68,
          "三条规则：① 分隔符是正斜杠 / ② 区分大小写 ③ 含空格要引号。"
          "改掉这三条，一半的“文件不存在”会消失。", size=12.0)
    label(s, M, y + 3.68, "省力办法", "orange")
    text(s, M, y + 3.96, CW, 0.28,
         "别手打路径 —— TAB 补全会同时解决空格转义和大小写；连按两次 TAB 列出所有候选。",
         size=10.8, color=P["sub"])
    foot(s, prs, "正斜杠、大小写、空格引号；剩下的交给 TAB")


# ================================================================= 10 文件类型 + ls -l
def p10(prs):
    s, y = pg(prs, "§2 文件系统", "ls -l 的每一列：九个字符决定一切",
              "这条命令的输出是后面所有权限问题的入口，逐列拆开看")
    rows = [["第 1 位：类型", "权限九位", "硬链接", "属主", "属组", "大小", "时间", "名字"],
            ["-", "rwxr-xr-x", "1", "user", "user", "35", "Dec 14 23:07", "run.sh"]]
    table(s, M, y + 0.02, CW, [1.75, 1.95, 1.0, 0.95, 0.95, 0.85, 2.35, 2.28], rows,
          size=9.8, row_h=0.40, mono_cols=(0, 1, 2, 3, 4, 5, 6, 7),
          aligns=[PP_ALIGN.CENTER] * 8)
    label(s, M, y + 0.88, "第 1 位：文件类型（一个字符定生死）", "green")
    trows = [["字符", "-", "d", "l", "c", "b", "p", "s"],
             ["含义", "普通文件", "目录", "符号链接", "字符设备", "块设备", "管道", "socket"],
             ["例子", "run.sh", "/etc", "/bin 软链", "/dev/tty", "/dev/vda", "管道的产物", "socket 文件"]]
    table(s, M, y + 1.14, 7.42, [0.88] + [0.934] * 7, trows, size=8.8, row_h=0.44,
          aligns=[PP_ALIGN.CENTER] * 8)
    label(s, 8.10, y + 0.88, "后九位：三组 × 三位", "orange")
    for i, (g, d) in enumerate([("属主 u", "rwx：读写 + 能进/能执行"),
                                ("属组 g", "r-x：同组只读 + 执行"),
                                ("其他 o", "r-x：别人也只读 + 执行")]):
        text(s, 8.10, y + 1.14 + i * 0.52, 4.2, 0.24, g, size=10.8, color=P["ink"], bold=True)
        text(s, 8.10, y + 1.38 + i * 0.52, 4.2, 0.26, d, size=9.6, color=P["sub"])
    text(s, 8.10, y + 2.74, 4.2, 0.26, "目录的 rx 与文件的 rx 含义不同（02 讲展开）",
         size=9.4, color=P["faint"])
    out_block(s, M, y + 3.04, CW, 1.24, [
        "$ ls -li f.sh hard.sh link.sh",
        "393847 -rw-r--r-- 2 user user 0 Dec 14 23:07 f.sh",
        "393847 -rw-r--r-- 2 user user 0 Dec 14 23:07 hard.sh     ← 同一个 inode",
        "393848 lrwxrwxrwx 1 user user 4 Dec 14 23:07 link.sh -> f.sh  ← 自己的 inode",
    ], size=8.2, label="实测：-i 多打一列 inode，硬链接共用同一个")
    foot(s, prs, "第 1 位是类型，后九位是权限，中间那个数字是硬链接数（02 讲细讲）")

# ================================================================= 11 命令语法
def p11(prs):
    s, y = pg(prs, "§3 命令", "命令只有三段：命令、选项、参数",
              "以后看到再长的命令，都按这三段拆：干什么、怎么干、对谁干")
    text(s, M, y + 0.02, 8.0, 0.34, "ls -lh /var/log", size=17, color=P["green"],
         bold=True, font=MONO)
    seg = [("ls", "命令：干什么", 2.05, "green"),
           ("-lh", "选项：怎么干", 2.05, "orange"),
           ("/var/log", "参数：对谁干", 2.45, "blue")]
    x = M
    for t, d, w, tone in seg:
        box(s, x, y + 0.44, w, 0.88, t, d, tone=tone, tsize=15, ssize=10.0)
        x += w + 0.22
    label(s, M, y + 1.50, "选项的两种写法", "orange")
    rows = [["短选项", "长选项", "含义"],
            ["-l", "--format=long", "详细列表"],
            ["-h", "--human-readable", "大小按 K/M/G 显示"],
            ["-a", "--all", "连隐藏文件（. 开头）一起列"],
            ["-lh", "—", "短选项可合并，等价 -l -h"]]
    table(s, M, y + 1.76, 7.0, [1.35, 2.85, 2.8], rows, size=10.4, row_h=0.375,
          mono_cols=(0, 1))
    bx = 8.05
    label(s, bx, y + 0.02, "三条规矩", "green")
    for i, (t, d) in enumerate([
            ("顺序无所谓", "-lh 等于 -hl；但参数之间的顺序有意义"),
            ("-- 之后全是参数", "文件名本身以 - 开头时，用它断开"),
            ("大小写有别", "-a 与 -A 是两个不同的选项")]):
        text(s, bx, y + 0.30 + i * 0.86, 4.6, 0.24, t, size=10.8, color=P["ink"], bold=True)
        text(s, bx, y + 0.56 + i * 0.86, 4.6, 0.42, d, size=9.2, color=P["sub"])
    label(s, bx, y + 2.96, "再拆一条长的", "orange")
    text(s, bx, y + 3.22, 4.6, 0.24, "grep -rn --include='*.log' err /var/log",
         size=8.0, color=P["green"], bold=True, font=MONO)
    for i, t in enumerate(["grep 干什么 · -rn 怎么干 · /var/log 对谁干",
                           "--include 限定范围，引号里是要找的内容"]):
        text(s, bx, y + 3.50 + i * 0.28, 4.6, 0.26, "· " + t, size=9.0, color=P["sub"])
    quote(s, M, y + 3.90, 7.0, 0.56,
          "没有命令能违反这个结构。看不明白时，先找空格，把它切成三段。", size=11.4)
    foot(s, prs, "命令决定做什么，选项决定怎么做，参数决定对谁做")

# ================================================================= 12 帮助
def p12(prs):
    s, y = pg(prs, "§3 命令", "帮助是内置的：man、--help、TAB",
              "真正要背的只有一件事 —— 去哪查")
    blocks = [("man 手册", "最完整的说明书，分 8 节", [
        ("man ls", "第 1 节：命令"),
        ("man 5 passwd", "第 5 节：配置文件格式"),
        ("man 2 fork", "第 2 节：系统调用"),
        ("/ 关键词 + n", "进入后搜索、跳下一个")]),
        ("--help 与反查", "最快的一条，够看选项", [
            ("ls --help", "几乎所有命令都支持"),
            ("man -k 关键词", "不知道命令叫什么时反查"),
            ("type 命令", "内建还是外部（p14）"),
            ("apropos = man -k", "写法更短")])]
    x = M
    for t, d, rows_ in blocks:
        text(s, x, y + 0.02, 4.4, 0.28, t, size=13.6, color=P["green"], bold=True)
        text(s, x, y + 0.32, 4.4, 0.24, d, size=10.0, color=P["sub"])
        cy = y + 0.64
        for a, b in rows_:
            text(s, x, cy, 2.55, 0.26, a, size=10.0, color=P["ink"], bold=True, font=MONO)
            text(s, x + 2.62, cy, 2.05, 0.26, b, size=9.4, color=P["sub"])
            cy += 0.32
        x += 4.55
    label(s, 9.75, y + 0.02, "还有三个不花钱的", "orange")
    for i, (k, v) in enumerate([("TAB", "补全路径与命令，顺手纠大小写"),
                                ("Ctrl-R", "反向搜历史，敲过的不重敲"),
                                ("!!", "重复上一条；sudo !! 是救命技")]):
        text(s, 9.75, y + 0.30 + i * 0.58, 3.4, 0.26, k, size=11.2, color=P["orange"], bold=True)
        text(s, 9.75, y + 0.56 + i * 0.58, 3.3, 0.34, v, size=9.6, color=P["sub"])
    label(s, M, y + 1.98, "man 的八个分节：查编号比查内容重要", "green")
    secs = [("1", "命令"), ("2", "系统调用"), ("3", "库函数"),
            ("5", "文件格式"), ("7", "约定"), ("8", "管理命令")]
    x = M
    for num, nm in secs:
        box(s, x, y + 2.26, 1.92, 0.56, num + "  " + nm, None, tone="faint", tsize=10.0)
        x += 2.02
    rect(s, M, y + 3.00, CW, 0.60, fill=P["wash"])
    text(s, M + 0.20, y + 3.06, CW - 0.4, 0.48,
         "本机限制：这台云主机把 man 手册裁掉了，报错为 “This system has been minimized…”，"
         "所以本讲演示一律用 --help。你的机器上 man 正常。", size=10.0, color=P["sub"])
    quote(s, M, y + 3.74, CW, 0.58,
          "背命令是最低效的学 Linux 方式。会查 + 会看报错，比背 50 个选项有用。", size=11.8)
    foot(s, prs, "man 分节、--help 速查、TAB 补全、Ctrl-R 搜历史：四样够用一整年")

# ================================================================= 13 六步
def p13(prs):
    s, y = pg(prs, "§3 命令", "一条命令被执行，经过六步",
              "这是 08 讲的预告。现在只要看懂流程，08 讲会拆到系统调用级")
    chain(s, M, y + 0.02, CW, 0.96,
          [("① 读入一行", "终端交给 Shell"), ("② 分词", "切成命令/选项/参数"),
           ("③ 展开与别名", "通配符、变量、alias"), ("④ 定内建或路径", "查 PATH"),
           ("⑤ fork + exec", "复制自己，换成 ls"), ("⑥ wait", "取退出码")],
          gap=0.32, tone=("faint", "green", "green", "blue", "orange", "faint"),
          tsize=9.4, ssize=8.0)
    quote(s, M, y + 1.30, CW, 0.58,
          "第 ⑤ 步其实是两步：先 fork 复制一个自己，再 exec 把身体换成 ls。"
          "Windows 的 CreateProcess 合成一步。", size=11.4)
    label(s, M, y + 2.06, "为什么要拆成两步", "orange")
    for i, t in enumerate([
            "换身体之前可以改环境变量、开重定向、切目录（改的是子进程）",
            "所以 cd 必须是内建：外部程序改了 cwd，父进程不知道（p14）",
            "所以 > 重定向由 Shell 自己完成，不靠程序支持"]):
        text(s, M, y + 2.34 + i * 0.34, 6.1, 0.30, "·  " + t, size=9.6, color=P["sub"])
    label(s, 6.95, y + 2.06, "代价", "green")
    for i, t in enumerate(["fork 不免费：内存越大，复制页表越慢",
                           "所以有 posix_spawn / vfork / clone 抄近路",
                           "08 讲拆三题：fork 返回值、写时复制、僵尸"]):
        text(s, 6.95, y + 2.34 + i * 0.34, 5.6, 0.30, "·  " + t, size=9.6, color=P["sub"])
    out_block(s, M, y + 3.30, 6.65, 1.34, [
        "$ echo parent=$$",
        "parent=5583",
        "$ bash -c 'echo child=$$'",
        "child=5584",
        "$ echo parent again=$$",
        "parent again=5583",
    ], size=8.2, label="实测：子进程换了个 pid，父进程还是自己")
    text(s, 7.55, y + 3.38, 5.15, 0.96,
         "$$ 是当前 shell 的 pid。每执行一条外部命令就 fork 一次，"
         "跑完回收；内建命令（cd、type）不 fork，所以 pid 不变。", size=10.0,
         color=P["sub"])
    foot(s, prs, "六步里前四步都可能报错，报错前缀都在告诉你停在哪一步")

# ================================================================= 14 内建 vs 外部
def p14(prs):
    s, y = pg(prs, "§3 命令", "内建命令与外部程序：同名但不是同一个东西",
              "不明白这条，就会奇怪“为什么 sudo cd 不行”“为什么 echo 有时行为不一样”")
    rows = [["类别", "是什么", "例子", "改环境会影响 Shell 吗"],
            ["内建 builtin", "编在 bash 二进制里", "cd、type、export、source、echo", "会（同一进程）"],
            ["外部程序", "/usr/bin 下的一个文件", "ls、grep、cat、python3", "不会（子进程）"],
            ["函数 / 别名", "在 Shell 里定义的", "alias ll='ls -l'", "会"]]
    table(s, M, y + 0.02, CW, [1.75, 3.3, 4.0, 3.03], rows, size=10.4, row_h=0.42)
    label(s, M, y + 1.78, "为什么 cd 不能是外部程序", "orange")
    for i, t in enumerate([
            "cd 要改的是“当前进程的工作目录”，这是进程自己的属性",
            "外部程序跑在子进程里，它 cd 成功也只是子进程走了，Shell 还在原地",
            "所以 cd 只能是内建；同理 export、source、alias 都是内建"]):
        text(s, M, y + 2.06 + i * 0.34, 6.0, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, 6.95, y + 1.86, 5.35, 1.76, [
        "$ type -a ls",
        "ls is /usr/bin/ls",
        "ls is /bin/ls    ← /bin 是 → usr/bin 的软链",
        "$ type -a echo",
        "echo is a shell builtin",
        "echo is /usr/bin/echo",
        "$ type cd",
        "cd is a shell builtin",
    ], size=8.0, label="实测：同名命令可能有三份")
    quote(s, M, y + 3.74, CW, 0.58,
          "type 是排障第一命令：它告诉你“待会儿真正跑的到底是哪一个”。别名造成的怪事，九成靠它查出来。",
          size=11.4)
    analogy(s, y + 4.44, "Windows 的 dir 是 cmd 内建、没有 dir.exe，同一个道理。")
    foot(s, prs, "内建在同进程、外部在子进程；改环境只能靠内建")

# ================================================================= 15 PATH
def p15(prs):
    s, y = pg(prs, "§3 命令", "PATH：Shell 去哪儿找命令",
              "一个用冒号分隔的有序目录列表，从左到右，第一个命中就停")
    out_block(s, M, y + 0.02, 6.15, 1.36, [
        "$ echo $PATH | tr ':' '\\n'",
        "/home/user/.local/bin",
        "/usr/local/bin",
        "/usr/bin",
        "/bin",
        "（实际有十几条，这个顺序就是查找顺序）",
    ], size=8.2, label="实测：一条一条拆出来看")
    rx = 7.05
    label(s, rx, y + 0.02, "三个必须知道的性质", "green")
    for i, (t, d) in enumerate([
            ("有序", "从前到后，谁先出现用谁；前置一个目录就能“抢”命令"),
            ("当前目录不在里面", "./ 必须自己写；否则下载目录里的 ls 会被误执行"),
            ("可临时可永久", "export PATH=… 只对当前 shell；写进 ~/.bashrc 才持久")]):
        text(s, rx, y + 0.30 + i * 0.64, 5.3, 0.24, t, size=10.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.56 + i * 0.64, 5.3, 0.42, d, size=9.2, color=P["sub"])
    label(s, M, y + 1.50, "两种典型故障", "orange")
    out_block(s, M, y + 1.78, 6.15, 0.94, [
        "$ run.sh                ← 文件就在当前目录",
        "bash: run.sh: command not found",
        "            ↑ Shell 只去 PATH 里找，不找当前目录",
    ], size=8.2, label="故障一：忘了 ./", accent=P["orange"])
    out_block(s, M, y + 2.84, 6.15, 0.86, [
        "$ export PATH=/opt/ros/humble/bin:$PATH",
        "放前面优先命中；放后面可能被系统版顶掉",
    ], size=8.0, label="正确加一条 PATH", accent=P["teal"])
    out_block(s, M, y + 3.86, 6.15, 0.92, [
        "$ echo 'export PATH=/opt/bin:$PATH' >> ~/.bashrc",
        "临时 export 关掉终端就没了；写进 ~/.bashrc 才是永久",
    ], size=8.0, label="临时 vs 永久", accent=P["blue"])
    quote(s, rx, y + 2.30, 5.3, 1.04,
          "面试常问：为什么当前目录不在 PATH？因为 cd 到别人的目录随手敲 ls，"
          "跑的就是别人放的 ls。", size=10.4)
    foot(s, prs, "PATH 是有序白名单：不在名单里的，写全路径或加 ./")

# ================================================================= 16 权限
def p16(prs):
    s, y = pg(prs, "§4 权限", "权限九位：三组人、三种动作",
              "r=读、w=写、x=执行（对目录是“能进去”）。02 讲展开，这里只讲够用的部分")
    bits = ["-", "r", "w", "x", "r", "-", "x", "r", "-", "x"]
    bx = M
    for i, b in enumerate(bits):
        tone = P["faint"] if i == 0 else (P["green"] if b != "-" else P["line"])
        rect(s, bx, y + 0.02, 0.58, 0.46, fill=None, line=tone)
        text(s, bx, y + 0.05, 0.58, 0.40, b, size=13, color=tone,
             bold=True, font=MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        bx += 0.62
    text(s, M, y + 0.50, 0.58, 0.22, "类型", size=8.8, color=P["faint"], align=PP_ALIGN.CENTER)
    text(s, M + 0.62, y + 0.50, 1.84, 0.22, "属主 u（rwx）", size=8.8, color=P["faint"],
         align=PP_ALIGN.CENTER)
    text(s, M + 2.46, y + 0.50, 1.84, 0.22, "属组 g（r-x）", size=8.8, color=P["faint"],
         align=PP_ALIGN.CENTER)
    text(s, M + 4.30, y + 0.50, 1.84, 0.22, "其他 o（r-x）", size=8.8, color=P["faint"],
         align=PP_ALIGN.CENTER)
    label(s, 7.15, y + 0.02, "数字法：r=4 w=2 x=1，三位相加", "orange")
    text(s, 7.15, y + 0.28, 5.55, 0.46,
         "755 = 7(4+2+1) 5(4+0+1) 5(4+0+1)；644 = 6(4+2) 4 4。记不住就按“谁能读谁能写谁能执行”数一遍。",
         size=9.4, color=P["sub"])
    rows = [["八进制", "符号", "含义"],
            ["755", "rwxr-xr-x", "属主全权，其他人读+执行（可执行脚本、目录）"],
            ["644", "rw-r--r--", "属主读写，其他人只读（普通文件）"],
            ["600", "rw-------", "只有属主能读写（私钥必须这个）"],
            ["777", "rwxrwxrwx", "谁都能改 —— 生产上等于事故"]]
    table(s, M, y + 0.92, CW, [1.25, 2.0, 8.83], rows, size=10.0, row_h=0.375,
          mono_cols=(0, 1))
    out_block(s, M, y + 2.90, 5.95, 1.34, [
        "$ ls -l run.sh",
        "-rw-r--r-- 1 user user 35 Dec 14 23:07 run.sh",
        "$ ./run.sh",
        "bash: ./run.sh: Permission denied",
        "$ chmod +x run.sh && ./run.sh",
        "hello-from-script",
    ], size=8.2, label="实测：只差一个 x")
    text(s, 6.85, y + 2.94, 5.45, 0.26, "chmod 的两种写法", size=11.0, color=P["ink"], bold=True)
    for i, t in enumerate(["数字：chmod 755 run.sh（整组覆盖）",
                           "符号：chmod +x run.sh（只加一位，不动其他）",
                           "只加一位更安全：不会把别人的权限一起改掉"]):
        text(s, 6.85, y + 3.22 + i * 0.32, 5.45, 0.30, "·  " + t, size=9.6, color=P["sub"])
    text(s, 6.85, y + 4.22, 5.45, 0.26, "前后两次 ls -l 只差第 4 位：- → x",
         size=9.6, color=P["teal"], bold=True)
    foot(s, prs, "x 位决定“能不能执行”，与文件名、后缀完全无关")

# ================================================================= 17 脚本执行四法
def p17(prs):
    s, y = pg(prs, "§4 权限", "脚本的四种执行方式：变量留不留是关键区别",
              "同一份脚本，换个方式调用，结果可能不同。这是很多人踩过的坑")
    rows = [["写法", "谁在执行", "要 x 位吗", "脚本里设的变量，外面还在吗"],
            ["./v.sh", "内核按 shebang 起新 bash", "要", "不在（子进程）"],
            ["bash v.sh", "你起一个新 bash", "不要", "不在（子进程）"],
            ["source v.sh / . v.sh", "当前 bash 自己执行", "不要", "在（同一进程）"],
            ["sh v.sh", "用 sh 解释（不是 bash）", "不要", "不在；语法可能有差异"]]
    table(s, M, y + 0.02, CW, [3.35, 3.55, 1.55, 3.63], rows, size=10.0, row_h=0.46)
    label(s, M, y + 2.42, "shebang 是什么", "green")
    text(s, M, y + 2.68, 5.9, 0.24, "#!/bin/bash", size=11.6, color=P["green"],
         bold=True, font=MONO)
    for i, t in enumerate(["第一行 #! 后面写解释器路径，内核读它决定用谁执行",
                           "不写也能跑：bash 会自己兜底（实测 ./no.sh 输出 plain）",
                           "但 cron、容器等场景不一定兜底，所以别省"]):
        text(s, M, y + 2.96 + i * 0.32, 5.9, 0.28, "·  " + t, size=9.6, color=P["sub"])
    out_block(s, 6.85, y + 2.42, 5.45, 1.36, [
        "$ bash v.sh",
        "inner X=99",
        "after bash: X=          ← 空了",
        "$ source v.sh",
        "inner X=99",
        "after source: X=99      ← 留下了",
    ], size=8.0, label="实测：同一脚本，两种结果")
    quote(s, M, y + 4.02, CW, 0.58,
          "记住这一条：source 等于“把文件内容粘到当前 shell 里执行”，所以它能改你的环境变量。",
          size=11.6)
    foot(s, prs, "./ 靠 x 位，bash 靠解释器，source 靠同一进程；三者后果不同")

# ================================================================= 18 三层报错
def p18(prs):
    s, y = pg(prs, "§4 权限", "三种“跑不起来”，三层各说一句",
              "报错的第一个词就告诉你在哪一层。学会看前缀，比记住修法更值钱")
    tri = [("Shell 说：没找到", "bash: run.sh: command not found", "PATH 里没有，也没写 ./", "加 ./ 或写全路径", "blue"),
           ("内核说：权限不够", "bash: ./run.sh: Permission denied", "文件在，但没有 x 位", "chmod +x run.sh", "orange"),
           ("内核说：格式不对", "/bin/bash: ./win.sh: /bin/bash^M: bad interpreter", "CRLF 换行，解释器名带了 \\r", "dos2unix 或 sed -i 's/\\r$//'", "green")]
    x = M
    for t, err, why, fix, tone in tri:
        color = _c(tone)
        rect(s, x, y + 0.02, 3.86, 0.05, fill=color)
        text(s, x, y + 0.14, 3.86, 0.26, t, size=11.6, color=color, bold=True)
        text(s, x, y + 0.44, 3.72, 0.56, err, size=8.0, color=P["ink"], font=MONO)
        text(s, x, y + 1.08, 3.72, 0.26, "原因：" + why, size=9.2, color=P["sub"])
        text(s, x, y + 1.36, 3.72, 0.26, "修法：" + fix, size=9.2, color=P["teal"], bold=True)
        x += 4.06
    rows = [["报错里出现的词", "谁在说话", "先查什么"],
            ["command not found", "Shell", "有没有 ./；PATH 里有没有"],
            ["Permission denied", "内核", "x 位；属主与当前用户"],
            ["No such file or directory", "内核", "路径拼错、大小写、反斜杠"],
            ["bad interpreter", "内核 + 解释器", "shebang 那一行的 \\r"]]
    table(s, M, y + 1.86, CW, [4.0, 2.35, 5.73], rows, size=10.0, row_h=0.40,
          mono_cols=(0,))
    quote(s, M, y + 3.94, CW, 0.58,
          "两个“找不到”要分清：command not found 是 Shell 没找到名字，"
          "No such file 是内核没找到路径。", size=11.4)
    foot(s, prs, "看前缀：bash: 是 Shell 在说，其它多是内核在说（Killed 也是内核）")

# ================================================================= 19 /etc
def p19(prs):
    s, y = pg(prs, "§4 配置", "配置就是文本文件：/etc 与改配置的四步",
              "这是与“点界面改设置”最本质的不同：配置有版本、能 diff、能整台拷走")
    files = [("/etc/passwd", "有哪些用户"), ("/etc/fstab", "开机挂哪些盘"),
             ("/etc/ssh/sshd_config", "SSH 怎么登"), ("/etc/hosts", "本机名字表"),
             ("/etc/apt/sources.list", "软件从哪下"), ("/etc/sysctl.conf", "内核参数")]
    cy = y + 0.04
    for f, d in files:
        text(s, M, cy, 3.35, 0.24, f, size=9.8, color=P["green"], bold=True, font=MONO)
        text(s, M + 3.45, cy, 2.4, 0.24, d, size=9.4, color=P["sub"])
        cy += 0.38
    text(s, M, cy + 0.06, 5.9, 0.24, "全是纯文本，cat / vim 就能改；改之前先备份。",
         size=9.6, color=P["faint"])
    rx = 6.60
    label(s, rx, y + 0.02, "改配置的四步（02、06 讲会反复强调）", "orange")
    steps = [("① 先备份", "cp sshd_config sshd_config.bak"),
             ("② 改文本", "vim / nano，只改需要的那一行"),
             ("③ 验证语法", "sshd -t / nginx -t，多数服务自带自检"),
             ("④ 重载而非重启", "systemctl reload，不断现有连接")]
    for i, (t, cmd) in enumerate(steps):
        cy2 = y + 0.34 + i * 0.62
        rect(s, rx, cy2 + 0.04, 0.035, 0.34, fill=P["orange"] if i == 3 else P["green"])
        text(s, rx + 0.16, cy2, 2.0, 0.24, t, size=10.6, color=P["ink"], bold=True)
        text(s, rx + 0.16, cy2 + 0.24, 5.9, 0.24, cmd, size=8.8, color=P["sub"], font=MONO)
    quote(s, M, y + 2.94, CW, 0.64,
          "配置是文本，所以能进 git、能 code review、能一键复制到另一台机器。这是运维效率的来源。",
          size=11.6)
    analogy(s, y + 3.82, "注册表是二进制树，要用 regedit；Linux 把它换成了 /etc 下"
                          "几十个你随时能打开的文件。")
    foot(s, prs, "备份 → 改文本 → 验语法 → 重载；四步一步都不能跳")

# ================================================================= 20 apt
def p20(prs):
    s, y = pg(prs, "§4 配置", "包管理：为什么 Linux 不下载安装包",
              "统一的仓库，装、升、卸、查走同一条路；依赖自动解决")
    rows = [["你想干什么", "命令", "这一步在动什么"],
            ["装一个软件", "sudo apt install 包名", "查元数据 → 下 deb → 装依赖 → 配置"],
            ["软件从哪来", "cat /etc/apt/sources.list", "仓库地址清单"],
            ["刷新清单", "sudo apt update", "只更新“有哪些包”，不装任何东西"],
            ["升级已装的", "sudo apt upgrade", "按新清单升版本"],
            ["卸载", "sudo apt purge 包名", "连配置文件一起删（remove 会留）"],
            ["查装了哪些", "dpkg -l | wc -l", "本机实测 1281 个包"],
            ["这个文件属于谁", "dpkg -S /usr/bin/ls", "反查包名，排障常用"],
            ["它依赖什么", "apt depends 包名", "装之前先看清楚"]]
    table(s, M, y + 0.02, CW, [2.85, 4.15, 5.08], rows, size=10.0, row_h=0.40,
          mono_cols=(1,))
    label(s, M, y + 3.74, "两个容易混的点", "orange")
    text(s, M, y + 4.02, 5.9, 0.50,
         "update ≠ upgrade：前者只刷清单，后者才真升级。顺序不能反。", size=9.8,
         color=P["sub"])
    text(s, 6.9, y + 4.02, 5.5, 0.50,
         "别 sudo pip install：绕开包管理，会污染系统 Python。用 venv 关起来。", size=9.8,
         color=P["sub"])
    foot(s, prs, "apt 管“仓库里的包”，dpkg 管“本机装了什么”；一个对外、一个对内")

# ================================================================= 21 环境变量
def p21(prs):
    s, y = pg(prs, "§4 配置", "环境变量与身份：两个看不见但处处生效的东西",
              "08 讲会讲 fork 时环境怎么复制；这里先认清有哪些、怎么改、谁能改")
    label(s, M, y + 0.02, "五个天天用的环境变量", "green")
    rows = [["变量", "含义", "本机实测"],
            ["PATH", "去哪找命令", "/usr/bin:/bin:… 共十几条"],
            ["HOME", "家目录", "/home/user"],
            ["SHELL", "默认 shell", "/bin/bash"],
            ["LANG", "语言与编码", "en_US.UTF-8"],
            ["PS1", "提示符长什么样", "user@host:~$ "]]
    table(s, M, y + 0.28, 6.15, [1.10, 2.45, 2.60], rows, size=9.2, row_h=0.36,
          mono_cols=(0, 2))
    for i, t in enumerate(["export 只影响当前 shell 及其子进程",
                           "写进 ~/.bashrc 才对新开的 shell 生效",
                           "~/.bashrc 管交互 shell；~/.profile 管登录"]):
        text(s, M, y + 2.62 + i * 0.32, 6.15, 0.28, "·  " + t, size=9.4, color=P["sub"])
    rx = 7.00
    label(s, rx, y + 0.02, "身份：uid 决定一切", "orange")
    out_block(s, rx, y + 0.28, 5.30, 0.94, [
        "$ id",
        "uid=1234(user) gid=1234(user) groups=1234(user)",
    ], size=8.0, label="实测：本机 uid=1234，不是常见的 1000")
    for i, t in enumerate([
            "root 的 uid 是 0：权限判断只看 uid，不看名字",
            "sudo = 以 root 身份跑一条命令（02 讲讲 sudo 与 su）",
            "提示符拆解 user@host:cwd$ —— 谁、哪台、在哪目录"]):
        text(s, rx, y + 1.32 + i * 0.38, 5.30, 0.34, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.60, CW, 0.62,
          "环境变量是“进程出生时继承下来的一份副本”；所以你在子 shell 里改，父 shell 看不到。",
          size=11.4)
    foot(s, prs, "PATH 决定找得到，HOME 决定写哪，uid 决定允许不允许")

# ================================================================= 22 命令总表
def p22(prs):
    s, y = pg(prs, "小结", "本讲命令总表：18 条，够你把机器摸熟",
              "后面每一讲都会加几条，这张表会一直往后长")
    rows = [["命令", "干什么", "本讲用在哪"],
            ["pwd / cd / ls -l", "在哪、去哪、看有什么", "全篇"],
            ["ls -li", "多打一列 inode", "p10 硬链接"],
            ["cat / less", "看文件内容", "/etc 下那些配置"],
            ["touch / mkdir", "建文件、建目录", "动手任务"],
            ["cp / mv / rm", "复制、改名、删除（无回收站）", "p23 坑五"],
            ["chmod", "改权限九位", "p16、p17"],
            ["file", "看文件真实类型（不靠后缀）", "对照后缀思维"],
            ["type -a", "这条命令到底是哪个", "p14"],
            ["which / whereis", "命令在哪", "排 PATH 问题"],
            ["man / --help", "查说明书", "p12"],
            ["df -h / du -sh", "盘还剩多少、谁占的", "p7、07 讲"],
            ["mount / findmnt", "看挂载", "p7"],
            ["apt / dpkg", "装、查、卸包", "p20"],
            ["id / whoami", "我是谁", "p21"],
            ["ps / top / kill", "看进程、结束它", "05 讲预告"],
            ["echo $VAR / export", "看、设环境变量", "p21"],
            ["source / bash 脚本", "两种执行方式", "p17"]]
    table(s, M, y + 0.02, CW, [3.0, 5.1, 3.98], rows, size=9.2, row_h=0.245,
          mono_cols=(0,))
    foot(s, prs, "18 条命令覆盖了本讲全部内容；记不住就看这张表")


# ================================================================= 23 五个坑
def p23(prs):
    s, y = pg(prs, "踩坑", "五个坑，报错全部本机实测",
              "看到眼熟的就说明你已经踩过一次；没踩过的记住症状")
    rows = [["现象", "真实报错 / 表现", "原因与修法"],
            ["Windows 上写的脚本跑不动", "/bin/bash^M: bad interpreter", "CRLF 换行；dos2unix 或 sed -i 's/\\r$//'"],
            ["路径里有空格", "cd: too many arguments", "加引号：cd \"My Docs\""],
            ["明明有文件却说没有", "cannot access 'file.txt'", "大小写敏感；用 TAB 补全"],
            ["自己写的脚本说找不到", "run.sh: command not found", "当前目录不在 PATH；加 ./"],
            ["rm -rf 之后想找回来", "没有报错，也没有回收站", "删之前先 ls；重要目录先备份"]]
    table(s, M, y + 0.04, CW, [3.9, 4.3, 3.88], rows, size=10.6, row_h=0.60,
          mono_cols=(1,))
    label(s, M, y + 3.66, "第五条值得单独说一句", "orange")
    text(s, M, y + 3.94, CW, 0.54,
         "rm 做的是“把目录里那条名字映射抹掉”，没有中间站。别名 rm -i 或先 ls 一遍，"
         "是最便宜的安全带。", size=10.4, color=P["sub"])
    foot(s, prs, "四个坑来自旧习惯，一个来自没有回收站")


# ================================================================= 24 动手
def p24(prs):
    s, y = pg(prs, "动手", "四个任务，每个都能自己验对错",
              "不敲一遍，这一讲等于没上。全部做完约 15 分钟")
    tasks = [("画出这台机器的五层", "写出：内核版本、shell 版本、PATH 前三条、家目录、根文件系统设备",
              "能对上 uname -sr / bash --version / echo $PATH / df -h /"),
             ("制造并修好三种报错", "一份脚本：先不加 x 位跑、去掉 ./ 跑、改成 CRLF 再跑",
              "依次看到 Permission denied、command not found、bad interpreter"),
             ("证明 source 与 bash 的区别", "写 X=99 的脚本，分别用 bash 与 source 执行，每次 echo $X",
              "bash 之后为空，source 之后是 99"),
             ("用 type -a 找同名命令", "找两个同名但来源不同的命令，说清哪个是内建",
              "type -a ls / type -a echo：内置与路径并存")]
    cy = y + 0.02
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.6, 0.30, t, size=12.2, color=P["ink"], bold=True)
        text(s, 5.35, cy, 7.3, 0.34, d, size=10.0, color=P["sub"])
        text(s, M + 0.50, cy + 0.40, 11.5, 0.26, "自验：" + chk, size=9.4, color=P["teal"])
        cy += 1.08
    foot(s, prs, "四个任务都能一次做对，这一讲就过关了")


# ================================================================= 25 预期
def p25(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "把边界说清楚，你才知道下一讲该盯哪一块")
    cols = [("你现在会", "green", ["说清内核、发行版、shell 三者的区别",
                                "在一棵树上定位任何文件，看懂 ls -l 每一列",
                                "让脚本从“跑不动”变成“能跑”，并说清为什么",
                                "见报错先判断是 Shell 还是内核在说话"]),
            ("你还不会", "orange", ["改权限细节、加用户（02 讲）",
                                 "把日志筛出需要的几行（03 讲）",
                                 "看进程、杀进程（05 讲）",
                                 "让服务开机自启（06 讲）"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=14.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.60 + i * 0.48, 5.9, 0.30, "·  " + it, size=10.8, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.72, CW, 0.72,
          "隐性收获：以后看到报错，你会先问“哪一层说的、找的是谁”，而不是先去搜。",
          size=12.0)
    text(s, M, y + 3.62, CW, 0.52,
         "下一讲 02 文件、inode 与权限：为什么删了文件空间不释放、755 与 644 各给谁什么、"
         "以及能当场算出来的 umask。", size=11.0, color=P["sub"])
    foot(s, prs, "边界说清楚，下一讲才知道该盯哪一块")


# ================================================================= 26 尾页
def p26(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.24, 10.6, 0.24, "第 01 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.60, 10.8, 0.66, "定义清楚了，命令就不再是死记硬背", size=30,
         color=P["green"], bold=True)
    hairline(s, 3.50, 1.05, 10.9)
    text(s, 1.05, 3.72, 10.6, 0.30,
         "下一讲 02 文件、inode 与权限 —— 为什么删了文件，空间不释放", size=12.4,
         color=P["sub"])
    text(s, 1.05, 4.08, 10.6, 0.30,
         "再下一讲 03 管道与文本处理 —— grep / sed / awk，整门课最值钱的一讲", size=12.4,
         color=P["sub"])
    text(s, 1.05, 6.30, 10.0, 0.24,
         "终端输出为本机真跑；man 手册因系统 minimized 被裁，已在第 12 页标注",
         size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"{TOTAL} / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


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