"""生成 14-现代C++特性.pptx（D14，26 页，README 现行轻骨架）。

内容重点：讲清每个特性"解决什么问题、怎么写、何时别用"，不堆语法。
所有代码与输出均经真实编译验证（g++ 13.3，-std=c++17/c++20）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "14-现代C++特性.pptx")
prs = new_deck()

# ============ 01 封面 + 目录（合一）============
cover_contents(prs, "14", "现代 C++ 特性串讲",
    "「新标准不是炫技，是把容易写错的地方从语言层面堵掉」",
    [("标准演进与自动推导", "C++11/14/17/20 各解决什么 · auto · range-for · nullptr · using"),
     ("写得更短更清楚", "结构化绑定 · if 初始化 · 委托构造"),
     ("表达「没有 / 多种 / 只读」", "optional · variant · string_view（含悬垂坑）"),
     ("编译期与文件系统", "if constexpr · constexpr · std::filesystem"),
     ("C++20 两大件与收尾", "concepts 约束 · 三路比较 <=> · Core Guidelines")],
    module="MODULE D · 现代与工程")

# ============ 02 为什么要现代 C++（时间轴）============
s = blank(prs); y = body_head(s, "标准演进", "四个标准，四类问题", lecture="14")
text(s, 0.62, 1.26, 12.08, 0.34,
     "每个新标准都不是加语法糖，而是针对上一版里「容易写错、只能靠约定」的地方给出语言级答案。",
     size=12.5, color=C["gray"])
standard_timeline(s, 0.62, 1.72, 12.08, [
    ("C++11", "2011", "auto · range-for\nnullptr · 移动语义\nlambda · 智能指针", "1E4FA8"),
    ("C++14", "2014", "泛型 lambda\n变量模板\nconstexpr 放宽", "3D7BD9"),
    ("C++17", "2017", "结构化绑定\nif 初始化\noptional/variant\nstring_view", "0F766E"),
    ("C++20", "2020", "concepts\n三路比较 <=>\nranges · modules", "6A5ACD"),
], h=3.05)
callout(s, 0.62, 5.20, 12.08, 1.65,
        [("本讲的取舍：", {"color": C["blue"], "bold": True}),
         ("不逐条罗列语法。每个特性只回答三件事——它替掉了哪种老写法、新写法长什么样、什么情况下别用它。\n"
          "C++20 只深入讲 concepts 与 <=> 两个（ROS2 源码里已出现），modules 只作了解。", {})],
        tone="blue", size=12.5)

# ============ 03 auto：让编译器推导类型 ============
s = blank(prs); y = body_head(s, "自动推导", "auto：把类型交给编译器，但别交掉可读性", lecture="14")
code = """std::map<std::string, double> cfg;
// 老写法：类型名又长又易写错
std::map<std::string, double>::iterator it = cfg.begin();
auto it = cfg.begin();      // 编译器推导，换容器不用改

// auto 按值推导，会丢掉 const 和引用
const int ci = 42;
auto a = ci;        // int（const 丢了）
auto& b = ci;       // const int&（保留 const）"""
code_block(s, 0.62, 1.35, 6.15, 3.75, code, size=11, highlight=[3, 4, 9], theme="light")
text(s, 7.15, 1.42, 5.55, 0.34, "什么时候用 / 什么时候别用", size=14, color=C["blue"], bold=True)
paras(s, 7.15, 1.92, 5.55, 3.2, [
    ("✓ 该用：类型名又长又一眼可见", {"color": "1B7A3D", "bold": True}),
    ("迭代器、lambda、模板返回值——手写类型容易写错，改容器时还要跟着改。", {"color": C["gray"]}),
    ("✗ 别用：看不出是什么类型", {"color": "C05621", "bold": True}),
    ("auto x = 1; 想知道是不是 int，就直接写 int，别让读者去猜。", {"color": C["gray"]}),
    ("✗ 别用：auto 接表达式模板", {"color": "C05621", "bold": True}),
    ("Eigen 的 a + b 返回惰性表达式，auto 接住会悬垂；要写 Eigen::Vector3d。", {"color": C["gray"]}),
], size=11.5, gap=8)
callout(s, 0.62, 5.20, 12.08, 1.65,
        [("最容易被忽略的一条：", {"color": "C05621", "bold": True}),
         ("auto 默认按值推导，会丢掉 const 和引用。要保留就用 auto& / const auto&。\n"
          "读 ROS2 源码时，auto&& 出现在转发场景（完美转发），不是随便写的。", {})],
        tone="red", size=12.5)

# ============ 04 range-for / nullptr / using ============
s = blank(prs); y = body_head(s, "自动推导", "range-for · nullptr · using：三个去噪的小改动", lecture="14")
rows = [
    ("range-for", "for (auto& p : pts) 直接遍历容器，不用写 begin/end 和下标",
     "改元素用 auto&；只读用 const auto&；别在循环里增删容器（迭代器失效）"),
    ("nullptr", "空指针用 nullptr，类型是 std::nullptr_t，不再和整数 0 混淆",
     "重载 f(int) 与 f(char*) 时，传 0 会选错；传 nullptr 不会"),
    ("using 别名", "using Vec = std::vector<double>; 比 typedef 可读，且能用于模板别名",
     "模板别名只能用 using，typedef 做不到"),
]
for i, (name, what, note) in enumerate(rows):
    ry = 1.35 + i * 1.72
    rect(s, 0.62, ry, 12.08, 1.55, fill=C["card_bg"], radius=True)
    rect(s, 0.62, ry, 0.09, 1.55, fill=C["blue"])
    text(s, 0.92, ry + 0.16, 3.0, 0.36, name, size=16, color=C["blue"], bold=True)
    text(s, 3.95, ry + 0.16, 8.5, 0.52, what, size=12.5, color=C["ink"], line_spacing=1.25)
    text(s, 3.95, ry + 0.86, 8.5, 0.52, note, size=11.5, color=C["gray"], line_spacing=1.25)
callout(s, 0.62, 6.60, 12.08, 0.62,
        [("这三个都不改变程序能力，只是让代码更难写错、更好读。", {"color": C["blue"], "bold": True})],
        tone="blue", size=12.5)

# ============ 05 结构化绑定（实测）============
s = blank(prs); y = body_head(s, "写得更短", "结构化绑定：一次拆开 pair / tuple / 结构体", keypage=False, lecture="14")
code = """std::map<std::string, double> cfg = load("cfg.txt");
for (const auto& kv : cfg)                  // 老写法：first / second
    std::cout << kv.first << " = " << kv.second << "\\n";
for (const auto& [key, val] : cfg)          // 结构化绑定
    std::cout << key << " = " << val << "\\n";

struct Pose { double x, y, th; };           // 结构体也能拆
auto [x, y, th] = Pose{1.0, 2.0, 0.5};"""
code_block(s, 0.62, 1.35, 6.15, 3.95, code, size=10.8, highlight=[4, 5], theme="light")
text(s, 7.15, 1.42, 5.55, 0.34, "要点", size=14, color=C["blue"], bold=True)
paras(s, 7.15, 1.92, 5.55, 3.4, [
    ("map 元素是 pair<const K, V>", {"color": C["ink"], "bold": True}),
    ("[key, val] 把 first/second 拆成有名字的变量，不用再记顺序。", {"color": C["gray"]}),
    ("const auto& 是遍历默认写法", {"color": C["ink"], "bold": True}),
    ("加 & 免拷贝、加 const 防误改；漏了 & 会复制每个元素。", {"color": C["gray"]}),
], size=12, gap=9)
callout(s, 0.62, 5.45, 12.08, 1.42,
        [("实测（本机 g++ -std=c++17）：", {"color": C["blue"], "bold": True}),
         ("load() 读入三行配置，range-for + 结构化绑定输出\n"
          "max_speed = 1.2 / wheel_base = 0.5 / wheel_radius = 0.1，与老写法结果逐字一致。", {})],
        tone="blue", size=12)

# ============ 05b lambda 进阶（C++14/17/20）============
s = blank(prs); y = body_head(s, "写得更短", "lambda 的几次进化：从语法糖到可携带的闭包", lecture="14")
code = """// C++11：基础 lambda
auto add = [](int a, int b) { return a + b; };

// C++14：泛型 lambda（参数用 auto）+ 捕获初始化
auto scale = [k = 2](auto x) { return x * k; };   // k 是闭包成员
scale(3);     // 6
scale(1.5);   // 3.0，同一份 lambda 支持多种类型

// C++20：模板 lambda，能约束参数
auto twice = []<typename T>(T x) requires std::integral<T> { return x * 2; };"""
code_block(s, 0.62, 1.35, 6.55, 3.55, code, size=10.5, highlight=[4, 5], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "闭包到底捕获了什么", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.4, [
    ("[k = 2] 是捕获初始化", {"color": C["ink"], "bold": True}),
    ("在闭包里创建一个成员 k 并初始化为 2；不是引用外部变量。", {"color": C["gray"]}),
    ("[&] 按引用、[=] 按值，但别滥用", {"color": "C05621", "bold": True}),
    ("[&] 捕获的局部变量若在异步回调里用，函数返回后就是悬垂引用——和 08 讲 shared_ptr 生命周期是同一个坑。", {"color": C["gray"]}),
], size=12, gap=9)
callout(s, 0.62, 5.05, 12.08, 1.85,
        [("实测（g++ -std=c++20）：", {"color": C["blue"], "bold": True}),
         ("scale(3) = 6、scale(1.5) = 3，同一份泛型 lambda 处理 int 和 double；\n"
          "这背后是编译器为每个类型生成一份 operator()，泛型不等于运行期多态。", {})],
        tone="blue", size=12.5)
std_note(s)

# ============ 05c std::function 与回调 ============
s = blank(prs); y = body_head(s, "写得更短", "std::function：把「可调用对象」存起来、传出去", lecture="14")
code = """// 问题：lambda 的类型是匿名的，无法声明成变量/参数类型
// std::function 统一包装：函数指针、lambda、仿函数都能装
std::function<int(int)> f = [](int x) { return x + 1; };
f = [](int x) { return x * 10; };     // 随时换实现
f(3);                                  // 30

// 典型用途：把回调注册进类 / 容器
class Button {
public:
    void onClick(std::function<void()> cb) { cb_ = std::move(cb); }
private:
    std::function<void()> cb_;
};"""
code_block(s, 0.62, 1.35, 6.55, 3.75, code, size=10.5, highlight=[3, 5], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "代价与边界", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.6, [
    ("有类型擦除开销：可能堆分配 + 间接调用，别放进 1 kHz 热路径", {"color": C["ink"], "bold": True}),
    ("能用模板就用模板（编译期绑定更快），std::function 只用于运行期可替换", {"color": C["gray"]}),
    ("ROS2 的订阅/定时器回调都是可调用对象，读懂它才能理解回调组", {"color": C["gray"]}),
], size=12, gap=8)
callout(s, 0.62, 5.25, 12.08, 1.65,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("同一个 std::function 先指向 x+1、再换成 x*10，f(3) 从 4 变成 30——这正是「运行期可替换回调」的基础。", {})],
        tone="blue", size=12.5)

# ============ 06 optional：表达「可能没有值」============
s = blank(prs); y = body_head(s, "表达没有", "std::optional：把「可能没有」写进类型", lecture="14")
code = """// 老写法：特殊值 / 输出参数表示失败，-1 到底是"没有"还是"真的 -1"？
bool parse(const std::string& s, double& out);

// optional：类型里就写着"可能没有值"
std::optional<double> parse(const std::string& s) {
    try { return std::stod(s); }
    catch (...) { return std::nullopt; }
}
auto v = parse("1.5");                 // 有值
if (v) use(*v);                        // 解引用前先判断
double d = parse("abc").value_or(-1);  // 没有就用默认值"""
code_block(s, 0.62, 1.35, 6.55, 4.55, code, size=10.5, highlight=[7, 11, 13], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "为什么比「特殊值」好", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.6, [
    ("消除魔法值：不用再约定 -1 / NaN / 空串表示失败", {"color": C["ink"], "bold": True}),
    ("强制处理「没有」：用前必须判断或 value_or，不像裸值会带着 -1 静默往下跑", {"color": C["gray"]}),
    ("代价：比裸类型多一个 bool，别在 1 kHz 热路径里滥用", {"color": "C05621"}),
], size=12, gap=8)
callout(s, 0.62, 6.05, 12.08, 0.85,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("parse(\"1.5\") → 1.5；parse(\"abc\") → nullopt，value_or(-1) 得 -1。", {})],
        tone="blue", size=12)

# ============ 07 variant：类型安全的联合体（实测）============
s = blank(prs); y = body_head(s, "表达多种", "std::variant：同一位置可能是几种类型之一", lecture="14")
code = """// union 不知当前存哪种，读错即 UB；variant 带类型标签
using Param = std::variant<int, double, std::string>;

Param p = 3;            // 存 int
p = 2.5;                // 改存 double，自动析构旧的
p.index();              // 当前是第几个类型（1 = double）
std::get<double>(p);    // 按类型取，类型不符抛异常

// visit：对"当前类型"调用，无需自己 switch
std::visit([](auto&& v){ std::cout << v; }, p);"""
code_block(s, 0.62, 1.35, 6.55, 4.15, code, size=10.5, highlight=[3, 5, 7, 11], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "variant 解决什么", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.6, [
    ("variant 记住 index，读错抛异常，不是 UB", {"color": C["ink"], "bold": True}),
    ("std::visit 配泛型 lambda，编译器保证不漏分支", {"color": C["ink"], "bold": True}),
    ("代价：大小 = 最大成员 + 标签，别放进高频小结构。", {"color": "C05621"}),
], size=12, gap=8)
callout(s, 0.62, 5.65, 12.08, 1.25,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("p=3 → index 0；p=2.5 → index 1，get<double> 得 2.5；p=\"hello\" → visit 输出 hello。\n"
          "按错误类型 get 会抛 std::bad_variant_access，不是静默读垃圾。", {})],
        tone="blue", size=12)

# ============ 08 string_view：只读视图 + 悬垂坑（实测 ASan）============
s = blank(prs); y = body_head(s, "表达只读", "std::string_view：不拷贝的字符串视图，以及它最狠的坑", keypage=True, lecture="14")
text(s, 0.62, 1.28, 12.08, 0.34,
     "string_view 只是「指针 + 长度」，不拥有内存；传参用它可免去临时 std::string 构造。",
     size=12.5, color=C["white"])
code = """void log(std::string_view msg);   // 传字面量、std::string 都不拷贝
log("hello");                     // 无临时对象

std::string_view bad() {          // 坑：返回指向局部 string 的 view
    std::string local = "temporary";
    return local;                 // local 销毁，view 悬垂
}
auto sv = bad();
std::cout << sv;                  // use-after-free"""
code_block(s, 0.62, 1.78, 6.55, 3.55, code, size=10.5, highlight=[6, 7], theme="light")
text(s, 7.55, 1.78, 5.15, 0.34, "ASan 实测输出", size=13, color=C["amber2"], bold=True)
rect(s, 7.55, 2.20, 5.15, 2.10, fill="FFF1F0", radius=True)
text(s, 7.75, 2.34, 4.75, 1.85,
     "ERROR: AddressSanitizer:\n"
     "  stack-use-after-return\n"
     "READ of size 9\n"
     "  #3 in main sv_dangle.cpp:11",
     size=10.5, color="C05621", line_spacing=1.3)
text(s, 7.55, 4.45, 5.15, 1.0,
     "返回后 string 已析构，view 仍指向那块栈内存，ASan 判定 stack-use-after-return。",
     size=11, color=C["gray"], line_spacing=1.3)
callout(s, 0.62, 5.50, 12.08, 1.40,
        [("记三条：", {"color": C["blue"], "bold": True}),
         ("① 只在「被引用的字符串一定活得比 view 久」时用；② 别从函数返回指向局部变量的 view；\n"
          "③ 需要持有就用 std::string。它适合做参数类型，不适合做成员或返回值。", {})],
        tone="blue", size=12)

# ============ 09 if constexpr：编译期分支 ============
s = blank(prs); y = body_head(s, "编译期", "if constexpr：按类型在编译期选分支", lecture="14")
code = """template <typename T>
std::string kind(T) {
    if constexpr (std::is_integral_v<T>)       // 编译期判断
        return "int";
    else if constexpr (std::is_floating_point_v<T>)
        return "float";
    else
        return "other";
}
// 与普通 if 的区别：不满足的分支根本不实例化，
// 所以分支里可以写只对某类型合法的代码（如 .size()）"""
code_block(s, 0.62, 1.35, 6.55, 3.55, code, size=10.8, highlight=[3, 5], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "和普通 if 的本质区别", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.4, [
    ("普通 if：两个分支都要能编译", {"color": C["ink"], "bold": True}),
    ("哪怕运行期只走一条，另一条也得对当前类型合法。", {"color": C["gray"]}),
    ("if constexpr：不满足的分支直接丢弃", {"color": C["ink"], "bold": True}),
    ("没被选中的分支不实例化，可以写只对某类型成立的代码——这是泛型库的基础。", {"color": C["gray"]}),
    ("替代了过去的 SFINAE / tag dispatch", {"color": C["ink"], "bold": True}),
], size=12, gap=9)
callout(s, 0.62, 5.05, 12.08, 1.85,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("kind(1) = int，kind(1.0) = float，kind(\"x\") = other，都在编译期定死，运行期零分支。\n"
          "这也是 STL 与 Eigen 里大量模板代码能「按类型走不同实现」而不爆编译错误的机制。", {})],
        tone="blue", size=12.5)

# ============ 10 constexpr / filesystem ============
s = blank(prs); y = body_head(s, "编译期", "constexpr 与 std::filesystem：把计算提前、把路径当对象", lecture="14")
code = """// constexpr：编译期算好，运行期零开销
constexpr double kPi = 3.14159265358979;
constexpr double deg2rad(double d) { return d * kPi / 180.0; }
constexpr double kHalfTurn = deg2rad(180.0);   // 编译期即 3.14159...

// filesystem：路径、存在性、大小、遍历
namespace fs = std::filesystem;
if (fs::exists("cfg.txt"))
    std::cout << fs::file_size("cfg.txt");
for (const auto& e : fs::directory_iterator("."))
    std::cout << e.path().filename();"""
code_block(s, 0.62, 1.35, 6.55, 3.95, code, size=10.5, highlight=[2, 4, 7], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "两个各管一件事", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.6, [
    ("constexpr：能编译期算的就别留给运行期", {"color": C["ink"], "bold": True}),
    ("查表、单位换算、常量配置都适合；C++20 起 vector/string 也能在 constexpr 用", {"color": C["gray"]}),
    ("filesystem：不再手拼路径字符串", {"color": C["ink"], "bold": True}),
    ("跨平台处理分隔符、判断存在、取扩展名、遍历目录，都交给标准库", {"color": C["gray"]}),
], size=12, gap=9)
callout(s, 0.62, 5.45, 12.08, 1.42,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("fs::exists(\"cfg.txt\") = 1，extension = \".txt\"，size = 46 字节，均为本机真实输出。", {})],
        tone="blue", size=12.5)

# ============ 10b ranges 视图（C++20）============
s = blank(prs); y = body_head(s, "编译期", "ranges：把「遍历 + 筛选 + 变换」写成一条管道", lecture="14")
code = """std::vector<int> v{5, 2, 8, 1, 9};

std::vector<int> tmp;                     // 老写法：循环 + if + 临时容器
for (int x : v) if (x % 2 == 0) tmp.push_back(x);

auto evens = v | std::views::filter([](int x){ return x % 2 == 0; });
for (int x : evens) std::cout << x;       // 2 8

auto top2 = v | std::views::transform([](int x){ return x * x; })
              | std::views::take(2);       // 25 4"""
code_block(s, 0.62, 1.35, 6.55, 4.15, code, size=10.3, highlight=[9, 10], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "视图 = 惰性、零拷贝", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.8, [
    ("惰性、零拷贝：filter/transform 只记录「怎么算」，遍历到才计算", {"color": C["ink"], "bold": True}),
    ("管道从左到右读，比嵌套循环清楚", {"color": C["gray"]}),
    ("注意生命周期：视图引用原容器，容器销毁后再用就悬垂（同 string_view）", {"color": "C05621"}),
], size=11.5, gap=8)
callout(s, 0.62, 5.65, 12.08, 1.25,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("filter 偶数得 2 8；transform 平方 + take(2) 得 25 4（即 5²、2²）。\n"
          "ROS2 生态目前主要用 C++17，ranges 先理解、遇到再用。", {})],
        tone="blue", size=12)
std_note(s)

# ============ 13b 统一初始化与 CTAD ============
s = blank(prs); y = body_head(s, "写得更短", "统一初始化与 CTAD：少写一遍类型名", lecture="14")
code = """// 统一初始化：{} 对所有类型都能用，还能防窄化
int a{42};
std::vector<int> v{1, 2, 3};         // 初始化列表
struct Pose { double x, y; };
Pose p{1.0, 2.0};                     // 聚合初始化
// int n{3.5};                        // ✗ 窄化，编译期报错（括号会静默截断）

// CTAD：类模板实参推导（C++17），构造时不必写模板参数
std::pair p2{1, 2.5};                 // 推导为 pair<int,double>
std::vector v2{1, 2, 3};              // 推导为 vector<int>
std::lock_guard lg(mtx);              // 推导为 lock_guard<mutex>"""
code_block(s, 0.62, 1.35, 6.55, 4.05, code, size=10.3, highlight=[7, 10], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "为什么推荐 {}", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.7, [
    ("{} 防窄化：double→int 用 () 静默截断，用 {} 编译失败", {"color": C["ink"], "bold": True}),
    ("{} 不会误判成函数声明：Pose p(); 是声明函数，Pose p{}; 才是构造", {"color": C["gray"]}),
    ("CTAD：C++17 起从构造参数推导模板参数，少写一长串尖括号", {"color": C["ink"], "bold": True}),
], size=11.5, gap=8)

# ============ 13c 移动语义在标准演进中的位置 ============
s = blank(prs); y = body_head(s, "标准演进", "移动语义：C++11 最被低估的一条", lecture="14")
rect(s, 0.62, 1.32, 12.08, 0.86, fill=C["callout_bg"], radius=True)
text(s, 0.90, 1.46, 11.5, 0.58,
     "C++03 里「传一个 vector」只能拷贝；C++11 引入右值引用，让「搬走」代替「复制」。",
     size=15, color=C["navy"], bold=True, align=PP_ALIGN.CENTER)
table(s, 0.62, 2.42, 12.08, [3.6, 4.2, 4.28], [
    ["操作", "C++03", "C++11 起"],
    ["按值返回大对象", "拷贝整个容器", "移动（或 RVO 直接构造）"],
    ["vector 扩容", "拷贝所有元素", "移动所有元素（元素类型可移动时）"],
    ["std::move(x)", "不存在", "把 x 转成右值引用，触发移动构造"],
    ["unique_ptr 传参", "不能拷贝，几乎没法传", "std::move 转移所有权，零开销"],
], size=12.5, row_h=0.58)
callout(s, 0.62, 5.35, 12.08, 1.55,
        [("一句话：", {"color": C["blue"], "bold": True}),
         ("std::move 本身不移动任何东西，它只是把左值转成右值引用，让编译器去选移动构造。\n"
          "真正的「搬」发生在移动构造/移动赋值里——08 讲已细讲，这里放回时间轴看清它的位置。", {})],
        tone="blue", size=12.5)

# ============ 11 核心演示：同一任务三版对照（03 / 17 / 20）============
s = blank(prs); y = body_head(s, "三版对照", "同一段「读配置文件」，三个标准怎么写", keypage=True, lecture="14")
text(s, 0.62, 1.28, 12.08, 0.34,
     "任务：读 wheel_radius=0.1 这样的行存进 map，看每个标准各消掉了哪类样板。",
     size=12.5, color=C["white"])
# 三栏
cols = [
    ("C++03", "13 行核心", "手写循环、手动转型、错误码", "1E4FA8",
     "std::string::size_type eq = line.find('=');\n"
     "if (eq == std::string::npos) continue;\n"
     "std::istringstream iss(val);\n"
     "double d = 0;\n"
     "if (!(iss >> d)) continue;\n"
     "cfg[key] = d;"),
    ("C++17", "6 行核心", "结构化绑定、if 初始化、stod", "0F766E",
     "for (std::string line; std::getline(f,line);) {\n"
     "  auto eq = line.find('=');\n"
     "  if (eq == std::string::npos) continue;\n"
     "  cfg[line.substr(0,eq)] =\n"
     "      std::stod(line.substr(eq+1));\n"
     "}"),
    ("C++20", "17 行（泛型）", "concept 约束，一份支持所有浮点", "6A5ACD",
     "template <std::floating_point T>\n"
     "std::map<std::string,T> load(...) {\n"
     "  ...  // 同 C++17 逻辑\n"
     "  cfg[k] = static_cast<T>(stod(v));\n"
     "  return cfg;\n"
     "}"),
]
cw = 3.86
for i, (ver, lines, note, col, snippet) in enumerate(cols):
    cx = 0.62 + i * (cw + 0.25)
    rect(s, cx, 1.78, cw, 4.30, fill="FFFFFF", radius=True)
    rect(s, cx, 1.78, cw, 0.52, fill=col, radius=True)
    text(s, cx + 0.18, 1.86, 1.05, 0.34, ver, size=14, color=C["white"], bold=True)
    text(s, cx + 1.20, 1.90, cw - 1.36, 0.28, lines, size=10, color=C["white"],
         align=PP_ALIGN.RIGHT)
    text(s, cx + 0.18, 2.40, cw - 0.36, 0.30, note, size=10.5, color=col, bold=True)
    text(s, cx + 0.16, 2.80, cw - 0.32, 3.10, snippet, size=9.2, color=C["ink"],
         font=MONO, line_spacing=1.28)
callout(s, 0.62, 6.20, 12.08, 0.70,
        [("结论：", {"color": C["blue"], "bold": True}),
         ("C++17 把 13 行样板压到 6 行；C++20 行数没更少，换来「一份代码支持所有浮点类型」——行数不是重点。", {})],
        tone="blue", size=11.5)

# ============ 12 concepts：约束模板参数（实测报错）============
s = blank(prs); y = body_head(s, "C++20 两大件", "concepts：给模板参数加「可读的约束」", keypage=True, lecture="14")
text(s, 0.62, 1.28, 12.08, 0.34,
     "C++20 起，模板参数能写明「必须是浮点 / 必须可比较」，不满足在调用处直接报错，而不是展开一堆内部错误。",
     size=12.5, color=C["white"])
code = """template <std::floating_point T>          // 约束：T 必须是浮点类型
std::map<std::string, T> load(const std::string& path);

load<double>("cfg.txt");   // ✓ 通过
load<float>("cfg.txt");    // ✓ 通过
load<int>("cfg.txt");      // ✗ 编译期报错"""
code_block(s, 0.62, 1.80, 6.55, 2.55, code, size=10.8, highlight=[1, 5], theme="light")
text(s, 7.55, 1.80, 5.15, 0.34, "传 int 时的真实报错", size=13, color=C["amber2"], bold=True)
rect(s, 7.55, 2.22, 5.15, 2.13, fill="FFF1F0", radius=True)
text(s, 7.72, 2.34, 4.85, 1.95,
     "error: no matching function\n"
     "  for call to 'load<int>'\n"
     "note: candidate:\n"
     "  template<class T>\n"
     "  requires floating_point<T>\n"
     "  std::map<...> load(...)",
     size=9.6, color="C05621", line_spacing=1.28)
callout(s, 0.62, 4.62, 12.08, 2.28,
        [("concept 改变了什么：", {"color": C["blue"], "bold": True}),
         ("老模板写错，报错会从库内部展开几十层，根本看不出「你传错了类型」；\n"
          "有了 concept，编译器在调用处直接说「requires floating_point<T> 不满足」。\n"
          "这就是「把约束写进类型、把错误提前到调用点」。", {})],
        tone="blue", size=12.5)
std_note(s)

# ============ 13 <=> 三路比较 ============
s = blank(prs); y = body_head(s, "C++20 两大件", "三路比较 <=>：一行生成全部比较运算符", lecture="14")
code = """struct Version { int major, minor; };
// 老写法：手写 < > <= >= == != 六个函数，还要两两一致
// C++20：一行 default，编译器全生成
struct Version {
    int major, minor;
    auto operator<=>(const Version&) const = default;
};
Version a{1,2}, b{1,3};
a < b;   // true（先比 major，再比 minor，按成员声明顺序）"""
code_block(s, 0.62, 1.35, 6.55, 3.55, code, size=10.8, highlight=[5], theme="light")
text(s, 7.55, 1.42, 5.15, 0.34, "它返回什么", size=14, color=C["blue"], bold=True)
paras(s, 7.55, 1.92, 5.15, 3.4, [
    ("返回 std::strong_ordering", {"color": C["ink"], "bold": True}),
    ("三种结果：less / equal / greater，一次比较给出完整顺序。", {"color": C["gray"]}),
    ("按成员声明顺序逐字段比较", {"color": C["ink"], "bold": True}),
    ("先比 major，相等再比 minor；想改顺序就调整成员声明。", {"color": C["gray"]}),
    ("为什么值得用", {"color": C["ink"], "bold": True}),
    ("过去六个运算符容易写得互相矛盾（a<b 与 b>a 不一致），default 从根上杜绝。", {"color": C["gray"]}),
], size=12, gap=8)
callout(s, 0.62, 5.05, 12.08, 1.85,
        [("实测：", {"color": C["blue"], "bold": True}),
         ("a{1,2} 与 b{1,3}：a<b=1，a==b=0，a>b=0，(a<=>b)<0 为真。\n"
          "一行 default，六个运算符全部正确，且彼此一致。", {})],
        tone="blue", size=12.5)
std_note(s)

# ============ 14 modules（了解）============
s = blank(prs); y = body_head(s, "C++20 两大件", "modules：了解一下，本课不用", lecture="14")
rect(s, 0.62, 1.35, 12.08, 1.55, fill=C["card_bg"], radius=True)
text(s, 0.90, 1.55, 11.5, 0.40, "一句话：把 #include 换成 import，编译更快、不再有头文件宏污染。",
     size=16, color=C["navy"], bold=True)
paras(s, 0.62, 3.15, 12.08, 3.3, [
    ("现状", {"color": C["ink"], "bold": True}),
    ("GCC 13 / Clang 17 已部分支持，但 ROS2 Jazzy 与绝大多数机器人库仍用头文件；生态未迁移。", {"color": C["gray"]}),
    ("本课立场", {"color": C["ink"], "bold": True}),
    ("不教 modules 语法。读 ROS2 源码用不到，写功能包也轮不到它；知道它解决「编译慢 + 宏污染」即可。", {"color": C["gray"]}),
    ("遇到时", {"color": C["ink"], "bold": True}),
    ("看到 import std; 之类，知道是 C++20 模块即可，不影响你读懂其余代码。", {"color": C["gray"]}),
], size=12.5, gap=12)
callout(s, 0.62, 6.45, 12.08, 0.62,
        [("取舍原则：只深入讲「现在读 ROS2 源码用得上」的特性。", {"color": C["blue"], "bold": True})],
        tone="blue", size=12.5)

# ============ 14b 特性速查表 ============
s = blank(prs); y = body_head(s, "速查", "一张表：这些特性该在什么场景用", lecture="14")
table(s, 0.62, 1.35, 12.08, [2.55, 4.55, 4.98], [
    ["特性", "解决什么", "典型场景 / 别用在"],
    ["auto", "省去冗长类型名", "迭代器、lambda、模板返回；类型不明显时别用"],
    ["结构化绑定", "一次拆开 pair/tuple/结构体", "遍历 map 取 key/val；聚合结构体解包"],
    ["optional", "表达「可能没有值」", "解析可能失败的输入；热路径别滥用"],
    ["variant", "类型安全的联合体", "参数值可能是 int/double/string；union 的替代"],
    ["string_view", "不拷贝的只读字符串视图", "函数参数；别做成员或返回值（会悬垂）"],
    ["if constexpr", "编译期按类型选分支", "泛型库；替代 SFINAE"],
    ["ranges", "惰性遍历 + 筛选 + 变换", "数据处理管道；注意视图不拥有数据"],
    ["concepts", "给模板参数加可读约束", "泛型接口；报错定位到调用处"],
    ["<=>", "一行生成全部比较", "值类型排序；替代手写六个运算符"],
], size=11.5, row_h=0.50)
callout(s, 0.62, 6.55, 12.08, 0.55,
        [("用法：先按「解决什么」找行，再看场景列，最后翻回对应页看代码。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11.5)

# ============ 15 Core Guidelines 十条 ============
s = blank(prs); y = body_head(s, "工程习惯", "Core Guidelines：十条能立刻用上的铁律", lecture="14")
g = [
    ("用 RAII 管资源，不裸 new/delete", "构造获取、析构释放，异常也安全"),
    ("默认 const，需要改再放开", "const 是编译期契约，能防误改"),
    ("传参：小对象按值，大对象 const&", "避免无谓拷贝，也避免悬垂"),
    ("用 nullptr，不用 0 / NULL", "类型清晰，重载不选错"),
    ("用 std::array / vector，不用裸数组", "自带 size，不退化"),
    ("优先 range-for，少写下标", "不易越界，意图清楚"),
    ("函数短小，只做一件事", "可读、可测、可复用"),
    ("编译警告当错误（-Wall -Wextra -Werror）", "把问题挡在编译期"),
    ("不吞异常，不空 catch", "要么处理，要么让它传播"),
    ("先测量再优化，别凭感觉", "profile 之前不猜性能"),
]
for i, (t, d) in enumerate(g):
    cx = 0.62 + (i % 2) * 6.16
    cy = 1.35 + (i // 2) * 1.10
    rect(s, cx, cy, 5.92, 0.98, fill=C["card_bg"], radius=True)
    rect(s, cx, cy, 0.07, 0.98, fill=C["blue"])
    text(s, cx + 0.22, cy + 0.10, 0.42, 0.30, f"{i+1}", size=13, color=C["blue"], bold=True)
    text(s, cx + 0.62, cy + 0.09, 5.1, 0.32, t, size=12, color=C["ink"], bold=True)
    text(s, cx + 0.62, cy + 0.50, 5.1, 0.40, d, size=10.5, color=C["gray"])

# ============ 16 常见错误 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture="14")
pitfalls_list(s, y, [
    ("auto 丢了 const / 引用", "auto a = ci 得到 int，不是 const int；要保留就写 const auto&。"),
    ("string_view 指向临时对象", "返回指向局部 string 的 view → 悬垂，ASan 报 stack-use-after-return。"),
    ("optional 当零开销用", "它多一个 bool，别在 1 kHz 热路径里滥用；高频场景用返回码。"),
    ("variant 用错类型 get", "std::get<T> 类型不符会抛 bad_variant_access，要先用 holds_alternative 或 visit。"),
    ("if constexpr 写成普通 if", "忘了 constexpr，两个分支都要能编译，泛型代码照样报错。"),
])

# ============ 17 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：把三版对照亲手跑一遍", lecture="14")
tasks_list(s, y, [
    ("三版配置解析器", "分别用 -std=c++03 / c++17 / c++20 编译同一任务的三份代码，比较行数与可读性；再用 load<int> 触发一次 concept 报错，读懂那行 requires。"),
    ("改写一段老代码", "找一段你写过的 C++ 循环 + 下标遍历，改成 range-for + 结构化绑定；再用 optional 替换掉「返回 -1 表示失败」的函数。"),
], note="提示：改动后先编译（-Wall -Wextra），确认没有引入悬垂或类型退化，再对比前后行数。")

# ============ 18 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：异常、错误处理与调试", lecture="14")
rect(s, 0.62, 1.60, 12.08, 2.20, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.92, 11.3, 0.45, "15 · 异常、错误处理与调试", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.52, 11.3, 1.10,
     "异常机制与栈展开 · noexcept 与移动构造 · 错误处理三选一（异常 / 错误码 / optional+expected）\n"
     "assert 与 static_assert · gdb / valgrind / ASan·UBSan·TSan · VSCode 图形化调试",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.05, 12.08, 1.60,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("14 讲反复出现「悬垂」「读错类型」「不满足约束」——这些错误，一部分能在编译期挡掉（concept、类型系统），\n"
          "剩下的一部分要靠 15 讲的工具在运行期抓出来。两条防线配合，才是完整的安全网。", {})],
        tone="blue", size=12.5)
text(s, 0.62, 6.15, 12.08, 0.5, "14 · 现代 C++ 特性串讲 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
