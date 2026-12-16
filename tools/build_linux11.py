# -*- coding: utf-8 -*-
"""11-（加餐）Linux 下的 ROS2 与 C++ 开发常用知识（22 页，教材式）

主线仍是 Linux：把 g++ / CMake / ld.so / /proc / /dev/shm 这些 01–10 讲学过的机制，
落到 ROS2 + C++ 日常开发最常用的那 20% 上。

证据来源：
  A. 本机当前真跑（06-deck/lab11 与 shell）：g++ 11.4 / cmake 3.22 / readelf / nm / ldd /
     df /dev/shm / ulimit / sysctl / ip / ss / taskset / chrt
  B. 项目遗留产物 sweeper_ros2/sweeper_cpp_ws（2026-12-13 构建）：
     - plan_node：readelf -d 得 13 条 NEEDED（librclcpp.so、libnav_msgs__rosidl_typesupport_cpp.so…）
     - ldd plan_node：librclcpp.so => not found（没 source，且本机 /opt/ros 不在）
     - libsweeper_core.a：nm -C 反改编得 sweeper::astar(sweeper::GridMap const&, double, …)
     - log/build_2026-12-13_15-00-57/events.log：colcon 的 cmake --build / --install 步骤
  边界：本机 root 层重置后 /opt/ros 不存在、packages.ros.org 超时，ros2 CLI 跑不了——
        凡 ros2 命令的口径只讲不贴输出，不编造。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from figlib import (box, arrow, varrow, chain, vchain, note, indent_tree, shape)
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

TOTAL = 22
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningLinux", "11-ROS2与C++开发常识.pptx")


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
    text(s, 1.05, 1.20, 10.0, 0.24, "LearningLinux · 加餐（10 讲之后）", size=11.5,
         color=P["blue"], bold=True)
    text(s, 1.05, 1.54, 11.4, 0.92, "Linux 下的 ROS2 与 C++ 开发常用知识",
         size=34, color=P["green"], bold=True)
    text(s, 1.05, 2.52, 11.8, 0.40,
         "g++ 选项、CMake target、nm 反改编、NEEDED、QoS、/dev/shm 与 ROS_DOMAIN_ID——日常最常用的那 20%",
         size=15.5, color=P["sub"])
    hairline(s, 3.24, 1.05, 10.9)
    trio = [("22", "页", "四节：环境 / C++ / 运行时 / 排障"),
            ("2", "类证据", "本机 g++/nm/readelf 实测 + sweeper_cpp_ws 构建产物"),
            ("0", "编造输出", "本机当前 /opt/ros 不在：ros2 CLI 只讲口径")]
    x = 1.05
    for big, unit, lab in trio:
        kpi(s, x, 3.52, 3.55, big, unit, lab, big_size=36)
        x += 3.70
    quote(s, 1.05, 5.10, 10.9, 0.76,
          "ROS2 与 C++ 的日常问题，八成最后都落到 Linux 上：库找不到是 ld.so 的事，节点没反应是 /dev/shm 与域号的事，符号对不上是 ABI 的事。",
          size=12.8)
    text(s, 1.05, 6.18, 10.9, 0.24,
         "证据 A：本机 g++ 11.4 / cmake 3.22 / readelf / nm / ldd / df / ulimit 真跑；证据 B：sweeper_cpp_ws 的 plan_node 与 libsweeper_core.a。",
         size=9.4, color=P["line"])
    text(s, 1.05, 6.46, 9.4, 0.24, "Windows 只作页脚类比，不作讲解主线。", size=9.6, color=P["line"])
    text(s, W - M - 1.2, 6.46, 1.2, 0.24, f"11 / {TOTAL}", size=9.6,
         color=P["line"], align=PP_ALIGN.RIGHT)


# ============================================================ 02 结构
def p02(prs):
    s, y = pg(prs, "结构", "四节：环境、C++、运行时、排障——每一节都落回 Linux",
              "§1 环境与工作空间（p4–p7）、§2 C++ 工程常识（p8–p12）、§3 ROS2 运行时（p13–p17）、§4 排障与坑（p18–p21）")
    secs = [("§1", "环境与工作空间", "p4–p7", "/opt/ros 布局、为什么每次要 source、colcon、ament_cmake", "green"),
            ("§2", "C++ 工程常识", "p8–p12", "g++ 选项、CMake target、nm/c++filt、静态库与 NEEDED", "orange"),
            ("§3", "ROS2 运行时", "p13–p17", "rclcpp 启动链、QoS、环境变量、/dev/shm 与 ulimit", "blue"),
            ("§4", "排障与坑", "p18–p21", "话题不通六步、ros2 工具、/proc 视角、六个坑", "teal")]
    x = M
    for num, name, pgno, desc, tone in secs:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.02, 2.86, 1.22,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.16, y + 0.10, 1.0, 0.24, num, size=10.5, color=_c(tone), bold=True)
        text(s, x + 1.90, y + 0.10, 0.80, 0.22, pgno, size=9.2, color=P["faint"],
             align=PP_ALIGN.RIGHT)
        text(s, x + 0.16, y + 0.40, 2.55, 0.30, name, size=11.2, color=_c(tone), bold=True)
        text(s, x + 0.16, y + 0.74, 2.56, 0.46, desc, size=8.2, color=P["sub"])
        x += 3.06
    label(s, M, y + 1.42, "读法", "orange")
    for i, t in enumerate([
            "这不是 ROS2 教程，是 Linux 课：每个 ROS2 现象都指回 01–10 讲的一条 Linux 机制（ld.so、/proc、ulimit、信号）。",
            "证据分两类且标清：本机当前真跑（g++ 警告、nm、df /dev/shm）与项目构建产物（plan_node 的 NEEDED、libsweeper_core.a 的符号）。",
            "本机 root 层重置后 /opt/ros 不在，ros2 CLI 跑不了——凡 ros2 命令只讲口径与排查顺序，不贴输出。"]):
        text(s, M, y + 1.70 + i * 0.34, CW, 0.30, "·  " + t, size=9.8, color=P["sub"])
    quote(s, M, y + 2.82, CW, 0.62,
          "一句话：ROS2 把节点做成普通 Linux 进程，C++ 把符号改写进 ELF——所以前九讲的工具在这里一个都不用换。",
          size=10.8)
    label(s, M, y + 3.54, "读完你应该能回答的三个问题", "green")
    for i, t in enumerate([
            "为什么在每个新终端里都要 source install/setup.bash，不 source 会报什么？（p5：ldd 显示 librclcpp.so => not found）",
            "ROS2 节点读不到 /map，是话题名错了还是 QoS 不对？（p14、p17：transient_local 与 topic info -v）",
            "节点启动即崩，提示 /dev/shm 或 Too many open files，改哪个数？（p16：df /dev/shm、ulimit -n）"]):
        text(s, M, y + 3.80 + i * 0.32, CW, 0.30, f"0{i+1}  " + t, size=9.4, color=P["sub"])
    foot(s, prs, "四节 = 环境与构建、C++/ELF、运行时资源、排障")


# ============================================================ 03 地图
def p03(prs):
    s, y = pg(prs, "地图", "一个 ROS2 C++ 节点，在 Linux 上要过六道关",
              "从源码到“另一个终端能看到你的话题”，每一步对应一个 Linux 机制")
    steps = [("源码", "src/*.cpp + hpp", "g++ 编译", "green"),
             ("colcon/CMake", "build → install", "ament_cmake", "green"),
             ("source", "install/setup.bash", "LD_LIBRARY_PATH / AMENT_PREFIX_PATH", "orange"),
             ("进程", "ros2 run 或直接跑", "execve → ld.so → main", "orange"),
             ("rclcpp", "init → Node → spin", "executor 等回调", "blue"),
             ("DDS", "/dev/shm + UDP 端口", "发现、匹配、传数据", "teal")]
    x = M
    for i, (t, sub, sub2, tone) in enumerate(steps):
        w = 1.85
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.04, w, 0.96,
              fill=None, line=_c(tone), line_w=1.0)
        text(s, x + 0.04, y + 0.10, w - 0.08, 0.26, t, size=10.0, color=_c(tone),
             bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 0.04, y + 0.38, w - 0.08, 0.24, sub, size=7.4, color=P["sub"],
             align=PP_ALIGN.CENTER)
        text(s, x + 0.04, y + 0.64, w - 0.08, 0.30, sub2, size=6.8, color=P["faint"],
             align=PP_ALIGN.CENTER)
        x += w + 0.166
    label(s, M, y + 1.20, "每一道关失败时，你看到的原文", "orange")
    rows = [["关", "失败原文（本课实测或标准）", "回查哪讲"],
            ["g++ 编译", "error: unused variable … [-Werror=unused-variable]（本机 p8 实测）", "09 编译链接"],
            ["ld.so 加载", "error while loading shared libraries: librclcpp.so: cannot open…", "09 + 本讲 p5"],
            ["source 缺失", "ldd 显示 librclcpp.so => not found（本机 p5 实测）", "本讲 p5–p6"],
            ["DDS 发现", "ros2 node list 为空（域号/多播/RMW，讲口径不贴输出）", "本讲 p15–p17"],
            ["资源上限", "/dev/shm 小、Too many open files、无法锁页", "08 + 本讲 p16"]]
    table(s, M, y + 1.48, CW, [1.35, 7.40, 3.33], rows, size=7.8, row_h=0.40)
    label(s, M, y + 3.90, "怎么用这张图", "orange")
    for i, t in enumerate([
            "先定位失败在第几关：有 g++ 报错是第一关，有 “cannot open shared object” 是第二/三关，进程能起但没话题是第五/六关。",
            "第二/三关的钥匙只有一条：source 顺序（先 /opt/ros/humble/setup.bash，再工作空间 install/setup.bash）。",
            "第五/六关的钥匙在 /proc 与 /dev/shm：wchan 看线程在等什么，df -h /dev/shm 看共享内存够不够。"]):
        text(s, M, y + 4.18 + i * 0.30, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    foot(s, prs, "六道关：编译 → 安装 → source → 加载 → 回调 → DDS")


# ============================================================ 04 §1 /opt/ros 布局
def p04(prs):
    s, y = pg(prs, "§1 环境", "/opt/ros/humble 里有什么，source 到底改了哪些变量",
              "ROS2 不是“一个可执行文件”，是一套 install 前缀（prefix）+ 一堆环境变量")
    rows = [["路径 / 变量", "放什么 / 干什么", "平时用在哪"],
            ["/opt/ros/humble/bin", "ros2、ros2cli 等命令", "PATH 里第一个 ros2"],
            ["/opt/ros/humble/lib", "librclcpp.so、librcl.so、librmw.so 与各包可执行", "ld.so 按 NEEDED 找这些 .so"],
            ["/opt/ros/humble/include", "rclcpp/rclcpp.hpp 等头文件", "g++ -I 的搜索路径"],
            ["/opt/ros/humble/share", "每个包的 package.xml、ament_index、CMake 配置", "find_package(rclcpp) 找到它"],
            ["/opt/ros/humble/setup.bash", "把上面四处写进环境变量", "每个新终端第一句 source"],
            ["工作空间 install/setup.bash", "在 /opt/ros 之上叠加你自己的包", "colcon build 之后 source 它"]]
    table(s, M, y + 0.02, CW, [2.55, 5.85, 3.68], rows, size=7.8, row_h=0.40)
    label(s, M, y + 2.98, "source 之后多出来的四个变量", "orange")
    for i, t in enumerate([
            "AMENT_PREFIX_PATH / CMAKE_PREFIX_PATH：告诉 find_package 去哪找包（p7 的 find_package(rclcpp) 靠它）。",
            "LD_LIBRARY_PATH：告诉 ld.so 去哪找 librclcpp.so 这类 .so（p5 的 not found 就是它没设）。",
            "PYTHONPATH：ros2 CLI 本身是 Python 写的，找 ros2cli 模块靠它。",
            "PATH：让 ros2 命令与你的节点可执行文件能被直接敲出来。"]):
        text(s, M, y + 3.22 + i * 0.28, CW, 0.28, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 4.40, CW, 0.50,
          "口径：source 不是“安装”，它只是在一个 shell 进程里 export 变量——所以新开终端要重来一遍；写进 ~/.bashrc 才会自动生效。",
          size=10.4)
    foot(s, prs, "source = 设置 PATH / LD_LIBRARY_PATH / AMENT_PREFIX_PATH / PYTHONPATH")


# ============================================================ 05 §1 NEEDED 实测
def p05(prs):
    s, y = pg(prs, "§1 实测", "ldd 说 librclcpp.so => not found：这就是为什么必须 source",
              "sweeper_cpp_ws 的 plan_node（12-13 构建）——readelf -d 数出 13 条 NEEDED，ldd 全是 not found")
    out_block(s, M, y + 0.02, 7.45, 1.70, [
        "$ readelf -d .../lib/sweeper_planner_cpp/plan_node | grep -c NEEDED",
        "13",
        "$ readelf -d ... | grep NEEDED | head -4",
        "  [librclcpp.so]  [libnav_msgs__rosidl_typesupport_cpp.so]",
        "  [libstd_msgs__rosidl_typesupport_cpp.so]  [librcutils.so] …",
        "$ ldd .../plan_node | head -3       # 当前 /opt/ros 不在、也没 source",
        "  librclcpp.so => not found",
        "  libnav_msgs__rosidl_typesupport_cpp.so => not found"],
        size=7.9, label="本机真跑：项目产物 plan_node 的 NEEDED 与 ldd")
    rows = [["NEEDED 里的库", "谁提供", "干什么"],
            ["librclcpp.so", "rclcpp 包", "C++ 客户端库：Node、Publisher"],
            ["librcl.so / librmw.so", "rcl / rmw", "C 层与中间件抽象层"],
            ["lib…__rosidl_typesupport_cpp.so", "消息包", "nav_msgs / std_msgs 的 C++ 类型支持"],
            ["libtracetools.so", "tracetools", "rclcpp 自带的追踪点"],
            ["libstdc++.so.6 / libc.so.6", "系统", "C++ 标准库与 libc（不随 ROS 走）"]]
    table(s, 8.30, y + 0.02, 4.40, [1.65, 1.05, 1.70], rows, size=7.4, row_h=0.40)
    label(s, M, y + 1.94, "两条口径", "orange")
    for i, t in enumerate([
            "NEEDED 只记库名（SONAME），不记路径——ld.so 运行时按 LD_LIBRARY_PATH / RUNPATH / 缓存 去找（09 讲搜索顺序）。",
            "readelf -d 只读 ELF、不执行程序；ldd 是脚本会执行程序。查依赖优先 readelf -d（09 讲已实测）。"]):
        text(s, M, y + 2.22 + i * 0.32, CW, 0.30, "·  " + t, size=9.6, color=P["sub"])
    quote(s, M, y + 2.98, CW, 0.60,
          "口径：本机 ldd 的 not found 有两层原因叠在一起——/opt/ros/humble 被重置没了，且这个 shell 没 source 工作空间；修法只有一条：先装回 /opt/ros，再 source install/setup.bash。",
          size=10.2)
    out_block(s, M, y + 3.74, 7.45, 0.74, [
        "source /opt/ros/humble/setup.bash       # 先：ROS2 本体",
        "source ~/…/sweeper_cpp_ws/install/setup.bash   # 后：自己的工作空间"],
        size=7.9, label="正确的 source 顺序")
    foot(s, prs, "13 条 NEEDED；ldd not found = 没 source 或 /opt/ros 不在")


# ============================================================ 06 §1 工作空间
def p06(prs):
    s, y = pg(prs, "§1 构建", "工作空间四个目录：src 写代码，build / install / log 都是产物",
              "sweeper_cpp_ws 的真实结构，来自 12-13 的 colcon build")
    out_block(s, M, y + 0.02, 7.45, 1.70, [
        "sweeper_cpp_ws/",
        "├── src/sweeper_planner_cpp/{CMakeLists.txt, package.xml, include/, src/}",
        "├── build/sweeper_planner_cpp/        # CMake 中间产物",
        "│   └── libsweeper_core.a            # 核心静态库（nm -C 见 p10）",
        "├── install/sweeper_planner_cpp/",
        "│   ├── lib/sweeper_planner_cpp/{plan_node, bench}",
        "│   └── share/sweeper_planner_cpp/   # package.xml / *.dsv / hook",
        "└── log/build_2026-12-13_15-00-57/events.log"],
        size=8.0, label="本机真跑：ls / find 得到的目录结构（节选）")
    rows = [["目录", "是什么", "能删吗"],
            ["src/", "你写的源码与 CMakeLists / package.xml", "不能，这是唯一真源"],
            ["build/", "CMake 缓存、.o、libsweeper_core.a", "能，删了重编"],
            ["install/", "colcon install 的结果：可执行、share、setup.bash", "能，删了重编"],
            ["log/", "每次构建的 events.log / logger_all.log", "能，纯日志"]]
    table(s, 8.30, y + 0.02, 4.40, [0.85, 2.60, 0.95], rows, size=7.6, row_h=0.44)
    label(s, M, y + 1.96, "colcon 常用三条", "orange")
    for i, t in enumerate([
            "colcon build：全量构建；--packages-select 包名 只编一个；--symlink-install 让 install 里用软链指回 src（改 Python/配置不用重编）。",
            "构建日志就在 log/ 下：events.log 是机器可读事件，logger_all.log 是文本日志；失败时先看 returncode 非 0 的 Job。",
            "本机实测：events.log 里记录了 cmake --build … -- -j2 -l2、[100%] Built target bench、cmake --install … 与 returncode 0。"]):
        text(s, M, y + 2.24 + i * 0.34, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.36, CW, 0.58,
          "口径：colcon 自己不是编译器，它只是按依赖顺序对每个包调 cmake --build 与 cmake --install——所以 09 讲的编译链接知识原样适用。",
          size=10.2)
    analogy(s, y + 4.14, "src 是菜谱，build 是备菜台，install 是端上桌的成品，log 是后厨的流水账——桌子翻了重端就行，菜谱别丢。")
    foot(s, prs, "src 写、build 中间、install 成品、log 流水；colcon = 按序调 cmake")


# ============================================================ 07 §1 package.xml / CMakeLists
def p07(prs):
    s, y = pg(prs, "§1 骨架", "最小骨架：package.xml 四条依赖 + CMakeLists 三句关键",
              "取自 sweeper_planner_cpp 的真实文件（节选）")
    out_block(s, M, y + 0.02, 7.45, 1.78, [
        "# package.xml（格式 3）",
        "<buildtool_depend>ament_cmake</buildtool_depend>",
        "<depend>rclcpp</depend> <depend>nav_msgs</depend> <depend>std_msgs</depend>",
        "<export><build_type>ament_cmake</build_type></export>",
        "# CMakeLists.txt（节选）",
        "find_package(ament_cmake REQUIRED)  find_package(rclcpp REQUIRED)",
        "add_executable(plan_node src/plan_node.cpp)",
        "ament_target_dependencies(plan_node rclcpp nav_msgs geometry_msgs std_msgs)",
        "install(TARGETS plan_node bench DESTINATION lib/${PROJECT_NAME})",
        "ament_package()"],
        size=7.9, label="本机真跑：真实文件节选（空行已删）")
    rows = [["一句", "作用", "忘了会怎样"],
            ["find_package", "找到包的 CMake 配置与头文件", "rclcpp/rclcpp.hpp: No such file"],
            ["ament_target_dependencies", "一次加好 include 与 link", "undefined reference to rclcpp::…"],
            ["install(TARGETS)", "把可执行装到 lib/包名/", "ros2 run 找不到可执行"],
            ["ament_package()", "生成 ament 索引与 hook 脚本", "setup.bash 不认这个包"]]
    table(s, 8.30, y + 0.02, 4.40, [1.55, 1.35, 1.50], rows, size=7.4, row_h=0.44)
    label(s, M, y + 2.06, "为什么可执行装到 lib/包名/ 而不是 bin/", "orange")
    for i, t in enumerate([
            "ament 约定：ros2 run 包名 可执行名 会去 install/<包>/lib/<包名>/ 下找——这是 ros2 run 的实现前提（p6 install 树可见）。",
            "核心算法库 sweeper_core 不依赖 ROS（只 link 自己），所以能被 bench 与单元测试直接复用——这是 CMake target 分层的好处。"]):
        text(s, M, y + 2.34 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.04, CW, 0.58,
          "口径：package.xml 是给 colcon / rosdep / ament 看的元数据；CMakeLists 才是给编译器看的——两边依赖要一致，否则 rosdep 装不全。",
          size=10.2)
    analogy(s, y + 3.82, "package.xml 像包装箱上的清单（谁需要谁），CMakeLists 像装配说明书（先装哪个后装哪个）。")
    foot(s, prs, "find_package → add_executable → ament_target_dependencies → install → ament_package")


# ============================================================ 08 §2 g++ 选项
def p08(prs):
    s, y = pg(prs, "§2 C++", "g++ 选项：不写 -Wall 一个警告都不报，写了 -Werror 才是门禁",
              "lab11/warn.cpp 本机真跑：一个未使用变量 + 一个 size_t→int 的窄化")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ g++ -std=c++17 warn.cpp -o warn ; echo $?",
        "0                                   # 什么都没提示",
        "$ g++ -std=c++17 -Wall -Wextra -Werror warn.cpp -o warn",
        "warn.cpp:4:9: error: unused variable 'unused' [-Werror=unused-variable]",
        "cc1plus: all warnings being treated as errors",
        "$ g++ -std=c++17 -Wall -Wextra -Wconversion warn.cpp -o warn",
        "warn.cpp:6:19: warning: conversion from 'size_type' {aka 'long unsigned int'}",
        "  to 'int' may change value [-Wconversion]"],
        size=7.8, label="本机真跑：三组 g++ 选项的输出对照")
    rows = [["选项", "作用", "日常建议"],
            ["-std=c++17", "语言标准", "Humble 用 C++17"],
            ["-Wall -Wextra", "常用警告", "必开；-Wpedantic 也开"],
            ["-Werror", "警告变错误", "CI 开，本地可不开"],
            ["-Wconversion", "隐式窄化", "能抓 size_t→int"],
            ["-g / -O2", "调试信息 / 优化", "可同用；Debug 用 -g"],
            ["-fsanitize=address", "ASan 越界检查", "偶发崩溃必开"]]
    table(s, 8.30, y + 0.02, 4.40, [1.30, 1.25, 1.85], rows, size=7.4, row_h=0.36)
    label(s, M, y + 2.56, "读报错的顺序", "orange")
    for i, t in enumerate([
            "C++ 报错有多行：先看第一条 error 的文件:行:列（warn.cpp:4:9），后面的 often 是连带；最后一行 “all warnings being treated as errors” 才是 -Werror 的效果。",
            "本项目 CMakeLists 里 add_compile_options(-Wall -Wextra -Wpedantic -O2)——这就是为什么同一份代码在别人机器能编、这里编不过。"]):
        text(s, M, y + 2.84 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.54, CW, 0.58,
          "口径：-Wall 并不开所有警告（名字叫 all 不是字面意思），-Wconversion 与 -Wshadow 等都要另加——p5 的 size_t→int 窄化就是一个例子。",
          size=10.2)
    analogy(s, y + 4.30, "g++ 默认像不说话的质检员；-Wall 让他开口，-Werror 让问题件直接拦下。")
    foot(s, prs, "-std=c++17 -Wall -Wextra -Wpedantic -O2 是项目基线；Werror / ASan 按场合")


# ============================================================ 09 §2 CMake target
def p09(prs):
    s, y = pg(prs, "§2 CMake", "CMake 三个词就够：target、include、link——其余都是它们的修饰",
              "sweeper_planner_cpp/CMakeLists.txt 里最核心的六行")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "add_library(sweeper_core src/astar.cpp src/dwa.cpp src/coverage.cpp ...)",
        "target_include_directories(sweeper_core PUBLIC",
        "  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>",
        "  $<INSTALL_INTERFACE:include>)",
        "target_compile_features(sweeper_core PUBLIC cxx_std_17)",
        "add_executable(plan_node src/plan_node.cpp)",
        "target_link_libraries(plan_node sweeper_core)",
        "ament_target_dependencies(plan_node rclcpp nav_msgs geometry_msgs std_msgs)"],
        size=7.9, label="本机真跑：CMakeLists.txt 节选（真实文件）")
    rows = [["词", "对应到 Linux 的什么", "本项目的例子"],
            ["target", "最终产物", "sweeper_core 静态库、plan_node 可执行"],
            ["include", "-I 头文件搜索路径", "PUBLIC：谁 link 谁就自动继承"],
            ["link", "-l 与 NEEDED", "plan_node link sweeper_core"],
            ["BUILD_INTERFACE", "只在源码树里有效的路径", "给 build 阶段用"],
            ["INSTALL_INTERFACE", "install 之后的路径", "include/ → install/…/include"]]
    table(s, 8.30, y + 0.02, 4.40, [1.25, 1.70, 1.45], rows, size=7.4, row_h=0.42)
    label(s, M, y + 2.00, "为什么把算法库拆出来", "orange")
    for i, t in enumerate([
            "sweeper_core 只依赖 C++ 标准库，不 include 任何 rclcpp——所以离线基准 bench 与单元测试直接 link 它就能跑。",
            "plan_node 只做“ROS2 适配层”：订阅 /map、调 planner、发 Path（p13 会看它的代码结构）。",
            "PUBLIC 传播：plan_node link sweeper_core 后自动拿到 sweeper_planner_cpp/*.hpp 的 include 路径，不用再写一遍 -I。"]):
        text(s, M, y + 2.28 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.30, CW, 0.58,
          "口径：ament_target_dependencies 是 ROS2 的便捷写法（把头文件与 link 一起加），底层仍然是标准的 target_include_directories / target_link_libraries。",
          size=10.2)
    analogy(s, y + 4.08, "target 像车间要出的成品；include 是图纸放哪，link 是零件从哪来——PUBLIC 就是“我这有图纸，拿走不谢”。")
    foot(s, prs, "target / include / link；PUBLIC 传播；算法库脱离 ROS 才可复用")


# ============================================================ 10 §2 nm / c++filt
def p10(prs):
    s, y = pg(prs, "§2 符号", "nm 里是 _ZN7sweeper5astar…：C++ 函数名在 ELF 里长这样",
              "本机真跑：同一个静态库，nm 看原始符号、nm -C 或 c++filt 还原成人话")
    out_block(s, M, y + 0.02, 7.45, 1.72, [
        "$ nm build/sweeper_planner_cpp/libsweeper_core.a | grep \" T \" | head -2",
        "  T _ZN7sweeper5astarERKNS_7GridMapEddddbb",
        "  T _ZN7sweeper10pathLengthERKSt6vectorISt4pairIddESaIS2_EE",
        "$ nm -C build/.../libsweeper_core.a | grep \" T sweeper\" | head -2",
        "  T sweeper::astar(sweeper::GridMap const&, double, double, double, double, ...)",
        "  T sweeper::pathLength(std::vector<std::pair<double,double>> const&)",
        "$ c++filt _ZN7sweeper5astarERKNS_7GridMapEddddbb",
        "sweeper::astar(sweeper::GridMap const&, double, double, double, double, ...)"],
        size=7.7, label="本机真跑：nm / nm -C / c++filt 对照")
    rows = [["命令", "看什么", "什么时候用"],
            ["nm lib.a", "符号表（原始改编名）", "确认函数有没有编进去"],
            ["nm -C", "反改编后的可读名", "查某个函数在不在"],
            ["c++filt 名字", "单个符号反改编", "报错里出现 _Z… 时"],
            ["nm -D lib.so", "动态导出/导入符号", "查 undefined symbol（09 讲）"],
            ["readelf -Ws 文件", "符号表的完整版", "nm 看不到时（strip / 交叉）"]]
    table(s, 8.30, y + 0.02, 4.40, [1.35, 1.45, 1.60], rows, size=7.4, row_h=0.40)
    label(s, M, y + 1.98, "为什么 C++ 名字被改编", "orange")
    for i, t in enumerate([
            "为了让重载、命名空间、参数类型能区分：astar(GridMap,int) 与 astar(GridMap,double) 必须变成两个不同的符号名。",
            "旧名字（_Z3addii → add(int,int)）是 Itanium ABI 规则；它也是 ABI 的一部分，所以跨编译器/标准库版本必须一致（09 讲）。",
            "查 undefined symbol 时先 nm -C / c++filt 看名字对不对，再确认 extern \"C\" 有没有写（C 头被 C++ 调时）。"]):
        text(s, M, y + 2.26 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.28, CW, 0.58,
          "口径：nm 的 T 表示代码段里的已定义函数、U 表示未定义（要等链接或加载时填）；本库 grep “ T sweeper” 共 10 个函数——这就是 sweeper_core 的全部导出。",
          size=10.0)
    analogy(s, y + 4.06, "符号名像机场里的国际航班代码：编译时用缩写（_Z…），给乘客看时要翻译回文字（sweeper::astar）。")
    foot(s, prs, "nm 看符号 nm -C 看名字；T=已定义 U=未定义；_Z… 用 c++filt")


# ============================================================ 11 §2 库与 NEEDED
def p11(prs):
    s, y = pg(prs, "§2 库", "你的静态库 + 别人的动态库：一个 ROS2 C++ 节点的两份库清单",
              "sweeper_planner_cpp 的产物：libsweeper_core.a（自己编的）与 plan_node（链接了 13 个 .so）")
    rows = [["你的产物", "类型", "怎么来的", "什么时候用"],
            ["libsweeper_core.a", "静态库", "g++ 编 .o + ar 打包（09 讲）", "只能给本项目的可执行用"],
            ["plan_node", "可执行 + 13 条 NEEDED", "g++ 链接 sweeper_core 与 ROS2 的 .so", "运行时由 ld.so 找 .so"],
            ["bench", "可执行", "同上，但只 link sweeper_core", "离线基准，不依赖 /opt/ros"],
            ["share/sweeper_planner_cpp/", "元数据", "ament_package() 生成", "ros2 run / find_package 找得到"]]
    table(s, M, y + 0.02, CW, [2.50, 2.20, 3.55, 3.83], rows, size=7.8, row_h=0.44)
    label(s, M, y + 2.58, "三条要点", "orange")
    for i, t in enumerate([
            "静态库被 link 后代码直接抄进 plan_node，运行时不再需要 .a；动态库（librclcpp.so 等）只留 NEEDED，运行时必须能找到（09 讲）。",
            "bench 不依赖 ROS2 的 .so，所以 /opt/ros 没了它也能跑；plan_node 依赖 /opt/ros 才能加载——这就是两个可执行的 ldd 不同。",
            "share/ 里的 *.dsv 与 hook 脚本是 ament 的“环境变量安装包”：source local_setup.bash 时它们把这些路径塞进环境。"]):
        text(s, M, y + 2.86 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 3.86, CW, 0.56,
          "口径：本机 ldd plan_node 全 not found 不是 plan_node 坏了，是环境里没有它能找到的 .so；readelf -d 只读文件、所以照常出 NEEDED。",
          size=10.2)
    foot(s, prs, ".a 抄进可执行；.so 只留 NEEDED；share/hook 负责环境变量")


# ============================================================ 12 §2 C++ 常用点
def p12(prs):
    s, y = pg(prs, "§2 C++", "写 ROS2 节点最常用的 8 个 C++ 点（每个都能在 plan_node 里找到）",
              "不展开讲语法，只讲在这里的用法与踩坑")
    rows = [["点", "在 plan_node / 日常里的用法", "常见坑"],
            ["unique_ptr / shared_ptr", "节点写 std::make_shared<PlanNode>()；回调里用 ::SharedPtr msg", "循环引用用 weak_ptr"],
            ["移动与 const&", "GridMap grid(std::move(data), …) 把 vector 移走不拷贝", "移动后再读是空"],
            ["override", "子类重写虚函数加 override，编译期查拼错", "缺 override 拼错就静默"],
            ["enum class", "状态机/枚举不与 int 隐式混", "与 int 比较要显式"],
            ["chrono + 字面量", "using namespace std::chrono_literals; 100ms", "单位不同别混加"],
            ["lambda 捕获", "[this](const Msg::SharedPtr msg){ onMap(msg); }", "捕获局部引用，回调越界"],
            ["steady_clock", "测规划耗时：steady_clock::now() 两次相减", "用 system_clock 会被改时间"],
            ["auto 与 size_t", "for (size_t r = 0; r < h; ++r) 别用 int 与 size 比", "-Wsign-compare 会提示"]]
    table(s, M, y + 0.02, CW, [1.85, 6.10, 4.13], rows, size=7.6, row_h=0.44)
    label(s, M, y + 4.04, "一条口径", "orange")
    for i, t in enumerate([
            "plan_node 里 const std::shared_ptr<...> msg 的传递、std::move(data)、chrono 计耗时都是 C++11/17 的常规写法——C++ 基础不牢，ROS2 的代码读起来就像天书。"]):
        text(s, M, y + 4.32 + i * 0.28, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    foot(s, prs, "shared_ptr / move / override / chrono / lambda 捕获 是读 rclcpp 代码的门槛")


# ============================================================ 13 §3 启动链
def p13(prs):
    s, y = pg(prs, "§3 运行时", "一个 rclcpp 节点启动时发生了什么：main → init → Node → spin",
              "对照 plan_node.cpp 的真实结构（sweeper_cpp_ws 源码）")
    steps = [("main", "rclcpp::init(argc, argv)", "初始化：解析参数、建 context"),
             ("Node", "Node(\"sweeper_coverage_node_cpp\")", "节点名 + 参数声明"),
             ("接口", "create_subscription / create_publisher", "/map (transient_local) / coverage_path"),
             ("executor", "rclcpp::spin(node)", "等回调：epoll 上等 DDS 事件"),
             ("退出", "rclcpp::shutdown()", "SIGINT/SIGTERM 正常退")]
    x = M
    for i, (t, sub, sub2) in enumerate(steps):
        w = 2.30
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 0.04, w, 0.96,
              fill=None, line=_c("blue" if i < 4 else "teal"), line_w=1.0)
        text(s, x + 0.04, y + 0.10, w - 0.08, 0.26, t, size=10.4,
             color=_c("blue" if i < 4 else "teal"), bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 0.04, y + 0.38, w - 0.08, 0.24, sub, size=7.0, color=P["ink"],
             align=PP_ALIGN.CENTER)
        text(s, x + 0.04, y + 0.62, w - 0.08, 0.34, sub2, size=6.8, color=P["sub"],
             align=PP_ALIGN.CENTER)
        x += w + 0.21
    label(s, M, y + 1.24, "读 plan_node.cpp 的三段", "orange")
    for i, t in enumerate([
            "构造：declare_parameter(\"sweep_width\", 0.30) 等 4 个参数；建 QoS（reliable + transient_local）后 create_subscription<OccupancyGrid>(\"/map\", map_qos, cb)。",
            "回调 onMap：把 OccupancyGrid 转成 sweeper::GridMap（100/−1 当占据），调 CoveragePlanner::plan，再用 steady_clock 计毫秒。",
            "发布：发 /sweeper/coverage_path（nav_msgs/Path）与 /sweeper/coverage_info（String）——与 Python 版完全同接口。"]):
        text(s, M, y + 1.52 + i * 0.32, CW, 0.30, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 2.56, CW, 0.58,
          "口径：rclcpp::spin(node) 不是死循环忙等——它把节点的回调交给 executor（默认单线程），在 epoll 上等 DDS 唤醒；所以节点空闲时 wchan 常是 epoll 类（10 讲 p5 见过 do_epoll_wait）。",
          size=10.0)
    out_block(s, M, y + 3.28, 7.45, 0.74, [
        "代码位置：sweeper_cpp_ws/src/sweeper_planner_cpp/src/plan_node.cpp",
        "节点名 sweeper_coverage_node_cpp；与 Python 版 /map → /sweeper/coverage_path 完全一致。"],
        size=8.0, label="本讲引用的真实源码")
    analogy(s, y + 4.48, "rclcpp::init 是开机，Node 是装好门牌，create_subscription 是登记收件地址，spin 是坐在前台等快递。")
    foot(s, prs, "init → Node → 订阅/发布 → spin（executor 在 epoll 上等 DDS）→ shutdown")


# ============================================================ 14 §3 QoS
def p14(prs):
    s, y = pg(prs, "§3 QoS", "QoS 不对，话题名一字不差也收不到",
              "三个词：reliable、depth、transient_local；/map 只发一次，必须靠 transient_local 让后启动的订阅者也能拿到")
    rows = [["QoS 字段", "取值", "含义", "本项目里的选择"],
            ["可靠性", "RELIABLE / BEST_EFFORT", "丢包重传 / 尽力而为", "map_qos.reliable()"],
            ["历史", "KEEP_LAST(n) / KEEP_ALL", "只留最近 n 条 / 全留", "depth = 1（地图只关心最新）"],
            ["持久性", "VOLATILE / TRANSIENT_LOCAL", "后来的订阅者看不到旧消息 / 能拿到最后一条", "transient_local() —— 关键"],
            ["期限 / 寿命", "Deadline / Lifespan", "多久没更新算超时 / 消息多久过期", "默认，未改"]]
    table(s, M, y + 0.02, CW, [1.55, 3.30, 3.70, 3.53], rows, size=7.8, row_h=0.44)
    label(s, M, y + 2.44, "为什么 /map 必须 transient_local", "orange")
    for i, t in enumerate([
            "地图通常在节点启动后只发一次（latched 语义）；订阅者如果晚起 2 秒，VOLATILE 下就永远收不到——这就是“节点在跑、话题列表里有、echo 却没数据”。",
            "transient_local 让 publisher 为每个订阅者保留最后一条（受 depth 限制），后加入的订阅者也能立即拿到。",
            "兼容规则（大致）：publisher RELIABLE 可匹配 subscriber BEST_EFFORT，反向不成立；持久性同理——publisher VOLATILE 不能满足 subscriber TRANSIENT_LOCAL。"]):
        text(s, M, y + 2.72 + i * 0.32, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.82, CW, 0.58,
          "口径：排 QoS 问题用 ros2 topic info -v（看每个 publisher/subscriber 的 QoS 与兼容性）；本机 /opt/ros 不在，命令只讲不贴输出。",
          size=10.0)
    analogy(s, y + 4.60, "transient_local 像门口的公告板：晚来的人也能看到最后一张；volatile 像口头喊话：没听到就没了。")
    foot(s, prs, "reliable + depth + transient_local；/map 只发一次必须 transient_local")


# ============================================================ 15 §3 环境变量
def p15(prs):
    s, y = pg(prs, "§3 环境", "ROS2 的五个环境变量：域号、仅本机、RMW、配置文件、日志目录",
              "两个终端之间“看不到对方”，九成先查 ROS_DOMAIN_ID 与 RMW_IMPLEMENTATION")
    rows = [["变量", "作用", "本项目 / 常用值"],
            ["ROS_DOMAIN_ID", "DDS 域号：不同域完全隔离（不同端口段）", "本项目构建时是 30；官方建议 0–101"],
            ["ROS_LOCALHOST_ONLY", "只用回环，不跨网段发现", "1 = 单机调试；0 = 允许局域网"],
            ["RMW_IMPLEMENTATION", "选中间件实现", "rmw_fastrtps_cpp（默认）；rmw_cyclonedds_cpp"],
            ["FASTRTPS_DEFAULT_PROFILES_FILE", "FastDDS 的 XML 配置（SHM 开关、缓冲）", "换传输 / 调大缓冲时指文件"],
            ["CYCLONEDDS_URI", "CycloneDDS 的 XML 配置", "用 Cyclone 时才需要"],
            ["ROS_LOG_DIR", "日志写到哪（默认 ~/.ros/log）", "容器里常改到可写目录"]]
    table(s, M, y + 0.02, CW, [2.85, 4.55, 4.68], rows, size=7.8, row_h=0.42)
    label(s, M, y + 3.14, "三条经验", "orange")
    for i, t in enumerate([
            "两个终端必须 export 同一组 ROS_DOMAIN_ID 与 RMW_IMPLEMENTATION——它们在两个独立 shell 里，互不继承。",
            "容器/云主机上多网卡（本机 lo、eth0、eth1 都有）时发现会乱串；先用 ROS_LOCALHOST_ONLY=1 把范围缩到单机再排。",
            "换中间件（RMW_IMPLEMENTATION）后要 source 一下 /opt/ros，让 rmw 的 .so 进 LD_LIBRARY_PATH。"]):
        text(s, M, y + 3.42 + i * 0.30, CW, 0.28, "·  " + t, size=9.4, color=P["sub"])
    quote(s, M, y + 4.32, CW, 0.52,
          "口径：ROS_DOMAIN_ID 的取值不是随便大——它决定 DDS 用的 UDP 端口段，官方建议 0–101，避免撞上系统的临时端口范围。",
          size=10.2)
    foot(s, prs, "域号 / 仅本机 / RMW / 配置 / 日志；两终端必须一致")


# ============================================================ 16 §3 资源实测
def p16(prs):
    s, y = pg(prs, "§3 资源", "DDS 吃的是 Linux 的四样东西：/dev/shm、fd、锁页内存、UDP 缓冲",
              "本机真跑：这四样现在各是多少——容器里最先撞的是 /dev/shm 与 ulimit -n")
    out_block(s, M, y + 0.02, 7.45, 1.70, [
        "$ df -h /dev/shm | tail -1",
        "shm   225M   0   225M   0% /dev/shm",
        "$ ulimit -n ; ulimit -l ; ulimit -s",
        "20480        8192        8192",
        "$ sysctl net.core.rmem_max net.core.wmem_max",
        "net.core.rmem_max = 212992   net.core.wmem_max = 212992",
        "$ ip -br addr | head -2",
        "lo  UNKNOWN  127.0.0.1/8   eth0  UP  9.138.46.227/32 …"],
        size=7.8, label="本机真跑：四样资源的当前值")
    rows = [["资源", "ROS2 / DDS 里对应什么", "撞到时改什么"],
            ["/dev/shm", "SHM 传输的大消息段（225M）", "--shm-size=512m/1g"],
            ["ulimit -n", "participant 的 socket 与 fd（20480）", "ulimit -n 65535"],
            ["ulimit -l", "DDS 锁页受 memlock 限制（8192）", "ulimit -l unlimited"],
            ["rmem/wmem", "UDP 收发缓冲（212992）", "sysctl -w net.core.rmem_max=…"],
            ["MULTICAST", "发现靠多播（lo/eth0 均有）", "无多播则用单播发现"]]
    table(s, 8.30, y + 0.02, 4.40, [1.10, 1.65, 1.65], rows, size=7.2, row_h=0.42)
    label(s, M, y + 1.98, "三句解释", "orange")
    for i, t in enumerate([
            "FastDDS 默认同时用 SHM 与 UDP：同机大消息走 /dev/shm，容器默认 64M 常见爆（本机 225M）；爆了报的是 SHM 段创建失败，不是你的代码错。",
            "ulimit -n 是进程能开的 fd 数：DDS 的每个 participant、每个 topic、每个 SHM 段都是 fd；20480 对单节点够，多节点/桥接要往上调。",
            "ip link 里 lo 与 eth0 都有 MULTICAST 标志（本机实测 grep 到）——发现能走；在没有多播的云网络上要用单播发现配置。"]):
        text(s, M, y + 2.26 + i * 0.34, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.40, CW, 0.58,
          "口径：ulimit 改的是当前 shell 及其子进程的软限制；写进 /etc/security/limits.conf 或容器启动参数才对所有进程生效。",
          size=10.2)
    analogy(s, y + 4.18, "DDS 像搬家公司：/dev/shm 是仓库，fd 是货车牌照，memlock 是不让货被挪走，UDP 缓冲是门口装卸区——缺一样都搬不动。")
    foot(s, prs, "/dev/shm 225M、ulimit -n 20480、memlock 8192、rmem 212992")


# ============================================================ 17 §3 话题不通
def p17(prs):
    s, y = pg(prs, "§3 排查", "话题不通时的六步：从“节点在不在”查到“网络让不让”",
              "每条命令都对应一个可能的原因；顺序从最便宜、最内核的开始")
    rows = [["步", "命令（口径）", "看到什么 → 说明什么"],
            ["1", "ros2 node list", "空：节点没起 / 域号不一致 / 发现被隔离"],
            ["2", "ros2 topic list", "有话题但没节点：名字对不上 / 另一个域"],
            ["3", "ros2 topic info /map -v", "看 Publisher count、每个端点的 QoS 与兼容性"],
            ["4", "ros2 topic hz /map 与 echo --once", "hz 为 0：publisher 没发；echo 有 hz 没：QoS 不匹配"],
            ["5", "ss -unlp 与 ps -ef | grep 节点", "本机进程在不在、UDP 端口绑没绑"],
            ["6", "echo $ROS_DOMAIN_ID $RMW_IMPLEMENTATION；ip link", "两个终端变量是否一致、网卡有无 MULTICAST"]]
    table(s, M, y + 0.02, CW, [0.45, 3.90, 7.73], rows, size=7.8, row_h=0.46)
    label(s, M, y + 3.22, "本机能测到与测不到", "orange")
    for i, t in enumerate([
            "能测：ps、/proc/PID/wchan、ss、ip link、ulimit、df /dev/shm（p16 已实测）；节点能否启动、话题是否出现取决于 /opt/ros 在不在（本机当前不在）。",
            "口径：ss -unlp 能列出所有 UDP 监听 socket；DDS 的 participant 会绑多个 UDP 端口，是第 5 步的“进程在且有端口”的证据。"]):
        text(s, M, y + 3.50 + i * 0.32, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 4.24, CW, 0.58,
          "口径：topic info -v 里的 “incompatible QoS” 是最常见的隐形原因；/map 只发一次就必须 transient_local（p14）——否则 echo 永远没数据。",
          size=10.0)
    foot(s, prs, "六步：node list → topic list → info -v → hz/echo → ss → 环境变量与多播")


# ============================================================ 18 §4 ros2 工具
def p18(prs):
    s, y = pg(prs, "§4 工具", "ros2 自带的排障工具：doctor、bag、param、日志——各管一段",
              "本机 /opt/ros 不在，这些命令跑不了：只给口径与“什么时候用”，不贴输出")
    rows = [["命令（口径）", "看什么 / 干什么", "什么时候用", "对应 Linux 机制"],
            ["ros2 doctor --report", "环境体检：RMW、域号、网络、PATH", "刚配好环境、节点互相看不见", "环境变量 + 网络"],
            ["ros2 topic hz / echo", "话题频率与内容", "publisher 到底发没发", "socket 收发"],
            ["ros2 topic info -v", "端点 QoS、兼容性", "echo 没数据但节点在", "DDS 匹配（p14）"],
            ["ros2 param get / set", "节点参数", "sweep_width 等调参", "rcl 参数服务"],
            ["ros2 bag record/play", "录话题成文件、回放", "复现问题、写测试用例", "文件 IO（07 讲）"],
            ["ros2 node / launch", "看节点、按 launch 起一组", "多节点编排", "进程与信号（05 讲）"]]
    table(s, M, y + 0.02, CW, [2.35, 3.65, 2.70, 3.38], rows, size=7.6, row_h=0.44)
    label(s, M, y + 3.18, "日志在哪看", "orange")
    for i, t in enumerate([
            "RCLCPP_INFO(get_logger(), \"…\") 打到终端；写文件在 ~/.ros/log/<run_id>/，或用 ROS_LOG_DIR 改到可写目录。",
            "本机 10 讲实测过的 /proc 工具同样能看节点：ps 的 STAT、/proc/PID/wchan、/proc/PID/fd、/proc/PID/maps——节点就是普通进程。"]):
        text(s, M, y + 3.46 + i * 0.30, CW, 0.28, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 4.14, CW, 0.52,
          "口径：ros2 bag 录的是 DDS 上看到的 topic；录不到说明 publisher 侧或 QoS 已出问题，先按 p17 的六步查，再谈录包。",
          size=10.0)
    foot(s, prs, "doctor 体检、topic 验证、bag 录放、日志落盘；节点就是 Linux 进程")


# ============================================================ 19 §4 进程视角
def p19(prs):
    s, y = pg(prs, "§4 进程", "用 10 讲的 /proc 工具看一个服务进程——不依赖 ros2 CLI",
              "本机真跑：python3 -m http.server 18098 当“节点”看（ROS2 节点也是同样的文件）")
    out_block(s, M, y + 0.02, 7.45, 1.66, [
        "$ python3 -m http.server 18098 &    # 本机真跑，仅作演示进程",
        "$ cat /proc/$p/wchan     → do_sys_poll     # 在等网络事件",
        "$ awk '{print $3}' /proc/$p/stat   → S      # 可中断睡眠",
        "$ ls /proc/$p/fd | wc -l   → 6             # 6 个 fd（含监听 socket）",
        "$ wc -l < /proc/$p/maps     → 56           # 映射了 56 段",
        "$ head -2 /proc/$p/maps | cut -c1-60",
        "003ff000-00400000 rw-p …  00400000-00424000 r--p …"],
        size=7.8, label="本机真跑：/proc 看一个正在等事件的进程")
    rows = [["/proc 文件", "ROS2 节点里的对应", "怎么读"],
            ["wchan", "executor 等回调：epoll/poll 类", "cat /proc/PID/wchan"],
            ["stat", "状态 S/R；utime/stime 看 CPU", "awk '{print $3,$14,$15}'"],
            ["fd/", "socket + SHM + 日志文件", "ls -l /proc/PID/fd | wc -l"],
            ["maps", "librclcpp.so / librmw.so 等", "grep rclcpp /proc/PID/maps"],
            ["task/", "DDS 线程 + executor 线程", "ls /proc/PID/task/*/wchan"],
            ["status", "VmRSS 内存、切换计数", "grep -E 'VmRSS|ctxt'"]]
    table(s, 8.30, y + 0.02, 4.40, [0.85, 1.95, 1.60], rows, size=7.2, row_h=0.40)
    label(s, M, y + 2.00, "两个直接可用的判断", "orange")
    for i, t in enumerate([
            "节点“活着但没反应”：先看 /proc/PID/wchan——在 do_epoll_wait/do_sys_poll 是空闲等事件（正常），在 futex_wait_queue 且多线程则可能是死锁（10 讲 p7）。",
            "节点占内存大：/proc/PID/status 的 VmRSS 隔几秒读两次，单调涨就是泄漏（10 讲 p16）。"]):
        text(s, M, y + 2.28 + i * 0.32, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.00, CW, 0.58,
          "口径：本机演示进程是 python http.server（wchan=do_sys_poll，fd=6，maps=56 行）；ROS2 节点的 wchan 具体叫什么随内核与 DDS 线程模型变，但方法不变。",
          size=10.0)
    analogy(s, y + 3.78, "ros2 CLI 是看仪表盘，/proc 是直接掀开机盖看发动机——仪表盘没装时，机盖照样能开。")
    foot(s, prs, "/proc：wchan 看等什么、maps 看加载了哪些 .so、fd/task 看资源与线程")


# ============================================================ 20 §4 性能实时
def p20(prs):
    s, y = pg(prs, "§4 性能", "绑核、优先级、nice：ROS2 实时性調参在 Linux 上就是这三条命令",
              "本机真跑：2 核、亲和性 0,1、PID 1 是 SCHED_OTHER 优先级 0、nice 0")
    out_block(s, M, y + 0.02, 7.45, 1.50, [
        "$ nproc                         → 2",
        "$ taskset -pc $$                 → pid … current affinity list: 0,1",
        "$ chrt -p 1                      → current scheduling policy: SCHED_OTHER",
        "                                  → current scheduling priority: 0",
        "$ nice                           → 0",
        "$ cat /proc/self/status | grep Cpus_allowed_list → 0-1"],
        size=8.0, label="本机真跑：四个与调度/亲和性相关的命令")
    rows = [["手段", "命令", "效果 / 注意"],
            ["绑核", "taskset -c 0 ros2 run …", "节点只跑核 0；留给别的进程空间"],
            ["实时优先级", "chrt -f 50 …", "需 CAP_SYS_NICE；容器通常没有"],
            ["nice", "nice -n -5 …", "负值要权限；只影响普通调度"],
            ["CPU 隔离", "isolcpus 内核参数", "要改内核启动参数，容器管不到"],
            ["看调度", "ps -o pid,cls,rtprio,ni", "确认到底生效没有"]]
    table(s, 8.30, y + 0.02, 4.40, [0.90, 1.60, 1.90], rows, size=7.2, row_h=0.40)
    label(s, M, y + 1.80, "三条口径", "orange")
    for i, t in enumerate([
            "多核上“同一个节点忽快忽慢”：先看是不是被迁移到别的核（taskset 绑核）；再看 CPU 占用（10 讲 utime/stime）。",
            "实时调度（SCHED_FIFO/RR）不是万能：优先级给太高会饿死系统；先证明是调度延迟问题（wchan + 时间戳），再上 chrt。",
            "容器里 chrt 与 ulimit -l unlimited 常被 capabilities 挡住——先在宿主机试，再决定容器参数。"]):
        text(s, M, y + 2.08 + i * 0.32, CW, 0.30, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 3.10, CW, 0.56,
          "口径：本机 chrt -p 1 显示 SCHED_OTHER、优先级 0、nice 0——即容器里 PID 1 就是普通分时调度；perf 本机没有（10 讲已声明），不要用它编数字。",
          size=9.8)
    analogy(s, y + 3.86, "绑核像给司机划专用车道，chrt 像给救护车开警报——但路就这么宽，开多了大家都过不去。")
    foot(s, prs, "taskset 绑核、chrt 实时、nice 调权；先证明再调，容器常被 capability 挡")


# ============================================================ 21 §4 六个坑
def p21(prs):
    s, y = pg(prs, "§4 坑", "六个“我机器上好好的”——每个都能在本讲或前几讲找到根",
              "按出现频率排，前三个是环境，后三个是代码与资源")
    rows = [["#", "坑", "症状", "根 / 解法"],
            ["1", "新终端忘 source", "ros2 run 找不到包；ldd 全 not found", "先 source /opt/ros/humble，再 source ws/install/setup.bash（p5）"],
            ["2", "先 source 了 ws 后 source 了 ros", "ws 的包被覆盖 / 找不到", "顺序固定：ROS 本体在前、工作空间在后"],
            ["3", "两终端 ROS_DOMAIN_ID 不同", "node list 互相看不到", "同一域号 + 同一 RMW（p15）"],
            ["4", "漏了 transient_local", "topic 在、echo 没数据", "/map 的 QoS 要 reliable+transient_local（p14）"],
            ["5", "/dev/shm 太小", "FastDDS SHM 相关报错", "df -h /dev/shm；容器加大 --shm-size（p16）"],
            ["6", "CMake 忘 install(TARGETS)", "编过了但 ros2 run 找不到可执行", "可执行装到 lib/${PROJECT_NAME}（p7）"]]
    table(s, M, y + 0.02, CW, [0.42, 2.35, 3.60, 5.71], rows, size=7.7, row_h=0.46)
    label(s, M, y + 3.28, "一句话记忆", "orange")
    for i, t in enumerate([
            "前三个是“环境没设对”：变量在 shell 里，不写进命令就丢；后三个是“约定没遵守”：QoS、SHM、install 路径都是 ROS2 的硬约定。",
            "所有症状都能用 01–10 讲的工具解释：ld.so 搜库（09）、/proc 查等待（10）、/dev/shm 与 ulimit（08/10）。"]):
        text(s, M, y + 3.56 + i * 0.30, CW, 0.28, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, y + 4.24, CW, 0.52,
          "口径：排查顺序永远是“只看不改”：echo $VAR / readelf -d / ldd / df -h / ss -unlp 都是只读，确认后再改。",
          size=10.2)
    foot(s, prs, "source 顺序、域号、QoS、/dev/shm、install(TARGETS)——六个坑")


# ============================================================ 22 收尾
def p22(prs):
    s = page(prs)
    text(s, M, 0.52, CW, 0.20, "收尾", size=11.0, color=P["orange"], bold=True)
    text(s, M, 0.74, CW, 0.52, "学完这讲，ROS2 与 C++ 的日常问题你能自己拆", size=24.5, color=P["green"], bold=True)
    hairline(s, 1.56)
    label(s, M, 1.86, "本讲掌握", "green")
    for i, t in enumerate([
            "说出 source 改了什么（PATH / LD_LIBRARY_PATH / AMENT_PREFIX_PATH / PYTHONPATH），能解释 ldd 的 not found。",
            "写得出最小 CMakeLists：find_package → add_executable → ament_target_dependencies → install(TARGETS) → ament_package()。",
            "会用 nm -C / c++filt 读 _Z 符号；会用 readelf -d 数 NEEDED；知道 .a 与 .so 在项目里的分工。",
            "记得 /map 要 transient_local；知道 /dev/shm 225M、ulimit -n 20480、ROS_DOMAIN_ID 的作用。"]):
        text(s, M, 2.18 + i * 0.38, CW, 0.32, "·  " + t, size=9.8, color=P["ink"])
    label(s, M, 3.94, "边界与下一步", "blue")
    for i, t in enumerate([
            "本机 root 层重置后 /opt/ros 不在、packages.ros.org 超时：ros2 CLI 相关页只讲口径（p13–p18 已标注）。",
            "恢复环境：先跑 ros2-env/setup_ros2_humble.sh，再 source /opt/ros/humble/setup.bash 与 sweeper_cpp_ws/install/setup.bash；然后 ros2 run sweeper_planner_cpp plan_node 验证 p5 的 ldd 由 not found 变正常。"]):
        text(s, M, 4.22 + i * 0.36, CW, 0.32, "·  " + t, size=9.2, color=P["sub"])
    quote(s, M, 5.10, CW, 0.72,
          "一句话收口：ROS2 是 Linux 上的普通 C++ 程序——会读 ELF、会看 /proc、会设环境变量，就能修它八成的问题。",
          size=11.6)
    text(s, M, 6.30, CW, 0.24, "LearningLinux · 加餐 · Linux 下的 ROS2 与 C++ 开发常用知识", size=10.0, color=P["faint"])
    text(s, W - M - 1.2, 6.30, 1.2, 0.24, f"22 / {TOTAL}", size=10.0,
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
           p13, p14, p15, p16, p17, p18, p19, p20, p21, p22]
    for fn in fns:
        fn(prs)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    prs.save(OUT)
    _strip_style(OUT)
    print("saved", OUT, len(fns), "pages")


if __name__ == "__main__":
    main()