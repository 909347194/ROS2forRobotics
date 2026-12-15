# -*- coding: utf-8 -*-
"""06-服务、定时与环境（24 页，教材式）

四节：systemd 与 unit → 定时任务 → 环境变量 → 收口。

本机限制（如实标注）：容器 PID 1 = dumb-init，没有 systemd。
  systemctl status  -> System has not been booted with systemd as init system (PID 1). Can't operate.
  journalctl        -> No journal files were found.
但以下全部是真跑：
  systemctl enable  -> 真建出软链接（enable 只动文件系统，不需要 PID 1）
  systemd-analyze verify -> 能查 ExecStart 是否存在；查不出 EnvironmentFile 缺失
  systemd-analyze calendar -> 五种 OnCalendar 表达式的下次触发时间
  cron              -> 真起守护进程、真装 crontab、真等到 13:05:01 跑出结果
  环境变量读取链     -> fakehome 下六种 shell 调用组合，逐条有标记输出
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 24
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "06-服务-定时与环境.pptx")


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
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 第 06 讲 / 共 10 讲", size=11.5,
         color=P["blue"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "服务、定时与环境", size=42, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         "为什么手跑成功，开机自启就失败——三件事其实是同一件事",
         size=19, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("3", "件事", "服务托管 / 定时触发 / 环境差异"),
            ("24", "页", "cron 真跑到 13:05:01，enable 真建出软链接"),
            ("70", "分钟", "正文 50 + 动手 20")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "“服务起不来”“定时不执行”“脚本能跑但服务不行”——这三个问题在排障时长得一模一样，根因都是环境。",
          size=13.4)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "本机 PID 1 = dumb-init（没有 systemd），所以 systemctl start 跑不了；但 enable、verify、calendar、cron 全部真跑，逐页标注。",
         size=9.6, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"06 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：三件事共用一套“环境”知识",
              "§1 服务托管、§2 定时触发、§3 环境变量、§4 收口")
    secs = [("§1", "服务与 systemd", "p4–p10", "unit 三段、Type、enable≠start、Restart、查错三步", "green"),
            ("§2", "定时任务", "p11–p16", "cron 五段式、最小环境、三个坑、timer", "orange"),
            ("§3", "环境变量", "p17–p20", "export、四种 shell 读哪个文件、服务读不到", "blue"),
            ("§4", "收口", "p21–p24", "总表、五个坑、四个任务", "teal")]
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
            "§1 讲“谁来管这个进程”：systemd 用 unit 文件描述它，用 enable 让它开机起，用 Restart 让它崩了再起。",
            "§2 讲“什么时候跑”：cron 是 1970 年代的设计，最小环境是它的性格，不是 bug。",
            "§3 是前两节的公共根因：服务与 cron 都不读你的 .bashrc，所以你的 PATH、别名、变量统统不在。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=10.2, color=P["sub"])
    quote(s, M, y + 2.86, CW, 0.66,
          "本讲唯一“跑不了”的部分是 systemctl start / journalctl（容器没有 systemd）。每页都会写清楚哪段是本机真跑、哪段只是语义。",
          size=11.2)
    label(s, M, y + 3.68, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "systemctl enable 和 start 到底差在哪？（p7：enable 只建一个软链接，start 才要 PID 1）",
            "cron 里的脚本为什么找不到 python3？（p12：PATH 只有 /usr/bin:/bin，SHELL 是 /bin/sh）",
            "为什么 ssh 上去就没问题、服务跑就报错？（p19：登录 shell 与服务的环境完全不是一套）"]):
        text(s, M, y + 3.96 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "四节 = 谁管进程、什么时候跑、跑在什么环境里、怎么收口")


# ============================================================ 03 地图
def p03(prs):
    s, y = pg(prs, "位置", "这十讲怎么排",
              "第 06 讲接住 05 讲的“父进程是 PID 1”：现在向 PID 1 登记自己的服务")
    rows = [["", "讲次", "状态"],
            ["01", "认识 Linux：内核、文件树与命令执行", "完成 26 页"],
            ["02", "文件、inode 与权限", "完成 29 页"],
            ["03", "文本处理与管道", "完成 28 页"],
            ["04", "Shell 脚本", "完成 26 页"],
            ["05", "进程与信号", "完成 26 页"],
            ["06", "服务、定时与环境", "← 本讲 24 页"],
            ["07", "两个急救入口", "24 页"],
            ["08", "内核视角", "28 页"],
            ["09", "编译链接与动态库", "24 页"],
            ["10", "排障与面试收口", "26 页"]]
    table(s, M, y + 0.02, 7.4, [0.9, 4.7, 1.8], rows, size=9.4, row_h=0.34,
          mono_cols=(0,), bold_first=False)
    rx = 8.35
    label(s, rx, y + 0.02, "承上启下", "orange")
    for i, t in enumerate([
            "05 讲：孤儿被 PID 1 收养；这一讲：让 PID 1 替你看着进程",
            "05 讲的 kill -TERM 是 systemctl stop 的内部动作",
            "07 讲排障：服务起不来是第一个要查的方向",
            "10 讲面试：enable 与 start 的区别是必问题"]):
        text(s, rx, y + 0.30 + i * 0.54, 4.35, 0.46, "·  " + t, size=9.0, color=P["sub"])
    quote(s, M, y + 3.94, CW, 0.56,
          "一句话串起来：04 讲会写脚本，05 讲知道进程怎么被信号收走，06 讲把脚本交给 init 系统托管并按时间表运行。",
          size=11.0)
    foot(s, prs, "第 6 讲：从“会跑”到“开机就跑、按点就跑”")


# ============================================================ 04 systemd 是什么
def p04(prs):
    s, y = pg(prs, "§1 systemd", "systemd 就是 PID 1：它负责起所有服务、收所有孤儿、记所有日志",
              "unit 是它认识的最小单位：一个 .service 文件描述“跑什么、怎么跑、崩了怎么办”")
    out_block(s, M, y + 0.02, 7.45, 0.96, [
        "$ ps -p 1 -o pid,comm",
        "  PID COMMAND",
        "    1 dumb-init      ← 本机没有 systemd，这就是后面很多命令跑不了的原因",
    ], size=7.4, label="实测：先确认 PID 1 是谁")
    rows = [["unit 类型", "管什么", "本机真实例子"],
            [".service", "一个常驻进程或一次性任务", "cron.service、nginx.service"],
            [".timer", "按时间触发另一个 unit", "apt-daily.timer"],
            [".socket", "监听端口，有连接才起服务", "dbus.socket"],
            [".target", "一组 unit 的集合（像“运行级别”）", "multi-user.target"],
            [".mount", "挂载点（fstab 会被转成它）", "-.mount"]]
    table(s, M, y + 1.10, 7.45, [1.35, 3.35, 2.75], rows, size=8.4, row_h=0.30, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.02, "本机有多少 unit 可读", "green")
    out_block(s, rx, y + 0.30, 4.40, 0.72, [
        "$ ls /lib/systemd/system/*.service | wc -l",
        "212            ← 全是真实文件，可以直接读",
    ], size=7.2, label="实测", accent=P["green"])
    label(s, rx, y + 1.10, "目录约定（背下来）", "orange")
    for i, (p_, d) in enumerate([
            ("/lib/systemd/system/", "包自带的，升级会被覆盖——别改"),
            ("/etc/systemd/system/", "你写的、覆盖用的——优先级更高"),
            ("/run/systemd/system/", "运行时生成的，重启就没")]):
        text(s, rx, y + 1.38 + i * 0.52, 4.40, 0.22, p_, size=8.4, color=P["ink"], bold=True)
        text(s, rx, y + 1.60 + i * 0.52, 4.40, 0.28, d, size=8.0, color=P["sub"])
    quote(s, M, y + 4.10, 7.45, 0.76,
          "为什么“改 unit 不生效”十次有八次是改错了目录：改 /lib 里的文件，下次 apt upgrade 就被覆盖回原样；"
          "要改就复制到 /etc/systemd/system/ 同名文件覆盖。", size=9.2)
    foot(s, prs, "PID 1 = systemd；unit 是描述单位；自己写的放 /etc/systemd/system/")


# ============================================================ 05 unit 三段
def p05(prs):
    s, y = pg(prs, "§1 unit", "三段：Unit 描述、Service 怎么跑、Install 怎么起",
              "一个 .service 文件只有这三段；下面这份是系统自带的 cron.service，逐字段都能对上")
    code_s = """[Unit]
Description=Regular background program processing daemon
Documentation=man:cron(8)
After=remote-fs.target nss-user-lookup.target

[Service]
EnvironmentFile=-/etc/default/cron
ExecStart=/usr/sbin/cron -f -P $EXTRA_OPTS
IgnoreSIGPIPE=false
KillMode=process
Restart=on-failure

[Install]
WantedBy=multi-user.target"""
    code(s, M, y + 0.02, 6.85, code_s, size=7.2)
    rows = [["字段", "含义", "注意"],
            ["Description", "一句话说明", "status 第一行"],
            ["After / Before", "只是顺序，不是依赖", "依赖用 Requires"],
            ["EnvironmentFile=-", "前缀 - 表示文件可缺失", "不加 - 就致命"],
            ["ExecStart", "必须绝对路径", "不走 PATH"],
            ["KillMode=process", "只杀主进程", "默认整个 cgroup"],
            ["Restart=on-failure", "非 0 或被信号杀才重启", "正常退出不重启"],
            ["WantedBy=", "装进哪个 target 的 wants", "enable 用它建链接"]]
    table(s, 7.75, y + 0.02, 4.95, [1.60, 1.75, 1.60], rows, size=7.4, row_h=0.30, mono_cols=(0,))
    out_block(s, 7.75, y + 2.92, 4.95, 0.70, [
        "$ systemd-analyze verify /etc/systemd/system/hello.service",
        "（无输出）exit=0     ← 语法与路径都对",
    ], size=7.0, label="实测：verify 通过时静默", accent=P["green"])
    out_block(s, M, y + 2.70, 6.85, 0.86, [
        "$ grep -l 'Restart=' /lib/systemd/system/*.service | wc -l",
        "9        ← 系统自带 unit 里就有 9 个写了 Restart，读真实文件最快",
    ], size=7.2, label="实测：真实 unit 是最好的教材", accent=P["blue"])
    quote(s, M, y + 3.84, 6.85, 0.76,
          "读法：先看 [Service] 的 ExecStart 与 Type（决定怎么跑），再看 [Install] 的 WantedBy（决定怎么开机起），"
          "[Unit] 里的 After 只管顺序。", size=9.0)
    foot(s, prs, "三段各管一件事：描述、怎么跑、怎么开机起；字段含义直接查 man systemd.service")


# ============================================================ 06 Type
def p06(prs):
    s, y = pg(prs, "§1 Type", "Type= 选错，systemctl 会一直等或立刻判失败",
              "区别只有一个：systemd 认为“什么时候算启动成功”")
    rows = [["Type=", "systemd 怎么判断“起来了”", "典型程序", "真实例子"],
            ["simple", "ExecStart 一 fork 出来就算成功", "前台常驻、自己不会 daemon 的", "cron.service"],
            ["forking", "等父进程退出、子进程留下（传统 daemon）", "老式服务、自己双击 fork 的", "nginx.service"],
            ["oneshot", "等进程跑完才算成功", "一次性的初始化脚本", "apt-daily.service"],
            ["notify", "等程序自己调 sd_notify(READY=1)", "systemd 原生服务", "dbus.service"],
            ["idle", "等其他任务都起完再跑", "调试用、输出别抢屏", "很少用"]]
    table(s, M, y + 0.02, 7.45, [1.15, 3.30, 2.10, 1.55], rows, size=8.4, row_h=0.36, mono_cols=(0,))
    out_block(s, M, y + 2.52, 7.45, 0.96, [
        "$ grep -E '^(Type|ExecStart)' /lib/systemd/system/apt-daily.service",
        "Type=oneshot",
        "ExecStart=/usr/lib/apt/apt.systemd.daily update   ← 跑完就结束，天生 oneshot",
    ], size=7.2, label="实测：从真实文件反推该选哪个 Type")
    rx = 8.30
    label(s, rx, y + 0.02, "三个直接的后果", "orange")
    for i, t in enumerate([
            "simple 但程序其实 fork 了 → systemd 以为主进程退了，判定失败并重启，死循环",
            "forking 但程序不 fork → systemctl start 卡住直到超时（90 秒）",
            "oneshot 却写了个常驻程序 → 永远等不到“完成”，start 一直挂着"]):
        text(s, rx, y + 0.30 + i * 0.86, 4.40, 0.80, "·  " + t, size=8.4, color=P["sub"])
    quote(s, rx, y + 2.94, 4.40, 0.92,
          "判断口诀：程序前台跑不 fork 就是 simple；是传统 daemon（自己 detach）就是 forking；跑完就结束就是 oneshot。",
          size=8.6)
    quote(s, M, y + 3.76, 7.45, 0.72,
          "Type=notify 的程序如果没实现 sd_notify，systemd 会等到 TimeoutStartSec（默认 90 秒）才判失败——"
          "“启动很慢”经常是这个问题。", size=9.2)
    foot(s, prs, "Type 决定“什么时候算起来了”；选错就是超时或无限重启")


# ============================================================ 07 enable vs start
def p07(prs):
    s, y = pg(prs, "§1 enable ≠ start", "enable 只是建一个软链接；start 才真的让 PID 1 去起进程",
              "本机没有 systemd，所以这条区别被我实测成了“一条成功、一条失败”——反而最清楚")
    out_block(s, M, y + 0.02, 7.45, 0.96, [
        "$ sudo systemctl enable /etc/systemd/system/hello.service",
        "Created symlink /etc/systemd/system/multi-user.target.wants/hello.service → /etc/systemd/system/hello.service.",
        "exit=0          ← 没有 PID 1 也成功了：它只是建链接",
    ], size=7.0, label="实测：enable 成功（因为不需要守护进程）", accent=P["green"])
    out_block(s, M, y + 1.10, 7.45, 0.86, [
        "$ systemctl start hello.service",
        "System has not been booted with systemd as init system (PID 1). Can't operate.",
        "Failed to connect to bus: Host is down          ← start 要找 PID 1，找不到",
    ], size=7.0, label="实测：start 失败（因为要连 D-Bus 找 PID 1）", accent=P["orange"])
    out_block(s, M, y + 2.08, 7.45, 0.86, [
        "$ ls -l /etc/systemd/system/multi-user.target.wants/",
        "cron.service -> /lib/systemd/system/cron.service",
        "hello.service -> /etc/systemd/system/hello.service      ← 刚建的",
    ], size=7.0, label="实测：wants 目录里全是软链接，这就是“开机自启”的全部")
    rows = [["命令", "做了什么", "需要 PID 1 吗"],
            ["systemctl enable X", "建 wants 软链接", "不需要"],
            ["systemctl disable X", "删软链接", "不需要"],
            ["systemctl start X", "让 PID 1 现在起它", "需要"],
            ["systemctl enable --now X", "两件事一起做", "需要"],
            ["systemctl is-enabled X", "看链接在不在", "不需要"]]
    table(s, 8.30, y + 0.02, 4.40, [2.00, 1.45, 0.95], rows, size=8.0, row_h=0.32, mono_cols=(0,))
    quote(s, 8.30, y + 2.20, 4.40, 0.96,
          "所以“开机不自启”的排错顺序是：is-enabled 看链接 → 有链接还不起，才去查 unit 本身。"
          "这两件事失败的原因完全不同。", size=8.6)
    quote(s, M, y + 3.20, 7.45, 0.72,
          "反面推论：容器里 enable 成功、start 失败，说明 enable 完全可以在构建镜像时离线做——"
          "很多 Dockerfile 就是这么“预置服务”的。", size=9.0)
    foot(s, prs, "enable = 建软链接（开机起）；start = 现在起；两者失败原因完全不同")


# ============================================================ 08 Restart
def p08(prs):
    s, y = pg(prs, "§1 Restart", "Restart= 决定“崩了要不要拉起来”；RestartSec 决定“等多久”",
              "本机没有 systemd，我用 15 行 shell 把这两个字段的行为原样复现了一遍")
    out_block(s, M, y + 0.02, 7.45, 1.36, [
        "$ ./supervisor.sh        # 模拟 Restart=on-failure + RestartSec=2",
        "[13:07:22] 第 1 次启动   程序启动，2 秒内崩掉   退出码=3",
        "[13:07:22] on-failure：等 2 秒再拉起",
        "[13:07:24] 第 2 次启动   退出码=3",
        "[13:07:26] 第 3 次启动   退出码=3",
        "[13:07:28] 达到上限，放弃（systemd 里对应 StartLimitBurst）",
    ], size=7.2, label="实测：正好每 2 秒一次，和 RestartSec 一致", accent=P["orange"])
    rows = [["Restart=", "什么时候重启", "别踩"],
            ["no（默认）", "从不", "写服务时最常忘的字段"],
            ["on-failure", "非 0 退出、被信号杀、超时", "最常用"],
            ["always", "不管怎么退都重启", "程序自己会正常退出时=死循环"],
            ["on-abnormal", "只有被信号杀或超时", "少见"],
            ["on-success", "只有正常退出才重启", "很反直觉，几乎不用"]]
    table(s, M, y + 1.52, 7.45, [1.55, 3.40, 2.50], rows, size=8.4, row_h=0.30, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.02, "配套的两个保险", "green")
    for i, (t, d) in enumerate([
            ("RestartSec=2", "两次重启之间至少等 2 秒，防止疯狂刷日志"),
            ("StartLimitBurst=5 / StartLimitIntervalSec=10", "10 秒内超过 5 次就彻底放弃，进入 failed"),
            ("Restart=always + 正常退出", "变成死循环，日志瞬间几十 G（真实事故）")]):
        text(s, rx, y + 0.30 + i * 0.86, 4.40, 0.24, t, size=8.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.86, 4.40, 0.44, d, size=8.0, color=P["sub"])
    quote(s, rx, y + 2.72, 4.40, 0.92,
          "Restart 不是万能的：它救不了“一启动就崩”的程序，只会让它崩 5 次然后 failed——真正的修法还是看日志。",
          size=8.6)
    quote(s, M, y + 3.46, 7.45, 0.76,
          "注意 RestartSec 与 StartLimit* 的互动：程序 0.1 秒崩一次时，光有 RestartSec=2 也会在 10 秒内崩 5 次，"
          "于是被 Restart 逻辑放弃——这是 systemd 保护自己的机制。", size=9.0)
    foot(s, prs, "on-failure 是默认该写的值；配 RestartSec 与 StartLimit 做刹车")


# ============================================================ 09 reload 与 verify
def p09(prs):
    s, y = pg(prs, "§1 改完要 reload", "改完 unit 必须 daemon-reload；但 reload 只重读文件，不重启进程",
              "verify 能替你查一半的错，另一半只有真启动才暴露——四个案例分得清")
    rows = [["案例", "systemd-analyze verify 的结果", "说明"],
            ["完全正确", "静默，exit=0", "语法与可执行文件都对"],
            ["没有 ExecStart", "Service has no ExecStart=... Refusing. / has a bad unit file setting.", "exit=0 但报错（注意！）"],
            ["ExecStart 不存在", "Command /tmp/lx07/nope.sh is not executable: No such file or directory", "exit=1，能查出来"],
            ["EnvironmentFile 不存在", "（什么都不报）exit=0", "查不出，只有真启动才炸"],
            ["缺 [Install] WantedBy", "（什么都不报）exit=0", "enable 时才报"]]
    table(s, M, y + 0.02, 7.45, [1.95, 4.05, 1.45], rows, size=7.8, row_h=0.32)
    out_block(s, M, y + 2.36, 7.45, 0.86, [
        "$ systemctl daemon-reload && systemctl restart app",
        "（本机没有 systemd，跑不了；它的语义是：重读 /etc 下所有 unit，然后重启进程）",
    ], size=7.0, label="语义（本机跑不了，如实标注）", accent=P["blue"])
    rx = 8.30
    label(s, rx, y + 0.02, "reload 到底做了什么", "green")
    for i, t in enumerate([
            "读 /etc/systemd/system/ 与 /lib/systemd/system/ 全部 unit",
            "算依赖关系（Before/After/Wants/Requires）",
            "**不**重启已经在跑的进程：改了 ExecStart 也不生效，必须 restart",
            "所以标准动作永远是：改 → daemon-reload → restart → status"]):
        text(s, rx, y + 0.30 + i * 0.64, 4.40, 0.60, "·  " + t, size=8.2, color=P["sub"])
    quote(s, rx, y + 2.94, 4.40, 1.10,
          "verify 的两个陷阱：① 报错时退出码可能是 0（别只看 $?）；② 它不检查 EnvironmentFile、"
          "不检查程序运行时的行为。所以 verify 通过 ≠ 能跑起来。", size=8.4)
    foot(s, prs, "改完 reload 再 restart；verify 能查路径与语法，查不出环境与运行时")


# ============================================================ 10 三步查错
def p10(prs):
    s, y = pg(prs, "§1 排错", "服务起不来：三步走到根因，别一上来就重装",
              "status 看状态与退出码 → journalctl -u 看日志 → 手跑 ExecStart 复现")
    steps = [("① systemctl status 名", "看三样：Active 是 failed 还是 activating、最后一行的退出码、"
                                    "以及它提示你去看哪条日志", "failed (Result: exit-code) → 程序自己退的"),
             ("② journalctl -u 名 -n 50", "看程序自己的 stderr。九成根因在这一步就出来了："
                                         "端口被占、文件没权限、变量没设", "-n 50 先看尾巴，再 --since 收窄"),
             ("③ 手跑 ExecStart", "把 ExecStart 那行原样在 shell 里跑一遍。跑得通=环境问题（§3），"
                                "跑不通=程序问题", "注意用最小环境跑，见右栏")]
    cy = y + 0.02
    for t, d, tip in steps:
        text(s, M, cy, 2.30, 0.26, t, size=10.4, color=P["orange"], bold=True)
        text(s, M, cy + 0.30, 7.45, 0.52, d, size=8.8, color=P["ink"])
        text(s, M + 0.14, cy + 0.76, 7.30, 0.24, "提示：" + tip, size=8.2, color=P["sub"])
        cy += 1.06
    out_block(s, M, y + 3.28, 7.45, 0.94, [
        "$ env -i /bin/sh -c '/tmp/lx07/hello.sh'",
        "GREET= TO=                 ← 最小环境下手跑，变量全丢：这就是“手跑成功、服务失败”",
    ], size=7.0, label="实测：用 env -i 模拟服务的环境来手跑", accent=P["orange"])
    rx = 8.30
    label(s, rx, y + 0.02, "本机能跑到哪一步", "green")
    for i, t in enumerate([
            "status：跑不了（没有 systemd），真实报错见 p7",
            "journalctl：跑不了（无 journald），真实报错是 No journal files were found",
            "手跑 ExecStart：能跑，而且这一步最有用",
            "旁证：systemd-analyze verify 能查路径写错"]):
        text(s, rx, y + 0.30 + i * 0.58, 4.40, 0.54, "·  " + t, size=8.2, color=P["sub"])
    quote(s, rx, y + 2.66, 4.40, 1.20,
          "最常见的三类根因，按出现频率排：① 工作目录不对（unit 里没写 WorkingDirectory，默认是 /）；"
          "② 用户不对（User= 换人后没权限读文件）；③ 环境不对（PATH 里没有那个命令）。", size=8.2)
    foot(s, prs, "status → journalctl → 手跑 ExecStart；手跑要用最小环境才复现得出来")


# ============================================================ 11 cron 五段
def p11(prs):
    s, y = pg(prs, "§2 cron", "cron 五段式：分 时 日 月 周，后面跟着要执行的命令",
              "本机真起了 cron 守护进程、真装了 crontab、真等到 13:05:01 跑出结果")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ sudo /usr/sbin/cron        # 容器里没有 systemd，手动起守护进程",
        "$ ps -eo pid,user,comm | grep -w cron",
        " 5040 root     cron",
        "$ printf '* * * * * date >> /tmp/lx07/tick2.log\\n' | crontab -",
        "$ cat /tmp/lx07/tick2.log",
        "Tue Dec 15 13:05:01 CST 2026      ← 整分钟触发，误差不到 1 秒",
    ], size=7.2, label="实测：从起守护进程到看见结果，全流程")
    rows = [["表达式", "含义"],
            ["* * * * *", "每分钟（调试用，别留在生产）"],
            ["0 3 * * *", "每天 03:00"],
            ["*/5 * * * *", "每 5 分钟"],
            ["0 9 * * 1-5", "周一到周五 09:00"],
            ["0 0 1 * *", "每月 1 号 00:00"],
            ["@reboot", "开机时跑一次（等价于没有五段式）"],
            ["@daily / @hourly", "等价 0 0 * * * / 0 * * * *"]]
    table(s, M, y + 1.44, 7.45, [1.95, 5.50], rows, size=8.4, row_h=0.28, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.02, "三件容易混的事", "orange")
    for i, (t, d) in enumerate([
            ("crontab -e", "编辑当前用户的表（用的是 $EDITOR）"),
            ("crontab -l", "列出来看。看不到自己写的，就是装错了用户"),
            ("/etc/crontab 与 /etc/cron.d/*", "系统级，格式多一列“用户名”"),
            ("/etc/cron.{hourly,daily,weekly}", "放脚本即可，不用写时间")]):
        text(s, rx, y + 0.30 + i * 0.66, 4.40, 0.24, t, size=8.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.66, 4.40, 0.34, d, size=8.0, color=P["sub"])
    quote(s, M, y + 4.20, 7.45, 0.72,
          "cron 最小精度是分钟，没有秒。要秒级就得自己写循环，或者用 systemd timer 的 OnCalendar=*:*:0/5。",
          size=9.0)
    foot(s, prs, "五段式 + 命令；@ 系列是简写；系统级文件多一列用户名")


# ============================================================ 12 cron 最小环境
def p12(prs):
    s, y = pg(prs, "§2 最小环境", "cron 只给你三样：两段 PATH、HOME、/bin/sh",
              "这不是 bug，是 1970 年代的设计：cron 不启动登录 shell，所以什么配置都不读")
    out_block(s, M, y + 0.02, 7.45, 1.22, [
        "# crontab 里写：* * * * * echo \"PATH=$PATH HOME=$HOME SHELL=$SHELL\" > /tmp/lx07/cron_env.txt",
        "$ cat /tmp/lx07/cron_env.txt",
        "PATH=/usr/bin:/bin HOME=/home/user SHELL=/bin/sh",
        "# 再看它用什么 shell 执行",
        "$ cat /tmp/lx07/cron_shell.txt",
        "shell=/bin/sh ppid=5133",
    ], size=7.2, label="实测：cron 的真实环境", accent=P["orange"])
    rows = [["你以为有的", "cron 实际给的", "后果"],
            ["PATH 一大串（含 ~/.local/bin）", "PATH=/usr/bin:/bin", "python3/pip 找不到"],
            ["SHELL=/bin/bash", "/bin/sh（dash）", "[[ ]]、数组、source 全报错"],
            ["~/.bashrc 里的变量", "一个都没有", "脚本里 \$MYVAR 是空的"],
            ["别名 alias", "没有", "ll、gs 之类命令不存在"],
            ["工作目录", "HOME（本例 /home/user）", "相对路径全错"]]
    table(s, M, y + 1.36, 7.45, [2.75, 2.35, 2.35], rows, size=8.2, row_h=0.30)
    rx = 8.30
    label(s, rx, y + 1.36, "所以脚本要自带环境", "green")
    code(s, rx, y + 1.64, 4.40, """#!/bin/bash
# 三行防御，写在脚本最上面
export PATH=/usr/local/bin:/usr/bin:/bin
cd "$(dirname "$0")" || exit 1
source /etc/profile.d/app.sh""", size=7.2)
    quote(s, rx, y + 3.06, 4.40, 0.92,
          "更省事的做法：crontab 里显式声明 PATH，一行搞定——PATH=/usr/local/bin:/usr/bin:/bin 写在表的最上面。",
          size=8.4)
    quote(s, M, y + 3.42, 7.45, 0.80,
          "证据链：05 讲讲过的 SHELL 变量在这里起作用——cron 用 /bin/sh -c 执行，而你的 .bashrc 只在 bash 交互式启动时才被读，",
          size=9.0)
    foot(s, prs, "cron 只有 PATH=/usr/bin:/bin、HOME、/bin/sh；别指望任何 rc 文件")


# ============================================================ 13 三个坑
def p13(prs):
    s, y = pg(prs, "§2 三个坑", "cron 不执行，九成是这三件事：% 没转义、相对路径、输出丢了",
              "三条我都在本机踩了一遍，各有真实的“失败证据”")
    out_block(s, M, y + 0.02, 7.45, 0.86, [
        "# 错：date +%Y%m%d 里的 % 被 cron 当成“换行符”",
        "* * * * * date +%Y%m%d > /tmp/lx07/pct_fail.log",
        "结果：pct_fail.log 根本没生成（命令被截成 date + ，后面全变成 stdin）",
    ], size=7.2, label="坑 1：% 必须写成 \\%", accent=P["orange"])
    out_block(s, M, y + 0.98, 7.45, 0.86, [
        "# 对：写成 \\% 就好",
        "* * * * * date +\\%Y\\%m\\%d > /tmp/lx07/pct_ok.log",
        "结果：pct_ok.log = 20261215",
    ], size=7.2, label="实测：转义后正常", accent=P["green"])
    out_block(s, M, y + 1.94, 7.45, 0.86, [
        "# 坑 2：脚本靠自己的环境变量（GREET/TO 只写在 EnvironmentFile 里）",
        "* * * * * cd /tmp/lx07 && ./hello.sh > /tmp/lx07/cron_b.log 2>&1",
        "结果：cron_b.log = GREET= TO=      ← 两个都是空",
    ], size=7.2, label="实测：cron 不读 environment 类配置", accent=P["orange"])
    out_block(s, M, y + 2.90, 7.45, 0.90, [
        "# 坑 3：不重定向输出",
        "* * * * * echo hello-from-cron-no-redirect",
        "结果：/var/mail 是空的（没有 MTA），这条输出就这么没了；排错时你什么也看不到",
    ], size=7.2, label="实测：输出被静默丢弃")
    rx = 8.30
    label(s, rx, y + 0.02, "三条纪律", "green")
    for i, t in enumerate([
            "命令里所有 % 一律写成 \\%",
            "一律写绝对路径：脚本、日志、cd 的目标",
            "一律 `>> 日志 2>&1`，否则失败时零线索",
            "更稳的写法：把逻辑收进脚本，crontab 只留一行 */5 * * * * /opt/app/job.sh"]):
        text(s, rx, y + 0.30 + i * 0.72, 4.40, 0.68, "·  " + t, size=8.2, color=P["sub"])
    quote(s, rx, y + 3.18, 4.40, 0.86,
          "用 mail 排错的时代过去了：现在统一 `>> /var/log/job.log 2>&1`，出问题只看一个文件。",
          size=8.4)
    foot(s, prs, "% 要转义、路径要绝对、输出要重定向——三条都守住，cron 基本不出事")


# ============================================================ 14 装不进去与系统级
def p14(prs):
    s, y = pg(prs, "§2 安装与系统级", "crontab 装不进去时会直接告诉你第几段错了；系统级文件多一列用户名",
              "这两件事都在本机真跑过")
    out_block(s, M, y + 0.02, 7.45, 0.86, [
        "$ printf '* * * * * * date\\n' | crontab -      # 多写了一段",
        "\"-\":0: bad command",
        "errors in crontab file, can't install.       exit=1",
    ], size=7.2, label="实测：段数多了", accent=P["orange"])
    out_block(s, M, y + 1.00, 7.45, 0.82, [
        "$ printf '99 * * * * date\\n' | crontab -        # 分钟写了 99",
        "\"-\":0: bad minute",
        "errors in crontab file, can't install.       exit=1",
    ], size=7.2, label="实测：字段越界")
    out_block(s, M, y + 1.94, 7.45, 1.06, [
        "# 系统级：/etc/cron.d/lx07demo，多一列“以谁的身份跑”",
        "* * * * * root date >> /tmp/lx07/syscron.log",
        "$ cat /tmp/lx07/syscron.log",
        "Tue Dec 15 13:06:01 CST 2026",
        "Tue Dec 15 13:07:01 CST 2026",
    ], size=7.2, label="实测：系统级 cron.d 每分钟跑了一次", accent=P["green"])
    rx = 8.30
    label(s, rx, y + 1.94, "四种放脚本的地方", "green")
    for i, (t, d) in enumerate([
            ("crontab -e", "当前用户，五段式，无用户名"),
            ("/etc/crontab", "系统级，多一列用户"),
            ("/etc/cron.d/名字", "系统级，同上，推荐用这个"),
            ("/etc/cron.daily/脚本", "不用写时间，由 cron.daily 触发"),
            ("systemd timer", "现代做法，见 p15")]):
        text(s, rx, y + 2.22 + i * 0.56, 4.40, 0.24, t, size=8.2, color=P["ink"], bold=True)
        text(s, rx, y + 2.44 + i * 0.56, 4.40, 0.28, d, size=7.8, color=P["sub"])
    quote(s, M, y + 3.12, 7.45, 0.76,
          "注意 bad minute / bad command 里的 \"-0\"：它说的是“从 stdin 读的第 0 行”——所以用 `crontab 文件` 装时，"
          "行号才对得上真实文件。", size=9.0)
    foot(s, prs, "装不进去会报第几段错；系统级文件多一列用户名；脚本目录不用写时间")


# ============================================================ 15 timer
def p15(prs):
    s, y = pg(prs, "§2 timer", "systemd timer 是 cron 的现代替代：一个 .timer 配一个 .service",
              "OnCalendar 的表达式我这台机器可以直接解析出下次触发时间（真跑）")
    out_block(s, M, y - 0.02, 7.45, 0.98, [
        "$ cat /lib/systemd/system/apt-daily.timer",
        "OnCalendar=*-*-* 6,18:00        ← 每天 6 点和 18 点",
        "RandomizedDelaySec=12h          ← 随机延后 0–12 小时（避免全网同时打镜像站）",
        "Persistent=true                 ← 关机错过的那次，开机后补跑",
    ], size=7.2, label="实测：真实 timer 文件（apt 每天更新就是这么跑的）")
    out_block(s, M, y + 1.05, 7.45, 1.28, [
        "$ systemd-analyze calendar <表达式>          # 本机 13:0x 跑的",
        "daily          -> *-*-* 00:00:00        Next: 12-16 00:00",
        "*-*-* 03:00:00 -> *-*-* 03:00:00        Next: 12-16 03:00",
        "*:0/15         -> *-*-* *:00/15:00      Next: 12-15 13:15",
        "Mon..Fri 09:00 -> Mon..Fri *-*-* 09:00  Next: 12-16 09:00",
        "hourly         -> *-*-* *:00:00         Next: 12-15 14:00",
    ], size=6.9, label="实测：五种表达式 + 下次触发时间（Normalized 是它归一化后的写法）", accent=P["green"])
    rows = [["", "cron", "systemd timer"],
            ["写在哪", "crontab 一行", ".timer + .service 两个文件"],
            ["环境", "PATH=/usr/bin:/bin，/bin/sh", "同样干净，但可 Environment= 显式给"],
            ["日志", "自己去 mail 或重定向", "journalctl -u 名 直接看"],
            ["错过补偿", "没有（关机就跳过）", "Persistent=true 会补"],
            ["依赖关系", "无", "After=/Requires= 能等网络就绪"],
            ["精度", "分钟", "秒（OnCalendar 可到秒）"]]
    table(s, M, y + 2.50, 7.45, [1.45, 2.60, 3.40], rows, size=7.8, row_h=0.23, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.96, "最小可用的 timer 三件套", "orange")
    code(s, rx, y + 1.24, 4.40, """; /etc/systemd/system/job.service
[Unit]
Description=daily job
[Service]
Type=oneshot
ExecStart=/opt/app/job.sh

; /etc/systemd/system/job.timer
[Unit]
Description=run job daily
[Timer]
OnCalendar=*-*-* 03:00:00
Persistent=true
[Install]
WantedBy=timers.target""", size=6.4)
    quote(s, rx, y + 4.30, 4.40, 0.62,
          "命令：systemctl enable --now job.timer；用 systemctl list-timers 看下次触发。",
          size=8.0)
    foot(s, prs, "timer = .timer（何时） + .service（跑什么）；calendar 表达式可用 systemd-analyze 验")


# ============================================================ 16 cron 还是 timer
def p16(prs):
    s, y = pg(prs, "§2 怎么选", "什么时候用 cron，什么时候用 timer",
              "结论先给：新项目用 timer，老机器与轻量容器用 cron")
    cols = [("用 cron 更好", "green", ["只有一条命令、一分钟级、无依赖：*/5 * * * * /opt/x.sh",
                                   "容器里没有 systemd（本讲就是这种环境）——cron 能手动起",
                                   "老系统或轻量镜像，不想装 systemd",
                                   "需要快速 crontab -l 看一眼别人排了什么"]),
            ("用 timer 更好", "orange", ["需要在开机/网络就绪/挂载完成后才跑（After=/Requires=）",
                                      "需要补跑错过的那次（Persistent=true）",
                                      "需要秒级精度，或要限流（CPUQuota=）",
                                      "需要 journalctl -u 直接看输出，不想再配日志重定向"])]
    x = M
    for t, tone, items in cols:
        color = _c(tone)
        rect(s, x, y + 0.04, 5.9, 0.05, fill=color)
        text(s, x, y + 0.18, 5.9, 0.30, t, size=13.5, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, y + 0.62 + i * 0.46, 5.9, 0.42, "·  " + it, size=9.2, color=P["ink"])
        x += 6.18
    quote(s, M, y + 2.62, CW, 0.72,
          "一句话判断：任务需要“等条件就绪再跑”或“错过了要补”，就是 timer；只是“到点敲一下”，cron 更省事。",
          size=11.2)
    label(s, M, y + 3.50, "本讲这一台机器的真实结论", "blue")
    text(s, M, y + 3.78, CW, 0.62,
         "容器里 PID 1 是 dumb-init，systemd timer 完全用不了；cron 可以 sudo /usr/sbin/cron 手动起，"
         "所以本讲 §2 的实验全部用 cron 完成——这也是很多 CI 容器里定时任务用 cron 的原因。", size=9.4, color=P["sub"])
    foot(s, prs, "要依赖与补偿用 timer；要轻量与容器用 cron")


# ============================================================ 17 环境变量
def p17(prs):
    s, y = pg(prs, "§3 环境变量", "环境变量是进程启动时带进来的一包字符串",
              "子进程继承父进程的这份拷贝，反之不行——记住这一句，后面所有“服务里读不到”都是它的推论")
    out_block(s, M, y + 0.02, 7.45, 1.00, [
        "$ (export LEAK=1; echo \"子 shell 内 LEAK=$LEAK\")",
        "子 shell 内 LEAK=1",
        "$ echo \"回到外层 LEAK=${LEAK:-无}\"",
        "回到外层 LEAK=无        ← 赋值只在子进程里，父进程看不到",
    ], size=7.2, label="实测：export 不回流父进程", accent=P["orange"])
    out_block(s, M, y + 1.12, 7.45, 0.94, [
        "$ env -i /bin/bash --noprofile --norc -c 'echo \"PATH=[$PATH] HOME=[$HOME] LANG=[$LANG]\"'",
        "PATH=[/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin]",
        "HOME=[]  LANG=[]        ← 清空之后：PATH 是 bash 自己编进去的默认值，HOME 与 LANG 都没了",
    ], size=7.0, label="实测：env -i 清空一切后还剩什么")
    rows = [["动作", "影响范围", "例子"],
            ["VAR=值", "只在当前 shell 里，不传给子进程", "临时用一下"],
            ["export VAR=值", "当前 shell + 之后 fork 的子进程", "服务要读它就靠这个"],
            ["VAR=值 命令", "只对这一次命令生效", "LANG=C sort"],
            ["unset VAR", "删掉", "—"],
            [". 文件（source）", "在当前 shell 里执行，改动留下来", "改 ~/.bashrc 后要 source"]]
    table(s, M, y + 2.14, 7.45, [2.05, 3.35, 2.05], rows, size=8.4, row_h=0.28, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.02, "查看与传递", "green")
    out_block(s, rx, y + 0.30, 4.40, 1.00, [
        "$ printenv | wc -l",
        "37                  ← 当前 shell 的变量数",
        "$ env -i 命令        ← 变量清零后跑",
    ], size=7.0, label="实测")
    quote(s, rx, y + 1.48, 4.40, 1.30,
          "关键推论：进程 A 启动时，内核把 A 的环境变量包抄给它；A 再 fork 子进程时子进程继承这份拷贝。"
          "所以 systemd 起的进程、cron 起的进程，都拿不到你终端里的变量。", size=8.2)
    analogy(s, y + 4.10, "相当于 Windows 的“系统变量/用户变量”：设完要重开一个窗口才生效，已经打开的程序读不到新值。")
    foot(s, prs, "变量随 fork 向下传，不向上传；export 的“向”就是“传给子进程”")


# ============================================================ 18 四种 shell
def p18(prs):
    s, y = pg(prs, "§3 读哪个文件", "四种 shell 调用，读四个不同的文件",
              "这是“变量时有时无”的总根源。用独立 HOME 造三个带标记的文件，六种调用逐个跑（不动你的真实环境）")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "# ~/.bashrc 写 MARK_BASHRC=1；~/.profile 写 MARK_PROFILE=1；~/.bash_profile 写 MARK_BASH_PROFILE=1",
        "1) bash -c      → B=无  P=无  BP=无     非交互非登录，什么都不读",
        "2) bash -i      → B=1   P=无  BP=无     交互：读 ~/.bashrc",
        "3) bash -l      → B=无  P=无  BP=1      登录：读 ~/.bash_profile",
        "4) bash -l（无 .bash_profile）→ B=无 P=1 BP=无    退回读 ~/.profile",
        "5) sh -l        → B=无  P=1   BP=无      读 ~/.profile",
    ], size=7.0, label="实测：六种调用，六个不同的结果")
    rows = [["调用方式", "典型场景", "读什么"],
            ["bash -c", "脚本、cron、systemd 的 ExecStart", "只读 $BASH_ENV（通常没设）"],
            ["bash -i", "你自己开的终端", "~/.bashrc"],
            ["bash -l", "ssh 登录、su -", "~/.bash_profile（没则 ~/.profile）"],
            ["bash -l -i", "登录后的交互终端", "两者都读（通常 .bash_profile 里 source .bashrc）"],
            ["sh -l", "POSIX 登录 shell", "~/.profile"]]
    table(s, M, y + 1.74, 7.45, [1.55, 3.30, 2.60], rows, size=8.2, row_h=0.26, mono_cols=(0,))
    rx = 8.30
    label(s, rx, y + 0.02, "标准写法（Ubuntu 默认就是这样）", "green")
    code(s, rx, y + 0.30, 4.40, """# ~/.profile 里
if [ -n "$BASH_VERSION" ]; then
    [ -f "$HOME/.bashrc" ] && . "$HOME/.bashrc"
fi""", size=7.2)
    for i, t in enumerate([
            "这样写：登录 shell 也会读到 .bashrc",
            "PATH 这种要放在 .profile（登录才需要设一次）",
            "别名放 .bashrc（只有交互式才用得上）"]):
        text(s, rx, y + 1.66 + i * 0.54, 4.40, 0.50, "·  " + t, size=8.2, color=P["sub"])
    quote(s, M, y + 3.48, 7.45, 0.70,
          "所以“我在 .bashrc 里设了变量，为什么服务读不到”的答案就在第一行：服务的 ExecStart 走的是 bash -c 那条路，"
          "什么 rc 文件都不读。", size=9.2)
    foot(s, prs, "-c 不读、-i 读 .bashrc、-l 读 .bash_profile（没有则 .profile）")


# ============================================================ 19 服务的环境
def p19(prs):
    s, y = pg(prs, "§3 服务的环境", "服务与 cron 的环境，和你终端里的不是同一套",
              "本机没有 sshd，所以用“登录 shell 的 PATH”与“cron 的 PATH”直接对比，效果一样")
    out_block(s, M, y + 0.02, 7.45, 1.22, [
        "$ sudo -i sh -c 'echo $PATH'",
        "/opt/gem/bin:/root/.fnm_shell/bin:/root/.npm-global/bin:/root/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin",
        "# 对比 cron 给的：",
        "PATH=/usr/bin:/bin                          ← 只有两段",
    ], size=6.8, label="实测：登录 shell 与 cron 的 PATH 差十段", accent=P["orange"])
    rows = [["谁起的进程", "读 rc 文件吗", "PATH 大概长什么样"],
            ["你的终端（交互）", "读 .bashrc", "十几段，含个人目录"],
            ["ssh host（登录）", "读 .bash_profile/.profile", "十几段"],
            ["ssh host \"命令\"（非交互）", "不读", "只有默认几段"],
            ["systemd 的 ExecStart", "不读", "只有 /usr/local/sbin … /bin"],
            ["cron 的任务", "不读", "/usr/bin:/bin"]]
    table(s, M, y + 1.36, 7.45, [2.85, 2.05, 2.55], rows, size=8.2, row_h=0.28)
    rx = 8.30
    label(s, rx, y + 1.36, "三条解法（按推荐度）", "green")
    for i, (t, d) in enumerate([
            ("① 环境写在 unit 里", "Environment=K=V 或 EnvironmentFile=/etc/app.env，最干净"),
            ("② 程序自己找绝对路径", "/usr/bin/python3 而不是 python3"),
            ("③ 在脚本里 source", "`. /etc/profile.d/app.sh`（cron 场景最实用）")]):
        text(s, rx, y + 1.64 + i * 0.74, 4.40, 0.24, t, size=8.6, color=P["ink"], bold=True)
        text(s, rx, y + 1.88 + i * 0.74, 4.40, 0.42, d, size=8.0, color=P["sub"])
    quote(s, M, y + 3.32, 7.45, 0.80,
          "一个反例记住它：`ssh host 'python3 -V'` 报 command not found，而 `ssh host` 登录后手敲就好——"
          "因为前者走非交互路径，PATH 里没有你的 ~/.local/bin。", size=9.2)
    foot(s, prs, "终端、ssh 命令、systemd、cron 四套环境；服务的环境一律要显式给")


# ============================================================ 20 EnvironmentFile
def p20(prs):
    s, y = pg(prs, "§3 传给服务", "两条正路：Environment= 与 EnvironmentFile=",
              "一个是行内写，一个是从文件读；两条都有语法陷阱——.env 那套 shell 语法在 systemd 里不成立")
    code_s = """; 方式一：行内（适合一两个变量）
[Service]
Environment=GREET=hi LOG_LEVEL=info

; 方式二：文件（适合一堆变量、要改权限）
[Service]
EnvironmentFile=/etc/app/app.env
EnvironmentFile=-/etc/app/optional.env   ; 前缀 - 表示文件不存在也不算错"""
    code(s, M, y + 0.02, 6.85, code_s, size=7.4)
    out_block(s, M, y + 1.86, 6.85, 0.82, [
        "# /etc/app/app.env 的内容（注意：这不是 shell 脚本）",
        "GREET=hi",
        "TO=world",
    ], size=7.2, label="文件格式：一行一个 KEY=VALUE")
    rows = [["你在 .env 里的写法", "systemd 里成立吗", "为什么"],
            ["GREET=hi", "成立", "最简单的一行"],
            ["GREET=\"hello world\"", "引号会连字符一起进值里", "systemd 不做 shell 引号解析"],
            ["GREET=$HOME", "不展开", "写成 $HOME 就是字面 $HOME"],
            ["export GREET=hi", "不认", "EnvironmentFile 不是 shell"],
            ["# 注释", "成立", "整行以 # 开头"]]
    table(s, M, y + 2.80, 6.85, [2.55, 2.05, 2.25], rows, size=8.0, row_h=0.30)
    rx = 7.75
    label(s, rx, y + 0.02, "四种传变量的方式对比", "orange")
    for i, (t, d) in enumerate([
            ("unit 里 Environment=", "最稳，改完 daemon-reload + restart"),
            ("unit 里 EnvironmentFile=", "适合一堆变量；注意不做变量展开"),
            ("脚本里 export", "只有脚本自己与它的子进程能看到"),
            ("/etc/environment", "只对 PAM 登录会话生效，服务读不到"),
            ("~/.bashrc", "只有交互式 bash 读，服务与 cron 都不读")]):
        text(s, rx, y + 0.30 + i * 0.56, 4.95, 0.24, t, size=8.2, color=P["ink"], bold=True)
        text(s, rx, y + 0.54 + i * 0.56, 4.95, 0.28, d, size=7.8, color=P["sub"])
    quote(s, M, y + 4.06, 6.85, 0.72,
          "实测对照：env -i /bin/sh -c /tmp/lx07/hello.sh 输出 GREET= TO=（两个都空）——漏配 Environment= 时就是这个结果。",
          size=9.0)
    quote(s, rx, y + 3.30, 4.95, 0.92,
          "/etc/environment 是最容易误用的一个：它由 PAM 在读登录时塞进环境，systemd 与 cron 都不走 PAM，所以对它无效。",
          size=8.2)
    foot(s, prs, "Environment= 与 EnvironmentFile= 是正路；它不是 shell，引号与 $ 都不展开")


# ============================================================ 21 总表
def p21(prs):
    s, y = pg(prs, "小结", "本讲命令总表",
              "▲ = 本讲新增；01–05 讲讲过的命令不再重复")
    left = [["▲ 命令", "干什么 / 最容易错的地方"],
            ["▲ systemctl status 名", "第一步，看 Active 与退出码"],
            ["▲ systemctl start/stop/restart", "现在起/停/重启（要 PID 1）"],
            ["▲ systemctl enable/disable", "只建/删软链接（不需要 PID 1）"],
            ["▲ systemctl enable --now", "建链接并立刻起"],
            ["▲ systemctl is-enabled", "查链接在不在"],
            ["▲ systemctl daemon-reload", "改完 unit 必须做"],
            ["▲ systemctl list-timers", "看所有定时器下次触发"],
            ["▲ journalctl -u 名 -n 50", "看某个服务的日志尾巴"],
            ["▲ journalctl -u 名 -f", "实时跟"],
            ["▲ systemd-analyze verify 文件", "查 unit 语法与路径"],
            ["▲ systemd-analyze calendar 表达式", "验 OnCalendar 与下次时间"]]
    right = [["▲ 命令", "干什么 / 最容易错的地方"],
             ["▲ crontab -e / -l / -r", "编辑 / 列出 / 清空当前用户的表"],
             ["▲ crontab 文件", "从文件安装（会做语法检查）"],
             ["▲ /etc/cron.d/名字", "系统级，多一列用户名"],
             ["▲ /etc/cron.{daily,hourly}", "放脚本即可"],
             ["▲ sudo /usr/sbin/cron", "容器里手动起守护进程"],
             ["▲ export VAR=值", "传给子进程，不回流父进程"],
             ["▲ env -i 命令", "清空环境跑，模拟服务的处境"],
             ["▲ printenv / env", "看当前所有变量"],
             ["▲ VAR=值 命令", "只对这一次命令生效"],
             [". 文件 / source", "在当前 shell 执行"],
             ["▲ Environment= / EnvironmentFile=", "unit 里传变量的两条正路"]]
    table(s, M, y + 0.02, 5.90, [2.25, 3.65], left, size=7.8, row_h=0.305, mono_cols=(0,))
    table(s, 6.80, y + 0.02, 5.90, [2.25, 3.65], right, size=7.8, row_h=0.305, mono_cols=(0,))
    quote(s, M, y + 4.16, CW, 0.66,
          "只背三件事：enable 建链接 / start 靠 PID 1；cron 只有 /usr/bin:/bin 和 /bin/sh；服务读不到你的 rc 文件。",
          size=10.6)
    foot(s, prs, "systemctl 管服务、crontab 管时间、env/export 管环境——三样撑起运维日常")


# ============================================================ 22 五个坑
def p22(prs):
    s, y = pg(prs, "踩坑", "五个坑，全部有本讲实测支撑",
              "三个是“起不来”，两个是“跑错了地方”")
    rows = [["现象", "真相", "怎么避免"],
            ["enable 成功，重启还是没起", "enable 只建软链接；unit 本身起不来才是问题", "is-enabled → status 分两步查"],
            ["改了 unit 不生效", "没 daemon-reload，或改的是 /lib 里的文件", "复制到 /etc/systemd/system/ 再 reload"],
            ["cron 里的脚本找不到命令", "cron 只有 PATH=/usr/bin:/bin", "脚本里 export PATH，或全写绝对路径"],
            ["cron 任务“成功”但没输出", "输出发给了不存在的 MTA，被丢掉", "一律 >> 日志 2>&1"],
            ["服务里 $VAR 是空的", "ExecStart 走 bash -c，不读 .bashrc", "unit 里 Environment= 显式给"]]
    table(s, M, y + 0.06, CW, [3.60, 4.85, 3.63], rows, size=9.0, row_h=0.56)
    label(s, M, y + 3.44, "最反直觉的一条", "orange")
    text(s, M, y + 3.72, CW, 0.62,
         "systemd-analyze verify 报错时，退出码可能是 0（“没有 ExecStart”那例就是）——判断对错要看输出，不能只看 $?。",
         size=9.4, color=P["sub"])
    quote(s, M, y + 4.42, CW, 0.62,
          "规律：所有“能跑但跑不对”的问题，先问一句“它跑在什么环境里”——九成答案在 PATH、工作目录、用户这三样。",
          size=10.2)
    foot(s, prs, "enable≠start、改完要 reload、cron 没 PATH、输出被丢、服务不读 rc")


# ============================================================ 23 任务
def p23(prs):
    s, y = pg(prs, "动手", "四个任务，都能自己验对错",
              "全部做完约 20 分钟；不需要 systemd（除非你有一台真机器）")
    tasks = [("写一个 unit 并让它通过 verify", "写 /etc/systemd/system/demo.service（Type=simple + ExecStart 指向你的脚本），"
                                        "再用 systemd-analyze verify 校验", "无输出 exit=0；故意把 ExecStart 改成不存在的文件，应报 is not executable"),
             ("验证 enable 只建软链接", "systemctl enable demo，然后看 /etc/systemd/system/multi-user.target.wants/",
              "看到一个 `-> /etc/systemd/system/demo.service` 的软链接；disable 后它消失"),
             ("让 cron 每分鐘跑一次并留下证据", "crontab -e 写 `* * * * * date >> /tmp/tick.log`，等 1–2 分钟",
              "/tmp/tick.log 出现整分钟的时间戳；再故意写未转义的 % 试一次，观察它不生成文件"),
             ("对比两套环境", "分别跑 `bash -c 'echo $PATH'`、`bash -i -c 'echo $PATH'`、`env -i bash --noprofile --norc -c 'echo $PATH'`",
              "三条 PATH 明显不同；能说出“服务拿到的就是第三条”")]
    cy = y + 0.10
    for i, (t, d, chk) in enumerate(tasks, 1):
        text(s, M, cy + 0.02, 0.44, 0.30, f"0{i}", size=12.5, color=P["orange"], bold=True)
        text(s, M + 0.50, cy, 4.6, 0.30, t, size=11.6, color=P["ink"], bold=True)
        text(s, 5.30, cy, 7.35, 0.46, d, size=9.2, color=P["sub"])
        text(s, M + 0.50, cy + 0.52, 11.8, 0.26, "自验：" + chk, size=8.8, color=P["teal"])
        cy += 1.14
    foot(s, prs, "四个任务做完，服务、定时、环境三条线你都能自己验证")


# ============================================================ 24 预期 + 尾页
def p24(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 0.92, 10.6, 0.24, "第 06 讲 · 完", size=11.5, color=P["orange"], bold=True)
    text(s, 1.05, 1.26, 11.0, 0.60, "先问它跑在什么环境里", size=27, color=P["green"], bold=True)
    hairline(s, 2.02, 1.05, 10.9)
    cols = [("你现在会", "green", ["写 unit 三段并 verify 通过",
                               "说清 enable 与 start 的差别",
                               "配 cron 并把输出重定向到日志",
                               "判断“服务读不到变量”的根因"]),
            ("你还不会", "orange", ["机器起不来时怎么救（07 讲）",
                                 "进程为什么慢、卡在哪（08 讲）",
                                 "报错里 undefined symbol 怎么查（09 讲）",
                                 "一套完整的排障顺序（10 讲）"])]
    x = 1.05
    for t, tone, items in cols:
        color = _c(tone)
        text(s, x, 2.22, 5.5, 0.30, t, size=12.0, color=color, bold=True)
        for i, it in enumerate(items):
            text(s, x, 2.58 + i * 0.46, 5.5, 0.38, "·  " + it, size=9.4, color=P["ink"])
        x += 5.75
    quote(s, 1.05, 4.60, 10.9, 0.68,
          "隐性收获：以后看到“开机没起”“定时没跑”“服务报错”，你先想的是三样东西——链接、时间、环境。",
          size=11.0)
    text(s, 1.05, 5.44, 10.9, 0.28, "下一讲 07 两个急救入口：连不上、盘满了——机器还能连的时候，怎么最快定位。",
         size=11.0, color=P["sub"])
    text(s, 1.05, 6.30, 10.9, 0.24,
         "本讲真跑：cron 13:05:01 触发 / enable 真建软链接 / calendar 五种表达式 / 六种 shell 的读取链 / verify 四个案例",
         size=9.4, color=P["line"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"{TOTAL} / {TOTAL}", size=9.4,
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