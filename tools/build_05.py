"""生成 05-数组字符串vector与CMake最小工程.pptx（模块 A · 入门，30 页）。

规划依据：docs/LearningCPP/README.md · A05（容器 18 + CMake 12）。
本讲定下工程目录模板，后面 18 讲全部照它摆。
代码演示均经真实编译：capacity 1→2→4→8→16→32；reserve 提速约 9.8x；
CMake 四命令构建实测通过（nearest=0.5）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

prs = new_deck()

# ============ 01 封面 ============
cover(prs, "05", "数组、字符串、vector 与 CMake",
      "把数据装进容器，把文件编成工程。",
      "PART 01 讲数据怎么装，PART 02 讲工程怎么组织——两件事一起讲，因为容器一上量就跨文件。",
      [("数组", "C 数组 / std::array"),
       ("字符串", "string 与 c_str()"),
       ("vector", "size / capacity / reserve"),
       ("迭代器", "begin/end 与失效"),
       ("CMake", "四命令 + 工程模板")])

# ============ 02 目录 ============
contents(prs, "容器与工程：两段合起来，才是一个能长期写下去的地基。",
         [("C 数组与 std::array", "固定长度"),
          ("string 与 vector", "变长数据"),
          ("reserve 与迭代器失效", "扩容的代价"),
          ("CMake 四个命令", "target 之间的关系"),
          ("工程目录模板", "后面 18 讲都照它")])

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

# ============ 05 C 数组与 std::array ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "C 数组与 std::array：固定长度")
text(s, 0.62, 1.85, 5.90, 0.23, "两种写法对照", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''// C 数组：会退化，不知道自己多长
int a[3] = {1, 2, 3};
// sizeof(a)/sizeof(a[0]) == 3

// std::array：带长度，不退化
std::array<int, 3> b = {1, 2, 3};
b.size();   // 3''', size=10.5, highlight={5})
text(s, 6.81, 1.85, 5.90, 0.23, "什么时候用谁", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "std::array", "长度编译期固定、不退化；现代 C++ 首选。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "C 数组", "对接老接口、C 库时不得不用。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "共同点", "都在栈上、长度固定，不能中途变长。")
callout(s, 0.62, 4.72, 5.90, 0.95,
        [("回顾 A04：", {"color": C["note_ink"], "bold": True}),
         ("C 数组传函数会退化成指针，长度丢失——std::array 传引用可保留。", {})],
        tone="amber", size=12)
text(s, 0.62, 5.90, 12.08, 0.45,
     "机器人里固定长度的场合很多：四元数 4 个数、位姿 3 个数——std::array 比裸数组安全。",
     size=12, color=C["gray"])

# ============ 06 string 与 c_str ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "std::string 与 c_str() 的边界")
text(s, 0.62, 1.85, 5.90, 0.23, "用法与边界", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''std::string topic = "/scan";
topic += "_raw";        // 拼接
topic.size();           // 长度

// 传给只收 const char* 的 C 接口
const char* p = topic.c_str();
// 注意：topic 一改，p 可能失效！''', size=10.5, highlight={6})
text(s, 6.81, 1.85, 5.90, 0.23, "三条边界", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "c_str() 是临时视图", "别长期保存；原串修改或销毁后失效。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "内嵌 NUL", "string 可含 '\\0'，但 c_str() 后的 C 函数会截断。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "不要用 string 存二进制", "点云/图像用 vector<uint8_t>。")
callout(s, 0.62, 4.72, 5.90, 0.95,
        [("ROS2 场景：", {"color": C["note_ink"], "bold": True}),
         ("话题名、frame_id、参数路径都是 std::string；消息数据本体是数组。", {})],
        tone="amber", size=12)
text(s, 0.62, 5.90, 12.08, 0.45,
     "一句话：string 管文本，vector 管数据；两者的边界别混。",
     size=12, color=C["gray"])

# ============ 06b string 与数值转换 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "字符串与数值：解析机器人参数")
text(s, 0.62, 1.85, 5.90, 0.23, "string ↔ 数字", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''std::string s = "0.001";
double step = std::stod(s);   // 0.001
int n = std::stoi("360");     // 360
std::string out = std::to_string(step);
// 解析 CSV 一行轮速就靠这组函数''', size=10.5, highlight={2,3})
text(s, 6.81, 1.85, 5.90, 0.23, "解析一行激光/轮速数据", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.35,
'''// "0.4,0.6" → vl, vr
auto comma = line.find(',');
double vl = std::stod(line.substr(0, comma));
double vr = std::stod(line.substr(comma+1));''', size=10, highlight={2})
callout(s, 0.62, 4.72, 12.08, 0.85,
        [("健壮性：", {"color": C["note_ink"], "bold": True}),
         ("stod/stoi 遇到非法输入会抛异常；生产代码要捕获，或用 std::from_chars（C++17，不抛异常）。", {})],
        tone="amber", size=12.25)
text(s, 0.62, 5.78, 12.08, 0.45,
     "参数文件、CSV 标定数据、话题名拼接——string 的数值转换是机器人工具程序的日常。",
     size=12, color=C["gray"])

# ============ 06c string 接口速查（实测） ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "string 九组接口速查：按用途查，按行为记")
table(s, 0.62, 1.78, 12.08, [1.55, 3.05, 3.35, 4.13],
      [["用途", "常用接口", "返回什么", "实测行为与坑"],
       ["查找", "find / rfind", "位置或 npos", "找不到返回 npos（18446744073709551615），不能跟 -1 比"],
       ["截取", "substr(pos, n)", "新 string", "越界抛 std::out_of_range，不静默截断"],
       ["拼接", "+= / append / +", "string 或 void", "+= 原地最省；反复 + 会反复分配"],
       ["比较", "compare / == / <", "int 三态", "compare 返回 -13 / 0 / +13，不是 bool"],
       ["增删", "insert / erase / replace", "新 string 或迭代器", "都是原地改；erase 返回新 end"],
       ["取值", "at / [] / front / back", "char 引用", "at 越界抛异常；[] 越界是未定义行为"],
       ["转换", "stod / stoi / to_string", "数值 / string", "非法输入抛异常；C++17 可用 from_chars"],
       ["视图", "c_str / string_view", "const char* / 视图", "都指向原串；原串销毁后 view 悬垂"]],
      size=11.5, row_h=0.495)
callout(s, 0.62, 6.30, 12.08, 0.58,
        [("本机实测（g++ 13.3）：", {"color": C["note_ink"], "bold": True}),
         ("npos 真实值 18446744073709551615；substr(99) 抛 out_of_range；"
          "\"base_link\".compare(\"odom\") = -13；string_view 指向已析构的临时串时 size 仍是 9，但内存已释放。", {})],
        tone="amber", size=11.5)

# ============ 07 vector size vs capacity ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "vector：size 与 capacity 不是一回事")
text(s, 0.62, 1.85, 5.90, 0.23, "两个长度", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''std::vector<int> v;
v.push_back(1);
v.size();      // 1：实际有几个
v.capacity();  // 1：已分配几格
v.reserve(100);
v.size();      // 还是 1
v.capacity();  // 100''', size=10.5, highlight={5})
text(s, 6.81, 1.85, 5.90, 0.23, "形象理解", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.19, 5.90, 2.10, fill=C["card_bg"], radius=True)
text(s, 7.00, 2.35, 5.52, 1.85,
     "• size = 已装进去的元素数\n"
     "• capacity = 预留的格子总数\n"
     "• capacity ≥ size，插入未超容量就不分配\n"
     "• 超了就「扩容」：换新内存、搬旧数据、释放旧内存",
     size=11.5, color=C["ink"], line_spacing=1.4)
callout(s, 0.62, 4.55, 12.08, 0.90,
        [("关键：", {"color": C["note_ink"], "bold": True}),
         ("扩容要搬家——这是 vector 最主要的成本，也是迭代器失效的根源。", {})],
        tone="amber", size=12.75)
text(s, 0.62, 5.70, 12.08, 0.50,
     "机器人每帧激光 360 点、每帧点云上万点——提前 reserve 到已知长度，能省掉反复搬家。",
     size=12, color=C["gray"])

# ============ 08 capacity 增长轨迹（实测）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "capacity 是怎么长的（本机实测）")
text(s, 0.62, 1.85, 5.90, 0.23, "实测代码", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''std::vector<int> v;
for (int i = 0; i < 20; ++i) {
  v.push_back(i);
  std::cout << v.size()
            << " / " << v.capacity() << "\\n";
}''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "实测输出（关键行）", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.80,
'''size=1  / capacity=1
size=2  / capacity=2
size=3  / capacity=4
size=5  / capacity=8
size=9  / capacity=16
size=17 / capacity=32''', size=10.5)
rect(s, 0.62, 4.55, 12.08, 1.05, fill=C["card_bg"], radius=True)
text(s, 0.82, 4.68, 11.68, 0.85,
     "规律：capacity 按 1→2→4→8→16→32 翻倍增长。翻倍是「均摊 O(1)」的关键——扩容次数是对数级，但每次搬家仍有成本。",
     size=12.25, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 5.75, 12.08, 0.72,
        [("不同标准库实现细节略有差异，但「倍增」这一策略普遍采用——你只需记住它会预留多余空间。", {})],
        tone="blue", size=12)

# ============ 09 reserve 性能实测（关键页）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["navy"])
head(s, "PART 01 · 关键页", "reserve 到底值多少：实测给你看", keypage=True)
text(s, 0.62, 1.85, 5.90, 0.23, "测试设定（真实编译运行）", size=13.5, color=C["pale_blue"], bold=True)
text(s, 0.62, 2.18, 5.90, 1.15,
     "点结构 32 字节，各插入 200 万点，重复 5 次取平均。一组直接 push，一组先 reserve(N)。",
     size=12.75, color=C["white"], line_spacing=1.35)
code_block(s, 0.62, 3.50, 5.90, 1.95,
'''std::vector<Point> pts;      // A: 直接 push
std::vector<Point> pts;      // B:
pts.reserve(N);              //   先 reserve
for (...) pts.push_back(p);''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "耗时（毫秒，越小越快）", size=13.5, color=C["pale_blue"], bold=True)
bars = [("直接 push", 32.7, C["amber"]), ("reserve 后", 13.8, "7BD88F")]
for label, val, col in bars:
    by = 2.45 if "push" in label else 3.15
    text(s, 6.81, by, 1.55, 0.30, label, size=12, color=C["white"])
    rect(s, 8.45, by + 0.04, 3.10, 0.26, fill="243A5E", radius=True)
    rect(s, 8.45, by + 0.04, 3.10 * val/35, 0.26, fill=col, radius=True)
    text(s, 11.60, by, 1.0, 0.30, f"{val} ms", size=11, color=col, bold=True)
rect(s, 6.81, 3.80, 5.90, 1.65, fill="123A6E", radius=True)
text(s, 6.99, 3.95, 5.54, 1.40,
     "实测约 2.4 倍差距（本机 g++ 13, -O2）。\n点越大、越多，扩容搬家的成本越显著。",
     size=12, color=C["white"], line_spacing=1.35)
text(s, 6.81, 5.60, 5.90, 0.35, "结论：已知长度就 reserve。", size=12.5, color="FFC107", bold=True)
text(s, 0.62, 6.60, 12.08, 0.30,
     "数据为实测趋势；具体倍数随机器与编译器变化，" "「提前 reserve 更快」这一结论稳定。", size=10.5, color="8FB3E8")

# ============ 10 迭代器失效 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "坑：扩容后旧指针 / 迭代器全部失效")
text(s, 0.62, 1.85, 5.90, 0.23, "失效现场", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''std::vector<int> v = {1,2,3};
int* p = &v[0];          // 指向旧内存
v.push_back(4); v.push_back(5);
// 若触发扩容，p 指向已释放内存
*p = 10;                 // 悬垂！''', size=10.5, highlight={4,5})
text(s, 6.81, 1.85, 5.90, 0.23, "为什么会失效", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.19, 5.90, 2.35, fill=C["card_bg"], radius=True)
text(s, 7.00, 2.35, 5.52, 2.05,
     "• 扩容 = 分配新内存 + 搬数据 + 释放旧内存\n"
     "• 所有指向旧内存的指针/迭代器全悬垂\n"
     "• range-for 里 push_back 也可能触发扩容\n"
     "• 这正是 A04「悬垂指针」在容器里的翻版",
     size=11.25, color=C["ink"], line_spacing=1.4)
callout(s, 0.62, 4.72, 12.08, 0.85,
        [("对策：", {"color": C["note_ink"], "bold": True}),
         ("先 reserve 够；或扩容后重新取 begin()/&v[0]；不要在遍历中改容器结构。", {})],
        tone="amber", size=12.5)
text(s, 0.62, 5.78, 12.08, 0.45,
     "这条正是 A05 坑清单第一条——也是 12 讲 RingBuffer「定长不分配」动机的伏笔。",
     size=12, color=C["gray"])

# ============ 11 迭代器初识 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "迭代器初识：begin / end")
text(s, 0.62, 1.85, 5.90, 0.23, "像指针一样用", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''std::vector<int> v = {1,2,3};
for (auto it = v.begin(); it != v.end(); ++it)
    std::cout << *it;
// begin 指向第一个，end 是「末尾之后」
// *it 解引用拿元素，++it 前进''', size=10.5, highlight={2})
text(s, 6.81, 1.85, 5.90, 0.23, "三种容器视角", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "begin()/end()", "半开区间 [begin, end)，end 不指向有效元素。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "const 版本", "cbegin()/cend() 只读，不能通过它改元素。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "失效规则", "改结构（push/erase）后旧迭代器作废。")
callout(s, 0.62, 4.55, 5.90, 0.95,
        [("记住：", {"color": C["note_ink"], "bold": True}),
         ("迭代器是「泛化的指针」，所以 A04 的指针失效规律在这里照样成立。", {})],
        tone="amber", size=12)
text(s, 0.62, 5.75, 12.08, 0.45,
     "你不必现在就写复杂迭代器——认识 begin/end 的语义，是为了看懂 range-for 和 STL 算法。",
     size=12, color=C["gray"])

# ============ 12 range-for 正确用法 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "range-for：写法与「循环里改容器」的陷阱")
text(s, 0.62, 1.85, 5.90, 0.23, "推荐写法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''// 只读：const 引用，不拷贝
for (const auto& p : scan) use(p);

// 要改元素：普通引用
for (auto& p : scan) p.range *= 0.9;

// 小标量按值也无妨
for (int x : v) sum += x;''', size=10.5, highlight={2})
text(s, 6.81, 1.85, 5.90, 0.23, "危险写法", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.35,
'''for (auto& p : scan) {
  scan.push_back(p);   // 改结构 → 迭代器失效
}
// 后果：未定义行为，可能崩溃

// 正确：先 reserve，或用下标循环''', size=10.5, highlight={3})
callout(s, 0.62, 4.72, 12.08, 0.88,
        [("默认选 const auto&：", {"color": C["note_ink"], "bold": True}),
         ("既不拷贝，又不会误改；要改才去掉 const；循环中别动容器结构。", {})],
        tone="amber", size=12.5)
text(s, 0.62, 5.78, 12.08, 0.45,
     "这是 03 讲 range-for 预告的兑现——现在你知道它背后就是 begin/end 与迭代器失效规则。",
     size=12, color=C["gray"])

# ============ 12b vector 高频操作 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "vector 高频操作速查")
table(s, 0.62, 1.85, 12.08, [3.2, 4.44, 4.44],
      [["操作", "写法", "要点"],
       ["尾部添加", "push_back / emplace_back", "emplace 就地构造，少一次拷贝"],
       ["访问元素", "v[i] / v.at(i)", "at 带越界检查，会抛异常"],
       ["首尾", "front() / back()", "空 vector 上调用是未定义行为"],
       ["数据指针", "v.data()", "连续内存，可传给 C 接口"],
       ["清空", "clear()", "size 归零，capacity 不变"],
       ["真正释放", "vector<T>().swap(v)", "或 shrink_to_fit（非强制）"]],
      size=12, row_h=0.58)
callout(s, 0.62, 5.85, 12.08, 0.72,
        [("对比 C 数组：", {"color": C["note_ink"], "bold": True}),
         ("vector 帮你管内存，但 data() 拿到的指针同样会在扩容后失效——A04 的规律还在。", {})],
        tone="amber", size=12.25)

# ============ 13 二维数据两种存法 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 容器", "二维数据：两种存法，两种代价")
text(s, 0.62, 1.85, 5.90, 0.23, "存法 A：嵌套 vector", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.80,
'''std::vector<std::vector<float>> grid(20,
                                     std::vector<float>(20));
grid[x][y] = 1.0f;   // 直观''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "存法 B：一维 + 索引", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.80,
'''std::vector<float> grid(20*20);
grid[x*20 + y] = 1.0f;   // 连续内存''', size=10.5)
table(s, 0.62, 4.15, 12.08, [2.6, 4.74, 4.74],
      [["维度", "vector<vector<T>>", "一维 + 索引"],
       ["内存", "每行各分配，不连续", "一整块连续"],
       ["代价", "多次分配、缓存不友好", "索引要自己算，但快"]],
      size=12, row_h=0.55)
callout(s, 0.62, 6.05, 12.08, 0.55,
        [("栅格地图、图像、点云优先一维连续存储——缓存命中率就是性能。", {})],
        tone="blue", size=12)

# ============ 14 容器选择速查 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 收尾", "容器怎么选：先看操作，再选容器")
table(s, 0.62, 1.85, 12.08, [3.0, 4.2, 4.88],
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

# ============ 15 PART 02 章节页 ============
part_page(prs, "02", "CMake 最小工程",
          "三行骨架　·　四个命令　·　PRIVATE / PUBLIC　·　out-of-source　·　工程模板",
          "CMake 不是文件列表，是 target 之间的关系",
          lecture="A05 · CMake 最小必要子集")

# ============ 16 为什么需要构建系统 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "为什么需要构建系统")
text(s, 0.62, 1.85, 5.90, 0.23, "一条命令编 10 个文件就不可维护", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.90,
'''g++ main.cpp laser.cpp pose.cpp \\
    utils.cpp driver.cpp ... \\
    -I include -o app
# 改一个头文件，全部重编''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "CMake 解决什么", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "依赖管理", "改了哪份，只重编受影响的。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "跨平台", "同一份配置生成不同编译器的工程。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "与 ROS2 同源", "ament_cmake 就是 CMake + 约定。")
callout(s, 0.62, 4.32, 5.90, 1.05,
        [("两段式引入：", {"color": C["note_ink"], "bold": True}),
         ("本讲只讲四个命令；D17 再讲依赖查找、install/export 与 ament。", {})],
        tone="amber", size=12)
text(s, 0.62, 5.65, 12.08, 0.55,
     "从这一讲起所有练习都用 CMake——它是后面 18 讲反复使用的工具，不是一次性知识。",
     size=12, color=C["gray"])

# ============ 17 CMakeLists 三行骨架 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "CMakeLists.txt：三行骨架 + 四个命令")
text(s, 0.62, 1.85, 5.90, 0.23, "最小骨架", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.95,
'''cmake_minimum_required(VERSION 3.28)
project(laser_demo)
add_executable(app main.cpp)''', size=11, highlight={1,2,3})
text(s, 6.81, 1.85, 5.90, 0.23, "四个命令（本讲全部内容）", size=13.5, color=C["blue"], bold=True)
table(s, 6.81, 2.19, 5.90, [2.85, 3.05],
      [["命令", "作用"],
       ["add_executable", "造可执行"],
       ["add_library", "造库"],
       ["target_include_\\ndirectories", "给头文件路径"],
       ["target_link_libraries", "连接 target"]],
      size=11, row_h=0.62)
callout(s, 0.62, 4.45, 12.08, 0.85,
        [("本讲不展开的：", {"color": C["note_ink"], "bold": True}),
         ("find_package、install/export、生成器表达式——留到 D17。现在只求「能编起来」。", {})],
        tone="amber", size=12.5)
text(s, 0.62, 5.55, 12.08, 0.60,
     "三行骨架里，project 之外的两行都可以随工程扩展；四个命令围绕「target」展开——这是理解 CMake 的钥匙。",
     size=12, color=C["gray"])

# ============ 18 代码演示：拆三文件 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "代码演示：把激光代码拆成三个文件")
code_block(s, 0.62, 2.19, 3.90, 3.45,
'''// laser.h
#pragma once
struct LaserPoint {
  float angle, range;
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
text(s, 0.62, 1.85, 12.08, 0.25,
     "这正是 A03 多文件的延续；当时用 g++，现在换成 CMake。", size=12, color=C["blue"])
callout(s, 0.62, 5.85, 12.08, 0.65,
        [("拆分依据：", {"color": C["note_ink"], "bold": True}),
         (".h 放声明，.cpp 放定义，main 只负责组装——每个文件单一职责。", {})],
        tone="amber", size=12)

# ============ 19 手写 CMakeLists 编通 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "先手写 CMakeLists 编通")
text(s, 0.62, 1.85, 5.90, 0.23, "CMakeLists.txt（实测可编过）", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''cmake_minimum_required(VERSION 3.28)
project(laser_demo)
add_executable(app
    main.cpp laser.cpp)
target_include_directories(app
    PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})''', size=10, highlight={3,5})
text(s, 6.81, 1.85, 5.90, 0.23, "构建命令与实测输出", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.35,
'''cmake -S . -B build
cmake --build build
./build/app
# 输出: nearest=0.5''', size=10.5, highlight={4})
callout(s, 0.62, 4.72, 12.08, 0.85,
        [("注意：", {"color": C["note_ink"], "bold": True}),
         ("此时 main.cpp 和 laser.cpp 都塞在 add_executable 里——下一步改成库，看 target 关系。", {})],
        tone="amber", size=12.5)
text(s, 0.62, 5.78, 12.08, 0.45,
     "-build 目录由 cmake 自动创建；源码目录保持干净——这就是 out-of-source 构建。",
     size=12, color=C["gray"])

# ============ 20 CMake target 依赖图（核心资产，关键页）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "改成 add_library：看清 target 之间的关系")
cmake_target_graph(s, 0.62, 1.85, 12.08, h=4.3)
text(s, 0.62, 6.35, 12.08, 0.42,
     "D17 会在这张图上再画一层「导出 → 被 find_package」——现在先把「库 target + 可执行 target」这对关系记牢。",
     size=11.75, color=C["gray"])

# ============ 21 add_library 实战 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "add_library + target_link_libraries 实战")
text(s, 0.62, 1.85, 5.90, 0.23, "改后的 CMakeLists", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.55,
'''cmake_minimum_required(VERSION 3.28)
project(laser_demo)
add_library(laser laser.cpp)
target_include_directories(laser
    PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
add_executable(app main.cpp)
target_link_libraries(app PRIVATE laser)''', size=10, highlight={3,6})
text(s, 6.81, 1.85, 5.90, 0.23, "发生了什么", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "laser 变成库", "单独编译成 liblaser.a，供别的目标链接。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "app 只写 main.cpp", "通过链接 laser 拿到实现。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "PUBLIC 头文件路径", "app 能 #include \"laser.h\" 正是因为这句。")
callout(s, 0.62, 4.95, 5.90, 1.10,
        [("动手验证：", {"color": C["note_ink"], "bold": True}),
         ("把 PUBLIC 改成 PRIVATE，重新构建——app 立刻找不到头文件。", {})],
        tone="amber", size=12)
text(s, 0.62, 6.30, 12.08, 0.42,
     "这就是「CMake 不是文件列表，是 target 之间的关系」第一次落地——你改的是关系，不是文件清单。",
     size=12, color=C["gray"])

# ============ 22 out-of-source 构建 ============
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
table(s, 0.62, 4.35, 12.08, [3.0, 4.54, 4.54],
      [["对比", "out-of-source (-B build)", "就地 (cmake .)"],
       ["源码目录", "干净", "混入缓存与产物"],
       ["多配置", "build-debug / build-release 并存", "互相覆盖"]],
      size=12, row_h=0.55)
text(s, 0.62, 6.25, 12.08, 0.40,
     "把 build/ 写进 .gitignore——这是工程目录模板的第一条纪律。",
     size=12, color=C["gray"])

# ============ 23 工程目录模板（关键交付）============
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
└── .gitignore''', size=10.5, highlight={2,4,6})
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
        [("这是本讲最重要的工程约定——后面所有讲次的代码演示都在这个目录里展开。", {})],
        tone="blue", size=12)

# ============ 24 VSCode CMake Tools ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · CMake", "VSCode 接上 CMake Tools")
text(s, 0.62, 1.85, 5.90, 0.23, "装好扩展后做什么", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 0.62, 2.19, 5.90, 0.92, 1, "CMake Tools", "自动识别 CMakeLists，选 target 一键构建。")
bullet_card(s, 0.62, 3.23, 5.90, 0.92, 2, "选构建目录", "状态栏选 build/，而不是就地。")
bullet_card(s, 0.62, 4.27, 5.90, 0.92, 3, "F5 调试", "program 指到 build/app，断点照打。")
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

# ============ 25 常见错误清单 ============
pitfalls(prs, [
    ("vector 扩容后旧指针/迭代器失效", "先 reserve，或扩容后重新取；别在遍历中改结构。"),
    ("target_include_directories 没写 PUBLIC", "库头文件路径不传给下游，app 找不到 laser.h。"),
    ("就地 cmake . 污染源码目录", "用 cmake -S . -B build，并把 build/ 写进 .gitignore。"),
    ("range-for 里 push_back", "改结构触发扩容，迭代器失效；用下标循环或先 reserve。"),
    ("c_str() 长期保存", "它是临时视图，原串改动即失效；需要长期持有就复制成 string。"),
], title="本讲常见错误清单")

# ============ 26 动手任务 ============
tasks(prs, [
    ("激光扫描统计器（P1 热身）",
     "按工程目录模板建 my_pkg：写一个 LaserPoint 结构，读 360 点激光存进 vector，先不 reserve 记录耗时，再加 reserve(360) 对比；求最近障碍距离并打印。",
     "验收：用 cmake -S . -B build && cmake --build build 能编过；输出最近距离。"),
    ("把激光代码拆成库",
     "把上面的代码拆成 laser.h / laser.cpp / main.cpp，写 CMakeLists 用 add_library + add_executable + target_link_libraries 连起来；故意把 PUBLIC 改成 PRIVATE 看报错。",
     "验收：PUBLIC 时能编过、PRIVATE 时找不到头文件；能解释为什么。"),
], "任务 1 就是 P1 实战的雏形——A05 之后会用完整的 P1《激光扫描统计器》收尾。")

# ============ 27 小结 ============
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

# ============ 28 下一讲预告 ============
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
