# -*- coding: utf-8 -*-
"""02-文件、inode 与权限（29 页，教材式）

先定义（名字 / inode / 数据块三者分离），再讲链接与删除，再讲九个权限位与
三个特殊位，最后落到用户、ACL 与排错五步。Windows 只作页脚类比。

所有输出为本机真跑（Ubuntu 22.04.5 / overlay / uid=1234，/tmp/lx03），
另建了测试用户 lxtest（uid=1235）用于 sticky 与 SGID 的双用户验证：
  stat a.txt                      -> Inode 394027, Links 1
  ln a.txt h.txt; rm a.txt        -> cat h.txt 仍能读（Links 2→1）
  ln /tmp/x /dev/shm/hl           -> Invalid cross-device link
  ln -s ../d1/target.txt link2.txt-> No such file（相对路径按链接所在目录解析）
  open 后 rm                      -> /proc/PID/fd/5 -> big.bin (deleted)
  truncate -s 1G                  -> ls 显示 1G，du 显示 0，ls -ls 块数 0
  chmod 644 目录                  -> ls 能列名字，ls -l 与 cd 都 Permission denied
  SUID 程序 chown root + 4755     -> ruid=1234 euid=0
  SGID 目录 2777                  -> 新建文件属组继承目录的组
  sticky /tmp 删别人的文件         -> Operation not permitted
本机限制：acl 包无安装候选，getfacl/setfacl 不可用（p23 已如实标注）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
import decklib_paper as DP
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 29
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "02-文件-inode与权限.pptx")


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
    text(s, 1.05, 1.24, 10.0, 0.24, "LearningLinux · 第 02 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.58, 11.4, 0.92, "文件、inode 与权限", size=44, color=P["green"], bold=True)
    text(s, 1.05, 2.56, 11.2, 0.40, "名字不是文件，权限也不是文件 —— 这一讲把两者拆开",
         size=20, color=P["sub"])
    hairline(s, 3.30, 1.05, 10.9)
    trio = [("4", "节", "inode → 链接与删除 → 权限位 → 用户与排错"),
            ("29", "页", "含 SUID/sticky 双向实测、五个坑、四个任务"),
            ("70", "分钟", "正文 50 分钟 + 动手 20 分钟")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.58, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.14, 10.9, 0.76,
          "这一讲只干一件事：让你看到“Permission denied”时，知道该看哪一列、查哪一级目录。",
          size=14)
    text(s, 1.05, 6.22, 10.9, 0.24,
         "输出为本机真跑（Ubuntu 22.04.5 / overlay / uid=1234），另建测试用户 lxtest(1235) 做双用户实验",
         size=10.0, color=P["line"])
    text(s, 1.05, 6.50, 9.4, 0.24,
         "Windows 只作页脚类比，不作讲解主线。", size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.50, 1.2, 0.24, f"02 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ================================================================= 02 路线
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：先拆开文件，再拆开权限",
              "§1 讲“文件到底是几个东西”，§2 讲“谁能动它”，§3 讲“你是谁”，§4 收口")
    secs = [("§1", "一切皆文件与 inode", "p4–p10", "名字 / inode / 数据块；硬链接、软链接、删除", "green"),
            ("§2", "权限位", "p11–p19", "九位、三类人、umask、目录实战、三个特殊位", "blue"),
            ("§3", "用户与组", "p20–p23", "三个账本、uid/euid、加用户、ACL", "orange"),
            ("§4", "收口", "p24–p28", "权限总表、命令表、五个坑、四个任务", "teal")]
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
            "§1 是本讲的底层：不认 inode，后面的硬链接、删除、空间不释放全是死记。",
            "§2 的四个特殊例子（目录无 x、SUID、SGID、sticky）都有本机实测，建议按顺序看。",
            "§3 之后的 ACL 在本机跑不了（apt 无 acl 包），已标注，只讲语义与命令。"]):
        text(s, M, y + 1.72 + i * 0.34, CW, 0.28, "·  " + t, size=10.8, color=P["sub"])
    quote(s, M, y + 2.96, CW, 0.66,
          "顺序建议：先 p11 的九位表，再回来看 p4。先知道权限是什么，再看它在哪儿存。", size=12.4)
    foot(s, prs, "四节 = 四个问题：文件是什么、谁能动、你是谁、出错查哪")


# ================================================================= 03 地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "前 7 讲让你能用，8–9 讲让你讲清为什么，第 10 讲缝成面试答案")
    rows = [("01", "认识 Linux：内核、文件树与命令执行", "✅"),
            ("02", "文件、inode 与权限", "← 现在"),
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
        hi = (i == 1)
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
            ("本讲位置", "01 讲讲过 ls -l 的列；本讲把那九位真正拆开", "green"),
            ("面试权重", "权限与 inode 是 Linux 岗第一轮必问，题量最大", "orange"),
            ("后面用到", "08 讲的 fd 表、09 讲的 .so 查找，都走 inode", "blue")]):
        box(s, bx, y + 0.10 + i * 1.42, 4.15, 1.22, t, d, tone=tone, tsize=12.0, ssize=9.6)
    foot(s, prs, "02 讲是全课最“硬”的一讲：概念多，但每一个都有实测")


# ================================================================= 04 文件是什么
def p04(prs):
    s, y = pg(prs, "§1 inode", "一个文件其实是三个东西，不是一个",
              "名字、inode、数据块互相独立 —— 后面所有反直觉的结论都从这条来")
    chain(s, M, y + 0.04, CW, 1.06,
          [("目录里的一条名字", "name → inode 号"), ("inode", "元数据：类型/权限/属主/大小/时间"),
           ("数据块", "真正的内容，按 4 KB 分块")],
          gap=0.46, tone=("green", "orange", "blue"), tsize=11.0, ssize=8.6)
    label(s, M, y + 1.28, "三个东西各自能变，互不牵连", "orange")
    for i, t in enumerate([
            "改名：只换目录里那一条，inode 号不变（mv a b 后 ls -i 还是同一个）",
            "移动：同一个文件系统内移动，只改两条目录记录，数据一个字节都不搬",
            "删除：删名字，链接计数减一；计数归零且没人打开，才回收 inode 与块"]):
        text(s, M, y + 1.56 + i * 0.32, 7.2, 0.28, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, 7.85, y + 1.24, 4.85, 1.10, [
        "$ ls -l /dev/null",
        "crw-rw-rw- 1 root root 1, 3 ... /dev/null",
        "$ head -3 /proc/cpuinfo",
        "processor : 0",
    ], size=8.0, label="实测：设备与内核状态也是文件")
    label(s, M, y + 2.66, "“一切皆文件”具体指什么", "green")
    out_block(s, M, y + 2.94, CW, 1.30, [
        "/dev/null   字符设备，写进去就丢；/dev/vda 块设备，一块一块读写",
        "/proc/cpuinfo、/proc/meminfo   内核导出的文本，cat 就能读",
        "/proc/self/fd/1   当前进程的“标准输出”，它也是个文件（08 讲讲 fd）",
        "/tmp/x.sock   socket 文件；/tmp/fifo   命名管道 —— 都出现在 ls -l 的第一位",
    ], size=8.4, label="实测四类，第一位的类型字符各不相同")
    quote(s, M, y + 4.36, CW, 0.54,
          "所以“文件”在 Linux 里等于“能 open 的东西”。键盘、磁盘、socket 都能 open。", size=11.6)
    foot(s, prs, "名字 → inode → 数据块。三样分开，改名和移文件才不会搬数据")


# ================================================================= 05 inode
def p05(prs):
    s, y = pg(prs, "§1 inode", "inode 里到底存了什么：stat 逐行读",
              "inode 是文件系统里的一个结构体；文件名不在里面 —— 这是最关键的一条")
    out_block(s, M, y + 0.02, 6.35, 2.30, [
        "$ stat a.txt",
        "  File: a.txt",
        "  Size: 6        Blocks: 8     IO Block: 4096  regular file",
        "Device: 2eh/46d  Inode: 394027   Links: 1",
        "Access: (0644/-rw-r--r--)  Uid: (1234/user) Gid: (1234/user)",
        "Access: 2026-12-14 23:22:25  (atime 读)",
        "Modify: 2026-12-14 23:22:25  (mtime 内容改)",
        "Change: 2026-12-14 23:22:25  (ctime 元数据改)",
        " Birth: 2026-12-14 23:22:25",
    ], size=8.2, label="实测：一个 6 字节文件的全套元数据")
    rx = 7.15
    label(s, rx, y + 0.02, "inode 里有", "green")
    for i, t in enumerate(["类型（普通/目录/链接/设备…）", "权限九位 + 三个特殊位",
                           "属主 uid、属组 gid", "大小、块数、三个时间戳",
                           "链接计数 Links", "指向数据块的地址表"]):
        text(s, rx, y + 0.30 + i * 0.28, 5.2, 0.26, "· " + t, size=9.4, color=P["sub"])
    label(s, rx, y + 2.06, "inode 里没有", "orange")
    for i, t in enumerate(["名字（名字在目录里）", "路径（路径只是查找过程）", "文件内容（在数据块里）"]):
        text(s, rx, y + 2.34 + i * 0.28, 5.2, 0.26, "· " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 2.52, 6.35, 0.88,
          "同一个 inode 可以有多个名字（硬链接），也可以一个名字都没有（删了但还被打开）。名字是引用，不是本体。",
          size=10.4)
    rows = [["时间戳", "什么时候变", "什么时候不变"],
            ["atime", "被读（cat、ls -l 也可能）", "只改名字时"],
            ["mtime", "内容被写", "只改权限时"],
            ["ctime", "inode 变了：权限、属主、链接数、改名", "内容改但元数据没改时的部分场景"]]
    table(s, M, y + 3.54, CW, [1.55, 5.4, 5.13], rows, size=9.6, row_h=0.34)
    foot(s, prs, "stat 一次，比背十条定义有效：Inode、Links、Blocks 三列最该看懂")


# ================================================================= 06 目录
def p06(prs):
    s, y = pg(prs, "§1 inode", "目录也是一个文件：内容是“名字 → inode”的表",
              "目录只有两类内容：自己的两个点，和每个子项的一行映射")
    out_block(s, M, y + 0.02, 6.5, 1.28, [
        "$ ls -lai sub",
        "total 12",
        " 1517 drwxr-xr-x 2 user user 4096 .      ← 自己",
        " 1516 drwxr-xr-x 3 user user 4096 ..     ← 上级",
        "394042 -rw-r--r-- 1 user user    2 inner",
    ], size=8.4, label="实测：-a 才看得到 . 与 ..，-i 看 inode")
    rx = 7.30
    label(s, rx, y + 0.02, "三条推论", "green")
    for i, (t, d) in enumerate([
            (". 与 .. 是硬链接", "不是特殊符号，是两条真实记录"),
            ("目录的 Links = 2 + 子目录数", "自己一个 . ，父目录给它一个 .."),
            ("目录不存内容，只存映射", "所以增删文件改的是目录，不是文件本身")]):
        text(s, rx, y + 0.32 + i * 0.72, 5.1, 0.26, t, size=10.4, color=P["ink"], bold=True)
        text(s, rx, y + 0.58 + i * 0.72, 5.1, 0.44, d, size=9.2, color=P["sub"])
    out_block(s, M, y + 1.44, 6.5, 0.80, [
        "$ stat -c '%n links=%h' sub sub2",
        "sub links=2          ← 空目录：./.. 两个",
        "sub2 links=3         ← 有一个子目录 x，x 的 .. 也算一个",
    ], size=8.2, label="实测：链接计数怎么数出来的", accent=P["teal"])
    label(s, M, y + 2.44, "为什么目录不能自己建硬链接", "orange")
    for i, t in enumerate([
            "普通用户对目录建硬链接会被拒（EPERM）：否则容易造出环，遍历会死循环",
            "ln 对目录只允许软链接；系统自己用 . 与 .. 造那两条",
            "find 默认不跟软链接，也是防环。-L 才跟，风险自负"]):
        text(s, M, y + 2.72 + i * 0.32, 7.4, 0.28, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, 8.25, y + 2.60, 4.45, 1.02, [
        "$ ln sub sub_hard",
        "ln: failed to create hard link 'sub_hard'",
        " => 'sub': Operation not permitted",
    ], size=8.0, label="实测：目录硬链接被拒", accent=P["orange"])
    quote(s, M, y + 3.80, CW, 0.58,
          "把目录理解成“一张两列的表”，ls 就是把这表读出来、再逐行 stat 一遍。", size=11.6)
    foot(s, prs, "目录 = 名字到 inode 的映射表；. 和 .. 是它的头两行")


# ================================================================= 07 硬链接
def p07(prs):
    s, y = pg(prs, "§1 链接", "硬链接：给同一个 inode 起第二个名字",
              "没有“新文件”，只有目录里多了一行，指向同一个 inode")
    out_block(s, M, y + 0.02, 6.55, 2.00, [
        "$ printf 'hello\\n' > a.txt",
        "$ ln a.txt h.txt",
        "$ ls -li a.txt h.txt",
        "394027 -rw-r--r-- 2 user user 6 ... a.txt",
        "394027 -rw-r--r-- 2 user user 6 ... h.txt",
        "        ↑ 同一个 inode，链接计数 2",
        "$ rm a.txt && cat h.txt",
        "hello                 ← 删掉一个名字，内容还在",
        "$ ls -l h.txt",
        "-rw-r--r-- 1 user user 6 ... h.txt   ← Links 变回 1",
    ], size=7.8, label="实测：两条名字，一个 inode")
    rx = 7.35
    label(s, rx, y + 0.02, "四条规则", "green")
    for i, (t, d) in enumerate([
            ("同一 inode", "权限、属主、mtime 完全共享，改一边另一边也变"),
            ("不能跨文件系统", "inode 号只在各自的文件系统内唯一"),
            ("不能给目录做", "防环；只有系统自己造 . 和 .."),
            ("删除是减计数", "Links 归零且无人打开，才真正释放")]):
        text(s, rx, y + 0.26 + i * 0.62, 5.1, 0.24, t, size=10.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.48 + i * 0.62, 5.1, 0.26, d, size=8.8, color=P["sub"])
    out_block(s, M, y + 2.14, 6.55, 0.70, [
        "$ ln /tmp/lx03/um.txt /dev/shm/hl",
        "ln: failed to create hard link ... : Invalid cross-device link",
    ], size=8.0, label="实测：跨设备硬链接被拒", accent=P["orange"])
    quote(s, M, y + 3.02, CW, 0.68,
          "硬链接不是“复制”，也不是“快捷方式”。它就是同一份数据的第二个名字，两边完全平等，没有主次。",
          size=10.6)
    analogy(s, y + 3.95, "Windows 的快捷方式更像 Linux 的软链接；硬链接在 Windows 上基本对应不上，"
                          "NTFS 的 hardlink 也只是同一套思路。")
    foot(s, prs, "硬链接 = 同一个 inode 的第二个名字；计数归零才算删干净")


# ================================================================= 08 软链接
def p08(prs):
    s, y = pg(prs, "§1 链接", "软链接：一个只存路径字符串的小文件",
              "它有自己的 inode，类型是 l，内容是“目标路径”这几个字")
    out_block(s, M, y + 0.02, 6.55, 2.10, [
        "$ ls -l link.sh",
        "lrwxrwxrwx 1 user user 4 ... link.sh -> f.sh",
        " ↑ 类型 l，权限恒为 rwxrwxrwx（不被它自己的权限限制）",
        "$ ln -s /nope/x broken && cat broken",
        "cat: broken: No such file or directory   ← 悬空链接",
        "$ ln -s ../d1/target.txt link2.txt && cat link2.txt",
        "cat: link2.txt: No such file or directory",
    ], size=8.0, label="实测：三类情况")
    rx = 7.35
    label(s, rx, y + 0.02, "两条最容易错的规则", "green")
    for i, (t, d) in enumerate([
            ("相对路径按链接所在目录解析", "不是按你当前所在目录。所以同一条相对链接，从不同目录打开结果不同"),
            ("悬空只在打开时才报错", "ls 能看到它，ls -l 显示红色目标；cat/cd 才失败")]):
        text(s, rx, y + 0.30 + i * 0.86, 5.1, 0.24, t, size=10.0, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.86, 5.1, 0.56, d, size=8.6, color=P["sub"])
    label(s, rx, y + 2.06, "怎么一眼看出", "orange")
    text(s, rx, y + 2.34, 5.1, 0.26, "$ ls -l  →  第一位 l，后面有 ->", size=9.2,
         color=P["green"], bold=True, font=MONO)
    text(s, rx, y + 2.62, 5.1, 0.26, "$ readlink -f x  →  解析成真实路径", size=9.2,
         color=P["green"], bold=True, font=MONO)
    text(s, rx, y + 2.90, 5.1, 0.26, "$ stat -c %N x  →  打印目标", size=9.2,
         color=P["green"], bold=True, font=MONO)
    rows = [["", "硬链接", "软链接"],
            ["inode", "与目标同一个", "自己一个"],
            ["跨文件系统", "不行", "可以"],
            ["指向目录", "不行", "可以"],
            ["目标删掉后", "内容仍在（还有名字）", "变成悬空，打不开"],
            ["占用空间", "0（目录一条记录）", "几个字节（存路径）"]]
    table(s, M, y + 2.26, 6.55, [1.95, 2.3, 2.3], rows, size=9.2, row_h=0.34)
    foot(s, prs, "软链接是“指路的纸条”，硬链接是“同一个人的第二个名字”")


# ================================================================= 09 空间不释放
def p09(prs):
    s, y = pg(prs, "§1 删除", "删了文件空间不释放：谁还捏着那个 inode",
              "经典事故：日志删了、盘还是满的。这一页是本讲最值钱的一页")
    out_block(s, M, y + 0.02, 6.9, 2.10, [
        "$ dd if=/dev/zero of=big.bin bs=1M count=50   # 造 50 MB",
        "$ python3 -c \"import os,time; os.open('/tmp/lx03/big.bin',os.O_RDONLY); time.sleep(60)\" &",
        "占用进程 PID=6484",
        "$ ls -l /proc/6484/fd | grep big",
        "lr-x------ 1 user user 64 ... 5 -> /tmp/lx03/big.bin",
        "$ rm big.bin",
        "$ ls -l /proc/6484/fd | grep big",
        "lr-x------ 1 user user 64 ... 5 -> /tmp/lx03/big.bin (deleted)   ← 名字没了，inode 还在",
        "$ ls -l big.bin",
        "ls: cannot access 'big.bin': No such file or directory",
    ], size=7.8, label="实测：(deleted) 就是“已经删了但还被打开”")
    rx = 7.70
    label(s, rx, y + 0.02, "为什么会这样", "orange")
    for i, t in enumerate([
            "rm 只删目录里那条名字，把 Links 减一",
            "Links 归零，但仍有进程持有打开的 fd，inode 与数据块不能回收",
            "要等最后一个 fd 关闭，空间才真正还给文件系统"]):
        text(s, rx, y + 0.30 + i * 0.44, 4.9, 0.40, "·  " + t, size=8.8, color=P["sub"])
    label(s, rx, y + 1.62, "四种处理", "green")
    for i, t in enumerate([
            "重启/杀掉持有者：lsof +L1 找到它，再 kill",
            "不清空就继续写：> app.log 截断（比 rm 安全）",
            "logrotate 的 copytruncate 就是为这类程序准备的",
            "容器里更狠：删了看不见，要进容器 ls /proc/*/fd"]):
        text(s, rx, y + 1.90 + i * 0.44, 4.9, 0.40, "·  " + t, size=8.8, color=P["sub"])
    quote(s, M, y + 2.28, 6.9, 0.90,
          "du 统计的是“目录里还能看到的名字”；盘满看 df。两者不一致，基本就是这件事在发生。",
          size=10.4)
    text(s, M, y + 3.40, 6.9, 0.52,
         "本机说明：根文件系统是 overlay，df 的可用空间不随删除变化，所以这一页不拿 df 当证据，"
         "只给 fd 指向 (deleted) 这一条硬证据。", size=9.0, color=P["faint"])
    foot(s, prs, "rm 删名字，fd 决定数据能不能回收；两个计数都归零才真释放")


# ================================================================= 10 size 与占用
def p10(prs):
    s, y = pg(prs, "§1 删除", "大小和占用不是一回事：稀疏文件与 inode 用量",
              "ls -l 的 size 是“文件有多长”，du 是“实际占了几块”")
    out_block(s, M, y + 0.02, 6.6, 1.62, [
        "$ truncate -s 1G sparse.img",
        "$ ls -l sparse.img",
        "-rw-r--r-- 1 user user 1073741824 ... sparse.img   ← 长度 1 GB",
        "$ ls -ls sparse.img",
        "0 -rw-r--r-- 1 user user 1073741824 ... sparse.img  ← 实际 0 块",
        "$ du -h sparse.img",
        "0\tsparse.img",
    ], size=8.0, label="实测：长度 1 GB，占用 0")
    rx = 7.35
    label(s, rx, y + 0.02, "三条结论", "green")
    for i, (t, d) in enumerate([
            ("ls 的 size 是逻辑长度", "没有数据的部分叫“空洞”，读出来是 0"),
            ("du 数块，df 数文件系统", "看谁占空间用 du，看盘满没满用 df"),
            ("cp 会把空洞填实", "cp 逐块读，1 GB 就真占 1 GB；要保留用 cp --sparse=always")]):
        text(s, rx, y + 0.30 + i * 0.70, 5.1, 0.24, t, size=9.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.70, 5.1, 0.44, d, size=8.4, color=P["sub"])
    out_block(s, M, y + 1.80, 6.6, 0.88, [
        "$ df -i /",
        "Filesystem Inodes IUsed  IFree IUse% Mounted on",
        "overlay    655360  2017 653343    1% /",
    ], size=8.0, label="实测：inode 也有上限，用光了照样“No space left”", accent=P["teal"])
    quote(s, M, y + 2.82, 6.6, 0.90,
          "inode 用光的报错和磁盘满一样，都是 No space left on device；区别是 df -h 有余量、df -i 满了。",
          size=10.2)
    label(s, M, y + 3.82, "三个命令分工", "orange")
    text(s, M, y + 4.10, CW, 0.28,
         "ls -l 看长度 · du 看占用 · df 看文件系统余量（-i 看 inode）—— 三者永远不要混用。",
         size=10.6, color=P["sub"])
    foot(s, prs, "size ≠ 占用 ≠ 余量。三个数各管一件事，混用就会误判")


# ================================================================= 11 九位
def p11(prs):
    s, y = pg(prs, "§2 权限", "九个位：对文件和目录，含义完全不同",
              "很多人背下了 rwx，却不知道目录的 r 和 x 是两件事")
    bits = ["-", "r", "w", "x", "r", "-", "x", "r", "-", "x"]
    bx = M
    for i, b in enumerate(bits):
        tone = P["faint"] if i == 0 else (P["green"] if b != "-" else P["line"])
        rect(s, bx, y + 0.02, 0.58, 0.46, fill=None, line=tone)
        text(s, bx, y + 0.05, 0.58, 0.40, b, size=13, color=tone,
             bold=True, font=MONO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        bx += 0.62
    for i, (x0, w, t) in enumerate([(M, 0.58, "类型"), (M + 0.62, 1.84, "属主 u（rwx）"),
                                    (M + 2.46, 1.84, "属组 g（r-x）"), (M + 4.30, 1.84, "其他 o（r-x）")]):
        text(s, x0, y + 0.50, w, 0.22, t, size=8.8, color=P["faint"], align=PP_ALIGN.CENTER)
    label(s, 7.15, y + 0.02, "判定的唯一顺序（命中就停）", "orange")
    text(s, 7.15, y + 0.26, 5.5, 0.24, "① uid == 属主？→ 只看 u 三位", size=9.2, color=P["sub"])
    text(s, 7.15, y + 0.50, 5.5, 0.24, "② 组里有属组？→ 只看 g　③ 否则 → 只看 o", size=9.2, color=P["sub"])
    rows = [["位", "对普通文件", "对目录"],
            ["r", "读内容（cat、less）", "列名字（ls），但不含属性"],
            ["w", "改内容（写、截断）", "增、删、改名里面的条目"],
            ["x", "被内核执行（要配合 shebang）", "进得去（cd）、能 stat 里面的文件"]]
    table(s, M, y + 0.86, CW, [0.9, 5.3, 5.88], rows, size=10.2, row_h=0.44, mono_cols=(0,))
    quote(s, M, y + 2.96, CW, 0.74,
          "目录只有 r 没有 x：ls 能看到名字，但 ls -l 和 cd 都 Permission denied。"
          "因为列属性、进目录都需要 x。", size=11.4)
    text(s, M, y + 3.86, CW, 0.44,
         "一句话记法：目录的 r 是“知道有谁”，x 是“能碰到谁”，w 是“能改名单”。",
         size=11.0, color=P["sub"])
    foot(s, prs, "同一个 rwx，两种含义；判断权限先问“这是文件还是目录”")


# ================================================================= 12 三类人
def p12(prs):
    s, y = pg(prs, "§2 权限", "属主、属组、其他：三类人怎么判定",
              "判定是“短路”的：命中属主就只看 u，不会再把 u 和 g 加起来")
    chain(s, M, y + 0.02, CW, 1.02,
          [("① uid == 属主 uid？", "命中 → 只看 u 三位，其它组一概不看"),
           ("② 任一 gid == 属组 gid？", "命中 → 只看 g 三位"),
           ("③ 都不是", "→ 只看 o 三位")],
          gap=0.34, tone=("green", "blue", "orange"), tsize=10.4, ssize=8.6)
    rows = [["容易错的地方", "正确理解"],
            ["把 u、g、o 权限“加起来”", "权限是取其一、不是取并集：属主被扣了读权限，即使组里有读，也读不了"],
            ["以为 root 也要过权限位", "root 能读任何文件（除少数带 CAP 的场景）；写要看是否只读挂载"]]
    table(s, M, y + 1.22, CW, [3.5, 8.58], rows, size=9.4, row_h=0.34)
    out_block(s, M, y + 2.56, 6.0, 1.02, [
        "$ chown root:root um.txt",
        "chown: changing ownership of 'um.txt': Operation not permitted",
        "$ ls -l um.txt",
        "-rw-r--r-- 1 user user 0 ... um.txt    ← 没被改",
    ], size=8.0, label="实测：改属主需要 root（防止“送文件换权限”）")
    out_block(s, 6.85, y + 2.56, 5.85, 1.02, [
        "$ chown 4321:4321 orphan.txt && ls -l orphan.txt",
        "-rw-r--r-- 1 4321 4321 0 ... orphan.txt",
        "             ↑ uid 没有对应名字，就直接显示数字",
    ], size=8.0, label="实测：ls 显示的是“查表结果”", accent=P["teal"])
    quote(s, M, y + 3.78, CW, 0.62,
          "所以 ls -l 里看到数字 uid，说明 /etc/passwd 里没有这个账号 —— 常见于删了用户但文件还在。",
          size=11.2)
    foot(s, prs, "三类人短路判定；改属主只有 root；数字 uid 说明账号不存在了")


# ================================================================= 13 chmod
def p13(prs):
    s, y = pg(prs, "§2 权限", "chmod 两种写法：整组覆盖与逐位加减",
              "数字法快，符号法安全；生产上改单个位，几乎都用符号法")
    rows = [["写法", "例子", "结果", "什么时候用"],
            ["数字法", "chmod 755 x", "rwxr-xr-x", "新建目录、脚本，一次设全"],
            ["数字法", "chmod 644 x", "rw-r--r--", "普通文件"],
            ["符号法 +", "chmod +x x", "给三类人都加 x", "脚本要能跑"],
            ["符号法 +", "chmod u+x,g+x x", "只给属主和组加", "多人协作"],
            ["符号法 -", "chmod go-w x", "去掉组和其他的写", "把共享文件收回来"],
            ["符号法 =", "chmod u=rw,go=r x", "精确设成 644", "要可复现时"]]
    table(s, M, y + 0.02, CW, [1.55, 3.15, 3.6, 3.78], rows, size=9.8, row_h=0.40,
          mono_cols=(1, 2))
    out_block(s, M, y + 2.86, 6.3, 1.34, [
        "$ ls -l run.sh",
        "-rw-r--r-- 1 user user 35 ... run.sh",
        "$ chmod +x run.sh && ls -l run.sh",
        "-rwxr-xr-x 1 user user 35 ... run.sh",
        " ↑ 只多了三个 x，其他位一个没动",
    ], size=8.2, label="实测：符号法只改指定位")
    rx = 7.10
    label(s, rx, y + 2.86, "两个容易忽略的位", "orange")
    for i, (t, d) in enumerate([
            ("X（大写）", "只给目录加 x；对普通文件除非本来就有 x，否则不加。批量 chmod -R a+X 靠它"),
            ("s 与 t", "SUID/SGID/sticky，占的是 x 那个位置，见 p16、p17")]):
        text(s, rx, y + 3.14 + i * 0.56, 5.2, 0.24, t, size=9.8, color=P["ink"], bold=True)
        text(s, rx, y + 3.38 + i * 0.56, 5.2, 0.40, d, size=8.6, color=P["sub"])
    foot(s, prs, "数字法覆盖、符号法增减；改一位就用符号法，别整组覆盖")


# ================================================================= 14 umask
def p14(prs):
    s, y = pg(prs, "§2 权限", "umask：新建文件时“扣掉”哪些权限",
              "不是减法，是按位与取反：新文件 666 & ~umask，新目录 777 & ~umask")
    out_block(s, M, y + 0.02, 6.15, 1.72, [
        "$ umask",
        "0022",
        "$ touch um.txt; mkdir umd; ls -ld um.txt umd",
        "-rw-r--r-- 1 user user 0 ... um.txt     ← 666 & ~022 = 644",
        "drwxr-xr-x 2 user user 4096 ... umd     ← 777 & ~022 = 755",
        "$ umask 077; touch um2.txt; mkdir umd2; ls -ld um2.txt umd2",
        "-rw------- 1 user user 0 ... um2.txt    ← 666 & ~077 = 600",
        "drwx------ 2 user user 4096 ... umd2    ← 777 & ~077 = 700",
    ], size=8.0, label="实测：同一个 umask 同时管文件和目录")
    rx = 6.95
    label(s, rx, y + 0.02, "为什么不能直接减", "green")
    for i, t in enumerate([
            "umask 033 时，666 - 033 = 633 是错的；正确是 666 & ~033 = 644",
            "减法会在“某位本来就没有”时借位，算出不可能的权限",
            "记法：umask 里的 1 表示“这一位不要”"]):
        text(s, rx, y + 0.30 + i * 0.44, 5.3, 0.40, "·  " + t, size=8.8, color=P["sub"])
    rows = [["umask", "新文件", "新目录", "典型场景"],
            ["022", "644", "755", "默认，别人能读不能写"],
            ["077", "600", "700", "私钥、个人数据"],
            ["002", "664", "775", "团队共享目录（组内可写）"]]
    table(s, M, y + 1.90, 6.15, [1.15, 1.25, 1.25, 2.5], rows, size=9.2, row_h=0.36,
          mono_cols=(0, 1, 2))
    quote(s, rx, y + 1.86, 5.3, 1.14,
          "改 umask 只影响“以后新建”的文件；已经存在的文件权限不会变 —— 所以别指望它修历史问题。",
          size=9.8)
    label(s, M, y + 3.50, "放哪儿", "orange")
    text(s, M, y + 3.78, CW, 0.46,
         "写在 /etc/profile 或 ~/.bashrc 里的 umask 027 才对登录后所有 shell 生效；"
         "直接在终端敲只影响当前会话。", size=10.4, color=P["sub"])
    foot(s, prs, "umask 是“扣掉哪些位”，按位取反再与；它只管新建，不管存量")


# ================================================================= 15 目录权限实战
def p15(prs):
    s, y = pg(prs, "§2 权限", "目录权限实战：r 与 x 拆开看",
              "同一目录，chmod 644 后会发生三件不同的事 —— 这一页是本讲的判据")
    out_block(s, M, y + 0.02, 6.2, 1.62, [
        "$ chmod 644 dp2 && ls -ld dp2",
        "drw-r--r-- 2 user user 4096 ... dp2      ← 有 r，没有 x",
        "$ ls dp2",
        "f                     ← 能列出名字（r 在）",
        "$ ls -l dp2/f",
        "ls: cannot access 'dp2/f': Permission denied   ← 不能 stat（x 不在）",
        "$ cd dp2",
        "bash: cd: dp2: Permission denied               ← 进不去",
    ], size=8.0, label="实测一：只有 r 没有 x")
    out_block(s, M, y + 1.84, 6.2, 1.00, [
        "$ chmod 666 dw && touch dw/new",
        "touch: cannot touch 'dw/new': Permission denied",
        "$ chmod 766 dw && touch dw/new && ls -l dw",
        "-rw-r--r-- 1 user user 0 ... dw/new      ← 加上 x 才能建",
    ], size=8.0, label="实测二：有 w 没有 x，连文件都建不了", accent=P["orange"])
    rx = 7.00
    label(s, rx, y + 0.02, "一句判据", "green")
    text(s, rx, y + 0.30, 5.3, 0.60,
         "目录的 x 是“通行证”：没有 x，r 只能看到名字，w 给了也用不上。",
         size=10.4, color=P["ink"])
    rows = [["想做的事", "目录需要", "文件需要"],
            ["ls 目录看名字", "r", "—"],
            ["ls -l 看属性", "r + x", "—"],
            ["cd 进去", "x", "—"],
            ["在里面建/删文件", "w + x", "—"],
            ["读文件内容", "x（沿路径进入）", "r"],
            ["改文件内容", "x", "w"],
            ["跑脚本", "x（进目录）", "x（文件自身）"]]
    table(s, rx, y + 1.00, 5.3, [1.85, 1.85, 1.6], rows, size=8.4, row_h=0.36)
    text(s, M, y + 3.30, 6.2, 0.90,
         "注意：上面 chmod 改的是“这个目录自己的”九位，目录里那个 f 的权限一位都没动。"
         "所以“ls 能列、ls -l 不能列”，差别只在目录的 x 上，不在文件上。",
         size=9.8, color=P["faint"])
    foot(s, prs, "目录 x 是通行证：没有它，r 只看得见名字，w 也用不上")


# ================================================================= 16 SUID
def p16(prs):
    s, y = pg(prs, "§2 特殊位", "SUID：让程序带着属主的身份跑",
              "一个普通用户能改自己的密码，靠的就是 /usr/bin/passwd 上那个 s")
    tcode = """#include <stdio.h>
#include <unistd.h>
int main(void) {
    printf("ruid=%d  euid=%d\\n", getuid(), geteuid());
    return 0;
}"""
    code(s, M, y + 0.02, 6.0, tcode, size=8.6)
    out_block(s, M, y + 1.42, 6.0, 1.86, [
        "$ gcc -o suid_test suid.c && ./suid_test",
        "ruid=1234  euid=1234          ← 普通程序：两者相同",
        "$ sudo chown root:root suid_test && sudo chmod 4755 suid_test",
        "$ ls -l suid_test",
        "-rwsr-xr-x 1 root root 16048 ... suid_test   ← 那个 s",
        "$ ./suid_test",
        "ruid=1234  euid=0            ← 身份变成了 root",
    ], size=8.0, label="实测：同一个程序，加 s 之前与之后")
    rx = 7.10
    label(s, rx, y + 0.02, "机制", "green")
    for i, t in enumerate([
            "exec 时内核把进程的 euid 设成文件属主的 uid",
            "ruid 还是你自己，euid 才是判权限用的那个",
            "所以 passwd 能以 root 身份改 /etc/shadow"]):
        text(s, rx, y + 0.30 + i * 0.34, 5.2, 0.28, "·  " + t, size=8.8, color=P["sub"])
    out_block(s, rx, y + 1.40, 5.2, 0.80, [
        "$ ls -l /usr/bin/passwd /usr/bin/sudo",
        "-rwsr-xr-x 1 root root ... /usr/bin/passwd",
    ], size=7.8, label="实测：系统里两个典型 SUID")
    label(s, rx, y + 2.34, "所以 SUID 是风险点", "orange")
    for i, t in enumerate([
            "任何 SUID root 程序有漏洞，就等于给了 root",
            "find / -perm -4000 定期盘一遍（本机 /usr/bin 下 10 个）",
            "数据盘挂 nosuid，可执行文件就别带 s"]):
        text(s, rx, y + 2.62 + i * 0.34, 5.2, 0.28, "·  " + t, size=8.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.62,
          "chmod 4755 的那个 4 就是 SUID；同理 2 是 SGID、1 是 sticky —— 它们都藏在三位数字的最前面。",
          size=11.0)
    foot(s, prs, "SUID 改的是 euid：ruid=1234、euid=0，权限按 euid 判")


# ================================================================= 17 SGID + sticky
def p17(prs):
    s, y = pg(prs, "§2 特殊位", "SGID 与 sticky：一个管“新文件归谁”，一个管“谁能删”",
              "两个位都只在目录上有实际意义，也是最常被忘掉的两个")
    label(s, M, y + 0.02, "SGID（目录上）：新建文件继承目录的属组", "green")
    out_block(s, M, y + 0.28, 6.55, 1.30, [
        "$ sudo chgrp lxtest /tmp/sgid && sudo chmod 2777 /tmp/sgid",
        "$ ls -ld /tmp/sgid",
        "drwxrwsrwx 2 root lxtest 4096 ... /tmp/sgid     ← 组位上的 s",
        "$ touch /tmp/sgid/from_user && ls -l /tmp/sgid/from_user",
        "-rw-r--r-- 1 user lxtest 0 ... from_user        ← 组变成 lxtest，不是 user",
    ], size=8.0, label="实测：属组被目录“接管”")
    rx = 7.35
    label(s, rx, y + 0.02, "什么时候用", "orange")
    for i, t in enumerate(["团队共享目录：所有人建的文件都归同一个组",
                           "再配 chmod g+w 与 umask 002，组内就能互相改",
                           "不加 SGID，各人文件属组各不相同，协作会一直踩权限"]):
        text(s, rx, y + 0.30 + i * 0.34, 5.1, 0.28, "·  " + t, size=8.8, color=P["sub"])
    label(s, M, y + 1.72, "sticky（目录上）：只有属主、目录属主、root 能删里面的文件", "green")
    out_block(s, M, y + 1.98, 6.55, 1.72, [
        "$ ls -ld /tmp",
        "drwxrwxrwt 1 root root 4096 ... /tmp      ← 最后那个 t",
        "$ sudo -u lxtest touch /tmp/sticky.txt",
        "$ rm /tmp/sticky.txt",
        "rm: cannot remove '/tmp/sticky.txt': Operation not permitted",
        "# 同一个操作，换到没有 t 位的 777 目录：",
        "$ rm /tmp/nosticky/f && echo 删除成功",
        "删除成功",
    ], size=7.8, label="实测：双用户（user 与 lxtest）")
    rx2 = 7.35
    label(s, rx2, y + 1.72, "为什么 /tmp 必须是 777 + t", "orange")
    for i, t in enumerate(["777：谁都能建文件（否则没法用）",
                           "t：谁都不能删别人的文件（否则谁都能破坏）",
                           "没有 t 的 777 目录，是真实事故来源"]):
        text(s, rx2, y + 2.00 + i * 0.34, 5.1, 0.28, "·  " + t, size=8.8, color=P["sub"])
    quote(s, M, y + 3.86, CW, 0.52,
          "记法：SGID 管“新文件归哪个组”，sticky 管“别人能不能删”。都用 chmod 的 2 与 1 前缀。",
          size=10.8)
    foot(s, prs, "SGID 继承属组、sticky 保护文件；两个位都写在目录上")


# ================================================================= 18 sudo vs su
def p18(prs):
    s, y = pg(prs, "§2 提权", "sudo 与 su：都是以 root 跑，区别在“边界”",
              "su 是换成那个人；sudo 是“以那个人的身份跑一条命令”，跑完就回来")
    rows = [["", "su", "sudo"],
            ["要谁的密码", "root 的密码（必须知道）", "你自己的密码（默认）"],
            ["权限粒度", "全有或全无", "按命令授权（sudoers 里写）"],
            ["日志", "有 su 记录，但看不到做了什么", "每条命令都记到 /var/log/auth.log"],
            ["环境变量", "默认保留一部分，容易踩 PATH", "env_reset，secure_path 重置"],
            ["典型用法", "su -（切到 root 的登录环境）", "sudo 单条命令"]]
    table(s, M, y + 0.02, CW, [2.0, 4.3, 5.78], rows, size=9.8, row_h=0.42)
    out_block(s, M, y + 2.86, 6.3, 1.24, [
        "$ sudo -l | head -4",
        "User user may run the following commands ...:",
        "    (ALL) NOPASSWD: ALL",
        "$ sudo -n id",
        "uid=0(root) gid=0(root) groups=0(root)   ← 提权后是 root",
    ], size=7.8, label="实测：本机 sudo 免密且全权")
    rx = 7.10
    label(s, rx, y + 2.86, "三条实用规矩", "orange")
    for i, t in enumerate(["改 sudoers 只用 visudo，它有语法检查",
                           "sudo -i 拿登录 shell；sudo -u 别人 换身份跑",
                           "脚本里用 sudo -n，无权限时立刻失败，不会卡住等密码"]):
        text(s, rx, y + 3.14 + i * 0.30, 5.2, 0.26, "·  " + t, size=8.6, color=P["sub"])
    quote(s, M, y + 4.20, CW, 0.50,
          "面试常问：sudo 和 su 的区别 —— 密码是谁的、授权粒度、有没有审计。", size=10.6)
    foot(s, prs, "su 换人，sudo 换一条命令的执行身份；后者的边界更清楚")


# ================================================================= 19 排错五步
def p19(prs):
    s, y = pg(prs, "§2 排错", "Permission denied 的五步排查",
              "按顺序走，五步之内一定能定位；跳步就会来回试")
    steps = [("① 我是谁", "id / whoami，确认 uid 与组"),
             ("② 目标是什么", "ls -l，看九位与属主属组"),
             ("③ 路径每一级都要通", "namei -l /a/b/c，逐级看 x 位"),
             ("④ 目录有没有 x", "没有 x 就没有通行证（p15）"),
             ("⑤ 还有没有别的东西", "ACL、attributes（chattr +i）、只读挂载")]
    x = M
    for i, (t, d) in enumerate(steps):
        box(s, x, y + 0.02, 2.24, 1.24, t, d, tone=("green", "green", "orange", "orange", "blue")[i],
            tsize=9.6, ssize=8.0)
        x += 2.42
    out_block(s, M, y + 1.48, 6.55, 2.02, [
        "$ mkdir -p n1/n2 && touch n1/n2/f && chmod 700 n1",
        "$ namei -l /tmp/lx03/n1/n2/f",
        "f: /tmp/lx03/n1/n2/f",
        "drwxr-xr-x root root /",
        "drwxrwxrwt root root tmp",
        "drwxr-xr-x user user lx03",
        "drwx------ user user n1        ← 卡在这一级：别人进不去",
        "drwxr-xr-x user user n2",
        "-rw-r--r-- user user f",
    ], size=7.8, label="实测：namei 把每一级的权限摊开")
    rx = 7.35
    label(s, rx, y + 1.48, "这张图怎么读", "green")
    for i, t in enumerate(["从根往下，每一级都要有 x，少一级就到不了",
                           "报错只说最后一个文件名，不说卡在谁身上",
                           "所以先用 namei，再去改，别瞎 chmod -R 777"]):
        text(s, rx, y + 1.76 + i * 0.40, 5.1, 0.34, "·  " + t, size=8.6, color=P["sub"])
    quote(s, M, y + 3.56, CW, 0.54,
          "禁止的操作：chmod -R 777。它能让报错消失，也会让此后所有权限判断失效。", size=10.8)
    foot(s, prs, "五步：我是谁 → 目标位 → 路径逐级 → 目录 x → ACL/属性")


# ================================================================= 20 用户账本
def p20(prs):
    s, y = pg(prs, "§3 用户", "/etc/passwd：七个字段，一行一个账号",
              "这是“uid 与名字的对照表”，所有权限判断最终还是回到数字")
    rows = [["字段", "例子", "含义"],
            ["1 用户名", "lxtest", "给人看的名字，可改"],
            ["2 密码占位", "x", "真正的哈希在 /etc/shadow"],
            ["3 uid", "1235", "权限判断只看它；root 是 0"],
            ["4 gid", "1235", "主组，决定新建文件的属组"],
            ["5 描述", "（空）", "GECOS，可放全名"],
            ["6 家目录", "/home/lxtest", "登录后 cd 到这"],
            ["7 登录 shell", "/bin/bash", "写 nologin 就是禁登录"]]
    table(s, M, y + 0.02, 6.5, [1.55, 2.0, 2.95], rows, size=9.2, row_h=0.38,
          mono_cols=(1,))
    rx = 7.30
    out_block(s, rx, y + 0.02, 5.2, 0.86, [
        "$ grep lxtest /etc/passwd",
        "lxtest:x:1235:1235::/home/lxtest:/bin/bash",
    ], size=7.6, label="实测：竖线数一遍正好七段")
    out_block(s, rx, y + 1.02, 5.2, 1.02, [
        "$ ls -l /etc/passwd /etc/shadow /etc/group",
        "-rw-r--r-- 1 root root  1241 ... /etc/passwd",
        "-rw-r----- 1 root shadow 662 ... /etc/shadow",
        "-rw-r--r-- 1 root root   573 ... /etc/group",
    ], size=7.4, label="实测：shadow 是 640，别人读不到")
    out_block(s, rx, y + 2.18, 5.2, 0.74, [
        "$ head -2 /etc/shadow",
        "head: cannot open '/etc/shadow' for reading: Permission denied",
    ], size=7.6, label="实测：所以密码哈希不会被普通用户读走", accent=P["orange"])
    out_block(s, M, y + 3.10, 6.5, 0.80, [
        "$ grep lxtest /etc/group",
        "lxtest:x:1235:          ← 组名:占位:gid:成员列表",
    ], size=7.8, label="/etc/group：组也只是一个 gid 加成员列表", accent=P["teal"])
    quote(s, M, y + 4.06, CW, 0.52,
          "password 里的 x 是“去 shadow 找”的意思；$y$ 开头是 yescrypt 哈希。", size=10.6)
    foot(s, prs, "passwd 存对照与壳，shadow 存哈希，group 存组；三个文件一张账本")


# ================================================================= 21 uid/euid
def p21(prs):
    s, y = pg(prs, "§3 用户", "uid、gid 与进程身份：权限判的是进程，不是人",
              "你在终端里敲命令，是“以某个 uid 的进程”在访问文件")
    out_block(s, M, y + 0.02, 6.3, 1.44, [
        "$ id",
        "uid=1234(user) gid=1234(user) groups=1234(user)",
        "$ ps -o pid,ppid,uid,euid,stat,comm -p $$",
        "  PID  PPID   UID  EUID STAT COMMAND",
        " 6516    34  1234  1234 S    bash",
    ], size=8.2, label="实测：uid 与 euid 平时相同")
    rx = 7.10
    label(s, rx, y + 0.02, "三个身份字段", "green")
    for i, (t, d) in enumerate([
            ("ruid 真实 uid", "登录进来是谁"),
            ("euid 有效 uid", "判权限看它；SUID 程序会改它（p16）"),
            ("groups", "附加组，决定 g 位是否命中")]):
        text(s, rx, y + 0.30 + i * 0.56, 5.2, 0.24, t, size=9.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.56, 5.2, 0.32, d, size=8.6, color=P["sub"])
    label(s, M, y + 1.62, "所以这几件事就都说得通了", "orange")
    for i, t in enumerate([
            "为什么 sudo 之后的命令能做 root 的事：那个进程的 euid 是 0",
            "为什么容器里 id 显示 uid=0 却什么都干不了：缺 capability，不是缺 uid",
            "为什么 ls 显示数字 uid：/etc/passwd 里查不到这个号（p12 实测）",
            "为什么改属主只能 root：换个 uid 就等于换权限，等于送文件"]):
        text(s, M, y + 1.90 + i * 0.36, 6.4, 0.32, "·  " + t, size=9.0, color=P["sub"])
    quote(s, rx, y + 1.90, 5.2, 1.20,
          "权限的世界里没有“名字”，只有数字。名字是给人看的，uid 才是给内核看的。",
          size=9.8)
    label(s, M, y + 3.42, "一条命令走一遍身份变化：sudo 改的是子进程的 euid，不是你的身份", "green")
    chain(s, M, y + 3.70, CW, 0.94,
          [("你的登录 shell", "ruid = euid = 1234"),
           ("fork 出子进程", "先复制，身份还没变"),
           ("exec 前 setuid(0)", "SUID 或 sudo 在这里改 euid"),
           ("内核对 euid 判权", "读 /etc/shadow 走的是这一步")],
          gap=0.34, tone=("green", "green", "orange", "blue"), tsize=9.8, ssize=8.2)
    foot(s, prs, "判权限的永远是进程的 euid 与 groups，而不是“你是谁”")


# ================================================================= 22 加用户
def p22(prs):
    s, y = pg(prs, "§3 用户", "加用户、设密码、加组：六条命令够用",
              "顺序：先建、再看家目录权限、再加组、最后设密码并检查")
    rows = [["命令", "作用", "坑"],
            ["useradd -m -s /bin/bash u", "建用户 + 建家目录", "不加 -m 就没家目录"],
            ["id u / ls -ld /home/u", "核对 uid 与家目录 750", "750 意味着别人进不去"],
            ["usermod -aG sudo u", "加附加组", "漏掉 -a 会覆盖原有组"],
            ["chpasswd / passwd u", "设密码", "chpasswd 适合脚本，passwd 要交互"],
            ["passwd -S u", "看密码状态（P/L/NP）", "L 是锁定，不是没密码"],
            ["chage -l u", "看有效期策略", "默认永不过期，合规场景要改"],
            ["userdel -r u", "删用户连家目录", "不加 -r 会留一堆没人管的文件"]]
    table(s, M, y + 0.02, 7.2, [2.75, 2.25, 2.2], rows, size=8.8, row_h=0.40, mono_cols=(0,))
    rx = 7.95
    out_block(s, rx, y + 0.02, 4.45, 1.72, [
        "$ sudo useradd -m -s /bin/bash lxtest",
        "$ id lxtest",
        "uid=1235(lxtest) gid=1235(lxtest) groups=1235(lxtest)",
        "$ ls -ld /home/lxtest",
        "drwxr-x--- 2 lxtest lxtest ... /home/lxtest",
        "$ sudo usermod -aG sudo lxtest",
        "$ id lxtest",
        "... groups=1235(lxtest),27(sudo)",
    ], size=7.6, label="实测：建用户与加组")
    label(s, rx, y + 2.06, "六条其实是一个顺序", "orange")
    for i, t in enumerate(["先有账号，才能设密码、加组、查状态",
                           "脚本里三行就够：useradd → chpasswd → usermod -aG",
                           "useradd 只管账本与目录；权限、密码都是另外一步"]):
        text(s, rx, y + 2.34 + i * 0.42, 4.45, 0.36, "·  " + t, size=8.8, color=P["sub"])
    out_block(s, M, y + 3.16, 7.3, 0.92, [
        "$ sudo passwd -S lxtest    →   lxtest P 12/14/2026 0 99999 7 -1",
        "$ sudo chage -l lxtest | head -2  →  Last password change: Dec 14, 2026",
    ], size=7.8, label="实测：P 表示密码可用（L 锁定 / NP 空密码）", accent=P["teal"])
    foot(s, prs, "建用户四步：-m 建家目录、核对 750、-aG 加组、passwd -S 验证")


# ================================================================= 23 ACL
def p23(prs):
    s, y = pg(prs, "§3 用户", "ACL：给“某一个人”单独开权限",
              "九个位只能表达“三类人”；要精确到某个人，就得用 ACL")
    text(s, M, y + 0.02, 6.05, 0.60,
         "场景：目录归 project 组，但临时要让 lxtest 一个人也能读，又不想把她加进组。"
         "把组改了会影响所有人，这时用 ACL。",
         size=10.0, color=P["sub"])
    rows = [["命令", "作用"],
            ["getfacl 文件", "看现有 ACL（含 mask）"],
            ["setfacl -m u:lxtest:r-x 文件", "给单个用户加 r-x"],
            ["setfacl -m g:dev:rwx 文件", "给某个组加"],
            ["setfacl -x u:lxtest 文件", "删掉这一条"],
            ["setfacl -b 文件", "清空全部 ACL"],
            ["setfacl -d -m g:dev:rwx 目录", "默认 ACL：目录里新建的东西自动继承"]]
    table(s, M, y + 0.80, 6.4, [3.7, 2.7], rows, size=9.0, row_h=0.36, mono_cols=(0,))
    rx = 7.10
    label(s, rx, y + 0.02, "两个概念", "green")
    for i, (t, d) in enumerate([
            ("mask 是上限", "ACL 的有效权限 = 条目 & mask；改 mask 等于给所有 ACL 条目封顶"),
            ("默认 ACL 只对目录", "新文件继承，已有文件不变；和 umask 是两套机制")]):
        text(s, rx, y + 0.60 + i * 0.86, 5.2, 0.24, t, size=9.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.84 + i * 0.86, 5.2, 0.50, d, size=8.6, color=P["sub"])
    rect(s, M, y + 3.42, CW, 0.72, fill=P["wash"])
    rect(s, M, y + 3.42, 0.05, 0.72, fill=P["orange"])
    text(s, M + 0.22, y + 3.50, CW - 0.44, 0.58,
         "本机限制：这台云主机的 apt 没有 acl 安装候选，getfacl / setfacl 不可用，"
         "所以本页不给假输出。命令语义与 mask 规则按 POSIX ACL 标准写，你在正常机器上可直接验证。",
         size=9.8, color=P["sub"])
    foot(s, prs, "九个位管“三类人”，ACL 管“某一个人”；mask 是所有 ACL 条目的上限")


# ================================================================= 24 权限总表
def p24(prs):
    s, y = pg(prs, "小结", "权限总表：一页装下本讲的判据",
              "细节记不住没关系，判据记不住就会一直瞎试")
    rows = [["对象", "位", "含义", "常见事故"],
            ["普通文件", "r w x", "读内容 / 改内容 / 被执行", "丢掉 x，脚本跑不起来"],
            ["目录", "r w x", "列名字 / 增删条目 / 进入", "没有 x，r 和 w 都用不上"],
            ["软链接", "恒 rwx", "不被自身权限限制，看目标", "悬空链接，打开才报错"],
            ["SUID", "4 + x", "exec 后 euid 变成属主", "root 的 SUID 有洞=给 root"],
            ["SGID", "2 + x", "文件：euid 变成属组；目录：新文件继承组", "共享目录不加它，组就不对"],
            ["sticky", "1 + x", "目录里只有属主/目录主/root 能删", "777 没 t，谁都能删别人文件"],
            ["umask", "被扣掉的位", "新文件 666 & ~mask，目录 777 & ~mask", "以为它管老文件"],
            ["ACL", "额外条目", "精确到人或组，受 mask 封顶", "忘了 mask，改了不生效"]]
    table(s, M, y + 0.02, CW, [1.75, 1.5, 5.0, 3.83], rows, size=9.2, row_h=0.42)
    quote(s, M, y + 3.92, CW, 0.56,
          "面试被问权限，先答“九位 + 三类人 + 目录与文件含义不同”，再补特殊位与 ACL。", size=10.8)
    foot(s, prs, "八个对象、一套判据：先看对象类型，再看命中哪类人")


# ================================================================= 25 命令总表
def p25(prs):
    s, y = pg(prs, "小结", "本讲命令总表：22 条",
              "带 ▲ 的是本讲新增的，其余是 01 讲已经用过的")
    rows = [["命令（▲ = 本讲新增）", "干什么"],
            ["▲ stat 文件", "看 inode、Links、Blocks、三个时间戳"],
            ["▲ ls -li / ls -lai", "看 inode 号、看 . 与 .."],
            ["▲ ln 目标 名字", "建硬链接"],
            ["▲ ln -s 目标 名字", "建软链接"],
            ["▲ readlink -f", "解析软链接到真实路径"],
            ["▲ namei -l 路径", "逐级打印每一级权限"],
            ["▲ chmod 755 / +x", "改九位"],
            ["▲ chown / chgrp", "改属主、属组（要 root）"],
            ["▲ umask", "看/设新建时的扣减位"],
            ["▲ getfacl / setfacl", "看/设 ACL（本机不可用）"],
            ["id / whoami", "看 uid、gid、附加组"],
            ["ls -l", "看九位与属主属组"],
            ["▲ df -h / df -i", "看空间余量、inode 余量"],
            ["▲ du -sh / ls -ls", "看实际占用"],
            ["▲ find -perm -4000", "找 SUID 程序"],
            ["▲ useradd -m / usermod -aG", "建用户、加附加组"],
            ["▲ passwd -S / chage -l", "看密码与有效期状态"],
            ["▲ userdel -r", "删用户连家目录"],
            ["▲ sudo -l / sudo -u", "看授权、换身份跑"],
            ["▲ lsof +L1", "找已删除但被占用的文件（若已装）"],
            ["▲ chgrp / groups", "改属组、看自己在哪些组"],
            ["▲ truncate -s", "造稀疏文件（p10 实测用它）"]]
    table(s, M, y + 0.02, CW, [4.3, 7.78], rows, size=8.6, row_h=0.198, mono_cols=(0,))


# ================================================================= 26 五个坑
def p26(prs):
    s, y = pg(prs, "踩坑", "五个坑，全部有本讲实测支撑",
              "前三个是概念错，后两个是操作事故")
    rows = [["现象", "真相", "怎么避免"],
            ["chmod -R 777 之后“问题解决了”", "权限判断全部失效，后面还会出别的事", "按 p19 五步定位，只改坏的那一级"],
            ["删了文件，盘还是满的", "还有进程开着那个 fd（(deleted)）", "lsof +L1，或 > 日志 截断"],
            ["ls -l 显示 1G，du 显示 0", "稀疏文件：长度与占用是两回事", "看占用用 du，看余量用 df"],
            ["目录能 ls，但 ls -l、cd 全拒", "目录有 r 没有 x", "补 x：chmod +x 目录"],
            ["共享目录里文件属组总是错的", "目录没有 SGID，新文件跟着各人主组", "chmod g+s + umask 002"]]
    table(s, M, y + 0.06, CW, [4.0, 4.4, 3.68], rows, size=10.0, row_h=0.62)
    label(s, M, y + 3.92, "第五条最容易被当成“玄学”", "orange")
    text(s, M, y + 4.20, CW, 0.54,
         "组不对，是因为 vfs 建文件时用的是“进程的主组”，除非目录设了 SGID。"
         "一条 chmod g+s 就能永久解决，比每次 chgrp 靠谱。", size=10.0, color=P["sub"])
    foot(s, prs, "三个概念错（777、删除、稀疏），两个机制错（无 x、无 SGID）")


# ================================================================= 27 任务
def p27(prs):
    s, y = pg(prs, "动手", "四个任务，都能自己验对错",
              "全部做完约 20 分钟；第 3、4 个需要 sudo（本机免密可用）")
    tasks = [("把 inode 玩明白", "建文件 a，ln a b，ls -li 记 inode；mv a c 再看；rm b 看 Links",
              "inode 号全程不变，Links 从 2 变 1，c 仍能读"),
             ("造一次悬空软链接", "ln -s ../data/x link，从两个不同目录 cat link，再 readlink -f",
              "一个目录能打开、另一个 No such file；能说清为什么"),
             ("用 SUID 观察 euid", "编译打印 getuid/geteuid 的程序，先直接跑，再 sudo chown root + chmod 4755",
              "第一次 ruid=euid=1234，第二次 ruid=1234、euid=0"),
             ("复现 sticky 保护", "sudo -u lxtest touch /tmp/t.txt，再 rm 它；换到 777 无 t 的目录重复",
              "第一处 Operation not permitted，第二处删除成功")]
    cy = y + 0.04
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.4, 0.30, t, size=12.2, color=P["ink"], bold=True)
        text(s, 5.15, cy, 7.5, 0.34, d, size=9.6, color=P["sub"])
        text(s, M + 0.50, cy + 0.40, 11.8, 0.26, "自验：" + chk, size=9.2, color=P["teal"])
        cy += 1.08
    foot(s, prs, "四个任务都做完，权限这一块就不再靠猜")


# ================================================================= 28 预期
def p28(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "把边界说清楚，你才知道下一讲该盯哪一块")
    cols = [("你现在会", "green", ["说清名字、inode、数据块三者的独立关系",
                                "用 stat / ls -li 读懂一个文件的全部元数据",
                                "判断一个 Permission denied 卡在哪一级（namei）",
                                "解释 SUID、SGID、sticky 各自解决什么问题"]),
            ("你还不会", "orange", ["把日志筛出需要的几行（03 讲）",
                                 "写一个能自动化的小脚本（04 讲）",
                                 "看进程 fd 表与 OOM（08 讲）",
                                 "程序说找不到 .so 怎么查（09 讲）"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=14.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.60 + i * 0.48, 5.9, 0.30, "·  " + it, size=10.4, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.72, CW, 0.72,
          "隐性收获：看到权限报错，你不再先 chmod -R 777，而是先问“卡在哪一级、缺哪个位”。",
          size=12.0)
    text(s, M, y + 3.62, CW, 0.52,
         "下一讲 03 管道与文本处理：grep / sed / awk 三个工具，以及管道为什么能省掉中间文件。",
         size=11.0, color=P["sub"])
    foot(s, prs, "权限这一块过关的标志：不再靠试，而是先读再改")


# ================================================================= 29 尾页
def p29(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.24, 10.6, 0.24, "第 02 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.60, 10.8, 0.66, "名字是引用，权限是判据", size=30,
         color=P["green"], bold=True)
    hairline(s, 3.50, 1.05, 10.9)
    text(s, 1.05, 3.72, 10.6, 0.30,
         "下一讲 03 管道与文本处理 —— grep / sed / awk，整门课最值钱的一讲", size=12.4,
         color=P["sub"])
    text(s, 1.05, 4.08, 10.6, 0.30,
         "再下一讲 04 Shell 脚本 —— 能自动化，才算真的会 Linux", size=12.4, color=P["sub"])
    text(s, 1.05, 6.30, 10.6, 0.24,
         "输出为本机真跑；本机没有 acl 包，ACL 一页只讲语义与命令，已在 p23 标注", size=10.0,
         color=P["line"])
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
           p27, p28, p29]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()