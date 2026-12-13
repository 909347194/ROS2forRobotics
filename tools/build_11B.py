"""生成 11B-扫地机器人DWA.pptx 的基础页（详细版，页数不限）。

注意：docs 下最终交付的课件在基础页之外还有手工加工的页面（参考资料分析、
真机实测等），因此本脚本的输出页数会少于最终 PPTX。要增删页面请优先
在最终 PPTX 上用 python-pptx 做增量修改，不要直接重跑本脚本覆盖。

结构：Python 为主线在前（环境→目录→每个节点→launch→编译运行→调试），
C++ 对照在后半（一一对应 + pluginlib 插件），DWA 原理与收尾最后。
两套代码均在真实 ROS2 Jazzy（Ubuntu 24.04）上编译/运行验证。

绘图全部用 decklib 原生形状；Python/C++ 代码用各自的 token 着色。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningROS2",
                   "11B-扫地机器人DWA.pptx")
prs = new_deck()
LEC = "11B"
AMBER = "C05621"
GREEN = "1B7A3D"
PURPLE = "6A5ACD"
CYAN = "0E7490"

# ---------------- helper ----------------
LP = 1.28


def code_h(text, size, pad=0.34):
    return len(text.split("\n")) * size * LP / 72 + pad


def pycode(s, x, y, w, text, size=9.0, highlight=None, theme="light"):
    """Python 代码块（自动高度），返回底部 y。"""
    h = code_h(text, size)
    code_block(s, x, y, w, h, text, size=size, highlight=highlight, theme=theme,
               line_pt=size * LP, lang="py")
    return y + h


def cppcode(s, x, y, w, text, size=9.0, highlight=None, theme="light"):
    """C++ 代码块（自动高度），返回底部 y。"""
    h = code_h(text, size)
    code_block(s, x, y, w, h, text, size=size, highlight=highlight, theme=theme,
               line_pt=size * LP, lang="cpp")
    return y + h


def shcode(s, x, y, w, text, size=9.0, highlight=None):
    """Shell / YAML / XML 代码块（用 C++ tokenizer，够用），返回底部 y。"""
    return cppcode(s, x, y, w, text, size=size, highlight=highlight)


def rect_(s, x, y, w, h, fill=None, line=None, radius=False):
    return rect(s, x, y, w, h, fill=fill, line=line, radius=radius)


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


def hub(s, cx, cy, w, h, title, sub, color=None):
    color = color or C["blue"]
    rect(s, cx, cy, w, h, fill=C["callout_bg"], line=color, radius=True, line_w=1.5)
    text(s, cx, cy + 0.16, w, 0.32, title, size=14, color=color, bold=True,
         align=PP_ALIGN.CENTER)
    text(s, cx, cy + 0.54, w, 0.28, sub, size=10.0, color=C["gray"],
         align=PP_ALIGN.CENTER)


def steps_strip(s, y, items, h=0.92, x=0.62, w=12.08):
    n = len(items); gap = 0.22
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


def three_cards(s, y, items, h=3.5, size=10.6):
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


def part_band(s, label, title, lecture=LEC):
    """正文页页眉：PART 标签 + 标题。"""
    rect(s, 0, 0, W, 0.06, fill=C["blue"])
    text(s, 0.62, 0.22, 12.0, 0.26, f"{lecture} · {label}", size=11,
         color=C["blue"], bold=True)
    text(s, 0.62, 0.55, 12.08, 0.52, title, size=23, color=C["navy"], bold=True)
    return 1.18


def newpage(label, title):
    s = blank(prs)
    y = part_band(s, label, title)
    return s, y


# ============================================================
# PART 0 开篇
# ============================================================
s = blank(prs)
rect(s, 0, 0, W, 0.16, fill=C["blue"])
text(s, 0.72, 0.55, 11.9, 0.34, f"MODULE · 实战项目 · {LEC}", size=13,
     color=C["blue"], bold=True)
text(s, 0.70, 1.00, 11.9, 1.0, "扫地机器人 DWA 实战", size=38, color=C["navy"], bold=True)
text(s, 0.72, 2.05, 11.9, 0.5,
     "从 URDF 建模到自主避障：Python 主线跑通全栈，C++ 对照实现插件层",
     size=15, color=C["gray"])
text(s, 0.72, 2.92, 4.0, 0.32, "本讲目录", size=14, color=C["blue"], bold=True)
for i, (t, sub) in enumerate([
    ("环境与工程", "apt / rosdep / 工作空间 / 五个功能包"),
    ("Python 主线", "消息 · 描述 · 仿真 · 导航 · 启动，逐文件落地"),
    ("编译与运行", "colcon build · 一键启动 · 实测数据流"),
    ("覆盖规划与 Nav2 集成", "弓字形扫线 · waypoint 喂进导航栈 · rviz 实测"),
    ("C++ 对照", "一一对应的节点 + pluginlib 自定义 DWA critic"),
    ("DWA 原理与收尾", "速度采样 · 轨迹评分 · 调参 · 常见坑"),
]):
    yy = 3.18 + i * 0.66
    rect(s, 0.72, yy, 0.52, 0.52, fill=C["blue"], radius=True)
    text(s, 0.72, yy + 0.06, 0.52, 0.34, f"{i+1:02d}", size=13, color=C["white"],
         bold=True, align=PP_ALIGN.CENTER)
    text(s, 1.45, yy - 0.01, 6.2, 0.36, t, size=15, color=C["ink"], bold=True)
    text(s, 1.45, yy + 0.33, 10.8, 0.28, sub, size=11, color=C["gray"])

# ---- 02 项目目标与验收 ----
s, y = newpage("开篇", "这个项目要做出什么：可验收的自主避障")
three_cards(s, 1.32, [
    ("机器人本体", "差速底盘 + 2D 雷达", "URDF 描述一个两轮差速小车，ros2_control 驱动；\n激光雷达在 8×8 米房间里提供 /scan。", C["blue"]),
    ("导航能力", "建图 → 定位 → 规划 → 避障", "slam_toolbox 建图、AMCL 定位；Nav2 全局规划 + DWB 局部避障，绕开障碍箱到达目标点。", GREEN),
    ("两套代码", "Python 主线 + C++ 对照", "同一系统用两种语言各写一遍；C++ 版补上 pluginlib 自定义 DWA critic（Python 做不到）。", PURPLE),
], h=3.30)
steps_strip(s, 4.85, [
    ("① 装环境", "apt + rosdep", C["blue"]),
    ("② 编译", "colcon build", GREEN),
    ("③ 启动", "一条 launch", PURPLE),
    ("④ 验收", "rviz 里看它走", AMBER),
], h=0.85)
callout(s, 0.62, 5.95, 12.08, 1.05,
        [("验收标准：", {"color": C["blue"], "bold": True}),
         ("机器人从 (0,0) 出发，绕开两个障碍箱到达目标点；/cmd_vel 有连续速度输出，rviz 里能看到 costmap 与规划路径。两套工程都能 colcon build 通过。", {})],
        tone="blue", size=11.4)

# ---- 03 两套代码并行的意义 ----
s, y = newpage("开篇", "为什么要 Python 主线 + C++ 对照")
paras(s, 0.62, 1.32, 6.05, 5.55, [
    ("先把概念跑通，再看工程实现", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("Python 版代码短、改起来快，适合先把「节点怎么连、消息怎么流、参数怎么配」这套骨架跑通。等系统行为对了，再看 C++ 版怎么用类型和模板把同样的事写得更严谨。",
     {"color": C["gray"], "size": 10.6}),
    ("这不是「写两遍」，是两种视角", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("Python 关注「做什么」：create_publisher、call_async、参数字典。C++ 关注「怎么管」：shared_ptr 生命周期、模板类型、回调签名。同一个概念，两种语言各强调一面。",
     {"color": C["gray"], "size": 10.6}),
    ("有些东西只有 C++ 能做", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("Nav2 的插件机制只认 C++：costmap layer、DWB critic、planner、recovery 都要继承 C++ 基类并用 pluginlib 注册。想改 DWA 的评价函数，必须写 C++。这是 C++ 版不可省的理由。",
     {"color": C["gray"], "size": 10.6}),
    ("本讲怎么排", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("环境、目录、launch 两套完全相同，只讲一次；节点代码先给 Python 再给 C++ 对照，一页一页对应。DWA 原理与调参两边通用。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)
rect(s, 6.95, 1.32, 5.75, 5.55, fill=C["card_bg"], radius=True)
text(s, 7.23, 1.52, 5.20, 0.30, "对照关系一览", size=12.0, color=C["navy"], bold=True)
for i, (a, b) in enumerate([
    ("环境 / 目录 / launch", "完全相同，讲一次"),
    ("cleaning_controller.py", "→ cleaning_controller.cpp"),
    ("robot_status_node.py", "→ robot_status_node.cpp"),
    ("dwa_monitor.py", "→ dwa_monitor.cpp"),
    ("（Python 无插件）", "→ wall_hug_critic.cpp"),
]):
    ty = 2.00 + i * 0.92
    rect(s, 7.23, ty, 5.20, 0.78, fill=C["white"], line=C["line"], radius=True)
    text(s, 7.42, ty + 0.10, 4.90, 0.26, a, size=10.0, color=C["ink"], bold=True, font=MONO)
    text(s, 7.42, ty + 0.42, 4.90, 0.26, b, size=9.6, color=C["blue"])

# ============================================================
# PART 1 Python 环境
# ============================================================
s, y = newpage("环境", "环境总览：Ubuntu 24.04 + Jazzy + Gazebo Harmonic")
three_cards(s, 1.32, [
    ("ROS2 Jazzy", "机器人中间件", "发行版与 Ubuntu 24.04 绑定。rclpy / rclcpp、DDS 通信、Nav2 都从这个 apt 源装。\n\n基线：ROS2 Jazzy Jalisco", C["blue"]),
    ("Gazebo Harmonic", "物理仿真", "gz sim 跑房间世界与差速底盘；ros_gz_bridge 把 /scan、/clock 桥进 ROS2。\n\n由 ros-jazzy-ros-gz 带入", GREEN),
    ("Nav2 + ros2_control", "导航栈与底盘驱动", "Nav2 提供规划/控制/BT；ros2_control 的 diff_drive_controller 把 cmd_vel 变成轮子转速。", PURPLE),
], h=3.30, size=10.4)
shcode(s, 0.62, 4.85, 12.08, """# 一句话版本基线
Ubuntu 24.04 LTS  +  ROS2 Jazzy  +  Python 3.12  +  Gazebo Harmonic
导航栈: Nav2 (DWB 局部规划)   建图: slam_toolbox   定位: AMCL   底盘: ros2_control""", size=9.0)
callout(s, 0.62, 6.10, 12.08, 0.90,
        [("版本对齐是第一道坑：", {"color": C["blue"], "bold": True}),
         ("Jazzy 只配 Ubuntu 24.04；装错发行版会导致 apt 找不到包或 ABI 不兼容。本沙箱实测为 24.04.3 + Jazzy。", {})],
        tone="blue", size=11.2)

# ---- 05 apt 安装逐行 ----
s, y = newpage("环境", "第一步：apt 安装（每条命令为什么装）")
shcode(s, 0.62, 1.32, 7.35, """sudo apt update
sudo apt install -y ros-jazzy-desktop      # 基础桌面：rclpy/rclcpp/CLI/rviz2

# 仿真桥接：Gazebo Harmonic <-> ROS2
sudo apt install -y ros-jazzy-ros-gz \\
                    ros-jazzy-ros-gz-bridge

# 导航 / 建图 / 定位 / 底盘控制
sudo apt install -y ros-jazzy-navigation2 \\
                    ros-jazzy-nav2-bringup \\
                    ros-jazzy-slam-toolbox \\
                    ros-jazzy-ros2-control \\
                    ros-jazzy-diff-drive-controller \\
                    ros-jazzy-ros2-controllers

# 调试与可视化工具（实战必备）
sudo apt install -y ros-jazzy-rviz2 ros-jazzy-rqt \\
                    ros-jazzy-tf2-tools

# 依赖管理
sudo apt install -y python3-rosdep python3-colcon-common-extensions
sudo rosdep init && rosdep update""", size=8.7, highlight=[3, 9])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("desktop 还是 base", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("desktop 一次装齐 CLI、rviz2、rqt；base 更轻但要补装工具。实战建议 desktop，省得来回补。",
     {"color": C["gray"], "size": 10.2}),
    ("ros-gz 是桥不是仿真器", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("它把 Gazebo 的传感器消息桥成 ROS2 话题，并带来 gz sim 本体。没有它，/scan 进不了 ROS2。",
     {"color": C["gray"], "size": 10.2}),
    ("导航四件套", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("navigation2 是算法库，nav2-bringup 给现成 launch 与参数模板，slam_toolbox 建图，ros2-control 管底盘。",
     {"color": C["gray"], "size": 10.2}),
    ("调试工具别省", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rviz2 看传感器与代价地图、rqt_graph 看节点连线、tf2_tools 生成坐标树 PDF —— 这三个是排障主力。",
     {"color": C["gray"], "size": 10.2}),
    ("沙箱实测提示", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("沙箱内 HTTPS 拉 ROS 源有证书问题，改用 http 源；全套命令已在真实 24.04 + Jazzy 上执行通过，Gazebo 8.15.0 与 Nav2 1.3.14 均正常。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=7)

# ---- 06 rosdep 与工作区 ----
s, y = newpage("环境", "第二步：rosdep 与 colcon 工作空间")
shcode(s, 0.62, 1.32, 7.35, """# 1) 初始化 rosdep（首次，只需一次）
sudo rosdep init
rosdep update

# 2) 建工作空间
mkdir -p ~/sweeper_ws/src
cd ~/sweeper_ws

# 3) 按 package.xml 自动补依赖
rosdep install --from-paths src --ignore-src -r -y

# 4) 编译（symlink：改 yaml/xacro/launch 免重编）
colcon build --symlink-install
source install/setup.bash""", size=9.0, highlight=[12])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("rosdep 做什么", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("读每个包的 package.xml，把 <depend> 里声明的系统依赖一次性 apt 装上。换台机器也能一键复现。",
     {"color": C["gray"], "size": 10.2}),
    ("为什么用 --symlink-install", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("它把 install 里的配置做成指向 src 的软链接。改 nav2_params.yaml、xacro、launch 后立即生效，不用重新 colcon build —— 调参时省大量时间。",
     {"color": C["gray"], "size": 10.2}),
    ("编译范围", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("只改一个包用 colcon build --packages-select sweeper_navigation，几秒完成；全量编译也就十几秒。",
     {"color": C["gray"], "size": 10.2}),
    ("本工程实测耗时", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("沙箱上全量编译：Python 版约 5 秒，C++ 版约 24 秒（含首次生成消息）。若报 Package not found 先查 source 顺序；依赖缺失先 rosdep install 再编译。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=7)

# ---- 07 source 与环境变量 ----
s, y = newpage("环境", "source 做了什么：环境变量与 PATH")
shcode(s, 0.62, 1.32, 6.30, """# 每个新终端都要
source /opt/ros/jazzy/setup.bash     # 系统 ROS2
source ~/sweeper_ws/install/setup.bash  # 自己的工作空间

# 验证
echo $ROS_DISTRO      # jazzy
echo $AMENT_PREFIX_PATH   # 含 install 与 /opt/ros/jazzy
ros2 pkg list | grep sweeper""", size=9.0)
steps_strip(s, 3.62, [
    ("source 系统", "装 ros2 命令与库路径", C["blue"]),
    ("source 工作空间", "让自己的包能被 ros2 run 找到", GREEN),
    ("顺序：先系统后工作区", "后 source 的覆盖先 source 的", AMBER),
], h=0.95)
paras(s, 0.62, 4.85, 12.08, 2.05, [
    ("Package not found 的真相", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("新开终端忘了 source install/setup.bash，ros2 run/launch 就找不到你的包 —— 包其实好好躺在 install 里。把两行 source 写进 ~/.bashrc 可一劳永逸，但调试多版本时要小心顺序：后 source 的工作区会覆盖先前的同名包。ros2 pkg list | grep sweeper 是验证 source 是否生效最快的办法。",
     {"color": C["gray"], "size": 11.0}),
], size=11.0, gap=6)

# ---- 08 命令速查 ----
s, y = newpage("环境", "命令速查：节点 / 话题 / 服务 / 参数 / 图")
table(s, 0.62, 1.35, 12.08, [3.0, 9.08], [
    ["想看什么", "命令"],
    ["节点在不在", "ros2 node list  ·  ros2 node info /sweeper"],
    ["话题有哪些", "ros2 topic list  ·  ros2 topic hz /cmd_vel  ·  ros2 topic echo /scan"],
    ["服务有哪些", "ros2 service list  ·  ros2 service call /start_clean sweeper_msgs/srv/StartClean \"{zone_id: kitchen}\""],
    ["参数怎么读改", "ros2 param list /cleaning_controller  ·  ros2 param get /cleaning_controller battery_low_pct  ·  ros2 param set ... 10.0"],
    ["动作与类型", "ros2 action list  ·  ros2 interface show sweeper_msgs/msg/CleanZone"],
    ["节点连线图", "rqt_graph  ·  ros2 lifecycle nodes  ·  ros2 bag record -a"],
], size=9.8, row_h=0.72)
callout(s, 0.62, 6.20, 12.08, 0.80,
        [("调试顺序：", {"color": C["blue"], "bold": True}),
         ("先 node list 看节点在不在 → topic hz 看数据有没有 → rqt_graph 看连线对不对 → 最后才读代码。一次只改一个参数。", {})],
        tone="blue", size=11.2)

# ============================================================
# PART 2 Python 工程（逐文件落地）
# ============================================================
s, y = newpage("Python 工程", "项目目录：五个功能包的全貌")
shcode(s, 0.62, 1.32, 7.60, """sweeper_ws/
├── src/
│   ├── sweeper_msgs/         # 自定义消息与服务
│   │   ├── msg/CleanZone.msg, RobotStatus.msg
│   │   └── srv/StartClean.srv
│   ├── sweeper_description/  # URDF / xacro / 控制配置
│   │   ├── urdf/sweeper.xacro
│   │   ├── config/ros2_control.yaml
│   │   └── launch/description.launch.py
│   ├── sweeper_sim/          # Gazebo 世界 + 桥
│   │   ├── worlds/room.sdf
│   │   └── launch/sim.launch.py
│   ├── sweeper_navigation/   # Nav2 参数 + BT + Python 节点
│   │   ├── params/nav2_params.yaml
│   │   ├── behavior_trees/nav_bt.xml
│   │   ├── sweeper_navigation/*.py
│   │   └── launch/navigation.launch.py
│   └── sweeper_bringup/      # 总入口
│       └── launch/bringup.launch.py
├── build/  install/  log/    # colcon 生成""", size=8.5)
paras(s, 8.45, 1.32, 4.25, 5.55, [
    ("为什么要拆五个包", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("模型、仿真、导航、启动、消息各自独立。改一个包不影响其他包，便于分工和复用。",
     {"color": C["gray"], "size": 10.2}),
    ("依赖方向", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("bringup → navigation → description / msgs；sim 独立，只提供传感器数据源。",
     {"color": C["gray"], "size": 10.2}),
    ("build/install/log 不进 git", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("它们是编译产物，删掉重编就能恢复。仓库里只放 src 与 README。",
     {"color": C["gray"], "size": 10.2}),
    ("消息包必须用 CMake", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rosidl 生成接口要 ament_cmake；纯 Python 节点用 ament_python。一个工作区可以混用两种构建类型。",
     {"color": C["gray"], "size": 10.2}),
    ("实测：ament_python 的坑", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("setup.py 之外还必须有 setup.cfg 指定 script_dir=lib/<包名>，否则 ros2 run 报 No executable found（本工程真机踩到并修正）。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=7)

# ---- 10 分包原则与依赖 ----
s, y = newpage("Python 工程", "包职责与依赖方向")
hub(s, 0.62, 2.60, 2.50, 1.05, "sweeper_bringup", "总入口 launch", C["blue"])
arrow(s, 3.20, 2.98, 0.40, 0.20)
hub(s, 3.70, 2.60, 2.50, 1.05, "sweeper_navigation", "Nav2 + 三个节点", GREEN)
arrow(s, 6.28, 2.98, 0.40, 0.20, GREEN)
hub(s, 6.78, 1.75, 2.70, 0.90, "sweeper_description", "URDF / TF", PURPLE)
hub(s, 6.78, 3.10, 2.70, 0.90, "sweeper_msgs", "msg / srv", AMBER)
hub(s, 9.85, 2.60, 2.85, 1.05, "sweeper_sim", "Gazebo / 传感器（独立）", CYAN)
paras(s, 0.62, 4.35, 12.08, 2.55, [
    ("依赖怎么读", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("bringup 包含 navigation 与 sim 的 launch；navigation 用 description 的 URDF、msgs 的接口；sim 只向 ROS2 提供 /scan 与 /clock，不依赖导航 —— 所以它能单独启动调试。每个包的 package.xml 里用 <exec_depend> 把这条链声明清楚，rosdep 才能自动装齐。",
     {"color": C["gray"], "size": 11.2}),
    ("每个包必备文件", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("ament_python 包要 package.xml + setup.py + resource/<包名>；ament_cmake 包要 package.xml + CMakeLists.txt。文件名与 <name> 必须一致。",
     {"color": C["gray"], "size": 11.2}),
], size=11.2, gap=7)

# ---- 11 消息包 ----
s, y = newpage("Python 工程", "消息包：ament_cmake + rosidl 生成接口")
shcode(s, 0.62, 1.32, 6.15, """# msg/CleanZone.msg
string zone_id
float32 x
float32 y
float32 width
float32 height
float32 priority
---
# srv/StartClean.srv
string zone_id
---
bool accepted
string message""", size=9.3)
shcode(s, 0.62, 3.62, 6.15, """# CMakeLists.txt 关键三行
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/CleanZone.msg" "msg/RobotStatus.msg"
  "srv/StartClean.srv" DEPENDENCIES builtin_interfaces)
ament_export_dependencies(rosidl_default_runtime)""", size=8.6)
paras(s, 7.05, 1.32, 5.65, 5.55, [
    ("一个 .msg 一个结构体", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("CleanZone 描述一块待清扫矩形区域；RobotStatus 带电量、位置、清扫标志和时间戳。字段类型只支持 ROS2 的那一套（float32/string/builtin_interfaces/Time 等）。",
     {"color": C["gray"], "size": 10.4}),
    (".srv 用 --- 分两段", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("上半是请求、下半是响应。StartClean 请求一个 zone_id，回 accepted 与说明信息 —— 失败原因写进 message，比只回 false 有用。",
     {"color": C["gray"], "size": 10.4}),
    ("为什么消息包用 CMake", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rosidl 要生成 C++ 头文件和 Python 模块两套绑定，这个代码生成只能用 CMake 驱动。所以即使整个工作区主力是 Python，消息包也得是 ament_cmake。",
     {"color": C["gray"], "size": 10.4}),
    ("<member_of_group> 别忘了", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("package.xml 里声明 rosidl_interface_packages，否则 ros2 interface show 找不到这个接口。",
     {"color": C["gray"], "size": 10.4}),
    ("实测生成结果", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("本工程编译后 ros2 interface show sweeper_msgs/msg/CleanZone 能打印出全部六个字段；srv 的 --- 分段也正确解析。消息包用 ament_cmake 是两边工作区唯一相同的构建类型。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=7)

# ---- 12 URDF ----
s, y = newpage("Python 工程", "URDF：差速底盘 + 激光雷达")
shcode(s, 0.62, 1.32, 7.20, """<!-- sweeper.xacro 关键结构 -->
<robot name="sweeper">
  <link name="base_footprint"/>        <!-- 地面投影 -->
  <link name="base_link">              <!-- 车体 0.30x0.28x0.08 -->
    <visual><geometry><box size="0.30 0.28 0.08"/></geometry></visual>
  </link>
  <joint name="left_wheel_joint" type="continuous"> ... </joint>
  <joint name="right_wheel_joint" type="continuous"> ... </joint>
  <link name="caster"> ... </link>     <!-- 万向轮 -->
  <link name="laser_frame"> ... </link><!-- 雷达 -->
</robot>
<!-- 用 xacro:property 定义轮距/轮半径，改尺寸只改一处 -->""", size=8.7)
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("TF 树要连成一条链", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("map → odom → base_footprint → base_link → laser_frame / 轮子。断在哪一节，哪节之后的坐标就变换不出来。",
     {"color": C["gray"], "size": 10.3}),
    ("continuous 关节", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("轮子用 continuous（无限旋转），由 ros2_control 的 velocity 接口驱动；万向轮用 fixed。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么用 xacro 不是纯 urdf", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("xacro 支持属性与宏，轮距、轮半径定义一次，左右轮用同一个宏生成。description.launch.py 里用 xacro.process_file 展开成 URDF 再发布。",
     {"color": C["gray"], "size": 10.3}),
    ("雷达的 Gazebo 标签", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("URDF 里 gazebo reference=laser_frame 段定义雷达传感器：samples=360、范围 0.05–8 米、10 Hz，话题名 /scan。没有这段，Gazebo 里就没有激光数据。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 13 ros2_control 配置 ----
s, y = newpage("Python 工程", "ros2_control：把 cmd_vel 变成轮子转速")
shcode(s, 0.62, 1.32, 7.20, """# ros2_control.yaml
controller_manager:
  ros__parameters:
    update_rate: 50
    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster
    diff_drive_controller:
      type: diff_drive_controller/DiffDriveController
diff_drive_controller:
  ros__parameters:
    left_wheel_names: ["left_wheel_joint"]
    right_wheel_names: ["right_wheel_joint"]
    wheel_separation: 0.22
    wheel_radius: 0.05
    base_frame_id: base_link
    odom_frame_id: odom
    publish_rate: 50.0""", size=8.9, highlight=[10, 11])
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("两层：硬件接口 + 控制器", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("URDF 里的 <ros2_control> 段声明硬件（gz_ros2_control 的 GazeboSimSystem）和两个轮子的 velocity 接口；yaml 里声明控制器怎么用它。",
     {"color": C["gray"], "size": 10.3}),
    ("差速逆解在这里完成", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("diff_drive_controller 收到 /cmd_vel 的 (v, ω)，按轮距和轮半径算出左右轮速：v_left = v − ω·L/2，v_right = v + ω·L/2。同时它积分里程计发 /odom。",
     {"color": C["gray"], "size": 10.3}),
    ("参数要与 URDF 对齐", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("wheel_separation / wheel_radius 必须和 xacro 里的值一致，否则里程计漂移、转向半径不对。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 14 仿真世界 SDF ----
s, y = newpage("Python 工程", "Gazebo 世界：8×8 房间与障碍箱")
shcode(s, 0.62, 1.32, 7.20, """<!-- room.sdf 关键结构 -->
<world name="sweeper_room">
  <plugin filename="gz-sim-physics-system" .../>   <!-- 物理引擎 -->
  <plugin filename="gz-sim-sensors-system" .../>   <!-- 雷达等传感器 -->
  <model name="ground_plane"> ... </model>          <!-- 地面 -->
  <model name="wall_north"> ... </model>            <!-- 四面墙 -->
  <model name="obstacle_1"><static>true</static>
    <pose>1.5 1.0 0.3 0 0 0</pose>
    <link><collision><box size="0.5 0.5 0.6"/></collision></link>
  </model>
</world>""", size=8.7)
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("SDF 是 Gazebo 的世界格式", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("与 URDF 不同：SDF 描述世界里的所有东西（灯光、地面、墙、障碍、物理参数），URDF 只描述机器人本体。",
     {"color": C["gray"], "size": 10.3}),
    ("每个模型要有碰撞体", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("<collision> 让雷达能「看到」障碍、物理引擎能碰撞；只有 <visual> 的话机器人会直接穿过去。",
     {"color": C["gray"], "size": 10.3}),
    ("障碍箱就是 DWA 的考题", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("两个 static 箱子摆在路径上。DWA 的任务就是在 costmap 里看到它们，采样出绕行的速度指令。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 15 sim.launch ----
s, y = newpage("Python 工程", "sim.launch.py：一条 launch 起仿真")
pycode(s, 0.62, 1.32, 7.35, """def generate_launch_description():
    world = os.path.join(sim_pkg, 'worlds', 'room.sdf')
    # 1) 启动 Gazebo（headless 用 -s，图形界面省略）
    gz_sim = ExecuteProcess(cmd=['gz', 'sim', '-r', world], output='screen')
    # 2) 发布机器人描述 / TF（含 ros2_control）
    robot_state = IncludeLaunchDescription(description.launch.py)
    # 3) 把机器人 spawn 到 (0, 0)
    spawn = Node(package='ros_gz_sim', executable='create',
        arguments=['-name','sweeper','-topic','robot_description'])
    # 4) 桥接 /clock，让 ROS2 用仿真时间
    bridge = Node(package='ros_gz_bridge', executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'])
    return LaunchDescription([gz_sim, robot_state, spawn, bridge])""", size=8.7,
       highlight=[4, 11])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("四步缺一不可", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("gz sim 起世界 → robot_state_publisher 发 TF → create 把 URDF 变成世界里的模型 → bridge 把仿真时钟送进 ROS2。",
     {"color": C["gray"], "size": 10.3}),
    ("spawn 为什么单独一步", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("URDF 只是描述，世界要等 create 服务调用才真正生成机器人。launch 里用 -topic robot_description 直接读已发布的描述。",
     {"color": C["gray"], "size": 10.3}),
    ("use_sim_time 必须一致", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("桥了 /clock 之后，所有节点都要设 use_sim_time:=true，否则拿系统时间和仿真时间错位，TF 会疯狂报错。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 16 Nav2 参数总览 ----
s, y = newpage("Python 工程", "nav2_params.yaml：一个文件配好整条栈")
table(s, 0.62, 1.35, 12.08, [3.1, 4.4, 4.58], [
    ["配置段", "管什么", "本例关键值"],
    ["amcl", "定位：粒子滤波", "base_frame=base_footprint，scan=/scan"],
    ["slam_toolbox", "建图", "mode=mapping，resolution=0.05"],
    ["controller_server", "局部控制（DWB）", "FollowPath → DWBLocalPlanner，20 Hz"],
    ["local_costmap", "局部代价地图", "3×3 滚动窗，obstacle+inflation"],
    ["global_costmap", "全局代价地图", "10×10 静态层+障碍层+膨胀层"],
    ["planner_server", "全局路径", "NavfnPlanner，GridBased"],
    ["bt_navigator", "行为树", "nav_bt.xml + plugin_lib_names"],
], size=9.8, row_h=0.63)
callout(s, 0.62, 6.05, 12.08, 0.95,
        [("一个 yaml 就是整条栈：", {"color": C["blue"], "bold": True}),
         ("Nav2 bringup 的 launch 读这一个文件，把每段参数分发给对应节点。改 DWA 行为只动 controller_server 段，改建图只动 slam_toolbox 段。", {})],
        tone="blue", size=11.4)

# ---- 17 DWB 参数详解 ----
s, y = newpage("Python 工程", "DWB 参数：速度采样与轨迹仿真")
shcode(s, 0.62, 1.32, 7.20, """FollowPath:
  plugin: "dwb_core::DWBLocalPlanner"
  max_vel_x: 0.26          # 最大前进速度 m/s
  min_vel_x: 0.0           # 不允许倒退（扫地机）
  max_vel_theta: 1.0       # 最大角速度 rad/s
  vx_samples: 20           # 线速度采样点数
  vtheta_samples: 20       # 角速度采样点数
  sim_time: 1.7            # 每条轨迹仿真时长（秒）
  linear_granularity: 0.05 # 轨迹离散步长
  acc_lim_x: 2.5           # 加速度限制（运动学可行性）""", size=8.7, highlight=[5, 6, 8])
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("采样空间有多大", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("vx_samples × vtheta_samples = 20×20 = 400 个 (v, ω) 组合，每个再按 sim_time 与 granularity 展开成一条轨迹 —— 每周期要评几百条。",
     {"color": C["gray"], "size": 10.3}),
    ("sim_time 决定前瞻距离", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("1.7 秒意味着按当前速度往前看 1.7 秒的轨迹。太大反应慢、绕不过近障碍；太小会抖、走不远。",
     {"color": C["gray"], "size": 10.3}),
    ("加速度限制是物理约束", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("acc_lim 把采样空间裁到「电机真的能做到」的范围。设太大会选出跟不上的轨迹，机器人实际走不出规划的样子。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 18 costmap 与 critic ----
s, y = newpage("Python 工程", "代价地图与 critic：DWA 怎么选最优轨迹")
shcode(s, 0.62, 1.32, 7.20, """local_costmap:
  width: 3  height: 3  resolution: 0.05   # 3x3 米滚动窗
  robot_radius: 0.15
  plugins: ["obstacle_layer", "inflation_layer"]
  obstacle_layer:      # /scan 打点成障碍
  inflation_layer:     # 障碍周围膨胀代价
    cost_scaling_factor: 3.0
    inflation_radius: 0.35
# controller_server 里的 critic（对每条轨迹打分）
critics: ["RotateToGoal","Oscillation","BaseObstacle",
          "PathAlign","PathDist","GoalDist"]""", size=8.6)
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("两层代价地图", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("global 用静态地图做长程规划；local 是跟着机器人滚动的 3×3 米小窗，用实时 /scan 更新。DWA 只看 local。",
     {"color": C["gray"], "size": 10.3}),
    ("膨胀层留出安全距离", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("inflation_radius=0.35 让障碍周围 0.35 米内代价升高，机器人不会贴着箱子擦过去 —— 给定位误差留余地。",
     {"color": C["gray"], "size": 10.3}),
    ("critic 是打分员", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("PathAlign 看轨迹是否贴合全局路径，BaseObstacle 看是否撞障碍，GoalDist 看是否靠近目标。每个 critic 出一个 cost，加权求和最小者胜出。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 19 BT 行为树 ----
s, y = newpage("Python 工程", "行为树：导航任务怎么编排与恢复")
shcode(s, 0.62, 1.32, 6.30, """<root main_tree_to_execute="MainTree">
 <BehaviorTree ID="MainTree">
  <RecoveryNode number_of_retries="6">
   <PipelineSequence>
    <RateController hz="1.0">          <!-- 每秒重规划 -->
      <ComputePathToPose goal="{goal}" path="{path}"/>
    </RateController>
    <FollowPath path="{path}" controller_id="FollowPath"/>
   </PipelineSequence>
   <ReactiveFallback>                   <!-- 卡住了就恢复 -->
    <RoundRobin>
      <Spin spin_dist="1.57"/><BackUp backup_dist="0.15"/>
      <Wait wait_duration="5"/>
    </RoundRobin>
   </ReactiveFallback>
  </RecoveryNode>
 </BehaviorTree>
</root>""", size=8.3)
paras(s, 7.20, 1.32, 5.50, 5.55, [
    ("BT = 导航的「总调度」", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("它不负责算路径或速度，而是决定「先规划再跟随、卡住了怎么办、目标变了要不要重来」。",
     {"color": C["gray"], "size": 10.5}),
    ("PipelineSequence", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("顺序执行但高优先级节点持续运行：规划节点每秒重算一次，跟随节点一直跟着最新路径走。",
     {"color": C["gray"], "size": 10.5}),
    ("RecoveryNode", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("子树失败时执行恢复动作：原地转、后退、等待，最多重试 6 次。这是机器人「卡墙角自己脱困」的来源。",
     {"color": C["gray"], "size": 10.5}),
    ("黑板和 {goal}/{path}", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("大括号里的变量存在黑板，节点间靠它传递目标与路径。",
     {"color": C["gray"], "size": 10.5}),
], size=10.5, gap=7)

# ---- 20 三个节点总览 ----
s, y = newpage("Python 工程", "三个 Python 节点：各自解决什么")
three_cards(s, 1.32, [
    ("cleaning_controller", "调度器", "维护待清扫区域列表，周期派发下一块，调 StartClean 服务，订阅状态看电量。\n\n知识点：参数、定时器、异步服务、QoS", C["blue"]),
    ("robot_status_node", "状态聚合", "把 /odom 与电量打包成自定义 RobotStatus，5 Hz 发布。\n\n知识点：订阅、自定义消息、四元数转 yaw", GREEN),
    ("dwa_monitor", "速度监视", "统计 /cmd_vel 的平均/最大速度与方向翻转次数，判断 DWA 是否在抖。\n\n知识点：订阅、数据驱动的调参", PURPLE),
], h=3.55)
shcode(s, 0.62, 5.10, 12.08, """# setup.py 里用 entry_points 注册，colcon build + source 后即可 ros2 run
entry_points={'console_scripts': [
    'cleaning_controller = sweeper_navigation.cleaning_controller:main',
    'robot_status_node   = sweeper_navigation.robot_status_node:main',
    'dwa_monitor         = sweeper_navigation.dwa_monitor:main',
]}""", size=8.7)
callout(s, 0.62, 6.15, 12.08, 0.85,
        [("设计意图：", {"color": C["blue"], "bold": True}),
         ("三个节点把「任务调度 / 状态聚合 / 导航监视」分开，各自只做一件事。这就是 ROS2 的「节点单一职责」原则 —— 改监视逻辑不会碰调度器。", {})],
        tone="blue", size=11.2)

# ---- 21 cleaning_controller 逐行 ----
s, y = newpage("Python 工程", "cleaning_controller.py：调度器逐行拆解")
pycode(s, 0.62, 1.32, 7.20, """class CleaningController(Node):
    def __init__(self):
        super().__init__('cleaning_controller')
        self.declare_parameter('zones', [...])       # 参数声明
        self.declare_parameter('battery_low_pct', 20.0)
        status_qos = QoSProfile(depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT)  # 状态用 best_effort
        self.status_sub = self.create_subscription(... , self.on_status, status_qos)
        self.zone_pub = self.create_publisher(CleanZone, '/clean_zone', 10)
        self.start_client = self.create_client(StartClean, '/start_clean')
        self.timer = self.create_timer(8.0, self.dispatch_next)
    def dispatch_next(self):
        if self.status and self.status.battery_pct < self.battery_low:
            return                                    # 低电量不派活
        zone = self.zones[self.idx % len(self.zones)]
        req = StartClean.Request(); req.zone_id = zone.zone_id
        future = self.start_client.call_async(req)    # 异步：回调里不阻塞
        future.add_done_callback(lambda f: self.on_clean_result(f))""", size=8.5,
       highlight=[6, 18])
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("参数先声明再用", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("declare_parameter 给默认值，命令行/launch 可覆盖。区域列表用 string_array，每个字符串 「id,x,y,w,h,priority」 自己解析。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么状态订阅用 best_effort", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("状态是高频采样，丢一帧无所谓，用 best_effort 降低延迟；控制指令/服务则必须 reliable。",
     {"color": C["gray"], "size": 10.3}),
    ("call_async 而不是 call", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rclpy 没有阻塞式 call；在定时回调里等待服务返回会堵死执行器（LearningCPP 19 讲的死锁）。异步 + done_callback 才是正解。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 22 robot_status 逐行 ----
s, y = newpage("Python 工程", "robot_status_node.py：状态聚合逐行拆解")
pycode(s, 0.62, 1.32, 6.55, """def yaw_from_quaternion(q):
    siny = 2.0 * (q.w*q.z + q.x*q.y)
    cosy = 1.0 - 2.0 * (q.y*q.y + q.z*q.z)
    return math.atan2(siny, cosy)          # 四元数 -> yaw

class RobotStatusNode(Node):
    def __init__(self):
        self.create_subscription(Odometry, '/odom', self.on_odom, qos)
        self.create_subscription(Float32, '/battery', self.on_battery, 10)
        self.pub = self.create_publisher(RobotStatus, '/robot_status', qos)
        self.create_timer(0.2, self.publish_status)   # 5 Hz
    def publish_status(self):
        msg = RobotStatus()
        msg.robot_id = self.robot_id
        msg.battery_pct = self.battery
        msg.stamp = self.get_clock().now().to_msg()
        if self.odom:
            msg.x = float(self.odom.pose.pose.position.x)
            msg.yaw = yaw_from_quaternion(self.odom.pose.pose.orientation)
        self.pub.publish(msg)""", size=8.4, highlight=[14])
paras(s, 7.45, 1.32, 5.25, 5.55, [
    ("为什么聚合节点有用", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("调度器只想知道「电量多少、走到哪了」，不该直接去订 odom + battery + cleaning 三个话题。聚合节点把这三者合成一条 RobotStatus，下游一个订阅就够。",
     {"color": C["gray"], "size": 10.3}),
    ("四元数转 yaw", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("odom 的朝向是四元数 (x,y,z,w)，调度器只关心绕 z 的偏航角。C++ 版用 tf2::getYaw()，Python 没这现成函数，手写 atan2 展开。",
     {"color": C["gray"], "size": 10.3}),
    ("时间戳取仿真时钟", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("get_clock().now() 在 use_sim_time=true 时返回仿真时间，和 /clock 对齐。别用 time.time()。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 23 dwa_monitor 逐行 ----
s, y = newpage("Python 工程", "dwa_monitor.py：用数据判断 DWA 抖不抖")
pycode(s, 0.62, 1.32, 6.55, """class DWAMonitor(Node):
    def __init__(self):
        self.create_subscription(Twist, '/cmd_vel', self.on_cmd, 10)
        self.n = 0; self.sum_linear = 0.0
        self.sign_flips = 0; self.last_linear = 0.0
        self.create_timer(5.0, self.report)
    def on_cmd(self, msg):
        v = msg.linear.x; w = msg.angular.z
        self.n += 1; self.sum_linear += v
        self.max_linear = max(self.max_linear, abs(v))
        if v * self.last_linear < -1e-6:      # 正负号翻转
            self.sign_flips += 1
        self.last_linear = v
    def report(self):
        self.get_logger().info(
            f'avg v={self.sum_linear/self.n:.3f}, '
            f'flips={self.sign_flips}')        # 翻转多=在抖""", size=8.5, highlight=[11])
paras(s, 7.45, 1.32, 5.25, 5.55, [
    ("为什么要这个节点", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("DWA 调参最直接的信号就是 /cmd_vel。肉眼看机器人走得好不好很主观，统计速度与方向翻转次数是量化的。",
     {"color": C["gray"], "size": 10.3}),
    ("sign_flips 的含义", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("相邻两帧线速度一正一负，说明机器人在「前进-后退」之间反复横跳 —— 典型的目标来回震荡或 critic 权重失衡。",
     {"color": C["gray"], "size": 10.3}),
    ("没收到数据就报警", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("report 里若 n==0 直接 WARN「no /cmd_vel」，第一时间告诉你导航栈没起来，比盯着 rviz 干等强。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 24 navigation.launch ----
s, y = newpage("Python 工程", "navigation.launch.py：整合 Nav2 与自定义节点")
pycode(s, 0.62, 1.32, 7.35, """def generate_launch_description():
    params = os.path.join(nav_pkg, 'params', 'nav2_params.yaml')
    bt_xml = os.path.join(nav_pkg, 'behavior_trees', 'nav_bt.xml')
    nav2_bringup = get_package_share_directory('nav2_bringup')
    nav2_stack = IncludeLaunchDescription(     # Nav2 核心栈
        navigation_launch.py,
        launch_arguments={'params_file': params,
                          'use_sim_time': 'True',
                          'bt_xml_file': bt_xml}.items())
    amcl = IncludeLaunchDescription(           # 定位
        localization_launch.py,
        launch_arguments={'params_file': params}.items())
    custom = GroupAction([                     # 三个自定义节点
        Node(package='sweeper_navigation', executable='cleaning_controller'),
        Node(package='sweeper_navigation', executable='robot_status_node'),
        Node(package='sweeper_navigation', executable='dwa_monitor'),
    ])
    return LaunchDescription([nav2_stack, amcl, custom])""", size=8.4, highlight=[4, 12])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("复用 Nav2 自带 launch", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("不要从零起十几个节点。nav2_bringup 的 navigation_launch.py 与 localization_launch.py 是官方组织好的，只需传 params_file 和 use_sim_time。",
     {"color": C["gray"], "size": 10.3}),
    ("GroupAction 归类", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("把三个自定义节点放进一个 GroupAction，方便统一加 namespace 或 remapping，日志也清楚。",
     {"color": C["gray"], "size": 10.3}),
    ("建图模式换 slam.launch.py", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("首次建图时不起 AMCL，改起 slam_toolbox 的 async_slam_toolbox_node。两个模式分开 launch，不要混在一起。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 25 bringup.launch ----
s, y = newpage("Python 工程", "bringup.launch.py：一条命令拉起全系统")
pycode(s, 0.62, 1.32, 7.35, """def generate_launch_description():
    sim_launch = IncludeLaunchDescription(sim.launch.py)      # Gazebo
    nav_launch = IncludeLaunchDescription(navigation.launch.py) # Nav2
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='True'),
        LogInfo(msg='starting Gazebo simulation ...'),
        sim_launch,
        TimerAction(period=8.0, actions=[          # 延迟 8 秒起导航
            LogInfo(msg='starting Nav2 stack ...'),
            nav_launch,
        ]),
    ])
# ros2 launch sweeper_bringup bringup.launch.py""", size=8.7, highlight=[8])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("为什么要延迟 8 秒", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("Gazebo 要先起、机器人要 spawn 完、AMCL 要能收到 /scan，导航才能起。同时启动会因为 TF 还没建立而一堆报错。TimerAction 把导航推迟 8 秒。",
     {"color": C["gray"], "size": 10.3}),
    ("分层 launch 的价值", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("每层都能单独 ros2 launch 调试：先确认 sim 能起、机器人能 spawn，再叠 navigation，最后上 bringup。出问题能定位到哪一层。",
     {"color": C["gray"], "size": 10.3}),
    ("参数往下传", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("DeclareLaunchArgument 声明 use_sim_time，用 LaunchConfiguration 传给子 launch，避免在各文件里写死。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============================================================
# PART 3 Python 运行与调试
# ============================================================
s, y = newpage("运行", "colcon build：编译与增量技巧")
shcode(s, 0.62, 1.32, 7.20, """# 全量编译（首次）
colcon build --symlink-install

# 只编一个包（改节点代码后）
colcon build --packages-select sweeper_navigation --symlink-install

# 看编译错误更清楚
colcon build --packages-select sweeper_navigation \\
  --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Debug

# 编译后必须 source
source install/setup.bash""", size=8.9, highlight=[4])
paras(s, 8.10, 1.32, 4.55, 5.55, [
    ("symlink-install 的意义", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("Python 节点、yaml、xacro、launch 都是解释型文件，软链接让 install 直接指向 src。改完不用重编，source 一次甚至都不用。",
     {"color": C["gray"], "size": 10.3}),
    ("什么时候必须重编", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("改 .msg/.srv、C++ 源码、CMakeLists.txt 或 setup.py 的 entry_points 后，必须 colcon build。改参数 yaml 不用。",
     {"color": C["gray"], "size": 10.3}),
    ("改不动就全清", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rm -rf build install log 重编。八成「莫名其妙编不过」是增量构建留下的脏产物，尤其改了接口定义之后。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 27 启动时序 ----
s, y = newpage("运行", "一键启动后，系统按什么顺序起来")
steps_strip(s, 1.35, [
    ("t=0", "gz sim 起世界", C["blue"]),
    ("t=2s", "发布 TF + spawn 机器人", GREEN),
    ("t=4s", "/clock 桥接，odom/scan 出现", PURPLE),
    ("t=8s", "Nav2 栈 + 自定义节点", AMBER),
], h=0.95)
# 时序轴
AX = 3.45
tx0, tx1 = 0.9, 12.3
line(s, tx0, AX, tx1 - tx0, 0, color=C["gray_foot"], width=1.5)
for i,(t,_,_) in enumerate([("0s",0,0),("2s",0,0),("4s",0,0),("8s",0,0)]):
    xx = tx0 + i*(tx1-tx0)/3
    line(s, xx, AX-0.10, 0, 0.20, color=C["blue"], width=1.5)
    text(s, xx-0.35, AX+0.16, 0.75, 0.24, ["0s","2s","4s","8s"][i],
         size=9.6, color=C["gray_foot"], align=PP_ALIGN.CENTER, font=MONO)
paras(s, 0.62, 4.05, 12.08, 2.85, [
    ("每一步在等什么", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("Gazebo 起世界后要等物理引擎加载模型；robot_state_publisher 发布 /robot_description，create 服务据此 spawn 机器人；spawn 完成才有人发 /odom 和 /scan；AMCL 订阅到 /scan 才能定位；最后导航栈与三个自定义节点起来，开始调度与监视。这个顺序靠 bringup.launch.py 里的 TimerAction(8.0) 保证。",
     {"color": C["gray"], "size": 11.2}),
    ("启动慢怎么办", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("若 8 秒还不够（机器慢），把 TimerAction 的 period 调大；或分两次启动，先 sim 成功再手动起 navigation。",
     {"color": C["gray"], "size": 11.2}),
], size=11.2, gap=7)

# ---- 28 实测数据流 ----
s, y = newpage("运行", "真机实测：数据流真的通了")
out_block(s, 0.62, 1.32, 6.10, 2.50, [
    "$ ros2 interface show sweeper_msgs/msg/CleanZone",
    "string zone_id / float32 x / float32 y",
    "float32 width / float32 height / float32 priority",
    "$ ros2 pkg executables sweeper_navigation",
    "sweeper_navigation cleaning_controller",
    "sweeper_navigation robot_status_node",
    "sweeper_navigation dwa_monitor",
], size=8.4, label="Jazzy 实测：接口生成与节点注册", accent=GREEN)
out_block(s, 6.95, 1.32, 5.76, 2.50, [
    "[cleaning_controller]: cleaning_controller up:",
    "  2 zones, low battery threshold 20.0%",
    "[fake_clean_server]: GOT zone living_room",
    "[cleaning_controller]: dispatched zone: living_room",
    "[cleaning_controller]: zone living_room accepted",
    "gz sim 8.15.0: world loaded, services ready",
], size=8.4, label="Jazzy 实测：服务链路 + Gazebo", accent=GREEN)
paras(s, 0.62, 4.10, 12.08, 2.80, [
    ("实测说明", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("以上输出来自真实 ROS2 Jazzy 沙箱：两套工程 colcon build 全部通过，自定义 msg/srv 正确生成，三个 Python 节点干净启动，调度器的异步服务调用真实走通（发 zone → 服务端收到 → 回 accepted），Gazebo 8.15.0 以 headless 模式成功加载 room.sdf 世界并就绪所有服务。完整逐帧导航（SLAM/AMCL/DWB）日志较长，课件只截取能证明链路通的关键输出。",
     {"color": C["gray"], "size": 11.2}),
    ("怎么自己复现", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("照 README 的 Quick Start 走：colcon build → source → ros2 launch sweeper_bringup bringup.launch.py → 另开终端跑上面的 ros2 命令。",
     {"color": C["gray"], "size": 11.2}),
], size=11.2, gap=7)

# ---- 29 调试命令 ----
s, y = newpage("运行", "可视化与调试：从图到数据逐层定位")
table(s, 0.62, 1.35, 12.08, [3.0, 9.08], [
    ["工具", "看什么 / 怎么用"],
    ["rqt_graph", "节点连线图：一眼看出谁订阅谁，哪条线断了"],
    ["rviz2", "加 LaserScan / Costmap / Path / TF，看机器人「看到」什么"],
    ["ros2 topic hz", "数据频率：/scan 10 Hz、/cmd_vel 20 Hz 是否正常"],
    ["ros2 topic echo", "直接看消息内容：/robot_status 的电量与位置"],
    ["view_frames", "生成 TF 树 PDF，查 map/odom/base_link 是否连通"],
    ["ros2 bag record -a", "录制所有话题，调参前后回放对比"],
], size=9.8, row_h=0.72)
callout(s, 0.62, 6.20, 12.08, 0.80,
        [("排障顺序：", {"color": C["blue"], "bold": True}),
         ("rqt_graph 看连线 → topic hz 看数据 → rviz 看表现 → bag 回放复现。一次只改一个参数，改完记录前后。", {})],
        tone="blue", size=11.2)

# ---- 30 调参流程 ----
s, y = newpage("运行", "DWA 调参：从抖动到平稳收敛")
steps_strip(s, 1.35, [
    ("① 先跑通", "默认参数能走再说", C["blue"]),
    ("② 看 cmd_vel", "用 dwa_monitor 量化", GREEN),
    ("③ 一次改一个", "记录前后对比", AMBER),
    ("④ bag 回放", "同一场景复现", PURPLE),
], h=0.95)
table(s, 0.62, 2.55, 12.08, [3.2, 4.4, 4.48], [
    ["现象", "优先调的参数", "方向"],
    ["走走停停 / 抖", "sim_time ↑、acc_lim ↓", "让轨迹更平滑、更可行"],
    ["撞障碍 / 贴太近", "inflation_radius ↑、BaseObstacle.scale ↑", "留更多安全距离"],
    ["绕远路 / 不沿路径", "PathDist.scale ↑、PathAlign.scale ↑", "更看重贴合全局路径"],
    ["原地打转不前进", "GoalDist.scale ↑、RotateToGoal 检查", "让目标方向更有吸引力"],
    ["到不了目标点", "xy_goal_tolerance ↑ 或检查定位", "放宽终点判定或先修 AMCL"],
], size=9.6, row_h=0.66)
callout(s, 0.62, 6.35, 12.08, 0.65,
        [("铁律：", {"color": C["blue"], "bold": True}),
         ("DWA 参数强耦合，同时改多个就不知道哪个起作用。每次只动一个、用 bag 回放同一场景对比，才能收敛。", {})],
        tone="blue", size=11.0)

# ============================================================
# PART 3.5 覆盖规划与 Nav2 集成
# ============================================================


def png_pic(s, x, y, w, path, h=None):
    """插入 PNG 图片（decklib 的 svg_pic 只吃 SVG，这里直接走 python-pptx）。"""
    from pptx.util import Inches as _In
    if h is not None:
        return s.shapes.add_picture(path, _In(x), _In(y),
                                    width=_In(w), height=_In(h))
    return s.shapes.add_picture(path, _In(x), _In(y), width=_In(w))


ASSETS = os.path.join(os.path.dirname(__file__), "..", "docs",
                      "LearningROS2", "assets")

# ---- 30b 双工作空间与算法映射 ----
s, y = newpage("覆盖规划", "工程重构：Python / C++ 双工作空间，算法层一一对应")
shcode(s, 0.62, 1.30, 6.05, """sweeper_ros2/
├── sweeper_py_ws/              # 主线：rclpy
│   └── src/
│       ├── sweeper_msgs/           # 自定义消息
│       ├── sweeper_description/    # URDF + nav2_params
│       ├── sweeper_sim/            # 房间 SDF + 地图
│       ├── sweeper_planner/        # 算法层（纯函数）
│       │   └── algorithm/
│       │       ├── astar.py
│       │       ├── bug.py
│       │       ├── dwa.py
│       │       └── coverage_grid.py
│       ├── sweeper_nav/            # 导航节点
│       └── sweeper_bringup/        # launch / rviz / bridge
└── sweeper_cpp_ws/             # 对照：rclcpp
    └── src/  ...同名包，一一对应""", size=8.2)
text(s, 0.62, 4.05, 6.05, 0.30, "算法层为什么单独抽出来", size=12.0,
     color=C["navy"], bold=True)
paras(s, 0.62, 4.42, 6.05, 2.30, [
    ("algorithm/ 里全是纯函数：输入栅格与位姿，输出路径点，不 import rclpy。",
     {"color": C["gray"], "size": 10.4}),
    ("好处有三个：① 能脱离 ROS 单独跑单测；② Python 与 C++ 两版可以直接对拍同一组数据；"
     "③ 换算法（A*→Bug→覆盖）只改一行 import，ROS 侧代码不动。",
     {"color": C["gray"], "size": 10.4}),
    ("coverage_bridge.py 是唯一的「接缝」节点：它把算法输出翻译成 Nav2 的 action goal，"
     "算法层因此不必知道 Nav2 的存在。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=6)

table(s, 6.95, 1.30, 5.75, [1.20, 2.55, 2.00], [
    ["算法", "PythonRobotics 原目录", "本工程文件"],
    ["A*", "PathPlanning/AStar", "astar.py / astar.cpp"],
    ["Bug 族", "PathPlanning/BugPlanning", "bug.py / bug.cpp"],
    ["DWA", "PathPlanning/DynamicWindow", "dwa.py / dwa.cpp"],
    ["覆盖", "PathPlanning/GridBasedSweepCPP", "coverage_grid.py / .cpp"],
], size=8.8, row_h=0.72)
callout(s, 6.95, 5.00, 5.75, 1.75,
        [("移植而不是照抄：", {"color": C["blue"], "bold": True}),
         ("PythonRobotics 是教学脚本，直接 import 进来会在 ROS 回调里阻塞。本工程把每个算法重写成"
          "「输入 numpy 数组、输出 numpy 数组」的纯函数，再用一层薄包装接进节点——这样既能单测，"
          "也能被 C++ 版逐行对照。", {})],
        tone="blue", size=10.2)

# ---- 30c 覆盖算法 ----
s, y = newpage("覆盖规划", "弓字形覆盖：把房间拆成一条条扫线再连起来")
steps_strip(s, 1.28, [
    ("① 栅格化", "OccupancyGrid → 0/1", C["blue"]),
    ("② 切扫线", "按间距分行", GREEN),
    ("③ 找空闲段", "连续空格成段", AMBER),
    ("④ 蛇形 + 连接", "段内往返、段间 BFS", PURPLE),
], h=0.92)
pycode(s, 0.62, 2.42, 6.05, """# ① 地图 -> 布尔栅格（True = 可通行）
grid = np.array(msg.data).reshape(h, w) == 0

# ② 按 sweep_resolution 切行：每行取一条扫线
step = max(1, int(round(sweep_res / msg.info.resolution)))
for r in range(0, h, step):
    row = grid[r]
    # ③ 把这一行的连续 True 切成若干段
    segs = split_runs(row)
    # ④ 奇数行反向 -> 蛇形，不用每行都跑回起点
    if (r // step) % 2 == 1:
        segs = segs[::-1]
    for seg in segs:
        path.extend(seg)""", size=8.6)

text(s, 0.62, 5.55, 6.05, 0.30, "段与段之间怎么接", size=12.0,
     color=C["navy"], bold=True)
paras(s, 0.62, 5.92, 6.05, 1.25, [
    ("一条扫线走完，下一条扫线可能被障碍箱隔开。直接在段尾和段首之间连直线会横穿障碍，"
     "所以在空闲栅格上跑一次 BFS，把每段的终点接到下一段的起点，路径因此会绕开箱子。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# 右侧：实测数据卡
rect(s, 6.95, 1.28, 5.75, 5.90, fill=C["card_bg"], radius=True)
text(s, 7.22, 1.50, 5.20, 0.32, "实测：8.4 × 8.4 m 房间，三个障碍箱", size=12.0,
     color=C["navy"], bold=True)
for i, (k, v, sub) in enumerate([
    ("1617", "路径点", "相邻点间距约 0.10 m"),
    ("159.02 m", "路径总长", "扫线间距 0.4 m"),
    ("100 %", "覆盖率", "所有可达空闲栅格全部扫到"),
    ("0 次", "横穿障碍", "段间 BFS 连接生效"),
]):
    ty = 2.02 + i * 1.02
    rect(s, 7.22, ty, 5.20, 0.88, fill=C["white"], line=C["line"], radius=True)
    text(s, 7.42, ty + 0.10, 1.75, 0.42, v, size=15.5, color=C["blue"], bold=True)
    text(s, 9.15, ty + 0.12, 3.10, 0.28, k, size=10.6, color=C["ink"], bold=True)
    text(s, 9.15, ty + 0.46, 3.10, 0.28, sub, size=9.2, color=C["gray"])
text(s, 7.22, 6.25, 5.20, 0.55,
     "sweep_resolution 是唯一要调的参数：调小扫得更密但路径更长，"
     "调大则可能漏扫窄缝。", size=9.6, color=C["gray"], line_spacing=1.25)

# ---- 30d Nav2 集成链路 ----
s, y = newpage("覆盖规划", "把覆盖路径喂进 Nav2：一条 action 打通算法与导航栈")
steps_strip(s, 1.28, [
    ("覆盖算法", "纯函数算出\n1617 点 Path", C["blue"]),
    ("coverage_bridge", "打包成\nFollowPath goal", GREEN),
    ("controller_server", "DWB 采样\n+ 轨迹评分", AMBER),
    ("velocity_smoother", "限加速度\n平滑输出", PURPLE),
    ("Gazebo", "/cmd_vel\n驱动轮子", CYAN),
], h=1.00)

# 三种模式：手绘行卡片。表格在部分渲染器里会与其它元素错位，用形状更稳。
ty = 2.52
for name, act, who, use, col in [
    ("follow_path", "/follow_path", "controller_server (DWB)",
     "整条覆盖路径一次交给 DWA，最直观地演示「算法输出 → 局部控制器」", C["blue"]),
    ("navigate_through_poses", "/navigate_through_poses", "bt_navigator + planner",
     "只给关键 waypoint，每段由 Nav2 重新全局规划，最贴近真实导航", GREEN),
    ("direct", "不发 action", "节点自带 DWA",
     "Nav2 没起来时验证算法本身，直接发 /cmd_vel", PURPLE),
]:
    rect(s, 0.62, ty, 12.08, 0.92, fill=C["card_bg"], radius=True)
    rect(s, 0.62, ty, 0.06, 0.92, fill=col)
    text(s, 0.84, ty + 0.11, 2.55, 0.26, name, size=9.8, color=col, bold=True, font=MONO)
    text(s, 0.84, ty + 0.48, 2.55, 0.26, "mode 参数", size=8.4, color=C["gray_foot"])
    text(s, 3.50, ty + 0.11, 2.70, 0.26, act, size=9.2, color=C["ink"], bold=True, font=MONO)
    text(s, 3.50, ty + 0.48, 2.70, 0.26, "action 名字", size=8.4, color=C["gray_foot"])
    text(s, 6.35, ty + 0.11, 2.55, 0.26, who, size=9.2, color=C["ink"], bold=True)
    text(s, 6.35, ty + 0.48, 2.55, 0.26, "谁在跟踪路径", size=8.4, color=C["gray_foot"])
    text(s, 9.05, ty + 0.14, 3.45, 0.66, use, size=9.0, color=C["gray"], line_spacing=1.18)
    ty += 1.00

callout(s, 0.62, 5.72, 5.95, 1.35,
        [("接缝在哪：", {"color": C["blue"], "bold": True}),
         ("coverage_bridge 只做三件事——把 OccupancyGrid 转成 numpy、调算法、把结果打包成 "
          "PoseStamped 数组。Nav2 换版本、换控制器，这个节点都不用改。", {})],
        tone="blue", size=10.2)
callout(s, 6.75, 5.72, 5.95, 1.35,
        [("为什么还要 velocity_smoother：", {"color": C["blue"], "bold": True}),
         ("DWB 每 20 Hz 直接给速度，加速度是阶跃的，真机会打滑、仿真会抖。"
          "smoother 按 max_accel 限幅后才下发给底盘。", {})],
        tone="blue", size=10.2)

# ---- 30e rviz 实测 ----
s, y = newpage("覆盖规划", "实测：rviz 里的弓字形路径、实时激光与机器人位姿")
png_pic(s, 0.62, 1.30, 7.15, os.path.join(ASSETS, "11b_rviz_coverage.png"))
rect(s, 7.95, 1.30, 4.75, 5.85, fill=C["card_bg"], radius=True)
text(s, 8.18, 1.50, 4.30, 0.30, "这张图里能看到什么", size=12.0,
     color=C["navy"], bold=True)
for i, (t, d, col) in enumerate([
    ("青色弓字形", "覆盖算法输出的 1617 点路径，绕开三个黑色障碍箱", C["blue2"]),
    ("红色散点", "360° 激光实时扫描，贴着四面墙与箱子", "D93025"),
    ("蓝色方块", "机器人当前位姿，由真值里程计给出", C["blue"]),
    ("灰色底图", "map_server 发布的 OccupancyGrid", C["gray"]),
]):
    ty = 1.95 + i * 1.05
    rect(s, 8.18, ty, 0.10, 0.72, fill=col)
    text(s, 8.42, ty + 0.02, 4.05, 0.28, t, size=10.8, color=C["ink"], bold=True)
    text(s, 8.42, ty + 0.34, 4.05, 0.42, d, size=9.4, color=C["gray"],
         line_spacing=1.2)
rect(s, 8.18, 6.15, 4.30, 0.75, fill=C["white"], line=C["line"], radius=True)
text(s, 8.36, 6.24, 4.00, 0.26, "巡航速度 0.30 m/s · 激光 360°/3.3 Hz",
     size=9.8, color=C["blue"], bold=True)
text(s, 8.36, 6.55, 4.00, 0.26, "rviz Fixed Frame = map，Add: Map/LaserScan/Path/RobotModel",
     size=8.6, color=C["gray"])

# ---- 30f 仿真联调踩坑 ----
s, y = newpage("覆盖规划", "仿真联调踩过的五个坑（每一个都卡过一整天）")
pitfall_rows(s, 1.22, [
    ("/clock 没桥 → 所有定时器停摆",
     "全部节点 use_sim_time:=true，但 gz_bridge.yaml 里漏了 /clock。ROS 时间冻结，"
     "coverage_bridge 的 1 Hz 规划定时器一次都不触发，日志里只有「收到地图」没有「规划完成」。"),
    ("模型几何不自洽 → 机器人前倾 19.5°",
     "轮心高度写成 -base_hgt/2，但轮半径是 0.05、base_link 只在 0.06 —— 轮子陷进地面 3 cm、"
     "万向球却悬空 2 cm。Gazebo 把车顶起来后整車前倾，激光扫到地面，rviz 里出现一条穿墙的红线。"),
    ("轮式里程计打滑 → odom 漂 0.8 m",
     "DiffDrive 靠轮速积分，小轮子一打滑位姿就飞。改用 OdometryPublisher 读模型真值位姿，"
     "轮式里程计改名 /odom_wheel 只用于教学对比。"),
    ("/plan 被 Nav2 占用 → 覆盖路径看不见",
     "planner_server 也在发 /plan（Volatile），和覆盖桥接的 latched 消息 QoS 不兼容，"
     "rviz 只收到 Nav2 那条。覆盖路径改用独立话题 /coverage_path。"),
    ("路径只发一次 + Volatile → rviz 后启动看不到",
     "路径在规划完成时发一次就完了。改成 TRANSIENT_LOCAL（latched）后，"
     "任何后连上的 rviz、ros2 bag record 都能立刻拿到完整路径。"),
], pitch=1.12, h=1.00)

# ============================================================
# PART 4 C++ 对照（后半）
# ============================================================
s, y = newpage("C++ 对照", "为什么必须有 C++ 版：插件只认 C++")
paras(s, 0.62, 1.32, 6.05, 5.55, [
    ("Python 跑通系统，C++ 改得了内核", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("前面 Python 版把节点、参数、launch、导航流程全跑通了 —— 系统行为对了。但 Nav2 的「插件层」—— costmap layer、DWB critic、planner、recovery —— 只提供 C++ 基类，靠 pluginlib 动态加载。",
     {"color": C["gray"], "size": 10.6}),
    ("改 DWA 评价函数必须 C++", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("想让扫地机「贴墙更近地扫」「避开刚拖过的湿区」，就要写一个 critic 继承 dwb_core::TrajectoryCritic，实现 scoreTrajectory()，再 PLUGINLIB_EXPORT_CLASS 注册。Python 没有这套机制。",
     {"color": C["gray"], "size": 10.6}),
    ("C++ 版不是翻译，是补齐", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("三个节点一一对应重写一遍，让你看到同一件事的两种写法；再补上 Python 做不到的插件。两套代码放在同一册，先 Python 后 C++，一目了然。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)
rect(s, 6.95, 1.32, 5.75, 5.55, fill=C["card_bg"], radius=True)
text(s, 7.23, 1.52, 5.20, 0.30, "两版的边界", size=12.0, color=C["navy"], bold=True)
for i, (a, b) in enumerate([
    ("环境 / apt / rosdep", "完全相同"),
    ("目录结构 / 包名", "完全相同"),
    ("msg / srv / yaml / BT", "完全相同"),
    ("所有 launch 文件", "完全相同（launch 本就是 Python）"),
    ("三个节点实现", "Python ↔ C++ 一一对应"),
    ("DWA critic 插件", "仅 C++（pluginlib）"),
]):
    ty = 2.00 + i * 0.78
    rect(s, 7.23, ty, 5.20, 0.66, fill=C["white"], line=C["line"], radius=True)
    text(s, 7.42, ty + 0.10, 4.90, 0.24, a, size=9.8, color=C["ink"], bold=True)
    text(s, 7.42, ty + 0.36, 4.90, 0.24, b, size=9.2, color=C["blue"])

# ---- 32 两套对照表 ----
s, y = newpage("C++ 对照", "两套代码逐项对照表")
table(s, 0.62, 1.35, 12.08, [3.7, 4.2, 4.18], [
    ["功能", "Python 版", "C++ 版"],
    ["调度器", "cleaning_controller.py", "src/cleaning_controller.cpp"],
    ["状态聚合", "robot_status_node.py", "src/robot_status_node.cpp"],
    ["速度监视", "dwa_monitor.py", "src/dwa_monitor.cpp"],
    ["自定义 critic", "（无）", "plugins/wall_hug_critic.cpp"],
    ["构建类型", "ament_python + setup.py", "ament_cmake + CMakeLists.txt"],
    ["可执行文件注册", "entry_points console_scripts", "add_executable + install"],
    ["参数读取", "get_parameter().value", "get_parameter().as_double()"],
    ["异步服务", "call_async + add_done_callback", "async_send_request(req, cb)"],
], size=9.6, row_h=0.6)
callout(s, 0.62, 6.20, 12.08, 0.80,
        [("同一个概念，两种写法：", {"color": C["blue"], "bold": True}),
         ("参数、定时器、发布订阅、异步服务在两边都有对应 API。先读懂 Python 版在「做什么」，再看 C++ 版怎么管类型与生命周期。", {})],
        tone="blue", size=11.2)

# ---- 33 C++ 目录树 ----
s, y = newpage("C++ 对照", "C++ 工作区目录：多出来的 CMake 与插件")
shcode(s, 0.62, 1.32, 7.60, """cpp/src/sweeper_navigation/
├── CMakeLists.txt          # add_executable / ament_target_dependencies
├── package.xml             # <buildtool_depend>ament_cmake
├── src/
│   ├── cleaning_controller.cpp
│   ├── robot_status_node.cpp
│   └── dwa_monitor.cpp
├── include/sweeper_navigation/
│   └── wall_hug_critic.hpp  # 插件头文件
├── plugins/
│   └── wall_hug_critic.cpp  # PLUGINLIB_EXPORT_CLASS
├── wall_hug_critic.xml      # pluginlib 描述
├── params/  behavior_trees/  launch/   # 与 Python 版完全相同
"""
, size=8.6)
paras(s, 8.45, 1.32, 4.25, 5.55, [
    ("多出来的是什么", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("CMakeLists.txt、include/、plugins/、xml —— 这些是 C++ 版特有的：编译规则、头文件、插件实现与注册描述。",
     {"color": C["gray"], "size": 10.3}),
    ("没变的是什么", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("params、behavior_trees、launch 三个目录与 Python 版字节级相同。配置和启动与实现语言无关。",
     {"color": C["gray"], "size": 10.3}),
    ("两个工作区独立", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("python/ 与 cpp/ 各自是一个 colcon 工作区，分别 build、分别 source。同名包不会冲突，因为不同时 source。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 34 CMakeLists 逐行 ----
s, y = newpage("C++ 对照", "CMakeLists.txt：ament_cmake 包怎么组织")
cppcode(s, 0.62, 1.32, 7.35, """cmake_minimum_required(VERSION 3.8)
project(sweeper_navigation)
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sweeper_msgs REQUIRED)
find_package(dwb_core REQUIRED)          # 插件依赖

# 三个节点：可执行文件 + 依赖
add_executable(cleaning_controller src/cleaning_controller.cpp)
ament_target_dependencies(cleaning_controller rclcpp sweeper_msgs)
# ... robot_status_node / dwa_monitor 同法

# 插件：共享库 + pluginlib 导出
add_library(wall_hug_critic plugins/wall_hug_critic.cpp)
ament_target_dependencies(wall_hug_critic rclcpp dwb_core)
pluginlib_export_plugin_description_file(nav2_core wall_hug_critic.xml)

install(TARGETS cleaning_controller ... DESTINATION lib/${PROJECT_NAME})
ament_package()""", size=8.4, highlight=[13])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("节点 vs 插件", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("节点用 add_executable（生成可执行程序），插件用 add_library（生成共享库）。这是两者在 CMake 层的根本区别。",
     {"color": C["gray"], "size": 10.3}),
    ("ament_target_dependencies", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("一次把目标需要的头文件路径、库、传递依赖全加上，比手写 target_link_libraries 省事，也不会漏传递依赖。",
     {"color": C["gray"], "size": 10.3}),
    ("pluginlib 导出", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("pluginlib_export_plugin_description_file 把 xml 注册到 ament index，Nav2 启动时才能扫描到这个插件。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 35 节点继承与接口 ----
s, y = newpage("C++ 对照", "节点类：继承 Node + shared_ptr 成员")
cppcode(s, 0.62, 1.32, 7.35, """class CleaningController : public rclcpp::Node {
public:
  CleaningController() : Node("cleaning_controller") {
    this->declare_parameter<double>("battery_low_pct", 20.0);
    battery_low_ = this->get_parameter("battery_low_pct").as_double();
    auto qos = rclcpp::QoS(10)
      .reliability(rclcpp::ReliabilityPolicy::BestEffort);
    status_sub_ = this->create_subscription<RobotStatus>(
      "/robot_status", qos, [this](const RobotStatus::SharedPtr msg){
        on_status(msg); });
    client_ = this->create_client<StartClean>("/start_clean");
    timer_ = this->create_wall_timer(500ms, [this]{ dispatch_next(); });
  }
private:
  rclcpp::Subscription<RobotStatus>::SharedPtr status_sub_;
  rclcpp::Client<StartClean>::SharedPtr client_;
  rclcpp::TimerBase::SharedPtr timer_;
  double battery_low_;
};""", size=8.4, highlight=[5, 15])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("继承 + 构造里建接口", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("和 Python 的结构完全一样：继承 Node，构造函数里 declare_parameter、create_*，逻辑放回调。只是类型都明写了。",
     {"color": C["gray"], "size": 10.3}),
    ("接口都是 shared_ptr 成员", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("存成成员才活得久；节点析构时接口按声明逆序自动注销（LearningCPP 07/09 的 RAII 在这里真用上）。",
     {"color": C["gray"], "size": 10.3}),
    ("lambda 捕获 this", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("回调用 [this] 捕获，因为接口是成员、生命周期由节点托管。裸 this 安全的前提就是对象用 make_shared 造（Python 里没有这个问题）。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 36 cleaning_controller 对照 ----
s, y = newpage("C++ 对照", "cleaning_controller：两种语言写同一件事")
cppcode(s, 0.62, 1.32, 7.35, """void dispatch_next() {
  if (status_ && status_->battery_pct < battery_low_) return;
  if (!client_->wait_for_service(1s)) return;
  auto zone = zones_[idx_ % zones_.size()]; idx_++;
  zone_pub_->publish(zone);
  auto req = std::make_shared<StartClean::Request>();
  req->zone_id = zone.zone_id;
  // 异步调用：回调里不阻塞（与 Python call_async 对应）
  client_->async_send_request(req,
    [this, id = zone.zone_id](Client<StartClean>::SharedFuture f) {
      auto res = f.get();
      RCLCPP_INFO(get_logger(), "zone %s accepted: %d",
                  id.c_str(), res->accepted);
    });
}""", size=8.6, highlight=[10])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("一一对应的 API", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("Python 的 call_async + add_done_callback ↔ C++ 的 async_send_request(req, cb)。都是「发出去就返回，结果到达时执行器调回调」。",
     {"color": C["gray"], "size": 10.3}),
    ("请求要用 shared_ptr 造", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("C++ 版必须 std::make_shared<Request>()，因为异步回调会持有它到结果回来。Python 里直接 Request() 就行 —— GC 帮你管。",
     {"color": C["gray"], "size": 10.3}),
    ("lambda 按值捕获 id", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("[this, id = zone.zone_id] 把 zone_id 复制进闭包，避免回调执行时 zone 已被下一轮覆盖。这是 C++ 特有的生命周期细节。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 37 robot_status 对照 ----
s, y = newpage("C++ 对照", "robot_status_node：tf2::getYaw 与消息赋值")
cppcode(s, 0.62, 1.32, 7.35, """void publish_status() {
  RobotStatus msg;
  msg.robot_id = robot_id_;
  msg.battery_pct = battery_;
  msg.stamp = this->get_clock()->now();   // 仿真时钟
  if (odom_) {
    msg.x = static_cast<float>(odom_->pose.pose.position.x);
    msg.y = static_cast<float>(odom_->pose.pose.position.y);
    const auto &q = odom_->pose.pose.orientation;  // 四元数->yaw
    double siny = 2.0 * (q.w*q.z + q.x*q.y);
    double cosy = 1.0 - 2.0 * (q.y*q.y + q.z*q.z);
    msg.yaw = static_cast<float>(std::atan2(siny, cosy));
  }
  pub_->publish(msg);
}""", size=8.8, highlight=[9])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("消息是普通结构体", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("C++ 的 RobotStatus msg 是 rosidl 生成的结构体，字段直接赋值；Python 版是同名类，写法几乎一样，只是类型在编译期就定死了。",
     {"color": C["gray"], "size": 10.3}),
    ("实测：tf2 链接的坑", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("最初用 tf2::getYaw 编译报 undefined reference（tf2_geometry_msgs 是 INTERFACE 库，链接没传进来）。真机实测后改成手写 atan2，与 Python 版同公式、零额外依赖。",
     {"color": C["gray"], "size": 10.3}),
    ("static_cast 不能省", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("odom 的 position 是 double，RobotStatus 字段是 float32，C++ 必须显式转换；Python 里 float 直接塞进去。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 38 dwa_monitor 对照 ----
s, y = newpage("C++ 对照", "dwa_monitor：订阅统计的 C++ 写法")
cppcode(s, 0.62, 1.32, 7.35, """class DWAMonitor : public rclcpp::Node {
public:
  DWAMonitor() : Node("dwa_monitor") {
    sub_ = create_subscription<Twist>("/cmd_vel", 10,
      [this](const Twist::SharedPtr msg){ on_cmd(msg); });
    timer_ = create_wall_timer(5s, [this]{ report(); });
  }
private:
  void on_cmd(const Twist::SharedPtr msg) {
    double v = msg->linear.x;
    n_++; sum_lin_ += v;
    if (v * last_lin_ < -1e-6) flips_++;
    last_lin_ = v;
  }
  void report() {
    RCLCPP_INFO(get_logger(), "avg v=%.3f flips=%zu",
                sum_lin_/n_, flips_);
  }
};""", size=8.7, highlight=[12])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("回调签名不同", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("C++ 订阅回调收 const SharedPtr，要写 msg->linear.x；Python 收消息对象，写 msg.linear.x。一个指针箭头、一个点，是最直观的差异。",
     {"color": C["gray"], "size": 10.3}),
    ("成员变量要初始化", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("n_、sum_lin_、flips_ 都在类里给初值 0；Python 版在 __init__ 里赋。C++ 忘了初始化就是未定义行为。",
     {"color": C["gray"], "size": 10.3}),
    ("日志宏", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("RCLCPP_INFO 对应 Python 的 get_logger().info，printf 风格格式化。两边日志都会进 /rosout，可用 ros2 topic echo /rosout 看。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 39 DWA critic 插件 ----
s, y = newpage("C++ 对照", "自定义 DWA critic：Python 做不到的部分")
cppcode(s, 0.62, 1.32, 7.35, """class WallHugCritic : public dwb_core::TrajectoryCritic {
public:
  void onInit() override {                 // 注意：initialize 非虚！
    auto nh = node_.lock();                // node_ 是 WeakPtr，要 lock
    if (!nh) return;
    const std::string pre = dwb_plugin_name_ + "." + name_;
    nh->declare_parameter(pre + ".desired_wall_dist", 0.3);
    desired_wall_dist_ = nh->get_parameter(
      pre + ".desired_wall_dist").as_double();
  }
  double scoreTrajectory(
      const dwb_msgs::msg::Trajectory2D &traj) override {
    const auto &p = traj.poses[traj.poses.size()/2];  // Pose2D: 直接 .x/.y
    double dist = std::hypot(p.x, p.y);
    return weight_ * std::pow(dist - desired_wall_dist_, 2);  // cost 小=好
  }
private:
  double desired_wall_dist_{0.3}, weight_{1.0};
};
PLUGINLIB_EXPORT_CLASS(WallHugCritic, dwb_core::TrajectoryCritic);""", size=8.0, highlight=[2, 3, 10])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("critic 就是打分员", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("DWB 对每条候选轨迹调用所有 critic 的 scoreTrajectory，加权求和。你的 critic 返回一个 cost —— Nav2 统一约定「越小越好」。",
     {"color": C["gray"], "size": 10.3}),
    ("教学版 vs 生产版", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("这里用轨迹中点到原点的距离近似「离墙程度」，只为讲清接口。生产版应查 costmap 里每个轨迹点到最近障碍的真实距离。",
     {"color": C["gray"], "size": 10.3}),
    ("score 必须快", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("每周期几百条轨迹 × 每个 critic，scoreTrajectory 会被调用几百次。里面别做重 IO 或复杂分配，否则直接拖垮 20 Hz 控制回路。",
     {"color": C["gray"], "size": 10.3}),
    ("实测发现（已修正本页代码）", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("Jazzy 里 initialize() 不是虚函数，覆盖它会编译失败 —— 正确做法是覆盖 onInit()；node_ 是 WeakPtr 要 lock()；traj.poses 是 Pose2D 数组，直接 .x/.y 而非 .pose.position。这三处都是真机编译暴露出来的。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 40 pluginlib 注册 ----
s, y = newpage("C++ 对照", "pluginlib：让 Nav2 找到你的插件")
cppcode(s, 0.62, 1.32, 6.55, """# wall_hug_critic.xml（插件描述文件）
<library path="sweeper_navigation">
  <class name="sweeper_navigation::WallHugCritic"
         type="sweeper_navigation::WallHugCritic"
         base_class_type="dwb_core::TrajectoryCritic">
    <description>Wall-hugging DWB critic</description>
  </class>
</library>

# CMakeLists.txt 里导出
pluginlib_export_plugin_description_file(
  nav2_core wall_hug_critic.xml)""", size=8.8)
steps_strip(s, 4.60, [
    ("① 继承基类", "TrajectoryCritic", C["blue"]),
    ("② 实现 score", "返回 cost", GREEN),
    ("③ EXPORT_CLASS", "注册类型", PURPLE),
    ("④ xml + CMake 导出", "进 ament index", AMBER),
], h=0.85)
paras(s, 0.62, 5.70, 12.08, 1.20, [
    ("缺一步会怎样", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("忘了 pluginlib_export_plugin_description_file，编译能过，但运行时 controller_server 报「Could not load class」—— 因为 ament index 里没有你的插件。用 ros2 pkg prefix sweeper_navigation 确认库路径，再看 share 下有没有 xml。",
     {"color": C["gray"], "size": 11.0}),
], size=11.0, gap=6)

# ---- 41 启用插件 ----
s, y = newpage("C++ 对照", "在 yaml 里启用自定义 critic")
shcode(s, 0.62, 1.32, 7.35, """controller_server:
  ros__parameters:
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      critics: ["RotateToGoal", "Oscillation", "BaseObstacle",
                "WallHug",              # 加入自定义 critic
                "PathAlign", "PathDist", "GoalDist"]
      WallHug.plugin: "sweeper_navigation::WallHugCritic"
      WallHug.desired_wall_dist: 0.3
      WallHug.weight: 1.0""", size=8.9, highlight=[5, 7])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("三件事对齐", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("critics 列表里加名字（WallHug）、写类名（WallHug.plugin）、给参数。名字、类名、参数前缀三处必须一致。",
     {"color": C["gray"], "size": 10.3}),
    ("权重从小开始", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("新 critic 先给 0.5~1.0 的小权重，在 rviz 里可视化打分分布，确认高分区对应期望行为，再加到 10+。一上来给大权重会一票否决其他指标。",
     {"color": C["gray"], "size": 10.3}),
    ("改完要重编 C++", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("加了新插件源码必须 colcon build 并 source；只改 yaml 参数则用 symlink-install 即时生效。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ---- 42 C++ 编译运行 ----
s, y = newpage("C++ 对照", "C++ 工作区：编译与运行（命令和 Python 版一样）")
shcode(s, 0.62, 1.32, 7.35, """source /opt/ros/jazzy/setup.bash
cd cpp/                      # C++ 工作区
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash

# 验证可执行文件
ros2 run sweeper_navigation cleaning_controller
ros2 pkg executables sweeper_navigation

# 整套启动（launch 与 Python 版字节级相同）
ros2 launch sweeper_bringup bringup.launch.py""", size=8.9, highlight=[4])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("命令层面无差别", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("colcon build、source、ros2 run/launch 对 Python 和 C++ 包完全一样 —— ROS2 把语言差异藏在构建系统后面。",
     {"color": C["gray"], "size": 10.3}),
    ("两个工作区不要同时 source", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("python/ 与 cpp/ 有同名包。先 source 哪个，ros2 run 就找哪个的可执行文件。切换时新开终端，或按需要的顺序重新 source。",
     {"color": C["gray"], "size": 10.3}),
    ("插件版要先编 sweeper_msgs", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("依赖顺序由 colcon 自动解析，全量 build 没问题；若用 --packages-select 单独编 navigation，先确保 msgs 已编译并 source。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============================================================
# PART 5 DWA 原理
# ============================================================
s, y = newpage("DWA 原理", "DWA 是什么：在速度空间里挑一条最好的轨迹")
three_cards(s, 1.32, [
    ("D = Dynamic", "动态环境", "实时考虑障碍物的当前位置，每周期重新采样 —— 和全局规划「一次算好不变」相对。", C["blue"]),
    ("W = Window", "采样窗口", "在 (v, ω) 速度空间里采样几百个候选速度，受最大速度和加速度限制。", GREEN),
    ("A = Approach", "评价选择", "对每条候选速度预测轨迹，用多个 critic 打分，选 cost 最小的执行。", PURPLE),
], h=3.20, size=10.6)
shcode(s, 0.62, 4.75, 12.08, """每个控制周期（20 Hz = 每 50 ms）：
  采样 (v, ω) → 预测轨迹 → 多个 critic 打分 → 选最低 cost → 发 /cmd_vel
  → 下一个周期重新来一遍（所以叫「动态窗口」）""", size=9.0)
callout(s, 0.62, 6.05, 12.08, 0.95,
        [("一句话：", {"color": C["blue"], "bold": True}),
         ("DWA 不做长期规划，它只回答「接下来 1.7 秒我该以多大速度走」；长期路线由全局规划器给，DWA 负责贴着这条线避开眼前障碍。", {})],
        tone="blue", size=11.4)

# ---- 44 轨迹预测 ----
s, y = newpage("DWA 原理", "速度采样 → 轨迹预测")
# 画采样网格示意图
rect(s, 0.62, 1.35, 5.40, 4.20, fill=C["card_bg"], line=C["line"], radius=True)
text(s, 0.85, 1.52, 4.95, 0.28, "(v, ω) 速度采样空间", size=11.5, color=C["navy"], bold=True)
# 坐标轴
line(s, 1.25, 5.05, 4.30, 0, color=C["gray_foot"], width=1.2)
line(s, 1.25, 5.05, 0, -3.10, color=C["gray_foot"], width=1.2)
text(s, 5.55, 5.10, 0.50, 0.22, "v", size=9.5, color=C["gray_foot"], font=MONO)
text(s, 0.90, 1.85, 0.50, 0.22, "ω", size=9.5, color=C["gray_foot"], font=MONO)
# 采样点
import random
random.seed(7)
for _ in range(46):
    gx = 1.35 + random.random() * 4.05
    gy = 2.05 + random.random() * 2.75
    rect(s, gx, gy, 0.09, 0.09, fill=C["pale_blue"], radius=True)
# 一个被选中的点
rect(s, 4.30, 2.75, 0.16, 0.16, fill=GREEN, radius=True)
text(s, 3.05, 3.05, 2.90, 0.26, "绿色 = 得分最低，被选中", size=9.2, color=GREEN, bold=True)
paras(s, 6.30, 1.35, 6.40, 5.55, [
    ("采样空间受三层限制", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("① 最大速度：max_vel_x / max_vel_theta；② 加速度限制：acc_lim_x / acc_lim_theta（这一步不可达的点直接排除）；③ 障碍约束：在 sim_time 内会撞上障碍的速度也要排除。",
     {"color": C["gray"], "size": 10.5}),
    ("采样密度 vs 实时性", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("vx_samples × vtheta_samples = 400 个点。点越多越可能找到好轨迹，但打分计算量线性增长。20 Hz 控制周期只有 50 ms，采样数不能无限加。",
     {"color": C["gray"], "size": 10.5}),
    ("每条速度展开成轨迹", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("按 sim_time 和 linear_granularity 把 (v,ω) 积分成一串轨迹点，交给 critic 打分。轨迹是否撞障碍，靠 costmap 查询每个点。",
     {"color": C["gray"], "size": 10.5}),
], size=10.5, gap=7)

# ---- 45 评价函数 ----
s, y = newpage("DWA 原理", "评价函数：多个 critic 加权求和")
shcode(s, 0.62, 1.32, 6.30, """total_cost = Σ  weight_i × score_i(trajectory)

PathAlign   轨迹贴合全局路径的程度     scale 32
PathDist    轨迹终点离全局路径多远     scale 32
GoalDist    轨迹终点离目标点多近       scale 24
BaseObstacle 轨迹是否穿过障碍          scale 0.02
Oscillation 是否来回震荡               scale 10
RotateToGoal 接近目标时是否先转正      scale 32

→ cost 最小的轨迹胜出，它的 (v, ω) 发给 /cmd_vel""", size=8.9)
paras(s, 7.20, 1.32, 5.50, 5.55, [
    ("为什么要多个 critic", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("单一指标会走偏：只看离目标近会撞墙，只看避障会原地不动。多个 critic 各管一面，加权和才平衡。",
     {"color": C["gray"], "size": 10.5}),
    ("scale 是权重不是分数", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("每个 critic 的 score 量纲不同，scale 把它们拉到同一量级。调参调的就是这些 scale 的相对大小。",
     {"color": C["gray"], "size": 10.5}),
    ("BaseObstacle 为何 scale 很小", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("因为障碍碰撞的 cost 本身数值极大（costmap 里是 253+），不需要大权重就有决定性 —— 撞墙的轨迹直接出局。",
     {"color": C["gray"], "size": 10.5}),
], size=10.5, gap=7)

# ---- 46 参数整定 ----
s, y = newpage("DWA 原理", "参数整定：按「症状 → 参数」查表")
table(s, 0.62, 1.35, 12.08, [3.4, 4.3, 4.38], [
    ["症状", "先调谁", "原理"],
    ["走走停停、速度抖动", "sim_time↑ / acc_lim↓", "看得更远、加减速更缓，轨迹更平滑"],
    ["贴近障碍甚至剐蹭", "inflation_radius↑", "代价地图给障碍留更大安全圈"],
    ["绕远、不沿规划路径", "PathDist.scale↑", "更惩罚偏离全局路径的轨迹"],
    ["原地转圈不前进", "GoalDist.scale↑", "增强朝目标的吸引力"],
    ["过窄门口过不去", "robot_radius↓ / 分辨率↑", "别把自己「吃」得太胖"],
], size=9.8, row_h=0.68)
callout(s, 0.62, 5.95, 12.08, 1.05,
        [("调参方法论：", {"color": C["blue"], "bold": True}),
         ("一次只改一个参数；用 ros2 bag 录同一场景，改前改后回放对比；配合 dwa_monitor 的 speed / sign_flips 量化。DWA 参数强耦合，同时改多个等于什么都没学到。", {})],
        tone="blue", size=11.4)

# ============================================================
# PART 6 收尾
# ============================================================
s, y = newpage("收尾", "常见坑清单：从环境到插件")
pitfall_rows(s, 1.22, [
    ("ament_python 缺 setup.cfg",
     "ros2 run 报 No executable found：console_scripts 装到了 bin/ 而非 lib/<包名>/。补 setup.cfg 的 [develop]/[install] script_dir。"),
    ("忘了 source install/setup.bash",
     "新终端 ros2 run / launch 报 Package not found。先 source /opt/ros/jazzy，再 source 工作区。"),
    ("改了 yaml 却没重编 / 改了接口却只增量",
     "用 --symlink-install 改配置免重编；但改 .msg/.srv 或 C++ 后必须 colcon build，脏产物清 build/install/log。"),
    ("use_sim_time 没全设 true",
     "TF 与时间错位、AMCL 报错。桥了 /clock 后所有节点都要 use_sim_time:=true。"),
    ("同时起了 AMCL 和 slam_toolbox",
     "两个都发 map→odom 变换，机器人原地乱跳。建图与定位二选一，分两个 launch。"),
    ("插件编译过但运行时加载失败",
     "忘写 pluginlib_export_plugin_description_file，ament index 里没注册。用 ros2 pkg prefix 查 share 下有无 xml。"),
], pitch=1.14, h=1.00)

# ---- 50 动手任务 ----
s, y = newpage("收尾", "动手任务：把两套工程都跑起来")
rect(s, 0.62, 1.20, 12.08, 5.45, fill=C["card_bg"], radius=True)
rect(s, 0.62, 1.20, 12.08, 5.45, fill=None, line=C["line"], radius=True)
text(s, 0.90, 1.45, 11.5, 0.34, "任务 1（必做）· Python 版跑通自主避障", size=15,
     color=C["blue"], bold=True)
paras(s, 0.90, 1.95, 11.5, 2.05, [
    ("按 README 编译运行 Python 工作区：colcon build → source → ros2 launch sweeper_bringup bringup.launch.py。开 rviz2 加 LaserScan / Costmap / Path，确认机器人绕开障碍箱到达目标。用 dwa_monitor 记录 /cmd_vel 的平均速度和翻转次数。",
     {"color": C["gray"], "size": 11.2}),
], size=11.2, gap=6)
text(s, 0.90, 4.05, 11.5, 0.34, "任务 2（进阶）· C++ 版加一个自定义 critic", size=15,
     color=PURPLE, bold=True)
paras(s, 0.90, 4.55, 11.5, 1.95, [
    ("在 C++ 工作区复制 wall_hug_critic，改一个「避湿区」critic：读参数 wet_zone 坐标，轨迹点落入该区域就给高 cost。用 pluginlib 注册、在 yaml 启用，重启导航观察机器人是否绕开湿区。验收：rviz 里轨迹不再进入湿区。",
     {"color": C["gray"], "size": 11.2}),
], size=11.2, gap=6)

# ---- 51 下一讲 ----
s = blank(prs)
rect(s, 0, 0, W, 0.06, fill=C["blue"])
text(s, 0.62, 0.22, 12.0, 0.26, f"{LEC} · 收尾", size=11, color=C["blue"], bold=True)
text(s, 0.62, 0.55, 12.08, 0.52, "下一讲：11C 低空无人机 RRT", size=23, color=C["navy"], bold=True)
rect(s, 0.62, 1.55, 12.08, 2.35, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.88, 11.30, 0.45, "11C · 低空无人机 RRT 全局规划", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.50, 11.30, 1.10,
     "四旋翼上的构型空间与采样 · RRT 快速扩展随机树 · 碰撞检测\n"
     "与本讲 DWA 对照：一个管全局离散规划，一个管局部连续避障",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.25, 12.08, 1.95,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("① 本讲的 DWA 是「局部、连续、实时」的避障；11C 的 RRT 是「全局、离散、一次性」的规划。两者在 Nav2 里是上下游关系 —— 全局规划器给路径，局部控制器盯执行。\n"
          "② 本讲两套代码并行的写法会延续到 11C：Python 先把 RRT 画出来，C++ 再落到 Nav2 的 planner 插件里。", {})],
        tone="blue", size=12.2)
text(s, 0.62, 6.55, 12.08, 0.40, "11B · 扫地机器人 DWA 实战 · 完", size=13,
     color=C["gray"], align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
