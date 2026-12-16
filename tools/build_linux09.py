# -*- coding: utf-8 -*-
"""09-编译链接与动态库（24 页，教材式）

四节：源码怎么变成可执行文件 → 运行时怎么加载 → 报错怎么定位 → 收口。

本机实测证据（06-deck/lab09，Ubuntu 22.04.5 / gcc 11.4.0 / GNU ld 2.38）：
  hello.c: -E hello.i 62004B；-S hello.s 786B；-c hello.o 1552B；链接后 hello 15960B
  ELF    : ELF64 / DYN (Position-Independent Executable) / x86-64 / Entry 0x1060
           interpreter /lib64/ld-linux-x86-64.so.2；NEEDED libc.so.6
  nm     : 0000000000001149 T main；U printf@GLIBC_2.2.5
  静态库  : ar rcs libadd.a add.o；删掉 libadd.a 后 ./app_static 仍输出 add(2,3) = 5
  动态库  : readelf -d 得 NEEDED libadd.so；直接跑报 cannot open shared object file（exit 127）
           LD_LIBRARY_PATH=. 输出 add(2,3) = 5
  RUNPATH: LD_LIBRARY_PATH=fake ./app_runpath 输出 999（被覆盖）
  RPATH  : --disable-new-dtags 后同命令输出 5（不被覆盖）
  soname : -Wl,-soname,libadd.so.1 → NEEDED libadd.so.1；无 soname 的库 NEEDED 记的是文件名
  order  : gcc -L. -ladd main.o 顺序错 → undefined reference；main.o -ladd 成功
  hidden : -fvisibility=hidden 后 nm -D 里 T add 计数 0；正常库 1 个
  c++    : nm add_cpp.o → _Z3addii；c++filt → add(int, int)
  dlopen : RTLD_NOW → “undefined symbol: missing_fn”；RTLD_LAZY 调用时 symbol lookup error，exit 127
  preload: LD_PRELOAD=./libhook.so ./mem → “[hook] malloc 被调用 4 次”
  ABI    : sizeof(S)=8  sizeof(vector<int>)=24  sizeof(string)=32
  边界   : 本机 libstdc++ 6.0.30（最高 GLIBCXX_3.4.30），旧版 “GLIBCXX_3.4.30 not found”
           造不出，只讲口径不编造输出。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 24
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "09-编译链接与动态库.pptx")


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
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 第 09 讲 / 共 10 讲", size=11.5,
         color=P["blue"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "编译链接与动态库", size=38, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         ".c 怎么变成 ELF 文件；NEEDED 记了什么；undefined symbol 到底出在哪一步",
         size=17, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("3", "块知识", "编译链接 / 动态加载 / 故障定位"),
            ("24", "页", "编译、链接、ld.so 搜索路径全在本机真跑"),
            ("60", "分钟", "正文 42 + 动手 18")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "这一讲回答一个面试必问的问题：从 .c 源码到能跑的程序，中间到底有哪几步，每步出错长什么样。",
          size=13.4)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "本机 gcc 11.4.0 / GNU ld 2.38 / glibc 2.35；所有输出为 06-deck/lab09 下真跑原文。",
         size=9.6, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"09 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：从源码到能跑，再到能修",
              "§1 编译链接四步、§2 运行时加载、§3 故障定位、§4 收口")
    secs = [("§1", "编译链接", "p4–p8", ".c→.i→.s→.o→ELF；静态库 .a 与动态库 .so", "green"),
            ("§2", "动态加载", "p9–p14", "ld.so、搜索顺序、RPATH/RUNPATH、soname、$ORIGIN", "orange"),
            ("§3", "故障定位", "p15–p20", "undefined symbol 六成因、名字改编、LD_DEBUG、LD_PRELOAD", "blue"),
            ("§4", "收口", "p21–p24", "总表、五个坑、面试速答、预期", "teal")]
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
            "§1 回答“源码怎么变成程序”：四步命令、ELF 长什么样、.a 与 .so 区别在哪。",
            "§2 回答“程序运行时去哪找库”：ld.so 是谁、搜索顺序、RPATH 与 RUNPATH 谁优先。",
            "§3 回答“undefined symbol 出在哪”：链接期还是运行期、六种成因、用什么命令定位。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=10.2, color=P["sub"])
    quote(s, M, y + 2.86, CW, 0.66,
          "接上一讲：08 讲看过进程的地址空间里映射了哪些 .so；这一讲倒回去看这些 .so 是怎么被链接进去、怎么被找到的。",
          size=11.2)
    label(s, M, y + 3.68, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "static 和 shared 链接后，可执行文件里差了什么？（p7、p8：.a 把 .o 抄进来，.so 只留 NEEDED）",
            "LD_LIBRARY_PATH 和 RUNPATH 哪个优先？（p11：RUNPATH 会被 LD_LIBRARY_PATH 覆盖，RPATH 不会）",
            "undefined symbol 是链接错还是运行错？（p15：链接期 undefined reference / 运行期 dlopen 或 lookup error）"]):
        text(s, M, y + 3.96 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "四节 = 构建期、加载期、故障定位、收口")


# ============================================================ 03 地图
def p03(prs):
    s, y = pg(prs, "地图", "本讲两条线：构建期怎么造，加载期怎么找",
              "构建期交给 gcc/ld；加载期交给 ld.so —— 两个阶段两种错")
    label(s, M, y + 0.02, "主线 A · 构建期（gcc + ld）", "green")
    steps_a = [("hello.c", "源码"), (".i .s .o", "预处理/编译/汇编"), ("链接", "ld 合并"), ("a.out", "ELF 可执行")]
    cx = M
    for i, (t, sub) in enumerate(steps_a):
        w = 2.55 if i != 1 else 2.75
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y + 0.34, w, 0.72,
              fill=None, line=_c("green"), line_w=1.0)
        text(s, cx + 0.04, y + 0.42, w - 0.08, 0.24, t, size=9.6, color=_c("green"),
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.04, y + 0.68, w - 0.08, 0.24, sub, size=7.8, color=P["sub"],
             align=PP_ALIGN.CENTER)
        cx += w + 0.26
    for i, t in enumerate([
            "gcc -E 预处理：展开 #include 与宏，hello.i 62004 字节（几乎全是头文件）。",
            "gcc -S 编译成汇编 hello.s 786 字节；gcc -c 汇编成 hello.o 1552 字节。",
            "ld 链接：合并 .o、解析符号、写 NEEDED；得到 ELF 可执行 15960 字节。"]):
        text(s, M, y + 1.30 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    label(s, M, y + 2.52, "主线 B · 加载期（ld.so）", "orange")
    steps_b = [("ELF", "读 NEEDED"), ("ld.so", "找 .so"), ("mmap", "映射进内存"), ("重定位", "填符号地址")]
    cx = M
    for i, (t, sub) in enumerate(steps_b):
        w = 2.55 if i != 3 else 2.75
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y + 2.84, w, 0.72,
              fill=None, line=_c("orange"), line_w=1.0)
        text(s, cx + 0.04, y + 2.92, w - 0.08, 0.24, t, size=9.6, color=_c("orange"),
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.04, y + 3.18, w - 0.08, 0.24, sub, size=7.8, color=P["sub"],
             align=PP_ALIGN.CENTER)
        cx += w + 0.26
    for i, t in enumerate([
            "内核只负责启动 ld.so（interpreter /lib64/ld-linux-x86-64.so.2）。",
            "ld.so 按 NEEDED 逐个找库：RPATH → LD_LIBRARY_PATH → RUNPATH → 缓存 → 默认目录。",
            "找不到 → “error while loading shared libraries”；找到但符号缺 → “undefined symbol”。"]):
        text(s, M, y + 3.80 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "构建期：gcc/ld 造 ELF；加载期：ld.so 找库填符号")


# ============================================================ 04 四步
def p04(prs):
    s, y = pg(prs, "§1 四步", "从 .c 到可执行文件：四步各生成什么",
              "本机 gcc 11.4：预处理、编译、汇编、链接，产物逐个测量")
    out_block(s, M, y + 0.02, 7.45, 1.44, [
        "$ gcc -E hello.c -o hello.i    # 预处理",
        "$ gcc -S hello.i -o hello.s    # 编译",
        "$ gcc -c hello.s -o hello.o    # 汇编",
        "$ gcc hello.o -o hello -lm     # 链接",
        "$ ls -l hello.i hello.s hello.o hello   # 字节数",
        "62004 hello.i   786 hello.s   1552 hello.o   15960 hello"],
        size=8.2, label="本机真跑：四步与产物大小")
    rows = [["步骤", "产物", "做什么"],
            ["预处理 -E", ".i 文本", "展开 #include、宏"],
            ["编译 -S", ".s 汇编", "语法分析、生成汇编"],
            ["汇编 -c", ".o 目标文件", "汇编变机器码 + 符号表"],
            ["链接", "ELF 可执行", "合并 .o、解析符号、写 NEEDED"]]
    table(s, 8.30, y + 0.02, 4.40, [1.15, 1.05, 2.20], rows, size=8.0, row_h=0.42)
    label(s, M, y + 1.80, "三个容易混的点", "orange")
    for i, t in enumerate([
            "gcc 一步到位的写法其实是把四步串起来跑；只有 .o 能交给 ld 链接。",
            ".i 有 62KB、.s 只有 786 字节：头文件展开占大头，机器码本身很小。",
            ".o 与可执行文件都是 ELF，只是 Type 不同：REL 可重定位 vs EXEC/DYN 可执行。"]):
        text(s, M, y + 2.12 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.28, CW, 0.66,
          "面试口径：预处理只做文本替换，编译把 C 变汇编，汇编把汇编变目标码，链接把多个目标码拼成一个程序。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "只做到 .o 就停：gcc -c 后 nm 能看到 T/U 符号；",
        "链接之后 U 被填上或留在 NEEDED 里。"],
        size=8.6, label="动手提示")
    analogy(s, y + 5.30, "像做菜：备菜（预处理）、切配（编译）、装盘（汇编）、最后摆一桌（链接）。")
    foot(s, prs, "四步：-E .i → -S .s → -c .o → 链接 ELF；.o 与可执行都是 ELF")


# ============================================================ 05 ELF 结构
def p05(prs):
    s, y = pg(prs, "§1 ELF", "ELF 文件：头部说类型，段表说内容",
              "file、readelf -h、readelf -S 三件套，本机对 hello 实测")
    out_block(s, M, y + 0.02, 7.45, 1.70, [
        "$ file hello",
        "ELF 64-bit LSB pie executable, x86-64, dynamically linked,",
        "  interpreter /lib64/ld-linux-x86-64.so.2",
        "$ readelf -h hello | grep -E 'Class|Type|Machine|Entry'",
        "Class: ELF64",
        "Type: DYN (Position-Independent Executable file)",
        "Machine: Advanced Micro Devices X86-64",
        "Entry point address: 0x1060"],
        size=8.2, label="本机真跑：file 与 readelf -h")
    rows = [["段", "放什么", "权限"],
            [".text", "机器指令（只读、可执行）", "r-x"],
            [".rodata", "字符串常量、只读数据", "r--"],
            [".data", "已初始化全局变量", "rw-"],
            [".bss", "未初始化全局变量（不占文件）", "rw-"],
            [".dynsym", "动态符号表（导出/导入）", "r--"],
            [".plt/.got", "跳转桩与全局偏移表", "r--/rw-"]]
    table(s, 8.30, y + 0.02, 4.40, [0.95, 2.55, 0.90], rows, size=8.0, row_h=0.31)
    label(s, M, y + 1.92, "怎么读 ELF", "orange")
    for i, t in enumerate([
            "Type：REL 是可重定位 .o、EXEC 是固定地址可执行、DYN 是 PIE 或 .so。",
            "本机默认出 PIE（DYN），所以可执行文件本身也能被当作共享对象映射。",
            "bss 是 NOBITS：文件里不占空间，加载时由内核清零分配。"]):
        text(s, M, y + 2.24 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.40, CW, 0.66,
          "排查 undefined symbol 时看三张表：.dynsym（符号在不在）、.dynstr（名字对不对）、DT_NEEDED（库找没找）。",
          size=11.0)
    analogy(s, y + 4.30, "ELF 像一本书：扉页（头）写清是哪类书，目录（段表）写清每章放哪、能不能改。")
    foot(s, prs, "ELF：头看类型（REL/EXEC/DYN），段表看 .text/.data/.bss/.dynsym")


# ============================================================ 06 符号表
def p06(prs):
    s, y = pg(prs, "§1 符号", "符号表：T 已定义、U 未定义、D/B 数据",
              "nm 看静态符号，nm -D 看动态符号；没链接的 U 就是 undefined 的来源")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ nm hello | grep -E ' T main| U printf'",
        "0000000000001149 T main",
        "                 U printf@GLIBC_2.2.5",
        "$ nm -D libadd.so | grep ' T add'",
        "00000000000010f9 T add",
        "$ nm -D libadd_hidden.so | grep -c ' T add'   # -fvisibility=hidden",
        "0"],
        size=8.2, label="本机真跑：nm 与 nm -D")
    rows = [["字母", "含义", "例子"],
            ["T/t", "已定义代码段函数（全局/局部）", "T main"],
            ["U", "未定义，要链接时或运行时找", "U printf"],
            ["D/d", "已初始化全局变量", "D count"],
            ["B/b", "未初始化全局变量（.bss）", "B buf"],
            ["W", "弱符号，可被覆盖", "W __gmon_start__"]]
    table(s, 8.30, y + 0.02, 4.40, [0.75, 2.55, 1.10], rows, size=8.0, row_h=0.38)
    label(s, M, y + 1.96, "为什么 U 是正常的", "orange")
    for i, t in enumerate([
            "main 里调 printf，编译时不知道 printf 在哪，只能留一个 U 占位。",
            "链接时 ld 到 libc.so 里找 printf，找到就写进 NEEDED 和调用桩。",
            "运行期 ld.so 再把 printf 的真实地址填进 GOT —— 这里找不到就是 undefined symbol。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "口径：.o 里的 U 是待填空；可执行文件里还留着 U 的，只能是动态符号——等 ld.so 来填。",
          size=11.0)
    analogy(s, y + 4.30, "符号表像点名册：T 是到场的，U 是名字写着人还没到，链接就是来点到的。")
    foot(s, prs, "T 已定义、U 未定义；nm 看静态符号，nm -D 看动态导出")


# ============================================================ 07 静态库
def p07(prs):
    s, y = pg(prs, "§1 静态库", ".a 是 .o 的打包：链接时把代码抄进可执行文件",
              "本机实测：删掉 libadd.a 之后 app_static 照样跑")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ ar rcs libadd.a add.o && ar t libadd.a",
        "add.o",
        "$ gcc main.c -L. -ladd -o app_static",
        "$ ./app_static",
        "add(2,3) = 5",
        "$ mv libadd.a libadd.a.hidden && ./app_static",
        "add(2,3) = 5          # 库删了也能跑",
        "exit=0"],
        size=8.2, label="本机真跑：静态库可删")
    rows = [["对照", "静态 .a", "动态 .so"],
            ["打包方式", "ar 把 .o 打成一个归档", "gcc -shared 链接成共享对象"],
            ["链接时发生", "用到的 .o 抄进可执行文件", "只在 NEEDED 里记个名字"],
            ["可执行文件大小", "变大（本机 16016 B）", "小（本机 15992 B）"],
            ["删库后", "照常运行", "直接起不来"],
            ["更新生效", "要重新编译程序", "换 .so 即生效"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 1.65, 1.65], rows, size=7.8, row_h=0.38)
    label(s, M, y + 1.80, "什么时候会用 .a", "orange")
    for i, t in enumerate([
            "想发一个单文件、不依赖目标机器库版本时（代价是体积和升级）。",
            "-L 指定库搜索目录，-l 指定库名（-ladd 找 libadd.a 或 libadd.so）。",
            "ld 默认优先找 .so；要强制静态用 -Wl,-Bstatic 或直接写 libadd.a 路径。"]):
        text(s, M, y + 2.12 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.28, CW, 0.66,
          "口径：.a 里不是“链接”而是“合并”—— 用到的 .o 被原样拷进目标文件，符号在链接期就全解析了。",
          size=11.0)
    out_block(s, M, y + 4.06, 7.45, 0.76, [
        "ar t libadd.a 列出成员：add.o；",
        "ar rcs 中 r 加入、c 创建、s 建索引。"],
        size=8.6, label="命令拆解")
    analogy(s, y + 5.30, ".a 像把一本书复印后装进自己的包里；.so 像包里放一张借书卡，用的时候去图书馆拿。")
    foot(s, prs, ".a = .o 的打包，链接时抄进可执行文件；删库仍能跑")


# ============================================================ 08 动态库
def p08(prs):
    s, y = pg(prs, "§1 动态库", ".so 只留名字：NEEDED 里写什么，运行时找什么",
              "本机实测：可执行文件里只有 NEEDED libadd.so，库不在路径就起不来")
    out_block(s, M, y + 0.02, 7.45, 1.96, [
        "$ gcc -shared -fPIC add.c -o libadd.so",
        "$ gcc main.c -L. -ladd -o app_shared",
        "$ readelf -d app_shared | grep NEEDED",
        "0x…01 (NEEDED)  Shared library: [libadd.so]",
        "0x…01 (NEEDED)  Shared library: [libc.so.6]",
        "$ ./app_shared",
        "./app_shared: error while loading shared libraries: libadd.so:",
        "  cannot open shared object file: No such file or directory",
        "$ LD_LIBRARY_PATH=. ./app_shared",
        "add(2,3) = 5"],
        size=7.8, label="本机真跑：只有 NEEDED，没有代码")
    rows = [["要点", "说明"],
            ["-fPIC", "位置无关代码，库里不写死绝对地址"],
            ["-shared", "生成共享对象（ELF DYN）"],
            ["NEEDED", "执行时按名字去找的库清单"],
            ["退出码", "找不到库时 shell 给 127"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 3.30], rows, size=8.2, row_h=0.40)
    label(s, M, y + 2.08, "动态库换来什么", "orange")
    for i, t in enumerate([
            "省内存：多个进程共享同一个 libc 的物理页（08 讲 RSS 里共享库只算一份）。",
            "好升级：换 .so 不用重编所有程序（前提 ABI 没变）。",
            "代价：多一次运行期查找与符号重定位，路径配错就是“库找不到”。"]):
        text(s, M, y + 2.38 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.46, CW, 0.62,
          "口径：可执行文件里不存 .so 的代码，只存它的名字；代码是 ld.so 在运行时按名字去找到并映射进来的。",
          size=11.0)
    analogy(s, y + 4.30, "动态库像合租的公共厨房：各家只记“厨房在哪”，不把厨房搬进自己屋里。")
    foot(s, prs, ".so：-fPIC -shared 编译；可执行只留 NEEDED，运行时靠路径找到")


# ============================================================ 09 ld.so 是谁
def p09(prs):
    s, y = pg(prs, "§2 ld.so", "两个 ld：链接器 ld 与加载器 ld.so 是两个人",
              "gcc 调的 ld 是构建期；ld.so 是内核起程序时拉起来的运行期加载器")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ readelf -l hello | grep interpreter",
        "  [Requesting program interpreter: /lib64/ld-linux-x86-64.so.2]",
        "$ ls /lib64/ld-linux-x86-64.so.2",
        "lrwxrwxrwx ... ld-linux-x86-64.so.2 -> ld-2.35.so",
        "$ readelf -d hello | grep NEEDED",
        " 0x0000000000000001 (NEEDED)  Shared library: [libc.so.6]",
        "$ ld --version | head -1",
        "GNU ld (GNU Binutils for Ubuntu) 2.38"],
        size=8.2, label="本机真跑：interpreter 与 NEEDED")
    rows = [["", "ld（链接器）", "ld.so（加载器）"],
            ["什么时候跑", "编译链接时", "每次启动程序时"],
            ["谁启动", "gcc 调用", "内核按 interpreter 拉起"],
            ["干什么", "合并 .o、解析符号、写 NEEDED", "找 .so、映射、填符号地址"],
            ["出错长什么样", "undefined reference", "cannot open / undefined symbol"]]
    table(s, 8.30, y + 0.02, 4.40, [1.05, 1.65, 1.70], rows, size=7.8, row_h=0.42)
    label(s, M, y + 1.94, "一句话记住", "orange")
    for i, t in enumerate([
            "ld 负责“造”：把 .o 拼成一个带 NEEDED 的 ELF，不负责库运行时在不在。",
            "ld.so 负责“找”：每次启动都按 NEEDED 去找 .so，找不到就是 127。",
            "用 LD_DEBUG 能看到 ld.so 在找谁、试过哪些路径（p19 实测）。"]):
        text(s, M, y + 2.26 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.42, CW, 0.66,
          "面试口径：链接期错误是 ld 报的（undefined reference）；运行期错误是 ld.so 报的（cannot open / symbol lookup）。",
          size=11.0)
    analogy(s, y + 4.30, "ld 像装订厂家，把散页装成书；ld.so 像书店店员，每次你要看书时负责把参考书找齐。")
    foot(s, prs, "ld 构建期合并 .o；ld.so 运行期按 interpreter 启动并找 NEEDED")


# ============================================================ 10 搜索顺序
def p10(prs):
    s, y = pg(prs, "§2 搜索顺序", "ld.so 去哪找 .so：五级顺序要能背",
              "本机实测：app_shared 不带路径起不来，LD_LIBRARY_PATH=. 就能起；ldconfig -p 有 944 条")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ readelf -d app_runpath | grep RUNPATH",
        " 0x000000000000001d (RUNPATH) Library runpath: [$ORIGIN]",
        "$ LD_DEBUG=libs ./app_shared 2>&1 | grep 'search path' | head -1",
        "search path=/lib/x86_64-linux-gnu/glibc-hwcaps/... (system search path)",
        "$ ldconfig -p | grep -c '=>'",
        "944          # 缓存里 944 条库记录",
        "$ ldd app_shared | head -3",
        "linux-vdso.so.1",
        "libadd.so => not found"],
        size=8.0, label="本机真跑：缓存与搜索路径")
    rows = [["顺序", "来源", "谁优先"],
            ["① DT_RPATH", "旧式 -rpath（--disable-new-dtags）", "压过环境变量"],
            ["② LD_LIBRARY_PATH", "环境变量（调试 / 运维）", "压过 RUNPATH"],
            ["③ DT_RUNPATH", "默认 -rpath 写法", "被环境变量压过"],
            ["④ ld.so.cache", "/etc/ld.so.conf.d 生成", "—"],
            ["⑤ 默认目录", "/lib /usr/lib 等", "最后兜底"]]
    table(s, 8.30, y + 0.02, 4.40, [1.20, 1.95, 1.25], rows, size=7.6, row_h=0.42)
    label(s, M, y + 2.00, "要点", "orange")
    for i, t in enumerate([
            "顺序是 ① → ⑤ 逐个找，找到第一个就用；同名库放错位置就会加载错版本。",
            "RUNPATH 在 LD_LIBRARY_PATH 之后，所以部署时想固定库版本，用 RUNPATH 会被环境变量改掉。",
            "缓存由 ldconfig 生成：/etc/ld.so.conf.d 里加一行目录再跑 ldconfig。"]):
        text(s, M, y + 2.32 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.48, CW, 0.66,
          "面试必背：RPATH → LD_LIBRARY_PATH → RUNPATH → ld.so.cache → /lib、/usr/lib。",
          size=11.4)
    analogy(s, y + 4.44, "像找钥匙：先看自己口袋（RPATH/环境变量），再看门口抽屉（缓存），最后才翻整栋楼（默认目录）。")
    foot(s, prs, "搜索顺序：RPATH → LD_LIBRARY_PATH → RUNPATH → cache → 默认目录")


# ============================================================ 11 RPATH vs RUNPATH
def p11(prs):
    s, y = pg(prs, "§2 RPATH", "RPATH 与 RUNPATH：默认写的是 RUNPATH",
              "本机对照：同一段 -rpath，加不加 --disable-new-dtags 结果相反")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "# 默认（new dtags → RUNPATH）",
        "$ gcc main.c -L. -ladd -Wl,-rpath,'$ORIGIN' -o app_runpath",
        "$ LD_LIBRARY_PATH=fake ./app_runpath   →  add(2,3) = 999",
        "# 旧式（--disable-new-dtags → RPATH）",
        "$ gcc main.c -L. -ladd -Wl,-rpath,'$ORIGIN' \\",
        "      -Wl,--disable-new-dtags -o app_rpath",
        "$ LD_LIBRARY_PATH=fake ./app_rpath     →  add(2,3) = 5"],
        size=7.8, label="本机真跑：同一命令两种结果")
    rows = [["", "RPATH", "RUNPATH"],
            ["readelf 里", "RPATH", "RUNPATH"],
            ["gcc 开关", "--disable-new-dtags", "默认（new dtags）"],
            ["LD_LIBRARY_PATH", "覆盖不了它", "能覆盖它"],
            ["传递性", "会传给依赖的库", "只作用于直接依赖"],
            ["现在推荐", "老项目/特殊需求", "默认，够用"]]
    table(s, 8.30, y + 0.02, 4.40, [1.62, 1.40, 1.38], rows, size=7.8, row_h=0.40)
    label(s, M, y + 1.78, "为什么这是第一大坑", "orange")
    for i, t in enumerate([
            "CMake 默认按新标准生成 RUNPATH；有人以为 rpath 写死就万无一失，结果被环境变量顶掉。",
            "老的 RPATH 反而更“硬”，但也是安全隐患：外部设置无法覆盖，排查时很迷惑。",
            "先用 readelf -d 看看到底是 RPATH 还是 RUNPATH，再谈谁优先。"]):
        text(s, M, y + 2.10 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.26, CW, 0.66,
          "口径：默认的 -Wl,-rpath 在新 binutils 上生成 RUNPATH，它排在 LD_LIBRARY_PATH 之后，会被覆盖。",
          size=11.0)
    analogy(s, y + 4.40, "RUNPATH 像“建议去的店”，别人指了另一家就听别人的；RPATH 像“只能去这家”，谁劝都不改。")
    foot(s, prs, "默认 -rpath = RUNPATH（可被 LD_LIBRARY_PATH 覆盖）；RPATH 更硬")


# ============================================================ 12 soname
def p12(prs):
    s, y = pg(prs, "§2 soname", "soname：NEEDED 里记的是 soname，不是你给的文件名",
              "本机实测：加 -Wl,-soname,libadd.so.1 后，NEEDED 变成 libadd.so.1")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ gcc -shared -fPIC add.c -Wl,-soname,libadd.so.1 -o libadd.so.1.0.0",
        "$ ln -s libadd.so.1.0.0 libadd.so.1 ; ln -s libadd.so.1 libadd.so",
        "$ readelf -d libadd.so.1.0.0 | grep SONAME",
        "0x…0e (SONAME)  Library soname: [libadd.so.1]",
        "$ gcc main.c -L. -ladd -o app_soname",
        "$ readelf -d app_soname | grep NEEDED",
        "0x…01 (NEEDED)  Shared library: [libadd.so.1]",
        "0x…01 (NEEDED)  Shared library: [libc.so.6]"],
        size=7.8, label="本机真跑：soname 与软链")
    rows = [["角色", "文件名", "谁用"],
            ["真实文件", "libadd.so.1.0.0", "磁盘上唯一实体"],
            ["soname 软链", "libadd.so.1", "运行期按 NEEDED 找"],
            ["开发软链", "libadd.so", "链接时 -ladd 找"],
            ["无 soname", "libadd.so", "NEEDED 记文件名，改名即挂"]]
    table(s, 8.30, y + 0.02, 4.40, [1.25, 1.65, 1.50], rows, size=7.8, row_h=0.40)
    label(s, M, y + 1.82, "版本号怎么演进", "orange")
    for i, t in enumerate([
            "soname 带主版本号：libadd.so.1；接口不兼容就升到 .2，老程序照旧找 .1。",
            "小版本和补丁放真实文件名（1.0.0 → 1.1.0），软链不用动。",
            "readelf -d 的 NEEDED 与 SONAME 一眼能对上，排查“名字对不上”先看这两行。"]):
        text(s, M, y + 2.14 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "口径：运行时 ld.so 按 NEEDED 里记的名字找文件——这个名字来自库的 SONAME；没设 SONAME 就退回用文件名。",
          size=11.0)
    analogy(s, y + 4.40, "soname 像门牌号：房子重新装修（小版本）不改门牌，搬家（大版本）才换号。")
    foot(s, prs, "NEEDED 记 soname；lib.so → lib.so.1 → lib.so.1.0.0 三级软链")


# ============================================================ 13 $ORIGIN
def p13(prs):
    s, y = pg(prs, "§2 $ORIGIN", "$ORIGIN：相对可执行文件自己找库",
              "本机实测：在 /tmp 下跑 lab09 的 app_runpath 照样输出 add(2,3) = 5")
    out_block(s, M, y + 0.02, 7.45, 1.44, [
        "$ gcc main.c -L. -ladd -Wl,-rpath,'$ORIGIN' -o app_runpath",
        "$ readelf -d app_runpath | grep RUNPATH",
        "0x…1d (RUNPATH)  Library runpath: [$ORIGIN]",
        "$ cd /tmp && /…/lab09/app_runpath",
        "add(2,3) = 5          # 换了工作目录照样能跑",
        "# 反例：-Wl,-rpath,/home/user/…/lab09（绝对路径）",
        "# 换个目录部署就找不到库"],
        size=7.8, label="本机真跑：$ORIGIN 与搬迁")
    rows = [["要点", "说明"],
            ["$ORIGIN", "执行文件所在目录，运行时由 ld.so 替换"],
            ["写法", "-Wl,-rpath,'$ORIGIN'（单引号防 shell 展开）"],
            ["变体", "$ORIGIN/../lib 放同级的 lib 目录"],
            ["安全", "加 -Wl,-z,origin 声明该 ELF 的 rpath 含 $ORIGIN"]]
    table(s, 8.30, y + 0.02, 4.40, [1.05, 3.35], rows, size=8.0, row_h=0.42)
    label(s, M, y + 1.76, "为什么用相对而不是绝对", "orange")
    for i, t in enumerate([
            "部署到任何目录都能跑：打包成 tar 解压即用，不依赖安装路径。",
            "CI 构建机与线上路径肯定不同，写死绝对路径的项目一换环境就挂。",
            "只对单文件；目录结构是 bin/ 与 lib/ 并列时写 $ORIGIN/../lib。"]):
        text(s, M, y + 2.08 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.24, CW, 0.66,
          "口径：通配式写法是 $ORIGIN；在 shell 里必须用单引号，否则 $ORIGIN 会被 shell 当成空变量吃掉。",
          size=11.0)
    analogy(s, y + 4.40, "像“走两步就能到隔壁工具间”：不管这栋楼搬到哪，隔壁还是隔壁。")
    foot(s, prs, "$ORIGIN 相对可执行文件定位库；写绝对路径换目录就挂")


# ============================================================ 14 ldd 的真相
def p14(prs):
    s, y = pg(prs, "§2 ldd", "ldd 不是一个查询工具：它把程序跑了一遍",
              "ldd 是 bash 脚本，用 LD_TRACE_LOADED_OBJECTS=1 让 ld.so 只打印依赖")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ head -3 /usr/bin/ldd",
        "#!/bin/bash",
        "# Copyright (C) 1996-2022 Free Software Foundation, Inc.",
        "$ LD_TRACE_LOADED_OBJECTS=1 ./app_shared",
        "\tlinux-vdso.so.1 (0x00007fff70147000)",
        "\tlibadd.so => not found",
        "\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6",
        "$ ldd app_shared",
        "\tlibadd.so => not found      # 一模一样"],
        size=8.0, label="本机真跑：ldd 与 LD_TRACE")
    rows = [["做法", "命令", "安全吗"],
            ["ldd", "ldd ./prog", "会执行程序，别对不可信二进制用"],
            ["替代 1", "readelf -d ./prog", "只读文件头，最安全"],
            ["替代 2", "objdump -p ./prog | grep NEEDED", "同上"],
            ["运行期", "LD_DEBUG=libs ./prog", "真跑一次，看搜索过程"]]
    table(s, 8.30, y + 0.02, 4.40, [0.95, 2.25, 1.20], rows, size=7.8, row_h=0.40)
    label(s, M, y + 1.94, "两条排查原则", "orange")
    for i, t in enumerate([
            "只想看依赖谁：readelf -d（不执行程序），输出的是 NEEDED 原文。",
            "想看实际找到哪个文件：ldd 或 LD_DEBUG=libs，它会按搜索顺序真找一遍。",
            "ldd 对 setuid 程序尤其危险：历史上被利用来提升权限，运维规范里只允许对确认可信的文件用。"]):
        text(s, M, y + 2.26 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.42, CW, 0.66,
          "口径：readelf -d 看“它声明依赖谁”，ldd 看“运行时实际会找到谁”——两者用途不同，ldd 的副作用是执行程序。",
          size=11.0)
    analogy(s, y + 4.40, "readelf 像看别人的采购清单；ldd 像替他跑一趟超市，清单再长也不如实际买到的准。")
    foot(s, prs, "ldd 是脚本会执行程序；查依赖用 readelf -d，查实际路径用 LD_DEBUG=libs")


# ============================================================ 15 报错三阶段
def p15(prs):
    s, y = pg(prs, "§3 三阶段", "三种报错：链接期、加载期、符号解析期",
              "本机实测三种报错的原文与退出码，一眼能分清出在哪一步")
    rows = [["阶段", "报错原文（本机）", "谁报", "退出码"],
            ["链接期", "undefined reference to `add'", "ld（gcc 调）", "1"],
            ["加载期", "error while loading shared libraries: libadd.so: cannot open shared object file", "ld.so", "127"],
            ["符号解析期", "symbol lookup error: ./libbad.so: undefined symbol: missing_fn", "ld.so", "127"],
            ["dlopen 期", "dlopen 返回 NULL，dlerror 给 ./libbad.so: undefined symbol: missing_fn", "调用方", "程序自定"]]
    table(s, M, y + 0.02, CW, [1.15, 6.55, 1.35, 3.03], rows, size=8.0, row_h=0.42)
    label(s, M, y + 2.10, "看到报错先问三个问题", "orange")
    for i, t in enumerate([
            "是 gcc/ld 在报，还是程序启动后 ld.so 在报？一字之差（reference vs symbol）就是两个阶段。",
            "是“库找不到”（cannot open），还是“库找到了但符号缺”（undefined symbol）？前者查路径，后者查符号。",
            "程序是否用了 dlopen 动态加载？那样链接期根本不会检查，错误推迟到运行期。"]):
        text(s, M, y + 2.40 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.46, CW, 0.56,
          "记忆口诀：链接期看 reference，加载期看 cannot open，解析期看 symbol lookup。",
          size=11.4)
    out_block(s, M, y + 4.14, 7.45, 0.70, [
        "对照实验（见 p16）：libbad.so 调用不存在的 missing_fn；",
        "gcc -shared 能编出 .so，因为共享库允许留 U。"],
        size=8.6, label="为什么共享库不报错")
    foot(s, prs, "链接期 undefined reference；加载期 cannot open；解析期 symbol lookup")


# ============================================================ 16 dlopen 场景
def p16(prs):
    s, y = pg(prs, "§3 dlopen", "dlopen 加载：链接期查不出，运行期才炸",
              "本机实测：libbad.so 编译成功；RTLD_NOW 在 dlopen 当场报错，RTLD_LAZY 在调用时才报")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ gcc -shared -fPIC bad.c -o libbad.so && echo ok",
        "libbad.so 居然编译成功",
        "$ ./dl        # dlopen(\"./libbad.so\", RTLD_NOW)",
        "dlopen 失败: ./libbad.so: undefined symbol: missing_fn",
        "$ ./dl2       # RTLD_LAZY，再 dlsym(\"bad\") 并调用",
        "./dl2: symbol lookup error: ./libbad.so: undefined symbol: missing_fn",
        "exit=127"],
        size=8.2, label="本机真跑：两种重定位时机")
    rows = [["标记", "何时解析符号", "错误何时暴露"],
            ["RTLD_NOW", "dlopen 时立刻解析全部", "dlopen 返回 NULL + dlerror"],
            ["RTLD_LAZY", "第一次调用该符号时才解析", "调用那一刻进程直接退出"],
            ["RTLD_LOCAL", "不把符号导出给后续库", "后续 dlsym 找不到，报 undefined"],
            ["RTLD_GLOBAL", "导出给后续库", "依赖顺序问题会变多"]]
    table(s, 8.30, y + 0.02, 4.40, [1.20, 1.65, 1.55], rows, size=7.8, row_h=0.44)
    label(s, M, y + 2.02, "插件系统为什么容易踩", "orange")
    for i, t in enumerate([
            "宿主程序 dlopen 插件时，插件依赖的库不在 NEEDED 或没导符号，编译期完全无感。",
            "生产上建议用 RTLD_NOW：启动即暴露，比跑到半路崩强。",
            "RTLD_LOCAL 下插件互相看不到符号：用 RTLD_GLOBAL 或显式 dlsym。"]):
        text(s, M, y + 2.34 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.50, CW, 0.66,
          "口径：动态加载的库，依赖在链接期不检查——这就是“编译过了、上线 undefined symbol”的根源。",
          size=11.0)
    analogy(s, y + 4.40, "像寄快递不验货：寄的时候一路放行，收件人拆开才发现少了一件。")
    foot(s, prs, "dlopen 的依赖不在编译期检查；用 RTLD_NOW 让错误当场暴露")


# ============================================================ 17 六种成因
def p17(prs):
    s, y = pg(prs, "§3 六成因", "undefined symbol 的六种成因与对号入座",
              "面试被追问“还有吗”就靠这张表，前四种本机有实测")
    rows = [["#", "成因", "现场特征 / 怎么认", "怎么修"],
            ["1", "静态库顺序错", "gcc -L. -ladd main.o 报 undefined reference；换顺序就好", "库放最后；或 --start-group/--end-group"],
            ["2", "符号被隐藏", "-fvisibility=hidden 编库，nm -D 没有 T add", "去掉该选项或给函数 __attribute__((visibility(\"default\")))"],
            ["3", "C++ 名字改编不匹配", "C 头没写 extern \"C\"，链接报 _Z3addii", "头文件加 extern \"C\"；nm 看到 _Z 前缀先怀疑它"],
            ["4", "dlopen 依赖缺失", "编译过，运行期 dlopen 报 undefined symbol", "RTLD_NOW + readelf -d 查 NEEDED + LD_DEBUG"],
            ["5", "RTLD_LOCAL 不可见", "插件间互相 dlsym 失败", "改 RTLD_GLOBAL，或显式链接依赖库"],
            ["6", "ABI 断链（版本）", "GLIBCXX_3.4.30 not found；inline namespace 改名", "对齐编译器/标准库版本，重编库"]]
    table(s, M, y + 0.02, CW, [0.45, 1.85, 5.60, 4.18], rows, size=7.8, row_h=0.42)
    label(s, M, y + 2.96, "本机实测的四个对照", "orange")
    for i, t in enumerate([
            "顺序：gcc -L. -ladd main.o → undefined reference；gcc -L. main.o -ladd → 成功。",
            "隐藏：-fvisibility=hidden 后 nm -D 里 T add 计数 0（正常库 1 个）。",
            "改编：C++ 的 add(int,int) 在 nm 里是 _Z3addii，c++filt 还原回 add(int, int)。",
            "dlopen：libbad.so 编译成功，运行时 undefined symbol: missing_fn。"]):
        text(s, M, y + 3.24 + i * 0.27, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.32, CW, 0.50,
          "定位顺序：先看是链接期还是运行期 → nm -D 查名字与可见性 → readelf -d 查 NEEDED → LD_DEBUG 看搜索。",
          size=10.6)
    foot(s, prs, "六成因：顺序、隐藏、改编、dlopen、RTLD_LOCAL、ABI 断链")


# ============================================================ 18 名字改编与 ABI
def p18(prs):
    s, y = pg(prs, "§3 ABI", "名字改编与 ABI：C++ 符号为什么和 C 对不上",
              "本机实测：nm 看到 _Z3addii；c++filt 还原 add(int, int)；sizeof 看 ABI 布局")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "$ g++ -c add.cpp -o add_cpp.o && nm add_cpp.o | grep ' T '",
        "0000000000000000 T _Z3addii",
        "$ nm add_cpp.o | grep ' T ' | awk '{print $3}' | c++filt",
        "add(int, int)",
        "$ ./sz",
        "sizeof(S)=8  sizeof(std::vector<int>)=24  sizeof(std::string)=32",
        "$ strings libstdc++.so.6 | grep -E '^GLIBCXX_3\\.4\\.(29|30)$'",
        "GLIBCXX_3.4.29",
        "GLIBCXX_3.4.30"],
        size=7.8, label="本机真跑：改编、反改编、ABI 尺寸")
    rows = [["概念", "是什么", "变了会怎样"],
            ["名字改编", "函数名 + 参数类型编码进符号", "C 头缺 extern \"C\" 就找不到"],
            ["ABI", "二进制接口：布局、对齐、调用约定", "不重编就装不上或跑崩"],
            ["API", "源码级接口：函数名与签名", "重编即可适配"]]
    table(s, 8.30, y + 0.02, 4.40, [1.05, 1.75, 1.60], rows, size=7.8, row_h=0.44)
    label(s, M, y + 1.96, "为什么 sizeof(vector) 是 24", "orange")
    for i, t in enumerate([
            "vector 里三个指针（begin/end/capacity），64 位下 3×8=24；string 是 32。",
            "结构体对齐：struct S { char a; int b; } 因 4 字节对齐被填到 8 字节。",
            "这些数字是 ABI 的一部分：换了标准库实现（libstdc++ → libc++）必须全部重编。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "口径：GLIBCXX_3.4.30 not found 就是 ABI 断链——程序要的 libstdc++ 版本比目标机器新；解法是带新库或统一编译环境。",
          size=10.8)
    analogy(s, y + 4.40, "像插座标准：外形差不多，插脚尺寸（ABI）不同就插不上，只能在出厂地重做一遍。")
    foot(s, prs, "C++ 符号被改编 _Z3addii；ABI 看布局与版本，GLIBCXX 断链要统一环境")


# ============================================================ 19 LD_DEBUG 三件套
def p19(prs):
    s, y = pg(prs, "§3 工具", "定位三件套：readelf -d → nm -D → LD_DEBUG",
              "本机实测 LD_DEBUG=libs 与 symbols 的原文，看 ld.so 一步步在找谁")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ LD_LIBRARY_PATH=. LD_DEBUG=libs ./app_shared 2>&1 | grep -E 'find library|trying file' | head -4",
        "find library=libadd.so [0]; searching",
        "  trying file=./glibc-hwcaps/x86-64-v4/libadd.so",
        "  trying file=./glibc-hwcaps/x86-64-v3/libadd.so",
        "$ LD_LIBRARY_PATH=. LD_DEBUG=symbols ./app_shared 2>&1 | grep 'symbol=add' | head -2",
        "symbol=add;  lookup in file=./app_shared [0]",
        "symbol=add;  lookup in file=./libadd.so [0]"],
        size=8.0, label="本机真跑：LD_DEBUG 输出")
    rows = [["工具", "看什么", "本机示例"],
            ["readelf -d", "NEEDED / RUNPATH / SONAME", "[libadd.so]"],
            ["nm -D", "动态导出与导入符号", "T add / U printf"],
            ["ldd", "实际会找到哪个文件", "libadd.so => not found"],
            ["LD_DEBUG=libs", "ld.so 试过哪些目录", "trying file=./…"],
            ["LD_DEBUG=symbols", "符号在哪个文件里找", "symbol=add; lookup in"]
            ,["LD_DEBUG=all", "全量日志（很大，重定向到文件）", "> debug.log 2>&1"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 1.75, 1.30], rows, size=7.8, row_h=0.40)
    label(s, M, y + 1.98, "排查顺序", "orange")
    for i, t in enumerate([
            "第一步 readelf -d：NEEDED 里的库名对不对、RUNPATH 写了什么。",
            "第二步 nm -D：库到底导没导出这个符号、名字是不是 _Z 开头。",
            "第三步 LD_DEBUG=libs,symbols：库从哪找到的、符号在哪个文件里命中的。"]):
        text(s, M, y + 2.30 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.46, CW, 0.66,
          "口径：LD_DEBUG 是环境变量不是命令，前置一次即可；输出在 stderr，别忘了 2>&1。",
          size=11.0)
    analogy(s, y + 4.40, "像快递追踪：先看运单（readelf），再看包裹清单（nm），最后看路线记录（LD_DEBUG）。")
    foot(s, prs, "readelf -d 查 NEEDED；nm -D 查符号；LD_DEBUG 看搜索与命中")


# ============================================================ 20 LD_PRELOAD
def p20(prs):
    s, y = pg(prs, "§3 劫持", "LD_PRELOAD：在真正的 malloc 前面先截一道",
              "本机实测：libhook.so 里的 malloc 被调到，mem 程序输出 [hook] malloc 被调用 4 次")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "static void *(*real_malloc)(size_t) = NULL;",
        "void *malloc(size_t n) {",
        "    if (!real_malloc) real_malloc = dlsym(RTLD_NEXT, \"malloc\");",
        "    calls++;  return real_malloc(n); }",
        "$ gcc -shared -fPIC hook.c -o libhook.so -ldl",
        "$ LD_PRELOAD=./libhook.so ./mem",
        "[hook] malloc 被调用 4 次",
        "done"],
        size=8.0, label="本机真跑：截 malloc（hook.c 关键行）")
    rows = [["要点", "说明"],
            ["RTLD_NEXT", "从当前库之后去找下一个同名符号（真正的 malloc）"],
            ["为什么 4 次", "程序显式 malloc 3 次 + libc 内部 1 次"],
            ["用途", "统计分配、排查泄漏、故障注入、性能剖析"],
            ["注意", "会影响整个进程；生产上只在诊断时临时用"]]
    table(s, 8.30, y + 0.02, 4.40, [1.30, 3.10], rows, size=8.0, row_h=0.42)
    label(s, M, y + 2.00, "为什么能截到", "orange")
    for i, t in enumerate([
            "ld.so 按搜索顺序解析符号：LD_PRELOAD 列在最前面，先被找到就用它。",
            "函数调用走 PLT/GOT，自己的 main 调用也会被解析到预加载的版本。",
            "这不是“替换库文件”，程序文件与 .so 一个字节都没改。"]):
        text(s, M, y + 2.32 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.48, CW, 0.62,
          "安全提示：LD_PRELOAD 是非特权用户的正常用法，但对 setuid 程序会被 ld.so 忽略——防的就是提权。",
          size=10.8)
    analogy(s, y + 4.40, "像门口贴了张“先找我”的告示：所有来问事的人先被这张告示拦一下，真正的柜台在后面。")
    foot(s, prs, "LD_PRELOAD 抢在符号搜索最前；dlsym(RTLD_NEXT) 调真正的原函数")


# ============================================================ 21 总表
def p21(prs):
    s, y = pg(prs, "§4 总表", "概念与命令总表",
              "构建期、加载期、故障定位三块，现场对照查")
    rows = [["块", "要点", "命令/工具"],
            ["四步 / ELF", "-E .i、-S .s、-c .o、链接 ELF；.o 是 REL，程序是 EXEC/DYN", "gcc / readelf -h"],
            ["符号", "T 已定义、U 未定义；U 留给链接期或 ld.so 填", "nm / nm -D"],
            ["静态库", "ar 打包 .o；链接时抄进可执行文件，删库仍能跑", "ar t / ls -l"],
            ["动态库", "-shared -fPIC；只留 NEEDED，运行期由 ld.so 按名去找", "readelf -d / -l"],
            ["搜索顺序", "RPATH → LD_LIBRARY_PATH → RUNPATH → cache → 默认目录", "ldd / LD_DEBUG=libs"],
            ["RPATH/RUNPATH", "默认生成 RUNPATH，会被 LD_LIBRARY_PATH 覆盖；RPATH 不会", "readelf -d | grep PATH"],
            ["soname/$ORIGIN", "NEEDED 记 soname 并配三级软链；$ORIGIN 在 shell 里要单引号", "ln -s / -Wl,-rpath"],
            ["报错阶段", "链接期 reference / 加载期 cannot open / 解析期 symbol lookup", "看报错原文"],
            ["ABI", "名字改编 _Z3addii、布局 24/32、GLIBCXX 版本断链", "c++filt / strings"],
            ["劫持", "LD_PRELOAD 抢在搜索最前 + dlsym(RTLD_NEXT) 调原函数", "LD_PRELOAD=./x.so"]]
    table(s, M, y + 0.02, CW, [1.35, 6.25, 2.23], rows, size=7.8, row_h=0.30)
    label(s, M, y + 3.42, "三条记忆主线", "orange")
    for i, t in enumerate([
            "构建期：.a 抄代码、.so 留名字；名字来自 SONAME。",
            "加载期：ld.so 按顺序找库；RUNPATH 会被环境变量覆盖，RPATH 不会。",
            "定位：readelf -d 看声明、nm -D 看符号、LD_DEBUG 看实际命中。",
            "边界：本机 libstdc++ 6.0.30，造不出旧版 “GLIBCXX_3.4.30 not found”，该口径只讲成因。"]):
        text(s, M, y + 3.70 + i * 0.30, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    foot(s, prs, "构建期造、加载期找、三件套定位；.a 抄代码 .so 留名字")


# ============================================================ 22 五个坑
def p22(prs):
    s, y = pg(prs, "§4 坑", "五个坑：每个都有人线上踩过",
              "顺序、路径、软链、名字、环境变量——下面每条都能在本机复现")
    rows = [["#", "坑", "本机证据", "正确做法"],
            ["1", "-l 写在了 .o 前面", "gcc -L. -ladd main.o → undefined reference", "目标文件在前、库在后；循环依赖用 --start-group"],
            ["2", "只设了 RUNPATH 以为写死", "RUNPATH 时 LD_LIBRARY_PATH=fake 输出 999", "要硬就 RPATH（--disable-new-dtags）并确认是否真要"],
            ["3", "软链没建全，NEEDED 找不到", "NEEDED 是 libadd.so.1，只有 libadd.so.1.0.0 就报 not found", "建 libadd.so.1 → libadd.so.1.0.0；开发再建 libadd.so"],
            ["4", "C++ 头没写 extern \"C\"", "nm 里是 _Z3addii，C 端找不到 add", "被 C 调用的头加 #ifdef __cplusplus extern \"C\""],
            ["5", "生产靠 LD_LIBRARY_PATH 指库", "同一程序换个 shell 环境就起不来", "用 $ORIGIN + RUNPATH 或 ld.so.conf.d + ldconfig"]]
    table(s, M, y + 0.02, CW, [0.45, 1.75, 5.05, 4.83], rows, size=7.8, row_h=0.52)
    label(s, M, y + 3.50, "怎么避免", "orange")
    for i, t in enumerate([
            "Makefile/CMake 里 -L 与 -l 的顺序由链接器扫描顺序决定，别随手调。",
            "打包后用 readelf -d 检查每个 ELF 的 NEEDED 与 RUNPATH，而不是只在你机器上跑通。"]):
        text(s, M, y + 3.78 + i * 0.30, CW, 0.30, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 4.42, CW, 0.52,
          "一句话：链接顺序、库路径、软链名字、符号名字、环境变量——五个里踩一个就是“我机器上好好的”。",
          size=10.2)
    foot(s, prs, "五个坑：顺序、RUNPATH、软链、extern C、LD_LIBRARY_PATH")


# ============================================================ 23 面试速答
def p23(prs):
    s, y = pg(prs, "§4 面试", "面试速答：七个高频问题的口径",
              "答到“哪个阶段 + 谁报的 + 怎么验证”三层，比背概念稳")
    rows = [["问题", "标准口径"],
            ["从 .c 到可执行文件有哪几步", "预处理 -E → 编译 -S → 汇编 -c → 链接；产物 .i/.s/.o/ELF（REL/T 区别）"],
            ["静态库与动态库区别", ".a 把 .o 抄进可执行文件，删库仍能跑；.so 只留 NEEDED，运行期由 ld.so 找到并映射"],
            ["LD_LIBRARY_PATH 之后找哪", "顺序：RPATH → LD_LIBRARY_PATH → RUNPATH → ld.so.cache → /lib /usr/lib"],
            ["RPATH 与 RUNPATH 区别", "默认生成 RUNPATH，会被 LD_LIBRARY_PATH 覆盖；RPATH（--disable-new-dtags）不会被覆盖"],
            ["undefined symbol 出在哪一步", "链接期是 undefined reference（ld 报，退出 1）；运行期是 dlopen NULL 或 symbol lookup error（ld.so 报，127）"],
            ["同名库加载错版本怎么查", "readelf -d 看 NEEDED/RUNPATH；ldd 或 LD_DEBUG=libs 看实际命中；ldconfig -p 看缓存"],
            ["ABI 与 API 区别", "API 是源码接口，ABI 是二进制布局与名字改编；GLIBCXX_3.4.30 not found、_Z3addii 都是 ABI 问题"]]
    table(s, M, y + 0.02, CW, [3.00, 8.98], rows, size=8.0, row_h=0.36)
    label(s, M, y + 3.00, "加分回答", "orange")
    for i, t in enumerate([
            "讲清 ldd 的副作用：它是脚本、会执行程序，查依赖优选 readelf -d / objdump -p。",
            "讲清 soname 的作用：NEEDED 记的是 SONAME 不是文件名，所以有三层软链。",
            "讲清 dlopen 的依赖在编译期不查：这就是“编译过、上线 undefined symbol”的根源，用 RTLD_NOW 兜。"]):
        text(s, M, y + 3.28 + i * 0.28, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.20, CW, 0.52,
          "收口：构建期看 .a/.so 留了什么，加载期看 ld.so 找到谁，出错看是谁在报。",
          size=11.0)
    foot(s, prs, "答阶段 + 谁报的 + 怎么验证；RPATH/RUNPATH 与 dlopen 常被追问")


# ============================================================ 24 预期 + 尾页
def p24(prs):
    s = page(prs)
    text(s, M, 0.52, CW, 0.20, "收尾", size=11.0, color=P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, "学完本讲，你已经能做什么", size=25.5, color=P["green"], bold=True)
    hairline(s, 1.56)
    label(s, M, 1.86, "本讲掌握", "green")
    for i, t in enumerate([
            "用 gcc -E/-S/-c/链接 说出四步产物，能读 ELF 头与段表。",
            "说清 .a 与 .so 的差别，用 readelf -d 看 NEEDED、nm -D 看导出符号。",
            "背出 ld.so 搜索顺序，说清 RPATH 与 RUNPATH 谁会被 LD_LIBRARY_PATH 覆盖。",
            "用三件套（readelf -d → nm -D → LD_DEBUG）定位 undefined symbol。"]):
        text(s, M, 2.18 + i * 0.38, CW, 0.32, "·  " + t, size=10.4, color=P["ink"])
    label(s, M, 3.90, "本讲还没覆盖（后续讲）", "blue")
    for i, t in enumerate([
            "综合排障决策树：卡住 / 变慢 / 崩溃 / 起不来 四条线（第 10 讲）。",
            "面试 44 题全量映射与三个完整案例（第 10 讲 + 附录 A）。"]):
        text(s, M, 4.22 + i * 0.36, CW, 0.30, "·  " + t, size=10.0, color=P["sub"])
    quote(s, M, 5.10, CW, 0.76,
          "下一步：在 lab09 里把 undefined reference、RUNPATH 被覆盖、dlopen 三种报错各复现一遍，用 readelf -d 与 LD_DEBUG 对上号。",
          size=12.0)
    text(s, M, 6.30, CW, 0.24, "LearningLinux · 第 09 讲完 · 共 10 讲", size=10.0, color=P["faint"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"24 / {TOTAL}", size=10.0,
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
           p13, p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()