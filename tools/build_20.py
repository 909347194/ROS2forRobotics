"""生成 20-执行器回调组与实时性.pptx（E20，26 页，暖白纸感版式）。

主线：算法算对了，控制回路还是抖 —— 问题在多线程模型，不在算法。
  1. 执行器 = 一个 while 循环，一次只做一件事
  2. 回调组决定「谁和谁不能并行」，加线程不加组是白给
  3. 控制回路的四条约束：不分配、不加锁、不打印、不阻塞

实测说明：本讲的抖动数字来自 tools/e20_lab 的两个等价实验
（executor_lab.cpp / jitter_lab.cpp），在 2 核 Linux 上 g++ -O2 实测，
复现命令写在最后一页。它们复现的是同一套并发语义，不是 rclcpp 本体日志，
因此页面对数字的口径逐条标注。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
import decklib_paper as dp
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "20-执行器回调组与实时性.pptx")
prs = new_deck()
LEC = "E20"

# ------------------------------------------------------------------ 工具
def box_arrow(s, x, y, w=0.36, h=0.16, color=None):
    from decklib import _rgb as rg
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = rg(color or P["line"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def down_arrow(s, x, y, w=0.16, h=0.30, color=None):
    from decklib import _rgb as rg
    shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = rg(color or P["line"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def frame(s, x, y, w, h, color=None, width=1.0):
    from decklib import _rgb as rg
    from pptx.util import Pt as _Pt
    shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.background()
    shp.line.color.rgb = rg(color or P["line"])
    shp.line.width = _Pt(width)
    shp.shadow.inherit = False
    return shp


def block(s, x, y, w, h, fill=None, line=None):
    from decklib import _rgb as rg
    rect(s, x, y, w, h, fill=fill or P["wash"], line=line)


def gantt(s, x, y, w, rows, t_max=1.0, unit="s", row_h=0.52, colors=None):
    """极简甘特条：rows = [(name, [(t0, t1, label)], ...)]"""
    from decklib import _rgb as rg
    scale = w / t_max
    top = y
    for i, row in enumerate(rows):
        name, bars = row[0], row[1]
        row_c = row[2] if len(row) > 2 else (colors or [P["green"]])[0]
        yy = top + i * row_h
        text(s, x - 2.30, yy + 0.02, 2.20, 0.24, name, size=11.0,
             color=P["ink"], bold=True, align=PP_ALIGN.RIGHT)
        rect(s, x, yy + 0.10, w, 0.20, fill="F2EEE6")
        for (t0, t1, lab) in bars:
            c = row_c
            rect(s, x + t0 * scale, yy + 0.10, max(0.02, (t1 - t0) * scale), 0.20, fill=c)
            if lab:
                text(s, x + t0 * scale + 0.05, yy + 0.34, 2.0, 0.18, lab,
                     size=9.0, color=P["faint"])
    return top + len(rows) * row_h


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, "MODULE E · ROS2 实战 · 第 3 讲 / 共 4 讲 · E20",
     size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 8.6, 1.0, "执行器、回调组与实时性", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 8.4, 0.68,
     "算法算对了，控制回路还是抖 —— 问题在多线程模型，不在算法。",
     size=15.0, color=P["sub"])
items = [
    ("执行器在等什么", "一个 while 循环：等活、取活、干活、再等"),
    ("回调组决定谁和谁不能并行", "加线程不加组，等于没加"),
    ("四条约束分软硬两级", "吃掉周期的是阻塞与加锁，抬尾部的是分配与打印"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 4.6, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.4, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

# 右侧三个数字
kx = 7.35
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("100 Hz", "名义", "控制定时器的标称频率"),
        ("28 Hz", "实测", "单线程下真正执行到的频率，丢了 216 个周期"),
        ("0 个", "", "拆组后：丢周期归零，P99 延时 1.2 ms")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.9, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i in (1, 2) else P["green"]}),
          ("  " + unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.66, 4.9, 0.24, lab, size=11.0, color=P["sub"])
text(s, kx + 0.45, 6.55, 5.0, 0.40,
     "数字来自本讲两个等价实验（tools/e20_lab），2 核 Linux 实测；模型语义见末页。",
     size=9.5, color=P["faint"])

# ------------------------------------------------------------------ 02 本讲位置
s = page(prs)
y0 = title(s, "00 · 位置", "这一讲补的是「让它别抖」，不是「让它能跑」",
           "E18 写出节点，E19 写出长任务，E20 决定这些回调能不能按时执行。")
steps = [("E18", "rclcpp 基础", "类 + create_xxx，跑起来", True),
         ("E19", "服务动作生命周期", "长任务、可取消、四状态", True),
         ("E20", "执行器与回调组", "多线程模型与实时性", None),
         ("E21", "tf2 插件与集成", "坐标、插件、组件化", False)]
x = M
for i, (code_, name, desc, done) in enumerate(steps):
    w = 2.86
    cur = done is None
    if cur:
        rect(s, x, y0 + 0.02, w, 1.66, fill=P["wash"])
        rect(s, x, y0 + 0.02, 0.05, 1.66, fill=P["orange"])
    text(s, x + 0.16, y0 + 0.14, w - 0.2, 0.24, code_, size=11.5,
         color=P["orange"] if cur else P["faint"], bold=True)
    text(s, x + 0.16, y0 + 0.42, w - 0.2, 0.30, name, size=14.0,
         color=P["ink"] if done is not False else P["faint"], bold=True)
    text(s, x + 0.16, y0 + 0.78, w - 0.28, 0.46, desc, size=11.0, color=P["sub"])
    mark = "已完成" if done is True else ("本讲" if cur else "下一讲")
    text(s, x + 0.16, y0 + 1.42, w - 0.28, 0.20, mark, size=9.5,
         color=P["teal"] if done is True else (P["orange"] if cur else P["faint"]))
    x += w - 0.02

hairline(s, y0 + 1.86)
body(s, M, y0 + 2.16, 5.9, [
    [("这一讲之前，你已经能让一个节点按 10 Hz 发消息、能起一个 Action 服务端、能被 ",
      {}), ("ros2 lifecycle", {"color": P["green"], "bold": True}),
     (" 切状态。", {})],
    [("但从没问过一件事：这些回调到底在哪个线程、按什么顺序执行。", {})],
    [("不问这件事的后果很具体 —— 你写的 100 Hz 控制回路，"
      "实测只剩 28 Hz：3 秒里丢了 216 个周期，而 CPU 占用不到三成。",
      {"color": P["orange"], "bold": True})],
], size=13.5)

text(s, 6.95, y0 + 2.16, 5.7, 0.24, "这一讲结束时你应该能回答", size=11.5,
     color=P["orange"], bold=True)
qs = ["我的节点里，哪几个回调可能同时跑？",
      "哪一个回调会把别人卡住，卡多久？",
      "控制回调里，我有没有在分配内存或等锁？"]
yy = y0 + 2.52
for i, q in enumerate(qs, 1):
    text(s, 6.95, yy, 0.4, 0.24, f"{i}.", size=12.0, color=P["faint"], bold=True)
    text(s, 7.22, yy - 0.02, 5.4, 0.26, q, size=12.5, color=P["ink"])
    yy += 0.42

closing(s, "E18 写出来、E19 做长任务、E20 让它别抖、E21 接进生态 —— 模块 E 的四步。", prs)

# ------------------------------------------------------------------ 03 开场问题
s = page(prs)
y0 = title(s, "01 · 现场", "三个现象同时出现，就不是算法慢了",
           "频率统计、机器人行为、CPU 占用，三处看起来互不相干。")
syms = [("cmd_vel 只有 28 Hz",
         "定时器名义 100 Hz，3 秒里 300 次触发，实际只执行了 84 次。", P["green"]),
        ("机器人一冲一停",
         "每 250 ms 里有 200 ms 完全收不到指令，底盘只能按最后一条滑。", P["orange"]),
        ("CPU 只占三成",
         "算力大量富余，线程在等，不在算 —— 等的是同一个东西。", P["blue"])]
for i, (t, d, c) in enumerate(syms):
    x = M + i * 4.05
    rect(s, x, y0 + 0.22, 0.035, 1.10, fill=c)
    text(s, x + 0.20, y0 + 0.20, 3.66, 0.30, t, size=14.0, color=P["ink"], bold=True)
    text(s, x + 0.20, y0 + 0.58, 3.62, 0.74, d, size=11.5, color=P["sub"])

text(s, M, y0 + 1.66, CW, 0.24, "三者放在一起，只指向一个原因", size=11.5,
     color=P["orange"], bold=True)
quote(s, M, y0 + 1.98, CW, 0.92,
      [("唯一的那个线程，被一个 200 ms 的回调占住了。这 200 ms 里到期的 20 次控制触发，"
        "不是排队等着，是直接丢掉了 —— 定时器不补跑。", {})], size=13.0)

text(s, M, y0 + 3.10, CW, 0.24, "丢掉的形状是这样的：", size=10.5, color=P["faint"])
rect(s, M, y0 + 3.38, 3.30, 0.30, fill=P["wash"])
for i in range(10):
    rect(s, M + 0.07 + i * 0.32, y0 + 3.38, 0.09, 0.30, fill=P["teal"])
text(s, M + 3.44, y0 + 3.38, 3.2, 0.30, "空闲窗口：每 10 ms 一次", size=10.5,
     color=P["teal"], anchor=MSO_ANCHOR.MIDDLE)

rect(s, M, y0 + 3.84, 6.40, 0.30, fill=P["orange"])
text(s, M + 0.14, y0 + 3.84, 6.1, 0.30, "慢回调占住线程 200 ms：20 次触发全部丢弃",
     size=10.5, color="FAF8F4", bold=True, anchor=MSO_ANCHOR.MIDDLE)
for i in range(3):
    rect(s, M + 6.52 + i * 0.34, y0 + 3.84, 0.10, 0.30, fill=P["teal"])
text(s, M + 7.60, y0 + 3.84, 2.6, 0.30, "…再空 50 ms", size=10.5,
     color=P["teal"], anchor=MSO_ANCHOR.MIDDLE)
text(s, M, y0 + 4.28, CW, 0.24,
     "绿色＝该触发的位置，橙色＝线程被占住、这些触发被丢掉的那一段。",
     size=10.0, color=P["faint"])

text(s, M, y0 + 4.62, CW, 0.26,
     "所以这一讲不问算法，只问三件事：回调在哪个线程、按什么顺序、会等谁。",
     size=13.0, color=P["green"], bold=True)

closing(s, "先把症状对齐：频率掉了、指令断了、CPU 却闲着 —— 三者同时出现就是排队。", prs)

# ------------------------------------------------------------------ 04 分区一
s = section(prs, "01", "执行器在等什么", [
    ("一个 while 循环", "等待、取出、执行、再等 —— 所有回调都从这条跑道过"),
    ("线程数决定跑道条数", "单线程一条跑道，多线程多条，但跑道不等于并行"),
    ("回调组划分互斥域", "同一组里的回调，任何时刻只有一个在跑"),
], lecture="PART 01 · E20")

# ------------------------------------------------------------------ 05 事件循环
s = page(prs)
y0 = title(s, "02 · 机制", "执行器就是一个 while 循环，一次只做一件事",
           "spin 不是「并发执行所有回调」，它是「按就绪顺序挨个执行」。")
body(s, M, y0 + 0.10, 5.55, [
    [("节点启动后，所有定时器、订阅、服务都登记到执行器里。执行器反复做四件事：", {})],
    [("① 等 —— ", {"bold": True, "color": P["green"]}),
     ("阻塞在 wait 上，直到某个定时器到期或有消息到达；", {})],
    [("② 取 —— ", {"bold": True, "color": P["green"]}),
     ("把就绪的实体排进队列，形成「可执行列表」；", {})],
    [("③ 干 —— ", {"bold": True, "color": P["green"]}),
     ("按顺序调用回调，一个跑完才轮到下一个；", {})],
    [("④ 回 —— ", {"bold": True, "color": P["green"]}),
     ("回到 ① 继续等。", {})],
], size=13.0, gap=9)

quote(s, M, y0 + 2.52, 5.55, 1.02,
      [("关键在于 ③：单线程执行器里，③ 是串行的。任何一个回调跑 200 ms，"
        "这 200 ms 里别人什么都干不了。", {})], size=12.5)

text(s, 6.42, y0 + 0.08, 6.2, 0.24, "rclcpp 执行器的骨架（简化后等价）", size=11.0,
     color=P["faint"], bold=True)
code(s, 6.42, y0 + 0.36, 6.28, '''while (rclcpp::ok() && running_) {
  auto ready = wait_for_work();   // ① 等：谁到期了 / 谁有消息
  for (auto e : ready) {          // ② 取：形成可执行列表
    switch (e.type) {
      case TIMER: e.timer->execute(); break;   // ③ 干
      case SUBSCRIPTION: e.sub->execute(); break;
      default: break;
    }
  }                                // ④ 回：继续等
}''', size=10.0, highlight={3, 5})

body(s, 6.42, y0 + 2.52, 6.28, [
    [("换成 MultiThreadedExecutor 后，第 ③ 步从「一个 for 循环」变成「一个线程池 + 任务队列」。", {})],
    [("但线程池只在「任务属于不同回调组」时才真正并行 —— 这是下一节的全部内容。",
      {"color": P["orange"], "bold": True})],
], size=11.0, gap=10)

closing(s, "执行器每一轮只处理一个回调 —— 这一讲的实时性问题全部从这里长出来。", prs)

# ------------------------------------------------------------------ 06 单线程
s = page(prs)
y0 = title(s, "03 · 单线程", "一个 200 ms 的回调，能停掉整个节点",
           "单线程执行器：所有回调排在同一条队伍里，没有例外。")
ticks = [(i * 0.01, i * 0.01 + 0.004, "") for i in range(55)]
# 单线程下真正执行到的触发：200 ms 阻塞窗口里只有刚出来那一下，其余全丢
actual = [(0.30, 0.304, "")] + \
         [(i * 0.01, i * 0.01 + 0.004, "") for i in range(0, 30)] + \
         [(i * 0.01, i * 0.01 + 0.004, "") for i in range(50, 55)]
gantt(s, 3.05, y0 + 0.30, 8.3, [
    ("控制定时器 · 应该", ticks, P["teal"]),
    ("慢回调 200 ms", [(0.30, 0.50, "占住唯一的线程，20 次触发被丢")], P["orange"]),
    ("控制定时器 · 实际", actual, P["green"]),
], t_max=0.55, row_h=0.62)

for i, (big, unit, lab) in enumerate([
        ("28.0 Hz", "实测", "名义 100 Hz，3 秒该跑 300 次，只跑了 84 次"),
        ("72%", "丢周期", "216 个周期不存在了 —— 不是晚到，是没有了"),
        ("191 ms", "最大延误", "侥幸挤进空闲窗口那次，晚了近两个周期")]):
    x = M + i * 4.05
    kpi(s, x, y0 + 2.42, 3.7, big, unit, lab,
        color=P["orange"] if i else P["green"], big_size=30)

quote(s, M, y0 + 3.48, CW, 0.70,
      [("两种失败同时发生：**周期被丢掉**（72% 不存在了），**留下来的那些还晚到**（最多 191 ms）。"
        "示波器上看到的是一条更稀、更乱的曲线，而不是一条等间距的线。", {})], size=12.0)

closing(s, "定时器不补跑，所以「慢」的代价是「少」：72% 的控制周期直接不存在。", prs)

# ------------------------------------------------------------------ 07 多线程不一定
s = page(prs)
y0 = title(s, "04 · 多线程", "加了一个线程，延迟反而更难看",
           "两个回调在同一个 MutuallyExclusive 组里：线程抢到了，锁抢不到。")
# 左：两个线程的示意
ly = y0 + 0.16
text(s, M, ly, 5.9, 0.24, "线程池里的两个线程，此刻在做什么", size=11.0,
     color=P["faint"], bold=True)
yy = ly + 0.34
rect(s, M, yy, 5.92, 0.98, fill=P["wash"])
text(s, M + 0.18, yy + 0.10, 1.0, 0.24, "线程 1", size=11.5, color=P["green"], bold=True)
rect(s, M + 1.10, yy + 0.12, 3.10, 0.34, fill=P["orange"])
text(s, M + 1.18, yy + 0.12, 3.0, 0.34, "慢回调 · 持锁执行 200 ms", size=10.5,
     color="FAF8F4", bold=True, anchor=MSO_ANCHOR.MIDDLE)
text(s, M + 0.18, yy + 0.58, 5.5, 0.24, "它持有回调组的锁，直到自己跑完",
     size=10.5, color=P["sub"])

yy += 1.14
rect(s, M, yy, 5.92, 0.98, fill=P["wash"])
text(s, M + 0.18, yy + 0.10, 1.0, 0.24, "线程 2", size=11.5, color=P["blue"], bold=True)
rect(s, M + 1.10, yy + 0.12, 3.10, 0.34, fill=None, line=P["line"])
text(s, M + 1.18, yy + 0.12, 3.0, 0.34, "控制回调 · 在锁上等", size=10.5,
     color=P["faint"], anchor=MSO_ANCHOR.MIDDLE)
rect(s, M + 4.08, yy + 0.16, 0.22, 0.26, fill=P["orange"])
text(s, M + 0.18, yy + 0.58, 5.5, 0.24,
     "拿到了线程，但拿不到锁 —— 控制回调这段时间里并没有「在跑」",
     size=10.5, color=P["sub"])

quote(s, M, y0 + 2.88, 5.92, 0.86,
      [("线程数从 1 变 2：执行次数从 84 涨到 97（回调更快被取走），"
        "但平均延误从 27.7 ms 涨到 46.3 ms —— 因为取走后还得在锁上等。", {})],
      size=11.0)

# 右：为什么
text(s, 6.95, y0 + 0.16, 5.75, 0.24, "为什么加线程没用", size=11.5,
     color=P["orange"], bold=True)
body(s, 6.95, y0 + 0.50, 5.75, [
    [("MultiThreadedExecutor 只提供「多线程」，不提供「并行许可」。", {"bold": True})],
    [("默认情况下每个回调都属于同一个 MutuallyExclusive 组；同组内 rclcpp 加锁保证串行，"
      "线程池里的其它线程只能等这把锁。", {})],
    [("所以「并行」要两个条件同时成立：执行器是多线程的，且两个回调不在同一个组里。"
      "缺任何一个，行为都退化成串行。", {})],
    [("这条规则也解释了另一半现象：为什么把日志、可视化、规划全塞进默认组，"
      "整个节点会变成一个单线程程序。", {"color": P["faint"]})],
], size=11.5, gap=12)
text(s, 6.95, y0 + 3.30, 5.75, 0.24,
     "实测条件：2 核机器，慢回调 200 ms / 每 250 ms 一次，控制定时器 100 Hz。",
     size=10.0, color=P["faint"])

closing(s, "加线程只让回调更快被取走，没让它更早开始跑 —— 锁还在那儿。", prs)

# ------------------------------------------------------------------ 08 两种语义
s = page(prs)
y0 = title(s, "05 · 回调组", "回调组只有两种语义：排队，或者放行",
           "MutuallyExclusive 保证同组串行；Reentrant 允许同组并发。选错就白搭。")
# 左
rect(s, M, y0 + 0.10, 5.72, 2.92, fill=P["wash"])
text(s, M + 0.24, y0 + 0.22, 5.2, 0.28, "MutuallyExclusive（默认）", size=15.0,
     color=P["green"], bold=True)
text(s, M + 0.24, y0 + 0.54, 5.2, 0.24, "同一组内，任何时刻只有一个回调在跑",
     size=11.5, color=P["sub"])
code(s, M + 0.24, y0 + 0.86, 5.24, '''auto cb_group = create_callback_group(
    rclcpp::CallbackGroupType::MutuallyExclusive);
rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_group;
sub_ = create_subscription<MsgT>(
    "scan", 10, on_scan, opt);''', size=9.6)
text(s, M + 0.24, y0 + 2.52, 5.2, 0.24, "适合：动同一份状态的回调", size=11.0,
     color=P["faint"])
# 右
rect(s, 6.98, y0 + 0.10, 5.72, 2.92, fill=P["wash"])
text(s, 7.22, y0 + 0.22, 5.2, 0.28, "Reentrant", size=15.0,
     color=P["blue"], bold=True)
text(s, 7.22, y0 + 0.54, 5.2, 0.24, "同一组内，多个回调可以同时跑", size=11.5,
     color=P["sub"])
code(s, 7.22, y0 + 0.86, 5.24, '''auto cb_group = create_callback_group(
    rclcpp::CallbackGroupType::Reentrant);
rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_group;
sub_ = create_subscription<MsgT>(
    "scan", 10, on_scan, opt);''', size=9.6)
text(s, 7.22, y0 + 2.52, 5.2, 0.24, "适合：纯函数、只读输入、自己管好锁", size=11.0,
     color=P["faint"])

quote(s, M, y0 + 3.22, CW, 0.72,
      [("两种语义只改一个枚举值，但决定了「线程池里的线程能不能同时进门」。"
        "默认是 MutuallyExclusive —— 这就是加线程没用的原因。", {})], size=12.5)

closing(s, "两个枚举值：一个决定能不能同时进门，另一个决定进门后要不要互相等。", prs)

# ------------------------------------------------------------------ 09 三种组合实测
s = page(prs)
y0 = title(s, "06 · 实测", "三行数字里，只有一行真的解决了问题",
           "同一段代码、同一台 2 核机器、同一组参数，只改执行器与回调组。")
table(s, M, y0 + 0.18, CW,
      [2.95, 2.20, 1.55, 1.70, 1.70, 1.98],
      [["配置", "控制回调执行", "丢周期", "平均延误", "P99", "最大延误"],
       ["单线程执行器", "84 / 300（28.0 Hz）", "216", "27.7 ms", "191.2 ms", "191.2 ms"],
       ["双线程 · 同一组", "97 / 300（32.3 Hz）", "203", "46.3 ms", "190.9 ms", "190.9 ms"],
       ["双线程 · 拆两组", "300 / 300（100.0 Hz）", "0", "0.55 ms", "1.28 ms", "1.30 ms"]],
      size=12.0, row_h=0.60,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, M, y0 + 2.58, CW, 0.44,
     "口径：慢回调 200 ms / 每 250 ms 一次；控制定时器 10 ms；一次触发若在上一次还没开始时又到期就丢弃（定时器不补跑）；"
     "延误 = 回调真正开始执行的时刻 − 它本该执行的时刻。",
     size=10.0, color=P["faint"])

for i, (t, d, c) in enumerate([
        ("单线程：丢了七成周期", "84 次/300，28 Hz。控制回路名义上还在跑，实际上大半不存在。", P["faint"]),
        ("加线程：更糟的平均", "执行次数 84→97，平均延误 27.7→46.3 ms。抢到了线程，抢不到锁。", P["orange"]),
        ("拆组：周期一个不丢", "300 次全跑，延误 P99 1.2 ms。这是唯一真正的解法。", P["teal"])]):
    x = M + i * 4.05
    rect(s, x, y0 + 3.12, 0.035, 0.66, fill=c)
    text(s, x + 0.16, y0 + 3.10, 3.72, 0.26, t, size=12.5, color=P["ink"], bold=True)
    text(s, x + 0.16, y0 + 3.38, 3.70, 0.44, d, size=10.5, color=P["sub"])

rect(s, M, y0 + 4.02, 0.035, 0.52, fill=P["green"])
text(s, M + 0.18, y0 + 3.98, 6.0, 0.24, "这不是单次快照", size=11.5,
     color=P["green"], bold=True)
body(s, M + 0.18, y0 + 4.28, 11.9, [
    [("四次复跑：单线程 83–84 次、同组 95–99 次、拆两组恒为 300 次；P99 波动都在 3 ms 以内 —— "
      "所以「加线程不解决问题」不是运气，是机制。", {})],
], size=10.5, gap=6)

closing(s, "看这张表最该先看「丢周期」那一列 —— 周期丢了是不可逆的，延误只是晚到。", prs)

# ------------------------------------------------------------------ 10 四问决策
s = page(prs)
y0 = title(s, "07 · 方法", "给回调分组，只需要问四句话",
           "不是按「功能模块」分，是按「会不会互相卡住」分。")
qs = [("这个回调会阻塞吗？", "会（等 IO、等另一个服务、大块计算）→ 单独一组，别和任何人共享"),
      ("这几个回调动同一份数据吗？", "动 → 放同一组，用串行换掉竞态；不动 → 分开，允许并行"),
      ("它的频率和其他回调差一个量级吗？", "差 → 分开；100 Hz 和 1 Hz 混在一组，慢的永远拖住快的"),
      ("它崩了，能接受别人也停吗？", "不能 → 分开；调试用的可视化、日志服务都不该和控制同组")]
yy = y0 + 0.16
for i, (q, a) in enumerate(qs, 1):
    text(s, M, yy, 0.45, 0.28, f"Q{i}", size=11.5, color=P["orange"], bold=True)
    text(s, M + 0.52, yy - 0.02, 7.6, 0.28, q, size=14.0, color=P["ink"], bold=True)
    text(s, M + 0.52, yy + 0.30, 7.9, 0.44, a, size=11.5, color=P["sub"])
    yy += 1.02
    if i < 4:
        hairline(s, yy - 0.16, M, 8.6, color=P["line2"])

text(s, 9.55, y0 + 0.16, 3.2, 0.24, "本项目里的答案", size=11.5, color=P["green"],
     bold=True)
ans = [("覆盖规划", "单独一组", P["orange"]),
       ("覆盖 → Nav2 桥接", "单独一组", P["orange"]),
       ("DWA / 控制", "单独一组", P["teal"]),
       ("rviz 可视化发布", "单独一组", P["blue"])]
yy = y0 + 0.56
for name, tag, c in ans:
    text(s, 9.55, yy, 2.3, 0.24, name, size=12.0, color=P["ink"])
    text(s, 11.9, yy, 1.5, 0.24, tag, size=11.0, color=c, bold=True)
    yy += 0.62
text(s, 9.55, y0 + 3.06, 3.2, 0.5,
     "四个组互不阻塞：规划算多久都不影响 20 Hz 的控制。", size=10.5, color=P["faint"])

closing(s, "四句话里最容易被忽略的是第三句：频率差一个量级，就不该共用一个组。", prs)

# ------------------------------------------------------------------ 11 分组写法
s = page(prs)
y0 = title(s, "08 · 写法", "分组的三个细节，漏一个就分组失败",
           "组要建对、定时器要传、订阅要传 —— 三处任一处没接上，回调就落回默认组。")
code(s, M, y0 + 0.12, 7.55, '''// 1) 组本身要长期存活：成员变量，不要在回调里建临时组
cb_ctrl_ = create_callback_group(
    rclcpp::CallbackGroupType::MutuallyExclusive);
cb_map_  = create_callback_group(
    rclcpp::CallbackGroupType::MutuallyExclusive);

// 2) 定时器：第三个参数就是组，不填就进默认组
ctrl_timer_ = create_wall_timer(10ms,
    [this] { on_ctrl(); }, cb_ctrl_);

// 3) 订阅：必须用 SubscriptionOptions 才能指定组
rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_map_;
map_sub_ = create_subscription<nav_msgs::msg::OccupancyGrid>(
    "map", rclcpp::QoS(1).transient_local(), on_map, opt);''',
     size=9.8, highlight={8, 12, 17})

notes = [("组必须活得比订阅长",
          "用局部变量建的组，出作用域就析构，回调落回默认组 —— 编译通过、分组无效。"),
         ("定时器的组是第三个参数",
          "create_wall_timer(period, callback, group)；漏了就进默认组。"),
         ("订阅的组藏在 Options 里",
          "create_subscription 没有 group 参数，只能通过 SubscriptionOptions 传。"),
         ("默认组也是一个组",
          "所有没显式分组的实体共享同一个 MutuallyExclusive 默认组 —— 它们彼此串行。")]
yy = y0 + 0.12
for i, (t, d) in enumerate(notes):
    text(s, 8.42, yy, 4.28, 0.24, t, size=11.5, color=P["orange"], bold=True)
    text(s, 8.42, yy + 0.26, 4.28, 0.56, d, size=10.5, color=P["sub"])
    yy += 0.94

quote(s, M, y0 + 3.62, CW, 0.55,
      [("自检方法：ros2 node info 看不出分组，要在代码里 RCLCPP_INFO 打印 "
        "group 指针，或直接看回调是否还串行。", {})], size=11.5)

closing(s, "分组失败几乎都是「没传参」，而不是「算法写错」。", prs)

# ------------------------------------------------------------------ 12 抖动三源
s = page(prs)
y0 = title(s, "09 · 来源", "定时器的抖动只有三个来源",
           "拆开看，一个是系统给的，两个是你自己写的。")
cols = [("内核调度", "几十 μs – 几 ms",
         "CFS 抢占、CPU 频率调节、别的进程抢核。同样的代码，空载和满载差一个量级。",
         "压法：实时优先级、CPU 亲和性、隔离核", P["blue"]),
        ("回调排队", "可达 100 ms+",
         "同组串行、慢回调占位。本讲实测里丢掉的那 216 个周期全部出在这里。",
         "压法：拆回调组，重活挪出控制组", P["orange"]),
        ("分配与锁", "单次 μs，尾部可到 ms",
         "malloc 触发页错误、printf 等 IO 缓冲 —— 这两样抬尾部；mutex 被别人长占，会直接吃周期。",
         "压法：预分配、无锁队列、日志旁路", P["green"])]
for i, (name, rng, why, fix, c) in enumerate(cols):
    x = M + i * 4.05
    rect(s, x, y0 + 0.14, 0.035, 0.30, fill=c)
    text(s, x + 0.18, y0 + 0.12, 3.7, 0.28, name, size=15.0, color=c, bold=True)
    text(s, x + 0.18, y0 + 0.46, 3.7, 0.26, rng, size=13.5, color=P["ink"], bold=True)
    text(s, x + 0.18, y0 + 0.80, 3.68, 1.10, why, size=11.5, color=P["sub"])
    text(s, x + 0.18, y0 + 1.96, 3.68, 0.50, fix, size=11.5, color=P["green"])
    if i < 2:
        rect(s, x + 3.95, y0 + 0.14, 0.01, 2.30, fill=P["line2"])

quote(s, M, y0 + 2.72, CW, 0.78,
      [("排错的顺序：先看是不是阻塞（回调排队），再看是不是分配，最后才怀疑内核。"
        "反过来查，往往是花一周去找一个根本不存在的「慢算法」。", {})], size=12.5)

closing(s, "抖动排错顺序：先看阻塞，再看分配，最后才怀疑内核。", prs)

# ------------------------------------------------------------------ 13 坏习惯代价
s = page(prs)
y0 = title(s, "10 · 实测", "同一个坏习惯，有的只是「晚」，有的是「没了」",
           "同一台 2 核机器，100 Hz 定时器，逐项只改回调体。")
table(s, M, y0 + 0.14, 7.76, [2.72, 1.10, 1.28, 1.28, 1.38],
      [["回调体", "平均", "P99", "最大", "丢周期"],
       ["空回调（基准）", "0.001", "0.002", "0.008", "0"],
       ["+ printf 一行", "0.002", "0.004", "0.015", "0"],
       ["+ new/delete 4 KB", "0.003", "0.016", "0.018", "0"],
       ["+ 争用一把全局锁", "0.010", "0.090", "0.123", "0"],
       ["+ 回调里 sleep 1 ms", "1.058", "1.085", "1.151", "0"],
       ["+ 回调里 sleep 12 ms", "12.07", "12.47", "12.56", "51"],
       ["改法：预分配 64 个 double", "0.001", "0.002", "0.003", "0"]],
      size=11.0, row_h=0.37,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT])

text(s, 8.62, y0 + 0.12, 4.05, 0.24, "怎么读这张表（单位 ms）", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.62, y0 + 0.44, 4.05, [
    [("前四行是**软约束**：几微秒到百微秒，**周期一个没丢**，只是尾部被抬高。", {})],
    [("sleep 1 ms 吃掉 10% 预算，仍不丢 —— 因为它短于 10 ms 周期。", {})],
    [("sleep 12 ms 一旦超过周期，立刻丢 51/300：**硬约束的代价是「少」，不是「晚」**。", {"bold": True})],
    [("最后一行是改法：把缓冲搬到构造时，回到基准。", {})],
], size=9.4, gap=8)

quote(s, M, y0 + 3.40, CW, 0.72,
      [("所以四条约束不能平铺并列：**阻塞和加锁动的是「有多少个周期」，分配和打印动的是「尾部有多长」**。"
        "前者不可逆，后者可补救 —— 这也是排错该按什么顺序查的依据。", {})], size=11.5)

closing(s, "先分清是丢了周期还是只是晚到，再决定要不要动这段代码。", prs)

# ------------------------------------------------------------------ 14 分区二
s = section(prs, "02", "控制回路的四条约束", [
    ("软：不分配、不打印", "微秒级，抬的是尾部延迟，周期还在"),
    ("硬：不阻塞、不加锁", "超过一个周期就直接丢触发，周期真的没了"),
    ("判断分界线", "这段代码的最坏耗时，能不能保证短于一个周期"),
], lecture="PART 02 · E20")
closing(s, "四条不是并列关系：两条动「丢不丢」，两条动「抖不抖」。", prs)

# ------------------------------------------------------------------ 15 四条约束
s = page(prs)
y0 = title(s, "11 · 约束", "四条约束分两级：两条保命，两条保稳",
           "分界线只有一条：这段代码的最坏耗时，能不能保证短于一个周期。")
table(s, M, y0 + 0.14, CW, [1.80, 1.66, 4.86, 3.76],
      [["约束", "性质", "为什么", "替代做法"],
       ["不阻塞", "硬 · 吃周期", "单次执行一旦接近或超过周期，到期的触发就被丢弃且不补跑 —— 丢的是周期，不是延迟",
        "状态机往前推，不等待；重活必须做完时切片（下一页起）"],
       ["不加锁", "硬 · 吃周期", "等锁的长度取决于别人：等于把别人的长临界区搬进你的周期",
        "同组串行就够了；跨线程用原子量或 SPSC 环形缓冲"],
       ["不分配", "软 · 抬尾部", "malloc 本身几微秒，但页错误、堆碎片会把尾部抬一个量级（实测 18 μs）",
        "构造时预分配，回调里只写已有缓冲"],
       ["不打印", "软 · 抬尾部", "单行几微秒，但日志后端锁和 IO 阻塞会随负载放大",
        "写进预分配环形缓冲，旁路线程负责输出"]],
      size=11.0, row_h=0.52,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

text(s, M, y0 + 2.74, CW, 0.24,
     "硬：违反就直接减少周期数（第 9 页 300→84）。软：违反只把尾部拉长（第 13 页 0.008→0.018 ms）。",
     size=10.5, color=P["faint"])

quote(s, M, y0 + 3.04, CW, 0.72,
      [("判断标准很土但很好用：这段代码的最坏执行时间，我能不能在不看表的情况下说出上限？"
        "说不出来，就同时违反了这两条硬约束 —— 因为你连它会不会超过一个周期都不知道。", {})],
      size=11.5)

closing(s, "四条约束不是同一等级：两条决定周期还在不在，两条决定尾部有多长。", prs)

# ------------------------------------------------------------------ 16 日志与内存
s = page(prs)
y0 = title(s, "12 · 落地", "日志和内存不是不能要，是不能在这里要",
           "两条现成的做法：环形缓冲兜住数据，旁路线程负责说话。")
text(s, M, y0 + 0.08, 6.05, 0.24, "① 控制侧：只写头部，不做任何申请", size=11.5,
     color=P["green"], bold=True)
code(s, M, y0 + 0.38, 6.05, '''template <typename T, size_t N>
class SpscRing {            // 单生产者单消费者，无锁
 public:
  bool try_push(const T& v) {
    const size_t w = w_.load(std::memory_order_relaxed);
    const size_t next = (w + 1) % N;
    if (next == r_.load(std::memory_order_acquire))
      return false;                       // 满：丢，不阻塞
    buf_[w] = v;
    w_.store(next, std::memory_order_release);
    return true;
  }
 private:
  T buf_[N];
  std::atomic<size_t> w_{0}, r_{0};
};

// 控制回调里只留这一行
log_ring_.try_push(Sample{t, cmd, state_});''', size=9.4)

text(s, 6.95, y0 + 0.08, 5.75, 0.24, "② 输出侧：独立线程，慢也没关系", size=11.5,
     color=P["blue"], bold=True)
body(s, 6.95, y0 + 0.42, 5.75, [
    [("旁路线程每 100 ms 取一次环形缓冲，批量写日志或发 debug 话题。", {})],
    [("它慢、它抖、它偶尔丢一条 —— 都不影响控制周期。", {})],
    [("满的时候丢新的（而不是等），因为控制回路不允许阻塞。", {"bold": True})],
    [("同一条规律也适用于消息对象：发布用的 msg 在构造函数里建好，"
      "回调里只改字段再 publish，不在回调里构造新消息。", {})],
], size=11.5, gap=13)

closing(s, "控制侧只写，输出侧只说 —— 两边用环形缓冲解耦。", prs)

# ------------------------------------------------------------------ 17 控制回调骨架
s = page(prs)
y0 = title(s, "13 · 骨架", "一个能在控制环里长期跑的回调，长这样",
           "十几行，没有 new、没有锁、没有日志、没有等待。")
code(s, M, y0 + 0.14, 7.35, '''void on_ctrl() {
  // 1) 读：只读原子快照，不拿锁
  const double v_ref = v_ref_.load(std::memory_order_relaxed);
  const double now = this->now().seconds();
  // 2) 算：只用栈上局部变量
  const double err = v_ref - state_.v;
  const double dt = now - last_t_;
  last_t_ = now;
  const double cmd = kp_ * err + kd_ * (err - last_err_) / dt;
  last_err_ = err;
  // 3) 写：复用预分配的消息对象
  cmd_msg_->data = clamp(cmd, -v_max_, v_max_);
  cmd_pub_->publish(*cmd_msg_);
  // 4) 留痕：写环形缓冲，不打印
  log_ring_.try_push(Sample{now, cmd, state_.v});
}''', size=9.6, highlight={2, 5, 11, 15})

text(s, 8.15, y0 + 0.10, 4.55, 0.24, "四段各对应一条约束", size=11.5, color=P["orange"],
     bold=True)
marks = [("① 读", "原子量代替锁；订阅回调把最新值写进这两个原子量即可"),
         ("② 算", "全部局部变量，栈上分配，耗时与输入规模无关"),
         ("③ 写", "消息对象成员化，publish 只做序列化，不再申请内存"),
         ("④ 留痕", "环形缓冲满了就丢，绝不为了日志等 IO")]
yy = y0 + 0.44
for t, d in marks:
    text(s, 8.15, yy, 4.55, 0.24, t, size=12.0, color=P["green"], bold=True)
    text(s, 8.15, yy + 0.26, 4.55, 0.46, d, size=10.5, color=P["sub"])
    yy += 0.70

quote(s, M, y0 + 3.46, CW, 0.56,
      [("这十几行的执行时间可以估：几十微秒，与输入无关，也不依赖别的线程。"
        "这才叫可预测。", {})], size=11.5)

closing(s, "把这段代码挪进 ros2_control 的 update()，就是一份能用的最小骨架。", prs)

# ------------------------------------------------------------------ 18 ros2_control
s = page(prs)
y0 = title(s, "14 · 传导", "为什么 ros2_control 的 update() 必须确定性",
           "它不在「回调」里，它在硬时序里 —— 超时的代价直接落在电机上。")
# 流程条
flow = [("read()", "读编码器", P["blue"]), ("update()", "算控制量", P["orange"]),
        ("write()", "写电机指令", P["green"])]
x = M + 0.2
for i, (t, d, c) in enumerate(flow):
    rect(s, x, y0 + 0.22, 3.2, 0.86, fill=P["wash"])
    rect(s, x, y0 + 0.22, 0.045, 0.86, fill=c)
    text(s, x + 0.22, y0 + 0.34, 2.8, 0.26, t, size=14.0, color=c, bold=True)
    text(s, x + 0.22, y0 + 0.62, 2.8, 0.24, d, size=11.0, color=P["sub"])
    if i < 2:
        box_arrow(s, x + 3.28, y0 + 0.57, 0.30, 0.16)
    x += 3.66
text(s, M, y0 + 1.18, CW, 0.24,
     "controller_manager 按固定周期（常见 100 – 1000 Hz）循环这三步，周期由 update_rate 决定。",
     size=10.5, color=P["faint"])

body(s, M, y0 + 1.56, 6.05, [
    [("一旦 update() 超时，整个周期顺延，下一个周期读到的是「旧状态」，"
      "电机在这段空当里按上一拍的指令继续动。", {})],
    [("所以 update() 里禁止：打日志、申请内存、等锁、调用服务、sleep。"
      "—— 就是上一节那两条硬约束，只是更硬：1 kHz 时整个预算只有 1 ms，一次 5 ms 的检测就等于丢 5 拍（第 21 页）。", {"bold": True})],
], size=12.5, gap=9)

text(s, 6.95, y0 + 1.52, 5.75, 0.24, "控制器写错的典型症状", size=11.5,
     color=P["orange"], bold=True)
syms = ["关节一抖一抖，日志里周期时间忽长忽短",
        "负载一高就报 missed cycle，空载跑得很好",
        "改完一行日志语句，现象变了"]
yy = y0 + 1.84
for i, t in enumerate(syms, 1):
    text(s, 6.95, yy, 0.3, 0.24, f"·", size=12.0, color=P["orange"], bold=True)
    text(s, 7.18, yy - 0.02, 5.5, 0.26, t, size=11.5, color=P["ink"])
    yy += 0.40

closing(s, "update() 抖一次，电机就多走一步；它比任何回调都更不容忍不确定性。", prs)

# ------------------------------------------------------------------ 19 本项目对照
s = page(prs)
y0 = title(s, "15 · 对照", "能测的那一行先测了：规划约 20 ms，指标复算约 90 ms",
           "sweeper_ros2 里真正跑着的回调只有四类，频率差三个数量级 —— 分组依据是「会不会等别人」。")
table(s, M, y0 + 0.16, CW, [3.30, 1.35, 2.60, 2.42, 2.41],
      [["回调", "频率", "单次耗时", "数据性质", "放哪个组 / 为什么"],
       ["覆盖规划 plan_coverage", "一次 / 请求", "约 20 ms", "实测",
        "独立组：占 50 ms 控制预算的四成，不能和控制同组"],
       ["覆盖率指标 service_metrics", "每规划一次", "约 90 ms", "实测",
        "连规划都别同组：比规划重 4 倍多，近两个控制周期"],
       ["覆盖 → Nav2 桥接（action）", "每规划一次", "等几百 ms 起", "设计判断",
        "独立组：等 action 服务端，必阻塞"],
       ["DWA / 控制指令 · rviz 发布", "20 Hz · 10 Hz", "几十 μs · 未测", "设计判断",
        "控制独占一组；rviz 丢帧无所谓，单独一组"]],
      size=11.0, row_h=0.60,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT,
              PP_ALIGN.LEFT])

text(s, M, y0 + 3.24, CW, 0.46,
     "口径：前两行实测条件 —— 合成 8.4 m 房间（四面墙 + 两个家具箱）、5 cm 栅格、robot_radius 0.1745、"
     "sweep 0.40，555 个扫点 / 190 m 路径，5 次取中位（规划 19.8–20.3 ms、指标 89–93 ms），Python 单线程；复现用 tools/e20_lab/planning_timing.py（SWEEPER_WS 指向工程）。后两行是设计判断，不作为数据引用。",
     size=9.8, color=P["faint"])

quote(s, M, y0 + 3.78, CW, 0.66,
      [("20 ms 只占 50 ms 预算的四成 —— 一次规划还不至于让控制停摆；"
        "致命的是它和指标复算串在同一个组里 —— 109 ms 超过两个 50 ms 周期，控制会连丢两拍。", {})], size=11.5)

closing(s, "结论不是「重活都慢」，而是「重的和轻的不能共用一个互斥域」。", prs)

# ------------------------------------------------------------------ 20 反例
s = page(prs)
y0 = title(s, "16 · 反例", "把规划和指标塞进控制组，20 Hz 立刻掉下来",
           "这是本项目最容易犯的错，因为它在单线程执行器下「看起来能跑」。")
code(s, M, y0 + 0.14, 7.05, '''// 反例：规划与控制共用一个组
ctrl_timer_ = create_wall_timer(50ms,
    [this] { on_ctrl(); }, cb_default_);
plan_sub_ = create_subscription<MsgT>(
    "plan_request", 10,
    [this](const MsgT&) {
      auto path = planner.plan(...);   // 约 20 ms
      auto m = service_metrics(path);  // 约 90 ms
      publish_marker(path);            // 几十 ms
    }, opt_default_);                 // ← 同一组
// 后果：控制回调与这三个调用互相排队''', size=9.4, highlight={10})

text(s, 7.95, y0 + 0.12, 4.75, 0.24, "改法：只挪一个字段", size=11.5, color=P["green"],
     bold=True)
code(s, 7.95, y0 + 0.42, 4.75, '''rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_plan_;   // ← 只改这一行
plan_sub_ = create_subscription<...>(
    "plan_request", 10, cb, opt);''', size=9.4)

body(s, 7.95, y0 + 1.42, 4.75, [
    [("规划 20 ms + 指标 90 ms = 110 ms，是 50 ms 控制预算的两倍多 —— 控制会连丢两拍。", {})],
    [("同理，发布 marker、写日志、调服务，都不该和控制共享一个互斥域。", {})],
], size=11.0, gap=7)

quote(s, M, y0 + 2.62, CW, 0.80,
      [("判断口诀：在这段代码里，我要不要等一个「别的东西」？"
        "要等，就不许和硬时序同组。", {})], size=12.5)

text(s, M, y0 + 3.60, CW, 0.24, "按第 9 页的同一套机制推一遍", size=10.5,
     color=P["faint"])
for i, (big, lab) in enumerate([
        ("2 拍", "110 ms 占用 / 50 ms 周期：期间到期的两次触发被丢"),
        ("约 6 Hz", "20 Hz 名义 → 实际执行（同族实测：100 Hz → 28 Hz）"),
        ("110 ms", "底盘收不到新指令，只能按最后一条 cmd_vel 滑行")]):
    x = M + i * 4.05
    text(s, x, y0 + 3.90, 3.7, 0.30, big, size=19, color=P["orange"], bold=True)
    text(s, x, y0 + 4.24, 3.72, 0.46, lab, size=10.5, color=P["sub"])
closing(s, "反例的修法只有一行：把 callback_group 指到另一个组。", prs)

# ------------------------------------------------------------------ 21 重活进环：预算与切片
s = page(prs)
y0 = title(s, "17 · 预算", "重活躲不开的时候，只能给它一个预算",
           "碰撞检测、代价评估、局部优化 —— 有些计算天生就在控制环里，赶不出去。")
cols = [("① 先给它一个数",
         "这段代码最多花几毫秒，写成常量放在函数第一行；超了就早退并记一次超时。\n"
         "1 kHz 的 update 只有 1 ms 预算：5 ms 的检测等于**每拍丢 5 拍**，实测见第 9 页 28 Hz。",
         P["orange"]),
        ("② 切片：一段一段吃",
         "把 N ms 切成 N/k 段，每拍做一段，用上一轮的结论；间隔必须短于「结论失效时间」。\n"
         "代价是判断滞后 k 个周期 —— 所以切片只适用于**变化平缓的量**（距离、代价），不适用于突发障碍。",
         P["green"]),
        ("③ 显式降频：承认它慢",
         "让它跑 5 Hz，挪到独立组，并在代码和文档里写明「旧值最多差 k 个周期」。\n"
         "最坏的选择是假装 100 Hz：既得不到新结论，又拖垮了同组的所有人。",
         P["blue"])]
yy = y0 + 0.14
for t, d, c in cols:
    rect(s, M, yy + 0.02, 0.035, 0.34, fill=c)
    text(s, M + 0.18, yy - 0.02, 7.0, 0.28, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, yy + 0.32, 7.05, 0.86, [(ln, {}) for ln in d.split("\n")],
         size=10.5, color=P["sub"])
    yy += 1.30

text(s, 7.95, y0 + 0.12, 4.75, 0.24, "切片的写法：状态机 + 计数器", size=11.0,
     color=P["orange"], bold=True)
code(s, 7.95, y0 + 0.44, 4.75, '''// 5 ms 的检测，切成 8 段，每拍 0.6 ms
void on_ctrl() {
  if (slice_ == 0) prep();     // 候选集
  check_seg(slice_);           // 只查 1/8
  if (++slice_ >= 8) {
    slice_ = 0;
    safe_ = verdict_;          // 用上一轮的结论
  }
  publish_cmd(safe_);          // 最多差 8 拍
}''', size=9.0, line_pt=12.0, highlight={7, 9})

body(s, 7.95, y0 + 2.52, 4.75, [
    [("三条的共同前提：你**说得出一句「结论过期多久仍然安全」**。", {"bold": True})],
    [("说得出来 → 切片或降频都可控；说不出来 → 这段计算本来就不该在控制环里，"
      "该改架构，不是改参数。", {})],
], size=10.0, gap=8)

quote(s, M, y0 + 4.02, CW, 0.62,
      [("三条手段都是「用精度换周期」，没有一条能同时拿到两者 —— 讲清换掉多少，比假装没换更专业。", {})],
      size=11.5)

closing(s, "控制环里没有免费的午餐：要么算得少，要么算得晚，写清楚是哪一种。", prs)

# ------------------------------------------------------------------ 21 五个坑
s = page(prs)
y0 = title(s, "18 · 坑", "五个坑，四个都和「以为它已经分组了」有关",
           "全是编译通过、运行也「看起来没问题」的那一类。")
pits = [("只换 MultiThreadedExecutor，不分组",
         "回调仍然串行，测出来和单线程一模一样 —— 本讲实测的第二行就是这个现象。",
         "换执行器后立刻验证：两个回调能不能同时进"),
        ("回调组建成临时对象",
         "局部变量出作用域即析构，回调落回默认组；没有编译期错误，也没有运行期提示。",
         "组一律做成员变量，构造时建好"),
        ("订阅忘了传 SubscriptionOptions",
         "create_subscription 的组只能从 Options 走，漏了就进默认组。",
         "写完订阅顺手打印一次 opt.callback_group.get()"),
        ("在回调里等另一个回调的结果",
         "同组互斥 → 自己等自己，直接死锁；多线程下也只是从死锁变成偶发卡死。",
         "改成状态机：这一拍不等待，下一拍再看"),
        ("把日志留在控制回调里快速调试",
         "调试完忘了删，负载一高就抖；而「快速加一行」的代码往往活到最后。",
         "用 RCLCPP_DEBUG + 编译期开关，或一开始就走环形缓冲")]
yy = y0 + 0.10
for i, (t, d, fix) in enumerate(pits, 1):
    text(s, M, yy, 0.4, 0.26, str(i).zfill(2), size=10.5, color=P["orange"], bold=True)
    text(s, M + 0.44, yy - 0.02, 5.1, 0.26, t, size=12.5, color=P["ink"], bold=True)
    text(s, M + 5.70, yy - 0.02, 6.4, 0.26, d, size=11.0, color=P["sub"])
    text(s, M + 0.44, yy + 0.28, 11.6, 0.22, "修法：" + fix, size=10.5,
         color=P["green"])
    yy += 0.78
    if i < 5:
        hairline(s, yy - 0.12, M, CW, color=P["line2"])

closing(s, "五个坑里四个是配置问题，只有一个才是设计问题。", prs)

# ------------------------------------------------------------------ 22 动手任务
s = page(prs)
y0 = title(s, "19 · 练习", "三个任务，从「看见抖动」到「消掉抖动」",
           "都在本讲的实验代码上改，不需要机器人。")
tasks = [("复现 28 Hz", "跑 ./lab；再跑 ./lab 50 250，只把慢回调从 200 ms 改成 50 ms。",
          "预期：频率回到 84 Hz，但 3 秒仍丢 47 拍、P99 仍 41 ms", P["orange"]),
         ("加第三个回调", "再加一路 500 ms 的重活（模拟加载地图），观察它是否影响控制。",
          "预期：只要单独成组就毫无影响；一旦同组，控制延迟立刻翻倍", P["blue"]),
         ("改成本项目的分组", "把 sweeper_ros2 的规划、桥接、控制挪进三个组，跑一遍 nav 联调。",
          "验收：rviz 里控制话题频率稳定，规划期间不掉帧", P["green"])]
yy = y0 + 0.20
for i, (t, d, exp, c) in enumerate(tasks, 1):
    rect(s, M, yy, 0.045, 0.92, fill=c)
    text(s, M + 0.24, yy, 0.4, 0.26, f"{i}.", size=13.0, color=c, bold=True)
    text(s, M + 0.56, yy - 0.02, 7.2, 0.28, t, size=14.0, color=P["ink"], bold=True)
    text(s, M + 0.56, yy + 0.30, 7.4, 0.28, d, size=11.5, color=P["sub"])
    text(s, M + 0.56, yy + 0.60, 7.4, 0.26, exp, size=10.5, color=P["faint"])
    yy += 1.12

text(s, 9.55, y0 + 0.18, 3.2, 0.24, "交作业的标准", size=11.5, color=P["orange"],
     bold=True)
body(s, 9.55, y0 + 0.50, 3.2, [
    [("能贴出三行数字：", {"bold": True})],
    [("改之前 P99、改之后 P99、你改了什么。", {})],
    [("数字对不上没关系，讲清为什么。", {"color": P["faint"]})],
], size=11.5, gap=6)

closing(s, "三个任务都在本讲的实验代码上改，不需要机器人。", prs)

# ------------------------------------------------------------------ 23 自查清单
s = page(prs)
y0 = title(s, "20 · 清单", "发布前照着勾一遍，能挡掉八成的抖动问题",
           "十条，都在本讲范围内，每条都能在五分钟内查完。")
checks = [("执行器类型写的是哪个？", "SingleThreaded 还是 MultiThreaded，明确写过吗"),
          ("有几个回调组？", "能说出名字和归属，还是「都用默认的」"),
          ("最长的回调有多长？", "有实测数字，还是「应该很快」"),
          ("控制回调里有 new 吗？", "包括 std::vector 的隐式扩容、std::string 拼接"),
          ("控制回调里有锁吗？", "哪怕只占几微秒，等的是别人的整段临界区"),
          ("控制回调里有日志吗？", "RCLCPP_INFO / cout / printf；日志满了是丢还是阻塞"),
          ("有没有在回调里等服务结果？", "同步服务调用、等 future、等条件变量"),
          ("消息对象是复用的吗？", "还是每次 publish 前才 new 一个"),
          ("重活切片或降频时，写明了吗？", "旧结论最多差几拍，代码与文档里有没有这个数"),
          ("改完测过「丢周期」吗？", "只看平均、或只看频率，两种都容易被骗")]
yy = y0 + 0.12
for i, (q, hint) in enumerate(checks):
    col = i % 2
    row = i // 2
    x = M + col * 6.10
    yyy = yy + row * 0.82
    rect(s, x, yyy + 0.04, 0.16, 0.16, fill=None, line=P["line"])
    text(s, x + 0.28, yyy - 0.02, 5.6, 0.26, q, size=12.0, color=P["ink"], bold=True)
    text(s, x + 0.28, yyy + 0.26, 5.6, 0.24, hint, size=10.5, color=P["sub"])

closing(s, "十条里有两条必须实测（最坏耗时、丢周期），其余八条都能靠读代码回答。", prs)

# ------------------------------------------------------------------ 24 小结
s = page(prs)
y0 = title(s, "21 · 小结", "三句话记住这一讲",
           "后面 E21 讲 tf2 与插件时会反复用到「组」这个概念。")
lines = [("一", "执行器是一个 while 循环", "它不并发执行回调，它按就绪顺序一个个执行；单线程时这是一个严格串行的队伍。"),
         ("二", "并行许可来自回调组，不是线程数", "同组串行、跨组才并行；只加线程不加组，实测执行次数几乎没变、平均延误反而更差（27.7→46.3 ms）。"),
         ("三", "控制回调的时间必须可估", "阻塞与加锁直接吃掉周期，分配与打印只抬高尾部 —— 目标不是更快，是每次一样快。")]
yy = y0 + 0.24
for tag, t, d in lines:
    text(s, M, yy, 0.6, 0.6, tag, size=30, color=P["line"], bold=True)
    text(s, M + 0.78, yy + 0.02, 10.9, 0.32, t, size=17.0, color=P["green"], bold=True)
    text(s, M + 0.78, yy + 0.42, 10.9, 0.56, d, size=12.5, color=P["sub"])
    yy += 1.28
    if tag != "三":
        hairline(s, yy - 0.22, M, CW, color=P["line2"])

text(s, M, y0 + 3.92, CW, 0.24,
     "重活真的挪不出去的时候，回到第 21 页：给它预算、切片、或明写降频 —— 三条都是「用精度换周期」。",
     size=11.0, color=P["faint"])

closing(s, "下一讲会把「组」这个概念带进 tf2、插件和组件化容器。", prs)

# ------------------------------------------------------------------ 25 下一讲
s = page(prs)
y0 = title(s, "22 · 下一讲", "E21：tf2、插件与集成", None)
body(s, M, y0 + 0.12, 6.2, [
    [("坐标变换链与 lookupTransform 的时机", {"bold": True})],
    [("为什么时间戳要用消息时间而不是 now()；"
      "frame_id 命名规范与「坐标链断了」的排查顺序。", {"color": P["sub"]})],
    [("pluginlib 的注册宏与 plugin_description.xml", {"bold": True})],
    [("读懂这两个文件，Nav2 的每一个插件你都读得懂。", {"color": P["sub"]})],
    [("用 component 把多个节点装进一个进程", {"bold": True})],
    [("零拷贝与进程内通信 —— 顺带把本讲的回调组带进真实场景。", {"color": P["sub"]})],
], size=12.5, gap=13)
quote(s, M, y0 + 3.62, CW, 0.66,
      [("E21 结束时你手上会有一个能被 Nav2 加载的自定义控制器插件 —— "
        "它跑在哪个回调组，由你决定。", {})], size=12.0)

text(s, 7.15, y0 + 0.12, 5.55, 0.24, "本讲代码的去处", size=11.5, color=P["orange"],
     bold=True)
code(s, 7.15, y0 + 0.42, 5.55, '''tools/e20_lab/
├── executor_lab.cpp    # 执行器三种配置
├── jitter_lab.cpp      # 软/硬约束逐项实测
├── planning_timing.py  # 本项目规划 20 ms / 指标 90 ms
└── README.md           # 编译与复现命令''', size=9.6)

text(s, 7.15, y0 + 1.78, 5.55, 0.24, "带着这三个问题进 E21", size=11.5,
     color=P["orange"], bold=True)
body(s, 7.15, y0 + 2.10, 5.55, [
    [("tf 监听回调该放哪个组？它每来一帧坐标就要算一次。", {})],
    [("插件类被 Nav2 加载后，它的回调由谁调、在哪个线程？", {})],
    [("把三个节点装进一个进程，回调组是共享还是各自独立？", {})],
], size=11.0, gap=9)

closing(s, "E21 的两个关键词：坐标链，和插件宏。", prs)

# ------------------------------------------------------------------ 26 复现
s = page(prs)
y0 = title(s, "23 · 附录", "本讲数字怎么复现",
           "三个实验都不依赖 ROS：两个 C++17，一个纯 Python。")
code(s, M, y0 + 0.16, 7.35, '''# 1) 执行器与回调组：三种配置的延迟对比
g++ -std=c++17 -O2 -pthread executor_lab.cpp -o lab
./lab

# 2) 四条禁忌：逐项加一个坏习惯，看抖动怎么变
g++ -std=c++17 -O2 -pthread jitter_lab.cpp -o jit
./jit

# 参数（想改就改文件顶部的常量）
#   慢回调 200 ms，每 250 ms 一次；控制定时器 10 ms；总时长 3 s
#   计数器：延迟 = 回调真正开始执行的时刻 − 它本该执行的时刻''', size=9.8)

text(s, M, y0 + 2.92, CW, 0.24, "第 19 页那两个数字的复现（Python 侧，同样不依赖 ROS）",
     size=10.5, color=P["orange"], bold=True)
code(s, M, y0 + 3.24, 7.35, '''# 合成 8.4 m 房间（四面墙 + 两个家具箱），sweep 0.40，跑 5 次取中位
export SWEEPER_WS=/path/to/sweeper_py_ws/src/sweeper_planner
python3 tools/e20_lab/planning_timing.py
#   planning ≈ 20 ms（19–20.3）   service_metrics ≈ 90 ms（88–94）
#   555 个扫点 / 190 m 路径；换地图只改 make_room()''', size=9.4)

text(s, 8.25, y0 + 0.14, 4.45, 0.24, "模型语义：数字可比的前提", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.25, y0 + 0.44, 4.45, [
    [("① 到点触发一次；上一次还没开始执行，这一拍直接丢弃，不补跑。", {})],
    [("② 同一回调组内串行；不同组之间才可能并行。", {})],
    [("③ 延迟从「拿到组锁、真正开始执行」算起，不是从入队算起。", {})],
    [("三条必须一致，否则数字不可比。旧版实验补跑了积压，于是「频率还在、延迟巨大」，结论是错的。",
      {"color": P["orange"]})],
], size=9.8, gap=7)


text(s, M, y0 + 4.36, CW, 0.44,
     "不依赖 ROS 安装：实验代码用标准库线程与定时器复刻同一套语义，"
     "所以任何一台 Linux 都能跑出同方向的结论 —— 绝对值随机器变，方向不变。",
     size=10.5, color=P["faint"])

closing(s, "所有数字都能在你自己的机器上重跑一遍：方向一致，绝对值不同。", prs)

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
