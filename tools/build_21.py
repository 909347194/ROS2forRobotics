# -*- coding: utf-8 -*-
"""生成 21-tf2插件与集成.pptx（E21，28 页）。

主线：前 20 讲都在「我调用别人」；这一讲开始「别人加载我」。
三个转折：坐标从哪来（tf2）、代码从哪来（pluginlib）、进程怎么装（component）。

数据说明：本环境装不了 ROS2（apt 拉 ROS 源会挂死），所以 tf2/pluginlib/component 的行为
都是接口与排错层面的陈述；唯一带数字的部分是 tools/e21_lab/intra_process_lab.cpp ——
用标准库复刻「一条大消息在进程间要搬运多少、在进程内要搬运多少」，口径写在附录页。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from decklib import _rgb

prs = new_deck()
TOTAL = 28
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "21-tf2插件与集成.pptx")
LEC = "MODULE E · ROS2 实战 · 第 4 讲 / 共 4 讲 · E21"


def box(s, x, y, w, h, txt, sub=None, fill=None, line=None, size=12.5, color=None):
    rect(s, x, y, w, h, fill=fill or P["wash"], line=line or P["line2"])
    text(s, x + 0.12, y + 0.10, w - 0.24, 0.30, txt, size=size,
         color=color or P["ink"], bold=True)
    if sub:
        text(s, x + 0.12, y + 0.42, w - 0.24, h - 0.48, sub, size=10.2, color=P["sub"])


def arrow(s, x, y, w=0.34, h=0.16, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or P["line"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def dotline(s, x1, y1, x2, y2, color=None):
    from pptx.enum.shapes import MSO_CONNECTOR
    cn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                Inches(x2), Inches(y2))
    cn.line.color.rgb = _rgb(color or P["line"])
    cn.line.width = Pt(1.0)


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 9.2, 1.0, "tf2、插件与集成", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 8.6, 0.68,
     "前二十讲都是「我调用别人」；这一讲开始，别人会来加载你。",
     size=15.0, color=P["sub"])
items = [
    ("坐标从哪来", "tf2 是一棵树，加两条时间轴 —— 断链和过期是两种完全不同的错"),
    ("代码从哪来", "pluginlib 把「类名」变成运行期字符串，写错只会在加载时炸"),
    ("进程怎么装", "组件容器决定的不是性能上限，而是崩溃半径和互斥域"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 4.6, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.4, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.35
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("4 类异常", "", "lookupTransform 会把四种失败分开报，别当成一种"),
        ("3 个文件", "", "基类 / 实现+宏 / plugin_description.xml"),
        ("1 个进程", "可选", "同容器才谈零拷贝，代价是崩溃半径变大")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.9, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i in (0, 2) else P["green"]}),
          ("  " + unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.66, 4.6, 0.60, lab, size=11.0, color=P["sub"])
text(s, kx + 0.45, 6.55, 5.0, 0.44,
     "唯一带数字的一页是零拷贝实测（tools/e21_lab），口径见附录。",
     size=9.5, color=P["faint"])

# ------------------------------------------------------------------ 02 本讲位置
s = page(prs)
y0 = title(s, "00 · 位置", "这一讲补的是「能被别人用」，不是「自己跑通」",
           "E18 写节点，E19 写长任务，E20 决定谁在跑，E21 决定谁加载你。")
for i, (tag, name, sub, state, hi) in enumerate([
        ("E18", "rclcpp 基础", "类 + create_xxx", "已完成", False),
        ("E19", "服务动作与生命周期", "长任务、可取消、四状态", "已完成", False),
        ("E20", "执行器与回调组", "多线程模型与实时性", "已完成", False),
        ("E21", "tf2 插件与集成", "坐标、插件、组件化", "本讲", True),
        ("F22", "Eigen 与机器人数学", "矩阵、李群、优化", "下一模块", False)]):
    x = M + i * 2.48
    if hi:
        rect(s, x - 0.12, y0 - 0.12, 2.40, 1.72, fill=P["wash"])
        rect(s, x - 0.12, y0 - 0.12, 0.035, 1.72, fill=P["orange"])
    text(s, x, y0 - 0.02, 2.2, 0.24, tag, size=10.0, color=P["faint"], bold=True)
    text(s, x, y0 + 0.24, 2.2, 0.28, name, size=13.0,
         color=P["ink"], bold=True)
    text(s, x, y0 + 0.58, 2.2, 0.52, sub, size=10.0, color=P["sub"])
    text(s, x, y0 + 1.22, 2.2, 0.24, state, size=10.0,
         color=P["orange"] if hi else P["teal"])

text(s, M, y0 + 1.86, 6.0, 0.24, "前二十讲的代码有一个共同点", size=11.5,
     color=P["orange"], bold=True)
body(s, M, y0 + 2.16, 5.9, [
    [("你自己 new、自己 spin、自己决定顺序。别人只消费你的话题。", {})],
    [("这一讲开始反过来：**你的类别人的进程里跑**，"
      "你的坐标别人的代价地图在用，你的节点可能和别人的节点挤在同一个容器里。",
      {"color": P["orange"], "bold": True})],
], size=13.0, gap=10)

text(s, 7.0, y0 + 1.86, 5.35, 0.24, "这一讲结束时你应该能回答", size=11.5,
     color=P["green"], bold=True)
body(s, 7.0, y0 + 2.18, 5.35, [
    [("1. 我的坐标链断在哪一环，用什么命令能一眼看出来？", {})],
    [("2. 我的插件为什么加载失败 —— 名字、路径、还是基类？", {})],
    [("3. 哪两个节点值得塞进一个进程，哪个绝对不能？", {})],
], size=11.5, gap=9)
closing(s, "写出来、跑长任务、按时执行、被生态加载 —— 模块 E 的四步。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 三个现场
s = page(prs)
y0 = title(s, "01 · 现场", "三个报错，分别来自坐标、名字和进程",
           "都能编译通过，都在运行期才出声，而且声音都很含糊。")
cases = [("rviz 里机器人在空中飘",
          "日志刷「Lookup would require extrapolation into the future」—— "
          "用 now() 去查，可最新变换还停在几十毫秒前，等于要一个还没发生的变换。", P["orange"]),
         ("Failed to load library",
          "换了控制器插件，Nav2 起不来。名字少一个 lib，或 xml 没被 export，"
          "报错都长这样。", P["blue"]),
         ("三个节点塞进容器后变慢了",
          "单飞时都好的节点，装进一个进程反而更抖 —— "
          "回调组是共享的，谁在等谁全变了。", P["teal"])]
for i, (t, d, c) in enumerate(cases):
    x = M + i * 4.05
    rect(s, x, y0 + 0.12, 0.035, 1.28, fill=c)
    text(s, x + 0.20, y0 + 0.10, 3.66, 0.30, t, size=14.0, color=P["ink"], bold=True)
    text(s, x + 0.20, y0 + 0.48, 3.60, 0.86, d, size=11.2, color=P["sub"])

quote(s, M, y0 + 1.62, CW, 0.86,
      [("三件事的共同点：**都不是你的算法错，而是你的名字或时间戳没对上别人的约定**。",
        {})], size=12.5)

text(s, M, y0 + 2.68, CW, 0.24, "这一讲的三个问题，按顺序问", size=11.5,
     color=P["orange"], bold=True)
qs = [("我的点在哪个坐标系", "tf2：一棵树 + 两条时间轴；断链与过期是两种错"),
      ("我的类怎么被找到", "pluginlib：类名是字符串，xml 是清单，dlopen 是动作"),
      ("我的进程和谁共享", "component：省一次拷贝，赌一次崩溃")]
yy = y0 + 3.00
for i, (q, a) in enumerate(qs, 1):
    text(s, M, yy, 0.4, 0.26, str(i).zfill(2), size=10.5, color=P["orange"], bold=True)
    text(s, M + 0.44, yy - 0.02, 4.3, 0.26, q, size=13.0, color=P["ink"], bold=True)
    text(s, M + 4.90, yy, 7.1, 0.26, a, size=11.5, color=P["sub"])
    yy += 0.62
    if i < 3:
        hairline(s, yy - 0.16, M, CW, color=P["line2"])
closing(s, "名字和坐标系都是「约定」；这一讲就是把约定一条条摊开。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 分区一
s = section(prs, "01", "坐标从哪来：tf2", [
    ("一棵树", "每帧一个父节点；查询要有一条从 target 到 source 的路径"),
    ("两条时间轴", "Buffer 只存最近十秒；过期与不存在是两种不同的错"),
    ("一个规矩", "时间戳永远用消息自带的 stamp，不用 now()"),
], lecture="PART 01 · E21")
closing(s, "tf2 的坑几乎全在两个地方：用错了 stamp，或者链断在中间。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 tf2 是什么
s = page(prs)
y0 = title(s, "02 · 机制", "tf2 是一棵树，加上两条时间轴",
           "树回答「谁相对谁」，时间轴回答「什么时候的谁相对谁」。")
text(s, M, y0 + 0.10, 5.5, 0.24, "一棵树：每帧只有一个父节点", size=11.5,
     color=P["orange"], bold=True)
# 画树
box(s, M + 0.9, y0 + 0.46, 1.30, 0.52, "map")
box(s, M + 0.9, y0 + 1.22, 1.30, 0.52, "odom", fill=P["bg"])
box(s, M + 0.9, y0 + 1.98, 1.30, 0.52, "base_link", fill=P["bg"])
box(s, M + 0.28, y0 + 2.74, 1.10, 0.52, "laser", fill=P["bg"])
box(s, M + 1.98, y0 + 2.74, 1.10, 0.52, "imu", fill=P["bg"])
for xx in (1.55,):
    dotline(s, M + xx, y0 + 0.98, M + xx, y0 + 1.22)
    dotline(s, M + xx, y0 + 1.74, M + xx, y0 + 1.98)
dotline(s, M + 1.30, y0 + 2.24, M + 0.80, y0 + 2.74)
dotline(s, M + 1.80, y0 + 2.24, M + 2.53, y0 + 2.74)
text(s, M + 2.42, y0 + 0.56, 1.9, 0.24, "AMCL / SLAM 发", size=9.5, color=P["faint"])
text(s, M + 2.42, y0 + 1.32, 1.9, 0.24, "轮式里程计发", size=9.5, color=P["faint"])
text(s, M + 2.42, y0 + 2.08, 1.9, 0.24, "URDF 静态", size=9.5, color=P["faint"])

body(s, M, y0 + 3.32, 5.75, [
    [("每个 frame 只有一个 parent —— URDF 里多个 joint 都挂 base_link，但每个 child 只出现一次。", {})],
    [("要问「laser 的点在 map 里在哪」，tf2 把四段乘起来；**任何一条边缺了就是 ConnectivityException**。",
      {"bold": True})],
], size=10.5, gap=8)

# 右：两条时间轴
text(s, 6.75, y0 + 0.10, 5.6, 0.24, "两条时间轴：Buffer 只记得最近一段", size=11.5,
     color=P["green"], bold=True)
code(s, 6.75, y0 + 0.42, 5.60, '''// 两个对象，都要做成成员
tf_buffer_ = std::make_shared<tf2_ros::Buffer>(
    this->get_clock());              // 默认缓存 10 s
tf_listener_ = std::make_shared<
    tf2_ros::TransformListener>(*tf_buffer_);
// Listener 后台订阅 /tf 与 /tf_static，
// 自己往 Buffer 里塞；你不用手动喂
// 改缓存窗口：Buffer(clock, Duration(10, 0))''',
     size=8.8, line_pt=11.8)

body(s, 6.75, y0 + 2.32, 5.60, [
    [("默认缓存 10 秒：**查 11 秒前的变换，数据早被扔了**，报 ExtrapolationException；"
      "查 0.5 秒后的变换，还没发生，报同一个异常的另一半。", {})],
    [("所以「查不到」有两个完全不同的原因：链断了（Connectivity），"
      "或者这一刻不在 Buffer 的窗口里（Extrapolation）。", {"bold": True})],
    [("查错先分这两类 —— 一类改拓扑，一类改时间戳，改法完全不通用。",
      {"color": P["faint"]})],
], size=11.0, gap=8)
closing(s, "先把异常分成「链断了」和「时间不对」，后面的排查才有意义。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 lookup 的三种时间
s = page(prs)
y0 = title(s, "03 · 时机", "lookupTransform 的第三个参数，决定你在问哪一刻",
           "同一个函数，传 0 表示「最新」，传 stamp 表示「那一刻」，传 timeout 表示「等一等」。")
table(s, M, y0 + 0.12, 8.30, [2.10, 2.60, 3.60],
      [["传什么", "含义", "什么时候用"],
       ["tf2::TimePointZero\n（或 rclcpp::Time(0)）", "最新可用的一帧，不做时间插值",
        "只关心「现在大概在哪」：可视化、粗定位"],
       ["消息自带的 stamp", "那一刻的变换，Buffer 里插值补出来",
        "处理传感器数据：点云、扫描、检测结果"],
       ["stamp + timeout", "最多等到 timeout，等到就返回，等到就抛",
        "必须拿到才往下走：代价地图更新、控制前查位姿"]],
      size=10.5, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

text(s, 9.20, y0 + 0.10, 3.25, 0.24, "最贵的那个坑", size=11.5, color=P["orange"],
     bold=True)
body(s, 9.20, y0 + 0.42, 3.25, [
    [("拿 now() 去查一帧 80 ms 前的点云，等于问「现在 laser 在哪」却拿着过去的数 —— "
      "tf2 会拒绝：查未来是 extrapolation。", {})],
    [("**时间戳必须是消息里那个 stamp**，一路传下去，不要在中间换。", {"bold": True})],
], size=10.5, gap=8)

code(s, M, y0 + 2.94, 8.30, '''void on_scan(const LaserScan& msg) {
  // 对：用消息自己的时间
  auto tf = tf_buffer_->lookupTransform(
      "map", msg.header.frame_id, msg.header.stamp,
      rclcpp::Duration::from_seconds(0.05));
  // 错：now() 拿到的是「处理时刻」，点云是「采集时刻」
  auto bad = tf_buffer_->lookupTransform("map",
      msg.header.frame_id, now());
}''', size=9.2, line_pt=12.4, highlight={3, 6})
closing(s, "「查未来」这个报错，99% 是因为把 stamp 换成了 now()。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 链怎么建
s = page(prs)
y0 = title(s, "04 · 链路", "移动机器人上，坐标链只有四段，但每段都有人负责",
           "map→odom 谁发、odom→base_link 谁发、base_link→laser 谁发，答不上来就会断。")
rows = [("map → odom", "定位（AMCL / SLAM / 你的重定位节点）", "不 PID 也不订阅，只发布",
         "没发：树上没有这条边，全局代价地图空"),
        ("odom → base_link", "轮式里程计 / IMU 融合", "连续、会漂，但不跳",
         "没发：map→base_link 整条断，rviz 里机器人消失"),
        ("base_link → laser", "URDF 里的 fixed joint", "静态，随 robot_state_publisher 走",
         "写错 joint origin：点云整体偏，但不报错"),
        ("base_link → imu", "同上", "静态", "同上")]
table(s, M, y0 + 0.14, CW, [2.05, 3.55, 3.30, 3.18],
      [["边", "谁负责发", "特性", "不发会怎样"]] + [[a, b, c, d] for a, b, c, d in rows],
      size=10.5, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

text(s, M, y0 + 3.30, 6.4, 0.24, "静态变换怎么发（一条命令就够）", size=11.0,
     color=P["orange"], bold=True)
code(s, M, y0 + 3.62, 6.40, '''ros2 run tf2_ros static_transform_publisher \\
  --x 0.12 --y 0 --z 0.20 \\
  --roll 0 --pitch 0 --yaw 0 \\
  --frame-id base_link --child-frame-id laser''', size=9.0, line_pt=12.0)

text(s, 7.20, y0 + 3.28, 5.20, 0.44,
     "静态变换发到 /tf_static（latched），只发一次，后加入的节点也能拿到。"
     "URDF 里的 fixed joint 由 robot_state_publisher 自动发 —— 别两条路都发。",
     size=10.5, color=P["sub"])
closing(s, "链上每段都要有人发；答不出「谁发」的那一段，就是你会断的地方。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 排错命令
s = page(prs)
y0 = title(s, "05 · 排错", "四条命令，能定位九成的 tf 问题",
           "先看树在不在，再看有没有那条边，最后看那个时刻的数据在不在。")
table(s, M, y0 + 0.12, CW, [3.30, 4.55, 4.17],
      [["命令", "它回答什么", "典型输出读法"],
       ["ros2 run tf2_ros tf2_echo map laser", "这条链现在通不通、够不够快",
        "一直刷 At time ... 就是好的；刷 Exception 就是断或过期"],
       ["ros2 run tf2_ros tf2_monitor", "每条边的频率与延迟",
        "某条边 0 Hz → 没人发；延迟几百 ms → 有人排队"],
       ["ros2 run tf2_ros view_frames", "整棵树长什么样（存成 frames.pdf）",
        "一眼看出 parent 挂错、子树悬空"],
       ["ros2 topic echo /tf --once", "这一秒里到底发了什么",
        "只有 odom→base_link、没有 map→odom，就是定位没起"]],
      size=10.5, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
      mono_cols=(0,))

quote(s, M, y0 + 3.02, CW, 0.72,
      [("顺序不要乱：**先 view_frames 看树**（拓扑问题），**再 tf2_monitor 看频率**（发布问题），"
        "**最后 tf2_echo 看时间**（stamp 问题）。", {})], size=12.0)

text(s, M, y0 + 3.94, CW, 0.24,
     "三者互斥：树断了不会有频率问题，没人发不会有 stamp 问题 —— 所以按这个顺序查，每步都能排除一大片。",
     size=10.5, color=P["faint"])
closing(s, "拓扑 → 频率 → 时间戳，三步顺序查，别一上来就猜算法。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 message_filters
s = page(prs)
y0 = title(s, "06 · 同步", "两路数据要一起用，就得先对齐时间",
           "激光和里程计各有各的 stamp，差 80 ms 融出来的就是歪的点云。")
code(s, M, y0 + 0.12, 7.20, '''// 两个订阅包成 message_filters，再交给同步器
message_filters::Subscriber<sensor_msgs::msg::LaserScan>
    scan_sub(node, "/scan");
message_filters::Subscriber<nav_msgs::msg::Odometry>
    odom_sub(node, "/odom");

using Sync = message_filters::sync_policies::ApproximateTime<
    sensor_msgs::msg::LaserScan, nav_msgs::msg::Odometry>;
message_filters::Synchronizer<Sync>
    sync(Sync(10), scan_sub, odom_sub);
// 差超过 50 ms 的就不配成对，回调不触发
sync.setMaxIntervalDuration(rclcpp::Duration::from_seconds(0.05));
sync.registerCallback(&on_pair);''', size=9.2, line_pt=12.4, highlight={12})

text(s, 7.95, y0 + 0.10, 4.75, 0.24, "两种策略，选错的表现不一样", size=11.5,
     color=P["orange"], bold=True)
body(s, 7.95, y0 + 0.42, 4.75, [
    [("**ApproximateTime**：允许差一点，取最近邻；绝大多数传感器融合用它。", {})],
    [("**ExactTime**：stamp 必须完全相等。两路独立时钟基本永远配不上。", {})],
    [("配不上的症状是「回调根本没进来」—— 不是数据不对，是压根没触发。"
      "先把 slop 放宽到 0.2 s 试试，能触发就说明是时间差问题。", {"color": P["faint"]})],
], size=10.5, gap=9)

body(s, M, y0 + 2.96, CW, [
    [("还有一个更隐蔽的错：配上了，但配的是「差 45 ms 的一对」。"
      "**队列越长、slop 越宽，配错的风险越大** —— 参数不是越大越保险，是越大越松弛。", {"bold": True})],
    [("判断标准很硬：真正同步的两路，slop 收到 10 ms 内仍能触发；收不住就是本来就没对齐。", {"color": P["sub"]})],
], size=11.0, gap=8)
closing(s, "同步器的参数决定「配不上」还是「配错」；两个都不是好消息，要选可控的那个。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 分区二
s = section(prs, "02", "代码从哪来：pluginlib", [
    ("三个文件", "抽象基类、实现类加注册宏、plugin_description.xml"),
    ("一个字符串", "类名是运行期字符串；写错不报编译错，只在加载时炸"),
    ("一条链", "参数 → 名字 → xml → .so → 实例，任何一环错都长同一个报错"),
], lecture="PART 02 · E21")
closing(s, "插件的意义不是「解耦」，是「不改你的代码就能换我的实现」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 三件套
s = page(prs)
y0 = title(s, "07 · 骨架", "一个 Nav2 插件由三样东西组成，缺一样就加载不了",
           "基类定接口，实现类加宏，xml 写清单 —— package.xml 负责把清单交出去。")
parts = [("① 抽象基类", "nav2_core::Controller",
          "别人的包提供，你只继承。它规定 configure / activate / setPlan / computeVelocityCommands 的签名。",
          P["green"]),
         ("② 实现类 + 注册宏", "my_controller.hpp / .cpp",
          "继承基类，覆盖那几个虚函数，最后一行写 PLUGINLIB_EXPORT_CLASS。"
          "这一行是「把类登记到全局表」，不是注释。", P["orange"]),
         ("③ 清单与出口", "controller_plugins.xml + package.xml",
          "xml 写「哪个 .so 里有哪个类、基类是谁」；package.xml 的 <export> 把 xml 交给 ament 索引。",
          P["blue"])]
yy = y0 + 0.10
for t, f, d, c in parts:
    rect(s, M, yy + 0.02, 0.035, 0.94, fill=c)
    text(s, M + 0.18, yy - 0.02, 3.6, 0.28, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 3.80, yy, 2.6, 0.26, f, size=10.5, color=c)
    text(s, M + 0.18, yy + 0.32, 7.4, 0.62, d, size=10.8, color=P["sub"])
    yy += 1.14

text(s, 8.30, y0 + 0.10, 4.40, 0.24, "package.xml 的那一行", size=11.0,
     color=P["orange"], bold=True)
code(s, 8.30, y0 + 0.42, 4.35, '''<export>
  <nav2_core
    plugin="${prefix}/controller_plugins.xml"/>
</export>
<!-- 标签名 = 基类所属的包名
     ament 靠它把你的 xml 收进索引 -->
<!-- 忘了这一行：pluginlib 找不到清单
     报错是「cannot find plugin」，不是「文件不存在」 -->''', size=8.6, line_pt=11.6)

body(s, 8.30, y0 + 2.68, 4.35, [
    [("三个文件里，最容易漏的是 package.xml 那一行 —— 它不参与编译，也不影响你单独运行。", {})],
    [("只在**被别人的 ClassLoader 加载**时才需要，所以「我本地好好的」和「Nav2 起不来」可以同时成立。",
      {"bold": True})],
], size=10.2, gap=8)
closing(s, "基类、实现、清单 —— 三样齐了才叫插件；少一样就只是个类。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 宏做了什么
s = page(prs)
y0 = title(s, "08 · 宏", "那一行宏，把「类型」变成「一个可以被查名字的条目」",
           "编译期登记，运行期按名字查 —— 这也是为什么名字写错只在加载时才知道。")
code(s, M, y0 + 0.12, 7.20, '''// my_controller.cpp 的最后一行
#include <pluginlib/class_list_macros.hpp>
PLUGINLIB_EXPORT_CLASS(my_ns::MyController, nav2_core::Controller)

// 展开后大致等价于：在这个编译单元里放一个静态注册对象，
// 它登记一条记录：{ 库名, 类名 "my_ns/MyController", 基类名 }。
// 链接进 libmy_controller.so 之后，这个对象随 dlopen 一起被加载。''',
     size=9.2, line_pt=12.6, highlight={3})

text(s, 7.95, y0 + 0.10, 4.75, 0.24, "为什么错的是运行期，不是编译期", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.95, y0 + 0.42, 4.75, [
    [("宏里的类型是 C++ 类型，编译器会检查；但**字符串名字是「参数里写的那个」**，"
      "两边对不上只有查表时才发现。", {})],
    [("所以同一个包能出现：编译通过、ros2 run 正常、被 Nav2 加载时找不到。", {"color": P["faint"]})],
], size=10.5, gap=9)

text(s, M, y0 + 2.38, CW, 0.24, "名字对不上的三种写法（都只会得到一个 PluginlibException）", size=11.0,
     color=P["green"], bold=True)
table(s, M, y0 + 2.70, CW, [4.20, 4.10, 3.72],
      [["宏里写的", "参数里写的", "结果"],
       ["my_ns::MyController", "my_ns/MyController", "对 —— 命名空间用 :: ，参数里用 /"],
       ["my_ns::MyController", "my_ns::MyController", "错 —— 参数要斜杠，不要双冒号"],
       ["（忘了写宏）", "my_ns/MyController", "错 —— 表里没有这一条"]],
      size=10.5, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
      mono_cols=(0, 1))
closing(s, "宏保证「类型对」，参数保证「名字对」；这两件事永远分开检查。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 xml 字段
s = page(prs)
y0 = title(s, "09 · 清单", "plugin_description.xml 的每个字段，都对应加载链上的一步",
           "library 找文件，class name 找名字，base_class_type 校验血缘。")
code(s, M, y0 + 0.12, 7.30, '''<library path="lib/libmy_controller">
  <!-- path: 相对 install/lib，不要写 .so 后缀 -->
  <class name="my_ns/MyController"
         type="my_ns::MyController"
         base_class_type="nav2_core::Controller">
    <description>我的覆盖控制器</description>
  </class>
</library>''', size=9.0, line_pt=12.2, highlight={1, 3, 5})

text(s, 8.05, y0 + 0.10, 4.65, 0.24, "字段与失败原因的对应", size=11.0,
     color=P["orange"], bold=True)
table(s, 8.05, y0 + 0.42, 4.60, [1.55, 3.00],
      [["字段", "写错的后果"],
       ["path", "少了 lib / 多了 .so → dlopen 失败"],
       ["name", "与宏不一致 → 表里查不到"],
       ["type", "与类实际全名不一致 → createInstance 失败"],
       ["base_class_type", "与 ClassLoader 的基类不同 → 血缘校验不过"]],
      size=10.0, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT],
      mono_cols=(0,))

text(s, M, y0 + 2.36, 7.30, 0.24,
     "一个 .so 里可以有多个 <class> —— 这就是「同一份代码，两份配置」的来源（13 页会用到）。",
     size=10.5, color=P["faint"])

text(s, M, y0 + 2.78, 7.30, 0.24, "最常见的两种写错（编译期都看不出来）", size=10.5,
     color=P["orange"], bold=True)
code(s, M, y0 + 3.06, 7.30, '''<!-- 错 1：带了 .so 后缀 —— path 要的是库名，不是文件名 -->
<library path="lib/libmy_controller.so">
<!-- 错 2：name 用双冒号 —— 这个字段是参数名，必须用 / -->
<class name="my_ns::MyController" type="my_ns::MyController" ...>''',
     size=9.0, line_pt=12.2)
closing(s, "清单的四个字段，正好对应加载链的四个失败点。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 加载链
s = page(prs)
y0 = title(s, "10 · 加载链", "从参数里一个名字，到一个活着的对象，中间有六步",
           "每一步失败都报 PluginlibException，但日志里的关键词不同。")
steps = ["参数\nFollowPath.plugin", "ClassLoader\n构造（读 xml）", "resolve\n到 library",
         "dlopen\nlibxxx.so", "查表\n类名 → 构造", "configure\n拿到 TF 与代价地图"]
w, gap = 1.86, 0.30
for i, t in enumerate(steps):
    x = M + i * (w + gap)
    rect(s, x, y0 + 0.16, w, 0.86, fill=P["wash"] if i % 2 == 0 else P["bg"],
         line=P["line2"])
    text(s, x + 0.10, y0 + 0.26, w - 0.20, 0.66, t, size=10.2, color=P["ink"],
         bold=True, align=PP_ALIGN.CENTER)
    if i < 5:
        arrow(s, x + w + 0.04, y0 + 0.52, 0.22, 0.14, color=P["line"])

text(s, M, y0 + 1.18, CW, 0.24, "失败在第几步，日志里能看出来", size=11.0,
     color=P["orange"], bold=True)
fails = [("第 2·3 步", "cannot find plugin / not found in the index",
          "xml 没被 package.xml export，或者包没 source"),
         ("第 4 步", "Failed to load library",
          "path 写错、包没装、依赖 .so 找不到（ldd 查）"),
         ("第 5 步", "class ... not found in library",
          "name 与宏不一致，或宏那一行被 #ifdef 掉了"),
         ("第 6 步", "pluginlib::PluginlibException: ... base class",
          "base_class_type 与基类不同，血缘校验不过")]
yy = y0 + 1.50
for a, b, c in fails:
    text(s, M, yy, 0.9, 0.24, a, size=10.0, color=P["orange"], bold=True)
    text(s, M + 0.95, yy, 4.6, 0.24, b, size=10.2, color=P["ink"])
    text(s, M + 5.70, yy, 6.4, 0.24, c, size=10.2, color=P["sub"])
    yy += 0.44
    if a != "第 6 步":
        hairline(s, yy - 0.14, M, CW, color=P["line2"])

code(s, M, y0 + 3.40, 7.30, '''// 自己查一遍，比等 Nav2 报错快
nm -D --defined-only install/lib/libmy_controller.so | grep -i plugin
ros2 pkg prefix my_controller_pkg      # 确认 xml 与 .so 装到了哪
grep -rn "class name" install/share/my_controller_pkg/''', size=8.8, line_pt=11.6)
text(s, 8.05, y0 + 3.38, 4.65, 0.70,
     "先确认「文件在不在」，再确认「名字对不对」，最后才怀疑 Nav2 的配置。",
     size=10.5, color=P["sub"])
closing(s, "六步链路，四类报错；报错关键词就是你在第几步。", prs, total=TOTAL)

# ------------------------------------------------------------------ 15 四种原因排错
s = page(prs)
y0 = title(s, "11 · 排错", "Failed to load library：四种原因，四种改法",
           "同一个报错背后，可能是路径、依赖、ABI、或者根本没装。")
table(s, M, y0 + 0.12, CW, [2.30, 4.60, 5.12],
      [["原因", "怎么确认", "怎么改"],
       ["path 少了 lib 或多写 .so",
        "登记时 ros2 run tf2_ros ...? 不行：用 ls install/lib | grep -i my 看真实文件名",
        "把 path 改成 lib/libmy_controller（不带 .so）"],
       ["xml 没被 export",
        "grep -A2 export install/share/<pkg>/package.xml",
        "在 package.xml 加 <nav2_core plugin=\"${prefix}/...xml\"/> 并重装"],
       ["依赖库找不到（ABI 断）",
        "ldd install/lib/libmy_controller.so | grep \"not found\"",
        "补 package.xml 的 <depend>，或 source 上游工作空间"],
       ["包根本没装到",
        "ros2 pkg prefix my_pkg 报 unknown package",
        "colcon build 后重新 source，确认 install/ 下有那个包"]],
      size=10.2, row_h=0.72,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

quote(s, M, y0 + 3.54, CW, 0.72,
      [("排错的顺序和加载链一致：**先看文件在不在（ls / ldd）**，再看清单在不在（grep export），"
        "最后才看名字对不对（nm / grep class name）。", {})], size=12.0)
closing(s, "报错只有一句话，但它对应六步链路里的四步 —— 用命令把范围压小。", prs, total=TOTAL)

# ------------------------------------------------------------------ 16 控制器接口
s = page(prs)
y0 = title(s, "12 · 接口", "写一个 Nav2 控制器，实际要填的是五个钩子",
           "前四个是生命周期（E19 讲过），只有 computeVelocityCommands 是真算法。")
hooks = [("configure / activate / deactivate / cleanup", "生命周期：拿节点、TF、代价地图；起停时被调",
          "在 configure 里拿 tf_ 与 costmap_ros_，别在构造函数里拿"),
         ("setPlan(const nav_msgs::msg::Path&)", "每来一条新路径调一次",
          "存成成员，不要每拍重新解析"),
         ("computeVelocityCommands(...)", "控制拍（20 Hz）调一次，要返回 TwistStamped",
          "**这里不许分配、不许等锁**（E20 的两条硬约束）"),
         ("（可选）reset / 自定义恢复", "恢复行为触发时调用", "清理内部状态即可")]
yy = y0 + 0.10
for t, d, note in hooks:
    text(s, M, yy, 5.6, 0.26, t, size=11.0, color=P["green"], bold=True)
    text(s, M, yy + 0.28, 5.7, 0.24, d, size=10.5, color=P["sub"])
    text(s, M + 6.20, yy + 0.14, 5.85, 0.44, note, size=10.2, color=P["faint"])
    yy += 0.80
    if t.startswith("configure") is False:
        hairline(s, yy - 0.20, M, CW, color=P["line2"])

code(s, M, y0 + 3.24, 7.30, '''geometry_msgs::msg::TwistStamped
MyController::computeVelocityCommands(const PoseStamped&, const Twist&,
                                      GoalChecker*, bool) {
  // 1) 只用成员：cmd_ / err_ 在 configure 里建好
  // 2) 查位姿用 TF，时间戳用 pose.header.stamp
  // 3) 返回 TwistStamped，stamp 也必须是这一拍的时间
  return cmd_;
}''', size=8.8, line_pt=11.2)
text(s, 8.05, y0 + 3.20, 4.65, 0.80,
     "把这一页和第 20 讲的「控制回调」对上：Nav2 的控制器服务器就是一个 20 Hz 的控制回调，"
     "你的插件跑在里面。", size=10.5, color=P["sub"])
closing(s, "插件的算法部分只有一个函数；其余四个钩子都是在「准备好环境」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 17 验收：换插件只改参数
s = page(prs)
y0 = title(s, "13 · 验收", "插件成立的标志：换实现只改一个参数，不改代码",
           "同一次编译产物，两份参数文件 —— 这就是把「选算法」从代码里搬到了配置里。")
text(s, M, y0 + 0.10, 6.10, 0.24, "同一个 .so，两份参数", size=11.0,
     color=P["orange"], bold=True)
code(s, M, y0 + 0.42, 6.10, '''# params_a.yaml：用我的实现
controller_server:
  ros__parameters:
    controller_plugins: ["FollowPath"]
    FollowPath:
      plugin: "my_ns/MyController"

# params_b.yaml：换成官方 DWB，其余完全不动
controller_server:
  ros__parameters:
    controller_plugins: ["FollowPath"]
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"''', size=8.8, line_pt=11.8, highlight={1, 8})

text(s, 7.00, y0 + 0.10, 5.35, 0.24, "这句话具体换掉了什么", size=11.0,
     color=P["green"], bold=True)
table(s, 7.00, y0 + 0.42, 5.35, [1.85, 3.40],
      [["不需要改", "需要改"],
       ["控制器服务器源码", "plugin 名字"],
       ["你的代价地图配置", "（可选）该插件的私有参数"],
       ["launch 文件结构", "——"],
       ["编译依赖方向", "——"]],
      size=10.0, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])

text(s, M, y0 + 3.30, CW, 0.24, "这条性质在本项目里直接换成三件事", size=11.0,
     color=P["orange"], bold=True)
three = [("能做 A/B", "同一台机器、同一张地图、同一个 .so，只换 plugin 参数 —— 差异只来自算法"),
         ("能对比第三方", "官方 DWB、Regulated Pure Pursuit、你自己的覆盖控制器，可以挂在同一个控制器服务器下跑"),
         ("能交付配置", "用户装包之后改 yaml 就能换行为，不需要重新编译你的代码")]
yy = y0 + 3.62
for a, b in three:
    rect(s, M, yy + 0.03, 0.035, 0.20, fill=P["teal"])
    text(s, M + 0.18, yy - 0.04, 2.2, 0.26, a, size=10.8, color=P["ink"], bold=True)
    text(s, M + 2.30, yy - 0.02, 9.5, 0.26, b, size=10.5, color=P["sub"])
    yy += 0.44
closing(s, "插件好不好，看它把多少决策留在了参数里，而不是代码里。", prs, total=TOTAL)

# ------------------------------------------------------------------ 18 分区三
s = section(prs, "03", "进程怎么装：component", [
    ("一个容器", "component_container 里装多个节点，节点成了可以 load/unload 的类"),
    ("三个条件", "同容器、都开 intra-process、发布端也开，才谈零拷贝"),
    ("一次赌博", "省掉的是拷贝，押上的是崩溃半径与互斥域"),
], lecture="PART 03 · E21")
closing(s, "组件化不是「更快的默认」；它是一个有代价的选择。", prs, total=TOTAL)

# ------------------------------------------------------------------ 19 组件化机制
s = page(prs)
y0 = title(s, "14 · 机制", "节点从「一个可执行文件」变成「一个可加载的类」",
           "container 是一个空进程，节点是往里头加的东西 —— 加哪些、加几个，运行期决定。")
code(s, M, y0 + 0.12, 7.10, '''# CMakeLists.txt：把节点注册成组件
add_library(sweeper_nodes SHARED src/planner_node.cpp)
rclcpp_components_register_nodes(sweeper_nodes "sweeper::PlannerNode")

# 一个空容器
ros2 run rclcpp_components component_container

# 往里装（也可以写进 launch，见下一行）
ros2 component load /ComponentManager sweeper_nodes sweeper::PlannerNode
ros2 component list          # 看容器里现在装了什么''', size=8.8, line_pt=11.8, highlight={5, 9})

text(s, 7.85, y0 + 0.10, 4.85, 0.24, "进程边界变了，什么跟着变了", size=11.0,
     color=P["orange"], bold=True)
table(s, 7.85, y0 + 0.42, 4.80, [2.35, 2.45],
      [["维度", "装进容器之后"],
       ["崩溃", "一个节点崩，整个容器全崩"],
       ["回调组", "同容器内共享执行器，串行关系变了"],
       ["拷贝", "同容器才可能零拷贝（下一节）"],
       ["调试", "ros2 node list 看得见，ps 看不见"],
       ["资源限额", "没法单独限制某个节点"]],
      size=9.8, row_h=0.46,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])

body(s, M, y0 + 3.10, 7.10, [
    [("组件化的真正好处不是「跑得快」，是**一套代码两种部署**："
      "联调时全装一个容器（好看日志、好调试），上线时按崩溃边界拆回多进程。", {"bold": True})],
], size=11.0, gap=6)
closing(s, "先问「我要不要共享进程」，再问「要不要省拷贝」—— 顺序反了会白忙。", prs, total=TOTAL)

# ------------------------------------------------------------------ 20 零拷贝
s = page(prs)
y0 = title(s, "15 · 零拷贝", "省掉的是「搬一遍」，不是「算一遍」",
           "进程内省下序列化与反序列化；进程间那两趟内存拷贝，才是它真正省掉的东西。")
table(s, M, y0 + 0.12, 7.55, [1.30, 1.95, 1.60, 1.35, 1.35],
      [["消息大小", "进程间（序列+反序列）", "进程内（移交）", "占 10 Hz", "占 30 Hz"],
       ["64 KB", "0.007 ms", "0.0000 ms", "0.0%", "0.0%"],
       ["512 KB", "0.048 ms", "0.0002 ms", "0.0%", "0.1%"],
       ["2 MB", "1.56 ms", "0.0002 ms", "1.6%", "4.7%"],
       ["8 MB", "6.43 ms", "0.0003 ms", "6.4%", "19.3%"]],
      size=10.2, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT])

text(s, M, y0 + 2.86, 7.55, 0.52,
     "口径：标准库等价实验（tools/e21_lab），2 核 Linux，每种消息 200 次取中位、三次运行波动 < 1%；"
     "「进程间」= 组包拷贝 + 解析拷贝两趟 memcpy，不含 DDS 内核路径。"
     "「进程内」是一次 shared_ptr 移交（引用计数加减），低于计时精度，故只到 0.0002 ms 量级。",
     size=9.0, color=P["faint"])

quote(s, M, y0 + 3.52, CW, 0.86,
      [("2 MB 的深度点云 @30 Hz 省 4.7% 的周期，8 MB @30 Hz 省 19% —— 这时候才值得上容器；"
        "而一张 28 KB 的栅格地图，省下来的不到 0.01 ms，**为它开容器只是给自己加风险**。",
        {})], size=11.5)

text(s, 8.30, y0 + 0.12, 4.40, 0.24, "三个条件，缺一个就没零拷贝", size=11.0,
     color=P["orange"], bold=True)
cond = [("① 同一容器", "跨进程怎么写都省不了"),
        ("② 两端都开 use_intra_process_comms", "只开一端，另一端还走 DDS"),
        ("③ 发布端用 unique_ptr 移交", "publish(std::move(msg))；传左值就退化成拷贝")]
yy = y0 + 0.46
for t, d in cond:
    text(s, 8.30, yy, 4.40, 0.24, t, size=10.2, color=P["ink"], bold=True)
    text(s, 8.30, yy + 0.24, 4.40, 0.40, d, size=9.6, color=P["sub"])
    yy += 0.78
closing(s, "零拷贝的价值只在大消息、高频、同进程三者同时成立时出现。", prs, total=TOTAL)

# ------------------------------------------------------------------ 21 代价
s = page(prs)
y0 = title(s, "16 · 代价", "合进程省一次拷贝，但你要接受三件事",
           "崩溃半径、互斥域、调试方式 —— 三样都会变，而三样都在 E20 里出现过。")
costs = [("崩溃半径变成「全容器」",
          "一个节点段错误，同容器的规划、桥接、可视化一起死。"
          "Nav2 把关键节点拆进程，就是这个原因。", P["orange"]),
         ("互斥域变成「共享执行器」",
          "同容器的节点默认都挂在同一个执行器上。E20 的结论直接搬过来："
          "**没分组就等于串行**，装进容器之后更容易撞上。", P["green"]),
         ("调试方式变了",
          "ps 只看见一个进程；看节点靠 ros2 node list / component list，"
          "崩溃看容器日志，不是某个节点的日志。", P["blue"])]
yy = y0 + 0.10
for t, d, c in costs:
    rect(s, M, yy + 0.02, 0.035, 0.66, fill=c)
    text(s, M + 0.18, yy - 0.02, 6.9, 0.28, t, size=13.0, color=P["ink"], bold=True)
    text(s, M + 0.18, yy + 0.30, 6.70, 0.48, d, size=10.5, color=P["sub"])
    yy += 1.26

text(s, 7.85, y0 + 0.10, 4.85, 0.24, "同容器必须做的一件事", size=11.0,
     color=P["orange"], bold=True)
code(s, 7.85, y0 + 0.42, 4.80, '''// 每个 ComposableNode 都能指定自己的
// extra_arguments，包括 remap 与参数
ComposableNode(
  package="sweeper_nodes",
  plugin="sweeper::PlannerNode",
  name="planner",
  extra_arguments=[{"use_intra_process_comms": True}]
)''', size=8.4, line_pt=11.4)

body(s, 7.85, y0 + 2.44, 4.80, [
    [("同一个容器里的节点，参数名不能撞 —— 撞了就是最后加载的那个赢，而且不报错。", {})],
    [("所以容器内每个节点都显式写 name=，别依赖默认名。", {"bold": True})],
], size=10.0, gap=8)

text(s, M, y0 + 4.28, CW, 0.24,
     "所以判断顺序是：先问崩溃半径能不能接受，再问互斥域会不会串行，最后才问省下多少拷贝。",
     size=11.0, color=P["green"], bold=True)
closing(s, "合进程是一次交易：拿一次拷贝，换一个崩溃半径。", prs, total=TOTAL)

# ------------------------------------------------------------------ 22 本项目怎么装
s = page(prs)
y0 = title(s, "17 · 本项目", "四个节点，两个该合、两个该分 —— 判断依据是消息大小与崩溃代价",
           "别按「模块」分进程，按「这条消息多大多快」和「它崩了会怎样」分。")
table(s, M, y0 + 0.12, CW, [3.05, 3.05, 2.30, 0.95, 2.73],
      [["节点", "它收发什么", "消息量级", "判定", "理由"],
       ["覆盖规划 planner", "收栅格地图，回一条 190 m 的 Path",
        "地图 ~28 KB / Path ~11 KB", "合", "与 bridge 同容器：省不了多少，日志集中"],
       ["覆盖 → Nav2 桥接 bridge", "收 Path，发 NavigateToPose action",
        "同上", "合", "生命周期与 planner 一致，一起重启"],
       ["代价地图 / 控制（Nav2 自带）", "激光、点云、代价地图",
        "点云 1–3 MB @10 Hz", "分", "崩了要能单独重启，且时序敏感"],
       ["rviz 可视化发布", "发 MarkerArray（几百个点 + 路径）", "百 KB 级 @10 Hz",
        "分", "纯装饰，不能拖累别人"]],
      size=10.2, row_h=0.68,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER,
              PP_ALIGN.LEFT])

body(s, M, y0 + 3.52, CW, [
    [("这张表真正起作用的只有一条：**这条消息大到「省一趟拷贝比风险值钱」了吗**。"
      "本项目里真正大的是点云，而点云属于 Nav2 的代价地图，不属于你的节点 —— "
      "所以这个项目的正确答案是「不合」，省下的是复杂度，不是毫秒。", {"bold": True})],
], size=11.0, gap=6)
closing(s, "先算这条消息多大，再算它崩了谁受害；两个都过了才合进程。", prs, total=TOTAL)

# ------------------------------------------------------------------ 23 五个坑
s = page(prs)
y0 = title(s, "18 · 坑", "五个坑，四个都是「名字或时间戳没对上约定」",
           "全都编译通过、单跑正常，只在被集成的那一刻出声。")
pits = [("tf 时间戳用了 now()", "最新变换停在几十毫秒前 → 报 extrapolation；偶尔能跑是延迟刚好够小",
         "一律用 msg.header.stamp，一路传下去"),
        ("插件宏写在匿名 namespace 里", "注册对象被优化掉或不被导出，加载时找不到类",
         "宏放在全局作用域，类写完整命名空间"),
        ("xml 的 path 写了 .so", "dlopen 找 libxxx.so.so，报 Failed to load library",
         "path 只写 lib/libxxx"),
        ("容器里所有节点用默认组", "看起来更快，实际全串行，E20 的 28 Hz 重演",
         "每个组件显式指定回调组，重活与硬时序分开"),
        ("intra-process 只开了一端", "以为省了拷贝，实测没省 —— 另一端还在走 DDS",
         "容器参数、两端 NodeOptions 三处都要开")]
yy = y0 + 0.10
for i, (t, d, fix) in enumerate(pits, 1):
    text(s, M, yy, 0.4, 0.26, str(i).zfill(2), size=10.5, color=P["orange"], bold=True)
    text(s, M + 0.44, yy - 0.02, 5.3, 0.26, t, size=12.0, color=P["ink"], bold=True)
    text(s, M + 5.90, yy - 0.02, 6.2, 0.26, d, size=10.5, color=P["sub"])
    text(s, M + 0.44, yy + 0.28, 11.6, 0.22, "修法：" + fix, size=10.0, color=P["teal"])
    yy += 0.80
    if i < 5:
        hairline(s, yy - 0.14, M, CW, color=P["line2"])
closing(s, "四个是名字/时间戳，一个是「只开了一半」—— 都属于集成期才暴露的错。", prs, total=TOTAL)

# ------------------------------------------------------------------ 24 练习
s = page(prs)
y0 = title(s, "19 · 练习", "三个任务，从「看得见」到「换得掉」",
           "前两个不需要机器人，第三个需要 Nav2（没有也可以用官方 turtlebot 仿真）。")
tasks = [("把自己的一条链画出来", "写一段 launch，建 map→odom→base_link→laser，"
          "用 view_frames 存成 pdf，再故意删掉 map→odom 一节。",
          "验收：tf2_echo map laser 从正常变成 ConnectivityException", P["orange"]),
         ("做一个最小插件", "继承 nav2_core::Controller，computeVelocityCommands 只返回直行；"
          "写 xml + export，用 controller_plugins 换上去。",
          "验收：不改任何源码，只改 yaml 就在两种控制器之间切换", P["blue"]),
         ("算一次合不合", "按上一页的表，把本项目四个节点代入，各自算「消息多大 / 崩了谁受害」。",
          "验收：能说出为什么「不合」在本项目里是正确解", P["teal"])]
yy = y0 + 0.14
for i, (t, d, exp, c) in enumerate(tasks, 1):
    rect(s, M, yy, 0.045, 0.98, fill=c)
    text(s, M + 0.24, yy, 0.4, 0.26, f"{i}.", size=12.5, color=c, bold=True)
    text(s, M + 0.56, yy - 0.02, 11.4, 0.28, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.56, yy + 0.30, 11.4, 0.30, d, size=10.8, color=P["sub"])
    text(s, M + 0.56, yy + 0.62, 11.4, 0.26, exp, size=10.2, color=P["faint"])
    yy += 1.16
closing(s, "三个任务分别验收：会不会查、能不能换、该不该合。", prs, total=TOTAL)

# ------------------------------------------------------------------ 25 清单
s = page(prs)
y0 = title(s, "20 · 清单", "集成前照着勾一遍，十条里有六条能靠读代码回答",
           "剩下的四条必须真的跑一遍 —— 都是运行期才成立的约定。")
checks = [("每条 lookupTransform 用的都是消息 stamp 吗？", "搜 now() 出现在 lookup 里的地方"),
          ("每条坐标链的每一段，说得出发的人吗？", "map→odom 尤其容易空"),
          ("我的 xml 被 package.xml export 了吗？", "grep 一下 <export> 那一块"),
          ("path 写的是 lib/libxxx 而不是 .so 吗？", "一条 sed 就能全改"),
          ("参数里的类名和宏里的一致吗？", "斜杠对双冒号"),
          ("插件里有没有在控制拍分配内存？", "computeVelocityCommands 每 20 Hz 跑一次"),
          ("组件容器里每个节点都起了名字吗？", "参数撞名不报错，只会有个赢家"),
          ("同容器的节点分组了吗？", "没分就是串行，见 E20"),
          ("intra-process 三处都开了吗？", "容器参数 / 两端 NodeOptions"),
          ("这个节点崩了，谁会跟着死？", "答不上来就别合进程")]
yy = y0 + 0.10
for i, (q, hint) in enumerate(checks):
    col, row = i % 2, i // 2
    x = M + col * 6.10
    yyy = yy + row * 0.80
    rect(s, x, yyy + 0.04, 0.16, 0.16, fill=None, line=P["line"])
    text(s, x + 0.28, yyy - 0.02, 5.6, 0.26, q, size=11.5, color=P["ink"], bold=True)
    text(s, x + 0.28, yyy + 0.26, 5.6, 0.24, hint, size=10.2, color=P["sub"])
closing(s, "前十条查代码，最后一条问自己 —— 崩溃半径是设计决策，不是技术细节。", prs, total=TOTAL)

# ------------------------------------------------------------------ 26 小结
s = page(prs)
y0 = title(s, "21 · 小结", "三句话记住这一讲",
           "坐标、名字、进程 —— 三件都是「约定」，不是「算法」。")
lines = [("一", "tf2 是树加时间轴", "断链报 Connectivity，过期报 Extrapolation；先分清楚，再动手。"),
         ("二", "插件是三个文件加一个字符串", "基类定形状、宏登记类型、xml 写清单；名字是运行期的，编译管不了。"),
         ("三", "组件化是一次交易", "省一次拷贝，押崩溃半径与互斥域；消息不够大就别赌。")]
yy = y0 + 0.24
for tag, t, d in lines:
    text(s, M, yy, 0.6, 0.6, tag, size=30, color=P["line"], bold=True)
    text(s, M + 0.78, yy + 0.02, 10.9, 0.32, t, size=17.0, color=P["green"], bold=True)
    text(s, M + 0.78, yy + 0.42, 10.9, 0.56, d, size=12.5, color=P["sub"])
    yy += 1.28
    if tag != "三":
        hairline(s, yy - 0.22, M, CW, color=P["line2"])
text(s, M, y0 + 3.92, CW, 0.24,
     "模块 E 到此结束。下一模块 F 换一套工具：Eigen、矩阵、李群 —— 用来算这些东西，而不是用来装它们。",
     size=10.8, color=P["faint"])
closing(s, "模块 E 的四步走完：写得出来、跑得起来、抖得住、装得进去。", prs, total=TOTAL)

# ------------------------------------------------------------------ 27 下一讲
s = page(prs)
y0 = title(s, "22 · 下一讲", "F22：Eigen 与机器人数学", None)
body(s, M, y0 + 0.12, 6.2, [
    [("Eigen 的存储顺序与表达式模板", {"bold": True})],
    [("列优先、Map 与零拷贝、为什么 a = a.transpose() 会出错。", {"color": P["sub"]})],
], size=12.5, gap=10)
body(s, M, y0 + 1.20, 6.2, [
    [("刚体变换：旋转矩阵、四元数、轴角", {"bold": True})],
    [("三种表示的换算与奇异性；tf2 的 Transform 与 Isometry3d 怎么互转。",
      {"color": P["sub"]})],
], size=12.5, gap=10)
body(s, M, y0 + 2.28, 6.2, [
    [("最小二乘与协方差传播", {"bold": True})],
    [("为什么标定和融合最终都落在一个正规方程上；不确定度怎么从传感器传到位姿。",
      {"color": P["sub"]})],
], size=12.5, gap=10)
quote(s, M, y0 + 3.44, CW, 0.66,
      [("E21 结束时你能把东西装进生态；F22 开始，你要算的是生态里的那些量。", {})],
      size=11.5)

text(s, 7.15, y0 + 0.12, 5.55, 0.24, "本讲代码的去处", size=11.0, color=P["orange"],
     bold=True)
code(s, 7.15, y0 + 0.42, 5.55, '''tools/e21_lab/
├── intra_process_lab.cpp   # 大消息搬运成本实测
└── README.md               # 编译与口径''', size=9.0, line_pt=12.0)

text(s, 7.15, y0 + 1.76, 5.55, 0.24, "带着这三个问题进 F22", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.15, y0 + 2.08, 5.55, [
    [("tf2 内部用的四元数，和 Eigen 的 Quaterniond 是同一个东西吗？", {})],
    [("代价地图的栅格索引，为什么容易在行列顺序上翻车？", {})],
    [("插值出来的位姿，协方差该怎么传？", {})],
], size=10.5, gap=8)
closing(s, "E21 讲「怎么装」，F22 讲「装进去的东西怎么算」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 28 附录
s = page(prs)
y0 = title(s, "23 · 附录", "这一讲的数字只有一个，其余都是接口事实",
           "零拷贝那一页是实测；tf2 / pluginlib / component 的行为来自接口与排错，不是这台机器上跑出来的。")
code(s, M, y0 + 0.16, 7.35, '''# 唯一的实测：大消息在进程间与进程内的搬运成本
g++ -std=c++17 -O2 -pthread intra_process_lab.cpp -o lab
./lab
#   64 KB / 512 KB / 2 MB / 8 MB 各跑 200 次取中位
#   「进程间」两趟 memcpy；「进程内」shared_ptr 移交''', size=9.2, line_pt=12.2)

text(s, 8.25, y0 + 0.14, 4.45, 0.24, "口径与边界", size=11.0, color=P["orange"],
     bold=True)
body(s, 8.25, y0 + 0.44, 4.45, [
    [("① 实测只量「避免掉的那两趟拷贝」，不含 DDS 的内核/共享内存路径 —— "
      "真实进程间开销更大，不会更小。", {})],
    [("② 进程内移交用的是 shared_ptr 引用计数，量出来 0.0002 ms 量级。", {})],
    [("③ tf2 / pluginlib / component 的说明是接口与报错行为，本环境没有装 ROS2，"
      "没有在这些页上编造数字。", {"color": P["orange"]})],
], size=9.8, gap=7)

text(s, M, y0 + 2.16, CW, 0.24, "怎么自己验一遍（不需要机器人）", size=11.0,
     color=P["green"], bold=True)
table(s, M, y0 + 2.48, 7.35, [3.30, 4.05],
      [["想验证", "最短路径"],
       ["坐标链与时间戳", "一对 static_transform_publisher + tf2_echo"],
       ["插件能不能被找到", "ros2 pkg prefix + grep class name"],
       ["零拷贝有没有生效", "ros2 topic info --verbose 看 publisher 的 intra-process"]],
      size=9.8, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
text(s, 8.25, y0 + 2.46, 4.45, 0.90,
     "这三条都不需要真机：一条命令、一次 grep、一次 topic info 就够。",
     size=10.2, color=P["sub"])
closing(s, "只有一页有数字，其余是约定 —— 数字能复现，约定要对着代码核。", prs, total=TOTAL)

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
