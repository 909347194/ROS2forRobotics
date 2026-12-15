# -*- coding: utf-8 -*-
"""04-Shell 脚本（26 页，教材式）

四节：脚本骨架 → 出错会不会停 → 三个能上生产的小脚本 → 收口。
所有输出为本机真跑（Ubuntu 22.04.5，bash 5.1.16，实验目录 /tmp/lx05）。

关键实测（页面逐字引用）：
  BASHPID          -> 当前 shell 2413 / bash x.sh 2416 / ./x.sh 2419 / source 2413
  ./hello.sh       -> Permission denied（缺 x 位）
  v = 1            -> v: command not found
  [ -n $v ]        -> [: a: binary operator expected（v="a b"）
  [ 1 = 1 && 2=2 ] -> [: missing `]'；[[ ]] 通过
  read（不加 -r）   -> a\\b 变成 ab
  set -e 十条       -> 六条会停、四条不停；x=$(false) 实测会停（流传的说法不成立）
  local x=$(false) -> 不停（local 的返回码恒 0）
  false|true       -> 0；pipefail 后 1
  trap TERM        -> 143 + EXIT 清理；后台进程 kill -INT 无反应（默认忽略 SIGINT）
  mktemp           -> /tmp/tmp.hMuzr1dv4c，权限 600；-d 是 700
  getopts          -> -x 未知参数 / -f 缺参数 / 剩余参数 extra1 extra2
  for f in $(ls)   -> a b 1.txt 被拆成 3 段；for f in *.txt 正常
  xargs -P1 vs -P4 -> 4.033s vs 1.018s
  v=被 g 改了      -> 先赋值再执行命令 g = 无限递归，Segmentation fault 139
  shellcheck       -> lint.sh 6 条告警退出 1；report.sh health.sh 零告警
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
                   "docs", "LearningLinux", "04-Shell脚本.pptx")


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
    text(s, 1.05, 1.24, 10.0, 0.24, "LearningLinux · 第 04 讲 / 共 10 讲", size=11.5,
         color=P["orange"], bold=True)
    text(s, 1.05, 1.58, 11.4, 0.92, "Shell 脚本", size=44, color=P["green"], bold=True)
    text(s, 1.05, 2.56, 11.6, 0.40,
         "难点不是语法，是“出错的时候它到底会停还是会装作没事”",
         size=20, color=P["sub"])
    hairline(s, 3.30, 1.05, 10.9)
    trio = [("4", "节", "骨架 → 出错语义 → 三个脚本 → 收口"),
            ("26", "页", "set -e 十条边界逐条实测"),
            ("70", "分钟", "正文 48 + 动手 22")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.58, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.14, 10.9, 0.76,
          "脚本写错最贵的不是报错，是它安静地做了一半，然后退出码 0。", size=14)
    text(s, 1.05, 6.22, 10.9, 0.24,
         "输出为本机真跑（Ubuntu 22.04.5 / bash 5.1.16），实验在 /tmp/lx05",
         size=10.0, color=P["line"])
    text(s, 1.05, 6.50, 9.4, 0.24,
         "Windows 只作页脚类比，不作讲解主线。", size=10.0, color=P["line"])
    text(s, W - M - 1.2, 6.50, 1.2, 0.24, f"04 / {TOTAL}", size=10.0,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ================================================================= 02 路线
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：先说清楚“一个脚本是什么”，再研究“错了停不停”",
              "§1 骨架、§2 出错语义、§3 三个真脚本、§4 收口")
    secs = [("§1", "脚本骨架", "p4–p9", "shebang / 变量 / 参数 / 判断 / 循环", "green"),
            ("§2", "出错会停吗", "p10–p16", "set -e 十边界、pipefail、trap、getopts", "orange"),
            ("§3", "三个小脚本", "p17–p21", "批量改名、日志日报、健康检查、并行", "blue"),
            ("§4", "收口", "p22–p26", "总表、六个坑、四个任务", "teal")]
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
    label(s, M, y + 1.40, "读法", "orange")
    for i, t in enumerate([
            "§1 只讲“语法里真正会咬人的地方”，不讲 if/for 的常规写法（那部分你自己看文档更快）。",
            "§2 是本讲的重头：set -e 有六条会停、四条不停，背不下来就会写出“装作成功”的脚本。",
            "§3 三个脚本都带 set -uo pipefail、都有退出码、都能直接改成你的运维脚本。"]):
        text(s, M, y + 1.68 + i * 0.32, CW, 0.28, "·  " + t, size=10.4, color=P["sub"])
    quote(s, M, y + 2.76, CW, 0.62,
          "本讲所有输出都在 /tmp/lx05 里真跑过；凡是“实测和网上说法不一致”的地方，我标出来并给证据。",
          size=11.6)
    label(s, M, y + 3.54, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "同一个脚本，bash x.sh、./x.sh、source x.sh 有什么本质区别？（p4：进程号直接给你看）",
            "set -e 为什么不是“出错就停”的保险？（p10：十条边界，六停四停）",
            "你的脚本被人 kill 的时候，/tmp 里的临时文件还在吗？（p13：trap + mktemp）"]):
        text(s, M, y + 3.82 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=10.0, color=P["sub"])
    foot(s, prs, "四节 = 长什么样、错了怎么办、拿来干什么、怎么记")


# ================================================================= 03 地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "第 04 讲把前三讲的命令装进“能重复跑”的容器里")
    rows = [["", "讲次", "状态"],
            ["01", "认识 Linux：内核、文件树与命令执行", "完成 26 页"],
            ["02", "文件、inode 与权限", "完成 29 页"],
            ["03", "文本处理与管道", "完成 28 页"],
            ["04", "Shell 脚本", "← 本讲 26 页"],
            ["05", "进程与信号", "trap 的下半场"],
            ["06", "服务、定时与环境", "24 页"],
            ["07", "两个急救入口", "24 页"],
            ["08", "内核视角", "28 页"],
            ["09", "编译链接与动态库", "24 页"],
            ["10", "排障与面试收口", "26 页"]]
    table(s, M, y + 0.02, 7.4, [0.9, 4.7, 1.8], rows, size=9.4, row_h=0.34,
          mono_cols=(0,), bold_first=False)
    rx = 8.35
    label(s, rx, y + 0.02, "为什么排在第四", "orange")
    for i, t in enumerate([
            "前三讲是“一条命令做一件事”，这一讲开始“一串命令按条件做”",
            "04 讲的 trap、退出码、信号，是 05 讲进程与信号的引子",
            "06 讲的开机自启、07 讲的日志轮转，最后都落成脚本",
            "面试最爱问的“你写过什么自动化”，答案来自这一讲"]):
        text(s, rx, y + 0.30 + i * 0.52, 4.35, 0.44, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.94, CW, 0.56,
          "往前接：03 讲的管道是“料”，这一讲是“锅”；往后接：05 讲把脚本放进进程树里看。",
          size=11.4)
    foot(s, prs, "第 4 讲：从“会敲命令”跨到“会写能重复跑的东西”")


# ================================================================= 04 shebang 与三种跑法
def p04(prs):
    s, y = pg(prs, "§1 骨架", "一个脚本文件到底是什么：三行代码，三种跑法，三个进程号",
              "别急着写 if，先搞清楚“你敲的那行字，最后是哪个进程在执行”")
    out_block(s, M, y + 0.02, 7.45, 1.80, [
        "$ cat hello.sh",
        "#!/bin/bash",
        "echo \"脚本里的 BASHPID=$BASHPID\"",
        "$ echo \"当前 shell 的 BASHPID=$BASHPID\"",
        "当前 shell 的 BASHPID=2413",
        "$ bash hello.sh      → 脚本里的 BASHPID=2416",
        "$ ./hello.sh         → Permission denied（没 x 位）",
        "$ chmod +x hello.sh && ./hello.sh  → 2419",
        "$ source hello.sh    → 2413   ← 和当前 shell 同一个",
    ], size=7.4, label="实测：同一个文件，三种跑法，三个不同的进程号")
    rx = 8.30
    label(s, rx, y + 0.02, "三种跑法差在哪", "green")
    for i, (t, d) in enumerate([
            ("bash x.sh", "起子进程，不需要 x 位；脚本里 cd 不影响你"),
            ("./x.sh", "起子进程，必须有 x 位，首行 shebang 决定用谁跑"),
            ("source x.sh", "不开子进程，直接在你当前 shell 里逐行执行")]):
        text(s, rx, y + 0.30 + i * 0.54, 4.35, 0.22, t, size=9.4, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.54, 4.35, 0.34, d, size=8.2, color=P["sub"])
    rows = [["", "bash x.sh", "./x.sh", "source x.sh"],
            ["新进程", "是（2416）", "是（2419）", "否（2413）"],
            ["需要 x 位", "不需要", "必须", "不需要"],
            ["变量能留下", "不能", "不能", "能"],
            ["脚本里 cd 影响你", "不影响", "不影响", "影响"]]
    table(s, M, y + 1.96, 7.45, [2.15, 1.75, 1.80, 1.75], rows, size=9.0, row_h=0.32)
    label(s, 8.30, y + 1.96, "shebang 两个硬规则", "orange")
    for i, t in enumerate([
            "必须是文件第一行、前两个字节：#!",
            "#!/usr/bin/env bash 更可移植（找 PATH 里的），写绝对路径更快更可控"]):
        text(s, 8.30, y + 2.24 + i * 0.56, 4.35, 0.50, "·  " + t, size=8.4, color=P["sub"])
    label(s, M, y + 3.78, "三个进程号，一张图记住", "green")
    chips = [("2413", "你自己这个 shell", "green"),
             ("2416", "bash x.sh 起的子进程", "blue"),
             ("2419", "./x.sh 起的另一个子进程", "blue"),
             ("2413", "source 不换进程，还是你", "orange")]
    cx = M
    for big, txt, tone in chips:
        chip(s, cx, y + 4.06, 2.86, 0.52, big, tone=tone, size=15)
        text(s, cx, y + 4.62, 2.86, 0.24, txt, size=8.6, color=P["sub"])
        cx += 3.06

    foot(s, prs, "三种跑法的差别只有一个：有没有开新进程（看 BASHPID 就知道）")


# ================================================================= 05 变量
def p05(prs):
    s, y = pg(prs, "§1 变量", "变量：等号两边不能有空格，这是硬规定不是风格",
              "再记住 ${} 四件套，90% 的字符串处理都不用调 sed")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ v = 1",
        "bash: line 1: v: command not found",
        "$ v=1; echo \"v=$v\"",
        "v=1",
        "$ name=\"\"; echo \"[${name:-默认名}]\"",
        "[默认名]",
    ], size=7.4, label="实测：空格让赋值变成“把 v 当命令跑”")
    out_block(s, M, y + 1.42, 7.45, 1.15, [
        "$ path=/var/log/app.log",
        "$ echo \"${path##*/}  ${path##*.}  ${path%.*}\"",
        "app.log  log  /var/log/app",
        "$ s=\"hello world\"; echo ${#s}   → 11",
    ], size=7.4, label="实测：${} 四件套（取尾名 / 取扩展名 / 去扩展名 / 取长度）")
    rx = 8.30
    label(s, rx, y + 0.02, "为什么不能有空格", "orange")
    text(s, rx, y + 0.28, 4.40, 1.00,
         "Linux 的赋值是“前缀环境变量”语法：v=1 cmd 意为“带着 v=1 去跑 cmd”。"
         "所以 v = 1 被读成“临时设 v 为空，再执行命令 =，参数 1”，而 = 不是命令。",
         size=8.4, color=P["sub"])
    label(s, rx, y + 1.42, "两条保命习惯", "green")
    for i, t in enumerate([
            "自定义变量全小写或带前缀：PATH / HOME / IFS 改了会连锁崩",
            "取值永远加双引号 \"$v\"，不加会分词 + 通配（p7 有实测报错）",
            "要常量就 declare -r：写错立刻停，比事后查便宜"]):
        text(s, rx, y + 1.70 + i * 0.56, 4.35, 0.50, "·  " + t, size=8.4, color=P["sub"])
    rows = [["写法", "结果", "干什么"],
            ["${v}", "原值", "最常用；引号里也必须写"],
            ["${v:-默认}", "默认值", "未定义或为空时用默认；${v-默认} 只管未定义"],
            ["${v#*/}  ${v##*/}", "去头", "# 最短、## 最长匹配 → 取文件名"],
            ["${v%/*}  ${v%%/*}", "去尾", "% 最短、%% 最长 → 取目录"],
            ["${#v}", "长度", "字符数，不是字节数"],
            ["${v//a/b}", "替换全部", "单个 / 只换第一个"]]
    table(s, M, y + 2.66, 7.45, [2.30, 1.35, 3.80], rows, size=8.6, row_h=0.30, mono_cols=(0,))
    quote(s, 8.30, y + 3.34, 4.40, 0.92,
          "面试常问：${v:-x} 和 ${v-x} 差在哪？前者“为空也算未定义”，后者只认“没设过”。", size=9.2)
    foot(s, prs, "赋值无空格、取值加引号、${} 四件套记熟")


# ================================================================= 06 位置参数
def p06(prs):
    s, y = pg(prs, "§1 参数", "$@ 与 $* 的差别，是脚本世界最经典的一道面试题",
              "不写引号时两者一样；一加引号，一个保留“每个参数是一块”，一个拼成一整块")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ set -- \"a b\" c",
        "$ for x in \"$@\"; do echo \"[$x]\"; done",
        "[a b]",
        "[c]",
        "$ for x in \"$*\"; do echo \"[$x]\"; done",
        "[a b c]",
    ], size=7.4, label="实测：同一个 set -- \"a b\" c，两种写法两种结果")
    rx = 8.30
    label(s, rx, y + 0.02, "记住一句就够", "orange")
    text(s, rx, y + 0.28, 4.40, 0.90,
         "要转发参数，永远写 \"$@\"（带引号）。它能保证“两个参数还是两个参数”；"
         "\"$*\" 会粘成一个，下游再也拆不回来。", size=8.6, color=P["sub"])
    rows = [["变量", "含义", "实测值（set -- 甲 乙 丙）"],
            ["$#", "参数个数", "3"],
            ["$1 … $9", "第 n 个参数", "甲"],
            ["${10}", "第 10 个起必须带花括号", "—"],
            ["$@", "全部参数，可逐个展开", "甲 乙 丙"],
            ["$*", "全部参数，拼成一串", "甲 乙 丙"],
            ["$0", "脚本名（不是你敲的命令）", "hello.sh"],
            ["$?", "上一条命令退出码", "0 成功 / 1 失败"],
            ["$$ 与 $!", "本 shell 的 pid / 最后一个后台进程的 pid", "2413 / 2998"],
            ["shift", "把 $1 扔掉，参数整体左移", "循环取参用"]]
    table(s, M, y + 1.54, 7.45, [1.55, 3.55, 2.35], rows, size=8.6, row_h=0.26, mono_cols=(0,))
    label(s, rx, y + 1.56, "标准开头三行", "green")
    out_block(s, rx, y + 1.84, 4.40, 1.10, [
        "#!/bin/bash",
        "set -uo pipefail",
        "usage(){ echo \"用法: $0 文件\"; }",
        "[ $# -eq 1 ] || { usage; exit 2; }",
    ], size=7.4, label="每个脚本都该这么开头", accent=P["green"])
    text(s, rx, y + 3.04, 4.40, 0.70,
         "参数校验放最前面，并且 exit 2 而不是 1：1 留给“业务失败”，2 专指“用法错”。",
         size=8.4, color=P["sub"])
    quote(s, M, y + 4.20, 7.45, 0.50,
          "一条容易忽略的：$0 是脚本名，不是用户敲的那串命令；要记“谁调用的我”，用 ps -o args= -p $$。",
          size=9.6)
    foot(s, prs, "转发参数只用 \"$@\"；$# 先校验、退出码 2 表示用法错")


# ================================================================= 07 [ ] 与 [[ ]]
def p07(prs):
    s, y = pg(prs, "§1 判断", "[ ] 和 [[ ]] 不是“新旧写法”，是两个不同的解析器",
              "[ 是一个外部命令（/usr/bin/[），[[ 是 bash 关键字——所以行为差一大截")
    out_block(s, M, y + 0.02, 7.45, 1.80, [
        "$ v=\"a b\"; [ -n $v ]",
        "bash: line 1: [: a: binary operator expected",
        "$ v=\"a b\"; [ -n \"$v\" ]   → 通过",
        "$ v=\"a b\"; [[ -n $v ]]     → 通过（不分词）",
        "$ [ 1 = 1 && 2 = 2 ]",
        "bash: line 1: [: missing `]'",
        "$ [[ 1 = 1 && 2 = 2 ]]       → 通过",
        "$ f=app.log; [[ $f == *.log ]] → 匹配（[ ] 里 * 不通配）",
        "$ n=abc; [[ $n =~ ^[0-9]+$ ]]  → 不匹配（=~ 只有 [[ ]] 有）",
    ], size=7.2, label="实测：九行里四种写法在 [ ] 里直接报错")
    rows = [["能力", "[ ]", "[[ ]]"],
            ["变量里有空格", "必须加引号，否则 binary operator expected", "自动不分词，可以不加"],
            ["&& / ||", "要写 -a / -o，还常被当成参数", "直接写 && ||"],
            ["模式匹配 *", "不通配，只做字面比较", "通配（== *.log）"],
            ["正则 =~", "不支持", "支持，捕获组在 BASH_REMATCH"],
            ["< > 比较", "要转义 \\<，否则被当重定向", "直接写 < >"],
            ["本质", "外部命令 /usr/bin/[，多 fork 一次", "bash 关键字，语法级"]]
    table(s, M, y + 1.94, 7.45, [1.75, 3.30, 2.40], rows, size=8.6, row_h=0.30)
    rx = 8.30
    label(s, rx, y + 1.86, "该用哪个", "orange")
    for i, t in enumerate([
            "首行写了 #!/bin/bash：一律用 [[ ]]，没有理由回到 [ ]",
            "要兼容 sh/dash（容器 entrypoint）：只能用 [ ]，且每个变量加引号",
            "数字比较用 (( a > b ))：天然按数值，不用 -gt 记符号",
            "判文件用 -e/-f/-d/-r：这几种两种写法都一样"]):
        text(s, rx, y + 0.30 + i * 0.66, 4.35, 0.60, "·  " + t, size=8.6, color=P["sub"])
    quote(s, M, y + 4.12, 7.45, 0.56,
          "为什么 [ ] 里加引号能救：它靠参数个数判断，\"a b\" 是一个参数，a b 是两个——第二个就会被当成运算符。",
          size=9.4)

    foot(s, prs, "[ 是命令、[[ 是语法；bash 脚本里用 [[ ]]，兼容 sh 时全加引号")


# ================================================================= 08 if 与 case
def p08(prs):
    s, y = pg(prs, "§1 分支", "if 管“是或不是”，case 管“是哪一种”",
              "超过三个分支就别写 if/elif 串了，case 是给“按类型分发”准备的")
    out_block(s, M, y + 0.02, 6.55, 1.42, [
        "for f in app.log db.log note.txt 2026.csv; do",
        "  case $f in",
        "    *.log) echo \"$f -> 日志，走 rotate\" ;;",
        "    *.csv) echo \"$f -> 数据，走导入\" ;;",
        "    *)     echo \"$f -> 其它，跳过\" ;;",
        "  esac",
        "done",
    ], size=7.6, label="脚本（case.sh）", accent=P["blue"])
    out_block(s, 7.40, y + 0.02, 5.30, 1.42, [
        "app.log  -> 日志，走 rotate",
        "db.log   -> 日志，走 rotate",
        "note.txt -> 其它，跳过",
        "2026.csv -> 数据，走导入",
        "",
        "第一个命中的分支就跳出，不会往下比。",
    ], size=7.4, label="实测输出")
    label(s, M, y + 1.56, "if 的三条正确用法", "green")
    for i, t in enumerate([
            "if 后面接的是“命令”：if grep -q 关键字 文件; then —— 用退出码判断，比 [ ] 干净",
            "复合条件用 [[ ]]，别用 -a -o",
            "elif 链超过 3 段就换 case，可读性差别很大"]):
        text(s, M, y + 1.84 + i * 0.50, 6.55, 0.46, "·  " + t, size=8.6, color=P["sub"])
    out_block(s, M, y + 3.46, 6.55, 0.96, [
        "if grep -q '^root:' /etc/passwd; then",
        "  echo \"有 root 账户\"",
        "fi",
    ], size=7.6, label="把命令当条件：不看输出，只看退出码", accent=P["green"])
    rows = [["case 的形态", "匹配什么"],
            ["*.log", "通配符：以 .log 结尾"],
            ["50[0-3]", "字符集：500–503"],
            ["start|stop|restart", "多选一，用 | 分隔"],
            ["[[:digit:]]*", "POSIX 字符类：以数字开头"],
            ["*)", "兜底，必须放最后"]]
    table(s, 7.40, y + 1.56, 5.30, [2.30, 3.00], rows, size=8.8, row_h=0.30, mono_cols=(0,))
    quote(s, 7.40, y + 3.46, 5.30, 0.96,
          "case 的模式是 shell 通配（glob），不是正则：*.log 可以，.*\\.log 不行。要正则就用 [[ $f =~ ]]。",
          size=9.2)
    analogy(s, y + 4.60, "批处理里是 if \"%1\"==\"a\" 一个个比；case 相当于 switch，而且模式可以带通配。")
    foot(s, prs, "分支少用 if（且 if 判断命令退出码），分支多用 case（glob 不是正则）")


# ================================================================= 09 循环与 read
def p09(prs):
    s, y = pg(prs, "§1 循环", "读文件必须写 while IFS= read -r：三个部分各有原因",
              "-r 防反斜杠被吃，IFS= 防首尾空格被吃，while 而不是 for 才能处理不定行数")
    out_block(s, M, y + 0.02, 7.45, 1.34, [
        r"$ printf 'a\b\n' | while read l;     → [ab]        反斜杠被吃",
        r"$ printf 'a\b\n' | while read -r l;  → [a\b]       加 -r 才保留",
        r"$ printf '  x  \n' | while IFS= read -r l; → [  x  ]  IFS= 保住首尾空格",
        r"$ printf 'k=v\n' | while IFS='=' read -r k v; → k=v   IFS 还能切字段",
        "",
        "（上面的 \\b 在真机上是反斜杠 + b 两个字符；Bash 的 read 默认会把它们吃掉）",
    ], size=7.4, label="实测：同一个输入，三种读法三种结果")
    rx = 8.30
    label(s, rx, y + 0.02, "三个部分各管什么", "orange")
    for i, (t, d) in enumerate([
            ("while 而不是 for", "for 要先知道有几项；管道是边来边读，不知道行数"),
            ("IFS=", "分隔符置空，行首行尾的空格 / Tab 才不被剪掉"),
            ("read -r", "不解释反斜杠；不写它会吃掉 \\ 还会续行"),
            ("最后一行的坑", "文件末行没有换行符时会漏掉，用 || [ -n \"$l\" ] 兜")]):
        text(s, rx, y + 0.30 + i * 0.56, 4.35, 0.22, t, size=8.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.56, 4.35, 0.30, d, size=7.8, color=P["sub"])
    rows = [["写法", "什么时候用", "注意"],
            ["for f in *.txt", "处理目录里的文件", "别写 for f in $(ls)（p17 实测）"],
            ["while read -r l", "逐行处理文件 / 管道", "循环里的变量不会留下来（03 讲）"],
            ["for i in $(seq 1 10)", "已知次数", "bash 可写 {1..10}，dash 不行"],
            ["until cmd", "等到成功为止", "重试循环用它最直观"]]
    table(s, M, y + 1.48, 7.45, [2.45, 2.85, 2.15], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    label(s, rx, y + 2.56, "一条纪律", "green")
    text(s, rx, y + 2.84, 4.35, 1.20,
         "处理文件内容，永远用 while read；for 只用来遍历“文件名”和“已知列表”。"
         "一旦用 for 去遍历命令输出，文件名带空格就必然出错。", size=8.6, color=P["sub"])
    quote(s, M, y + 3.32, 7.45, 0.80,
          "为什么要 IFS= 而不是 IFS=' ' ：IFS= 是“清空”，连 Tab 都不切；IFS=' ' 只是把分隔符设成空格，Tab 仍算分隔符。",
          size=9.2)
    analogy(s, y + 4.24, "Windows 的 for /f 也逐行读，但它默认按空格切词，中文路径还常出编码问题。")
    foot(s, prs, "while IFS= read -r 是逐行读的标准写法，三个部分各防一种吞字符")


# ================================================================= 10 set -e 十条
def p10(prs):
    s, y = pg(prs, "§2 set -e", "set -e 的十条边界：六条会停，四条不停",
              "十个片段各自单独成脚本跑了一遍；“会停”= 后面的 echo 没打印、退出码非 0")
    rows = [["片段（都带 set -e）", "会不会停", "退出码"],
            ["false", "会停", "1"],
            ["false || echo 兜住", "不停", "0"],
            ["if false; then …; fi", "不停", "0"],
            ["false | true", "不停", "0"],
            ["x=$(false)", "会停", "1"],
            ["! false", "不停", "0"],
            ["(false)", "会停", "1"],
            ["f(){ false; }; f", "会停", "1"],
            ["while false; do …; done", "不停", "0"],
            ["false && echo x", "不停", "0"]]
    table(s, M, y + 0.02, 6.35, [4.15, 1.10, 1.10], rows, size=9.0, row_h=0.28, mono_cols=(0,))
    rx = 7.30
    label(s, rx, y + 0.02, "规律只有一句", "orange")
    quote(s, rx, y + 0.30, 5.40, 0.86,
          "set -e 只检查“单独作为一条命令、并且失败”的情况；一旦失败结果被 if / && / || / ! 用掉了，就不算。",
          size=9.4)
    for i, t in enumerate([
            "被 && || 包住、被 if/while 当条件、被 ! 取反 → 失败已被“消费”",
            "() 子 shell 和函数里失败 → 照样带走整个脚本（这两条最反直觉）",
            "x=$(false) 会停：赋值的退出码就是替换的退出码（p11 专讲）",
            "只写 set -e 仍会“错一半”：管道中间失败不算，需要 pipefail"]):
        text(s, rx, y + 1.28 + i * 0.60, 5.40, 0.54, "·  " + t, size=8.4, color=P["sub"])
    out_block(s, M, y + 3.18, 6.35, 1.32, [
        "$ cat s7.sh",
        "set -e",
        "(false)",
        "echo \"子 shell 里失败照样退出\"",
        "$ bash s7.sh; echo $?",
        "1                     ← 那行 echo 没打印",
    ], size=7.4, label="实测：同样是 false，包在 () 里就带走整个脚本")
    text(s, rx, y + 3.70, 5.40, 0.60,
         "记法：把 set -e 理解成“检查每条命令的退出码”，只要这个退出码被人读过，就不再算失败。",
         size=8.6, color=P["sub"])
    foot(s, prs, "set -e 只看“裸命令”的失败；被消费掉的、管道中间、赋值右侧要单独记")


# ================================================================= 11 命令替换的真相
def p11(prs):
    s, y = pg(prs, "§2 纠偏", "“命令替换里的失败不触发 set -e”——这句话是错的",
              "网上大量文章这么写。我在 bash 5.1.16 上逐条跑，结论要分三种情况")
    rows = [["写法（都在 set -e 下）", "实测结果", "为什么"],
            ["x=$(false)", "退出码 1，脚本停", "赋值的退出码 = 命令替换的退出码"],
            ["echo \"$(false)\"", "继续执行，退出码 0", "echo 自己成功了，失败的是参数"],
            ["local x=$(false)", "继续执行，退出码 0", "local 返回码恒 0，把失败吞了"],
            ["declare x=$(false)", "继续执行，退出码 0", "同上，声明的返回码覆盖了替换"]]
    table(s, M, y + 0.02, 7.45, [2.60, 2.55, 2.30], rows, size=8.8, row_h=0.32, mono_cols=(0,))
    out_block(s, M, y + 1.74, 7.45, 1.40, [
        "$ cat s5c.sh",
        "set -e",
        "f(){ local x=$(false); echo \"local 赋值：不退出\"; }",
        "f",
        "$ bash s5c.sh; echo $?",
        "local 赋值：不退出",
        "0                       ← 里面明明 false 了",
    ], size=7.4, label="实测：最危险的一行——用 local 接命令替换")
    quote(s, M, y + 3.26, 7.45, 0.60,
          "这条能救命：local 把失败吞了，脚本会带着空变量继续跑，最后在完全不相干的地方崩。",
          size=10.0)
    rx = 8.30
    label(s, rx, y + 1.74, "所以怎么写才对", "orange")
    for i, t in enumerate([
            "要接输出又要它失败就停：先给普通变量，再 local 转一次",
            "或者显式判：x=$(cmd) || exit 1",
            "最稳的是开 pipefail，并且不用 local 接替换"]):
        text(s, rx, y + 2.02 + i * 0.50, 4.35, 0.46, "·  " + t, size=8.4, color=P["sub"])
    out_block(s, rx, y + 3.32, 4.35, 0.72, [
        "x=$(cmd) || exit 1",
        "local y=$x",
    ], size=7.6, label="推荐写法", accent=P["green"])
    analogy(s, y + 4.04, "PowerShell 里 $x = cmd 失败也不抛异常，同一个坑，只是语言不同。")
    foot(s, prs, "x=$(false) 会停、echo \"$(false)\" 不停、local x=$(false) 不停——三种都要记住")


# ================================================================= 12 pipefail 与 set -u
def p12(prs):
    s, y = pg(prs, "§2 组合", "一个能上生产的开头：set -uo pipefail（为什么没有 -e）",
              "很多人抄 set -euo pipefail，抄了 -e 却写不对，于是改成“显式判断 + 显式退出”")
    out_block(s, M, y + 0.02, 7.45, 0.96, [
        "$ bash -c 'false | true; echo $?'      → 0   ← 管道只看最后一段",
        "$ bash -c 'set -o pipefail; false | true; echo $?'  → 1",
    ], size=7.4, label="实测：管道中间失败的退出码")
    out_block(s, M, y + 1.10, 7.45, 1.10, [
        "$ bash -c 'set -u; echo $NO_SUCH_VAR'",
        "bash: line 1: NO_SUCH_VAR: unbound variable",
        "$ bash -c 'set -u; echo \"[${NO_SUCH_VAR:-默认值}]\"'  → [默认值]",
    ], size=7.4, label="实测：set -u 把拼写错误变成立刻可见的错")
    rows = [["选项", "作用", "代价 / 注意"],
            ["set -u", "用未定义变量即报错退出", "位置参数缺失也报；要用 ${1:-}"],
            ["set -o pipefail", "管道任一段失败即失败", "grep 没匹配到=1，会误伤"],
            ["set -e", "裸命令失败即退出", "六停四停（p10），还有很多吞异常处"],
            ["set -x", "打印展开后的命令", "会混进 stdout 日志，调试时才开"]]
    table(s, M, y + 2.34, 7.45, [2.05, 2.90, 2.50], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 4.02, 7.45, 0.62,
          "pipefail 的反例：set -euo pipefail 下 grep -q 没匹配到会长 1，脚本直接死——这是“故意用 grep 判断”的经典事故。",
          size=9.2)
    rx = 8.30
    label(s, rx, y + 2.34, "我的选择", "orange")
    text(s, rx, y + 2.62, 4.40, 1.40,
         "开头写 set -uo pipefail，不写 -e。可能失败的命令后面显式写 || exit 1。"
         "原因：-e 的例外太多，读你脚本的人记不住哪句会停——显式写出来，代价几行字，换来可读。",
         size=8.4, color=P["sub"])

    foot(s, prs, "pipefail 管管道、-u 管空变量、-e 只到“裸命令”——覆盖的失败面不一样")


# ================================================================= 13 trap
def p13(prs):
    s, y = pg(prs, "§2 trap", "trap：脚本被别人打断时，也要把临时文件删掉",
              "trap 是“信号处理 + 退出钩子”，也是 05 讲进程与信号的第一课")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ bash tr2.sh &",
        "临时文件=/tmp/tmp.h5MEzAdQc0",
        "第 1 秒在干活 / 第 2 秒在干活",
        "$ kill -TERM $!        ← 2.5 秒时打断",
        "第 3 秒在干活",
        "[TERM] 收到 TERM，退出码改成 143",
        "[EXIT] 清理 /tmp/tmp.h5MEzAdQc0",
        "退出码=143",
    ], size=7.4, label="实测：TERM 捕获 → 自定义退出码 → EXIT 钩子清理")
    rows = [["信号 / 钩子", "什么时候来", "trap 里该干什么"],
            ["EXIT", "任何方式退出前（含被 kill）", "删临时文件、解锁、写日志"],
            ["INT", "Ctrl-C", "提示正在中断，跑清理，exit 130"],
            ["TERM", "kill 默认信号，服务被停", "有序停机，exit 143"],
            ["HUP", "终端断开 / 重载配置", "忽略（nohup 式）或重读配置"]]
    table(s, M, y + 1.86, 7.45, [1.85, 3.10, 2.50], rows, size=8.6, row_h=0.30, mono_cols=(0,))
    quote(s, M, y + 3.46, 7.45, 0.80,
          "我踩到的真坑：后台进程默认忽略 SIGINT（非交互 shell 没开作业控制），所以 kill -INT 让它跑完 5 秒才清理；"
          "换 kill -TERM 才立刻触发。", size=9.4)
    analogy(s, y + 4.40, "相当于 C 的 atexit() + signal()，但写在 shell 里，不用编译。")
    rx = 8.30
    label(s, rx, y + 0.02, "两条 trap 分工", "green")
    out_block(s, rx, y + 0.30, 4.40, 0.72, [
        "tmp=$(mktemp)",
        "trap 'rm -f \"$tmp\"' EXIT",
    ], size=7.6, label="只管“总要收尾”的", accent=P["green"])
    out_block(s, rx, y + 1.12, 4.40, 0.72, [
        "trap 'exit 143' TERM INT",
        "# 143 = 128 + 15（SIGTERM）",
    ], size=7.6, label="管“被打断”的", accent=P["orange"])
    text(s, rx, y + 1.96, 4.40, 0.80,
         "EXIT 是钩子不是信号：正常结束、exit、被信号带走，都会跑一次。清理放这里最保险。",
         size=8.2, color=P["sub"])
    foot(s, prs, "EXIT 管收尾（必写），TERM/INT 管被打断；后台进程默认不理 INT")


# ================================================================= 14 mktemp
def p14(prs):
    s, y = pg(prs, "§2 临时文件", "/tmp 全局可写，所以“自己拼文件名”必然被抢",
              "攻击叫符号链接竞争：别人提前把你的文件名做成软链，你脚本一写就写到 /etc/passwd 上")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ mktemp            → /tmp/tmp.hMuzr1dv4c",
        "$ ls -l /tmp/tmp.hMuzr1dv4c",
        "-rw------- 1 user user 0 Dec 15 01:08 /tmp/tmp.hMuzr1dv4c",
        "$ d=$(mktemp -d); ls -ld \"$d\"",
        "drwx------ 2 user user 4096 /tmp/tmp.bpFhu4mlPD",
    ], size=7.4, label="实测：随机名 + 权限直接给到 600 / 700")
    rows = [["写法", "问题", "正确做法"],
            ["/tmp/myjob.log", "可预测，别人能提前建软链或占位", "mktemp 拿名字"],
            ["/tmp/$$.log", "pid 可预测，同样能被抢", "mktemp -t job.XXXXXX"],
            ["tmp=$(mktemp) 忘了删", "跑一万次 /tmp 满，服务莫名起不来", "trap 'rm -f $tmp' EXIT"]]
    table(s, M, y + 1.44, 7.45, [2.35, 3.10, 2.00], rows, size=8.6, row_h=0.34, mono_cols=(0,))
    out_block(s, M, y + 2.96, 7.45, 0.80, [
        "tmp=$(mktemp) || exit 1",
        "trap 'rm -f \"$tmp\"' EXIT",
        "sort -rn \"$1\" > \"$tmp\" && mv \"$tmp\" \"$1\"",
    ], size=7.4, label="三段式：拿名字 → 装清理钩子 → 原子替换", accent=P["green"])
    quote(s, M, y + 3.88, 7.45, 0.86,
          "反例对照：sed -i 本身就是“写临时文件再改名”，所以安全；而 > 原文件 是“先截断”，写崩了原文件也没了——03 讲 p15 的 sed -i.bak 就是这个道理。",
          size=9.0)
    rx = 8.30
    label(s, rx, y + 1.44, "为什么必须 mktemp", "orange")
    text(s, rx, y + 1.72, 4.40, 1.20,
         "mktemp 用 O_CREAT|O_EXCL 原子创建：名字已被占就返回失败，而不是覆盖。"
         "这就是它比“拼名字”安全的唯一原因——原子性。", size=8.4, color=P["sub"])
    label(s, rx, y + 2.96, "顺带记住", "green")
    for i, t in enumerate([
            "原地改文件要“写临时文件再 mv”：同文件系统内 mv 是原子的",
            "写一半崩掉，目标文件还是旧的完整版，不会变半截",
            "临时文件要放目标和同目录，跨文件系统 mv 会退化成拷贝"]):
        text(s, rx, y + 3.24 + i * 0.52, 4.35, 0.48, "·  " + t, size=8.2, color=P["sub"])
    foot(s, prs, "临时文件永远 mktemp，权限自动 600，配 trap EXIT 删；改文件用“临时文件 + mv”")


# ================================================================= 15 getopts
def p15(prs):
    s, y = pg(prs, "§2 参数解析", "选项解析：别手写 while，getopts 十二行解决",
              "它管短选项 -v -f x；长选项 --file 需要 getopt（外部命令）或自己 parse")
    out_block(s, M, y + 0.02, 6.85, 1.84, [
        "while getopts \":vf:h\" opt; do",
        "  case $opt in",
        "    v) verbose=1 ;;",
        "    f) file=$OPTARG ;;",
        "    h) usage; exit 0 ;;",
        "    :) echo \"缺少参数: -$OPTARG\"; exit 2 ;;",
        "    \\?) echo \"未知参数: -$OPTARG\"; exit 2 ;;",
        "  esac",
        "done",
    ], size=7.2, label="骨架：开头的 : 让错误自己报（否则 bash 先吼一嗓子）", accent=P["blue"])
    rows = [["变量 / 写法", "含义"],
            ["\":vf:h\"", "v 无参开关，f: 冒号表示要跟一个值，h 开关"],
            ["$OPTARG", "当前选项的参数值（-f 后面那个）"],
            ["$OPTIND", "下一个待处理参数位置；剩余参数用 ${*:$OPTIND}"],
            ["开头那个 :", "静默模式：自己处理错误，不打印默认提示"],
            ["\\?", "未知选项时 opt 的值（要转义）"]]
    table(s, M, y + 2.00, 6.85, [2.20, 4.65], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 3.96, 6.85, 0.58,
          "getopts 会自动处理 -vf app.log 这种合写，也会处理 -fapp.log；手写 while 循环几乎一定漏掉合写。",
          size=9.4)
    analogy(s, y + 4.62, "等价于 Python 的 argparse / C 的 getopt(3)，只是 shell 版功能更少、位置更原始。")
    rx = 7.75
    label(s, rx, y + 0.02, "实测三种输入", "green")
    out_block(s, rx, y + 0.30, 4.95, 1.16, [
        "$ bash opt.sh -v -f app.log a1 a2",
        "verbose=1 file=app.log 剩余=a1 a2",
        "$ bash opt.sh -x                → 未知参数: -x",
        "$ bash opt.sh -f                → 缺少参数: -f",
    ], size=7.2, label="三种都按预期分流")
    label(s, rx, y + 1.60, "三条经验", "orange")
    for i, t in enumerate([
            "每个脚本都配 -h，用法信息写在 usage() 里，一处维护",
            "参数错统一 exit 2，跟 p6 的约定对齐",
            "要长选项 --file= 就用 getopt（另一个命令），或直接位置参数"]):
        text(s, rx, y + 1.88 + i * 0.62, 4.95, 0.56, "·  " + t, size=8.4, color=P["sub"])
    foot(s, prs, "getopts \":vf:h\" + case 就是标准写法；错误走 exit 2，用法走 usage()")


# ================================================================= 16 函数与 local
def p16(prs):
    s, y = pg(prs, "§2 函数", "函数里不加 local 会污染全局，一行赋值写错能让 bash 段错误",
              "shell 函数没有参数列表也没有返回值，只有位置参数和退出码——这是它最反直觉的地方")
    out_block(s, M, y + 0.02, 6.85, 1.28, [
        "$ bash fn.sh",
        "f 里看到: 函数内",
        "f 返回后: 全局          ← local 挡住了",
        "g 返回后: 被 g 改掉了    ← 没加 local 就漏出去",
        "函数返回码=3           ← return 3",
    ], size=7.4, label="实测：local 的作用域")
    rows = [["函数里的事", "真相"],
            ["f arg1 arg2", "参数不是 f(a,b)，是 f 自己的 $1 $2"],
            ["return 3", "只是退出码；想“返回”字符串用 echo + $(f)"],
            ["local v=1", "只在函数内可见，函数返回即销毁"],
            ["不加 local", "直接改全局，调用者会被悄悄改掉"],
            ["函数名重名", "后定义的覆盖先定义的，没有重载"]]
    table(s, M, y + 1.42, 6.85, [1.95, 4.90], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 3.46, CW, 0.66,
          "两件事一起记：① 函数里每个变量都写 local；② 赋值右边只要有空格就必须加引号。第一条防污染，第二条防段错误。",
          size=10.4)
    text(s, M, y + 4.24, CW, 0.26,
         "另外：函数一定要定义在调用之前——shell 是解释执行，不像 C 有函数声明。",
         size=9.4, color=P["sub"])
    rx = 7.75
    label(s, rx, y + 0.02, "一个真实的段错误", "orange")
    out_block(s, rx, y + 0.30, 4.95, 1.30, [
        "$ cat rec.sh",
        "g(){ v=被 g 改了; }",
        "g",
        "$ bash rec.sh",
        "Segmentation fault (core dumped)",
        "退出码=139",
    ], size=7.2, label="赋值里带空格 → 变成“执行命令 g”", accent=P["orange"])
    text(s, rx, y + 1.72, 4.95, 1.10,
         "v=被 g 改了 被解析成：临时变量 v=被 + 执行命令 g + 参数 改了。而 g 就是自己 → 无限递归 → 栈溢出。"
         "加引号 v=\"被 g 改了\" 立刻正常。", size=8.2, color=P["sub"])
    analogy(s, y + 4.62, "C 里变量默认是自动变量（局部），shell 反过来：默认全局，要局部得自己声明。")
    foot(s, prs, "local 防污染、引号防段错误、return 只给退出码、函数必须先定义后调用")


# ================================================================= 17 批量改名
def p17(prs):
    s, y = pg(prs, "§3 实战一", "带空格的文件名：把“少处理了几个文件”变成可见的事故",
              "先证明 for f in $(ls) 会拆名字，再写一个先空跑、再真改的改名脚本")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ ls",
        "a b 1.txt      a b 2.txt      c.txt",
        "$ for f in $(ls *.txt); do echo \"[$f]\"; done",
        "[a] [b] [1.txt] [a] [b] [2.txt] [c.txt]   ← 3 个文件变 7 段",
        "$ for f in *.txt; do echo \"[$f]\"; done",
        "[a b 1.txt] [a b 2.txt] [c.txt]          ← 通配符不拆词",
    ], size=7.4, label="实测：同一个目录，两种遍历")
    out_block(s, M, y + 1.62, 7.45, 1.14, [
        "$ for f in *.txt; do mv -- \"$f\" \"${f// /_}\"; done",
        "mv: 'c.txt' and 'c.txt' are the same file",
        "$ ls",
        "a_b_1.txt      a_b_2.txt      c.txt",
    ], size=7.4, label="实测：加 -- 防 - 开头的名字，${f// /_} 换掉所有空格",
        accent=P["green"])
    out_block(s, M, y + 2.86, 7.45, 1.32, [
        "for f in *.txt; do",
        "  new=${f// /_}; [ \"$f\" = \"$new\" ] && continue",
        "  [ -e \"$new\" ] && { echo \"跳过: $new 已存在\"; continue; }",
        "  echo \"$f -> $new\"; mv -- \"$f\" \"$new\"",
        "done",
    ], size=7.4, label="最终版：空跑时把 mv 换成 echo", accent=P["green"])
    rx = 8.30
    label(s, rx, y + 0.02, "改名脚本的四道保险", "orange")
    for i, t in enumerate([
            "for f in *.txt：绝不用 $(ls) 或 $(find) 直接进 for",
            "命令前加 -- ：防文件名以 - 开头被当成选项",
            "先空跑打印，人工确认再真改",
            "目标已存在就跳过，别直接覆盖"]):
        text(s, rx, y + 0.30 + i * 0.50, 4.35, 0.46, "·  " + t, size=8.4, color=P["sub"])
    text(s, rx, y + 2.30, 4.40, 1.40,
         "那条 mv 警告不是错：c.txt 换成 c.txt 就是自己换自己。真实脚本里要先判 [ \"$f\" != \"$new\" ]，"
         "否则所有不含空格的文件都会被“改名”成自己，白跑一遍还多一堆日志。",
         size=8.2, color=P["sub"])
    analogy(s, y + 4.36, "Windows 资源管理器批量改名会直接覆盖同名文件；shell 里没人拦你，全靠自己判。")
    foot(s, prs, "遍历用通配符、命令前加 --、先空跑、判重名、判空改")


# ================================================================= 18 日志日报
def p18(prs):
    s, y = pg(prs, "§3 实战二", "日志日报脚本：把 03 讲的管道装进带退出码的壳里",
              "整个脚本 15 行，四件事：校验入参、算四个数、按格式打印、失败给非 0 退出码")
    out_block(s, M, y + 0.02, 6.85, 1.90, [
        "log=${1:-/tmp/lx04/access.log}",
        "[ -r \"$log\" ] || { echo \"读不到日志\" >&2; exit 1; }",
        "total=$(wc -l < \"$log\")",
        "err=$(awk '$6 >= 500' \"$log\" | wc -l)",
        "pct=$(awk -v e=\"$err\" -v t=\"$total\" \\",
        "      'BEGIN{printf \"%.2f\", e/t*100}')",
        "top=$(awk '{print $3}' \"$log\" | sort | uniq -c \\",
        "      | sort -rn | head -1)",
        "printf '%-8s %s (%s%%)\\n' '5xx' \"$err\" \"$pct\"",
    ], size=7.2, label="report.sh 的核心九行")
    rows = [["这四行的写法", "为什么这么写"],
            ["log=${1:-默认路径}", "不传参就用默认，比 if 判空短"],
            ["[ -r \"$log\" ] || { …; exit 1; }", "先确认能读，别等 awk 报错才发现"],
            ["\"$log\" 全部加引号", "路径带空格也不会散架"],
            ["awk -v e=\"$err\"", "把 shell 变量安全传进 awk，别拼字符串"]]
    table(s, M, y + 2.04, 6.85, [2.95, 3.90], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 3.74, 6.85, 0.80,
          "日报脚本的价值不在“算得对”（03 讲已经会算），而在“每天 8 点自动跑、失败会告警、错了能看出来”——"
          "这三件事靠入参校验和退出码。", size=9.2)

    rx = 7.75
    label(s, rx, y + 0.02, "实测输出", "green")
    out_block(s, rx, y + 0.30, 4.95, 1.16, [
        "$ bash report.sh",
        "总请求  10000",
        "5xx     799 (7.99%)",
        "TOP IP  874 203.0.113.140",
        "最慢    3.188 秒的 /api/v1/login",
    ], size=7.2, label="四行日报，数字和 03 讲对得上")
    out_block(s, rx, y + 1.56, 4.95, 0.80, [
        "$ bash report.sh /tmp/nope.log",
        "读不到日志: /tmp/nope.log",
        "退出码=1",
    ], size=7.2, label="错误路径也给退出码", accent=P["orange"])
    foot(s, prs, "脚本 = 管道 + 入参兜底 + 退出码；三样齐了才敢放进 crontab")


# ================================================================= 19 健康检查
def p19(prs):
    s, y = pg(prs, "§3 实战三", "健康检查：把“试着连一下”写成有重试、有退出码的脚本",
              "所有“等待服务起来”的场景都长这样：循环 + 判据 + 退避 + 超时退出")
    out_block(s, M, y + 0.02, 6.85, 1.90, [
        "url=$1; tries=${2:-3}",
        "for i in $(seq 1 \"$tries\"); do",
        "  code=$(curl -s -o /dev/null -w '%{http_code}' \\",
        "         --max-time 2 \"$url\" 2>/dev/null) || code=000",
        "  if [ \"$code\" = 200 ]; then",
        "    echo \"第 ${i} 次: HTTP $code OK\"; exit 0",
        "  fi",
        "  echo \"第 ${i} 次: HTTP $code 失败\"; sleep 1",
        "done; echo \"重试 $tries 次仍失败\"; exit 1",
    ], size=7.2, label="health.sh：十行")
    rows = [["这一行的坑", "为什么必须这么写"],
            ["-w '%{http_code}'", "只要状态码；%{…} 不能被 shell 展开，必须单引号"],
            ["|| code=000", "连不上时 curl 输出空，要自己补一个可判断的值"],
            ["--max-time 2", "不设超时，服务假死时脚本会一起卡死"],
            ["exit 0 / exit 1", "让 crontab、监控能判断结果，而不是人去读日志"]]
    table(s, M, y + 2.04, 6.85, [2.60, 4.25], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 3.80, 6.85, 0.78,
          "我的第一版把 code=$(curl … || echo 000) 写成“两个 000 粘一起”，实测输出 000000——因为这个坑，"
          "改成 || code=000 就对了。", size=9.2)

    rx = 7.75
    label(s, rx, y + 0.02, "实测两种结果", "green")
    out_block(s, rx, y + 0.30, 4.95, 0.80, [
        "$ python3 -m http.server 8099 &",
        "$ bash health.sh http://127.0.0.1:8099/ 2",
        "第 1 次: HTTP 200 OK   退出码=0",
    ], size=7.2, label="服务在：一次就过")
    out_block(s, rx, y + 1.20, 4.95, 0.96, [
        "$ （把服务杀掉再跑）",
        "第 1 次: HTTP 000 失败，重试",
        "第 2 次: HTTP 000 失败，重试",
        "重试 2 次仍失败    退出码=1",
    ], size=7.2, label="服务不在：重试后失败", accent=P["orange"])
    foot(s, prs, "健康检查四要素：状态码判据、超时、重试、退出码")


# ================================================================= 20 并行
def p20(prs):
    s, y = pg(prs, "§3 并行", "xargs -P：四件事从 4 秒变 1 秒，只改一个参数",
              "shell 没有线程，并行靠“起多个子进程”——xargs -P 是最省事的那条路")
    out_block(s, M, y + 0.02, 7.45, 1.28, [
        "$ printf '1\\n2\\n3\\n4\\n' | xargs -n1 -P1 bash -c 'sleep 1; echo job$0'",
        "job1 job2 job3 job4              real 0m4.033s   ← 串行，四个 1 秒",
        "$ 同一条命令，只把 -P1 改成 -P4",
        "job1 job2 job3 job4              real 0m1.018s   ← 并行，总共 1 秒",
    ], size=7.4, label="实测：唯一的差别是 -P")
    rows = [["想做的事", "写法", "注意"],
            ["对一批文件跑同一命令", "ls | xargs -n1 -P8 gzip", "文件名带空格先 -print0 | xargs -0"],
            ["并发下载 / 探测", "cat urls | xargs -n1 -P16 curl -O", "别超过对端限流，会被封"],
            ["并行但保持顺序", "xargs -n1 -P4 sh -c '… > out.$0'", "并行不保证输出顺序，落文件再拼"],
            ["限制总时长", "timeout 30 xargs …", "外层超时会连带杀掉子进程"]]
    table(s, M, y + 1.42, 7.45, [2.45, 2.85, 2.15], rows, size=8.6, row_h=0.34, mono_cols=(0,))
    quote(s, M, y + 3.24, 7.45, 0.80,
          "并行只适合“互相独立”的任务：改名、下载、探测。有先后依赖（先下载再解压再启动）就老实串行，"
          "或者用 make -j 那种自带依赖的调度。", size=9.2)
    analogy(s, y + 4.18, "相当于 Windows 任务管理器里同时开多个 cmd 窗口跑 bat，只是这里一句话就够。")
    rx = 8.30
    label(s, rx, y + 0.02, "三个参数的顺序感", "green")
    for i, (t, d) in enumerate([
            ("-n1", "每次喂一个参数（用 -I{} 时改用 -I）"),
            ("-P4", "同时最多 4 个子进程；-P0 表示不限（危险）"),
            ("-I{}", "把 {} 换成参数，能放在命令中间")]):
        text(s, rx, y + 0.30 + i * 0.50, 4.35, 0.22, t, size=8.8, color=P["ink"], bold=True)
        text(s, rx, y + 0.52 + i * 0.50, 4.35, 0.30, d, size=7.8, color=P["sub"])
    label(s, rx, y + 1.86, "并行的两个代价", "orange")
    for i, t in enumerate([
            "输出会交错：多进程同时写终端/文件，行会互相插",
            "失败不再“立刻停”：某个任务失败其余照跑，最后要自己汇总"]):
        text(s, rx, y + 2.14 + i * 0.56, 4.35, 0.52, "·  " + t, size=8.2, color=P["sub"])
    foot(s, prs, "xargs -P 是 shell 里的并行开关；代价是输出交错和失败不中断")


# ================================================================= 21 调试
def p21(prs):
    s, y = pg(prs, "§3 调试", "调试四件套：查语法、看展开、加行号、做体检",
              "bash -n 只查不跑、bash -x 逐条打印、PS4 加行号、shellcheck 静态体检，顺序也是这个顺序")
    out_block(s, M, y + 0.02, 6.85, 1.42, [
        "$ bash -n bad2.sh",
        "bad2.sh: line 3: syntax error: unexpected end of file",
        "退出码=2                 ← 语法错，一行都没执行",
        "$ bash -x dbg.sh",
        "+ [4] count=0",
        "+ [7] echo '1: a.txt'",
    ], size=7.4, label="实测：-n 只查不跑，-x 每行都打印")
    rows = [["工具", "查什么", "会执行吗"],
            ["bash -n", "只查语法（缺 fi、引号不闭合）", "不执行"],
            ["bash -x", "每条命令展开后的真实样子", "执行，小心副作用"],
            ["set -x + PS4", "只对一段开调试，带行号", "执行"],
            ["shellcheck", "引号/遍历/cd/未用变量等 200+ 规则", "不执行，纯静态"],
            ["trap DEBUG", "每条命令前插自己的逻辑", "执行"]]
    table(s, M, y + 1.56, 6.85, [1.55, 4.20, 1.10], rows, size=8.6, row_h=0.32, mono_cols=(0,))
    quote(s, M, y + 3.60, 6.85, 0.80,
          "shellcheck 装上就能用：pip install shellcheck-py（本机就是这么装的 0.11.0）。"
          "report.sh 和 health.sh 跑它零告警——这就是“写得干净”的可测标准。", size=9.2)
    rx = 7.75
    label(s, rx, y + 0.02, "PS4 让 -x 有用", "green")
    out_block(s, rx, y + 0.30, 4.95, 0.72, [
        "PS4='+ [${LINENO}] '",
        "# 每行带行号，直接跳过去改",
    ], size=7.6, label="加这一行再 bash -x", accent=P["green"])
    label(s, rx, y + 1.16, "shellcheck 的体检报告", "orange")
    out_block(s, rx, y + 1.44, 4.95, 1.28, [
        "SC2070 -n 不能配未加引号的参数",
        "SC2086 双引号防止分词/通配",
        "SC2045 遍历 ls 输出很脆",
        "SC2164 cd 失败要 || exit",
        "$ shellcheck lint.sh → 退出码 1",
    ], size=7.2, label="lint.sh：6 条告警，4 类问题", accent=P["orange"])
    label(s, rx, y + 2.86, "四件套的上场顺序", "green")
    for i, t in enumerate([
            "写完先 bash -n：语法错不用跑就知道",
            "跑歪了上 bash -x + PS4 行号：看变量展开成什么",
            "交评审前跑 shellcheck：把坏味道挡在前面",
            "线上别留 set -x：会把密钥密码打进日志"]):
        text(s, rx, y + 3.14 + i * 0.48, 4.95, 0.44, "·  " + t, size=8.2, color=P["sub"])
    foot(s, prs, "-n 查语法、-x 看展开、PS4 加行号、shellcheck 做静态体检")


# ================================================================= 22 总表
def p22(prs):
    s, y = pg(prs, "小结", "本讲命令与语法总表",
              "▲ = 本讲新增；01–03 讲讲过的命令不再重复")
    left = [["▲ 语法 / 命令", "干什么 / 最容易错的地方"],
            ["▲ #!/bin/bash", "第一行第一二字节；用 env bash 更可移植"],
            ["▲ chmod +x", "./x.sh 必须有；bash x.sh 不需要"],
            ["▲ source / .", "不开子进程，变量和 cd 会留下"],
            ["▲ v=1 / local v=1", "等号两边不能有空格；函数里必须 local"],
            ["▲ ${v:-默认} ${#v} ${v%.*}", "默认值 / 长度 / 去扩展名"],
            ["▲ $# $@ $* $1 $?", "个数 / 数组 / 拼串 / 首个 / 退出码"],
            ["▲ [ ] 与 [[ ]]", "前者是命令，后者是关键字"],
            ["▲ (( a > b )) 与 [[ =~ ]]", "数值比较 / 正则"],
            ["▲ case … esac", "glob 匹配，第一命中即跳"],
            ["▲ while IFS= read -r", "逐行读的标准写法"],
            ["▲ for f in *.txt", "别用 $(ls)，空格会拆词"]]
    right = [["▲ 语法 / 命令", "干什么 / 最容易错的地方"],
             ["▲ set -u / set -o pipefail", "空变量报错 / 管道任一段失败算失败"],
             ["▲ set -e", "只对裸命令生效，六停四停"],
             ["▲ set -x 与 PS4", "打印展开后的命令，配行号"],
             ["▲ trap '…' EXIT/TERM/INT", "收尾与被打断"],
             ["▲ mktemp / mktemp -d", "原子地拿临时文件（600）/ 目录（700）"],
             ["▲ getopts \":vf:h\"", "短选项解析，错误走 exit 2"],
             ["▲ shift 与 ${*:$OPTIND}", "左移参数 / 取剩余参数"],
             ["▲ return N 与 exit N", "函数退出码 / 脚本退出码"],
             ["▲ xargs -n -P -I -0", "分组 / 并行 / 占位 / 配 -print0"],
             ["▲ timeout N cmd", "限时，退出码 124 表示超时"],
             ["▲ shellcheck / bash -n", "静态体检 / 语法检查"]]
    table(s, M, y + 0.02, 5.90, [2.15, 3.75], left, size=8.2, row_h=0.315, mono_cols=(0,))
    table(s, 6.80, y + 0.02, 5.90, [2.15, 3.75], right, size=8.2, row_h=0.315, mono_cols=(0,))
    quote(s, M, y + 4.10, CW, 0.72,
          "只背三行：set -uo pipefail 开头、tmp=$(mktemp) + trap 收尾、转发参数用 \"$@\"。"
          "这三行覆盖了本讲一半的坑。", size=11.0)
    foot(s, prs, "24 条里最高频的五条：local、trap、mktemp、getopts、shellcheck")


# ================================================================= 23 六个坑
def p23(prs):
    s, y = pg(prs, "踩坑", "六个坑，全部有本讲实测支撑",
              "前五个是“不报错但做错”，最后一个直接用段错误提醒你")
    rows = [["现象", "真相", "怎么避免"],
            ["v = 1 报 command not found", "空格让赋值变成“前缀变量 + 执行命令”", "等号两边不留空格"],
            ["[ -n $v ] 报 binary operator", "变量里的空格被分词成两个参数", "加引号或改用 [[ ]]"],
            ["local x=$(false) 后脚本继续跑", "local 的返回码恒 0，把失败吞了", "普通变量接住再 local"],
            ["后台进程 kill -INT 没反应", "非交互 shell 的后台进程默认忽略 SIGINT", "用 TERM，或 trap 里显式处理"],
            ["for f in $(ls) 少处理文件", "空格把文件名拆成多段", "for f in *.txt 或 -print0 | xargs -0"],
            ["赋值带空格 → Segmentation fault", "v=被 g 改了 会去执行命令 g，自我递归", "右边有空格就加引号"]]
    table(s, M, y + 0.06, CW, [3.85, 4.55, 3.68], rows, size=9.0, row_h=0.46)
    label(s, M, y + 3.38, "最后一条值得单说", "orange")
    text(s, M, y + 3.64, CW, 0.62,
         "我写实验脚本时自己踩的：g(){ v=被 g 改了; } 这条“赋值”实际是“执行命令 g”，而 g 就是函数自己，"
         "于是无限递归，bash 直接 Segmentation fault、退出码 139。加一对引号就好。段错误不是只有 C 才会给你。",
         size=9.4, color=P["sub"])
    quote(s, M, y + 4.14, CW, 0.56,
          "规律：shell 不报错不代表没错。凡是“结果看起来正常”的坑，都靠 shellcheck + 小样本空跑来挡。",
          size=10.6)
    foot(s, prs, "空格、引号、local、信号、拆词——五类错误占了脚本事故的大多数")


# ================================================================= 24 任务
def p24(prs):
    s, y = pg(prs, "动手", "四个任务，都能自己验对错",
              "全部做完约 22 分钟；都在 /tmp/lx05 下，不需要 root")
    tasks = [("数清 set -e 的边界", "把 p10 表里的十条各写成一个脚本，逐条跑，记录“会不会停 + 退出码”",
              "自己测出来是六停四停；x=$(false) 那条若和你预期不符，就是最大收获"),
             ("写一个带清理的脚本", "mktemp 拿临时文件 → trap EXIT 删 → 中途 kill -TERM 它 → 看文件是否被删",
              "杀掉之后临时文件不在了；再加 trap INT 试一次，解释为什么后台进程没反应"),
             ("改名脚本的空跑版", "造 a b 1.txt、a b 2.txt、c.txt，先只 echo 不 mv，确认打印出的目标名都对",
              "三个文件都打印了正确目标名；c.txt 那行该是“跳过”，而不是 mv 报 same file"),
             ("用 shellcheck 审自己的脚本", "shellcheck 你以前写过的任意脚本，把 SC2086 全修掉",
              "修完后退出码 0；顺便看有没有 SC2164（cd 没判失败）")]
    cy = y + 0.10
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.4, 0.30, t, size=12.0, color=P["ink"], bold=True)
        text(s, 5.15, cy, 7.5, 0.44, d, size=9.4, color=P["sub"])
        text(s, M + 0.50, cy + 0.50, 11.8, 0.26, "自验：" + chk, size=9.0, color=P["teal"])
        cy += 1.16
    foot(s, prs, "四个任务做完，你就知道自己的脚本“错了会不会停”")


# ================================================================= 25 预期
def p25(prs):
    s, y = pg(prs, "预期", "这一讲之后，你会什么、还不会什么",
              "第 04 讲是分水岭：从“敲命令的人”变成“写工具的人”")
    cols = [("你现在会", "green", ["说清 bash x.sh / ./x.sh / source 三种跑法的进程差别",
                                "写出带 local、带 exit code、带 trap 清理的脚本",
                                "解释 set -e 为什么六停四停，并说清 local 吞异常",
                                "用 getopts 收参数、用 shellcheck 自查"]),
            ("你还不会", "orange", ["脚本卡住时怎么看它在等谁（05 讲）",
                                 "把脚本装成开机自启 / 定时（06 讲）",
                                 "机器进不去系统时怎么救（07 讲）",
                                 "脚本慢，到底是 IO 还是 CPU（08 讲）"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=14.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.60 + i * 0.52, 5.9, 0.40, "·  " + it, size=10.2, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.86, CW, 0.72,
          "隐性收获：你会开始怀疑“退出码 0”。看到 0 会想——它是真成功了，还是我把它写成了 0。", size=12.0)
    text(s, M, y + 3.74, CW, 0.52,
         "下一讲 05 进程与信号：trap 的另一半——kill -9 和 -15 到底差在哪、僵尸进程怎么来的。",
         size=10.8, color=P["sub"])
    foot(s, prs, "过关标志：你写的脚本，别人 kill 它的时候临时文件不会留在 /tmp")


# ================================================================= 26 尾页
def p26(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 2.24, 10.6, 0.24, "第 04 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 2.60, 10.8, 0.66, "错的脚本不可怕，装作成功的才可怕", size=26,
         color=P["green"], bold=True)
    hairline(s, 3.50, 1.05, 10.9)
    text(s, 1.05, 3.72, 10.6, 0.30,
         "下一讲 05 进程与信号 —— trap 的另一半，kill -9 到底有多狠", size=12.4, color=P["sub"])
    text(s, 1.05, 4.08, 10.6, 0.30,
         "再下一讲 06 服务、定时与环境 —— 让脚本自己按时起床", size=12.4, color=P["sub"])
    text(s, 1.05, 6.30, 10.6, 0.24,
         "输出为本机真跑：set -e 十片段 / trap 143 / 并行 4.03s 对 1.02s，实验在 /tmp/lx05",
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