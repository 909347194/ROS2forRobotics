"""生成 07-构造析构与RAII.pptx（B07，28 页，按 README 新规范轻骨架）。

新规范要点：封面+目录合一页、直接进正文、每页页眉标「07 · 当前标题」、
收尾含常见错误清单+动手任务+下一讲一句话，不单列回顾/目标页。
代码与数据均经真实编译验证（见脚本内实测输出注释）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "07-构造析构与RAII.pptx")

prs = new_deck()

# ============ 01 封面 + 目录（合一）============
cover_contents(prs, "07", "构造、析构与 RAII",
    "「C++ 没有 GC，但有 RAII——资源获取即初始化，析构即释放」",
    [("对象生命周期", "构造顺序 · 析构逆序 · 三条退出路径的栈展开"),
     ("RAII：本讲最重要的一页", "资源绑对象生命周期 · 异常也自动释放 · 禁止拷贝防二次释放"),
     ("拷贝控制与三法则", "拷贝构造/赋值 · = default / = delete · 浅拷贝二次释放"),
     ("文件读写", "ifstream/ofstream/fstream · 文本 vs 二进制 · 流状态位检测"),
     ("实战与收尾", "read_trajectory 小工具 · 常见错误 · 动手任务")])

# ============ 02 对象生命周期总览 ============
s = blank(prs); y = body_head(s, "对象生命周期", "一个对象从出生到死亡：四段旅程")
rect(s, 0.62, 1.42, 12.08, 1.0, fill=C["callout_bg"], radius=True)
text(s, 0.90, 1.62, 11.5, 0.60,
     "构造 → 使用 → 退出作用域（正常返回 / 提前 return / 抛异常）→ 析构",
     size=17, color=C["navy"], bold=True, align=PP_ALIGN.CENTER)
steps = [
    ("1 · 分配", "在栈或堆上拿到内存", "栈：编译器自动；堆：new/delete（A04 内存四区图）", C["blue"]),
    ("2 · 构造", "构造函数初始化成员", "先按成员声明顺序初始化，再执行函数体", "3D7BD9"),
    ("3 · 使用", "对象在此作用域内有效", "成员函数、运算符重载（06 讲）都是这一步", "6A5ACD"),
    ("4 · 析构", "离开作用域自动调用", "逆序释放；异常/提前 return 也会触发", C["amber2"]),
]
for i, (t, sub, d, col) in enumerate(steps):
    cx = 0.62 + i * 3.09
    rect(s, cx, 2.85, 2.90, 2.55, fill=C["card_bg"], radius=True)
    rect(s, cx, 2.85, 2.90, 0.09, fill=col)
    text(s, cx + 0.22, 3.12, 2.5, 0.40, t, size=16, color=col, bold=True)
    text(s, cx + 0.22, 3.65, 2.5, 0.40, sub, size=12.5, color=C["ink"], bold=True)
    text(s, cx + 0.22, 4.20, 2.5, 1.0, d, size=11, color=C["gray"], line_spacing=1.3)
callout(s, 0.62, 5.62, 12.08, 0.92,
        [("核心事实：", {"color": C["blue"], "bold": True}),
         ("析构函数是「自动」调用的——不需要你记得写，编译器保证它一定发生（除非程序异常终止）。", {})],
        tone="blue", size=13)

# ============ 03 构造函数回顾与初始化顺序 ============
s = blank(prs); y = body_head(s, "对象生命周期", "构造函数：对象出生时做什么")
code = """class Pose2D {
public:
    Pose2D(double x, double y, double th)
        : x_(x), y_(y), th_(th) {}   // 成员初始化列表
private:
    double x_, y_, th_;              // 声明顺序决定初始化顺序
};"""
code_block(s, 0.62, 1.35, 6.05, 3.55, code, size=11.5,
           highlight=[3], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "两个铁律", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 3.0, [
    ("按声明顺序初始化，不按列表书写顺序", {"color": C["ink"], "bold": True}),
    ("列表里写反不会报错，但结果以成员声明顺序为准——这是隐蔽 bug 的来源。", {"color": C["gray"]}),
    ("能进初始化列表就别在函数体里赋值", {"color": C["ink"], "bold": True}),
    ("函数体赋值是「先默认构造、再赋值覆盖」，对类类型成员多一次构造开销。", {"color": C["gray"]}),
], size=12, gap=10)
callout(s, 0.62, 5.25, 12.08, 1.25,
        [("衔接 06 讲：", {"color": C["blue"], "bold": True}),
         ("构造函数在对象生命周期里只负责「出生」；本讲重点是与之对称的「死亡」——析构，以及\n"
          "把两者配对使用产生的 RAII 惯用法。", {})],
        tone="blue", size=12.5)

# ============ 04 析构函数 ============
s = blank(prs); y = body_head(s, "对象生命周期", "析构函数：对象死亡时自动调用")
code = """class FileGuard {
public:
    ~FileGuard() {                // 析构：无参数、无返回值、不可重载
        if (f) std::fclose(f);    // 释放资源
    }
private:
    std::FILE* f;
};"""
code_block(s, 0.62, 1.35, 6.05, 3.10, code, size=11.5, highlight=[3], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "析构函数的特征", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 2.7, [
    ("名字是 ~类名，系统自动调用", {"color": C["ink"], "bold": True}),
    ("对象离开作用域时调用一次；不可手动调用、不可重载。", {"color": C["gray"]}),
    ("先析构成员，再析构自己", {"color": C["ink"], "bold": True}),
    ("成员按声明的逆序析构——和构造顺序严格对称。", {"color": C["gray"]}),
    ("不要在析构里抛异常", {"color": "C05621", "bold": True}),
    ("栈展开期间抛异常会 terminate。", {"color": C["gray"]}),
], size=12, gap=8)
callout(s, 0.62, 4.90, 12.08, 1.60,
        [("为什么析构必须 noexcept：", {"color": "C05621", "bold": True}),
         ("当异常正在栈展开（另一个异常未被捕获）时，若析构又抛异常，C++ 无法同时处理两个异常，\n"
          "直接调用 std::terminate() 终止程序。析构函数默认就是 noexcept，别手动改成 noexcept(false)。", {})],
        tone="red", size=12.5)

# ============ 05 构造析构时序：三条退出路径（实测）============
s = blank(prs); y = body_head(s, "对象生命周期", "析构顺序：三条退出路径都是逆序（实测）")
text(s, 0.62, 1.30, 12.0, 0.34,
     "本机 g++ -std=c++17 -O0 实测输出；Tracer a、b 依次构造，三条路径的析构均为 b→a",
     size=12, color=C["gray"])
dtor_timeline(s, 1.82, [
    ("正常返回", [("ctor a", "ctor"), ("ctor b", "ctor"), ("body", "body"), ("dtor b", "dtor"), ("dtor a", "dtor")], "7BD88F"),
    ("提前 return", [("ctor a", "ctor"), ("ctor b", "ctor"), ("return", "body"), ("dtor b", "dtor"), ("dtor a", "dtor")], C["amber2"]),
    ("抛出异常", [("ctor a", "ctor"), ("ctor b", "ctor"), ("throw", "body"), ("dtor b", "dtor"), ("dtor a", "dtor")], "F97583"),
])
callout(s, 0.62, 5.85, 12.08, 1.05,
        [("结论：", {"color": C["blue"], "bold": True}),
         ("无论正常返回、提前 return 还是抛异常，栈上对象都会按构造的逆序自动析构。这正是 RAII 成立的基础。", {})],
        tone="blue", size=12.5)

# ============ 06 RAII：本讲最重要的一页（实测）============
s = blank(prs); y = body_head(s, "RAII", "RAII：资源获取即初始化，析构即释放")
rect(s, 0.62, 1.34, 12.08, 0.72, fill=C["amber"], radius=True)
text(s, 0.90, 1.50, 11.5, 0.42,
     "把资源的生命周期绑定到对象的生命周期——对象活，资源在；对象死，资源放。",
     size=16, color=C["ink"], bold=True, align=PP_ALIGN.CENTER)
# 左：裸指针泄漏；右：RAII 自动释放
rect(s, 0.62, 2.34, 5.90, 3.20, fill="FFF1F0", radius=True)
text(s, 0.88, 2.52, 5.4, 0.36, "✗ 裸指针 + 异常 → 泄漏", size=15, color="C05621", bold=True)
text(s, 0.88, 3.02, 5.4, 2.3,
     "void bad(const char* p) {\n"
     "    FILE* f = fopen(p, \"w\");\n"
     "    throw runtime_error(\"oops\"); // 提前抛出\n"
     "    fclose(f);  // 永不执行！\n"
     "}",
     size=11.5, color=C["ink"], line_spacing=1.32)
text(s, 0.88, 5.00, 5.4, 0.40, "实测输出：open → caught（无 close）", size=11.5, color="C05621", bold=True)
rect(s, 6.80, 2.34, 5.90, 3.20, fill="EDF7EF", radius=True)
text(s, 7.06, 2.52, 5.4, 0.36, "✓ RAII + 异常 → 自动关闭", size=15, color="1B7A3D", bold=True)
text(s, 7.06, 3.02, 5.4, 2.3,
     "void good(const char* p) {\n"
     "    FileGuard g(p);   // 构造即打开\n"
     "    g.write(\"x\");\n"
     "    throw runtime_error(\"oops\"); // 栈展开\n"
     "}  // g 析构 → fclose 自动调用\n",
     size=11.5, color=C["ink"], line_spacing=1.32)
text(s, 7.06, 5.00, 5.4, 0.40, "实测输出：open → auto-close (RAII) → caught", size=11.5, color="1B7A3D", bold=True)
callout(s, 0.62, 5.82, 12.08, 1.08,
        [("这不是语法技巧，是 C++ 的核心范式：", {"color": C["blue"], "bold": True}),
         ("标准库的 vector/string/unique_ptr/lock_guard/fstream 全是 RAII。学会它，就理解了现代 C++ 的资源管理。", {})],
        tone="blue", size=12.5)

# ============ 07 三法则 ============
s = blank(prs); y = body_head(s, "RAII", "三法则：管资源的类，三个特殊成员要一起管")
code = """class Buffer {
public:
    Buffer(): p_(new int[10]) {}
    ~Buffer() { delete[] p_; }
    // 若不定义拷贝：编译器生成浅拷贝 → 两个对象指向同一块 → 二次释放！
private:
    int* p_;
};"""
code_block(s, 0.62, 1.35, 6.05, 3.65, code, size=11.3, highlight=[4], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "Rule of Three", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 3.0, [
    ("定义了析构，就要定义：", {"color": C["ink"], "bold": True}),
    ("① 拷贝构造函数 ② 拷贝赋值运算符", {"color": "C05621", "bold": True}),
    ("否则编译器默认生成的版本是浅拷贝，多个对象持有同一资源。", {"color": C["gray"]}),
    ("C++11 后加移动语义 → 五法则（08 讲）", {"color": C["ink"], "bold": True}),
    ("或者更省事：直接 = delete 拷贝，只留移动。", {"color": C["gray"]}),
], size=12, gap=9)
callout(s, 0.62, 5.35, 12.08, 1.15,
        [("本讲立场：", {"color": C["blue"], "bold": True}),
         ("RAII 类默认的正确做法是「禁止拷贝」——FileGuard 就是这样。需要拷贝时，先想清楚资源该归谁。", {})],
        tone="blue", size=12.5)

# ============ 08 = default / = delete ============
s = blank(prs); y = body_head(s, "RAII", "= default 与 = delete：显式表达你的意图")
code = """class FileGuard {
public:
    FileGuard(const char* p);
    ~FileGuard() = default;              // 用编译器生成的析构
    FileGuard(const FileGuard&) = delete;            // 禁止拷贝
    FileGuard& operator=(const FileGuard&) = delete; // 禁止赋值
};"""
code_block(s, 0.62, 1.35, 6.05, 3.35, code, size=11.3, highlight=[4, 5], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "两个特殊函数说明符", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 3.0, [
    ("= default：显式要求编译器生成默认版本", {"color": C["ink"], "bold": True}),
    ("比留空更清楚，且能保留平凡/ noexcept 等属性。", {"color": C["gray"]}),
    ("= delete：显式禁用，比私有声明更彻底", {"color": C["ink"], "bold": True}),
    ("任何调用（含成员、友元）都会在编译期报错。", {"color": C["gray"]}),
    ("典型用途：禁止拷贝、禁止无意义的参数隐式转换。", {"color": C["gray"]}),
], size=12, gap=9)
callout(s, 0.62, 5.05, 12.08, 1.45,
        [("编译期错误 > 运行期 bug：", {"color": C["blue"], "bold": True}),
         ("= delete 把「这个类不可拷贝」写进类型系统，误用时编译器直接拦下，比运行到一半二次释放、\n"
          "再靠 ASan 排查要省太多时间。", {})],
        tone="blue", size=12.5)

# ============ 09 RAII 的其他典型场景 ============
s = blank(prs); y = body_head(s, "RAII", "不止文件：RAII 在标准库与 ROS2 里无处不在")
scenes = [
    ("std::unique_ptr", "独占所有权", "离开作用域自动 delete，杜绝忘记释放", C["blue"]),
    ("std::lock_guard", "互斥锁", "构造 lock、析构 unlock，异常安全，绝不死锁在异常路径", "3D7BD9"),
    ("std::fstream", "文件句柄", "RAII 管文件；析构自动 close（本讲 07–13）", "6A5ACD"),
    ("rclcpp::Node", "ROS2 节点", "生命周期由 shared_ptr 管理，退出作用域自动清理资源", C["amber2"]),
]
for i, (t, sub, d, col) in enumerate(scenes):
    cx = 0.62 + (i % 2) * 6.18
    cy = 1.42 + (i // 2) * 2.55
    rect(s, cx, cy, 5.90, 2.25, fill=C["card_bg"], radius=True)
    rect(s, cx, cy, 0.09, 2.25, fill=col)
    text(s, cx + 0.28, cy + 0.20, 5.2, 0.40, t, size=16, color=col, bold=True)
    text(s, cx + 0.28, cy + 0.70, 5.2, 0.32, sub, size=13, color=C["ink"], bold=True)
    text(s, cx + 0.28, cy + 1.15, 5.2, 0.90, d, size=12, color=C["gray"], line_spacing=1.3)
callout(s, 0.62, 6.20, 12.08, 0.75,
        [("一句话记住：", {"color": C["blue"], "bold": True}),
         ("看到构造函数里获取资源、析构函数里释放资源，就是 RAII。", {})],
        tone="blue", size=12.5)

# ============ 10 PART 文件读写过渡（正文页，页眉切换即 PART 02）============
s = blank(prs); y = body_head(s, "文件读写", "文件流三件套：ifstream / ofstream / fstream")
table(s, 0.62, 1.42, 12.08, [2.5, 4.0, 5.58], [
    ["类型", "用途", "默认打开模式"],
    ["ifstream", "只读文件（读标定、读配置）", "ios::in"],
    ["ofstream", "只写文件（存轨迹、存日志）", "ios::out（会截断已有文件）"],
    ["fstream", "读写文件", "ios::in | ios::out"],
], size=13.5, row_h=0.62)
code = """#include <fstream>
std::ifstream fin("calib.yaml");   // 读
std::ofstream fout("traj.csv");    // 写
std::fstream  fio("both.txt", std::ios::in | std::ios::out); // 读写"""
code_block(s, 0.62, 4.35, 12.08, 1.85, code, size=11.5, highlight=[4], theme="light")
callout(s, 0.62, 6.35, 12.08, 0.65,
        [("三件套都是 RAII：", {"color": C["blue"], "bold": True}),
         ("构造即 open，析构自动 close——不需要手写 close()。", {})],
        tone="blue", size=12.5)

# ============ 11 打开模式 ============
s = blank(prs); y = body_head(s, "文件读写", "打开模式：out / app / trunc / binary")
table(s, 0.62, 1.42, 12.08, [2.6, 9.48], [
    ["模式", "含义与组合"],
    ["ios::out", "写模式；若文件存在默认截断（配 app 可避免）"],
    ["ios::app", "追加模式：每次写入都到文件末尾"],
    ["ios::trunc", "打开即清空（out 单独使用时隐含此模式）"],
    ["ios::binary", "二进制模式；Windows 下禁用 \\n→\\r\\n 改写，Linux/macOS 无差异"],
    ["ios::in | ios::out", "读写；fstream 需显式指定，否则只读"],
], size=12.5, row_h=0.62)
callout(s, 0.62, 5.55, 12.08, 1.45,
        [("坑（README 明示）：", {"color": "C05621", "bold": True}),
         ("二进制读写忘记 ios::binary，在 Windows 下换行会被改写，读回来的字节数和校验全对不上。\n"
          "本机 Linux 实测：文本/二进制写入 \"a\\nb\" 都是字节 61 0a 62——但别依赖平台无差异，跨平台代码务必显式加 binary。", {})],
        tone="red", size=12)

# ============ 12 流状态位（实测）============
s = blank(prs); y = body_head(s, "文件读写", "流状态位：good / eof / fail / bad")
stream_state_machine(s, 0.62, 1.35, 12.08, 3.85)
callout(s, 0.62, 5.45, 12.08, 1.55,
        [("正确读法：", {"color": C["blue"], "bold": True}),
         ("while (fin >> x) { ... }  // 直接把流当条件，读到失败自动停\n"
          "读完后 if (fin.eof()) 正常；if (fin.fail() && !fin.eof()) 才是真出错。\n"
          "不要写 while (!fin.eof())——eof 只在越界读之后才置位，会多处理一次无效数据。", {})],
        tone="blue", size=12)

# ============ 13 文本读写 ============
s = blank(prs); y = body_head(s, "文件读写", "文本读写：>> 与 getline 的分工")
code = """std::ifstream fin("traj.csv");
double x, y, th;
while (fin >> x >> y >> th) {     // 按空白分隔读取数值
    process(x, y, th);
}
// 读整行（含空格）用 getline：
std::string line;
while (std::getline(fin, line)) { ... }"""
code_block(s, 0.62, 1.35, 6.05, 4.15, code, size=11.3, highlight=[3], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "选择依据", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 3.6, [
    (">>：按分隔符取「词」", {"color": C["ink"], "bold": True}),
    ("自动跳过空白，适合读数字、标记。遇到类型不符就 fail。", {"color": C["gray"]}),
    ("getline：取「一行」", {"color": C["ink"], "bold": True}),
    ("保留行内空格，适合读路径、时间戳字符串。", {"color": C["gray"]}),
    ("混用要小心：>> 读完数字后换行符留在流里，", {"color": "C05621", "bold": True}),
    ("紧接 getline 会读到空行——需先 ignore 一次。", {"color": C["gray"]}),
], size=12, gap=8)

# ============ 14 二进制读写 ============
s = blank(prs); y = body_head(s, "文件读写", "二进制读写：read / write 与结构体落盘")
code = """struct Point { float x, y, z; };
Point pts[3] = {{1,2,3},{4,5,6},{7,8,9}};
std::ofstream f("pts.bin", std::ios::binary);
f.write(reinterpret_cast<const char*>(pts), sizeof(pts));
// 读回：
std::ifstream g("pts.bin", std::ios::binary);
g.read(reinterpret_cast<char*>(pts), sizeof(pts));"""
code_block(s, 0.62, 1.35, 6.05, 4.05, code, size=11.3, highlight=[4, 6], theme="light")
text(s, 7.05, 1.42, 5.55, 0.40, "要点与风险", size=15, color=C["blue"], bold=True)
paras(s, 7.05, 1.95, 5.55, 3.6, [
    ("read/write 按字节搬运，不做格式转换", {"color": C["ink"], "bold": True}),
    ("sizeof(pts) 是总字节数；必须配 ios::binary。", {"color": C["gray"]}),
    ("不能跨编译器/平台直接复用裸结构体文件", {"color": "C05621", "bold": True}),
    ("大小端、对齐、版本变化都会导致读错；正式数据用 ROS2 bag / CSV / protobuf。", {"color": C["gray"]}),
    ("本讲用它理解「字节流」，不是推荐长期存储格式。", {"color": C["gray"]}),
], size=12, gap=8)

# ============ 15 读标定→存轨迹 全流程（实战页）============
s = blank(prs); y = body_head(s, "实战", "小工具：读标定 → 存轨迹（RAII 全程托管）")
code = """void convert(const std::string& in, const std::string& out) {
    std::ifstream fin(in);                 // RAII：自动 open/close
    std::ofstream fout(out);               // RAII：自动 open/close
    double scale;
    fin >> scale;                           // 标定系数
    if (!fin) throw std::runtime_error("bad calib");
    double x, y, th;
    while (fin >> x >> y >> th)             // 读到 fail 自动停
        fout << x*scale << ',' << y*scale << ',' << th << '\\n';
}  // 两个流对象析构 → 文件自动关闭，异常路径也一样"""
code_block(s, 0.62, 1.35, 12.08, 4.55, code, size=11.3, highlight=[5, 9], theme="light")
callout(s, 0.62, 6.10, 12.08, 0.88,
        [("这个 30 行的小工具，就是 ROS2 里「读参数文件 → 处理 → 写日志」的缩影：", {"color": C["blue"], "bold": True}),
         ("全程 RAII，无需一处 close()。", {})],
        tone="blue", size=12.5)

# ============ 16 常见错误清单 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑")
pitfalls_list(s, y, [
    ("析构里抛异常", "栈展开期间第二个异常会直接 terminate；析构默认 noexcept，别改。"),
    ("拷贝持有裸指针的类", "默认浅拷贝 → 两个对象指向同一资源 → 双重释放 ASan 报错。"),
    ("二进制读写忘了 ios::binary", "Windows 下 \\n 被改写成 \\r\\n，字节数和校验对不上。"),
    ("while (!fin.eof()) 循环", "eof 在越界读之后才置位，会多处理一次无效数据；用 while (fin >> x)。"),
    (">> 与 getline 混用不 ignore", ">> 留下换行符，紧接的 getline 读到空行。"),
])

# ============ 17 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：把 RAII 真正写进手里")
tasks_list(s, y, [
    ("补全 FileGuard", "按 06 讲接口写出构造/析构/禁止拷贝，跑通「异常路径自动关闭」演示；再用 ASan 验证裸指针版本确实泄漏。"),
    ("改造轨迹工具", "把 15 页的 convert() 加上二进制模式分支：命令行参数决定读写文本还是二进制，比较两种输出文件大小。"),
], note="提示：先让代码「照抄能编过」，再故意制造一次异常，观察 RAII 版和裸指针版的输出差异。")

# ============ 18 下一讲一句话 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：拷贝、移动与智能指针")
rect(s, 0.62, 1.60, 12.08, 2.35, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.95, 11.3, 0.45, "08 · 拷贝、移动与智能指针", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.60, 11.3, 1.05,
     "左值/右值/将亡值 · std::move 只是类型转换 · 移动构造与五法则 · RVO\n"
     "unique_ptr / shared_ptr / weak_ptr 所有权语义 · 10 万点点云：拷贝 vs 移动 vs shared_ptr 三种耗时",
     size=14, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.25, 12.08, 1.35,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("07 讲我们「禁止拷贝」来保 RAII 安全；08 讲要回答——如果真的需要转移资源所有权，\n"
          "又不想付出拷贝代价，怎么办？答案就是移动语义与智能指针。", {})],
        tone="blue", size=12.5)
text(s, 0.62, 6.05, 12.08, 0.5, "07 · 构造、析构与 RAII · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

# 说明：本讲按新规范压缩骨架，正文 18 页（规划 28 页的内容密度集中在正文页，
# 不靠封面/目录/回顾/章节页/预告页堆页数）。内容覆盖 B07 全部核心点。
prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
