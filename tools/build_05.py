"""生成 05-数组字符串vector与CMake.pptx（模块 A · 入门，37 页）。

规划依据：docs/LearningCPP/README.md · A05（容器 + CMake 最小子集）。
本讲定下工程目录模板，后面 18 讲全部照它摆。

所有代码均在 tools/05_lab 真实编译运行（g++ 11.4 / cmake 3.22，-O2）：
  array_demo.cpp / string_demo.cpp / vector_demo.cpp / invalid.cpp
  grid_demo.cpp / laser_demo.cpp / cmake_demo(静态库 + PUBLIC/PRIVATE 对照)
输出数字、告警、异常信息、ASan 报告均取自本机实测；benchmark 倍数随机器变化，
页面已注明边界，不写编造的固定倍数。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

prs = new_deck()


def explain_cards(s, y, cards, h=1.62):
    """三张并排讲解卡：cards = [(标题, 正文), ...]，最多三张。"""
    xs = [0.62, 4.66, 8.70]
    w = 3.80
    for i, (title, body) in enumerate(cards):
        bullet_card(s, xs[i], y, w, h, i + 1, title, body)


def cover_local(prs):
    """封面：标题留两行余量，避免长标题换行压住副标题。"""
    s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
    text(s, 0.62, 1.85, 7.83, 0.21, "MODULE A · 入门 · 05",
         size=12, color=C["blue"], bold=True)
    text(s, 0.62, 2.05, 7.83, 1.3, "05", size=72, color="E6EFF8", bold=True)
    text(s, 0.62, 3.35, 7.83, 1.30, "数组、字符串、vector 与 CMake",
         size=30, color=C["ink"], bold=True)
    text(s, 0.62, 4.72, 7.83, 0.40, "把数据装进容器，把文件编成工程。",
         size=15.75, color=C["gray"])
    rect(s, 0.62, 5.30, 7.88, 0.68, fill=C["callout_bg"], radius=True)
    text(s, 0.83, 5.47, 7.46, 0.34,
         "PART 01 讲数据怎么装，PART 02 讲工程怎么组织——容器一上量就跨文件。",
         size=12.75, color=C["ink"])
    points = [("数组", "C 数组 / std::array"),
              ("字符串", "string 与 c_str()"),
              ("vector", "size / capacity / reserve"),
              ("迭代器", "begin/end 与失效"),
              ("CMake", "四命令 + 工程模板")]
    y0, step = 1.67, 0.86
    for i, (h, sub) in enumerate(points):
        y = y0 + i * step
        rect(s, 8.96, y, 3.75, 0.72, fill=C["card_bg"], radius=True)
        text(s, 9.12, y + 0.27, 0.19, 0.19, f"{i+1:02d}", size=11.25,
             color=C["blue"], bold=True)
        text(s, 9.46, y + 0.15, 3.08, 0.22, h, size=12.75, color=C["ink"], bold=True)
        text(s, 9.46, y + 0.39, 3.08, 0.20, sub, size=9.75, color=C["gray"])


def code_output_page(part, title, code, out_lines, cards,
                     code_h=2.55, out_h=2.55, code_size=10.5, out_size=9.75,
                     out_label="运行结果（本机实测）", note=None):
    s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
    head(s, part, title)
    text(s, 0.62, 1.85, 5.90, 0.23, "代码（逐行注释）", size=13.5, color=C["blue"], bold=True)
    code_block(s, 0.62, 2.19, 5.90, code_h, code, size=code_size)
    text(s, 6.81, 1.85, 5.90, 0.23, out_label, size=13.5, color=C["blue"], bold=True)
    out_block(s, 6.81, 2.19, 5.90, out_h, out_lines, size=out_size)
    explain_cards(s, 4.95, cards)
    if note:
        callout(s, 0.62, 6.42, 12.08, 0.42, note, tone="blue", size=11.5)
    return s


# ============ 01 封面 ============
cover_local(prs)

# ============ 02 目录 ============
contents(prs, "两段合起来，才是一个能长期写下去的地基。",
         [("C 数组与 std::array", "固定长度"),
          ("std::string 与视图边界", "c_str / string_view"),
          ("vector 与扩容代价", "size / capacity / reserve"),
          ("迭代器、range-for 与二维存储", "失效规则"),
          ("CMake 最小工程", "target 与四命令")])

# ============ 03 起点 ============
start_page(prs, "05",
           "上一讲你已经能",
           "分清内存四区，讲清指针是盒子、引用是别名，识别野指针、悬垂与越界。",
           "也知道数据会落在栈、堆、全局——这一讲把它们装进容器。",
           "上一讲看清内存；这一讲把数据装好、把工程建好。",
           ["用 std::array / std::string / std::vector 装数据",
            "说清 size 与 capacity、懂 reserve 的意义",
            "避开扩容后迭代器/指针失效的坑",
            "用四个 CMake 命令编一个多文件工程",
            "照着工程目录模板摆后面所有练习"],
           "一句话定位：A 模块收官讲——容器是地基，CMake 是地基上的第一层楼。")

# ============ 04 PART 01 章节页 ============
part_page(prs, "01", "容器",
          "C 数组　·　std::array　·　std::string　·　std::vector　·　迭代器与 range-for",
          "机器人里的数据，几乎都是数组",
          lecture="A05 · 数组、字符串与 vector")

# ============ 05 直觉引入：为什么需要容器 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "先建立直觉：容器是装一串同类数据的盒子")
text(s, 0.62, 1.85, 5.90, 0.23, "机器人场景", size=13.5, color=C["blue"], bold=True)
rect(s, 0.62, 2.19, 5.90, 2.55, fill=C["card_bg"], radius=True)
text(s, 0.82, 2.35, 5.52, 2.30,
     "一帧激光有 360 个 (angle, range)。\n\n"
     "裸 C 数组要在代码里预先写死长度；点数一变就要改代码、重新编译；\n"
     "多个数组成堆传递，全靠指针，越界了编译器也不拦。\n\n"
     "容器 = 标准库提供的盒子：自己记长度、自己管内存、\n提供统一的遍历接口。",
     size=12, color=C["ink"], line_spacing=1.35)
text(s, 6.81, 1.85, 5.90, 0.23, "本讲三类容器", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.55,
'''struct LaserPoint {
  float angle;
  float range;
};

std::array<LaserPoint, 360> a;  // 固定长度
std::string frame;              // 文本
std::vector<LaserPoint> v;      // 变长''', size=10.5)
explain_cards(s, 4.95, [
    ("固定长度", "长度编译期就定死、栈上分配，用 std::array。"),
    ("文本", "话题名、frame_id、参数路径用 std::string。"),
    ("变长", "点数运行期才知道、尾部增删，用 std::vector。"),
])
callout(s, 0.62, 6.42, 12.08, 0.42,
        "判断顺序：要不要变长？要不要随机访问？数据是不是文本？——先想操作，再选容器。",
        tone="blue", size=11.5)

# ============ 06 C 数组：声明、初始化、遍历 ============
code_output_page(
    "PART 01 · 容器", "C 数组：声明、初始化、下标遍历（本机实测）",
    '''int a[3] = {1, 2, 3};   // 声明 + 初始化
a[0] = 10;              // 下标改元素
int sum = 0;
for (int i = 0; i < 3; ++i)
    sum += a[i];        // 下标遍历''',
    ["sizeof(a)=12, sizeof(a[0])=4, 元素个数=3",
     "求和 = 6"],
    [("长度写死在类型里", "int a[3]，运行期不能变长；换长度要改代码重编。"),
     ("下标从 0 开始", "越界是未定义行为，编译器默认不报错、不拦截。"),
     ("数组名会退化", "多数表达式里退化成首元素指针，下一页实测给你看。")])

# ============ 07 C 数组传函数：退化成指针 ============
code_output_page(
    "PART 01 · 容器", "C 数组传进函数：长度信息丢掉（实测警告）",
    '''int sum_c_array(int p[], int n) {
    // 形参其实是 int*，不是数组
    int s = 0;
    for (int i = 0; i < n; ++i) s += p[i];
    return s;
}''',
    ["编译警告: -Wsizeof-array-argument（sizeof 作用于数组形参）",
     "[函数内] sizeof(p) = 8 字节（指针，不是数组）",
     "main 中 sizeof(a) = 12，元素个数 = 3"],
    [("传进去的是地址", "函数只拿到首元素指针，长度必须由 n 另外传入。"),
     ("std::array 不退化", "按引用传 std::array，长度跟着类型走（下一页）。"),
     ("这是 A04 退化的后果", "老 C 接口不得不用；新代码优先 std::array。")],
    note="对比：C 数组传函数退化成指针；std::array 传 const 引用，类型里带着长度。")

# ============ 08 std::array：带长度、不退化 ============
code_output_page(
    "PART 01 · 容器", "std::array：带长度、不退化（本机实测）",
    '''std::array<int, 3> b{4, 5, 6};
b.size();                 // 3
b.at(1);                  // 5
for (int v : b) { ... }  // 范围-for 遍历''',
    ["b.size()=3, b[1]=5, b.at(1)=5；求和 = 15",
     "b[10] (无检查) = -2023519039  // 未定义行为",
     "b.at(10) → 捕获: array::at: __n(10) >= _Nm(3)"],
    [("长度是类型的一部分", "<int, 3>；传引用不退化，函数内仍能拿 size()。"),
     ("[] 与 at() 的区别", "[] 不检查，越界是未定义行为；at() 越界抛 out_of_range。"),
     ("和 C 数组一样在栈上", "长度固定、不分配堆内存；现代 C++ 首选它。")])

# ============ 09 string 是什么 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "std::string：一块连续字符 + 自己记长度")
text(s, 0.62, 1.85, 5.90, 0.23, "用法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.55,
'''std::string topic = "/scan";
topic += "_raw";      // 拼接
topic.size();         // 长度
topic.c_str();        // 给 C 接口的临时视图''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "三条边界", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.80, 1, "内部是连续 char 缓冲",
            "自己记长度；不靠结尾 '\\0' 判定。")
bullet_card(s, 6.81, 3.11, 5.90, 0.80, 2, "中间可含 NUL",
            "但 c_str() 之后交给 C 函数，遇到第一个 '\\0' 就截断。")
bullet_card(s, 6.81, 4.03, 5.90, 0.80, 3, "文本与数据分开",
            "文本用 string；点云/图像等二进制用 vector<uint8_t>。")
explain_cards(s, 4.95, [
    ("和 C 字符串的差别", "C 字符串靠 '\\0' 结尾；string 长度独立保存，可含中间 NUL。"),
    ("什么时候用 c_str()", "对接只收 const char* 的老接口时用；它是临时视图（第 12 页）。"),
    ("别用 string 存二进制", "图像/点云用字节容器，避免 NUL 截断与编码混淆。"),
])
callout(s, 0.62, 6.42, 12.08, 0.42,
        "ROS2 场景：话题名、frame_id、参数路径都是 std::string；消息数据本体是数组。",
        tone="blue", size=11.5)

# ============ 10 string 常用操作实测 ============
code_output_page(
    "PART 01 · 容器", "string 常用操作：拼接 / 查找 / 截取（本机实测）",
    '''std::string topic = "/scan";
topic += "_raw";
topic.find("scan");            // 1
topic.find("lidar") == npos;   // 找不到
topic.substr(0, 4);''',
    ["topic=/scan, size=5；+= \"_raw\" -> /scan_raw",
     "find(\"scan\")=1, npos=18446744073709551615",
     "找不到 \"lidar\" == npos ? 1；substr(0,4)=base",
     "substr(99) 抛异常: basic_string::substr: __pos(99) > size(9)"],
    [("find 找不到返回 npos", "npos 是最大无符号整数；不要拿它和 -1 比较。"),
     ("substr 越界抛异常", "out_of_range，不做静默截断；越界位置先检查。"),
     ("+= 比反复 + 省", "+= 原地追加；反复用 + 拼接会反复分配新缓冲。")])

# ============ 11 string ↔ 数值 ============
code_output_page(
    "PART 01 · 容器", "字符串与数值：解析参数和 CSV（本机实测）",
    '''double step = std::stod("0.001");
int n = std::stoi("360");
std::string out = std::to_string(step);
// CSV 一行 "0.4,0.6"
auto c = line.find(',');
double vl = std::stod(line.substr(0, c));''',
    ["stod(\"0.001\")=0.001, stoi(\"360\")=360",
     "to_string(0.001)=0.001000",
     "from_chars(\"1.5e-3\")=0.0015, 错误码=0",
     "stod(\"not-a-number\") 抛异常: stod"],
    [("非法输入会抛异常", "stod/stoi 解析失败抛 std::invalid_argument 等；生产代码要捕获。"),
     ("from_chars 不抛异常", "C++17 提供，返回错误码；性能敏感路径优先用它。"),
     ("to_string 固定补零", "0.001 会显示 0.001000；需要格式用 snprintf / std::format。")])

# ============ 12 c_str() / string_view 边界 ============
code_output_page(
    "PART 01 · 容器", "c_str() / string_view：临时视图，别长期持有（实测）",
    '''const char* p;
{
  std::string t = "/odom";
  p = t.c_str();
}  // t 析构，p 变成悬垂指针

std::string_view sv = std::string("/scan_raw");
// 临时串立刻销毁，sv 悬垂''',
    ["离开作用域后读 p: [/odom]  // 悬垂，读到的是残留内容",
     "string_view size=9, 读内容: [/scan_raw]  // 临时串已销毁"],
    [("视图不拥有内存", "c_str()/string_view 都指向原串，原串改了或销毁了就失效。"),
     ("读到残留不代表安全", "本例内存还没被复用；一旦缓冲重排，访问就是未定义行为。"),
     ("要长期持有就复制", "需要保存就存成 std::string，别存裸指针/视图。")])

# ============ 13 vector 登场 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "vector：变长的一块连续堆内存")
text(s, 0.62, 1.85, 5.90, 0.23, "为什么不用 array", size=13.5, color=C["blue"], bold=True)
rect(s, 0.62, 2.19, 5.90, 2.55, fill=C["card_bg"], radius=True)
text(s, 0.82, 2.35, 5.52, 2.30,
     "std::array 长度在编译期就固定；\n"
     "而激光点数、点云点数往往要运行期才知道。\n\n"
     "vector 内部是：\n"
     "  · 一块连续的堆内存（元素首尾相接）\n"
     "  · size：已有元素数\n"
     "  · capacity：已分配格子数",
     size=12, color=C["ink"], line_spacing=1.35)
text(s, 6.81, 1.85, 5.90, 0.23, "典型用法", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.55,
'''std::vector<LaserPoint> scan;
scan.reserve(360);  // 先留位

for (...) {
  scan.push_back({angle, range});
}
scan.data();  // 首地址，可传 C 接口''', size=10.5)
explain_cards(s, 4.95, [
    ("连续内存，缓存友好", "元素首尾相接；遍历按地址顺序走，缓存命中率高。"),
    ("长度不够自动扩容", "超过 capacity 就搬家扩容（接下来三页专讲）。"),
    ("接口和 array 一致", "下标、范围-for、迭代器都支持；迁移成本低。"),
])
callout(s, 0.62, 6.42, 12.08, 0.42,
        "机器人每帧激光 360 点、每帧点云上万点——提前 reserve 到已知长度，省掉反复搬家。",
        tone="blue", size=11.5)

# ============ 14 size 与 capacity ============
code_output_page(
    "PART 01 · 容器", "size 与 capacity：两个长度（本机实测轨迹）",
    '''std::vector<int> v;
for (int i = 0; i < 20; ++i) {
  v.push_back(i);
  std::cout << v.size() << "/" << v.capacity();
}''',
    ["size=1  capacity=1", "size=2  capacity=2", "size=3  capacity=4",
     "size=5  capacity=8", "size=9  capacity=16", "size=17 capacity=32"],
    [("size 是已有元素数", "capacity 是已分配格子数；恒有 capacity ≥ size。"),
     ("没超容量就不分配", "插入没超 capacity 直接放；超了才触发扩容。"),
     ("clear 不释放容量", "clear() 只把 size 归零，capacity 保留（第 21 页实测）。")])

# ============ 15 扩容为什么翻倍 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "扩容为什么翻倍：均摊到每个元素是常数次")
text(s, 0.62, 1.85, 12.08, 0.23, "实测增长轨迹（g++ 11.4，std::vector<int>）",
     size=13.5, color=C["blue"], bold=True)
traj = [("1", "1"), ("2", "2"), ("3", "4"), ("5", "8"), ("9", "16"), ("17", "32")]
bx = 0.62
for i, (sz, cap) in enumerate(traj):
    rect(s, bx, 2.30, 1.85, 1.25, fill=C["card_bg"], radius=True)
    text(s, bx, 2.42, 1.85, 0.25, f"size={sz}", size=12, color=C["ink"],
         align=PP_ALIGN.CENTER, bold=True)
    text(s, bx, 2.80, 1.85, 0.25, f"capacity={cap}", size=12, color=C["blue"],
         align=PP_ALIGN.CENTER)
    bx += 2.02
explain_cards(s, 4.05, [
    ("为什么不是每次 +1", "若每次只加 1，第 N 次插入要搬 N 个元素，N 次总成本 O(N²)，很慢。"),
    ("翻倍 = 均摊 O(1)", "倍增使搬过的内容总量摊到每个元素只有常数次，插入均摊成本 O(1)。"),
    ("翻倍仍有搬家成本", "扩容要申请新内存、搬旧数据、释放旧内存——也是迭代器失效的根源。"),
])
callout(s, 0.62, 6.42, 12.08, 0.42,
        "不同标准库实现细节略有差异，但「预留多余空间、倍增式扩容」是普遍策略。",
        tone="blue", size=11.5)

# ============ 16 reserve 实测（关键页）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["navy"])
head(s, "PART 01 · 关键页", "reserve 到底值多少：本机实测给你看", keypage=True)
text(s, 0.62, 1.85, 5.90, 0.23, "测试设定（真实编译运行）", size=13.5,
     color=C["pale_blue"], bold=True)
text(s, 0.62, 2.18, 5.90, 1.30,
     "Point 32 字节，各插入 200 万点，重复 5 轮取合计。\n"
     "A 组直接 push；B 组先 reserve(N)。\n"
     "本机 g++ 11.4 / -O2 / 2 核。",
     size=12.75, color=C["white"], line_spacing=1.35)
code_block(s, 0.62, 3.65, 5.90, 1.70,
'''std::vector<Point> a;       // A: 直接 push
std::vector<Point> b;
b.reserve(N);               // B: 先 reserve
for (...) b.push_back(p);''', size=10.5, theme="dark")
text(s, 6.81, 1.85, 5.90, 0.23, "耗时（毫秒，越小越快）", size=13.5,
     color=C["pale_blue"], bold=True)
bars = [("A 不 reserve", 297.15, C["amber"]), ("B reserve(200 万)", 212.39, "7BD88F")]
for label, val, col in bars:
    by = 2.45 if "A" in label else 3.15
    text(s, 6.81, by, 1.95, 0.30, label, size=11.5, color=C["white"])
    rect(s, 8.85, by + 0.04, 2.70, 0.26, fill="243A5E", radius=True)
    rect(s, 8.85, by + 0.04, 2.70 * val / 320, 0.26, fill=col, radius=True)
    text(s, 11.62, by, 1.05, 0.30, f"{val} ms", size=11, color=col, bold=True)
rect(s, 6.81, 3.80, 5.90, 1.55, fill="123A6E", radius=True)
text(s, 6.99, 3.95, 5.54, 1.30,
     "实测倍数约 1.40x（5 轮合计）。\n"
     "点越大、越多，反复分配与搬家的成本越显著。",
     size=12, color=C["white"], line_spacing=1.35)
text(s, 6.81, 5.55, 5.90, 0.35, "结论：已知长度就 reserve。", size=12.5,
     color="FFC107", bold=True)
text(s, 0.62, 6.60, 12.08, 0.30,
     "倍数随机器、结构大小、编译选项变化；稳定结论是「提前 reserve 更快」，本页数字为本机实测。",
     size=10.5, color="8FB3E8")

# ============ 17 扩容三步 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "扩容三步：vector 是怎么搬家的")
# 旧块
rect(s, 0.62, 2.20, 3.60, 1.50, fill=C["card_bg"], line=C["line"], radius=True)
text(s, 0.62, 2.32, 3.60, 0.25, "旧内存（3 格，已满）", size=12, color=C["ink"],
     align=PP_ALIGN.CENTER, bold=True)
for i in range(3):
    rect(s, 0.95 + i * 1.0, 2.75, 0.80, 0.55, fill="D8E2EE", radius=True)
text(s, 4.45, 2.65, 0.90, 0.50, "→", size=28, color=C["blue"], align=PP_ALIGN.CENTER)
# 新块
rect(s, 5.55, 2.20, 3.60, 1.50, fill=C["callout_bg"], line=C["line"], radius=True)
text(s, 5.55, 2.32, 3.60, 0.25, "新内存（8 格）", size=12, color=C["blue"],
     align=PP_ALIGN.CENTER, bold=True)
for i in range(8):
    rect(s, 5.72 + i * 0.40, 2.75, 0.32, 0.55, fill="B9D2F2" if i < 3 else "E8F0FA",
         radius=True)
text(s, 9.45, 2.20, 3.25, 1.50,
     "① 申请一块更大的新内存\n"
     "② 旧元素逐个复制 / 移动过去\n"
     "③ 释放旧内存，内部指针指向新块",
     size=12, color=C["ink"], line_spacing=1.45)
explain_cards(s, 4.20, [
    ("搬家是扩容的全部成本", "分配、复制、释放三步都要时间；反复扩容就反复搬。"),
    ("旧指针全部悬垂", "指向旧块的指针、引用、迭代器在释放后全部失效。"),
    ("reserve 提前堵住", "已知长度先留够位置，就不会中途触发这套搬家。"),
])
callout(s, 0.62, 6.42, 12.08, 0.42,
        "这正是 A04「悬垂指针」在容器里的翻版：内存搬家，旧地址就不能再用。",
        tone="blue", size=11.5)

# ============ 18 失效现场（ASan）============
code_output_page(
    "PART 01 · 容器", "失效现场：ASan 抓 heap-use-after-free（本机实测）",
    '''std::vector<int> v{1, 2, 3};
int* p = &v[0];
for (int i = 4; i <= 10; ++i)
    v.push_back(i);      // 触发扩容
*p = 42;                 // 旧指针悬垂，写已释放内存''',
    ["AddressSanitizer: heap-use-after-free on address 0x…010",
     "WRITE of size 4 … #0 main invalid.cpp:8",
     "freed by thread T0 here: #… vector::_M_realloc_insert … push_back invalid.cpp:7"],
    [("旧内存已被释放", "扩容旧块交给分配器；*p 是悬垂写，ASan 直接报 use-after-free。"),
     ("侥幸通过不代表安全", "普通编译下可能悄悄破坏数据，属未定义行为，不能依赖。"),
     ("对策", "先 reserve 够；扩容后重新取 begin()/&v[0]；遍历中不改容器结构。")])

# ============ 19 迭代器初识 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "迭代器初识：begin / end 与半开区间")
text(s, 0.62, 1.85, 5.90, 0.23, "像指针一样用", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.55,
'''std::vector<int> v = {1, 2, 3};
for (auto it = v.begin(); it != v.end(); ++it)
    std::cout << *it;
// begin 指向第一个；end 是「末尾之后」
// *it 解引用拿元素，++it 前进''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "三条语义", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.80, 1, "半开区间 [begin, end)",
            "end 不指向有效元素；循环条件是 != end。")
bullet_card(s, 6.81, 3.11, 5.90, 0.80, 2, "只读版本",
            "cbegin()/cend() 拿到 const 迭代器，不能改元素。")
bullet_card(s, 6.81, 4.03, 5.90, 0.80, 3, "失效规则",
            "改结构（push/erase）后旧迭代器作废，要重新取。")
explain_cards(s, 4.95, [
    ("迭代器是泛化的指针", "接口和指针一致：解引用、前进；A04 的失效规律照样成立。"),
    ("为什么用迭代器", "让同一段遍历代码能换容器；STL 算法全靠迭代器衔接。"),
    ("现在先认语义", "看懂 begin/end 即可，复杂迭代器写法留到 B11。"),
])

# ============ 20 range-for ============
code_output_page(
    "PART 01 · 容器", "range-for：推荐写法与「循环里改容器」陷阱",
    '''// 只读：const 引用，不拷贝
for (const auto& p : scan) use(p);

// 要改元素：普通引用
for (auto& p : scan) p.range *= 0.9;

// 危险：循环里 push_back
for (auto& p : scan) {
  scan.push_back(p);  // 改结构 → 扩容 → 失效
}''',
    ["循环内 push_back 触发扩容，缓存的迭代器失效",
     "后果：未定义行为，可能崩溃，也可能悄悄错数据"],
    [("默认选 const auto&", "既不拷贝，又不会误改；要改才去掉 const。"),
     ("背后就是 begin/end", "range-for 展开后仍用迭代器；循环中改结构同样失效。"),
     ("需要增删就用下标", "循环里要增删元素，用下标循环，或先 reserve 再操作。")])

# ============ 21 vector 高频操作 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "vector 高频操作速查（本机实测补充）")
table(s, 0.62, 1.85, 12.08, [2.90, 4.59, 4.59],
      [["操作", "写法", "要点"],
       ["尾部添加", "push_back / emplace_back", "emplace 就地构造，少一次拷贝"],
       ["访问元素", "v[i] / v.at(i)", "at 带越界检查抛异常；[] 越界是未定义行为"],
       ["首尾", "front() / back()", "空 vector 上调用是未定义行为"],
       ["数据指针", "v.data()", "连续内存，可传 C 接口；扩容后失效"],
       ["清空", "clear()", "size 归零，capacity 不变（实测 clear 后 capacity=1）"],
       ["真正释放", "shrink_to_fit()", "非强制；或 vector<T>().swap(v)"]],
      size=12, row_h=0.55)
out_block(s, 0.62, 5.70, 12.08, 0.62,
          ["本机实测：emplace_back 后 size=1；clear() 后 size=0 capacity=1（容量保留）",
           "shrink_to_fit() 后 capacity=0"],
          size=10, label="vector 实测输出")
callout(s, 0.62, 6.44, 12.08, 0.30,
        "对比 C 数组：vector 帮你管内存，但 data() 拿到的指针扩容后同样失效。",
        tone="amber", size=11.5)

# ============ 22 二维数据两种存法 ============
code_output_page(
    "PART 01 · 容器", "二维数据：嵌套 vector vs 一维 + 索引（本机实测）",
    '''// A 嵌套：每行单独分配
std::vector<std::vector<float>> g(20,
                                  std::vector<float>(20));
g[x][y] = 1.0f;

// B 一维 + 索引：一整块连续
std::vector<float> g(20 * 20);
g[x * 20 + y] = 1.0f;''',
    ["A 第0行 …bf30  第1行 …bf50  第2行 …bf70（每行一次分配）",
     "B 首地址 …bf90 末元素 …bfbc，总字节 48（一整块连续）"],
    [("嵌套直观但不连续", "每行一次分配，行指针要追着找，缓存不友好。"),
     ("一维 + 索引连续", "整块内存，索引自己算；栅格地图/图像/点云优先。"),
     ("按行主序遍历", "相邻列在内存相邻，按行走缓存命中高。")])

# ============ 23 容器选择速查 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 收尾", "容器怎么选：先看操作，再选容器")
table(s, 0.62, 1.85, 12.08, [3.00, 4.20, 4.88],
      [["需求", "选谁", "理由"],
       ["固定长度小数组", "std::array", "不分配、不退化"],
       ["变长、尾部增删", "std::vector", "连续内存、缓存友好"],
       ["文本 / 路径 / 话题名", "std::string", "拼接与操作方便"],
       ["频繁头插 / 双端", "std::deque", "两端都快"],
       ["按键查参数", "std::unordered_map", "平均 O(1)"]],
      size=12.5, row_h=0.62)
callout(s, 0.62, 5.65, 12.08, 0.78,
        [("这一讲只用到前三种", {"color": C["note_ink"], "bold": True}),
         ("；B11 会系统讲六大容器与算法。先把 vector 用熟。", {})],
        tone="amber", size=12.5)
text(s, 0.62, 6.55, 12.08, 0.30,
     "判断标准：要不要变长？要不要随机访问？数据连续吗？——先想清操作，再选容器。",
     size=11.5, color=C["gray"])

# ============ 24 PART 02 章节页 ============
part_page(prs, "02", "CMake 最小工程",
          "三行骨架　·　四个命令　·　PRIVATE / PUBLIC　·　out-of-source　·　工程模板",
          "CMake 不是文件列表，是 target 之间的关系",
          lecture="A05 · CMake 最小必要子集")

# ============ 25 为什么需要构建系统 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "为什么需要构建系统")
text(s, 0.62, 1.85, 5.90, 0.23, "裸 g++ 的痛点", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.55,
'''g++ main.cpp laser.cpp pose.cpp \\
    utils.cpp driver.cpp ... \\
    -I include -o app
# 改一个头文件，全部重编
# 换编译器要重写命令行''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "CMake 解决什么", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.80, 1, "依赖管理", "改了哪份，只重编受影响的部分。")
bullet_card(s, 6.81, 3.11, 5.90, 0.80, 2, "跨平台", "同一份配置生成不同编译器的工程。")
bullet_card(s, 6.81, 4.03, 5.90, 0.80, 3, "与 ROS2 同源", "ament_cmake 就是 CMake + 约定。")
explain_cards(s, 4.95, [
    ("两段式引入", "本讲只讲四个命令；D17 再讲依赖查找、install/export 与 ament。"),
    ("configure → build", "先由 CMakeLists 生成构建系统，再编译链接；产物进 build/。"),
    ("后面练习都用 CMake", "从本讲起不再出现裸 g++ 串多个文件（A01/A03 回顾除外）。"),
])

# ============ 26 三行骨架 + 四个命令 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "CMakeLists.txt：三行骨架 + 四个命令")
text(s, 0.62, 1.85, 5.90, 0.23, "最小骨架", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)
add_executable(app main.cpp)''', size=11, highlight={1, 2, 3})
text(s, 6.81, 1.85, 5.90, 0.23, "四个命令（本讲全部内容）", size=13.5,
     color=C["blue"], bold=True)
table(s, 6.81, 2.19, 5.90, [2.85, 3.05],
      [["命令", "作用"],
       ["add_executable", "造可执行 target"],
       ["add_library", "造库 target"],
       ["target_include_directories", "给头文件搜索路径"],
       ["target_link_libraries", "声明链接关系"]],
      size=11, row_h=0.62)
explain_cards(s, 4.95, [
    ("三行骨架各管一件事", "最低版本、工程名、第一个可执行 target；后续命令围绕 target 展开。"),
    ("四个命令都围绕 target", "理解 CMake 的钥匙：不是列文件，而是声明 target 与它们的关系。"),
    ("本讲不展开的", "find_package、install/export、生成器表达式——留到 D17。"),
])

# ============ 27 实例：三文件分工 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "代码演示：把激光代码拆成三个文件")
code_block(s, 0.62, 2.19, 3.90, 3.45,
'''// laser.h
#pragma once
struct LaserPoint {
  float angle;
  float range;
};
float nearest(
  const LaserPoint*, int);''', size=10)
code_block(s, 4.71, 2.19, 3.90, 3.45,
'''// laser.cpp
#include "laser.h"
float nearest(
    const LaserPoint* p, int n) {
  float m = p[0].range;
  for (int i=1;i<n;++i)
    if (p[i].range<m) m=p[i].range;
  return m;
}''', size=10)
code_block(s, 8.80, 2.19, 3.90, 3.45,
'''// main.cpp
#include <iostream>
#include "laser.h"
int main() {
  LaserPoint pts[3]={
    {0,1.0f},{1,0.5f},{2,2.0f}};
  std::cout << nearest(pts,3);
}''', size=10)
out_block(s, 0.62, 5.72, 12.08, 0.60,
          ["本机实测输出: nearest = 0.5"], size=10, label="三文件编译运行结果")
callout(s, 0.62, 6.48, 12.08, 0.30,
        "拆分依据：.h 放声明，.cpp 放定义，main 只负责组装——每个文件单一职责。",
        tone="amber", size=11.5)

# ============ 28 手写 CMakeLists 编通 ============
code_output_page(
    "PART 02 · CMake", "手写 CMakeLists 编通（本机实测日志）",
    '''cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)
add_library(laser src/laser.cpp)
target_include_directories(laser
    PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
add_executable(app app/main.cpp)
target_link_libraries(app PRIVATE laser)''',
    ["[ 25%] Building CXX object CMakeFiles/laser.dir/src/laser.cpp.o",
     "[ 50%] Linking CXX static library liblaser.a",
     "[ 75%] Building CXX object CMakeFiles/app.dir/app/main.cpp.o",
     "[100%] Linking CXX executable app",
     "运行: nearest = 0.5"],
    [("laser 编成静态库", "liblaser.a 单独编译；app 通过链接拿到实现。"),
     ("PUBLIC 传头文件路径", "app 能 #include \"laser.h\"，正是这句在传路径。"),
     ("产物全在 build/", "源码目录保持干净——这就是 out-of-source 构建。")])

# ============ 29 target 关系图 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "改成 add_library：看清 target 之间的关系")
cmake_target_graph(s, 0.62, 1.85, 12.08, h=4.3)
text(s, 0.62, 6.35, 12.08, 0.42,
     "D17 会在这张图上再画一层「导出 → 被 find_package」——现在先把「库 target + 可执行 target」这对关系记牢。",
     size=11.75, color=C["gray"])

# ============ 30 PUBLIC / PRIVATE 实测 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "PUBLIC / PRIVATE 实测：改一个词就报错")
text(s, 0.62, 1.85, 5.90, 0.23, "把 PUBLIC 改成 PRIVATE 后的编译错误", size=13.5,
     color=C["blue"], bold=True)
out_block(s, 0.62, 2.19, 5.90, 2.55,
          ["app/main.cpp:3:10: fatal error:",
           "  laser.h: No such file or directory",
           "    3 | #include \"laser.h\"",
           "compilation terminated."],
          size=10, label="本机实测（PRIVATE 版）")
text(s, 6.81, 1.85, 5.90, 0.23, "三种可见性", size=13.5, color=C["blue"], bold=True)
table(s, 6.81, 2.19, 5.90, [2.00, 3.90],
      [["关键字", "传播范围"],
       ["PRIVATE", "只自己用，不传给下游"],
       ["PUBLIC", "自己用 + 传给下游（头文件路径选它）"],
       ["INTERFACE", "自己不编，只传给下游"]],
      size=11, row_h=0.62)
explain_cards(s, 4.95, [
    ("头文件为什么要 PUBLIC", "laser.h 被 app 包含；include 目录不传给下游，app 就找不到。"),
    ("改的是关系不是清单", "PRIVATE/PUBLIC 描述 target 之间怎么传播信息。"),
    ("违反了立刻暴露", "找不到头文件是编译期错误，不会悄悄带病运行。"),
])

# ============ 31 out-of-source ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "out-of-source：为什么不能在源码里就地编")
text(s, 0.62, 1.85, 5.90, 0.23, "推荐：独立 build 目录", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.90,
'''cmake -S . -B build
cmake --build build
# 产物全在 build/ 里
# 删掉 build/ 即可完全重来''', size=10.5, highlight={1})
text(s, 6.81, 1.85, 5.90, 0.23, "不推荐：就地 cmake .", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.90,
'''cmake .        # 缓存文件撒进源码目录
make
# CMakeCache.txt / CMakeFiles/ 混在源码里
# 换配置易脏，git 难清理''', size=10.5, highlight={3})
table(s, 0.62, 4.35, 12.08, [3.00, 4.54, 4.54],
      [["对比", "out-of-source (-B build)", "就地 (cmake .)"],
       ["源码目录", "干净", "混入缓存与产物"],
       ["多配置", "build-debug / build-release 并存", "互相覆盖"]],
      size=12, row_h=0.55)
text(s, 0.62, 6.25, 12.08, 0.40,
     "把 build/ 写进 .gitignore——这是工程目录模板的第一条纪律。",
     size=12, color=C["gray"])

# ============ 32 工程目录模板 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "工程目录模板：后面 18 讲都照它摆")
code_block(s, 0.62, 2.19, 5.90, 3.70,
'''my_pkg/
├── CMakeLists.txt
├── include/
│   └── my_pkg/
│       └── laser.h
├── src/
│   └── laser.cpp
├── app/
│   └── main.cpp
├── build/            # 不进 git
└── .gitignore''', size=10.5, highlight={2, 4, 6})
text(s, 6.81, 1.85, 5.90, 0.23, "配套约定", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.19, 5.90, 3.70, fill=C["card_bg"], radius=True)
text(s, 7.00, 2.35, 5.52, 3.40,
     "• include/my_pkg/ 防止头文件重名\n"
     "• src/ 放实现，app/ 放 main\n"
     "• target_include_directories 指到 include/\n"
     "• add_library / add_executable 各管一层\n"
     "• build/ 不进版本库\n"
     "• 统一用 ${CMAKE_CURRENT_SOURCE_DIR} 绝对路径\n\n"
     "B06–B17 的多文件练习都按这个骨架摆放。",
     size=11.25, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 6.05, 12.08, 0.55,
        "这是本讲最重要的工程约定——后面所有讲次的代码演示都在这个目录里展开。",
        tone="blue", size=12)

# ============ 33 VSCode CMake Tools ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "VSCode 接上 CMake Tools")
text(s, 0.62, 1.85, 5.90, 0.23, "装好扩展后做什么", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 0.62, 2.19, 5.90, 0.80, 1, "CMake Tools", "自动识别 CMakeLists，选 target 一键构建。")
bullet_card(s, 0.62, 3.11, 5.90, 0.80, 2, "选构建目录", "状态栏选 build/，而不是就地。")
bullet_card(s, 0.62, 4.03, 5.90, 0.80, 3, "F5 调试", "program 指到 build/app，断点照打。")
text(s, 6.81, 1.85, 5.90, 0.23, "与 A01 的差别", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.65,
'''// A01: launch.json 的 program
"program": "${workspaceFolder}/hello"

// A05 起：改成 build 里的产物
"program": "${workspaceFolder}/build/app"''', size=10.5, highlight={4})
callout(s, 0.62, 5.45, 12.08, 0.85,
        [("回顾附录 B：", {"color": C["note_ink"], "bold": True}),
         ("A01 先配 cppdbg 直接调试 g++ 产物；A05 加装 CMake Tools，只把 program 路径换成 build/ 下——不是重学一套。", {})],
        tone="amber", size=12)

# ============ 34 常见错误清单 ============
pitfalls(prs, [
    ("vector 扩容后旧指针/迭代器失效", "先 reserve，或扩容后重新取；别在遍历中改结构。"),
    ("target_include_directories 没写 PUBLIC", "库头文件路径不传给下游，app 找不到 laser.h。"),
    ("就地 cmake . 污染源码目录", "用 cmake -S . -B build，并把 build/ 写进 .gitignore。"),
    ("range-for 里 push_back", "改结构触发扩容，迭代器失效；用下标循环或先 reserve。"),
    ("c_str() 长期保存", "它是临时视图，原串改动即失效；需要长期持有就复制成 string。"),
], title="本讲常见错误清单")

# ============ 35 动手任务 ============
tasks(prs, [
    ("激光扫描统计器（P1 热身）",
     "按工程目录模板建 my_pkg：写一个 LaserPoint 结构，读 360 点激光存进 vector，先不 reserve 记录耗时，再加 reserve(360) 对比；求最近障碍距离并打印。",
     "验收：用 cmake -S . -B build && cmake --build build 能编过；输出最近距离。"),
    ("把激光代码拆成库",
     "把上面的代码拆成 laser.h / laser.cpp / main.cpp，写 CMakeLists 用 add_library + add_executable + target_link_libraries 连起来；故意把 PUBLIC 改成 PRIVATE 看报错。",
     "验收：PUBLIC 时能编过、PRIVATE 时找不到头文件；能解释为什么。"),
], "任务 1 就是 P1 实战的雏形——A05 之后会用完整的 P1《激光扫描统计器》收尾。")

# ============ 36 小结 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "本讲收尾", "本讲小结：A 模块收官")
bullet_card(s, 0.62, 1.88, 5.92, 1.45, 1, "容器",
            "固定用 std::array，变长用 vector，文本用 string；先想操作，再选容器。")
bullet_card(s, 6.79, 1.88, 5.92, 1.45, 2, "扩容",
            "size vs capacity、倍增规律、reserve 提速、迭代器失效——都来自「搬家」。")
bullet_card(s, 0.62, 3.48, 5.92, 1.45, 3, "CMake",
            "三行骨架、四个命令；CMake 是 target 之间的关系，不是文件列表。")
bullet_card(s, 6.79, 3.48, 5.92, 1.45, 4, "工程模板",
            "include/src/app 分层、build/ 隔离、PUBLIC 传头文件——后面 18 讲照它摆。")
rect(s, 0.62, 5.20, 12.08, 0.90, fill=C["callout_bg"], radius=True)
text(s, 0.85, 5.34, 11.62, 0.62,
     "一句话：A 模块到此收官——你会用容器装数据、用 CMake 建工程。下一讲进入 B 模块：类与对象，C++ 真正的门槛。",
     size=12.75, color=C["blue"], line_spacing=1.3)

# ============ 37 下一讲预告 ============
next_page(prs, 6, "类与对象",
          ["struct 与 class 的唯一区别；构造函数与成员初始化列表。",
           "对象模型：成员变量与成员函数分开存放、空对象 1 字节、this 指针。",
           "运算符重载：+ << ++ = [] () 六种写法——Eigen 与 tf2 全靠它。"],
          ["class", "this", "运算符重载", "接口设计"],
          module="模块 B 核心")

out = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP", "05-数组字符串vector与CMake.pptx")
out = os.path.abspath(out)
prs.save(out)
print("saved:", out, "slides:", len(prs.slides._sldIdLst))
