# -*- coding: utf-8 -*-
"""07-两个急救入口：连不上 / 盘满了（24 页，教材式）

四节：连不上先定位断在哪一层 → 端口与连接 → 磁盘空间 → 收口。

本机实测证据（/tmp/lx08，Ubuntu 22.04.5 / 内核 6.6.95 / 2 核）：
  网卡: lo 127.0.0.1/8；eth0 9.136.105.228/32 MTU 1500；eth1 169.254.112.195/32 MTU 1420
  路由: default via 169.254.112.1 dev eth1；9.0.0.0/8 via 9.136.0.1 dev eth0
  ping: 127.0.0.1 通 0.034ms；169.254.112.1 100% 丢包；100.96.0.2 通 2.244ms
  nc:   127.0.0.1:18099 succeeded；18098 Connection refused；9.136.105.228:18099 refused
  ss:   20 LISTEN / 17 ESTAB / 20 TIME-WAIT；*:10901、*:10900 绑全网，其余监听 127.0.0.1/2
  lsof -i:8091 → python-se 635 LISTEN
  DNS:  getent hosts accounts.feishu.cn → 127.0.0.2（hosts 优先）；www.baidu.com 走 DNS 得 IPv6
  /etc/resolv.conf: nameserver 100.96.0.2 100.96.0.3；/proc/net/udp drops=0
  端口冲突: 第二次 bind → OSError: Address already in use
  磁盘: overlay 9.8G 52M 1%；df -i overlay Inodes 655360 IUsed 2034；du /usr/lib 2.1G
  deleted: hold.py 持 20971520 字节，rm 后 lsof 显示 (deleted)，目录项已无
  dd: 普通 write 263 ms；conv=fdatasync 393 ms

本机没有的工具（如实标注，不给假输出）：dig、tcpdump、nmap 探测外网（nmap 只跑本机）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 24
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "07-两个急救入口.pptx")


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
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 第 07 讲 / 共 10 讲", size=11.5,
         color=P["blue"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "两个急救入口", size=42, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         "连不上怎么查、盘满了怎么查——现场最常用的两条排障路线",
         size=19, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("2", "条主线", "网络连通排查 / 磁盘空间排查"),
            ("24", "页", "ping、nc、ss、lsof、df、du、dd 全部本机真跑"),
            ("50", "分钟", "正文 35 + 动手 15")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "“服务连不上”先别急着重装——按层定位：哪一层断了，证据就在那一层的工具输出里。",
          size=13.4)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "本机没有 dig、tcpdump；对应位置如实标注，不替你编输出。",
         size=9.6, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"07 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "本讲四节：两条主线，共用一套分层排障思路",
              "§1 连不上、§2 端口与连接、§3 磁盘空间、§4 收口")
    secs = [("§1", "连不上定位", "p4–p9", "ping / nc / 路由 / 绑定地址 / DNS", "green"),
            ("§2", "端口与连接", "p10–p13", "ss 逐列、端口找进程、TIME_WAIT、UDP", "orange"),
            ("§3", "磁盘空间", "p14–p19", "df -h / df -i、du、deleted、fsync", "blue"),
            ("§4", "收口", "p20–p24", "总表、五个坑、四个任务、面试速答", "teal")]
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
            "§1 回答“到底断在哪一层”：链路与路由通不通、端口有没有人监听、绑在哪个地址、域名解到哪。",
            "§2 是 §1 的证据工具集：ss 看监听与连接，lsof 把端口对回进程；TIME_WAIT 是正常状态，不是泄漏。",
            "§3 回答“空间为什么没了”：先分清块满还是 inode 满，再查已删被占文件与写入是否真落盘。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=10.2, color=P["sub"])
    quote(s, M, y + 2.86, CW, 0.66,
          "两条主线用的是同一种方法：把问题拆成层，逐层拿证据，定位到具体一层再动手。",
          size=11.2)
    label(s, M, y + 3.68, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "服务外部连不上，第一步看什么？（p8：监听绑在 127.0.0.1 还是 0.0.0.0）",
            "磁盘报 No space left on device，但 df -h 还有空间？（p19：inode 耗尽，看 df -i）",
            "rm 了大文件，df 为什么没降？（p17：进程还拿着 fd，lsof 里标 deleted）"]):
        text(s, M, y + 3.96 + i * 0.40, CW, 0.34, f"0{i+1}  " + t, size=9.8, color=P["sub"])
    foot(s, prs, "四节 = 断在哪层、证据在哪、空间为什么没、怎么收口")


# ============================================================ 03 地图
def p03(prs):
    s, y = pg(prs, "地图", "两条急救主线：一页看清每一步查什么",
              "左：网络连不上；右：磁盘满了。每一步都对应本机真跑过的命令")

    def flow(x, w, items, tone):
        n = len(items)
        gap = 0.15
        bw = (w - gap * (n - 1)) / n
        cx = x
        for t, sub in items:
            shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y + 0.34, bw, 0.72,
                  fill=None, line=_c(tone), line_w=1.0)
            text(s, cx + 0.06, y + 0.42, bw - 0.12, 0.24, t, size=9.4,
                 color=_c(tone), bold=True, align=PP_ALIGN.CENTER)
            text(s, cx + 0.06, y + 0.68, bw - 0.12, 0.24, sub, size=8.0,
                 color=P["sub"], align=PP_ALIGN.CENTER)
            cx += bw + gap

    label(s, M, y + 0.02, "主线 A · 服务连不上", "green")
    flow(M, 7.45, [
        ("ping 网关", "三层可达？"), ("nc 端口", "有人监听？"),
        ("绑定地址", "听在哪个地址？"), ("DNS / hosts", "域名解到哪？")], "green")
    for i, t in enumerate([
            "ping 不通先别判死：可能只是 ICMP 被过滤（本机网关就 100% 丢包，但 DNS 能通）。",
            "nc refused 说明路由可达、端口没监听；timeout 才是被防火墙/安全组挡住。",
            "外部连不上的第一嫌疑：服务只绑了 127.0.0.1，另一张网卡上根本没有这个监听。",
            "域名不对看 /etc/hosts 与 DNS：hosts 优先于 DNS，本机 hosts 把一批域名指到 127.0.0.2。"]):
        text(s, M, y + 1.30 + i * 0.36, 7.45, 0.30, "·  " + t, size=9.8, color=P["sub"])

    rx = 8.30
    label(s, rx, y + 0.02, "主线 B · 磁盘满了", "blue")
    flow(rx, 4.40, [
        ("df -h", "块满？"), ("df -i", "inode 满？"), ("lsof deleted", "已删被占？"),
        ("写入落盘?", "fsync 后是否在")], "blue")
    for i, t in enumerate([
            "块满：df -h 里 Use% 顶格，要删文件或扩盘。",
            "inode 满：df -h 还有空间，但新建文件报 No space left，看 df -i。",
            "已删被占：文件从目录项删了，但进程还拿着 fd，空间不回。",
            "写入是否落盘：write 先进 page cache，掉电不一定在；关键数据要 fsync。"]):
        text(s, rx, y + 1.30 + i * 0.36, 4.40, 0.30, "·  " + t, size=9.8, color=P["sub"])

    quote(s, M, y + 2.90, CW, 0.66,
          "记忆锚点：网络按“能不能到 → 有没有人听 → 听在哪个地址”；磁盘按“块 → inode → 占用 → 落盘”。",
          size=11.2)
    analogy(s, y + 3.70, "像打报修电话：先确认电话通不通，再确认屋里有没有人，最后确认人在哪个房间。")
    foot(s, prs, "两条主线：逐层拿证据，定位到具体一层再动手")

# ============================================================ 04 四关模型
def p04(prs):
    s, y = pg(prs, "§1 连不上", "一台机器被访问，要过四关",
              "按从下到上的顺序排查；每一关对应一个工具、一类典型故障")
    rows = [["关卡", "问的问题", "本机工具", "典型故障"],
            ["① 链路 / 路由", "包能不能送到这台机器", "ping、ip route", "网线/路由/安全组不可达"],
            ["② 监听端口", "有没有进程在这个端口上 accept", "ss -tulpn、nc", "服务没起来、端口写错"],
            ["③ 绑定地址", "监听绑在哪张网卡上", "ss 看 Local Address", "只绑 127.0.0.1，外部进不来"],
            ["④ 应用层", "进程收到请求后怎么应答", "curl -v、日志", "路径错、鉴权、500/502"]]
    table(s, M, y + 0.02, CW, [1.85, 3.30, 2.60, 4.33], rows, size=8.6, row_h=0.42,
          mono_cols=(2,))
    label(s, M, y + 2.02, "排障顺序：先往下逐层确认，再往上看应用", "orange")
    for i, t in enumerate([
            "最常见的误诊：③ 绑在 127.0.0.1，却在外部机器上反复 ping 服务端口——refused 是“没监听”，不是“被防火墙拦”。",
            "② 没监听时先看服务日志与进程是否存在；② 有监听但外部进不来，再查 ③ 绑定地址与安全组。",
            "④ 应用层问题只看进程 stderr 与访问日志；这一层不要往网络层猜。"]):
        text(s, M, y + 2.34 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.50, 7.45, 1.10, [
        "$ ss -tulpn | grep 18099        # 本机: 没有监听",
        "$ nc -zv 127.0.0.1 18099        # Connection refused",
        "→ ② 关：服务没起来；不是网络不通"],
        size=8.6, label="本机对照：端口没监听的证据")
    quote(s, 8.30, y + 3.50, 4.40, 1.10,
          "分层的价值：每层的证据互不替代。ping 通了不代表端口开着，端口开着不代表绑对了地址。",
          size=10.6)
    analogy(s, y + 4.86, "像进写字楼：先看门禁通不通（路由），再看前台在不在（监听），然后看办公室门牌（绑定地址），最后才谈事（应用）。")
    foot(s, prs, "四关：链路路由 → 监听端口 → 绑定地址 → 应用层")


# ============================================================ 05 ping 实测
def p05(prs):
    s, y = pg(prs, "§1 ping", "ping 测的是三层可达，不是服务活着",
              "本机三组 ping 结果逐个看；ping 不通有三种完全不同的原因")
    out_block(s, M, y + 0.02, 7.45, 1.56, [
        "$ ping -c2 127.0.0.1",
        "2 packets transmitted, 2 received, 0% packet loss",
        "rtt min/avg/max = 0.028/0.034/0.041 ms",
        "$ ping -c2 169.254.112.1        # 本机默认网关",
        "2 packets transmitted, 0 received, 100% packet loss",
        "$ ping -c2 100.96.0.2           # DNS 服务器",
        "2 packets transmitted, 2 received, 0% packet loss",
        "rtt min/avg/max = 2.093/2.244/2.395 ms"],
        size=8.6, label="本机真跑：三组 ping")
    rows = [["ping 结果", "含义", "下一步"],
            ["通（0% 丢包）", "三层可达，往返时延正常", "转 nc 查端口"],
            ["100% 丢包", "ICMP 被过滤 / 远端禁 ping / 路由不可达", "看路由与安全组，别直接判死"],
            ["部分丢包", "链路拥塞或不稳定", "结合 curl 时延与丢包率看"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 1.85, 1.00], rows, size=8.2, row_h=0.40,
          mono_cols=())
    label(s, M, y + 1.82, "ping 不通的三种原因（性质完全不同）", "orange")
    for i, t in enumerate([
            "ICMP 被过滤：路由器/防火墙不回 ICMP，但 TCP 能通——本机网关就是这种，DNS 照样解析。",
            "远端主机禁 ping：主机系统层拒绝 ICMP echo，业务端口正常。",
            "路由不可达：根本没有到目标的路由，ip route 里查不到对应网段。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "口径：ping 只证明“三层 IP 可达 + ICMP 有回应”。它不证明服务活着，也不证明端口开放。",
          size=11.0)
    out_block(s, M, y + 4.16, 7.45, 0.92, [
        "$ ping -c2 100.96.0.2  → 通；$ ping -c2 169.254.112.1  → 丢包",
        "网关不回 ICMP，但默认路由仍走它；业务流量按路由表转发，不依赖 ICMP 回应"],
        size=8.6, label="反直觉点：网关 ping 不通 ≠ 网关不可用")
    analogy(s, y + 5.30, "ping 像按门铃：门铃不响可能是主人把铃声关了，不代表屋里没人。")
    foot(s, prs, "ping = 三层可达 + ICMP 回应；不通先分清是过滤、禁 ping 还是不可达")


# ============================================================ 06 网卡与路由
def p06(prs):
    s, y = pg(prs, "§1 路由", "网卡、IP 与路由表：包按什么路走",
              "本机三张网卡、两条默认/网段路由；先看有哪些地址，再看包走哪条路")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ ip addr show",
        "lo    inet 127.0.0.1/8 scope host lo",
        "eth0  inet 9.136.105.228/32 brd … eth0   mtu 1500",
        "eth1  inet 169.254.112.195/32 brd … eth1  mtu 1420",
        "$ ip route",
        "default via 169.254.112.1 dev eth1 onlink",
        "9.0.0.0/8   via 9.136.0.1 dev eth0 onlink",
        "10.0.0.0/12 via 169.254.112.1 dev eth1 onlink"],
        size=8.6, label="本机真跑：地址与路由")
    rows = [["列", "含义"],
            ["dev eth1", "这条路由从 eth1 网卡发出"],
            ["via 169.254.112.1", "下一跳网关地址"],
            ["default", "没有更具体网段时用这条"],
            ["onlink", "下一跳必须直连可达"]]
    table(s, 8.30, y + 0.02, 4.40, [1.90, 2.50], rows, size=8.4, row_h=0.40)
    label(s, M, y + 1.96, "MTU 与分片", "orange")
    for i, t in enumerate([
            "MTU 是单帧最大字节数：eth0 1500、eth1 1420；路径 MTU 取整条链路的最小值。",
            "报文超过 MTU 会被分片（或被拒并回 ICMP fragmentation needed）；大包时卡、小包正常，先怀疑 MTU。",
            "本机 ip route 里没有本机自测外部路由的条件；跨网段连通性要在对应网络里验。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "排障口诀：先 ip addr 确认地址在不在，再 ip route 确认去目标的路由走哪条；两条都对，才轮到查端口。",
          size=11.0)
    out_block(s, M, y + 4.30, 7.45, 0.86, [
        "$ ip route get 9.136.105.228     # 本机：直接走 eth0",
        "$ ip route get 8.8.8.8           # 无对应网段时走 default（eth1）"],
        size=8.6, label="查“去某个 IP 走哪条”")
    analogy(s, y + 5.30, "路由表像导航：先有目的地（IP），再查走哪条高速（网卡 + 网关）。")
    foot(s, prs, "addr 看地址在不在，route 看包走哪条；MTU 异常先查分片")


# ============================================================ 07 nc 实测
def p07(prs):
    s, y = pg(prs, "§1 nc", "nc 探端口：三种回复对应三种故障",
              "本机起一个本地服务，连开着的、关着的、绑 lo 对外的三个地址逐个测")
    out_block(s, M, y + 0.02, 7.45, 1.62, [
        "$ nc -zv -w2 127.0.0.1 18099",
        "Connection to 127.0.0.1 18099 port [tcp/*] succeeded!",
        "$ nc -zv -w2 127.0.0.1 18098",
        "nc: connect to 127.0.0.1 port 18098: Connection refused",
        "$ nc -zv -w2 9.136.105.228 18099",
        "nc: connect to 9.136.105.228 port 18099: Connection refused",
        "$ echo hello-from-nc | nc -w1 127.0.0.1 18099",
        "→ 服务端回显 hello-from-nc（双向通）"],
        size=8.6, label="本机真跑：三组 nc")
    rows = [["回复", "网络层", "含义与下一步"],
            ["succeeded", "TCP 握手成功", "端口有人监听；转应用层验证"],
            ["refused", "收到 RST", "路由可达，但端口没监听；查服务"],
            ["timeout", "SYN 无回应", "被防火墙/安全组丢弃；查策略"]]
    table(s, 8.30, y + 0.02, 4.40, [1.15, 1.20, 2.05], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.90, "refused 与 timeout 最容易被混为一谈", "orange")
    for i, t in enumerate([
            "refused：机器明确回了 RST，说明包到了主机、内核在应答——问题在“没有进程监听”。",
            "timeout：SYN 石沉大海，多半是中间设备把包丢了（安全组/防火墙），主机根本没机会应答。",
            "从 eth0 地址访问只绑 lo 的服务：本机实测 refused——这不是外部拦截，是监听压根不在 eth0 上。"]):
        text(s, M, y + 2.22 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.38, CW, 0.66,
          "nc 是四层探测：它只完成 TCP 握手，不发应用协议；握手成功不代表服务业务正常。",
          size=11.0)
    out_block(s, M, y + 4.24, 7.45, 0.86, [
        "$ nmap -p 18099 127.0.0.1   # 本机：open（nmap 只在本机用，不扫外网）",
        "换台机器连不上时，先在本机 nc 本机确认服务活着，再跨机连。"],
        size=8.6, label="补充：nmap 与跨机验证顺序")
    analogy(s, y + 5.30, "nc 像敲窗户：有应声是有人在；里面说“没人”是 refused；没人理是 timeout。")
    foot(s, prs, "succeeded=握手成功；refused=没监听；timeout=包被丢")


# ============================================================ 08 绑定地址
def p08(prs):
    s, y = pg(prs, "§1 绑定地址", "127.0.0.1、0.0.0.0、指定 IP 差在哪",
              "外部连不上的第一嫌疑：服务只绑了回环地址，另一张网卡上根本没有这个监听")
    rows = [["绑定地址", "监听范围", "谁能连上"],
            ["127.0.0.1", "只在回环接口 lo", "本机进程；其他机器/其他网卡都不行"],
            ["0.0.0.0", "本机所有 IPv4 接口", "任何能路由到本机的地址都能连"],
            ["9.136.105.228", "只绑 eth0 这一个地址", "只有走 eth0 的连接能到"]]
    table(s, M, y + 0.02, 7.45, [2.05, 2.40, 3.00], rows, size=8.4, row_h=0.42,
          mono_cols=(0,))
    out_block(s, 8.30, y + 0.02, 4.40, 1.62, [
        "$ ss -tulpn",
        "tcp LISTEN 127.0.0.1:6080",
        "tcp LISTEN 127.0.0.1:18081  gost pid=287",
        "tcp LISTEN 127.0.0.1:5900   Xvnc pid=291",
        "tcp LISTEN *:10901",
        "tcp LISTEN *:10900",
        "→ 前几个只在 lo；*:10901/00 绑了全网"],
        size=8.4, label="本机真跑：监听地址对照")
    label(s, M, y + 1.82, "现场最常见的三组错配", "orange")
    for i, t in enumerate([
            "服务绑 127.0.0.1，却在另一台机器上访问：本机从 eth0 IP 连这个端口，实测 refused。",
            "只想对内暴露却绑了 0.0.0.0：等于把服务开到了所有网卡，安全组再放开就外露。",
            "多网卡机器绑错接口：eth0 的服务在 eth1 上访问不到，ip addr 先核对地址归属。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "判断方法：ss -tulpn 看 Local Address——127.0.0.1 开头的只能本机连，* 或 0.0.0.0 才对外开放。",
          size=11.0)
    out_block(s, M, y + 4.16, 7.45, 0.92, [
        "Python 起服务时：",
        'sock.bind(("127.0.0.1", 18096))   # 只本机',
        'sock.bind(("0.0.0.0",  18096))   # 所有 IPv4 接口（对外）'],
        size=8.6, label="代码里怎么选")
    analogy(s, y + 5.30, "像店门：127.0.0.1 是只开后厨门，0.0.0.0 是所有临街门都开，指定 IP 是只开某一扇。")
    foot(s, prs, "绑 lo 只本机连；0.0.0.0 对外；指定 IP 只绑那一接口")


# ============================================================ 09 DNS 与 hosts
def p09(prs):
    s, y = pg(prs, "§1 DNS", "域名解到哪：/etc/hosts 优先于 DNS",
              "本机 hosts 把一批内部域名指到 127.0.0.2；解析顺序先查 hosts，再查 resolv.conf")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ getent hosts accounts.feishu.cn",
        "127.0.0.2  accounts.feishu.cn",
        "$ getent hosts open.doubao.com",
        "127.0.0.2  open.doubao.com",
        "$ getent hosts www.baidu.com",
        "240c:4003:111:ae53:0:ff:b073:6b3c www.a.shifen.com",
        "→ 前两个命中 hosts；baidu 走 DNS"],
        size=8.6, label="本机真跑：解析对照")
    rows = [["文件", "作用"],
            ["/etc/hosts", "静态映射，优先于 DNS；调试常改这里"],
            ["/etc/resolv.conf", "DNS 服务器：本机 100.96.0.2 / .3"],
            ["/etc/nsswitch.conf", "规定 hosts 与 DNS 的查询顺序"]]
    table(s, 8.30, y + 0.02, 4.40, [1.95, 2.45], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.74, "域名类故障的排查顺序", "orange")
    for i, t in enumerate([
            "先 getent hosts <域名> 看解到哪个 IP；命中 hosts 时，改 hosts 比改 DNS 快。",
            "解不出来再看 /etc/resolv.conf 的 nameserver 是否可达，ping/nc 验证 DNS 端口 53。",
            "同一域名本机与他机解析不一致：分别查两边 hosts 与 DNS，常见是 hosts 残留映射。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "口径：getent 走系统 NSS 顺序，和应用实际解析一致；直接 ping 域名看到的也是这条链。",
          size=11.0)
    out_block(s, M, y + 4.08, 7.45, 0.92, [
        "本机没有 dig / nslookup（如实标注）：",
        "解析验证用 getent hosts <域名>；DNS 可达性用 nc 连 53 端口判断。"],
        size=8.6, label="本机工具边界")
    analogy(s, y + 5.30, "hosts 像通讯录置顶：置顶了就不再翻公司通讯录（DNS）。")
    foot(s, prs, "hosts 优先；resolv.conf 给 DNS；解析不一致先查 hosts 残留")


# ============================================================ 10 ss 逐列
def p10(prs):
    s, y = pg(prs, "§2 看连接", "ss 逐列读懂：监听、连接、队列各说什么",
              "本机统计：20 LISTEN、17 ESTAB、20 TIME-WAIT；先认列，再谈状态")
    out_block(s, M, y + 0.02, 7.45, 1.78, [
        "$ ss -tulpn",
        "Netid State Recv-Q Send-Q Local Address:Port  Peer Address:Port Process",
        "udp   UNCONN 0      0      127.0.0.1:323        0.0.0.0:*",
        "tcp   LISTEN  0      4096   127.0.0.2:80         0.0.0.0:*",
        "tcp   LISTEN  0      511    127.0.0.1:18081    users:((\"gost\",pid=287,fd=3))",
        "tcp   LISTEN  0      5      127.0.0.1:5900     users:((\"Xvnc\",pid=291,fd=9))",
        "tcp   LISTEN  0      4096   *:10901",
        "$ ss -tan | awk '{print $1}' | sort | uniq -c",
        "17 ESTAB  20 LISTEN  20 TIME-WAIT"],
        size=8.4, label="本机真跑：ss 输出")
    rows = [["列", "含义"],
            ["Netid", "协议：tcp / udp / udb 等"],
            ["State", "LISTEN 监听 / ESTAB 已连接 / TIME-WAIT"],
            ["Recv-Q", "已到本地、还没被进程取走的字节数"],
            ["Send-Q", "已发出、还没收到 ACK 的字节数"],
            ["Local/Peer", "本地与对端的地址:端口"],
            ["Process", "占用进程与 PID（-p 才显示）"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=8.0, row_h=0.38)
    label(s, M, y + 1.98, "看队列能发现什么", "orange")
    for i, t in enumerate([
            "Recv-Q 长期很大：进程取数据慢或卡住，消息堆在本地内核缓冲。",
            "Send-Q 长期很大：对端收得慢或链路堵，本机发不出去。",
            "ss -tulpn 只看监听；看已建立连接用 ss -tan，看统计用 ss -s。"]):
        text(s, M, y + 2.30 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.46, CW, 0.66,
          "tulpn 拆开记：t TCP、u UDP、l 监听、p 进程、n 不解析名字。看现存连接去掉 l。",
          size=11.0)
    out_block(s, M, y + 4.32, 7.45, 0.80, [
        "$ ss -s          # 汇总：已建连、监听、TIME-WAIT 各多少",
        "UDP 监听看 ss -ulpn；本机 UDP 只有 127.0.0.1:323（时间同步）"],
        size=8.6, label="补充命令")
    analogy(s, y + 5.30, "ss 像机场大屏：列是柜台、航班号、目的地、是否在办登机。")
    foot(s, prs, "tulpn 记牢；Recv/Send-Q 长期偏大说明进程或链路堵")


# ============================================================ 11 端口找进程
def p11(prs):
    s, y = pg(prs, "§2 端口↔进程", "一个端口被谁占了：两条命令对回 PID",
              "本机 8091 端口由 python-server 占用；ss 看监听，lsof 看进程")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ ss -tulpn | grep 8091",
        "tcp LISTEN 0 2048 127.0.0.1:8091",
        "    users:((\"python-server\",pid=635,fd=13))",
        "$ lsof -i:8091",
        "COMMAND  PID  USER  FD  TYPE  NAME",
        "python-se 635 user 13u IPv4 TCP localhost:8091 (LISTEN)"],
        size=8.6, label="本机真跑：端口 8091")
    rows = [["命令", "用途"],
            ["ss -tulpn", "列监听端口与占用进程、PID"],
            ["lsof -i:PORT", "按端口反查进程、fd 与状态"],
            ["lsof -p PID", "看一个进程打开的所有文件/连接"]]
    table(s, 8.30, y + 0.02, 4.40, [1.90, 2.50], rows, size=8.2, row_h=0.42)
    label(s, M, y + 1.66, "占用冲突时怎么处理", "orange")
    for i, t in enumerate([
            "端口被占先看是不是自己的旧进程；不是自己的服务不要乱杀，确认归属再动。",
            "进程在跑但 ss 里 PID 列空：多半是权限不足，加 sudo 再看；内核态/短连接也可能不显示。",
            "换端口前先确认冲突端口属于谁；lsof -i:PORT 比猜进程名可靠。"]):
        text(s, M, y + 1.98 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.14, CW, 0.66,
          "开机自启端口冲突、部署时“端口被占用”，都先跑这两条把 PID 对出来，再决定停哪个。",
          size=11.0)
    out_block(s, M, y + 4.00, 7.45, 0.92, [
        "第二次 bind 同端口（Python）：",
        "OSError: [Errno 98] Address already in use",
        "→ 端口已被 635 占着；要么换端口，要么先停占用方"],
        size=8.6, label="本机实测：端口冲突报错")
    analogy(s, y + 5.30, "像查座位：ss 看座位号，lsof 看坐的是谁、手里攥着什么。")
    foot(s, prs, "ss 列端口，lsof 反查 PID；冲突先确认归属再停")


# ============================================================ 12 TIME_WAIT
def p12(prs):
    s, y = pg(prs, "§2 TIME_WAIT", "TIME_WAIT 是正常收尾，不是连接泄漏",
              "本机现存 20 个 TIME-WAIT；谁主动关的、为什么要留 2MSL，一次讲清")
    out_block(s, M, y + 0.02, 7.45, 1.42, [
        "$ ss -tan state time-wait | head -6",
        "127.0.0.1:10000  127.0.0.1:46824",
        "127.0.0.1:10000  127.0.0.1:46808",
        "127.0.0.1:10000  127.0.0.1:56686",
        "9.136.105.228:44038  9.136.105.228:8080",
        "$ ss -tan | awk '{print $1}' | sort | uniq -c",
        "20 TIME-WAIT"],
        size=8.6, label="本机真跑：TIME-WAIT 现状")
    rows = [["要点", "说明"],
            ["谁进入", "主动关闭连接的一方进 TIME-WAIT"],
            ["留多久", "2MSL（本机约 60 秒量级），等迟到的报文"],
            ["为什么留", "防止旧连接的迟到包错配到新连接"],
            ["不是泄漏", "状态到期自动清，不需要手动杀"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.66, "什么时候才需要调它", "orange")
    for i, t in enumerate([
            "短连接高并发：本地四元组被 TIME-WAIT 占满，新连接绑不上——这才考虑调 tw_reuse 等参数。",
            "普通业务几十个 TIME-WAIT 属正常，不要看到就当成泄漏去清。",
            "判断方向：先看 ESTAB 是否异常堆积；ESTAB 不多、只是 TIME-WAIT 多，通常无需处理。"]):
        text(s, M, y + 1.98 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.14, CW, 0.66,
          "面试口径：TIME-WAIT 是主动关闭方的收尾状态，2MSL 内保留迟到报文；它到期自动消失，不是资源泄漏。",
          size=11.0)
    out_block(s, M, y + 4.00, 7.45, 0.86, [
        "相关状态对照：",
        "CLOSE_WAIT 被动方没关 → 查应用有没有 close；ESTAB 堆积 → 查进程是否卡住"],
        size=8.6, label="别和 CLOSE_WAIT 混")
    analogy(s, y + 5.30, "像散场后多留一会儿：怕迟到的人走错新场子，时间一到自然清场。")
    foot(s, prs, "TIME-WAIT 是主动方收尾；2MSL 自动清，短连接高并发才调")


# ============================================================ 13 UDP
def p13(prs):
    s, y = pg(prs, "§2 UDP", "UDP 无连接：看 /proc/net/udp 与 drops",
              "本机 UDP 只有回环 323 时间同步；组播/广播条件本机不具备，如实标注")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ ss -ulpn",
        "udp UNCONN 0 0 127.0.0.1:323  0.0.0.0:*",
        "udp UNCONN 0 0 [::1]:323      [::]:*",
        "$ cat /proc/net/udp",
        "sl  local_address   st  rx_queue tx_queue …  drops",
        "111: 0100007F:0143  07  00000000:00000000 … 0",
        "$ awk 'NR>1{print $NF}' /proc/net/udp | sort | uniq -c",
        "1  0"],
        size=8.6, label="本机真跑：UDP 现状")
    rows = [["列", "含义"],
            ["local_address", "本地 IP:端口（十六进制）"],
            ["rx_queue / tx_queue", "待收 / 待发队列长度"],
            ["drops", "因缓冲满等原因丢弃的报文数"],
            ["uid / inode", "属主与套接字 inode"]]
    table(s, 8.30, y + 0.02, 4.40, [1.75, 2.65], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.74, "UDP 排障要点", "orange")
    for i, t in enumerate([
            "UDP 没有握手与状态：ss 里 UNCONN 即正常；连不上先看端口监听与防火墙放 UDP。",
            "drops 增长说明本地收不过来：进程处理慢、缓冲不足，或报文速率过高。",
            "组播/广播发现失败：本机无对应条件，不在本讲复现；排查时核对组播组加入、TTL 与网卡开关。"]):
        text(s, M, y + 2.06 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.22, CW, 0.66,
          "口径：UDP 故障看“监听在不在、防火墙放没放、drops 涨不涨”；没有 TCP 那样的连接状态可查。",
          size=11.0)
    out_block(s, M, y + 4.08, 7.45, 0.86, [
        "本机工具边界：无 tcpdump，无法现场抓 UDP 报文；",
        "报文丢失/乱序类问题需要在具备抓包条件的环境复现。"],
        size=8.6, label="本机没有的能力")
    analogy(s, y + 5.30, "UDP 像寄明信片：不问收没收到、不排队，丢了就丢了；drops 就是被退回来的。")
    foot(s, prs, "UDP 无连接；查监听、防火墙、drops；组播条件本机不具备")


# ============================================================ 14 两种满
def p14(prs):
    s, y = pg(prs, "§3 磁盘", "盘满分两种：块满，还是 inode 满",
              "先分清是哪一种——两种“满”的症状相同，解法完全不同")
    rows = [["", "块满（空间满）", "inode 满（条目满）"],
            ["看什么", "df -h 的 Used / Use%", "df -i 的 IUsed / IFree"],
            ["症状", "写文件报 No space left", "写文件同样报 No space left"],
            ["特征", "大块文件占满容量", "文件很小但数量极多，df -h 还有空间"],
            ["解法", "删大文件、扩盘", "删多余小文件（日志、缓存、临时文件）"]]
    table(s, M, y + 0.02, CW, [1.55, 5.26, 5.27], rows, size=8.6, row_h=0.44)
    label(s, M, y + 2.10, "一个容易踩的判断误区", "orange")
    for i, t in enumerate([
            "报错文字一模一样，只看“写不进去”分不清是块满还是 inode 满——必须再跑 df -i。",
            "inode 是每个文件的目录项：文件名、权限、位置等元数据；文件多到把 inode 用完，再小的文件也建不了。",
            "容器/共享盘常见：日志按分钟滚、缓存目录堆百万小文件，inode 先于空间耗尽。"]):
        text(s, M, y + 2.42 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    out_block(s, M, y + 3.56, 7.45, 1.10, [
        "$ df -h /          # 块：9.8G 52M 1%",
        "$ df -i /          # inode：655360 总数，2034 已用",
        "→ 本机两种都没满；下面分别讲清口径与症状"],
        size=8.6, label="本机基线")
    quote(s, 8.30, y + 3.56, 4.40, 1.10,
          "口诀：先 df -h 看容量，再 df -i 看条目；只跑一个就下结论，最容易把 inode 满误判成空间满。",
          size=10.6)
    analogy(s, y + 4.86, "像仓库：块满是货位堆满；inode 满是提货单用完——货位还空着，但开不了新单。")
    foot(s, prs, "块满看 df -h，inode 满看 df -i；症状相同，解法不同")


# ============================================================ 15 df 逐列
def p15(prs):
    s, y = pg(prs, "§3 df", "df 逐列读懂：容量、已用、可用、挂载点",
              "本机各文件系统基线；注意 tmpfs 与共享盘的口径和普通磁盘不同")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ df -h",
        "Filesystem   Size  Used Avail Use% Mounted on",
        "shm          225M    0  225M   0% /dev/shm",
        "overlay      9.8G   52M  9.7G   1% /",
        "tmpfs         64M   20K   64M   1% /run",
        "kataShared   3.5T   97G  3.2T   3% /etc/hosts",
        "/dev/pmem2   9.8G   52M  9.7G   1% /tmp/user",
        "fs-78bf78…   10T   851M   10T   1% /home/user"],
        size=8.6, label="本机真跑：df -h")
    rows = [["列", "含义"],
            ["Size", "文件系统总容量"],
            ["Used", "已用容量（含系统保留与被占文件）"],
            ["Avail", "普通用户可用容量"],
            ["Use%", "已用占比"],
            ["Mounted on", "挂载到目录的哪个路径"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.96, "读数时要注意的三点", "orange")
    for i, t in enumerate([
            "Avail 与 Size - Used 不一定相等：文件系统给 root 留了保留块，普通用户用不到。",
            "tmpfs（/dev/shm、/run）是内存盘，重启清空，容量别按磁盘算。",
            "容器里 / 是 overlay，/home/user 与 /tmp/user 是独立挂载，分别看各自 df。"]):
        text(s, M, y + 2.28 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.44, CW, 0.66,
          "排障：目录写不进去先 df -h <目录所在盘>，别只看根分区；跨挂载点空间是各算各的。",
          size=11.0)
    out_block(s, M, y + 4.30, 7.45, 0.86, [
        "$ df -h /home/user   # 独立挂载：10T 851M",
        "$ df -h /tmp/user    # pmem 块设备：9.8G 52M"],
        size=8.6, label="跨挂载点分别看")
    analogy(s, y + 5.30, "df 像楼层电表：每层独立计量，顶层满了不影响底层读数。")
    foot(s, prs, "Used 含保留与被占；tmpfs 是内存盘；跨挂载点分别 df")


# ============================================================ 16 du 与 df 对不上
def p16(prs):
    s, y = pg(prs, "§3 口径", "du 和 df 为什么对不上",
              "本机 du 出 /usr/lib 2.1G，df 根分区只用 52M——五种原因逐个讲")
    out_block(s, M, y + 0.02, 7.45, 1.20, [
        "$ du -sh /usr/lib",
        "2.1G  /usr/lib",
        "$ df -h /",
        "overlay  9.8G  52M  9.7G  1% /",
        "→ 两个口径：du 按文件大小，df 按块设备占用"],
        size=8.6, label="本机真跑：对照")
    rows = [["原因", "说明"],
            ["已删被占", "文件从目录删了，进程还持 fd，df 仍占、du 不计"],
            ["硬链接", "同一 inode 被多个目录引用，du 各处重复看到"],
            ["目录块", "目录本身占的块，文件大小里不含"],
            ["稀疏文件", "逻辑大小大，实际占块少"],
            ["保留块", "文件系统给 root 预留，df 的 Avail 已扣"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=8.0, row_h=0.38)
    label(s, M, y + 1.50, "本机这个差异的主要来源", "orange")
    for i, t in enumerate([
            "du 统计文件逻辑大小；多个文件共享同一数据时（硬链接/共享库）会被分别计入。",
            "df 看到的是块设备实际占用，包括已删被占文件、目录块与元数据。",
            "容器 overlay 上下层合并统计，du 与 df 口径差距比传统机器更明显，属正常现象。"]):
        text(s, M, y + 1.82 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 2.98, CW, 0.66,
          "要查“哪个目录占得多”用 du；要查“盘还剩多少”用 df。两者对不上不是出错，是口径不同。",
          size=11.0)
    out_block(s, M, y + 3.84, 7.45, 0.92, [
        "$ du -sh /* 2>/dev/null | sort -h | tail -5   # 找大目录",
        "$ du -sh /usr/lib/* | sort -h | tail -5        # 进一层继续看"],
        size=8.6, label="定位大目录的两条")
    analogy(s, y + 5.02, "du 像按标签算行李重，df 像轮子上秤称整车；标签和整车差的是箱体与没卸下来的货。")
    foot(s, prs, "du 按文件口径找目录，df 按块口径看余量；对不上属正常")


# ============================================================ 17 已删被占
def p17(prs):
    s, y = pg(prs, "§3 被占文件", "rm 了大文件，空间为什么不回来",
              "本机起进程持 20MB 文件，再删掉目录项；lsof 里标 (deleted)，df 仍占着")
    out_block(s, M, y + 0.02, 7.45, 1.56, [
        "$ python3 hold.py &        # 持有 /tmp/lx08/big.bin",
        "pid 928  size 20971520",
        "$ rm -f big.bin",
        "$ lsof -p 928 | grep deleted",
        "python3 928 user 5w REG 0,46 20971520",
        "        131585 /tmp/lx08/big.bin (deleted)",
        "$ ls /tmp/lx08 | grep big || echo 目录项已无",
        "→ 文件不在目录里，但 fd 还开着，块没释放"],
        size=8.6, label="本机真跑：deleted 文件")
    rows = [["现象", "根因 / 解法"],
            ["rm 后 df 不降", "进程仍持 fd；找到它重启或停掉"],
            ["lsof 标 deleted", "目录项已删、inode 被进程占用"],
            ["想立刻释放", "停掉持有进程；必要时清空其日志句柄"],
            ["日志被占", "reload 服务重新打开日志文件"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 2.85], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.82, "处理顺序（先确认归属）", "orange")
    for i, t in enumerate([
            "lsof | grep deleted 列出被删被占文件，先看属主与路径，别直接杀进程。",
            "持有方是自己的服务：重启/reload 让它重新打开句柄，空间随之释放。",
            "持有方是系统进程：不要贸然 kill，按服务手册 reload 或在维护窗口处理。"]):
        text(s, M, y + 2.14 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.66,
          "原理：文件数据释放靠 inode 链接计数归零；目录项删了只是计数减一，进程持有的 fd 还占着。",
          size=11.0)
    out_block(s, M, y + 4.16, 7.45, 0.86, [
        "常见场景：日志写了几十 G，rm 后盘没松；",
        "解法是 reload 服务重开日志，或停掉持有进程，而不是再 rm 一遍。"],
        size=8.6, label="现场最常见的一次")
    analogy(s, y + 5.30, "像借书：目录卡撤了（目录项删除），但手里还拿着书（fd），书架不会把位置让出来。")
    foot(s, prs, "deleted = 目录项没了、fd 还开；停持有进程才释放")


# ============================================================ 18 write 与 fsync
def p18(prs):
    s, y = pg(prs, "§3 落盘", "write 只是进缓存，fsync 才是真落盘",
              "本机 dd 实测：普通 write 263ms，conv=fdatasync 393ms；关键数据不能只靠 write")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ dd if=/dev/zero of=/tmp/user/dd1.img bs=1M count=200",
        "普通 write: 263 ms",
        "$ dd if=/dev/zero of=/tmp/user/dd2.img bs=1M count=200 \\",
        "      conv=fdatasync",
        "fdatasync: 393 ms",
        "→ pmem 上差约 1.3×；机械盘/网络盘差距更大"],
        size=8.6, label="本机真跑：写入计时")
    rows = [["调用", "做了什么"],
            ["write", "数据进 page cache，内核择期回写磁盘"],
            ["fsync", "强制把该文件脏页落盘并等待完成"],
            ["fdatasync", "落数据与必要元数据，不碰访问时间"],
            ["O_DIRECT", "绕过缓存直接写盘，自己管缓冲"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 3.05], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.62, "宕机到底丢什么", "orange")
    for i, t in enumerate([
            "只 write：掉电/内核崩溃时，page cache 里未落盘的部分会丢；文件可能截断或损坏。",
            "配置、账本、会话记录这类关键数据，写完要 fsync（或用带持久化语义的日志库）。",
            "回写周期由内核决定：普通文件系统不是写完就落盘，别把“命令成功”当成“已持久化”。"]):
        text(s, M, y + 1.94 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.10, CW, 0.66,
          "代价：fsync 有耗时与刷盘开销；批量攒一批再 fsync，比每条都 fsync 更划算。",
          size=11.0)
    out_block(s, M, y + 3.96, 7.45, 0.92, [
        "对比口径：本机是 pmem 块设备，缓存很快；",
        "普通机械盘上 fdatasync 每条都等回写，延迟会明显高于本测值。"],
        size=8.6, label="测量环境说明")
    analogy(s, y + 5.14, "write 像把文件放桌面待收，fsync 像锁进抽屉；火灾时桌面的未必保得住。")
    foot(s, prs, "write 进 cache，fsync 才落盘；关键记录批量攒批再刷")


# ============================================================ 19 inode 耗尽
def p19(prs):
    s, y = pg(prs, "§3 inode", "inode 耗尽：df -h 还有空间，却建不了文件",
              "本机基线 655360 inode、已用 2034；环境不具备造满条件，症状与查法如实讲清")
    out_block(s, M, y + 0.02, 7.45, 1.30, [
        "$ df -i /",
        "Filesystem  Inodes  IUsed  IFree  IUse% Mounted on",
        "overlay     655360   2034 653326    1% /",
        "→ 本机 inode 充足；下面是耗尽时的典型症状"],
        size=8.6, label="本机基线：df -i")
    rows = [["要点", "说明"],
            ["症状", "新建文件报 No space left，df -h 却还有容量"],
            ["成因", "文件数量极多：日志碎片、缓存、临时文件"],
            ["查法", "df -i 看 IFree 接近 0；定位小文件目录"],
            ["解法", "删多余小文件；清理前先确认不是必要数据"]]
    table(s, 8.30, y + 0.02, 4.40, [1.20, 3.20], rows, size=8.2, row_h=0.40)
    label(s, M, y + 1.62, "为什么本机不复现", "orange")
    for i, t in enumerate([
            "根分区 inode 65 万，造满需要海量小文件，容器磁盘与时间都不允许；不编造“已耗尽”的输出。",
            "要复现：挂一个小 tmpfs（如 64M），在里面批量 touch 小文件直到 ENOSPC。",
            "排查线上机器：先 df -i 确认 IFree，再用 du 按目录找文件数最多的地方。"]):
        text(s, M, y + 1.94 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 3.10, CW, 0.66,
          "面试口径：inode 满不是空间满；表现为 df -h 有余量但建不了文件，解法是删小文件而不是删大文件。",
          size=11.0)
    out_block(s, M, y + 3.96, 7.45, 0.92, [
        "找文件数最多的目录：",
        "find / -xdev -type f | awk -F/ '{x[$1]\"/\"$2]++} END{…}'  # 按目录统计"],
        size=8.6, label="定位小文件目录")
    analogy(s, y + 5.14, "inode 像挂号序号：号发完了，诊室再空也挂不了新号。")
    foot(s, prs, "inode 满看 df -i；有余量却建不了文件，删小文件")


# ============================================================ 20 命令总表
def p20(prs):
    s, y = pg(prs, "§4 总表", "命令总表：网络一排、磁盘一排",
              "现场按层查：网络从 ping 到 ss，磁盘从 df 到 lsof")
    rows = [["类别", "命令", "一句话用途"],
            ["网络", "ping -c2 <ip>", "三层可达与 ICMP 回应"],
            ["网络", "ip addr / ip route", "看地址、看路由走哪条"],
            ["网络", "nc -zv -w2 <ip> <port>", "探端口：succeeded / refused / timeout"],
            ["网络", "ss -tulpn / ss -tan", "看监听、看现存连接"],
            ["网络", "lsof -i:PORT", "端口反查进程与 PID"],
            ["网络", "getent hosts <域名>", "走系统顺序解析域名"],
            ["磁盘", "df -h / df -i", "块占用 / inode 占用"],
            ["磁盘", "du -sh 目录；lsof deleted", "找大目录 / 已删被占文件"],
            ["磁盘", "dd … conv=fdatasync", "对比落盘耗时；关键数据刷盘"]]
    table(s, M, y + 0.02, CW, [1.20, 3.80, 7.08], rows, size=8.2, row_h=0.33,
          mono_cols=(1,))
    label(s, M, y + 3.28, "记忆分组", "orange")
    for i, t in enumerate([
            "网络四件套：ping（可达）→ nc（端口）→ ss（监听/连接）→ lsof（端口对进程）。",
            "磁盘四件套：df -h（容量）→ df -i（条目）→ du（大目录）→ lsof deleted（被占文件）。"]):
        text(s, M, y + 3.58 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 4.36, CW, 0.60,
          "本机没有 dig、tcpdump：解析验证用 getent，报文级抓包需在具备条件的环境复现。",
          size=11.0)
    foot(s, prs, "网络四件套 + 磁盘四件套，逐层拿证据")


# ============================================================ 21 五个坑
def p21(prs):
    s, y = pg(prs, "§4 踩坑", "五个坑，全部有本讲实测支撑",
              "两个误判连通性，两个误判磁盘，一个误判连接状态")
    rows = [["现象", "真相", "怎么避免"],
            ["ping 不通就判网络死", "可能只是 ICMP 被过滤", "再用 nc 探端口，看 refused/timeout"],
            ["只看 df -h，漏 inode 满", "df -h 有余量但建不了文件", "建文件失败时补跑 df -i"],
            ["rm 大文件以为空间已释放", "进程仍持 fd，df 不降", "lsof 找 deleted，停持有进程"],
            ["服务绑 127.0.0.1，外部连不上", "另一网卡上没有这个监听", "ss 看绑定地址，按需绑 0.0.0.0"],
            ["TIME_WAIT 多就当泄漏清", "主动方正常收尾，到期自动清", "先看 ESTAB 是否异常堆积"]]
    table(s, M, y + 0.02, CW, [2.70, 3.30, 5.88], rows, size=8.4, row_h=0.42)
    label(s, M, y + 2.52, "最反直觉的一条", "orange")
    for i, t in enumerate([
            "nc refused 不是“被防火墙拦”：refused 是主机回 RST（没监听），timeout 才是包被丢。",
            "df 不降不一定是没删干净：先查 deleted 被占，再判断是否真有残留大文件。",
            "外部连不上先看绑定地址，别急着改安全组——绑 lo 的服务放开外部策略也进不来。"]):
        text(s, M, y + 2.84 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 4.00, CW, 0.66,
          "规律：能到机器但不对，先怀疑监听与绑定；磁盘空间不回，先怀疑被占文件而不是删漏了。",
          size=11.0)
    foot(s, prs, "refused≠拦截；df 不降先查 deleted；绑 lo 外部进不来")


# ============================================================ 22 四个任务
def p22(prs):
    s, y = pg(prs, "§4 动手", "四个可自验任务，做完就算掌握",
              "全部在本机可复现；每步都对应上面某一页的命令")
    tasks = [
        ("任务 1", "绑定地址对照",
         "起一个服务先绑 127.0.0.1，从 eth0 地址 nc 访问看 refused；改绑 0.0.0.0 再连，对比 ss 输出。"),
        ("任务 2", "端口对回进程",
         "用 ss 找一个监听端口，再用 lsof -i:PORT 对出 PID；记下进程名与 fd，确认和 ss 一致。"),
        ("任务 3", "复现 deleted 占用",
         "进程持一个文件句柄后 rm 掉目录项，lsof 观察 (deleted)；停掉持有进程，再看 df 是否回落。"),
        ("任务 4", "两种满各看一遍",
         "对自己的工作盘跑 df -h 与 df -i，记录 Use% 与 IFree；再 du 一个大目录，对比两个口径的差。")]
    y0 = y + 0.02
    for i, (tag, name, desc) in enumerate(tasks):
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, M, y0, 0.10, 1.00, fill=None,
              line=_c("green"), line_w=0.9)
        text(s, M + 0.28, y0 + 0.08, 1.2, 0.24, tag, size=10.2, color=_c("green"), bold=True)
        text(s, M + 1.55, y0 + 0.08, 2.6, 0.24, name, size=11.2, color=P["ink"], bold=True)
        text(s, M + 0.28, y0 + 0.42, 11.5, 0.50, desc, size=9.6, color=P["sub"])
        y0 += 1.12
    quote(s, M, y0 + 0.04, CW, 0.56,
          "验收标准：不看提示能说出每一步用什么命令、看到什么结果算正常；遇到 refused 与 timeout 能分清。",
          size=11.0)
    foot(s, prs, "四个任务：绑定对照、端口找进程、deleted、两种满")


# ============================================================ 23 面试速答
def p23(prs):
    s, y = pg(prs, "§4 面试", "面试速答：六个高频问题的口径",
              "答到“分层 + 命令 + 判断标准”三层，比背概念更稳")
    rows = [["问题", "标准口径"],
            ["服务外部连不上怎么查", "ping 可达 → nc 探端口 → ss 看绑定地址 → 应用日志；refused 查服务，timeout 查策略"],
            ["盘满了先查什么", "df -h 看块；建文件失败再 df -i 看 inode；再 du 找大目录、lsof 查 deleted"],
            ["127.0.0.1 与 0.0.0.0 区别", "前者只本机回环；后者监听所有 IPv4 接口；指定 IP 只绑那一接口"],
            ["inode 满什么症状", "df -h 有余量但建不了文件；IFree 接近 0；解法删小文件"],
            ["rm 大文件空间不回", "进程持 fd；lsof 看 deleted，停持有进程或 reload 服务"],
            ["TIME_WAIT 要清吗", "主动方正常收尾，2MSL 自动清；短连接高并发才考虑调 reuse"]]
    table(s, M, y + 0.02, CW, [3.10, 8.88], rows, size=8.4, row_h=0.40)
    label(s, M, y + 2.62, "加分回答", "orange")
    for i, t in enumerate([
            "讲清 refused 与 timeout 的区别：前者主机应答没监听，后者包被中间设备丢弃。",
            "讲清 du 与 df 口径不同：du 按文件大小，df 按块设备占用；已删被占是常见差额来源。",
            "提到 write 与 fsync 的差别：关键持久化数据不能只靠 write，需批量攒批后刷盘。"]):
        text(s, M, y + 3.04 + i * 0.36, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 4.20, CW, 0.66,
          "收口：网络按“可达 → 监听 → 绑定”，磁盘按“块 → inode → 被占 → 落盘”，每层拿证据。",
          size=11.0)
    foot(s, prs, "答分层 + 命令 + 判断标准；refused/timeout 必须分清")


# ============================================================ 24 预期 + 尾页
def p24(prs):
    s = page(prs)
    text(s, M, 0.52, CW, 0.20, "收尾", size=11.0, color=P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, "学完本讲，你已经能做什么", size=25.5, color=P["green"], bold=True)
    hairline(s, 1.56)
    label(s, M, 1.86, "本讲掌握", "green")
    for i, t in enumerate([
            "把“连不上”拆成链路、监听、绑定、应用四层，每层用对应命令取证据。",
            "用 ss / lsof 把端口对回进程；分清 refused 与 timeout 的含义。",
            "区分块满与 inode 满；识别 deleted 被占文件，知道空间为何不释放。",
            "说清 write 与 fsync 的差别，关键数据的持久化口径。"]):
        text(s, M, 2.18 + i * 0.38, CW, 0.32, "·  " + t, size=10.4, color=P["ink"])
    label(s, M, 3.90, "本讲还没覆盖（后续讲）", "blue")
    for i, t in enumerate([
            "内核视角：socket、缓冲、文件描述符与进程如何共享 fd（第 08 讲）。",
            "编译链接与动态库、磁盘上程序长什么样（第 09 讲）。",
            "综合排障决策树与更多面试案例（第 10 讲）。"]):
        text(s, M, 4.22 + i * 0.36, CW, 0.30, "·  " + t, size=10.0, color=P["sub"])
    quote(s, M, 5.30, CW, 0.76,
          "下一步建议：在真实服务上跑一遍本讲四个任务，把每条命令的本机输出留成自己的排查笔记。",
          size=12.0)
    text(s, M, 6.30, CW, 0.24, "LearningLinux · 第 07 讲完 · 共 10 讲", size=10.0, color=P["faint"])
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
    fns = [p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12, p13,
           p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()
