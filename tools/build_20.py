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
    ("控制回路的四条约束", "不分配、不加锁、不打印、不阻塞"),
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
        ("190 ms", "实测", "单线程下控制回调的最大延迟"),
        ("0.09 ms", "实测", "拆组之后降到 P99")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.9, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i in (1, 2) else P["green"]}),
          ("  " + unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.66, 4.9, 0.24, lab, size=11.0, color=P["sub"])
text(s, kx + 0.45, 6.55, 5.0, 0.24, "数字来自本讲两个等价实验，2 核 Linux 实测",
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
      "实测每一次都晚将近 200 ms，而 CPU 占用不到三成。",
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
           "看图和看日志都「正常」，唯独机器人一冲一停 —— 先把症状对齐。")
syms = [("示波器上，周期是对的",
         "10 ms 一格，一格不差；频率统计也显示 97 Hz。", P["green"]),
        ("机器人一顿一顿",
         "每次指令都晚到将近 200 ms，底盘只能一冲一停。", P["orange"]),
        ("CPU 只占三成",
         "算力大量富余，却没有任何一个回调在用 —— 它们在等。", P["blue"])]
for i, (t, d, c) in enumerate(syms):
    x = M + i * 4.05
    rect(s, x, y0 + 0.22, 0.035, 1.10, fill=c)
    text(s, x + 0.20, y0 + 0.20, 3.66, 0.30, t, size=14.0, color=P["ink"], bold=True)
    text(s, x + 0.20, y0 + 0.58, 3.62, 0.70, d, size=11.5, color=P["sub"])

text(s, M, y0 + 1.60, CW, 0.24, "这三个现象放在一起，只指向一个原因", size=11.5,
     color=P["orange"], bold=True)
quote(s, M, y0 + 1.92, CW, 0.92,
      [("唯一的那个线程，被一个 200 ms 的回调占住了。这 200 ms 里，"
        "20 次控制触发全部在排队 —— 不是算不出来，是轮不到它算。", {})], size=13.0)

text(s, M, y0 + 3.06, CW, 0.24, "排队的形状是这样的：", size=10.5, color=P["faint"])
rect(s, M, y0 + 3.34, 4.6, 0.30, fill=P["wash"])
for i in range(14):
    rect(s, M + 0.06 + i * 0.32, y0 + 3.34, 0.09, 0.30, fill=P["teal"])
text(s, M + 4.72, y0 + 3.34, 1.5, 0.30, "正常：每 10 ms 一次", size=10.5,
     color=P["teal"], anchor=MSO_ANCHOR.MIDDLE)

rect(s, M, y0 + 3.80, 9.0, 0.30, fill=P["orange"])
text(s, M + 0.12, y0 + 3.80, 8.7, 0.30, "一次慢回调：200 ms 里什么都没发生",
     size=10.5, color="FAF8F4", bold=True, anchor=MSO_ANCHOR.MIDDLE)
for i in range(4):
    rect(s, M + 9.12 + i * 0.34, y0 + 3.80, 0.10, 0.30, fill=P["teal"])
text(s, M, y0 + 4.24, CW, 0.24,
     "绿色是控制定时器每次该触发的位置；橙色那一段，是线程被别的回调占住的时间。",
     size=10.0, color=P["faint"])

text(s, M, y0 + 4.66, CW, 0.26,
     "所以这一讲不问算法，只问三件事：回调在哪个线程、按什么顺序、会等谁。",
     size=13.5, color=P["green"], bold=True)

closing(s, "先把症状对齐：周期对、延迟大、CPU 闲，三者同时出现就是排队。", prs)

# ------------------------------------------------------------------ 04 分区一
section(prs, "01", "执行器在等什么", [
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
actual = [(i * 0.01, i * 0.01 + 0.004, "") for i in range(30)] + \
         [(i * 0.01, i * 0.01 + 0.004, "") for i in range(50, 55)]
gantt(s, 3.05, y0 + 0.30, 8.3, [
    ("控制定时器 · 应该", ticks, P["teal"]),
    ("慢回调 200 ms", [(0.30, 0.50, "占住唯一的线程")], P["orange"]),
    ("控制定时器 · 实际", actual, P["green"]),
], t_max=0.55, row_h=0.62)

for i, (big, unit, lab) in enumerate([
        ("97.3 Hz", "实测", "名义 100 Hz，频率几乎没掉"),
        ("190 ms", "最大", "每一次控制都晚将近两个周期"),
        ("210 次", "超标", "3 秒里 292 次控制，210 次超过 5 ms")]):
    x = M + i * 4.05
    kpi(s, x, y0 + 2.42, 3.7, big, unit, lab,
        color=P["orange"] if i else P["green"], big_size=30)

quote(s, M, y0 + 3.52, CW, 0.62,
      [("「频率还在」是最具欺骗性的现象：示波器上看周期是对的，但每次控制都晚到 —— "
        "对底盘来说，晚 190 ms 的指令等于错指令。", {})], size=12.5)

closing(s, "97 Hz 的名义频率掩盖了 190 ms 的延迟，这就是「看起来没问题」的来源。", prs)

# ------------------------------------------------------------------ 07 多线程不一定
s = page(prs)
y0 = title(s, "04 · 多线程", "加了一个线程，延迟一点没降",
           "两个回调在同一个 MutuallyExclusive 组里，线程再多也还是排队 —— 下面就是现场。")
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
     "拿到了线程，但拿不到锁 —— 于是 190 ms 就这样过去了",
     size=10.5, color=P["sub"])

quote(s, M, y0 + 2.88, 5.92, 0.66,
      [("线程数从 1 变 2，锁的持有者还是同一个回调 —— 实测数字一模一样：292 次 / 190 ms。", {})],
      size=11.5)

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

closing(s, "加线程只提高吞吐，不提高实时性；要实时性，先分组。", prs)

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
y0 = title(s, "06 · 实测", "唯一有效的一步是拆组，不是加线程",
           "同一段代码、同一台 2 核机器、同一组参数，只改执行器与回调组。")
table(s, M, y0 + 0.18, CW,
      [3.55, 2.10, 2.10, 2.16, 2.17],
      [["配置", "控制回调执行", "平均延迟", "P99", "最大延迟"],
       ["单线程执行器", "292 次 / 97.3 Hz", "72.4 ms", "190.1 ms", "190.2 ms"],
       ["双线程 · 同一回调组", "292 次 / 97.3 Hz", "67.2 ms", "190.2 ms", "190.2 ms"],
       ["双线程 · 拆到不同组", "301 次 / 100.3 Hz", "0.06 ms", "0.08 ms", "0.12 ms"]],
      size=12.5, row_h=0.60,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT])

text(s, M, y0 + 2.62, CW, 0.24,
     "口径：慢回调固定 200 ms、每 250 ms 触发一次；控制定时器 10 ms；"
     "延迟 = 回调真正开始执行的时刻 − 它本该执行的时刻。",
     size=10.5, color=P["faint"])

for i, (t, d, c) in enumerate([
        ("加线程（不拆组）", "延迟曲线几乎不动，只在小数点后变化", P["faint"]),
        ("拆回调组", "延迟从 190 ms 掉到 0.09 ms，差三个数量级", P["teal"]),
        ("两者一起才有效", "多线程执行器 + 不同回调组，缺一个都回到原样", P["orange"])]):
    x = M + i * 4.05
    rect(s, x, y0 + 3.12, 0.035, 0.62, fill=c)
    text(s, x + 0.16, y0 + 3.10, 3.7, 0.26, t, size=12.5, color=P["ink"], bold=True)
    text(s, x + 0.16, y0 + 3.38, 3.66, 0.40, d, size=11.0, color=P["sub"])

closing(s, "同一台机器、同一段代码，只改执行器配置就能复现这三行。", prs)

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
         "同组串行、慢回调占位、队列积压。这是本讲实测里 190 ms 的全部来源。",
         "压法：拆回调组，重活挪出控制组", P["orange"]),
        ("分配与锁", "单次 μs，尾部可到 ms",
         "malloc 触发页错误、printf 等 IO 缓冲、mutex 被别的线程长占。",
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
        "反过来查，往往花一周也找不到那 190 ms。", {})], size=12.5)

closing(s, "抖动排错顺序：先看阻塞，再看分配，最后才怀疑内核。", prs)

# ------------------------------------------------------------------ 13 坏习惯代价
s = page(prs)
y0 = title(s, "10 · 实测", "控制回调里加一个坏习惯，代价到底多少",
           "同一台 2 核机器，100 Hz 定时器，逐项只改回调体。")
table(s, M, y0 + 0.16, 8.35, [3.35, 1.55, 1.62, 1.83],
      [["回调体", "平均", "P99", "最大"],
       ["空回调（基准）", "0.001 ms", "0.001 ms", "0.002 ms"],
       ["+ printf 打一行", "0.001 ms", "0.003 ms", "0.004 ms"],
       ["+ new/delete 4 KB", "0.002 ms", "0.004 ms", "0.026 ms"],
       ["+ 争用一把全局锁", "0.001 ms", "0.002 ms", "0.003 ms"],
       ["+ 回调里 sleep 1 ms", "1.059 ms", "1.083 ms", "1.156 ms"]],
      size=11.5, row_h=0.46,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 9.35, y0 + 0.14, 3.35, 0.24, "怎么读这张表", size=11.5, color=P["orange"],
     bold=True)
body(s, 9.35, y0 + 0.46, 3.35, [
    [("单看平均，printf 和 new 在这台机器上只有微秒级，够不上「灾难」。", {})],
    [("但 new 把最大延迟从 2 μs 抬到 26 μs —— 尾部抬了一个量级，"
      "而控制回路怕的正是尾部。", {"bold": True})],
    [("真正吃掉周期的是阻塞：sleep 1 ms 直接吞掉 10% 的预算。", {})],
], size=11.0, gap=13)

quote(s, M, y0 + 3.02, CW, 0.72,
      [("所以四条约束的准确说法不是「会立刻炸」，而是「把可预测性换成方便」，"
        "而且在别人的机器、別的负载下代价更高。", {})], size=12.5)

# ------------------------------------------------------------------ 14 分区二
section(prs, "02", "控制回路的四条约束", [
    ("不分配", "malloc 的尾部延迟不可控，缓冲一律预分配"),
    ("不加锁", "控制组内串行，锁只会引入等待别人的可能"),
    ("不打印", "printf 等 IO 缓冲，日志走旁路线程"),
    ("不阻塞", "一次 sleep 或一次等待，就是一次周期丢失"),
], lecture="PART 02 · E20")
closing(s, "这些微秒级代价在别的机器和负载下会放大，别把本机数字当安全余量。", prs)

# ------------------------------------------------------------------ 15 四条约束
s = page(prs)
y0 = title(s, "11 · 约束", "控制回调里只做三件事：读、算、写",
           "四条约束的目标只有一个：让这次执行的时间和上一次一样。")
table(s, M, y0 + 0.16, CW, [2.05, 5.35, 4.68],
      [["约束", "为什么", "替代做法"],
       ["不分配", "new / malloc 的尾部延迟不可控（页错误、堆碎片），"
                 "调用方无法预估上限", "构造时预分配，回调里只写已有缓冲"],
       ["不加锁", "锁的等待时间取决于别人，控制回路不该等任何人的进度",
        "组内串行即可；跨线程数据用原子量或 SPSC 环形缓冲"],
       ["不打印", "printf / RCLCPP_INFO 可能阻塞在 IO 或日志后端锁上",
        "写进预分配的环形缓冲，旁路线程负责输出"],
       ["不阻塞", "一次 sleep、一次服务调用、一次等条件变量，就是一个周期没了",
        "状态机推进，不等待；需要外部结果就下一拍再看"]],
      size=11.5, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

quote(s, M, y0 + 3.08, CW, 0.66,
      [("判断标准很土但很好用：这段代码的执行时间，我能不能在不看表的情况下说出上限？"
        "说不出，就违反了约束。", {})], size=12.5)

closing(s, "约束只有四条，判断标准只有一句：执行时间能不能估出上限。", prs)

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
y0 = title(s, "13 · 骨架", "一个符合四条约束的控制回调，长这样",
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
      "—— 和上一节的四条约束是同一条规律，只是更硬。", {"bold": True})],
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
y0 = title(s, "15 · 对照", "把这个项目拆开看，四个组刚好互不阻塞",
           "sweeper_ros2 里真正跑着的回调只有四类，它们的频率差三个数量级。")
table(s, M, y0 + 0.16, CW, [3.15, 1.55, 2.35, 2.60, 2.43],
      [["回调", "频率", "单次耗时量级", "放哪个组", "理由"],
       ["覆盖规划 plan_coverage", "一次", "1 – 10 ms", "独立组", "一次性重活，算完就退"],
       ["覆盖 → Nav2 桥接", "事件", "亚毫秒", "独立组", "等 action 服务端，会阻塞"],
       ["DWA / 控制指令", "20 Hz", "几十 μs", "独立组", "硬时序，不能被别人卡"],
       ["rviz 可视化发布", "10 Hz", "1 – 5 ms", "独立组", "丢几帧无所谓"]],
      size=11.5, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT,
              PP_ALIGN.LEFT])

text(s, M, y0 + 3.42, CW, 0.24,
     "数字口径：规划耗时取自第 13 讲实测（牛耕 1.20 ms / 波前 0.77 ms / STC 0.95 ms，"
     "6×4 m 场景）；其余为量级估计，用于说明分组依据。", size=10.0, color=P["faint"])

quote(s, M, y0 + 3.76, CW, 0.66,
      [("分组不是按「模块」分，而是按「这个回调会不会等别人」。"
        "四个组各自串行，整体就永远不会因为某一次重活而抖。", {})], size=12.5)

closing(s, "这份分组表可以直接对着 sweeper_ros2 的 launch 文件逐条核对。", prs)

# ------------------------------------------------------------------ 20 反例
s = page(prs)
y0 = title(s, "16 · 反例", "把规划塞进控制组，20 Hz 会掉到个位数",
           "这是本项目最容易犯的错，因为它在单线程执行器下「看起来能跑」。")
code(s, M, y0 + 0.14, 7.05, '''// 反例：规划与控制共用一个组
ctrl_timer_ = create_wall_timer(50ms,
    [this] { on_ctrl(); }, cb_default_);
plan_sub_ = create_subscription<MsgT>(
    "plan_request", 10,
    [this](const MsgT&) {
      auto path = planner.plan(...);  // 1–10 ms
      publish_marker(path);           // 几十 ms
    }, opt_default_);                 // ← 同一组
// 后果：控制回调与规划回调互相排队''', size=9.8, highlight={9})

text(s, 7.95, y0 + 0.12, 4.75, 0.24, "改法：只挪一个字段", size=11.5, color=P["green"],
     bold=True)
code(s, 7.95, y0 + 0.42, 4.75, '''rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_plan_;   // ← 只改这一行
plan_sub_ = create_subscription<...>(
    "plan_request", 10, cb, opt);''', size=9.4)

body(s, 7.95, y0 + 1.42, 4.75, [
    [("规划本来就不该进控制组：它是「秒级」的事，控制的预算是 50 ms。", {})],
    [("同理，发布 marker、写日志、调服务，都不该和控制共享一个互斥域。", {})],
], size=11.0, gap=7)

quote(s, M, y0 + 2.62, CW, 0.80,
      [("判断口诀：在这段代码里，我要不要等一个「别的东西」？"
        "要等，就不许和硬时序同组。", {})], size=12.5)
closing(s, "反例的修法只有一行：把 callback_group 指到另一个组。", prs)

# ------------------------------------------------------------------ 21 五个坑
s = page(prs)
y0 = title(s, "17 · 坑", "五个坑，四个都和「以为它已经分组了」有关",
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
y0 = title(s, "18 · 练习", "三个任务，从「看见抖动」到「消掉抖动」",
           "都在本讲的实验代码上改，不需要机器人。")
tasks = [("复现 190 ms", "跑 executor_lab，把慢回调改成 50 ms，看 P99 怎么变。",
          "预期：P99 降到 ~40 ms，但超 5 ms 的次数仍然很多", P["orange"]),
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
y0 = title(s, "19 · 清单", "发布前照着勾一遍，能挡掉八成的抖动问题",
           "十条，都在本讲范围内，每条都能在五分钟内查完。")
checks = [("执行器类型写的是哪个？", "SingleThreaded 还是 MultiThreaded，明确写过吗"),
          ("有几个回调组？", "能说出名字和归属，还是「都用默认的」"),
          ("最长的回调有多长？", "有实测数字，还是「应该很快」"),
          ("控制回调里有 new 吗？", "包括 std::vector 的隐式扩容、std::string 拼接"),
          ("控制回调里有锁吗？", "包括 <mutex>、共享指针的引用计数热点"),
          ("控制回调里有日志吗？", "RCLCPP_INFO / std::cout / printf 都算"),
          ("有没有在回调里等服务结果？", "同步服务调用、等 future、等条件变量"),
          ("消息对象是复用的吗？", "还是每次 publish 前才 new 一个"),
          ("日志满了会怎样？", "丢新的，还是阻塞等消费"),
          ("改完之后测过 P99 吗？", "只看平均值的优化，等于没优化")]
yy = y0 + 0.12
for i, (q, hint) in enumerate(checks):
    col = i % 2
    row = i // 2
    x = M + col * 6.10
    yyy = yy + row * 0.82
    rect(s, x, yyy + 0.04, 0.16, 0.16, fill=None, line=P["line"])
    text(s, x + 0.28, yyy - 0.02, 5.6, 0.26, q, size=12.0, color=P["ink"], bold=True)
    text(s, x + 0.28, yyy + 0.26, 5.6, 0.24, hint, size=10.5, color=P["sub"])

closing(s, "十条清单里只有最后一条需要实测，其余都能靠读代码回答。", prs)

# ------------------------------------------------------------------ 24 小结
s = page(prs)
y0 = title(s, "20 · 小结", "三句话记住这一讲",
           "后面 E21 讲 tf2 与插件时会反复用到「组」这个概念。")
lines = [("一", "执行器是一个 while 循环", "它不并发执行回调，它按就绪顺序一个个执行；单线程时这是一个严格串行的队伍。"),
         ("二", "并行许可来自回调组，不是线程数", "同组 MutuallyExclusive 串行，跨组才并行；只加线程不加组，实测数字一模一样。"),
         ("三", "控制回调的时间必须可估", "不分配、不加锁、不打印、不阻塞 —— 目标不是更快，是每次一样快。")]
yy = y0 + 0.24
for tag, t, d in lines:
    text(s, M, yy, 0.6, 0.6, tag, size=30, color=P["line"], bold=True)
    text(s, M + 0.78, yy + 0.02, 10.9, 0.32, t, size=17.0, color=P["green"], bold=True)
    text(s, M + 0.78, yy + 0.42, 10.9, 0.56, d, size=12.5, color=P["sub"])
    yy += 1.28
    if tag != "三":
        hairline(s, yy - 0.22, M, CW, color=P["line2"])

text(s, M, y0 + 3.92, CW, 0.24,
     "下一讲（E21）会看到：tf2 的监听回调、插件加载、组件化容器，都要先问一句「它在哪个组」。",
     size=11.0, color=P["faint"])

closing(s, "下一讲会把「组」这个概念带进 tf2、插件和组件化容器。", prs)

# ------------------------------------------------------------------ 25 下一讲
s = page(prs)
y0 = title(s, "21 · 下一讲", "E21：tf2、插件与集成", None)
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
├── executor_lab.cpp   # 执行器三种配置
├── jitter_lab.cpp     # 四条禁忌逐项实测
└── README.md          # 编译与复现命令''', size=9.6)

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
y0 = title(s, "22 · 附录", "本讲数字怎么复现",
           "两个实验都不依赖 ROS，只要能编译 C++17。")
code(s, M, y0 + 0.16, 7.35, '''# 1) 执行器与回调组：三种配置的延迟对比
g++ -std=c++17 -O2 -pthread executor_lab.cpp -o lab
./lab

# 2) 四条禁忌：逐项加一个坏习惯，看抖动怎么变
g++ -std=c++17 -O2 -pthread jitter_lab.cpp -o jit
./jit

# 参数（想改就改文件顶部的常量）
#   慢回调 200 ms，每 250 ms 一次；控制定时器 10 ms；总时长 3 s
#   计数器：延迟 = 回调真正开始执行的时刻 − 它本该执行的时刻''', size=9.8)

text(s, 8.25, y0 + 0.14, 4.45, 0.24, "口径与边界", size=11.5, color=P["orange"],
     bold=True)
body(s, 8.25, y0 + 0.46, 4.45, [
    [("这两个实验复现的是并发语义（组互斥、定时器、线程池），"
      "不是 rclcpp 本体的日志。", {})],
    [("绝对数值随机器变化 —— 2 核、4 核、负载高低都会不同。", {})],
    [("但三行配置之间的相对关系是稳定的：加线程不变，拆组掉三个数量级。",
      {"bold": True, "color": P["green"]})],
], size=11.0, gap=8)

text(s, M, y0 + 3.10, CW, 0.24,
     "本讲不依赖 ROS 安装：实验代码用标准库线程与定时器复刻同一套语义，"
     "所以你在任何一台 Linux 上都能跑出同方向的结论。", size=10.5, color=P["faint"])

closing(s, "所有数字都能在你自己的机器上重跑一遍：方向一致，绝对值不同。", prs)

prs.save(OUT)
print("saved:", OUT, len(prs.slides.__iter__.__self__._sldIdLst))
