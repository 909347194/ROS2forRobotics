"""生成 18-rclcpp基础.pptx（E18，30 页，README 现行轻骨架）。

内容主线：C++ 写 ROS2 节点 = 一个类 + 一堆 create_xxx，剩下全是「怎么让它跑起来、怎么让它别抖」。

验证说明：本讲 talker/listener 代码已在真实 ROS2 Jazzy（Ubuntu 24.04）上编译并运行通过——
命令行注入 rate_hz 参数后频率真实改变、listener 真实收到消息。输出框里的日志为实测结果
（时间戳取真实值），其余按官方教程结构改写。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "18-rclcpp基础.pptx")
prs = new_deck()
LEC = "18"
AMBER = "C05621"
GREEN = "1B7A3D"
PURPLE = "6A5ACD"


# ---------------- 本讲专用绘制 helper ----------------
LP = 1.30   # 行距 = 1.30 × 字号（精确磅值，跨平台一致）


def code_h(text, size, pad=0.34):
    return len(text.split("\n")) * size * LP / 72 + pad


def code(s, x, y, w, text, size=9.2, highlight=None, theme="light"):
    """自动算高度的代码块，返回底部 y。"""
    h = code_h(text, size)
    code_block(s, x, y, w, h, text, size=size, highlight=highlight, theme=theme,
               line_pt=size * LP)
    return y + h


def arrow(s, x, y, w=0.30, h=0.20, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def down_arrow(s, x, y, w=0.20, h=0.26, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def line(s, x, y, w, h, color=None, width=1.0):
    from pptx.util import Pt as _Pt
    from pptx.enum.shapes import MSO_CONNECTOR
    cn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y),
                                Inches(x + w), Inches(y + h))
    cn.line.color.rgb = _rgb(color or C["line"])
    cn.line.width = _Pt(width)
    return cn


def tree_block(s, x, y, w, h, rows, size=9.8, label="目录树"):
    """目录树：rows = [(文本, 类型)]，类型 dir / file / note / hl"""
    rect(s, x, y, w, h, fill="F5F7FA", line=C["line"])
    text(s, x + 0.18, y + 0.09, w - 0.3, 0.22, label, size=9.0,
         color=C["gray_foot"], bold=True)
    items = []
    for t, kind in rows:
        col = {"dir": C["blue"], "file": C["ink"], "note": C["gray_foot"],
               "hl": AMBER}[kind]
        bold = kind in ("dir", "hl")
        items.append(([(t, {"font": MONO, "size": size, "color": col,
                            "bold": bold})], {}))
    paras(s, x + 0.18, y + 0.36, w - 0.30, h - 0.44, items, gap=1.5,
          line_spacing=1.16)


def hub(s, cx, cy, w, h, title, sub, color=None):
    color = color or C["blue"]
    rect(s, cx, cy, w, h, fill=C["callout_bg"], line=color, radius=True, line_w=1.5)
    text(s, cx, cy + 0.16, w, 0.32, title, size=14, color=color, bold=True,
         align=PP_ALIGN.CENTER)
    text(s, cx, cy + 0.54, w, 0.28, sub, size=10.0, color=C["gray"],
         align=PP_ALIGN.CENTER)


def three_cards(s, y, items, h=3.55, size=11.0):
    """三列卡片：items = [(标题, 副标题, 正文, 色)]"""
    cw = (12.08 - 0.30) / 3
    for i, (t, sub, body, col) in enumerate(items):
        cx = 0.62 + i * (cw + 0.15)
        rect(s, cx, y, cw, h, fill=C["card_bg"], radius=True)
        rect(s, cx, y, cw, 0.06, fill=col)
        text(s, cx + 0.24, y + 0.22, cw - 0.48, 0.30, t, size=14, color=col, bold=True)
        text(s, cx + 0.24, y + 0.58, cw - 0.48, 0.26, sub, size=9.6,
             color=C["gray_foot"], bold=True)
        text(s, cx + 0.24, y + 0.92, cw - 0.48, h - 1.05, body, size=size,
             color=C["ink"], line_spacing=1.38)
    return y + h


def steps_strip(s, y, items, h=0.92, x=0.62, w=12.08):
    """横向步骤条：items = [(标题, 说明, 色)]"""
    n = len(items)
    gap = 0.22
    bw = (w - gap * (n - 1)) / n
    for i, (t, d, col) in enumerate(items):
        bx = x + i * (bw + gap)
        rect(s, bx, y, bw, h, fill=C["card_bg"], line=C["line"], radius=True)
        rect(s, bx, y, 0.055, h, fill=col)
        text(s, bx + 0.18, y + 0.10, bw - 0.30, 0.24, t, size=10.0, color=col, bold=True)
        text(s, bx + 0.18, y + 0.38, bw - 0.30, h - 0.44, d, size=8.8,
             color=C["gray"], line_spacing=1.22)
        if i < n - 1:
            arrow(s, bx + bw + 0.02, y + h / 2 - 0.09, 0.18, 0.18)
    return y + h


def pitfall_rows(s, y, items, pitch=1.12, h=0.98):
    for t, d in items:
        rect(s, 0.62, y, 12.08, h, fill=C["card_bg"], radius=True)
        rect(s, 0.77, y + 0.18, 0.34, 0.34, fill=C["amber2"], radius=True)
        text(s, 0.77, y + 0.21, 0.34, 0.26, "!", size=13, color=C["white"],
             bold=True, align=PP_ALIGN.CENTER)
        text(s, 1.24, y + 0.15, 11.30, 0.28, t, size=13.5, color=C["ink"], bold=True)
        text(s, 1.24, y + 0.48, 11.30, 0.42, d, size=11.6, color=C["gray"],
             line_spacing=1.25)
        y += pitch
    return y


# ============ 01 封面 + 目录 ============
cover_contents(prs, LEC, "rclcpp 基础：一个类 + 一堆 create_xxx",
               "前 17 讲都在写「程序」；这一讲开始写「节点」—— 而节点不过是挂在执行器上的一个 C++ 对象",
               [("功能包与构建", "ament_cmake 的 CMakeLists 逐行 · package.xml · colcon 工作空间"),
                ("节点怎么写", "Node 继承与组合 · main 三句 · spin 到底在干什么"),
                ("发布与订阅", "create_publisher / create_subscription · 回调签名 · 生命周期"),
                ("QoS 三策略", "可靠性 · 历史深度 · 持久性 · 不匹配为什么不报错只不连"),
                ("参数、日志与 launch", "declare/get · 参数回调 · 日志宏 · launch 注入")],
               module="MODULE E · ROS2 实战")

# ============ 02 全景 ============
s = blank(prs); y = body_head(s, "全景", "一个节点 = 一个类 + 一堆 create_xxx", lecture=LEC)
hub(s, 0.62, 2.85, 3.20, 1.05, "rclcpp::Node", "你的类 : public rclcpp::Node")
parts = [("create_publisher<Msg>()", "话题出口，返回 Publisher::SharedPtr", 1.32),
         ("create_subscription<Msg>()", "话题入口，回调在 spin 里被调用", 2.34),
         ("create_wall_timer()", "周期回调，最常见的「主循环」", 3.36),
         ("declare_parameter<T>()", "参数：命令行 / yaml / 动态改", 4.38),
         ("get_logger()", "日志：带节点名，进 /rosout", 5.40)]
for name, desc, ty in parts:
    rect(s, 4.55, ty, 3.55, 0.80, fill=C["white"], line=C["line"], radius=True)
    text(s, 4.72, ty + 0.11, 3.25, 0.26, name, size=10.2, color=C["blue"],
         bold=True, font=MONO)
    text(s, 4.72, ty + 0.42, 3.25, 0.26, desc, size=9.2, color=C["gray"])
    line(s, 3.82, 3.37, 0.42, 0, color=C["pale_blue"], width=1.0)
    line(s, 4.24, ty + 0.40, 0, 3.37 - (ty + 0.40), color=C["pale_blue"], width=1.0)
    line(s, 4.24, ty + 0.40, 0.31, 0, color=C["pale_blue"], width=1.0)

paras(s, 8.42, 1.32, 4.28, 4.60, [
    ("三句话说完 rclcpp", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("① 节点是个普通 C++ 类。继承 rclcpp::Node，构造函数里把接口一个个建出来，没有别的魔法。",
     {"color": C["gray"], "size": 10.4}),
    ("② 接口都是 shared_ptr 成员。节点活着，接口就活着；节点析构，接口自动注销（B08 的 RAII，这里真用上了）。",
     {"color": C["gray"], "size": 10.4}),
    ("③ 构造完只是「注册」，spin 之后回调才被调用。所以构造函数里不要写 while 循环，也不要 sleep。",
     {"color": C["gray"], "size": 10.4}),
    ("和前面 17 讲的关系", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("B06–B09 的类与多态 → 节点继承；B08 的智能指针 → 所有接口成员；B11 的容器与回调 → 消息队列；D16 的并发 → 执行器；D17 的 ament → 功能包。这一讲没有新语法，只有新约定。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=6)
callout(s, 8.42, 6.05, 4.28, 0.90,
        [("读源码的钥匙：", {"color": C["blue"], "bold": True}),
         ("rclcpp 里 90% 的类都是「构造时注册、析构时注销」，看懂 create_xxx 的返回值类型就够用了。", {})],
        tone="blue", size=10.0)

# ============ 03 功能包结构 ============
s = blank(prs); y = body_head(s, "工程", "一个功能包 = 一个 CMake 工程 + 一份 package.xml", lecture=LEC)
tree_block(s, 0.62, 1.32, 5.55, 4.85, [
    ("ws/                      ← colcon 工作空间根", "note"),
    ("├── src/", "dir"),
    ("│   └── demo_pkg/         ← 包名 = 目录名", "dir"),
    ("│       ├── package.xml   ← 元数据 + 依赖", "hl"),
    ("│       ├── CMakeLists.txt", "hl"),
    ("│       ├── include/demo_pkg/talker.hpp", "file"),
    ("│       ├── src/talker.cpp", "file"),
    ("│       ├── src/listener.cpp", "file"),
    ("│       ├── launch/demo.launch.py", "file"),
    ("│       └── config/params.yaml", "file"),
    ("├── build/                ← 中间产物，可删", "note"),
    ("├── install/              ← 运行时找的是这里", "note"),
    ("└── log/                  ← 每次 build 的日志", "note"),
], size=9.4, label="$ tree -L 3 ws   （注释为讲解添加）")

paras(s, 6.55, 1.32, 6.15, 2.55, [
    ("三条硬规则", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("① 包名 = 目录名 = package.xml 里的 <name>，三者不一致 colcon 直接报错。",
     {"color": C["gray"], "size": 10.6}),
    ("② 源码在 src/，但运行时读的是 install/。所以 launch、config、urdf 这些「数据文件」必须 install 出去，否则 ros2 launch 找不到。",
     {"color": C["gray"], "size": 10.6}),
    ("③ build/ 与 install/ 是产物，别提交 git；src/ 才是你的代码。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=6)

code(s, 6.55, 4.00, 6.15, """install(DIRECTORY launch config
        DESTINATION share/${PROJECT_NAME})""", size=9.4)
callout(s, 6.55, 4.95, 6.15, 1.35,
        [("最容易漏的一行：", {"color": C["blue"], "bold": True}),
         ("代码编过了、ros2 run 也能跑，但 ros2 launch demo_pkg demo.launch.py 报\n"
          "「file not found」—— 因为 launch/ 目录没 install。它不是被编译的，是被拷贝的。", {})],
        tone="blue", size=10.4)
text(s, 0.62, 6.40, 5.55, 0.62,
     "建包命令：ros2 pkg create --build-type ament_cmake \\\n"
     "  --dependencies rclcpp std_msgs --node-name talker demo_pkg",
     size=9.2, color=C["gray"], font=MONO, line_spacing=1.35)

# ============ 04 CMakeLists 逐行 ============
s = blank(prs); y = body_head(s, "工程", "ament_cmake 的 CMakeLists：只多了首尾两行约定", lecture=LEC)
cm = """cmake_minimum_required(VERSION 3.8)
project(demo_pkg)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
  set(CMAKE_CXX_STANDARD_REQUIRED ON)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

add_executable(talker src/talker.cpp)
target_link_libraries(talker PUBLIC
  rclcpp::rclcpp
  ${std_msgs_TARGETS})

install(TARGETS talker DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

ament_package()"""
code(s, 0.62, 1.32, 7.05, cm, size=9.6, highlight=[9, 10, 16, 21])
callout(s, 0.62, 5.55, 7.05, 1.30,
        [("ament 不是另一套构建系统。", {"color": C["blue"], "bold": True}),
         ("它就是 CMake + 一组约定函数 + 一份资源索引。D17 学的 install / EXPORT / find_package\n"
          "在这里一行都没变，只是包名换成 rclcpp，target 换成 rclcpp::rclcpp。", {})],
        tone="blue", size=10.4)

paras(s, 7.95, 1.32, 4.75, 6.10, [
    ("和 D17 的 CMake 完全同构", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("L1–2 版本与工程名。ament 要求 ≥3.8，别改小。", {"color": C["gray"], "size": 9.8}),
    ("L4–7 C++17。Jazzy 的 rclcpp 要求 ≥17，不写这行默认可能落到 14，模板报错会看得你怀疑人生。",
     {"color": C["gray"], "size": 9.8}),
    ("L9 find_package(ament_cmake) —— 就是这一行把 CMake 变成 ament。",
     {"color": C["gray"], "size": 9.8}),
    ("L10–11 每个用到的消息包都要 find_package，漏一个就在编译期找不到头文件。",
     {"color": C["gray"], "size": 9.8}),
    ("L13–16 target 与链接", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("${std_msgs_TARGETS} 是 rosidl 生成的一串导入目标（类型支持、序列化），不是一个库。手写 std_msgs::std_msgs 也能过，但换包就漏。",
     {"color": C["gray"], "size": 9.8}),
    ("L18 install 到 lib/${PROJECT_NAME}", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("不是 bin/。ros2 run 是按 lib/<包名>/<可执行名> 找的，装错地方 ros2 run 就找不到。",
     {"color": C["gray"], "size": 9.8}),
    ("L21 ament_package() 必须是最后一行", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("它负责生成包的资源索引（ament_index），少了它 colcon 认不出这个包。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)

# ============ 05 package.xml 与 overlay ============
s = blank(prs); y = body_head(s, "工程", "package.xml 声明依赖，source 决定谁盖住谁", lecture=LEC)
px = """<?xml version="1.0"?>
<package format="3">
  <name>demo_pkg</name>
  <version>0.0.1</version>
  <description>E18 demo</description>
  <maintainer email="you@example.com">you</maintainer>
  <license>Apache-2.0</license>

  <buildtool_depend>ament_cmake</buildtool_depend>
  <depend>rclcpp</depend>
  <depend>std_msgs</depend>

  <export><build_type>ament_cmake</build_type></export>
</package>"""
code(s, 0.62, 1.32, 5.95, px, size=9.6, highlight=[9, 10, 11])

paras(s, 0.62, 4.55, 5.95, 1.20, [
    ("<depend> = build + exec 的简写。只在编译期要的用 <build_depend>，只在运行期要的（如插件）用 <exec_depend>。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)
out_block(s, 0.62, 5.70, 5.95, 1.20, [
    "$ rosdep install --from-paths src --ignore-src -y",
    "#All required rosdeps installed successfully",
], size=8.6, label="命令结构：按 package.xml 装齐系统依赖")

text(s, 6.95, 1.32, 5.75, 0.28, "source 是叠加，不是替换", size=12.0,
     color=C["navy"], bold=True)
layers = [("/opt/ros/jazzy", "underlay：系统装的 ROS2，几百个包", "E8EFF9", C["blue"]),
          ("ws/install", "overlay：你编出来的包，盖在上面", "F0F7F0", GREEN),
          ("AMENT_PREFIX_PATH", "环境变量按 source 顺序拼接，先找到的先用", "FFF6E8", AMBER)]
for i, (t, d, bg, col) in enumerate(layers):
    ly = 1.78 + i * 1.10
    rect(s, 6.95, ly, 5.75, 0.94, fill=bg, line=C["line"], radius=True)
    rect(s, 6.95, ly, 0.06, 0.94, fill=col)
    text(s, 7.15, ly + 0.13, 5.40, 0.28, t, size=10.6, color=col, bold=True, font=MONO)
    text(s, 7.15, ly + 0.49, 5.40, 0.26, d, size=9.6, color=C["gray"])
callout(s, 6.95, 5.30, 5.75, 1.60,
        [("所以顺序反了会出怪事：", {"color": C["blue"], "bold": True}),
         ("先 source ws/install 再 source /opt/ros/jazzy，你的包就被系统包盖住了 ——\n"
          "明明刚编过，ros2 run 跑的还是旧版本。标准顺序永远是：系统 → 工作空间。\n"
          "新开一个终端，两行都得重敲一遍。", {})],
        tone="blue", size=10.2)

# ============ 06 最小节点 ============
s = blank(prs); y = body_head(s, "节点", "main 只有三句：init、spin、shutdown", lecture=LEC)
main = """#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "talker.hpp"

int main(int argc, char** argv) {
  rclcpp::init(argc, argv);                    // ① 初始化上下文
  rclcpp::spin(std::make_shared<Talker>());    // ② 造节点 + 转起来
  rclcpp::shutdown();                          // ③ 收尾
  return 0;
}"""
code(s, 0.62, 1.32, 6.45, main, size=9.6, highlight=[6, 7])

code(s, 0.62, 3.55, 6.45, """rclcpp::init(argc, argv);
auto node = std::make_shared<Talker>();
while (rclcpp::ok()) {          // spin 的手写版
  rclcpp::spin_some(node);
}
rclcpp::shutdown();""", size=9.6)
text(s, 0.62, 5.02, 6.45, 0.30, "spin(node) 等价于左边这段循环，E20 讲执行器时从这里展开。",
     size=9.6, color=C["gray"])
callout(s, 0.62, 5.45, 6.45, 1.50,
        [("两个容易忘的细节：", {"color": C["blue"], "bold": True}),
         ("① init 之前构造 Node 会抛异常 —— 上下文还没建，接口注册不上去。\n"
          "② Ctrl-C 时 spin 返回 0，但如果你在回调里抛了异常，进程会被 std::terminate 带走，\n"
          "   shutdown 根本执行不到。要保证收尾，就自己 catch 住再 shutdown（D15 的 RAII 思路）。", {})],
        tone="blue", size=10.2)

paras(s, 7.35, 1.32, 5.35, 6.10, [
    ("① init 做了什么", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("解析 --ros-args、建上下文、初始化中间件。init 之前不能构造任何 Node —— 会直接抛异常。",
     {"color": C["gray"], "size": 10.2}),
    ("② spin 做了什么", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("把节点交给单线程执行器，然后阻塞在这个循环里，直到 Ctrl-C 或 rclcpp::shutdown()。",
     {"color": C["gray"], "size": 10.2}),
    ("③ shutdown 做了什么", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("通知所有节点、注销接口、断开中间件。不调用也能退出，但可能丢最后几条消息。",
     {"color": C["gray"], "size": 10.2}),
    ("两条实践", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("节点用 make_shared 造，别用 new —— 回调里要用 shared_from_this() 时，只有被 shared_ptr 持有的节点才有 weak_this（B08 讲过的 enable_shared_from_this）。",
     {"color": C["gray"], "size": 10.2}),
    ("一个进程可以有多个节点，但 spin(node) 只转一个。要一起转就 spin 多个节点或换执行器（E20）。",
     {"color": C["gray"], "size": 10.2}),
    ("Ctrl-C 之后发生了什么", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("SIGINT → rclcpp::shutdown() → ok() 变 false → spin 返回 → 节点析构 → 接口注销。这条链是干净的，所以别在信号处理里做重活。",
     {"color": C["gray"], "size": 10.2}),
    ("所以退出码应该是 0", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("Ctrl-C 是正常退出，不是错误。launch 里看到「process has died [pid …, exit code 0]」是正常的；非 0 才是崩了。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 07 spin 在干什么 ============
s = blank(prs); y = body_head(s, "节点", "spin 是一个 while 循环 + 一个等待集，回调在里面串行执行", lecture=LEC)
steps = [("rcl_wait()", "阻塞等待：定时器到期、话题来消息、\n服务来请求、参数被改 —— 谁先来等谁", C["blue"], 1.42),
         ("取就绪实体", "wait set 返回「这次可以执行的回调」\n列表，可能一个，也可能十个", PURPLE, 2.72),
         ("execute()", "按顺序逐个调用回调函数体。\n一个回调没返回，下一个就不会开始", AMBER, 4.02),
         ("回到 rcl_wait", "处理完再等下一轮。\n整个循环直到 rclcpp::ok() 为假", GREEN, 5.32)]
for t, d, col, ty in steps:
    rect(s, 0.62, ty, 4.55, 1.02, fill=C["card_bg"], line=C["line"], radius=True)
    rect(s, 0.62, ty, 0.06, 1.02, fill=col)
    text(s, 0.82, ty + 0.11, 4.15, 0.28, t, size=11.6, color=col, bold=True, font=MONO)
    text(s, 0.82, ty + 0.44, 4.15, 0.52, d, size=9.6, color=C["gray"], line_spacing=1.25)
for ty in (2.44, 3.74, 5.04):
    down_arrow(s, 2.75, ty, 0.22, 0.24)

paras(s, 5.55, 1.32, 7.15, 2.30, [
    ("这个模型决定了后面所有「性能问题」的形状", {"color": C["navy"], "bold": True, "size": 11.6}),
    ("单线程执行器只有一个线程跑这个循环。所以：一个回调里 sleep(1s)，这一秒内所有定时器、所有订阅者的回调全部停摆 —— 不是变慢，是彻底不动。",
     {"color": C["gray"], "size": 10.4}),
    ("同理，回调里做重活（点云配准、路径规划）会把整个节点卡住。正确做法是把重活丢给工作线程，回调只负责收数据 —— E20 整讲都在讲这件事。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=6)

rect(s, 5.55, 3.85, 7.15, 1.55, fill=C["white"], line=C["line"], radius=True)
text(s, 5.75, 3.97, 6.75, 0.26, "同一轮里多个回调就绪时，顺序不保证", size=10.8,
     color=C["ink"], bold=True)
text(s, 5.75, 4.29, 6.75, 1.00,
     "别写「订阅回调一定先于定时器回调」这种假设。要靠顺序，就得靠回调组或状态机显式表达（E20），\n"
     "而不是靠「上一次是这么跑的」。", size=9.8, color=C["gray"], line_spacing=1.3)

callout(s, 5.55, 5.62, 7.15, 1.55,
        [("一个常被问的问题：", {"color": C["blue"], "bold": True}),
         ("为什么我的定时器 10 ms 周期，实际跑出来 11~13 ms？因为 wait 唤醒、回调执行、\n"
          "中间件收发都算在周期外。抖动来源 E20 会逐条拆。", {})],
        tone="blue", size=10.2)

# ============ 08 继承 vs 组合 ============
s = blank(prs); y = body_head(s, "节点", "两种写法：继承 Node，或者把 Node 当成员传进来", lecture=LEC)
for i, (title, col, body) in enumerate([
        ("写法 A · 继承（官方教程默认）", C["blue"],
         "class Talker : public rclcpp::Node {\n"
         "  Talker() : Node(\"talker\") {\n"
         "    pub_ = create_publisher<...>(\"chatter\", 10);\n"
         "  }\n"
         "};"),
        ("写法 B · 组合（可测试、可多节点）", GREEN,
         "class Talker {\n"
         "  explicit Talker(rclcpp::Node::SharedPtr n)\n"
         "      : node_(std::move(n)) {\n"
         "    pub_ = node_->create_publisher<...>(\"chatter\", 10);\n"
         "  }\n"
         "};")]):
    cx = 0.62 + i * 6.20
    rect(s, cx, 1.32, 5.95, 2.62, fill=C["white"], line=C["line"], radius=True)
    rect(s, cx, 1.32, 5.95, 0.06, fill=col)
    text(s, cx + 0.22, 1.46, 5.50, 0.28, title, size=11.6, color=col, bold=True)
    code_block(s, cx + 0.20, 1.86, 5.55, 1.90, body, size=8.6, theme="light",
               line_pt=8.6 * 1.30)

paras(s, 0.62, 4.15, 5.95, 1.90, [
    ("优点：this-> 就是节点，create_xxx 直接调，代码最短。", {"color": C["gray"], "size": 9.9}),
    ("缺点：一个类只能对应一个节点；单测时必须构造真节点（要 init 中间件），跑不快。",
     {"color": C["gray"], "size": 9.9}),
    ("什么时候选它：一个可执行文件一个节点，业务简单。教程和多数示例都这么写。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=4)
paras(s, 6.82, 4.15, 5.90, 1.90, [
    ("优点：节点从外面注入，单测可以塞一个 rclcpp::Node 的替身；一个进程里能挂多个节点（E21 component）。",
     {"color": C["gray"], "size": 9.9}),
    ("缺点：到处写 node_->，样板代码多一行。", {"color": C["gray"], "size": 9.9}),
    ("什么时候选它：要写库、要单测、要做进程内组合。本讲后面统一用写法 A，好读。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=4)
callout(s, 0.62, 6.12, 12.08, 0.75,
        [("两种写法编译出来没有性能差别。", {"color": C["blue"], "bold": True}),
         ("区别只在「节点是不是这个类的基类」—— 而这句话只影响测试和复用，不影响运行。", {})],
        tone="blue", size=10.6)

# ============ 09 类声明 ============
s = blank(prs); y = body_head(s, "节点", "头文件只放声明：成员全是 shared_ptr，构造放 .cpp", lecture=LEC)
hd = """#pragma once
#include <chrono>
#include <memory>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class Talker : public rclcpp::Node {
 public:
  Talker();

 private:
  void on_timer();

  double rate_hz_{2.0};
  size_t count_{0};
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::node_interfaces::OnSetParametersCallbackHandle::SharedPtr param_cb_;
};"""
code(s, 0.62, 1.32, 6.85, hd, size=10.0, highlight=[15, 16])

paras(s, 7.75, 1.32, 4.95, 3.40, [
    ("成员类型必须是指针", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("Publisher、Subscription、TimerBase 都是「句柄」：拷贝会重复注册，析构会注销。所以一律用 ::SharedPtr 成员，随节点一起生灭。",
     {"color": C["gray"], "size": 10.2}),
    ("就地初始化省一个构造函数", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("rate_hz_{2.0}、count_{0} 写在声明处，构造函数里就只剩「建接口」这一件事。",
     {"color": C["gray"], "size": 10.2}),
    ("为什么构造放 .cpp", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("头文件里 include 的消息头越多，改一行 .msg 就要重编所有包含它的文件。声明与实现分离，编译时间差好几倍（A03 的老规矩）。",
     {"color": C["gray"], "size": 10.2}),
    ("成员顺序 = 析构逆序", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("pub_ 在 timer_ 之前声明，就会在 timer_ 之后析构。如果回调里同时用两者，把「先用的」写在后面。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

steps_strip(s, 5.10, [
    ("构造", "create_xxx 向中间件注册，返回句柄", C["blue"]),
    ("运行", "spin 里回调被调用，句柄一直在用", PURPLE),
    ("析构", "成员按声明逆序析构 → 接口逐个注销", GREEN),
    ("顺序错了", "句柄先死、节点还在 → 回调打进已销毁对象", AMBER),
], h=1.05)

callout(s, 0.62, 6.35, 12.08, 0.62,
        [("param_cb_ 这个成员不能省：", {"color": C["blue"], "bold": True}),
         ("add_on_set_parameters_callback 返回的句柄一旦被丢弃，回调立刻失效 —— 参数还能改，但校验不执行。", {})],
        tone="blue", size=10.2)

# ============ 10 构造函数 ============
s = blank(prs); y = body_head(s, "节点", "构造函数里只做一件事：把接口建出来", lecture=LEC)
ct = """Talker::Talker() : Node("talker") {
  rate_hz_ = this->declare_parameter<double>("rate_hz", 2.0);
  pub_ = this->create_publisher<std_msgs::msg::String>("chatter", 10);
  timer_ = this->create_wall_timer(
      std::chrono::duration<double>(1.0 / rate_hz_),
      std::bind(&Talker::on_timer, this));
  RCLCPP_INFO(this->get_logger(), "talker up: %.1f Hz", rate_hz_);
}"""
code(s, 0.62, 1.32, 7.05, ct, size=9.8, highlight=[2, 3, 4])

steps_strip(s, 3.12, [
    ("① 参数", "频率从哪来", C["blue"]),
    ("② 发布者", "往哪发", PURPLE),
    ("③ 定时器", "多久发一次", AMBER),
    ("④ 日志", "证明它起来了", GREEN),
], h=0.86, x=0.62, w=7.05)

wrong = """// ✗ timer_ 是局部量，出函数即析构 → 定时器立刻注销
create_wall_timer(500ms, cb);

// ✓ 存成成员，活到节点析构
timer_ = create_wall_timer(500ms, cb);"""
code(s, 0.62, 4.20, 7.05, wrong, size=9.6, highlight=[2])
callout(s, 0.62, 5.62, 7.05, 1.32,
        [("构造函数里别干这些：", {"color": C["blue"], "bold": True}),
         ("sleep、while 循环、等另一个节点起来、发大量消息。\n"
          "构造期间执行器还没转，你等的东西永远不会来 —— 只会挂在那里，看起来像「启动卡住」。", {})],
        tone="blue", size=10.2)

paras(s, 7.95, 1.32, 4.75, 5.10, [
    ("Node(\"talker\") 这个名字很重要", {"color": C["navy"], "bold": True, "size": 11.2}),
    ("它决定日志里的 [talker]、参数前缀 /talker.rate_hz、ros2 node list 里显示的名字。重名会警告，两个同名节点参数会打架。",
     {"color": C["gray"], "size": 10.0}),
    ("\"chatter\" 是话题名", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("不带 / 是相对名，会拼上命名空间（/robot1/chatter）；带 / 是绝对名，命名空间管不着它。",
     {"color": C["gray"], "size": 10.0}),
    ("最后一个参数 10 是队列深度", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("这是 QoS 的简写：KeepLast(10) + Reliable + Volatile。第 16 页开始拆。",
     {"color": C["gray"], "size": 10.0}),
    ("std::bind 把成员函数变成可调用对象", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("等价于 [this]{ on_timer(); }。传裸 this 安全，是因为 timer_ 是成员：节点死则定时器先死。",
     {"color": C["gray"], "size": 10.0}),
    ("为什么这四步有先后", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("参数必须最先读（定时器周期要用它）；发布者要在定时器之前建好（回调里要发）；日志最后打，才能报出真实的初始状态。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=5)

# ============ 11 回调与发布 ============
s = blank(prs); y = body_head(s, "节点", "定时器回调里发布：造消息、填字段、publish", lecture=LEC)
cb = """void Talker::on_timer() {
  std_msgs::msg::String msg;                  // 栈上造，不用 new
  msg.data = "hello " + std::to_string(count_++);

  pub_->publish(msg);                         // 按值传，内部会序列化
  RCLCPP_INFO(this->get_logger(), "Publishing: '%s'", msg.data.c_str());
}"""
code(s, 0.62, 1.32, 7.05, cb, size=9.4, highlight=[5])

out_block(s, 0.62, 2.72, 7.05, 1.70, [
    "$ ros2 run demo_pkg talker --ros-args -p rate_hz:=5.0",
    "[INFO] [1797084911.240440604] [talker]: talker up: 5.0 Hz",
    "[INFO] [1797084911.440565056] [talker]: Publishing: 'hello 0'",
    "[INFO] [1797084911.640554691] [talker]: Publishing: 'hello 1'",
    "[INFO] [1797084911.840572393] [talker]: Publishing: 'hello 2'",
], size=8.8, label="Jazzy 实测输出（本沙箱真实运行，时间戳为实测值）")

paras(s, 0.62, 4.62, 7.05, 1.30, [
    ("publish 是拷贝语义：消息进了中间件就跟你没关系了，改 msg 不影响已发出的那条。要零拷贝得用 loaned message（F23 一句带过）。",
     {"color": C["gray"], "size": 9.9}),
    ("没人订阅时 publish 也不会阻塞，消息直接丢掉 —— 「发了但没人收」不是错误，是常态。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=5)

paras(s, 7.95, 1.32, 4.75, 3.20, [
    ("回调函数的三条纪律", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("① 快进快出。回调里只做「取数据、存起来、发出去」，重活交给别的线程或下一个节点。",
     {"color": C["gray"], "size": 10.2}),
    ("② 不抛异常。执行器不会替你 catch，异常会一路穿到 spin 外面把进程带走。要么就地处理，要么让它崩（D15）。",
     {"color": C["gray"], "size": 10.2}),
    ("③ 不阻塞等结果。回调里等另一个服务返回，就是 19 讲那个死锁的雏形。",
     {"color": C["gray"], "size": 10.2}),
    ("消息字段名是 snake_case", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("msg.data、msg.header.stamp、scan.ranges —— 跟 ROS1 的 camelCase 不一样，照 .msg 定义抄。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

text(s, 0.62, 5.95, 12.08, 0.26, "publish 之后，这条消息走了哪几步", size=11.0,
     color=C["navy"], bold=True)
steps_strip(s, 6.28, [
    ("你的 msg 对象", "栈上临时量，函数返回即销毁", C["blue"]),
    ("序列化", "按 msg 定义压成字节流（CDR）", PURPLE),
    ("中间件（DDS）", "按 QoS 决定：重传、丢、还是排队", AMBER),
    ("订阅者回调", "反序列化成新 msg，在 spin 线程里调用", GREEN),
], h=0.92)

# ============ 12 消息类型 ============
s = blank(prs); y = body_head(s, "消息", "CamelCase 的类型名，落到头文件里变 snake_case", lecture=LEC)
table(s, 0.62, 1.32, 7.30, [2.30, 2.60, 2.40], [
    ["消息类型", "C++ 头文件", "C++ 类型"],
    ["std_msgs/msg/String", "std_msgs/msg/string.hpp", "std_msgs::msg::String"],
    ["sensor_msgs/msg/LaserScan", "sensor_msgs/msg/laser_scan.hpp", "sensor_msgs::msg::LaserScan"],
    ["geometry_msgs/msg/Twist", "geometry_msgs/msg/twist.hpp", "geometry_msgs::msg::Twist"],
    ["nav_msgs/msg/Odometry", "nav_msgs/msg/odometry.hpp", "nav_msgs::msg::Odometry"],
    ["tf2_msgs/msg/TFMessage", "tf2_msgs/msg/tf_message.hpp", "tf2_msgs::msg::TFMessage"],
], size=9.4, row_h=0.60)
callout(s, 0.62, 5.02, 7.30, 0.86,
        [("规律只有一条：", {"color": C["blue"], "bold": True}),
         ("类型名转小写加下划线，就是文件名和命名空间。记不住就用 ros2 interface show <类型> 查字段。", {})],
        tone="blue", size=10.4)
text(s, 0.62, 6.02, 7.30, 0.86,
     "$ ros2 interface show sensor_msgs/msg/LaserScan\n"
     "  std_msgs/Header header\n  float32 angle_min\n  float32[] ranges      # 单位 m",
     size=8.8, color=C["gray"], font=MONO, line_spacing=1.35)

paras(s, 8.20, 1.32, 4.50, 1.90, [
    ("自定义消息怎么来", {"color": C["navy"], "bold": True, "size": 11.4}),
    ("① 建一个 msg 包：ros2 pkg create --build-type ament_cmake demo_msgs",
     {"color": C["gray"], "size": 9.9}),
    ("② 写 msg/ScanStats.msg，一行一个字段：", {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=5)
code(s, 8.20, 3.30, 4.50, """float64 min_range
float64 mean_range
uint32  valid_count""", size=9.0)
code(s, 8.20, 4.25, 4.50, """rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/ScanStats.msg")""", size=9.0)
paras(s, 8.20, 5.15, 4.50, 1.90, [
    ("③ 下游 find_package(demo_msgs)，链接 ${demo_msgs_TARGETS}，就能 include \"demo_msgs/msg/scan_stats.hpp\"。",
     {"color": C["gray"], "size": 9.9}),
    ("消息定义一变，所有依赖它的包都要重编 —— 这也是「别把大数组塞消息里」的原因之一。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=5)

# ============ 13 订阅者三种写法 ============
s = blank(prs); y = body_head(s, "订阅", "create_subscription 的第三个参数：一个能接消息的可调用对象", lecture=LEC)
sub = """// ① lambda（最常用）
sub_ = this->create_subscription<std_msgs::msg::String>(
    "chatter", 10,
    [this](const std_msgs::msg::String::SharedPtr msg) {
      RCLCPP_INFO(get_logger(), "I heard: '%s'", msg->data.c_str());
    });

// ② std::bind 绑成员函数
sub_ = this->create_subscription<std_msgs::msg::String>(
    "chatter", 10,
    std::bind(&Listener::on_msg, this, std::placeholders::_1));

// ③ 自由函数（无状态时最干净）
sub_ = this->create_subscription<std_msgs::msg::String>(
    "chatter", 10, &on_msg);"""
code(s, 0.62, 1.32, 7.55, sub, size=9.4, highlight=[3, 12, 17])

paras(s, 8.45, 1.32, 4.25, 3.60, [
    ("签名必须能接 const Msg::SharedPtr", {"color": C["navy"], "bold": True, "size": 10.8}),
    ("按值接、按 const& 接都行。接 const Msg& 也行（内部会解引用），但拿不到指针就没法零拷贝转发。",
     {"color": C["gray"], "size": 9.9}),
    ("lambda 是最推荐的", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("能捕获、能内联、读起来就是「收到消息干什么」。只有一行逻辑时直接写在 lambda 里。",
     {"color": C["gray"], "size": 9.9}),
    ("回调在 spin 线程里执行", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("不是回调时另起线程。多线程执行器是另一件事（E20）。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=5)

table(s, 0.62, 5.05, 12.08, [3.55, 3.05, 5.48], [
    ["回调参数写法", "能不能改消息", "什么时候用"],
    ["const Msg::SharedPtr msg", "不能（消息是 const）", "默认选择；要转发、要存起来就按值接指针"],
    ["const Msg& msg", "不能", "只读字段、不转发，写法最省事"],
    ["Msg::UniquePtr msg", "能（拿到所有权）", "要就地修改或移动语义接管，配合 take() 用"],
], size=9.6, row_h=0.62)

# ============ 14 this 与生命周期 ============
s = blank(prs); y = body_head(s, "订阅", "捕获 [this] 之前，先想清楚这个对象能活多久", lecture=LEC)
cap = """// ✗ 错：捕获局部变量的引用，回调触发时它早没了
void Listener::setup() {
  std::string prefix = "hi";
  sub_ = create_subscription<std_msgs::msg::String>(
      "chatter", 10,
      [&prefix](const std_msgs::msg::String::SharedPtr m) {   // 悬垂引用
        RCLCPP_INFO(get_logger(), "%s %s", prefix.c_str(), m->data.c_str());
      });
}

// ✓ 对：按值捕获，或用 shared_from_this() 续命
auto self = shared_from_this();          // 节点必须由 shared_ptr 持有
timer_ = create_wall_timer(1s, [self] { self->tick(); });"""
code(s, 0.62, 1.32, 7.55, cap, size=9.2, highlight=[5, 11])

paras(s, 8.45, 1.32, 4.25, 3.40, [
    ("为什么 [this] 在成员函数里通常是安全的", {"color": C["navy"], "bold": True, "size": 10.4}),
    ("因为 sub_、timer_ 是节点的成员：节点析构 → 成员析构 → 接口注销 → 回调不可能再被调用。生命周期是绑在一起的。",
     {"color": C["gray"], "size": 9.8}),
    ("真正会出事的是这两类", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("① 捕获局部变量的引用 / 指针（上面那段）；② 把 this 或 &引用 交给了别的线程、别的回调对象。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)

text(s, 0.62, 3.60, 7.55, 0.55,
     "shared_from_this() 的前提：节点必须是 make_shared 造出来的，否则抛 bad_weak_ptr。\n"
     "所以 06 页那条「别用 new」不是风格问题，是能不能用它的前提。",
     size=9.6, color=C["gray"], line_spacing=1.3)
table(s, 0.62, 4.45, 7.55, [2.45, 1.45, 3.65], [
    ["捕获写法", "安全吗", "说明"],
    ["[this]", "通常安全", "接口是成员时成立；跨线程/跨对象传递就不成立"],
    ["[&local]", "不安全", "局部量先于回调销毁，读到的是已释放内存"],
    ["[local]", "安全", "拷贝一份，代价是一次字符串拷贝"],
    ["[self = shared_from_this()]", "安全但有代价", "延长节点寿命，退出时可能延迟析构"],
], size=9.4, row_h=0.52)

# ============ 15 回调阻塞（伏笔 E20） ============
s = blank(prs); y = body_head(s, "并发", "一个慢回调，能把整条控制回路拖死", lecture=LEC)
text(s, 0.62, 1.26, 12.08, 0.26,
     "场景：10 ms 定时器（100 Hz 控制回路）+ 一个订阅回调里做点云配准，耗时 80 ms",
     size=10.8, color=C["ink"], bold=True)

tx0, tx1 = 1.45, 12.35
N = 20
def tx(i):
    return tx0 + i * (tx1 - tx0) / N

AX = 3.50          # 轴线 y

# 阻塞区间底衬（先画，后被刻度覆盖）
rect(s, tx(3), AX - 0.78, tx(11) - tx(3), 0.78, fill="F8DCD0")
text(s, tx(3) + 0.10, AX - 1.12, 4.60, 0.26,
     "配准回调占住执行器 80 ms（第 30–110 ms）", size=9.8, color=AMBER, bold=True)

# 期望：蓝色竖条（轴上），被挤掉的用橙色
for i in range(N + 1):
    miss = 3 < i < 11
    rect(s, tx(i) - 0.025, AX - 0.32, 0.05, 0.32, fill=AMBER if miss else C["blue"])
text(s, 0.62, AX - 0.30, 0.75, 0.26, "期望", size=9.8, color=C["blue"], bold=True,
     align=PP_ALIGN.RIGHT)
text(s, 1.45, AX - 0.72, 1.80, 0.24, "定时器每 10 ms 一次", size=9.0, color=C["blue"])

# 轴线
line(s, tx0 - 0.30, AX, tx1 - tx0 + 0.30, 0, color=C["gray_foot"], width=1.5)
for i in range(N + 1):
    line(s, tx(i), AX, 0, 0.07, color=C["gray_foot"], width=1.0)
text(s, tx0 - 0.32, AX + 0.10, 1.10, 0.22, "0", size=8.8, color=C["gray_foot"], font=MONO)
text(s, tx1 - 0.55, AX + 0.10, 1.10, 0.22, "200 ms", size=8.8, color=C["gray_foot"], font=MONO)

# 实际：绿色竖条（轴下）
for i in [0, 1, 2, 11, 12, 13]:
    rect(s, tx(i) - 0.035, AX + 0.08, 0.07, 0.36, fill=GREEN)
text(s, 0.62, AX + 0.12, 0.75, 0.26, "实际", size=9.8, color=GREEN, bold=True,
     align=PP_ALIGN.RIGHT)
text(s, 1.45, AX + 0.56, 8.20, 0.26,
     "只执行了 6 次：橙色 7 次触发被挤掉或积压在队列里，绿色为实际执行时刻",
     size=9.6, color=GREEN, bold=True)

paras(s, 0.62, 4.55, 6.05, 2.55, [
    ("丢的不只是「次数」", {"color": C["navy"], "bold": True, "size": 11.2}),
    ("100 Hz 的控制回路变成 12 Hz，机器人在这 80 ms 里按旧指令走 —— 差速底盘 0.5 m/s 就是 4 cm 的偏差，还没算上控制器的相位滞后。",
     {"color": C["gray"], "size": 10.2}),
    ("更糟的是「积压」", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("队列深度 10 意味着最多囤 10 条；囤满了新的直接丢。你看到的现象是「延迟越来越大然后突然跳一下」。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

paras(s, 7.00, 4.55, 5.70, 2.55, [
    ("三条止血办法（E20 展开）", {"color": C["navy"], "bold": True, "size": 11.2}),
    ("① 把重活挪出去：回调只把消息塞进队列，工作线程慢慢算。", {"color": C["gray"], "size": 10.2}),
    ("② 拆回调组 + 多线程执行器：控制回路和感知各走一个线程。", {"color": C["gray"], "size": 10.2}),
    ("③ 控制回路本身用实时约束写：不分配内存、不加锁、不打印、不阻塞。", {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=5)

# ============ 16 QoS 三策略 ============
s = blank(prs); y = body_head(s, "QoS", "QoS 就是三个旋钮：可靠吗、留几条、走了还给不给", lecture=LEC)
knobs = [("Reliability", "可靠性", "RELIABLE：丢了重传，一定到（TCP 味）\nBEST_EFFORT：丢了就丢了（UDP 味）\n\n默认：RELIABLE", C["blue"]),
         ("History", "历史深度", "KEEP_LAST(depth)：只留最近 N 条\nKEEP_ALL：全留，内存自己看着办\n\n默认：KEEP_LAST(10)", PURPLE),
         ("Durability", "持久性", "VOLATILE：晚来的收不到之前的\nTRANSIENT_LOCAL：给晚来的补最后 N 条\n\n默认：VOLATILE", AMBER)]
for i, (en, cn, d, col) in enumerate(knobs):
    cx = 0.62 + i * 4.10
    rect(s, cx, 1.32, 3.85, 2.05, fill=C["card_bg"], radius=True)
    rect(s, cx, 1.32, 3.85, 0.06, fill=col)
    text(s, cx + 0.22, 1.46, 3.40, 0.28, en, size=12.0, color=col, bold=True, font=MONO)
    text(s, cx + 0.22, 1.78, 3.40, 0.26, cn, size=10.0, color=C["gray_foot"], bold=True)
    text(s, cx + 0.22, 2.12, 3.45, 1.15, d, size=9.6, color=C["ink"], line_spacing=1.32)

table(s, 0.62, 3.60, 7.35, [2.10, 2.55, 2.70], [
    ["", "默认（create_publisher 传 10）", "传感器数据预设 SensorDataQoS"],
    ["Reliability", "RELIABLE", "BEST_EFFORT"],
    ["History", "KEEP_LAST (10)", "KEEP_LAST (5)"],
    ["Durability", "VOLATILE", "VOLATILE"],
], size=9.6, row_h=0.54)
text(s, 0.62, 5.85, 7.35, 0.95,
     "深度不是「缓冲区大小」那么简单：它同时是「发送队列」和「接收队列」的上限。\n"
     "控制指令用 depth=1（只要最新），传感器用 5~10，地图/静态数据用 TRANSIENT_LOCAL。",
     size=9.8, color=C["gray"], line_spacing=1.35)

paras(s, 8.20, 3.60, 4.50, 3.30, [
    ("为什么默认是 RELIABLE", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("话题默认按「不能丢」设计，因为大多数业务消息丢了就是 bug。但激光、图像这类 30 Hz 的数据流，重传只会让延迟越堆越高 —— 所以驱动一律 BEST_EFFORT。",
     {"color": C["gray"], "size": 9.9}),
    ("TRANSIENT_LOCAL 的典型用法", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("地图、机器人描述、静态 tf：发布者只发一次，晚启动的订阅者也要能拿到。这时必须 TRANSIENT_LOCAL，否则你永远在等一条已经发过的消息。",
     {"color": C["gray"], "size": 9.9}),
    ("深度不是越大越好", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("depth=100 不是「更保险」，是「允许积压 100 条旧数据」。控制回路要的是最新值，深度大只会让你拿到越来越旧的指令。",
     {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=5)

# ============ 17 QoS 代码 ============
s = blank(prs); y = body_head(s, "QoS", "代码里怎么写：链式调用，或者直接用预设", lecture=LEC)
qos = """// 默认：KeepLast(10) + Reliable + Volatile
auto qos = rclcpp::QoS(10);

qos.reliable();              // 或 .best_effort()
qos.transient_local();       // 或 .durability_volatile()
qos.keep_all();              // 或 rclcpp::QoS(rclcpp::KeepLast(1))

pub_ = this->create_publisher<std_msgs::msg::String>("chatter", qos);

// 传感器数据：BestEffort + KeepLast(5) + Volatile
sub_ = this->create_subscription<sensor_msgs::msg::LaserScan>(
    "scan", rclcpp::SensorDataQoS(),
    [this](const sensor_msgs::msg::LaserScan::SharedPtr m) { on_scan(m); });

// 只要最新一条控制指令
cmd_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
    "cmd_vel", rclcpp::QoS(rclcpp::KeepLast(1)), on_cmd);"""
code(s, 0.62, 1.32, 7.85, qos, size=8.6, highlight=[5, 13, 18])

table(s, 8.75, 1.32, 3.95, [1.85, 2.10], [
    ["预设", "等价于"],
    ["SensorDataQoS()", "BE + KL(5) + Volatile"],
    ["SystemDefaultsQoS()", "Reliable + KL(10)"],
    ["ParametersQoS()", "Reliable + KL(1000)"],
    ["ServicesQoS()", "Reliable + KL(10)"],
    ["KeepAll()", "Reliable + KeepAll"],
], size=8.8, row_h=0.52)
paras(s, 8.75, 4.75, 3.95, 2.20, [
    ("优先用预设", {"color": C["navy"], "bold": True, "size": 10.4}),
    ("预设就是社区约定：你写 SensorDataQoS，别人一眼知道这是传感器流；手搓三个 .reliable() 反而要读半天。",
     {"color": C["gray"], "size": 9.6}),
    ("发布端与订阅端都要设", {"color": C["ink"], "bold": True, "size": 10.2}),
    ("只改一端没用 —— 兼容性由两端共同决定，下一节就是这件事。",
     {"color": C["gray"], "size": 9.6}),
], size=9.6, gap=4)

table(s, 0.62, 4.80, 7.85, [2.55, 5.30], [
    ["场景", "建议的 QoS"],
    ["控制指令 /cmd_vel", "KeepLast(1) + Reliable —— 只要最新，旧指令没用"],
    ["激光、图像、点云", "SensorDataQoS() —— 跟驱动保持一致"],
    ["地图、静态 tf、机器人描述", "KeepLast(1) + TRANSIENT_LOCAL —— 晚来的也要拿到"],
    ["参数事件 / 服务", "用预设 ParametersQoS() / ServicesQoS()，别手写"],
], size=9.2, row_h=0.50)

# ============ 18 QoS 不匹配 ============
s = blank(prs); y = body_head(s, "QoS", "不匹配不会报错，只会「连不上」，然后你以为是驱动没数据", lecture=LEC)
rect(s, 0.62, 1.40, 3.30, 1.55, fill=C["card_bg"], line=C["line"], radius=True)
text(s, 0.82, 1.53, 3.00, 0.28, "激光驱动（发布者）", size=10.4, color=C["ink"], bold=True)
text(s, 0.82, 1.87, 3.00, 0.26, "/scan", size=10.0, color=C["blue"], bold=True, font=MONO)
text(s, 0.82, 2.19, 3.00, 0.60, "Reliability: BEST_EFFORT\nDepth: 5", size=9.2,
     color=C["gray"], font=MONO, line_spacing=1.3)
rect(s, 9.40, 1.40, 3.30, 1.55, fill=C["card_bg"], line=C["line"], radius=True)
text(s, 9.60, 1.53, 3.00, 0.28, "你的节点（订阅者）", size=10.4, color=C["ink"], bold=True)
text(s, 9.60, 1.87, 3.00, 0.26, "/scan", size=10.0, color=C["blue"], bold=True, font=MONO)
text(s, 9.60, 2.19, 3.00, 0.60, "Reliability: RELIABLE\nDepth: 10", size=9.2,
     color=C["gray"], font=MONO, line_spacing=1.3)
line(s, 3.95, 2.17, 2.02, 0, color="D9DEE7", width=2.0)
line(s, 6.44, 2.17, 2.93, 0, color="D9DEE7", width=2.0)
rect(s, 6.00, 1.93, 0.48, 0.48, fill="FBE3DC", line="E8A08C", radius=True)
text(s, 6.00, 2.01, 0.48, 0.30, "✗", size=13, color=AMBER, bold=True, align=PP_ALIGN.CENTER)
text(s, 6.58, 1.96, 2.80, 0.44, "兼容性检查失败\n连接根本没有建立", size=9.4, color=AMBER,
     bold=True, line_spacing=1.3)

out_block(s, 0.62, 3.20, 6.35, 1.62, [
    "[WARN] [1730...] [listener]: New subscription",
    "  discovered on topic '/scan', offering",
    "  incompatible QoS. No messages will be",
    "  received from it. Last incompatible",
    "  policy: RELIABILITY_QOS_POLICY",
], size=8.4, label="命令结构：运行期的 WARN，注意它不是 ERROR", accent=AMBER)
out_block(s, 7.15, 3.20, 5.55, 1.62, [
    "$ ros2 topic info /scan -v",
    "Publisher count: 1",
    "  Reliability: BEST_EFFORT",
    "Subscription count: 1",
    "  Reliability: RELIABLE",
], size=8.4, label="命令结构：先看这一条，比读代码快")

paras(s, 0.62, 5.00, 6.35, 1.90, [
    ("兼容规则只有一条", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("订阅者要求的，不能强于发布者提供的。RELIABLE 订阅者接 BEST_EFFORT 发布者 = 不兼容；反过来 BEST_EFFORT 订阅者接 RELIABLE 发布者 = 兼容（它自愿降级）。",
     {"color": C["gray"], "size": 9.9}),
    ("Durability 同理：TRANSIENT_LOCAL 订阅者接 VOLATILE 发布者也不兼容。", {"color": C["gray"], "size": 9.9}),
], size=9.9, gap=4)
paras(s, 7.15, 5.00, 5.55, 1.90, [
    ("排查顺序（照这个来，五分钟能定位）", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("① ros2 topic hz /scan 有没有数 → ② ros2 topic info -v 看两端 QoS → ③ 改订阅端跟着驱动走 → ④ 再确认 tf 时间戳。",
     {"color": C["gray"], "size": 9.9}),
    ("90% 的「收不到激光」都是这一步，而不是你的代码写错了。", {"color": C["ink"], "size": 9.9}),
], size=9.9, gap=4)

# ============ 19 参数 ============
s = blank(prs); y = body_head(s, "参数", "参数必须先声明，才能读；类型在声明时定死", lecture=LEC)
pm = """// 声明：类型 + 默认值。没声明就 get 会抛 ParameterNotDeclaredException
rate_hz_  = this->declare_parameter<double>("rate_hz", 2.0);
frame_id_ = this->declare_parameter<std::string>("frame_id", "base_link");
debug_    = this->declare_parameter<bool>("debug", false);

// 读取
double r = this->get_parameter("rate_hz").as_double();

// 批量声明同类型
this->declare_parameters<double>({{"kp", 1.0}, {"ki", 0.0}, {"kd", 0.05}});"""
code(s, 0.62, 1.32, 7.55, pm, size=9.4, highlight=[2, 3, 4])

out_block(s, 0.62, 3.05, 7.55, 1.55, [
    "$ ros2 param list /talker",
    "  qos_overrides./parameter_events.publisher.depth",
    "  qos_overrides./parameter_events.publisher.reliability",
    "  rate_hz",
    "  use_sim_time   # rate_hz 是你 declare 的，其余是节点自带的",
], size=8.6, label="Jazzy 实测：declare 过的参数会出现在这里")
out_block(s, 0.62, 4.75, 7.55, 1.00, [
    "$ ros2 param get /talker rate_hz",
    "Double value is: 2.0",
], size=8.8, label="Jazzy 实测")
out_block(s, 0.62, 5.90, 7.55, 1.00, [
    "$ ros2 param set /talker rate_hz 5.0",
    "Set parameter successful",
], size=8.8, label="命令结构：改完立刻生效（要挂回调才会重建定时器）")

paras(s, 8.45, 1.32, 4.25, 6.10, [
    ("四种来源，优先级从高到低", {"color": C["navy"], "bold": True, "size": 10.6}),
    ("① 命令行 --ros-args -p rate_hz:=5.0\n② launch 的 parameters=[...]\n③ yaml 参数文件\n④ declare_parameter 里的默认值",
     {"color": C["gray"], "size": 9.8, "line_spacing": 1.35}),
    ("类型对不上会直接失败", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("声明成 double，传 \"abc\" 会被拒；传整数 2 可以（rcl 会转成 2.0）。反过来声明成 int 传 2.5 就报错。",
     {"color": C["gray"], "size": 9.8}),
    ("use_sim_time 是系统参数", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("rclcpp 自动声明，不用你写；设成 true 后 now() 读 /clock 话题。仿真里忘了设，tf 会全线时间错乱（E21）。",
     {"color": C["gray"], "size": 9.8}),
    ("参数不是配置文件的替代品", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("它是「运行时可改的旋钮」。真正的配置（坐标系、串口名）该走 yaml；参数用来调增益、调频率。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)

# ============ 20 参数回调 ============
s = blank(prs); y = body_head(s, "参数", "改参数要生效，得挂一个 on_set_parameters 回调", lecture=LEC)
pc = """param_cb_ = this->add_on_set_parameters_callback(
    [this](const std::vector<rclcpp::Parameter>& ps) {
      rcl_interfaces::msg::SetParametersResult res;
      res.successful = true;
      for (const auto& p : ps) {
        if (p.get_name() != "rate_hz") continue;
        if (p.as_double() <= 0.0) {
          res.successful = false;
          res.reason = "rate_hz must be > 0";
          return res;                       // 拒绝，参数保持原值
        }
        rate_hz_ = p.as_double();
        timer_->cancel();
        timer_ = this->create_wall_timer(
            std::chrono::duration<double>(1.0 / rate_hz_),
            std::bind(&Talker::on_timer, this));
      }
      return res;
    });"""
code(s, 0.62, 1.32, 7.85, pc, size=8.8, highlight=[9, 13, 14])

out_block(s, 0.62, 4.75, 7.85, 1.35, [
    "$ ros2 param set /talker rate_hz 10.0",
    "Set parameter successful",
    "$ ros2 param set /talker rate_hz -1.0",
    "Setting parameter failed: rate_hz must be > 0",
], size=8.6, label="Jazzy 实测")
callout(s, 0.62, 6.25, 7.85, 0.75,
        [("注意 res.reason 会原样回到命令行：", {"color": C["blue"], "bold": True}),
         ("写清楚「为什么不行」，比写一句 invalid 有用得多 —— 这是给人看的错误信息。", {})],
        tone="blue", size=10.0)

paras(s, 8.75, 1.32, 3.95, 6.10, [
    ("它只是「校验 + 通知」", {"color": C["navy"], "bold": True, "size": 10.4}),
    ("参数值本身由 rclcpp 先写进去，再调你的回调；返回 successful=false 才回滚。所以校验逻辑必须自己写，别指望框架。",
     {"color": C["gray"], "size": 9.7}),
    ("改周期只能重建定时器", {"color": C["ink"], "bold": True, "size": 10.2}),
    ("TimerBase 没有 set_period()。cancel 掉旧的，再 create 一个 —— 所以 timer_ 必须是成员，否则新定时器一出门就被析构。",
     {"color": C["gray"], "size": 9.7}),
    ("回调句柄必须存住", {"color": C["ink"], "bold": True, "size": 10.2}),
    ("param_cb_ 被丢弃 = 回调失效，且不报错。这是 09 页那个成员存在的理由。",
     {"color": C["gray"], "size": 9.7}),
    ("只在 set 时触发", {"color": C["ink"], "bold": True, "size": 10.2}),
    ("declare 的默认值不走这个回调。所以默认值必须自己保证合法。",
     {"color": C["gray"], "size": 9.7}),
], size=9.7, gap=5)

# ============ 21 日志 ============
s = blank(prs); y = body_head(s, "日志", "五个级别、三个变体，日志不是 printf", lecture=LEC)
table(s, 0.62, 1.32, 6.10, [2.35, 1.55, 2.20], [
    ["宏", "级别", "什么时候用"],
    ["RCLCPP_DEBUG", "DEBUG", "默认不输出，查问题时开"],
    ["RCLCPP_INFO", "INFO", "状态变化：起来了、参数改了"],
    ["RCLCPP_WARN", "WARN", "能继续跑，但不对劲"],
    ["RCLCPP_ERROR", "ERROR", "这一步失败了"],
    ["RCLCPP_FATAL", "FATAL", "进程要退出"],
], size=9.4, row_h=0.58)
lg = """auto logger = this->get_logger();

RCLCPP_INFO(logger, "count=%zu rate=%.1f", count_, rate_hz_);
RCLCPP_INFO_STREAM(logger, "msg: " << msg.data);
RCLCPP_WARN_THROTTLE(logger, *this->get_clock(), 1000,
                     "队列积压 %zu", n);
RCLCPP_ERROR_ONCE(logger, "控制器未就绪");"""
code(s, 0.62, 5.05, 6.10, lg, size=9.0, highlight=[5, 7])

paras(s, 7.10, 1.32, 5.60, 6.10, [
    ("THROTTLE 和 ONCE 是救命的两个", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("10 Hz 回调里打一条 INFO，一秒钟 10 行，终端滚得看不见别的东西，还占 CPU。THROTTLE 按毫秒限流，ONCE 只打第一次。",
     {"color": C["gray"], "size": 10.0}),
    ("注意 THROTTLE 的第二个参数是 clock", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("不是 logger。写 *this->get_clock() 而不是 get_clock()，因为宏要的是引用。仿真时间下它会跟着 /clock 走。",
     {"color": C["gray"], "size": 10.0}),
    ("日志去哪了", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("一路 stderr（终端看到的），一路 /rosout 话题（rqt_console、ros2 bag 能收）。所以日志也是数据，别打无意义的东西。",
     {"color": C["gray"], "size": 10.0}),
    ("打开 DEBUG", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("ros2 run demo_pkg talker --ros-args --log-level debug；只开某个节点：--log-level talker:=debug。launch 里用 ros2 launch … --log-level debug。",
     {"color": C["gray"], "size": 10.0}),
    ("别用 printf / std::cout", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("日志宏自带时间戳、级别、节点名，还会进 /rosout；printf 只有一行字，混在几百行里既找不到也没法按级别过滤。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=6)

# ============ 22 launch ============
s = blank(prs); y = body_head(s, "launch", "launch 文件就是一个函数，返回「要启动什么」", lecture=LEC)
lc = """from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    rate = LaunchConfiguration("rate")
    return LaunchDescription([
        DeclareLaunchArgument("rate", default_value="2.0",
                              description="发布频率 Hz"),
        Node(package="demo_pkg", executable="talker",
             name="talker", output="screen",
             parameters=[{"rate_hz": rate}]),
        Node(package="demo_pkg", executable="listener",
             name="listener", output="screen"),
    ])"""
code(s, 0.62, 1.32, 7.65, lc, size=9.0, highlight=[8, 10, 12, 15])
out_block(s, 0.62, 4.72, 7.65, 1.85, [
    "$ ros2 launch demo_pkg demo.launch.py rate:=10.0",
    "[INFO] [launch]: All log files can be found below /home/you/.ros/log/...",
    "[INFO] [launch]: Default logging verbosity is set to INFO",
    "[INFO] [talker-1]: process started with pid [24117]",
    "[INFO] [listener-2]: process started with pid [24119]",
    "[talker-1] [INFO] [1730...] [talker]: talker up: 10.0 Hz",
], size=8.4, label="命令结构：两个进程 + 各自的日志前缀")

paras(s, 8.55, 1.32, 4.15, 6.10, [
    ("三件事，别混", {"color": C["navy"], "bold": True, "size": 10.8}),
    ("DeclareLaunchArgument 声明一个可传的参数；LaunchConfiguration 在别处引用它；Node 描述一个进程。",
     {"color": C["gray"], "size": 9.8}),
    ("函数名不能改", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("必须叫 generate_launch_description，launch 靠这个名字找入口。返回的 LaunchDescription 是一棵「动作树」，launch 自己决定执行顺序。",
     {"color": C["gray"], "size": 9.8}),
    ("output=\"screen\" 别省", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("不加它，节点日志被 launch 吞掉，你只会看到「进程起来了」，看不到它在报错。",
     {"color": C["gray"], "size": 9.8}),
    ("launch 只是「进程管理器」", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("它不改你的代码，只是把命令行参数、环境、启动顺序写成文件。所以 launch 能做的事，手敲命令都能做。",
     {"color": C["gray"], "size": 9.8}),
    ("两个好用的排查命令", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("ros2 launch demo_pkg demo.launch.py --show-args 列出所有可传参数；--print 只打印将要执行的命令，不真的启动。",
     {"color": C["gray"], "size": 9.8}),
    ("什么时候还用手敲", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("只起一个节点、只改一个参数时，ros2 run 更快。launch 的价值在「两个以上」和「参数要记住」。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)

# ============ 23 launch 进阶 ============
s = blank(prs); y = body_head(s, "launch", "yaml 管参数、remap 改名、namespace 分身", lecture=LEC)
yaml = """# config/params.yaml
/talker:
  ros__parameters:
    rate_hz: 5.0
    frame_id: base_link"""
code(s, 0.62, 1.32, 6.05, yaml, size=9.4, highlight=[2])
lc2 = """params = PathJoinSubstitution([
    FindPackageShare("demo_pkg"), "config", "params.yaml"])

Node(package="demo_pkg", executable="talker",
     parameters=[params, {"frame_id": "odom"}],   # 后者覆盖前者
     remappings=[("chatter", "cmd_vel")],
     namespace="robot1")"""
code(s, 0.62, 2.85, 6.05, lc2, size=9.0, highlight=[5, 6, 7])
out_block(s, 0.62, 5.20, 6.05, 1.70, [
    "$ ros2 node list",
    "/robot1/talker",
    "$ ros2 topic list",
    "/robot1/cmd_vel      # remap 之后的名字",
    "/robot1/parameter_events",
    "/rosout",
], size=8.4, label="命令结构：namespace 把名字都套了一层")

paras(s, 7.00, 1.32, 5.70, 6.10, [
    ("yaml 的键是节点名", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("/talker 带斜杠是绝对名，重命名节点就失效；写 talker（不带 /）则跟着命名空间走。多个节点共用一份 yaml 时，用不带 / 的写法。",
     {"color": C["gray"], "size": 10.0}),
    ("parameters 列表是覆盖关系", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("左边先应用、右边后应用，后者赢。所以「文件给默认值、launch 里写特例」这个顺序是故意的。",
     {"color": C["gray"], "size": 10.0}),
    ("namespace 让一个包起多份", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("namespace=\"robot1\" 之后，节点名变 /robot1/talker，相对话题变 /robot1/chatter。多机、多实例全靠它。",
     {"color": C["gray"], "size": 10.0}),
    ("remap 只改这一处", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("chatter → cmd_vel 之后，代码里还写着 chatter，实际收发在 cmd_vel。接别人的包时不用改源码。",
     {"color": C["gray"], "size": 10.0}),
    ("数据文件必须 install", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("FindPackageShare 找的是 install/share/<包名>/config/params.yaml，所以 03 页那行 install(DIRECTORY config …) 是前提。",
     {"color": C["gray"], "size": 10.0}),
    ("文件还是命令行", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("调参阶段用命令行（改一次试一次）；定下来的用 yaml（进 git、可复现）。两边都写，命令行覆盖文件。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=6)

# ============ 24 编译与运行 ============
s = blank(prs); y = body_head(s, "运行", "colcon build 之后必须 source，否则 ros2 run 找不到包", lecture=LEC)
out_block(s, 0.62, 1.32, 6.55, 2.55, [
    "$ cd ws && colcon build --packages-select demo_pkg",
    "Starting >>> demo_pkg",
    "Finished <<< demo_pkg [2.4s]",
    "Summary: 1 package finished [2.7s]",
    "$ source install/setup.bash",
    "$ ros2 run demo_pkg talker",
    "[INFO] [...] [talker]: talker up: 2.0 Hz",
], size=8.6, label="Jazzy 实测")
paras(s, 0.62, 4.10, 6.55, 2.10, [
    ("--packages-select 只编一个包", {"color": C["navy"], "bold": True, "size": 10.6}),
    ("工作空间里有二十个包时，全量编译要几分钟。只改了一个包就只编它 —— 但依赖它的包要 --packages-up-to。",
     {"color": C["gray"], "size": 9.8}),
    ("--symlink-install 值得开", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("python、launch、yaml、urdf 这些不编译的文件用软链装过去，改完不用重编。C++ 改了仍然要重编。",
     {"color": C["gray"], "size": 9.8}),
], size=9.8, gap=5)
callout(s, 0.62, 6.35, 6.55, 0.68,
        [("找不到包时的排查顺序：", {"color": C["blue"], "bold": True}),
         ("ros2 pkg executables demo_pkg → 空？说明没 source，或没装到 lib/${PROJECT_NAME}。", {})],
        tone="blue", size=9.8)

paras(s, 7.55, 1.32, 5.15, 6.10, [
    ("三个终端，各自 source", {"color": C["navy"], "bold": True, "size": 11.0}),
    ("source 是改当前 shell 的环境变量，不是全局设置。新开一个终端，一切归零 —— 这是新手最常见的「明明刚才还能跑」。",
     {"color": C["gray"], "size": 10.0}),
    ("把两行写进 ~/.bashrc", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("source /opt/ros/jazzy/setup.bash\nsource ~/ws/install/setup.bash",
     {"font": MONO, "size": 9.0, "color": C["blue"], "line_spacing": 1.3}),
    ("顺序不能反（05 页的 overlay），而且工作空间路径写死在里面，换目录要改。",
     {"color": C["gray"], "size": 10.0}),
    ("编译报错先看第一个", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("colcon 会把几十个包的输出混在一起，用 --event-handlers console_direct+ 看实时输出，或者直接进包的目录单独 cmake。",
     {"color": C["gray"], "size": 10.0}),
    ("改不动了就全清一遍", {"color": C["ink"], "bold": True, "size": 10.4}),
    ("rm -rf build install log 之后重编。八成「莫名其妙编不过」都是增量构建留下的脏产物，尤其改了 CMakeLists 或 msg 定义之后。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=6)

# ============ 25 调试 ============
s = blank(prs); y = body_head(s, "调试", "五个命令，覆盖节点、话题、参数、拓扑", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [3.55, 4.30, 4.23], [
    ["命令", "回答什么问题", "典型输出/用法"],
    ["ros2 node list / info", "这个节点订了什么、发了什么、开了哪些服务", "Publishers: /chatter"],
    ["ros2 topic list / echo", "话题上到底有没有数据、字段长什么样", "ros2 topic echo /chatter --once"],
    ["ros2 topic hz / bw", "频率对不对、带宽多少", "average rate: 2.001"],
    ["ros2 topic info -v", "两端 QoS 是否兼容", "Reliability: BEST_EFFORT"],
    ["ros2 param list / get / set", "参数有没有声明、值是多少、能不能改", "ros2 param get /talker rate_hz"],
], size=9.4, row_h=0.62)
out_block(s, 0.62, 5.05, 6.35, 1.90, [
    "$ ros2 node info /talker",
    "  Publishers:",
    "    /chatter: std_msgs/msg/String",
    "    /parameter_events: rcl_interfaces/msg/ParameterEvent",
    "    /rosout: rcl_interfaces/msg/Log",
    "  Service Servers:",
    "    /talker/describe_parameters: ...",
], size=8.2, label="命令结构（节选）")
paras(s, 7.15, 5.05, 5.55, 1.95, [
    ("rqt_graph 一眼看拓扑", {"color": C["navy"], "bold": True, "size": 10.4}),
    ("节点是圈、话题是箭头，断开的箭头就是 QoS 不匹配或命名空间写错。比逐个 topic echo 快得多。",
     {"color": C["gray"], "size": 9.6}),
    ("ros2 bag record -a 把现场录下来", {"color": C["ink"], "bold": True, "size": 10.0}),
    ("事后回放复现，比在现场猜快十倍。录的时候别忘了 -a，只录你想到的话题往往会漏。",
     {"color": C["gray"], "size": 9.6}),
], size=9.6, gap=4)

# ============ 26 编译错误现场 ============
s = blank(prs); y = body_head(s, "排错", "四个报错，覆盖编译、链接、运行三关", lecture=LEC)
errs = [("fatal error: rclcpp/rclcpp.hpp: No such file",
         "编译期。target 没链接 rclcpp::rclcpp（或漏了 find_package），include 路径没进来。", C["blue"]),
        ("undefined reference to rclcpp::Node::Node(...)",
         "链接期。头文件找到了、声明有了，但没链上库 —— target_link_libraries 里漏了 rclcpp。这就是 D17 讲的「编过、链挂」。", PURPLE),
        ("no matching function for call to create_subscription<...>",
         "lambda 签名不对。多半是参数写成了 std_msgs::msg::String（漏 SharedPtr），或者捕获列表写错导致不是可调用对象。", AMBER),
        ("ParameterNotDeclaredException: parameter 'rate_hz'",
         "运行期。get_parameter 之前没 declare_parameter。rclcpp 不允许「隐式参数」，这是和 ROS1 最大的区别之一。", GREEN)]
yy = 1.30
for e, d, col in errs:
    rect(s, 0.62, yy, 12.08, 1.18, fill=C["white"], line=C["line"], radius=True)
    rect(s, 0.62, yy, 0.06, 1.18, fill=col)
    text(s, 0.84, yy + 0.13, 11.70, 0.28, e, size=9.4, color=col, bold=True, font=MONO)
    text(s, 0.84, yy + 0.50, 11.60, 0.58, d, size=9.8, color=C["gray"], line_spacing=1.3)
    yy += 1.28

callout(s, 0.62, 6.50, 12.08, 0.72,
        [("读 rclcpp 报错的诀窍：", {"color": C["blue"], "bold": True}),
         ("模板报错几百行，第一个 error 往上数三行才是真因；「No such file」永远是配置问题，不是代码问题。", {})],
        tone="blue", size=10.2)

# ============ 27 三个坑 ============
s = blank(prs); y = body_head(s, "排错", "三个坑，占了新手期 80% 的时间", lecture=LEC)
three_cards(s, 1.32, [
    ("回调里做重活", "症状：定时器越来越不准、消息延迟越来越大",
     "单线程执行器里，一个 80 ms 的回调让 100 Hz 回路掉到 12 Hz。\n\n"
     "判断方法：在回调首尾打时间戳，看间隔。\n\n"
     "解法：重活挪到工作线程，或拆回调组 + 多线程执行器（E20）。\n\n一句话：回调是「收货」，不是「加工」。", C["blue"]),
    ("QoS 不匹配", "症状：ros2 topic hz 有数，我的节点就是收不到",
     "发布者 BEST_EFFORT、订阅者 RELIABLE，连接根本不建立，只有一条 WARN。\n\n"
     "判断方法：ros2 topic info /scan -v 对比两端。\n\n"
     "解法：订阅端跟着驱动走，用 SensorDataQoS()。\n\n一句话：QoS 不是「我的偏好」，是「必须兼容的协议」。", AMBER),
    ("参数没声明就 get", "症状：节点一启动就抛异常退出",
     "get_parameter 对未声明的名字直接抛 ParameterNotDeclaredException，不是返回默认值。\n\n"
     "判断方法：异常信息里有参数名。\n\n"
     "解法：一律 declare_parameter<T>(name, default)，再 get。\n\n一句话：参数先声明，再使用 —— 和变量一个道理。", GREEN),
], h=3.70, size=11.4)
callout(s, 0.62, 5.30, 12.08, 1.55,
        [("这三个坑的共同点：", {"color": C["blue"], "bold": True}),
         ("都不会给你「明确的错误」。回调阻塞只是变慢，QoS 不匹配只是没有数据，参数问题要到运行期才炸。\n"
          "所以 ROS2 调试的核心不是读栈，而是「量」—— 量频率、量延迟、量 QoS、量时间戳。\n"
          "这套习惯 E20 会系统化：先建立观测，再谈优化。", {})],
        tone="blue", size=10.6)

# ============ 28 常见错误清单 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture=LEC)
pitfall_rows(s, 1.22, [
    ("构造函数里写 while / sleep",
     "执行器还没转，等的东西永远不来，节点直接卡死在启动阶段。构造只建接口，逻辑放定时器或回调里。"),
    ("忘了 install launch / config 目录",
     "ros2 run 能跑、ros2 launch 报 file not found。数据文件不是编译产物，必须 install(DIRECTORY …)。"),
    ("参数回调的句柄没存成成员",
     "参数还能改，但校验和生效逻辑静默失效 —— 没有报错、没有日志，只有「怎么改了没用」。"),
    ("订阅端和驱动 QoS 对着干",
     "收不到数据却不报错。先 ros2 topic info -v，再决定用 SensorDataQoS 还是手写 QoS。"),
    ("新终端忘了 source",
     "ros2 run 说 package not found，包其实好好躺在 install 里。source 顺序：系统 → 工作空间。"),
], pitch=1.14, h=1.00)

# ============ 29 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：把 talker 改成「能调、能看、能被 launch」", lecture=LEC)
for i, (t, body) in enumerate([
        ("做一个参数化的 talker/listener 对",
         "用 ros2 pkg create 建包（依赖 rclcpp、std_msgs），把 10、11、13 页的代码敲进去：talker 的频率从参数 rate_hz 读，listener 把收到的内容打印出来。跑起来后做三件事：\n"
         "① ros2 param set /talker rate_hz 10.0，用 ros2 topic hz /chatter 确认频率真的变了；\n"
         "② 传一个非法值 -1，确认被参数回调拒绝且频率没变；\n"
         "③ 把 listener 的 QoS 改成 rclcpp::QoS(10).best_effort()，再改回 reliable，各看一次 ros2 topic info -v 的输出差异。"),
        ("写一个 launch 文件，一次拉起两个节点",
         "新建 launch/demo.launch.py：用 DeclareLaunchArgument 声明 rate，两个 Node 都 output=\"screen\"，talker 的 rate_hz 绑到这个参数；把 config/params.yaml 也接进去（frame_id 从文件读）。\n"
         "用 ros2 launch demo_pkg demo.launch.py rate:=10.0 启动，确认两条日志都在终端里。\n"
         "最后给 listener 加 namespace=\"robot2\"，用 ros2 node list 和 ros2 topic list 看话题名变成了什么，说清为什么。")]):
    ty = 1.20 + i * 2.86
    rect(s, 0.62, ty, 12.08, 2.66, fill=C["card_bg"], radius=True)
    rect(s, 0.62, ty, 12.08, 2.66, fill=None, line=C["line"], radius=True)
    text(s, 0.90, ty + 0.20, 11.58, 0.30, f"任务 {i+1} · {t}", size=14.25,
         color=C["blue"], bold=True)
    text(s, 0.90, ty + 0.64, 11.58, 1.90, body, size=11.6, color=C["ink"],
         line_spacing=1.42)
text(s, 0.62, 6.95, 12.08, 0.34,
     "提示：任务 2 里那个「为什么话题名变了」，答案就在 23 页 —— 相对名 + namespace 的拼接规则。",
     size=11.0, color=C["gray_foot"])

# ============ 30 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：服务、动作与生命周期", lecture=LEC)
rect(s, 0.62, 1.55, 12.08, 2.35, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.88, 11.30, 0.45, "19 · 服务、动作与生命周期", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.50, 11.30, 1.10,
     "Service server/client 与同步异步调用 · Action 的 goal / feedback / result / cancel\n"
     "生命周期节点四状态与回调 · 为什么长任务都用 Action",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.25, 12.08, 1.95,
        [("本讲埋的两条伏笔：", {"color": C["blue"], "bold": True}),
         ("① 07 页那个 spin 循环，下一讲会看到它的第二种用法 —— 在回调里调服务，等于让执行器等自己，\n"
          "   这是 ROS2 最经典的死锁；② 11 页说的「回调里不阻塞」，在 Action 的 feedback 里变成硬约束。\n"
          "   节点能发能收只是入门，能优雅地取消一个跑了十秒的任务，才算会写 ROS2。", {})],
        tone="blue", size=12.2)
text(s, 0.62, 6.55, 12.08, 0.40, "18 · rclcpp 基础 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
