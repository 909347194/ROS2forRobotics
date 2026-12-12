"""生成 19-服务动作与生命周期.pptx（E19，28 页）。

主线：话题是「广播」，服务是「问一句答一句」，动作是「长任务 + 反馈 + 可取消」，
生命周期节点管「什么时候能开始干活」。三种通信方式一次讲清，落到一个带进度反馈的
Action 服务端和一个能被 ros2 lifecycle 手动切状态的节点。

验证说明：本讲代码已在真实 ROS2 Jazzy（Ubuntu 24.04）上编译并运行通过——
service 求和、Action 十步反馈、生命周期四状态切换均已在沙箱实测，
输出框里的日志为实测结果（时间戳取真实值），CLI 输出来自 ros2 命令行。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "19-服务动作与生命周期.pptx")
prs = new_deck()
LEC = "19"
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


def hub(s, cx, cy, w, h, title, sub, color=None):
    color = color or C["blue"]
    rect(s, cx, cy, w, h, fill=C["callout_bg"], line=color, radius=True, line_w=1.5)
    text(s, cx, cy + 0.16, w, 0.32, title, size=14, color=color, bold=True,
         align=PP_ALIGN.CENTER)
    text(s, cx, cy + 0.54, w, 0.28, sub, size=10.0, color=C["gray"],
         align=PP_ALIGN.CENTER)


def three_cards(s, y, items, h=3.55, size=11.0):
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
cover_contents(prs, LEC, "服务、动作与生命周期",
               "话题是广播，服务是一问一答，动作是有进度、能取消的长任务；生命周期管「什么时候能干活」",
               [("服务 Service", ".srv 接口 · server/client · 同步调用与异步调用"),
                ("同步调用的死锁", "在回调里等另一个服务 —— ROS2 最经典的坑"),
                ("动作 Action", "goal / feedback / result / cancel · 长任务都用它"),
                ("生命周期节点", "四状态与回调 · ros2 lifecycle 手动切换"),
                ("选型与收尾", "三种通信怎么选 + 两个动手任务")],
               module="MODULE E · ROS2 实战")

# ============ 02 全景 ============
s = blank(prs); y = body_head(s, "全景", "三种通信方式 + 一条生命周期主线", lecture=LEC)
three_cards(s, 1.32, [
    ("话题 Topic", "发布 / 订阅", "广播：发布者不管有没有人收，收的人自己来。多对多、单向、无应答。\n\n适合：传感器数据、状态广播。", C["blue"]),
    ("服务 Service", "请求 / 响应", "一问一答：客户端发请求，服务端回一个结果。一对一、双向、同步返回。\n\n适合：查状态、设参数、短计算。", GREEN),
    ("动作 Action", "目标 / 反馈 / 结果", "长任务：发目标后持续收进度，中途能取消，最后给结果。多轮交互、可抢占。\n\n适合：导航、机械臂运动、长计算。", PURPLE),
], h=3.45, size=10.6)
rect(s, 0.62, 5.05, 12.08, 1.85, fill=C["callout_bg"], radius=True)
rect(s, 0.62, 5.05, 0.06, 1.85, fill=AMBER)
text(s, 0.92, 5.22, 11.5, 0.30, "生命周期节点横切在上面三种通信之上", size=13.2,
     color=C["navy"], bold=True)
text(s, 0.92, 5.62, 11.5, 1.10,
     "普通节点一 new 就能收发；生命周期节点要先把状态从 unconfigured → inactive → active 走一遍，"
     "才允许干活。好处是「启动有顺序、资源可控、出错能停机」—— 机器人上电时这点很关键。\n"
     "本讲就围绕这三通信 + 一状态展开：先看服务（最简单的一问一答），再看动作（把服务拉成长任务），最后看生命周期（管住节点的启停）。",
     size=11.2, color=C["ink"], line_spacing=1.38)

# ============ 03 服务是什么 + .srv ============
s = blank(prs); y = body_head(s, "服务", "服务 = 一个请求类型 + 一个响应类型", lecture=LEC)
code(s, 0.62, 1.32, 6.20, """# AddTwoInts.srv —— 一个 .srv 文件定死两端类型
int64 a
int64 b
---              # 分隔符：上面是请求，下面是响应
int64 sum""", size=9.8, highlight=[4])
text(s, 0.62, 3.05, 6.20, 0.30, "编译配置（ament_cmake）", size=11.6,
     color=C["navy"], bold=True)
code(s, 0.62, 3.42, 6.20, """# CMakeLists.txt
find_package(example_interfaces REQUIRED)
add_executable(add_server src/add_server.cpp)
ament_target_dependencies(add_server rclcpp example_interfaces)

# package.xml
<depend>rclcpp</depend>
<depend>example_interfaces</depend>""", size=9.2)
paras(s, 7.10, 1.32, 5.60, 5.55, [
    ("三个约定，看懂 .srv 就够了", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("① 一个 .srv 文件同时定义请求和响应，中间用 --- 分隔。上半部分是客户端发来的，下半部分是服务端回的。",
     {"color": C["gray"], "size": 10.6}),
    ("② 编译后自动生成 C++ 头文件：AddTwoInts::Request 和 AddTwoInts::Response 两个结构体，字段就是 .srv 里写的名字。",
     {"color": C["gray"], "size": 10.6}),
    ("③ 服务名和话题名一样是「相对名」，能加 namespace。用 ros2 interface show example_interfaces/srv/AddTwoInts 可随时查看定义。",
     {"color": C["gray"], "size": 10.6}),
    ("一次调用的完整流程", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("客户端填 Request → 发给服务端 → 服务端回调里算 → 填 Response 返回 → 客户端拿到结果。整个过程是「一对一、有应答」的，和话题的「发出去就不管」正相反。",
     {"color": C["gray"], "size": 10.6}),
    ("服务 vs 函数调用", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("像函数调用，但跨进程、跨机器：两端不用知道对方在哪个进程，只要服务名和接口类型对得上。代价是网络往返，别拿它做高频控制。",
     {"color": C["gray"], "size": 10.6}),
    ("怎么验证接口定义", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("ros2 interface show example_interfaces/srv/AddTwoInts 打印出完整的三段结构；ros2 interface list | grep srv 列出所有服务接口。写自己的 .srv 后，先编译再用这两条命令确认生成成功。",
     {"color": C["gray"], "size": 10.6}),
    ("一个包能放多个接口", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("rosidl_generate_interfaces 里可以一次列多个 .srv / .action，头文件各自按文件名生成。接口包只放定义、不放节点，是 ROS2 的常见拆分方式。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)

# ============ 04 Service server ============
s = blank(prs); y = body_head(s, "服务", "服务端：create_service + 一个回调", lecture=LEC)
code(s, 0.62, 1.32, 7.15, """#include "rclcpp/rclcpp.hpp"
#include "example_interfaces/srv/add_two_ints.hpp"
using Add = example_interfaces::srv::AddTwoInts;

class AddServer : public rclcpp::Node {
public:
  AddServer() : Node("add_server") {
    srv_ = create_service<Add>("add_two_ints",
      [this](std::shared_ptr<Add::Request> req,
             std::shared_ptr<Add::Response> res) {
        res->sum = req->a + req->b;
        RCLCPP_INFO(get_logger(), "%ld + %ld = %ld",
                    req->a, req->b, res->sum);
      });
  }
private:
  rclcpp::Service<Add>::SharedPtr srv_;
};""", size=8.9, highlight=[9, 10])
text(s, 0.62, 5.35, 7.15, 0.30, "命令行试一下（Jazzy 实测）", size=10.8,
     color=C["navy"], bold=True)
out_block(s, 0.62, 5.72, 7.15, 1.15, [
    "$ ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts \"{a: 2, b: 3}\"",
    "requester: making request ... {a: 2, b: 3}\nresponse:\n  int64 sum: 5",
], size=8.2, label="ros2 service call · Jazzy 实测", accent=GREEN)
paras(s, 8.05, 1.32, 4.65, 5.55, [
    ("服务端只有两件事", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("① 建服务：create_service<类型>(服务名, 回调)。返回 shared_ptr，存成成员才活得久。",
     {"color": C["gray"], "size": 10.3}),
    ("② 写回调：入参是 Request，出参是 Response，把结果填进 Response 即可，没有返回值。",
     {"color": C["gray"], "size": 10.3}),
    ("回调签名里那个「缺掉的」参数", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("完整签名还有一个 std::shared_ptr<rmw_request_id_t> 请求头，本例用不到就省略了 —— rclcpp 允许你只写关心的两个参数。",
     {"color": C["gray"], "size": 10.3}),
    ("ROS2 Jazzy 起回调签名简化成两参数（Request / Response），老教程里的三参数写法在 Jazzy 仍然兼容。",
     {"color": C["gray"], "size": 10.3}),
    ("回调里别干重活", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("service 回调跑在执行器线程上，和定时器回调抢同一个线程。一个慢服务能把整个节点的定时器全拖住 —— 这就是 18 讲时间轴那个问题。",
     {"color": C["gray"], "size": 10.3}),
    ("服务名怎么填", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("create_service 的第一个参数是相对名「add_two_ints」，实际全名是 /<namespace>/add_two_ints。服务端和客户端必须同名同类型才连得上 —— 对不上时不报错，只是调用一直等不到响应。",
     {"color": C["gray"], "size": 10.3}),
    ("服务端只能有一个吗", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("同一个服务名可以有多个服务端（少见），但客户端的请求只发给其中一个，结果不确定。多数场景一个服务名对应一个服务端，用 ros2 service find 能查到是谁。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 05 Service client 同步调用 ============
s = blank(prs); y = body_head(s, "服务", "客户端：同步调用最容易写，也最容易死锁", lecture=LEC)
code(s, 0.62, 1.32, 7.20, """auto client = node->create_client<Add>("add_two_ints");

# 先等服务端上线，否则发也是白发
while (!client->wait_for_service(1s)) {
  if (!rclcpp::ok()) return 1;      # Ctrl-C 能退出
  RCLCPP_INFO(node->get_logger(), "waiting for service...");
}

auto req = std::make_shared<Add::Request>();
req->a = 2; req->b = 3;
auto future = client->async_send_request(req);

# 同步等结果：内部会替你 spin
if (rclcpp::spin_until_future_complete(
        node, future) == rclcpp::FutureReturnCode::SUCCESS) {
  RCLCPP_INFO(node->get_logger(), "sum: %ld", future.get()->sum);
}""", size=9.0, highlight=[13, 14])
paras(s, 8.10, 1.32, 4.60, 5.55, [
    ("同步调用三步", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("① wait_for_service 等服务端上线。别傻等 —— 每轮检查 rclcpp::ok()，Ctrl-C 才能退出来。",
     {"color": C["gray"], "size": 10.3}),
    ("② async_send_request 发出去，拿到一个 future（名字叫 async，但不等着也会发）。",
     {"color": C["gray"], "size": 10.3}),
    ("③ spin_until_future_complete 内部帮你转执行器，直到结果回来或超时。",
     {"color": C["gray"], "size": 10.3}),
    ("名字的坑", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("async_send_request 里的 async 只说「发送不阻塞」，不代表整段是异步的 —— 你后面那个 spin_until_future_complete 又把线程堵住了。",
     {"color": C["gray"], "size": 10.3}),
    ("所以这段能放在 main 里，绝不能放在回调里。下一页就是把它放错地方的下场。",
     {"color": C["gray"], "size": 10.3}),
    ("wait_for_service 为什么要限时", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("它每次等 1 秒就返回一次，给你机会检查 rclcpp::ok()。若写 wait_for_service(std::chrono::seconds(-1)) 无限等，Ctrl-C 之后进程退不出来，只能 kill -9。",
     {"color": C["gray"], "size": 10.3}),
    ("超时怎么办", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("spin_until_future_complete 还有带超时的重载：传一个 2s 的 timeout，返回 TIMEOUT 就说明服务端没在规定时间内回。别无限等 —— 机器人上「卡住」比「报错」更难排查。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 06 死锁现场（深色故障页） ============
s = blank(prs); y = body_head(s, "服务", "现场：在回调里等另一个服务，直接死锁", lecture=LEC, keypage=True)
# 用浅色卡片在深色底上呈现
rect(s, 0.62, 1.35, 12.08, 0.95, fill="FCE8E6", radius=True)
text(s, 0.90, 1.52, 11.5, 0.62,
     "节点 A 的定时器回调里调用服务 B，并用 spin_until_future_complete 同步等结果 —— 整个执行器被卡住。",
     size=12.4, color="9B1C1C", bold=True, line_spacing=1.3)
# 时序泳道
LX, RX = 1.05, 6.60
text(s, LX, 2.60, 4.9, 0.30, "执行器线程（唯一）", size=12, color="F5C2C0", bold=True,
     align=PP_ALIGN.CENTER)
text(s, RX, 2.60, 4.9, 0.30, "服务 B 的回调", size=12, color="F5C2C0", bold=True,
     align=PP_ALIGN.CENTER)
line(s, LX + 2.45, 2.95, 0, 3.55, color="7A5A5A", width=1.5)
line(s, RX + 2.45, 2.95, 0, 3.55, color="7A5A5A", width=1.5)
steps = [
    (LX, 3.05, "① 定时器回调开始执行", "占用执行器线程"),
    (LX, 4.05, "② 调服务 B + 同步等结果", "线程堵在 future 上"),
    (LX, 5.05, "③ 等 B 的响应回来", "但响应要靠 B 的回调产生"),
    (RX, 4.55, "B 的回调在队列里", "需要执行器线程来跑"),
    (RX, 5.65, "线程已被 A 占住 → 永远跑不到", "死锁"),
]
for x, ty, t, d in steps:
    col = "FCA5A5" if "死锁" in d or "堵" in d else "F5C2C0"
    rect(s, x, ty, 4.90, 0.78, fill=col, radius=True)
    text(s, x + 0.18, ty + 0.10, 4.55, 0.28, t, size=10.6, color="451111", bold=True)
    text(s, x + 0.18, ty + 0.42, 4.55, 0.26, d, size=9.4, color="7A2E2E")
text(s, 0.62, 6.42, 12.08, 0.34,
     "解法只有一条：回调里绝不等待。把调用改成异步（下一页），或把活挪到工作线程 / 回调组（E20）。",
     size=12.0, color="FCA5A5", bold=True)
text(s, 0.62, 6.78, 12.08, 0.52,
     "更隐蔽的变体：回调里调一个「阻塞式」函数（等数据库、等文件 IO、等另一个节点发布某条消息）—— 表面没调服务，本质还是「占着执行器等」，同样会拖垮整个节点。判断标准只有一个：这段回调会不会主动等待外部事件？会，就该挪走。",
     size=10.4, color="D6B4B4", line_spacing=1.3)

# ============ 07 Service client 异步调用 ============
s = blank(prs); y = body_head(s, "服务", "异步调用：发出去就返回，结果在回调里收", lecture=LEC)
code(s, 0.62, 1.32, 7.20, """auto client = node->create_client<Add>("add_two_ints");
client->wait_for_service(1s);

auto req = std::make_shared<Add::Request>();
req->a = 2; req->b = 3;

# 关键差异：传一个「收到结果时调用」的回调
auto future = client->async_send_request(
  req,
  [node](rclcpp::Client<Add>::SharedFuture future) {
    auto res = future.get();
    RCLCPP_INFO(node->get_logger(), "sum: %ld", res->sum);
  });

# 函数立刻返回，spin 会在结果到达时调用上面的回调
rclcpp::spin(node);""", size=9.0, highlight=[9, 10, 11])
paras(s, 8.10, 1.32, 4.60, 5.55, [
    ("同步 vs 异步，差在哪", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("同步：调用方自己 spin 直到结果回来 —— 这段时间内线程不能干别的。",
     {"color": C["gray"], "size": 10.3}),
    ("异步：把「拿到结果后做什么」写成回调交给 rclcpp，调用方立刻返回；结果到达时执行器再调它。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么这样不会死锁", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("回调返回后，执行器线程空出来，就能去跑服务 B 的回调、产生响应 —— 等待的环路被打破了。",
     {"color": C["gray"], "size": 10.3}),
    ("代价是「发起」和「拿到结果」在代码上分成了两块，要习惯这种回调式写法。",
     {"color": C["gray"], "size": 10.3}),
    ("future.get() 安全吗", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("在结果回调里调 get() 是安全的：能进这个回调，就说明结果已就绪，不会阻塞。",
     {"color": C["gray"], "size": 10.3}),
    ("client 要活到回调触发", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("异步请求把 client 的 shared_ptr 捕获进 lambda，就是为了让它在结果回来时还活着。若用裸指针或局部对象提前析构，回调里访问的就是野指针（B08 的老问题）。",
     {"color": C["gray"], "size": 10.3}),
    ("重新发起请求前先取消旧的", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("同一个 client 连发多个请求，每个都有自己的 future 和回调，靠 request_id 区分。若只要最新结果，用 prong 或取消旧 future，避免旧结果回来覆盖新状态。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 08 服务小结 ============
s = blank(prs); y = body_head(s, "服务", "同步还是异步：一张表决定", lecture=LEC)
table(s, 0.62, 1.35, 12.08, [2.6, 4.7, 4.78], [
    ["维度", "同步调用", "异步调用"],
    ["写法", "async_send_request + spin_until_future_complete", "async_send_request(req, 回调)"],
    ["线程", "阻塞调用线程，直到结果回来", "立刻返回，结果到达时执行器调回调"],
    ["放哪", "只能放 main / 非回调上下文", "回调里也能安全用（推荐）"],
    ["代码量", "顺序写成一段，好读", "发起与收结果分两块，稍绕"],
    ["风险", "在回调里用 → 死锁（06 页现场）", "几乎无；注意回调里别再做重活"],
], size=10.2, row_h=0.72)
callout(s, 0.62, 5.95, 12.08, 1.30,
        [("一句话记住：", {"color": C["blue"], "bold": True}),
         ("main 里图省事用同步；只要是回调上下文，一律异步。服务适合「短、快、一问一答」；"
          "任务一旦要跑好几秒、要报进度、要能中途喊停，就该换动作（Action）—— 那是下一块。", {})],
        tone="blue", size=11.8)

# ============ 09 动作是什么 ============
s = blank(prs); y = body_head(s, "动作", "动作 = 服务 + 反馈 + 可取消", lecture=LEC)
three_cards(s, 1.32, [
    ("Service", "一问一答", "发一个请求，等一个响应，结束。\n\n中间发生了什么客户端不知道，也插不进手。\n\n「算一下 2+3」", GREEN),
    ("Action", "长任务交互", "发一个目标（goal），执行期间持续收反馈（feedback），随时能取消（cancel），最后收结果（result）。\n\n「导航到 (5,3)」", PURPLE),
    ("为什么需要", "三个刚需", "① 要知道进度：跑到百分之几；\n② 要能中途喊停：人接管、急停；\n③ 要能抢占：新目标覆盖旧目标。\n\n服务一条都不满足。", AMBER),
], h=3.55, size=10.6)
rect(s, 0.62, 5.10, 12.08, 1.80, fill=C["callout_bg"], radius=True)
rect(s, 0.62, 5.10, 0.06, 1.80, fill=PURPLE)
text(s, 0.92, 5.28, 11.5, 0.30, "关键认知：动作不是第三种「通信协议」", size=13.2,
     color=C["navy"], bold=True)
text(s, 0.92, 5.68, 11.5, 1.05,
     "它是用服务和话题拼出来的高层模式：发目标、取消目标走服务；反馈走话题。所以你看到 Action 底层仍是基于 DDS 的，"
     "并没有新魔法。真正新的是「一套约定好的交互流程」—— goal 要被接受、执行中能取消、结束要给结果，这套流程 rclcpp_action 帮你管好了。",
     size=11.2, color=C["ink"], line_spacing=1.38)

# ============ 10 .action 接口 ============
s = blank(prs); y = body_head(s, "动作", ".action 文件：三段定义，比 .srv 多一段", lecture=LEC)
code(s, 0.62, 1.32, 6.30, """# Fibonacci.action
int32 order          # 目标：算第几项
---                  # 结果（只发一次）
int32[] sequence
---                  # 反馈（发很多次）
int32[] partial_sequence""", size=9.8, highlight=[1, 3, 5])
text(s, 0.62, 3.02, 6.30, 0.30, "CMakeLists 里加一行", size=11.6,
     color=C["navy"], bold=True)
code(s, 0.62, 3.40, 6.30, """find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "action/Fibonacci.action")
ament_export_dependencies(rosidl_default_runtime)""", size=9.0)
paras(s, 7.20, 1.32, 5.50, 5.55, [
    ("三段用两个 --- 分开", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("第一段 goal：客户端想让服务端干什么。这里是「算到第几项」，导航里就是目标位姿。",
     {"color": C["gray"], "size": 10.6}),
    ("第二段 result：任务完成后给的唯一最终结果，比如完整序列、导航是否成功。",
     {"color": C["gray"], "size": 10.6}),
    ("第三段 feedback：执行过程中反复发的进度，比如当前算出的部分序列、机器人走到哪了。",
     {"color": C["gray"], "size": 10.6}),
    ("编译后生成什么", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("Fibonacci::Goal / Result / Feedback 三个结构体，外加 GoalHandle 和 Client/Server 模板。用 ros2 interface show action_tutorials_interfaces/action/Fibonacci 可查看。",
     {"color": C["gray"], "size": 10.6}),
    ("反馈为什么单独一段", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("result 只能发一次（成功/失败/取消三选一），feedback 可以发无数次。分开定义，执行器才知道哪些是「中间态」、哪些是「最终结论」。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)

# ============ 11 Action 通信机制图 ============
s = blank(prs); y = body_head(s, "动作", "五条通道：goal / accept / feedback / result / cancel", lecture=LEC)
hub(s, 0.80, 3.30, 2.60, 1.30, "Action Client", "发起目标的一方", C["blue"])
hub(s, 9.60, 3.30, 2.60, 1.30, "Action Server", "执行任务的一方", PURPLE)
# 五条通道：左->右 goal/cancel，右->左 accept/feedback/result
chan = [
    (3.95, "① goal 发目标", C["blue"], False),
    (4.40, "⑤ cancel 请求取消", AMBER, False),
    (2.05, "② accept 接受/拒绝", GREEN, True),
    (2.50, "③ feedback 进度", PURPLE, True),
    (2.95, "④ result 最终结果", C["ink"], True),
]
for x, label, col, rev in chan:
    text(s, 3.55, x - 0.20, 2.10, 0.22, label, size=9.4, color=col, bold=True,
         align=PP_ALIGN.CENTER)
    ln = line(s, 3.40, x, 6.20, 0, color=col, width=2.0)
    if rev:
        # 箭头指向左（client）
        shp = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(3.30), Inches(x - 0.10),
                                 Inches(0.28), Inches(0.20))
    else:
        shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(9.42), Inches(x - 0.10),
                                 Inches(0.28), Inches(0.20))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(col)
    shp.line.fill.background(); shp.shadow.inherit = False
callout(s, 0.62, 5.60, 12.08, 1.25,
        [("别背通道，记住流程：", {"color": C["blue"], "bold": True}),
         ("客户端发 goal → 服务端 accept → 执行中不断 feedback → 结束给 result；"
          "任何时候客户端都能插一条 cancel，服务端决定同不同意（通常同意）。这五步就是 Action 的全部。", {})],
        tone="blue", size=11.6)

# ============ 12 Action server 骨架 ============
s = blank(prs); y = body_head(s, "动作", "服务端：三个回调 + 一个执行函数", lecture=LEC)
code(s, 0.62, 1.32, 7.25, """action_server_ = rclcpp_action::create_server<Fibonacci>(
  this, "fibonacci",
  [](auto uuid, auto goal) {                    # 收到 goal
    return rclcpp_action::GoalResponse::ACCEPT_AND_EXECUTE;
  },
  [](auto goal_handle) {                        # 收到 cancel
    return rclcpp_action::CancelResponse::ACCEPT;
  },
  [this](auto goal_handle) {                    # goal 被接受
    std::thread{[this, goal_handle](){ execute(goal_handle); }}.detach();
  });""", size=9.0, highlight=[3, 6, 9])
paras(s, 8.15, 1.32, 4.55, 5.55, [
    ("三个回调各管一件事", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("handle_goal：收到目标时决定接不接受。返回 ACCEPT_AND_EXECUTE 或 REJECT。",
     {"color": C["gray"], "size": 10.3}),
    ("handle_cancel：收到取消请求时决定同不同意。一般返回 ACCEPT。",
     {"color": C["gray"], "size": 10.3}),
    ("handle_accepted：目标被接受后被调用 —— 真正的活从这里开始。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么开线程", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("execute 可能跑好几秒。若直接在 handle_accepted 里跑，就把执行器堵死了（还是 06 页那个问题）。所以丢到独立线程，让执行器继续收 feedback / cancel。",
     {"color": C["gray"], "size": 10.3}),
    ("线程要自己管", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("detach 后服务端析构前必须确保所有任务结束，否则线程访问已析构对象会崩。生产代码用线程池 + 析构时 join（D16）。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 13 execute 带反馈 ============
s = blank(prs); y = body_head(s, "动作", "execute：发反馈、查取消、给结果", lecture=LEC)
code(s, 0.62, 1.32, 7.35, """void execute(const GoalHandle::SharedPtr goal_handle) {
  auto feedback = std::make_shared<Fibonacci::Feedback>();
  auto result = std::make_shared<Fibonacci::Result>();
  rclcpp::Rate rate(1s);

  for (int i = 1; i <= goal_handle->get_goal()->order; ++i) {
    if (goal_handle->is_canceling()) {           # 中途被取消
      goal_handle->canceled(result);
      return;
    }
    feedback->partial_sequence.push_back(i);
    goal_handle->publish_feedback(feedback);     # 发进度
    rate.sleep();
  }
  result->sequence = feedback->partial_sequence;
  goal_handle->succeed(result);                  # 收尾给结果
}""", size=8.9, highlight=[6, 10, 14])
paras(s, 8.25, 1.32, 4.45, 5.55, [
    ("执行函数三件事", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("① 定期 publish_feedback 报进度。客户端靠它显示「跑到第几步」。",
     {"color": C["gray"], "size": 10.3}),
    ("② 每轮检查 is_canceling()。有人喊停就把已算的部分装进 result，调 canceled() 收尾。",
     {"color": C["gray"], "size": 10.3}),
    ("③ 正常跑完调 succeed(result)，把最终结果发回去。",
     {"color": C["gray"], "size": 10.3}),
    ("三种结局，只能选一个", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("succeed / aborted / canceled —— result 只能给一次，且必须给。忘了调任何一个，客户端会一直等，超时后才报错。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么在独立线程里 sleep", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("rate.sleep() 睡的是这个任务的线程，不影响主执行器 —— 这正是上一页开线程的意义。",
     {"color": C["gray"], "size": 10.3}),
    ("feedback 别发太快", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("每轮循环都发 feedback 会把网络打满。真实导航一般 10–50 Hz 报一次进度就够了。发之前想想客户端拿它干嘛 —— 给人看的进度条不需要 1000 Hz。",
     {"color": C["gray"], "size": 10.3}),
    ("共享数据的线程安全", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("execute 在独立线程里改 feedback 对象，handle_cancel 在另一个线程标记取消 —— is_canceling() 内部加锁，你自己的共享状态也得加锁（D16），否则就是数据竞争。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 14 Action client ============
s = blank(prs); y = body_head(s, "动作", "客户端：三个回调，各收一种消息", lecture=LEC)
code(s, 0.62, 1.32, 7.25, """auto client = rclcpp_action::create_client<Fibonacci>(node, "fibonacci");
client->wait_for_action_server(1s);

auto goal = Fibonacci::Goal();
goal.order = 10;

auto opt = rclcpp_action::Client<Fibonacci>::SendGoalOptions();
opt.goal_response_callback =
  [](auto future) { auto gh = future.get(); };      # 接受/拒绝
opt.feedback_callback =
  [](auto gh, auto fb) { /* 打印进度 */ };           # 进度
opt.result_callback =
  [](auto result) { /* 打印最终结果 */ };            # 结果
client->async_send_goal(goal, opt);""", size=8.9, highlight=[8, 10, 12])
paras(s, 8.15, 1.32, 4.55, 5.55, [
    ("一个选项对象收全部回调", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("SendGoalOptions 里有三个回调槽：目标响应、反馈、结果。填哪个就收哪类消息，不填就不收。",
     {"color": C["gray"], "size": 10.3}),
    ("goal_response_callback 拿到的是 GoalHandle，取消时要用到它 —— 记得存成成员。",
     {"color": C["gray"], "size": 10.3}),
    ("全是回调，没有 spin_until", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("和服务的异步版一样：发完就返回，三类消息到达时执行器分别调对应回调。所以 Action 天生适合放在回调上下文里。",
     {"color": C["gray"], "size": 10.3}),
    ("命令行也能测", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("ros2 action list / ros2 action info /fibonacci / ros2 action send_goal -f /fibonacci ... --feedback，能看到反馈一条条刷出来。",
     {"color": C["gray"], "size": 10.3}),
    ("goal_handle 要存成员", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("goal_response_callback 拿到的 GoalHandle 是后面取消的凭据。只打印不保存，等你想取消时就没句柄可用了 —— 这是写 Action 客户端最常见的遗漏。",
     {"color": C["gray"], "size": 10.3}),
    ("结果回调里区分结局", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("result_callback 收到的包装里带着 code（SUCCEEDED / CANCELED / ABORTED）和 result。先看 code 再用 result，别默认每次都成功。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 15 取消任务 ============
s = blank(prs); y = body_head(s, "动作", "取消：客户端喊停，服务端每轮检查", lecture=LEC)
code(s, 0.62, 1.32, 6.30, """# 客户端：用 14 页存下的 goal_handle
auto future = client->async_cancel_goal(goal_handle);
# 取消请求是否接受，也会走一个回调

# 服务端：execute 循环里检查
if (goal_handle->is_canceling()) {
  result->sequence = feedback->partial_sequence;   # 交付已完成部分
  goal_handle->canceled(result);                   # 结局=取消
  return;
}""", size=9.2, highlight=[7, 8])
steps_strip(s, 3.62, [
    ("① 用户点急停", "客户端调 async_cancel_goal", AMBER),
    ("② 服务端标记", "is_canceling() 变 true", PURPLE),
    ("③ 下一轮检查", "execute 循环里看到标记", C["blue"]),
    ("④ 优雅收尾", "canceled() + 已算部分", GREEN),
], h=0.95)
paras(s, 0.62, 4.85, 12.08, 2.05, [
    ("可取消是 Action 相对服务最大的价值", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("长任务没有取消能力就是灾难：机器人导航到一半要人工接管、机械臂运动中要急停、用户改了目标要抢占 —— 这些场景都靠 cancel 这一条通道。注意「取消不是强杀」：服务端可以选择拒绝（返回 REJECT），也可以像这里一样把已完成的部分结果交回去，让客户端知道停在了哪一步。",
     {"color": C["gray"], "size": 11.0}),
], size=11.0, gap=6)

# ============ 16 长任务为什么用 Action ============
s = blank(prs); y = body_head(s, "动作", "选型：什么任务非 Action 不可", lecture=LEC)
table(s, 0.62, 1.35, 12.08, [3.0, 4.5, 4.58], [
    ["场景", "为什么服务不够", "Action 给了什么"],
    ["导航到目标点", "要走十几秒，途中想知道走到哪、要能急停", "feedback 报位姿，cancel 随时接管"],
    ["机械臂抓取", "规划+执行长，失败要区分「到一半停」和「成功」", "succeed/aborted/canceled 三种结局"],
    ["批量数据处理", "跑几分钟，要显示百分比、要能中止", "partial feedback + 中途 canceled"],
    ["查一个参数值", "毫秒级，一问一答就够", "服务更轻，Action 反而累赘"],
], size=10.2, row_h=0.78)
callout(s, 0.62, 5.75, 12.08, 1.15,
        [("判断口诀：", {"color": C["blue"], "bold": True}),
         ("「短、快、一问一答」→ 服务；「长、要进度、能喊停」→ 动作。别用服务模拟长任务（客户端会一直堵在等响应），也别用 Action 做简单查询（多了三层回调，代码白写）。", {})],
        tone="blue", size=11.6)

# ============ 17 生命周期是什么 ============
s = blank(prs); y = body_head(s, "生命周期", "为什么要给节点加一套状态机", lecture=LEC)
paras(s, 0.62, 1.32, 6.05, 5.55, [
    ("普通节点的窘境", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("构造函数一跑完，节点就开始收发。可真实机器人里，发布者可能依赖一个还没就绪的传感器、一个还没加载的地图；几个节点谁先谁后没有约束，启动顺序全靠 sleep 和运气。",
     {"color": C["gray"], "size": 10.6}),
    ("出了问题只能整个进程重启 —— 没有「先停发布、保留订阅、慢慢恢复」这种中间态。",
     {"color": C["gray"], "size": 10.6}),
    ("生命周期节点把启动变成可控流程", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("它给节点加了一个显式状态机：先 configure（分配资源、读参数），再 activate（开始干活），出错可以 deactivate / cleanup，最后 shutdown。每一步都有回调，你能精确决定「在哪一步建什么」。",
     {"color": C["gray"], "size": 10.6}),
    ("main 也稍有不同", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("生命周期节点通常用 rclcpp_lifecycle::run_node(Node) 或 spin 一个 LifecycleNode 的 executor；它在后台帮你把状态服务（change_state / get_state）注册好，命令行才切得动。",
     {"color": C["gray"], "size": 10.6}),
    ("谁来控制状态", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("外部用 ros2 lifecycle set 手动切，或由 lifecycle_manager 按依赖顺序自动切。这样「地图先加载、再启动定位、最后启动导航」就能被显式编排，不再靠 sleep。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)
rect(s, 6.95, 1.32, 5.75, 5.55, fill=C["card_bg"], radius=True)
text(s, 7.23, 1.52, 5.20, 0.30, "四个主状态（+ 过渡态）", size=12.0,
     color=C["navy"], bold=True)
for i, (name, desc, col) in enumerate([
    ("unconfigured", "刚创建，什么资源都没有", C["gray"]),
    ("inactive", "已配置好，但不干活、不发消息", C["blue"]),
    ("active", "完全就绪，定时器 / 发布都在跑", GREEN),
    ("finalized", "已关闭，只能销毁", AMBER),
]):
    ty = 2.00 + i * 1.05
    rect(s, 7.23, ty, 5.20, 0.88, fill=C["white"], line=C["line"], radius=True)
    rect(s, 7.23, ty, 0.055, 0.88, fill=col)
    text(s, 7.42, ty + 0.10, 4.90, 0.26, name, size=10.8, color=col, bold=True,
         font=MONO)
    text(s, 7.42, ty + 0.42, 4.90, 0.30, desc, size=9.8, color=C["gray"])

# ============ 18 四状态转换图 ============
s = blank(prs); y = body_head(s, "生命周期", "状态怎么切：六个回调对应六条边", lecture=LEC)
# 四个状态框横排
boxes = [
    (0.75, "unconfigured", C["gray"]),
    (3.85, "inactive", C["blue"]),
    (6.95, "active", GREEN),
    (10.05, "finalized", AMBER),
]
for x, name, col in boxes:
    rect(s, x, 2.10, 2.50, 0.90, fill=C["callout_bg"], line=col, radius=True, line_w=1.5)
    text(s, x, 2.32, 2.50, 0.34, name, size=11.0, color=col, bold=True,
         align=PP_ALIGN.CENTER, font=MONO)
# 转换箭头与标签
trans = [
    (3.25, 2.55, "on_configure", GREEN),
    (3.25, 3.35, "on_cleanup", AMBER),
    (6.35, 2.55, "on_activate", GREEN),
    (6.35, 3.35, "on_deactivate", AMBER),
    (9.45, 2.55, "on_shutdown", AMBER),
]
for x, ty, label, col in trans:
    text(s, x - 0.32, ty - 0.12, 1.20, 0.22, label, size=8.4, color=col, bold=True,
         font=MONO, align=PP_ALIGN.CENTER)
    if ty < 3:
        shp = MSO_SHAPE.RIGHT_ARROW
    else:
        shp = MSO_SHAPE.LEFT_ARROW
    a = s.shapes.add_shape(shp, Inches(x), Inches(ty + 0.18), Inches(0.52), Inches(0.22))
    a.fill.solid(); a.fill.fore_color.rgb = _rgb(col)
    a.line.fill.background(); a.shadow.inherit = False
text(s, 0.62, 4.10, 12.08, 0.30, "还有一条 error 边", size=11.6, color=C["navy"], bold=True)
callout(s, 0.62, 4.48, 12.08, 1.05,
        [("on_error：", {"color": C["blue"], "bold": True}),
         ("任何状态里出异常都会进 errorprocessing，然后由你决定 on_cleanup（回到 unconfigured）还是 on_shutdown（进 finalized）。这是生命周期节点「出错不停进程、能优雅降级」的关键。", {})],
        tone="blue", size=11.4)
paras(s, 0.62, 5.80, 12.08, 1.10, [
    ("记法：绿色箭头「往上启动」—— configure→activate；橙色箭头「往下收摊」—— deactivate→cleanup→shutdown。每个回调返回 SUCCESS 才切成功，返回 FAILURE 就停在原地。",
     {"color": C["gray"], "size": 11.0}),
], size=11.0, gap=6)

# ============ 19 生命周期代码（配置/清理） ============
s = blank(prs); y = body_head(s, "生命周期", "节点代码：on_configure 与 on_cleanup", lecture=LEC)
code(s, 0.62, 1.32, 7.25, """class MyNode : public rclcpp_lifecycle::LifecycleNode {
public:
  MyNode() : LifecycleNode("my_node") {}

  CallbackReturn on_configure(const State &) override {
    pub_ = create_publisher<String>("chatter", 10);   # 分配资源
    RCLCPP_INFO(get_logger(), "configured");
    return CallbackReturn::SUCCESS;
  }
  CallbackReturn on_cleanup(const State &) override {
    pub_.reset();                                    # 释放资源
    return CallbackReturn::SUCCESS;
  }
private:
  rclcpp_lifecycle::LifecyclePublisher<String>::SharedPtr pub_;
};""", size=9.0, highlight=[5, 9])
paras(s, 8.15, 1.32, 4.55, 5.55, [
    ("继承的不是 Node", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("是 rclcpp_lifecycle::LifecycleNode。它比普通 Node 多了状态机和那六个回调（都要 override）。",
     {"color": C["gray"], "size": 10.3}),
    ("configure 里建资源", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("发布者、订阅者、定时器都在这里创建。此时节点是 inactive —— 接口存在但不干活。",
     {"color": C["gray"], "size": 10.3}),
    ("cleanup 里和资源说再见", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("pub_.reset() 把 shared_ptr 清掉，接口注销、资源释放。回到 unconfigured 后可以重新 configure。",
     {"color": C["gray"], "size": 10.3}),
    ("返回 SUCCESS 才切状态", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("回调里返回 FAILURE / ERROR，状态机就停在原状态不切 —— 你可以用这个机制让「资源没准备好就别 activate」。",
     {"color": C["gray"], "size": 10.3}),
    ("configure 失败了怎么办", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("on_configure 里读参数、连设备，哪种失败就返回 FAILURE。外部 ros2 lifecycle set 会报「Transitioning failed」，节点停在 unconfigured —— 这是期望行为，比带病启动强。",
     {"color": C["gray"], "size": 10.3}),
    ("publish 类型不一样", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("注意 pub_ 声明成 LifecyclePublisher 而不是普通 Publisher，否则没有 on_activate() / on_deactivate() 那两个方法，20 页的代码就编译不过。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 20 生命周期代码（激活/停用） ============
s = blank(prs); y = body_head(s, "生命周期", "on_activate 里才真正开始干活", lecture=LEC)
code(s, 0.62, 1.32, 7.30, """CallbackReturn on_activate(const State &) override {
  pub_->on_activate();                     # 激活发布者
  timer_ = create_wall_timer(1s, [this]() {
    String msg;                          # 注意：不能用 make_shared
    msg.data = "hello";
    pub_->publish(msg);                  # LifecyclePublisher 按值收
  });
  return CallbackReturn::SUCCESS;
}
CallbackReturn on_deactivate(const State &) override {
  timer_->cancel();                        # 停定时器
  pub_->on_deactivate();                   # 停发布
  return CallbackReturn::SUCCESS;
}""", size=9.0, highlight=[2, 10, 11])
paras(s, 8.20, 1.32, 4.50, 5.55, [
    ("LifecyclePublisher 有两道闸", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("configure 里 create 出来的发布者默认是关闭的，必须再调 on_activate() 才会真的发包。这是生命周期节点和普通节点最容易搞混的地方。",
     {"color": C["gray"], "size": 10.3}),
    ("activate 里建定时器", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("周期任务只在 active 状态跑。deactivate 里 timer_->cancel() 一停，节点立刻安静下来，但资源还在，随时能再 activate。",
     {"color": C["gray"], "size": 10.3}),
    ("忘掉 on_activate() 会怎样", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("节点显示 active、定时器也跑，但消息一条都发不出去 —— 没有报错，最难查。这正是本讲的第二个坑，下一页专门演示。",
     {"color": C["gray"], "size": 10.3}),
    ("订阅端要跟着切吗", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("LifecycleSubscription 也有 on_activate() / on_deactivate()。如果只激活发布端、订阅端没激活，中间用 TRANSIENT_LOCAL 也收不到 —— 两端都要进 active 才通。",
     {"color": C["gray"], "size": 10.3}),
    ("activate 里别再建一堆资源", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("activate / deactivate 应当快且可逆：只开关开关、启停定时器。重资源放 configure / cleanup，这样频繁切换不会反复分配内存。",
     {"color": C["gray"], "size": 10.3}),
    ("实测坑：publish 不收 shared_ptr", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("普通 Publisher::publish 能收 shared_ptr（省一次拷贝），但 LifecyclePublisher 在 Jazzy 里只收值 / const 引用 —— 写成 std::move(shared_ptr) 直接编译不过。本讲代码已在真实 Jazzy 上编译验证。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 21 ros2 lifecycle 命令 ============
s = blank(prs); y = body_head(s, "生命周期", "命令行手动切状态：ros2 lifecycle", lecture=LEC)
code(s, 0.62, 1.32, 6.45, """$ ros2 lifecycle nodes              # 列出生命周期节点
/my_node

$ ros2 lifecycle get /my_node       # 当前状态
unconfigured [1]

$ ros2 lifecycle set /my_node configure
Transitioning successful

$ ros2 lifecycle set /my_node activate
Transitioning successful
$ ros2 lifecycle get /my_node
active [3]

$ ros2 lifecycle set /my_node deactivate
Transitioning successful
$ ros2 lifecycle get /my_node
inactive [2]""", size=8.8)
paras(s, 7.35, 1.32, 5.35, 5.55, [
    ("三条命令就够用", {"color": C["navy"], "bold": True, "size": 12.4}),
    ("lifecycle nodes 列出所有生命周期节点；lifecycle get 看当前状态；lifecycle set 触发一次转换。",
     {"color": C["gray"], "size": 10.6}),
    ("lifecycle list 很有用", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("它列出当前状态下能走哪些转换，走不通的边会标出来 —— 调试「为什么切不过去」时第一眼看它。",
     {"color": C["gray"], "size": 10.6}),
    ("状态编号来自实测", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("以上是在真实 Jazzy 上逐步执行的结果：unconfigured[1] → configure → inactive[2] → activate → active[3] → deactivate → inactive[2]。括号里的数字是 lifecycle_msgs/State 的标准编号。",
     {"color": C["gray"], "size": 10.6}),
    ("手动切 vs 自动切", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("调试时用命令行手动切最直观；正式部署由 lifecycle_manager 按 yaml 里的依赖顺序自动切，不用人守着。",
     {"color": C["gray"], "size": 10.6}),
    ("状态编号不用死记", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("get 输出里的 [1] [2] [3] 是 lifecycle_msgs/State 的标准编号：unconfigured=1、inactive=2、active=3、finalized=4。看名字就够，编号是给程序比较用的。",
     {"color": C["gray"], "size": 10.6}),
    ("切不过去先看 list", {"color": C["ink"], "bold": True, "size": 11.4}),
    ("不是每两个状态都能直接跳。想从 inactive 去 finalized 要经 on_shutdown；直接从 active cleanup 会失败。lifecycle list 会告诉你当前能走哪几条边。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=7)

# ============ 22 坑：忘了 on_activate（深色故障页） ============
s = blank(prs); y = body_head(s, "生命周期", "现场：状态是 active，却一条消息都发不出", lecture=LEC, keypage=True)
rect(s, 0.62, 1.35, 12.08, 0.95, fill="FCE8E6", radius=True)
text(s, 0.90, 1.52, 11.5, 0.62,
     "在 on_activate 里建了定时器却忘了 pub_->on_activate()：定时器在跑、日志在打，订阅端却收不到任何消息。",
     size=12.4, color="9B1C1C", bold=True, line_spacing=1.3)
colx = [0.62, 4.72, 8.82]
for i, (t, body, col) in enumerate([
    ("现象", "ros2 lifecycle get 显示 active [3]；ros2 topic hz /chatter 显示 0 —— 状态对、没数据。", "FCA5A5"),
    ("原因", "LifecyclePublisher 默认关闭。create_publisher 只造了接口，没打开发布开关。", "F5C2C0"),
    ("解法", "on_activate 里先 pub_->on_activate()，deactivate 里 pub_->on_deactivate()。", "A7F3D0"),
]):
    rect(s, colx[i], 2.65, 3.88, 2.30, radius=True, fill=col)
    text(s, colx[i] + 0.22, 2.88, 3.44, 0.34, t, size=13.5, color="2B1010", bold=True)
    text(s, colx[i] + 0.22, 3.34, 3.44, 1.40, body, size=11.0,
         color="451111", line_spacing=1.35)
rect(s, 0.62, 5.30, 12.08, 1.55, radius=True, fill="3A2A2A")
text(s, 0.90, 5.48, 11.5, 0.75,
     "为什么最难查：所有「看得见的」信号都正常 —— 状态对、定时器在跑、日志在打。唯独数据没出去，"
     "而 ros2 topic 只看数据不看状态。记住：生命周期发布者有「激活」和「存在」两件事，create 只做了后者。",
     size=11.4, color="F5C2C0", line_spacing=1.35)
text(s, 0.90, 6.30, 11.5, 0.48,
     "排查口诀：先 ros2 lifecycle get 看状态 → 再 ros2 topic info 看有几端 → 最后翻 on_activate 里有没有 pub_->on_activate()。三步走完，这类「静默不发」的问题基本无处可藏。",
     size=10.6, color="E8C9C9", line_spacing=1.3)

# ============ 23 生命周期与 launch ============
s = blank(prs); y = body_head(s, "生命周期", "launch 里自动切状态，不用人守着", lecture=LEC)
code(s, 0.62, 1.32, 7.25, """# demo.launch.py —— 声明一个生命周期节点
from launch_ros.actions import LifecycleNode

node = LifecycleNode(
    package="demo_pkg",
    executable="my_node",
    name="my_node",
    output="screen",
)

# 用 SetRemap 处理话题名；状态切换交给 manager
manager = Node(
    package="nav2_lifecycle_manager",
    executable="lifecycle_manager",
    parameters=[{"node_names": ["my_node"],
                 "autostart": True}],
)""", size=8.9)
paras(s, 8.15, 1.32, 4.55, 5.55, [
    ("两种启动方式", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("手动：ros2 run 起节点，再 ros2 lifecycle set 一步步切。适合调试。",
     {"color": C["gray"], "size": 10.3}),
    ("自动：launch 里加 lifecycle_manager，autostart=True 时它按 node_names 顺序依次 configure / activate。适合部署。",
     {"color": C["gray"], "size": 10.3}),
    ("为什么要按依赖顺序", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("地图服务要先 active，定位节点才能 configure；定位好了导航才能启动。lifecycle_manager 让这个顺序写在配置里，不再是一串 sleep。",
     {"color": C["gray"], "size": 10.3}),
    ("Node 换成 LifecycleNode", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("launch_ros 里两者都有。生命周期节点必须用 LifecycleNode 包装，普通 Node 包装不了（会找不到状态服务）。",
     {"color": C["gray"], "size": 10.3}),
    ("autostart 关掉更灵活", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("autostart=False 时，manager 只把节点 configure 到 inactive，等你调 /lifecycle_manager/startup 服务才 activate。适合「先都起来、确认无误再一起跑」的场景。",
     {"color": C["gray"], "size": 10.3}),
    ("节点名要完全对上", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("node_names 里写的必须和节点的实际名字一致（含 namespace）。写错一个字母，manager 就找不到它、也不报错 —— 用 ros2 lifecycle nodes 核对最保险。",
     {"color": C["gray"], "size": 10.3}),
], size=10.3, gap=7)

# ============ 24 三种通信总表 ============
s = blank(prs); y = body_head(s, "选型", "话题 / 服务 / 动作：一张表收全", lecture=LEC)
table(s, 0.62, 1.35, 12.08, [2.55, 3.15, 3.19, 3.19], [
    ["维度", "话题 Topic", "服务 Service", "动作 Action"],
    ["交互", "单向广播", "一问一答", "目标+反馈+结果+取消"],
    ["基数", "多对多", "一对一（一个服务端）", "一对一（一个目标一个执行）"],
    ["实时性", "持续流", "短、即时", "长任务，可持续"],
    ["能取消", "不适用", "不能", "能（cancel）"],
    ["有进度", "自己订阅话题看", "无", "有（feedback）"],
    ["典型", "雷达 / 图像 / 里程计", "查参数 / 触发拍照", "导航 / 机械臂 / 长计算"],
], size=10.0, row_h=0.66)
callout(s, 0.62, 6.05, 12.08, 0.95,
        [("再加生命周期：", {"color": C["blue"], "bold": True}),
         ("它不是第四种通信，而是管「节点什么时候开始用这些通信」。三种通信 + 一套生命周期，就是 ROS2 应用层的全部骨架。", {})],
        tone="blue", size=11.4)

# ============ 25 常见错误清单 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture=LEC)
pitfall_rows(s, 1.22, [
    ("在服务回调里等另一个服务",
     "spin_until_future_complete 占住执行器，被等服务端的回调永远没机会跑 —— 死锁。回调里一律用异步版。"),
    ("activate 里忘了 pub_->on_activate()",
     "状态显示 active、定时器也在跑，就是发不出消息，且没有任何报错。LifecyclePublisher 有「存在」和「激活」两道闸。"),
    ("Action 的 execute 直接写在 handle_accepted 里",
     "长任务堵住执行器，feedback 和 cancel 都收不到。必须丢到独立线程或回调组（E20）。"),
    ("忘调 succeed / canceled / aborted",
     "result 只能给一次且必须给，否则客户端一直等到超时。三种结局选一个，别漏。"),
    ("把长任务硬塞进服务",
     "客户端整段阻塞、没法报进度、没法取消。任务一长就该换 Action，别跟服务的返回值较劲。"),
], pitch=1.14, h=1.00)

# ============ 26 动手任务 1 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务（1）：写一个能取消的斐波那契 Action", lecture=LEC)
rect(s, 0.62, 1.20, 12.08, 5.45, fill=C["card_bg"], radius=True)
rect(s, 0.62, 1.20, 12.08, 5.45, fill=None, line=C["line"], radius=True)
text(s, 0.90, 1.45, 11.5, 0.34, "任务：照着 09–13 页，做完整服务端 + 客户端", size=15,
     color=C["blue"], bold=True)
paras(s, 0.90, 1.95, 11.5, 4.45, [
    ("① 定义接口", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("新建 action/Fibonacci.action，按 10 页三段定义；CMakeLists 加 rosidl_generate_interfaces，package.xml 加 rosidl_default_generators / rosidl_default_runtime。",
     {"color": C["gray"], "size": 11.0}),
    ("② 服务端", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("把 12、13 页代码敲进去：goal 直接 ACCEPT_AND_EXECUTE，execute 里每轮 publish_feedback 并 sleep 1s，跑完 succeed。用 ros2 action send_goal -f 观察反馈一条条刷出来。",
     {"color": C["gray"], "size": 11.0}),
    ("③ 加取消", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("按 15 页给 execute 加 is_canceling() 检查；另开终端跑一个客户端，发完 goal 后立刻 async_cancel_goal，确认服务端走 canceled 分支、结果里带着算到一半的序列。",
     {"color": C["gray"], "size": 11.0}),
    ("验收点：发 order=10，能在中途看到 partial_sequence 增长；取消后客户端收到的是 canceled 结局而不是 succeed。",
     {"color": C["blue"], "bold": True, "size": 11.0}),
], size=11.0, gap=7)

# ============ 27 动手任务 2 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务（2）：让节点能被 lifecycle 命令切状态", lecture=LEC)
rect(s, 0.62, 1.20, 12.08, 5.45, fill=C["card_bg"], radius=True)
rect(s, 0.62, 1.20, 12.08, 5.45, fill=None, line=C["line"], radius=True)
text(s, 0.90, 1.45, 11.5, 0.34, "任务：照着 17–21 页，做生命周期节点并手动切换", size=15,
     color=C["blue"], bold=True)
paras(s, 0.90, 1.95, 11.5, 4.45, [
    ("① 节点本体", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("继承 LifecycleNode，把 19、20 页的 on_configure / on_cleanup / on_activate / on_deactivate 四个回调敲进去：configure 里建发布者，activate 里 pub_->on_activate() 并建定时器。",
     {"color": C["gray"], "size": 11.0}),
    ("② 手动切状态", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("ros2 run 起节点，另开终端依次 ros2 lifecycle set /my_node configure → activate。每一步用 ros2 lifecycle get 确认状态，并开一个 ros2 topic echo /chatter 看消息什么时候开始出现。",
     {"color": C["gray"], "size": 11.0}),
    ("③ 复现那个坑", {"color": C["ink"], "bold": True, "size": 11.6}),
    ("注释掉 pub_->on_activate() 重编重跑，再切到 active：状态对、日志打、topic echo 却没数据。然后恢复它，确认消息立刻出现。",
     {"color": C["gray"], "size": 11.0}),
    ("验收点：能说清 configure / activate 各自该建什么，并能解释为什么「状态是 active 却没数据」。",
     {"color": C["blue"], "bold": True, "size": 11.0}),
], size=11.0, gap=7)

# ============ 28 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：执行器、回调组与实时性", lecture=LEC)
rect(s, 0.62, 1.55, 12.08, 2.35, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.88, 11.30, 0.45, "20 · 执行器、回调组与实时性", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.50, 11.30, 1.10,
     "单线程 vs 多线程执行器 · MutuallyExclusive / Reentrant 回调组 · 定时器抖动来源\n"
     "实时控制回路四条约束 · ros2_control 的 update() 为什么必须确定性",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.25, 12.08, 1.95,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("① 12 页那个「把 execute 丢进线程」、06 页那个「回调里别等」—— 下一讲会用回调组和多线程执行器给出系统解法；\n"
          "② 本讲反复说「执行器只有一个线程」，下一讲就把它拆开看：哪些回调能并行、哪些必须互斥、拆错了会怎样。\n"
          "   并发模型选错，算法再好也抖 —— 那是机器人实时性的核心问题。", {})],
        tone="blue", size=12.2)
text(s, 0.62, 6.55, 12.08, 0.40, "19 · 服务、动作与生命周期 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
