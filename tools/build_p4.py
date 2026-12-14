# -*- coding: utf-8 -*-
"""生成 P4-实战-可复用激光库与ROS2包.pptx（14 页）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *          # noqa: F401,F403
from pptx.enum.text import PP_ALIGN

prs = new_deck()
TOTAL = 14
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "P4-实战-可复用激光库与ROS2包.pptx")
LEC = "实战 P4 · 模块 D 之后 · 14 页"


def box(s, x, y, w, h, txt, sub=None, fill=None, line=None, size=11.0):
    rect(s, x, y, w, h, fill=fill or P["wash"], line=line or P["line2"])
    text(s, x + 0.10, y + 0.07, w - 0.20, 0.24, txt, size=size,
         color=P["ink"], bold=True)
    if sub:
        text(s, x + 0.10, y + 0.32, w - 0.20, h - 0.38, sub, size=9.4, color=P["sub"])


def arrow(s, x, y):
    text(s, x - 0.04, y - 0.02, 0.36, 0.30, "→", size=17, color=P["faint"],
         bold=True, align=PP_ALIGN.CENTER)


def ob(s, x, y, w, lines, size=9.4, label="实测输出", accent=None):
    h = 0.40 + len(lines) * size * 1.45 / 72.0
    out_block(s, x, y, w, h, lines, size=size, label=label, accent=accent)
    return y + h


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 6.6, 1.0, "P4 可复用激光库与 ROS2 包", size=36, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 6.6, 0.68,
     "同一份统计逻辑，先给普通 CMake 工程用，再包成节点在 ROS2 里跑。",
     size=14.5, color=P["sub"])
items = [
    ("库要能被 find_package", "install 三件套：装库、装头文件、装导出表"),
    ("消息要能被生成", "LaserStats.msg → rosidl → C++ 头文件"),
    ("节点要能跑起来", "colcon build / test / run，ros2 topic echo 看到自定义消息"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 5.2, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.6, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.55
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("1", " 个库", "laserlib 装进 prefix，两个工程共用"),
        ("4", " 条测试", "colcon test：4 tests, 0 failures"),
        ("360", " 束", "节点收到的 /scan，算完发 /scan_stats")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.8, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i == 0 else P["green"]}),
          (unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.70, 4.6, 0.24, lab, size=10.8, color=P["sub"])
closing(s, "P1 的三个数，这一讲会变成一条消息发出去。", prs, total=TOTAL)

# ------------------------------------------------------------------ 02 路线
s = page(prs)
y0 = title(s, "00 · 路线", "六步：先让库能用，再让节点能跑",
           "前四步不碰 ROS，后两步才进 ament —— 这样出错时能分清是哪一层的问题。")
rows = [
    ("需求", "把 P1 的统计逻辑从 main 里抽出来，两种消费者共用"),
    ("拆解", "laserlib / consumer / ws（消息 + 节点 + 测试）"),
    ("步骤 1–2", "库的边界；install(EXPORT) 三件套"),
    ("步骤 3", "consumer：find_package(laserlib 1.0 REQUIRED)"),
    ("步骤 4–5", "LaserStats.msg、节点订阅发布"),
    ("步骤 6", "ament_cmake 接线：rosidl + ament_target_dependencies"),
]
y = y0 + 0.22
for i, (t, d) in enumerate(rows, 1):
    text(s, M, y, 0.5, 0.28, f"{i:02d}", size=10.5, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 2.2, 0.30, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 2.75, y - 0.01, 9.2, 0.26, d, size=11.6, color=P["sub"])
    if i < len(rows):
        hairline(s, y + 0.50, M, CW, color=P["line2"])
    y += 0.64
quote(s, M, 5.86, CW, 0.62,
      [("和 P1–P3 最大的不同：这次「能编译」还不够，要能被别人 find_package、被 ros2 run 起来。",
        {"size": 12.0})])
closing(s, "先让库能被发现，再让节点能被启动。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 需求
s = page(prs)
y0 = title(s, "01 · 需求", "同一份算法，两个壳：命令行工具 + ROS2 节点",
           "库只做计算；谁来调用、数据从哪来，是壳的事。")
bw, bh = 2.5, 0.82
box(s, M, y0 + 0.10, bw, bh, "laserlib", "compute_stats / histogram / load_frame")
box(s, M, y0 + 1.22, bw, bh, "consumer", "普通 CMake：find_package 后直接用")
box(s, M, y0 + 2.34, bw, bh, "laser_stats_ros", "ament_cmake：订阅 /scan，发布 /scan_stats")
text(s, M + bw + 0.20, y0 + 0.30, 3.3, 0.60,
     "← 两种壳都只调用 laserlib，自己不写一行统计逻辑", size=10.4, color=P["faint"])

text(s, 7.05, y0 + 0.04, 5.3, 0.24, "两条路，各验一件事", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.36, 5.3, [
    [("**consumer**：验证「库真的被装出去了」—— 换个目录、换个工程，"
      "一行 find_package 就能用。", {})],
    [("**laser_stats_ros**：验证「库能进 ROS2 构建体系」——"
      "colcon 能找到它、节点能链接它、消息能生成。", {})],
], size=11.0, gap=8)

body(s, M, y0 + 3.42, 5.6, [
    [("验收：consumer 输出的数，必须与 P1 的 scan_stats 对同一帧一致。", {"bold": True})],
], size=11.2)

quote(s, M, 5.86, CW, 0.62,
      [("「可复用」的判据不是「写了库」，是「另一个工程不改你的源码就能用」。",
        {"size": 12.0})])
closing(s, "库的价值，体现在别人的 CMakeLists 里。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 拆解
s = page(prs)
y0 = title(s, "02 · 拆解", "三个目录，一条依赖链",
           "依赖方向是单向的：consumer 和 ws 都指向 laserlib，反过来不行。")
bw, bh = 2.35, 0.80
box(s, M, y0 + 0.20, bw + 0.35, bh, "laserlib/", "库：头文件 + 实现 + 导出配置")
arrow(s, M + bw + 0.55, y0 + 0.42)
box(s, M + bw + 0.95, y0 + 0.10, bw + 0.55, bh, "consumer/", "find_package → scan_report")
box(s, M + bw + 0.95, y0 + 1.22, bw + 0.55, bh, "ws/src/laser_stats_ros/", "消息 + 节点 + gtest")
arrow(s, M + bw + 0.55, y0 + 1.54)

text(s, M, y0 + 2.34, 6.2, 0.70,
     "prefix/ 是激光库的安装前缀：库文件、头文件、laserlibConfig.cmake 都在这里。"
     "两个消费者都从它里面找 laserlib。", size=10.4, color=P["faint"])

text(s, 7.05, y0 + 0.04, 5.3, 0.24, "文件清单", size=11.0, color=P["orange"], bold=True)
table(s, 7.05, y0 + 0.34, 5.3, [2.45, 2.85],
      [["路径", "内容"],
       ["laserlib/CMakeLists.txt", "install(EXPORT) 三件套"],
       ["laserlib/cmake/*.in", "laserlibConfig.cmake.in"],
       ["consumer/CMakeLists.txt", "find_package + 链接"],
       ["ws/.../msg/LaserStats.msg", "自定义消息"],
       ["ws/.../src/*_node.cpp", "订阅 /scan、发布 /scan_stats"],
       ["ws/.../test/test_stats.cpp", "4 条 gtest"]],
      size=9.4, row_h=0.40)

quote(s, M, 5.86, CW, 0.58,
      [("依赖是单向的：consumer 依赖 laserlib，laserlib 不知道 consumer 存在 —— 否则库就白拆了。",
        {"size": 11.8})])
closing(s, "依赖方向单向，库才可能被别人用。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 步骤1 库边界
s = page(prs)
y0 = title(s, "03 · 步骤 1", "库的边界：不放 main、不读 argv、不 printf",
           "P1 的统计逻辑原样搬过来，只把「输入来源」交给调用方。")
yb = code(s, M, y0 + 0.02, 6.20, """// include/laserlib/stats.hpp —— 库的全部公开接口
namespace laserlib {

struct ScanStats { int total, valid, dropped_zero, dropped_far;
                   float min_range, min_angle_deg, mean_range; };

bool is_valid(float r, float range_min, float range_max);

ScanStats compute_stats(const std::vector<float>& ranges,
                        float angle_min_deg, float angle_increment_deg,
                        float range_min, float range_max);

std::vector<int> histogram(const std::vector<float>& ranges,
                           float range_min, float range_max,
                           int bins, float lo, float hi);

std::vector<float> load_frame(const std::string& path, int frame_seq);
}  // namespace laserlib""", size=9.2, line_pt=12.0, highlight={2})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "搬的时候改了什么", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**参数从「整段日志」变成「一帧的 vector」**：ROS2 的 LaserScan 里就是 ranges 数组，"
      "这样节点那边能直接传 msg.ranges。", {})],
    [("**main 留在 P1**：库不认识命令行，也不打印 —— 打印是壳的事。", {})],
    [("**异常照旧抛**：打不开文件抛 runtime_error，由调用方决定是退出还是重试。", {})],
], size=10.8, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("库的接口形状要迁就调用方，不是迁就自己：compute_stats 吃 vector<float>，"
        "ROS 消息和 CSV 都刚好能给。", {"size": 11.8})])
closing(s, "好接口的标准：两种完全不同的调用方都能直接喂。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 步骤2 导出
s = page(prs)
y0 = title(s, "04 · 步骤 2", "install(EXPORT) 三件套：少一样 find_package 就残",
           "装库、装头文件、装导出表；再配一个 Config.cmake 把 target 导出来。")
yb = code(s, M, y0 + 0.02, 6.30, """install(TARGETS laserlib EXPORT laserlibTargets
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
  INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})

install(EXPORT laserlibTargets
  FILE laserlibTargets.cmake
  NAMESPACE laserlib::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laserlib)

configure_package_config_file(cmake/laserlibConfig.cmake.in
  ${CMAKE_CURRENT_BINARY_DIR}/laserlibConfig.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laserlib)""", size=9.0, line_pt=11.8, highlight={6})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "三件套各管什么", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**install(TARGETS EXPORT)**：把 .a 装上，并登记进导出集。", {})],
    [("**install(DIRECTORY)**：头文件也装上 —— 只装库不装头文件，别人还是用不了。", {})],
    [("**install(EXPORT NAMESPACE)**：生成 laserlibTargets.cmake，"
      "把 target 名字变成 laserlib::laserlib。", {})],
], size=10.8, gap=8)

body(s, M, yb + 0.24, 6.30, [
    [("laserlibConfig.cmake.in 只有两行：include(\"${CMAKE_CURRENT_LIST_DIR}/laserlibTargets.cmake\") "
      "+ check_required_components。", {})],
], size=10.8)

quote(s, M, 5.86, CW, 0.62,
      [("配置要写两套：一套 install 时生成 Targets.cmake，一套 Config.cmake 负责「找到它」。",
        {"size": 11.8})])
closing(s, "导出的产物是 target，不是变量。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 步骤3 consumer
s = page(prs)
y0 = title(s, "05 · 步骤 3", "另一个工程：三行 CMake，一行 include",
           "不拷源码、不加 include 路径 —— 全从 laserlibConfig.cmake 里来。")
yb = code(s, M, y0 + 0.02, 6.20, """cmake_minimum_required(VERSION 3.16)
project(scan_report LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)

find_package(laserlib 1.0 REQUIRED)

add_executable(scan_report src/report_main.cpp)
target_link_libraries(scan_report PRIVATE laserlib::laserlib)""",
           size=9.6, line_pt=12.4, highlight={5})

yb2 = code(s, M, yb + 0.22, 6.20, """#include <laserlib/stats.hpp>

const auto st = laserlib::compute_stats(
    ranges, -180.0f, 1.0f, 0.12f, 8.0f);
std::printf("最近障碍 %.3f m @ %.0f°   平均 %.3f m\\n",
            st.min_range, st.min_angle_deg, st.mean_range);""",
           size=9.6, line_pt=12.4, highlight={1})

ob(s, 7.05, y0 + 0.02, 5.3, [
    "帧 3: 束数 360  有效 345  掉线 4  超量程 11",
    "  最近障碍 0.984 m @ -63°   平均 3.225 m",
    "  直方图(8 格, 1 m/格): 4 37 150 76 32 29 17 0",
], size=9.4, label="consumer 实测输出（与 P1 第 3 帧一致）")

body(s, 7.05, y0 + 1.90, 5.3, [
    [("和 P1 的输出逐字相同：", {"bold": True})],
    [("同一帧、同一个函数，只是换了个壳 —— 这就是「复用」的可验证形态。", {"color": P["sub"]})],
], size=11.0, gap=6)

quote(s, M, 5.86, CW, 0.60,
      [("如果 consumer 的输出和 P1 对不上，先别怀疑算法 —— 先查是不是链接到了旧版本的库。",
        {"size": 11.8})])
closing(s, "find_package 成功只是开始，数值对得上才算数。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 步骤4 消息
s = page(prs)
y0 = title(s, "06 · 步骤 4", "消息定义：把 P1 的三个数写成 .msg",
           "字段名尽量和统计结构体一致 —— 节点里的赋值就是一对一。")
yb = code(s, M, y0 + 0.02, 6.00, """std_msgs/Header header

uint32 total
uint32 valid
uint32 dropped_zero
uint32 dropped_far

float32 min_range
float32 min_angle_deg
float32 mean_range""", size=10.0, line_pt=12.6)

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "CMake 里只多两段", size=11.0, color=P["orange"], bold=True)
yb2 = code(s, 7.05, y0 + 0.32, 5.3, """find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/LaserStats.msg"
  DEPENDENCIES std_msgs
)""", size=9.4, line_pt=12.0, highlight={3})

body(s, 7.05, yb2 + 0.24, 5.3, [
    [("package.xml 里要有 member_of_group rosidl_interface_packages，"
      "否则 colcon 不知道这是个消息包。", {})],
], size=10.8)

body(s, M, yb + 0.30, 6.00, [
    [("头文件自动生成到 laser_stats_ros/msg/laser_stats.hpp：包名/msg/文件名小写 ——"
      "写错一个下划线就找不到头文件。", {})],
    [("Header 字段不是装饰：它带时间戳和 frame_id，下游做 TF 对齐就靠它。", {"color": P["sub"]})],
], size=10.8, gap=8)

closing(s, "消息定义是接口契约：字段名、单位、类型都要一次说清。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 步骤5 节点
s = page(prs)
y0 = title(s, "07 · 步骤 5", "节点：订阅 /scan，算完发 /scan_stats",
           "统计逻辑一行没写，全在 laserlib 里 —— 节点只做类型转换。")
yb = code(s, M, y0 + 0.02, 6.30, """class LaserStatsNode : public rclcpp::Node {
 public:
  LaserStatsNode() : Node("laser_stats") {
    publisher_ = create_publisher<laser_stats_ros::msg::LaserStats>(
        "scan_stats", 10);
    subscription_ = create_subscription<sensor_msgs::msg::LaserScan>(
        "scan", rclcpp::SensorDataQoS(),
        [this](sensor_msgs::msg::LaserScan::ConstSharedPtr msg) {
          on_scan(*msg);
        });
  }
 private:
  void on_scan(const sensor_msgs::msg::LaserScan& msg) {
    const float kRad2Deg = 180.0f / static_cast<float>(M_PI);
    const auto st = laserlib::compute_stats(
        msg.ranges, msg.angle_min * kRad2Deg,
        msg.angle_increment * kRad2Deg,
        msg.range_min, msg.range_max);
    laser_stats_ros::msg::LaserStats out;
    out.header = msg.header;
    out.total = st.total;   out.valid = st.valid;
    ...
    publisher_->publish(out);
  }
};""", size=8.8, line_pt=11.4, highlight={14})

text(s, 7.30, y0 + 0.02, 5.05, 0.24, "两处要盯紧", size=11.0, color=P["orange"], bold=True)
body(s, 7.30, y0 + 0.34, 5.05, [
    [("**弧度/角度**：sensor_msgs 用弧度，P1 的统计用角度 —— 单位换算写在节点里，"
      "库保持「角度」口径，别两边都改。", {})],
    [("**SensorDataQoS**：传感器消息用 best effort；用默认 reliable 时，"
      "某些发布端会连不上（QoS 不兼容，不是 bug）。", {})],
], size=10.6, gap=8)

closing(s, "节点薄，库厚 —— 这样算法才可测、可复用。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 步骤6 CMake 接线
s = page(prs)
y0 = title(s, "08 · 步骤 6", "ament 接线：消息要链上，库也要链上",
           "两件事：rosidl 生成的 target、laserlib 导出的 target。")
yb = code(s, M, y0 + 0.02, 6.30, """find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(laserlib REQUIRED)          # 来自上一节装的库

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/LaserStats.msg" DEPENDENCIES std_msgs)

add_executable(laser_stats_node src/laser_stats_node.cpp)
ament_target_dependencies(laser_stats_node rclcpp sensor_msgs std_msgs)
rosidl_get_typesupport_target(cpp_typesupport_target
                              ${PROJECT_NAME} rosidl_typesupport_cpp)
target_link_libraries(laser_stats_node
                      laserlib::laserlib ${cpp_typesupport_target})

install(TARGETS laser_stats_node DESTINATION lib/${PROJECT_NAME})
ament_package()""", size=9.0, line_pt=11.6, highlight={12, 14})

text(s, 7.30, y0 + 0.02, 5.05, 0.24, "两个容易漏的", size=11.0, color=P["orange"], bold=True)
body(s, 7.30, y0 + 0.34, 5.05, [
    [("**rosidl_get_typesupport_target**：自定义消息的类型支持库要手动链接，"
      "否则编译能过，链接时报一堆 undefined reference。", {})],
    [("**ament_package() 必须在最后**：它生成包清单，写在中间会缺 install 规则。", {})],
], size=10.6, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("ament_cmake 就是 CMake 加一层约定：find_package 找依赖、ament_target_dependencies 传编译参数、"
        "ament_package 收尾。", {"size": 11.6})])
closing(s, "把 ament 当 CMake 看，就没有魔法了。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 实测 构建与测试
s = page(prs)
y0 = title(s, "09 · 实测", "colcon build 10 秒，4 条 gtest 全绿",
           "构建日志、测试结果都在 ws/build 与 ws/log 下，可复现。")
ob(s, M, y0 + 0.04, CW, [
    "$ colcon build --packages-select laser_stats_ros",
    "Starting >>> laser_stats_ros",
    "Finished <<< laser_stats_ros [10.0s]",
    "Summary: 1 package finished [10.0s]",
    "",
    "$ colcon test --packages-select laser_stats_ros && colcon test-result --verbose",
    "Summary: 4 tests, 0 errors, 0 failures, 0 skipped",
], size=10.2, label="构建与测试（tools/p4_lab/ws）")

body(s, M, y0 + 2.10, 6.0, [
    [("四条测试测的是什么：", {"bold": True})],
    [("① is_valid 的五种边界（含 inf/NaN）；② 手造 4 束扫描的统计；"
      "③ 直方图分箱与右闭；④ 直方图尺寸。", {"color": P["sub"]})],
], size=11.2, gap=6)
body(s, 6.85, y0 + 2.10, 5.5, [
    [("为什么测试要放在这个包里：", {"bold": True})],
    [("它验证的是 laserlib 的行为，但用包里的测试设施跑 —— 库只装不测，"
      "测的是「用起来的姿势」。", {"color": P["sub"]})],
], size=11.2, gap=6)

quote(s, M, 5.86, CW, 0.60,
      [("gtest 不需要启动 ROS：不 spin、不通信，纯函数测试几毫秒跑完 —— 这就是「库薄节点厚」的回报。",
        {"size": 11.8})])
closing(s, "能离线测的代码，才敢天天改。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 实测 跑节点
s = page(prs)
y0 = title(s, "10 · 实测", "节点跑起来：/scan 进，/scan_stats 出",
           "假雷达把 P1 的 CSV 按 10 Hz 播出去，节点逐帧统计并发布。")
ob(s, M, y0 + 0.04, 6.55, [
    "第 1 帧: 有效 344/360  最近 1.134 m @ -52°  平均 3.174 m",
    "第 6 帧: 有效 345/360  最近 0.889 m @ -69°  平均 3.232 m",
    "第 11 帧: 有效 345/360  最近 0.809 m @ -91°  平均 3.283 m",
    "第 16 帧: 有效 345/360  最近 0.984 m @ -63°  平均 3.225 m",
], size=9.4, label="节点日志 ros2 run laser_stats_ros laser_stats_node（省略 [INFO] 前缀）")

ob(s, M, y0 + 1.72, 6.55, [
    "header: {stamp: {sec: 1797259423, nanosec: 781467802}, frame_id: laser}",
    "total: 360        valid: 345",
    "dropped_zero: 1   dropped_far: 14",
    "min_range: 0.809  min_angle_deg: -93.0",
    "mean_range: 3.293",
], size=9.4, label="ros2 topic echo /scan_stats --once")

text(s, 7.15, y0 + 0.04, 5.2, 0.24, "每个数都对得上", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.36, 5.2, [
    [("节点第 1 帧的 344 / 1.134 / −52° / 3.174，与 P1 命令行第 0 帧逐位相同 ——"
      "因为调的是同一个 compute_stats。", {})],
    [("echo 那一帧（0.809 m @ −93°）是 CSV 的第 11 帧：假雷达循环播放，帧号在跳。", {})],
    [("自定义消息能 echo 出来，说明 rosidl 生成、类型支持、QoS 三处都通了。", {})],
], size=10.8, gap=8)

quote(s, M, 5.86, CW, 0.58,
      [("从 CSV 到话题，数值一路对得上 —— 这就是「同一份算法两个壳」的验收方式。",
        {"size": 11.8})])
closing(s, "链路通了：CSV → 消息 → 节点 → 自定义消息 → echo。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 三个坑
s = page(prs)
y0 = title(s, "11 · 三个坑", "都是这次真踩到的",
           "前两个是 CMake 的，第三个是这台机器的 Python 环境。")
pits = [
    ("只写 LANGUAGES CXX，rosidl 生成阶段就挂",
     "project(laser_stats_ros LANGUAGES CXX) 会让 CMAKE_C_COMPILE_OBJECT 缺失，"
     "rosidl 生成 IDL 的 C 代码时失败。写成 project(laser_stats_ros) 就好。"),
    ("find_package 找到变量、找不到 target",
     "少了 install(EXPORT ... NAMESPACE laserlib::)，consumer 里 laserlib::laserlib 这个 target 根本不存在，配置阶段就报错。"
     "导出表才是「target」的来源。"),
    ("pyenv 的 python3 抢在系统 python3 前面",
     "rosidl_adapter 要 3.12 的 empy，pyenv 的 3.11 没有 —— colcon 要加 "
     "--cmake-args -DPython3_EXECUTABLE=/usr/bin/python3。"),
]
y = y0 + 0.26
for i, (t, d) in enumerate(pits, 1):
    rect(s, M, y + 0.06, 0.035, 0.26, fill=P["orange"])
    text(s, M + 0.20, y, 0.6, 0.30, f"{i:02d}", size=11.0, color=P["orange"], bold=True)
    text(s, M + 0.80, y - 0.04, 9.6, 0.30, t, size=13.0, color=P["ink"], bold=True)
    text(s, M + 0.80, y + 0.34, 10.9, 0.60, d, size=11.2, color=P["sub"])
    if i < len(pits):
        hairline(s, y + 1.06, M + 0.80, 10.9, color=P["line2"])
    y += 1.34
closing(s, "构建系统的错，报错信息往往指向下游 —— 要能往回推一层。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 收尾
s = page(prs)
y0 = title(s, "12 · 收尾", "这一讲练到的是「把代码变成别人能用的东西」",
           "库、消息、节点、测试 —— 四样齐了，才算交付。")
body(s, M, y0 + 0.14, 5.9, [
    [("**导出三件套**：TARGETS + DIRECTORY + EXPORT，少一样 find_package 就残。", {})],
    [("**消息即契约**：.msg 写清字段与类型，rosidl 生成头文件，节点只做转换。", {})],
    [("**薄节点厚库**：统计全在 laserlib，节点 40 行；gtest 因此不需要启动 ROS。", {})],
], size=11.6, gap=12)
body(s, 6.85, y0 + 0.14, 5.5, [
    [("**四个实战到此闭环**：", {"bold": True})],
    [("P1 读数据 → P2 建模与误差 → P3 搜索与过程 → P4 交付与集成。"
      "下一步可以把 P3 的 grid_core 也照这个结构装出去，做一个 /plan 服务节点。", {})],
], size=11.4, gap=8)
quote(s, M, y0 + 2.66, CW, 0.70,
      [("自查三句：consumer 能 find_package 吗？colcon test 几条绿？"
        "ros2 topic echo 里的 min_range 与 P1 对得上吗？", {"size": 11.8})])
out_block(s, M, 5.34, CW, 0.78, [
    '$ cd tools/p4_lab/ws && colcon build --packages-select laser_stats_ros',
    '$ ros2 run laser_stats_ros laser_stats_node   # 另开终端：python3 fake_scan_pub.py',
], size=8.6, label='跑一遍（tools/p4_lab）', accent=P["green"])
closing(s, "P4 结束：你已经能把算法交付成一个 ROS2 包。", prs, total=TOTAL)


NOTES = ['同一份统计逻辑，先给普通 CMake 工程用，再包成节点在 ROS2 里跑。三个数字：1 个库、4 条测试、360 束。', '六步，前四步不碰 ROS，后两步才进 ament。这样出错时能分清是哪一层的问题。', '库只做计算，谁来调用、数据从哪来是壳的事。两条路各验一件事：consumer 验证库真的被装出去了，laser_stats_ros 验证库能进 ROS2 构建体系。', '三个目录，依赖方向单向：consumer 和 ws 都指向 laserlib。prefix 是安装前缀。', '库的边界：不放 main、不读 argv、不 printf。参数从整段日志变成一帧的 vector，这样节点能直接传 msg.ranges。', 'install(EXPORT) 三件套：装库、装头文件、装导出表。少一样 find_package 就残。导出的产物是 target，不是变量。', '另一个工程三行 CMake、一行 include。不拷源码、不加 include 路径。consumer 输出的数和 P1 对同一帧逐字相同。', '消息定义是接口契约：字段名、单位、类型一次说清。CMake 里只多两段：find_package rosidl 和 rosidl_generate_interfaces。', '节点订阅 /scan，算完发 /scan_stats。统计逻辑一行没写，全在 laserlib。两处要盯紧：弧度/角度换算写在节点里；SensorDataQoS 用 best effort。', 'ament 接线两件事：rosidl 生成的 target 和 laserlib 导出的 target。rosidl_get_typesupport_target 不链接会编译过、链接报 undefined reference；ament_package 必须在最后。', 'colcon build 10 秒，4 条 gtest 全绿。测试放在包里，验证的是库的行为。gtest 不需要启动 ROS，纯函数测试几毫秒跑完。', '节点跑起来，/scan 进，/scan_stats 出。节点第 1 帧和 P1 第 0 帧逐位相同；echo 那一帧是 CSV 第 11 帧，因为假雷达循环播放。', '三个坑：只写 LANGUAGES CXX 会让 rosidl 生成阶段挂；缺 install(EXPORT) 会让 target 不存在；pyenv 的 python3 抢在系统前面，colcon 要指定 Python3_EXECUTABLE。', '导出三件套、消息即契约、薄节点厚库。P1 读数据、P2 建模与误差、P3 搜索与过程、P4 交付与集成，四个实战到此闭环。']
for _slide, _note in zip(prs.slides, NOTES):
    _slide.notes_slide.notes_text_frame.text = _note

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
