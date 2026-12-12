"""生成 15-异常错误处理与调试.pptx（D15，24 页，README 现行轻骨架）。

内容重点：调试不是猜，是让工具告诉你。
所有代码与输出均经真实编译运行验证（g++ 13.3 / gdb 15，-std=c++17 除注明外）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "15-异常错误处理与调试.pptx")
prs = new_deck()
LEC = "15"


# ---------------- 本讲专用绘制helper ----------------
def out_block(s, x, y, w, h, lines, size=10.0, label="运行结果（本机实测）",
              accent="1B7A3D", gap=2):
    """浅底输出框：左竖色条 + 小标签 + 等宽正文。"""
    rect(s, x, y, w, h, fill="F7F9FC", line=C["line"])
    rect(s, x, y, 0.055, h, fill=accent)
    text(s, x + 0.18, y + 0.09, w - 0.3, 0.22, label, size=9.0,
         color=C["gray_foot"], bold=True)
    paras(s, x + 0.18, y + 0.36, w - 0.32, h - 0.44,
          [(ln, {"font": MONO, "size": size, "color": C["ink"]}) for ln in lines],
          gap=gap)


def arrow(s, x, y, w=0.34, h=0.26, color=None):
    """水平小箭头。"""
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def down_arrow(s, x, y, h=0.24, w=0.22, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def heap_layout(s, x, y, w):
    """堆块示意：chunk 头 + 3 个 double + 越界写。"""
    cell = (w - 1.30) / 4
    hy = y
    # chunk 头
    rect(s, x, hy, 1.05, 0.86, fill="E8EDF5", line=C["line"])
    text(s, x, hy + 0.10, 1.05, 0.30, "堆块头", size=10, color=C["gray"],
         bold=True, align=PP_ALIGN.CENTER)
    text(s, x, hy + 0.40, 1.05, 0.26, "size=24", size=9.5, color=C["gray_foot"],
         align=PP_ALIGN.CENTER)
    labels = ["v[0]", "v[1]", "v[2]"]
    for i, lb in enumerate(labels):
        cx = x + 1.05 + i * cell
        rect(s, cx, hy, cell, 0.86, fill=C["callout_bg"], line=C["blue"])
        text(s, cx, hy + 0.12, cell, 0.30, lb, size=11, color=C["blue"],
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx, hy + 0.48, cell, 0.24, "8 字节", size=9, color=C["gray_foot"],
             align=PP_ALIGN.CENTER)
    # 越界格
    cx = x + 1.05 + 3 * cell
    rect(s, cx, hy, cell, 0.86, fill="FFF1F0", line="C05621")
    text(s, cx, hy + 0.12, cell, 0.30, "v[3]", size=11, color="C05621",
         bold=True, align=PP_ALIGN.CENTER)
    text(s, cx, hy + 0.48, cell, 0.24, "不存在", size=9, color="C05621",
         align=PP_ALIGN.CENTER)
    # 标注：region 边界 + 写位置
    by = hy + 0.98
    rect(s, x + 1.05, by, cell * 3, 0.03, fill=C["blue"])
    text(s, x + 1.05, by + 0.08, cell * 3, 0.26, "24-byte region（vector 申请的内存）",
         size=9.5, color=C["blue"], align=PP_ALIGN.CENTER)
    text(s, x + 1.05, by + 0.40, cell * 3, 0.46,
         "越界写落在下一个堆块头上，\n所以报错总发生在之后某次 malloc",
         size=9.0, color=C["gray"], align=PP_ALIGN.CENTER, line_spacing=1.2)
    wx = cx + cell / 2 - 0.08
    down_arrow(s, wx, hy - 0.40, h=0.34, w=0.18, color="C05621")
    text(s, wx - 1.62, hy - 0.76, 1.62, 0.28, "第 6 行写这里", size=9.5,
         color="C05621", bold=True, align=PP_ALIGN.RIGHT)


# ============ 01 封面 + 目录（合一）============
cover_contents(prs, LEC, "异常、错误处理与调试",
    "「调试不是猜，是让工具告诉你答案」",
    [("异常机制与栈展开", "throw / try / catch · 栈展开 · 异常安全三级"),
     ("noexcept 与错误处理选型", "noexcept 与移动构造 · 异常 / 错误码 / optional / expected"),
     ("断言与编译期防线", "assert · static_assert · 该检查什么、不该检查什么"),
     ("调试工具链", "gdb · ASan / UBSan / TSan · valgrind"),
     ("图形化调试与日志", "VSCode 面板 · 条件断点 · 日志分级")],
    module="MODULE D · 现代与工程")

# ============ 02 先分类，再选工具 ============
s = blank(prs); y = body_head(s, "总纲", "先分清错误类型，再决定用哪种工具", lecture=LEC)
text(s, 0.62, 1.30, 12.08, 0.30,
     "最常见的错配：用 try/catch 去兜程序自己的 bug。异常是给「可预期但调用方处理不了」的失败用的，不是兜底网。",
     size=12.5, color=C["gray"])
table(s, 0.62, 1.78, 12.08, [2.30, 3.55, 3.30, 2.93], [
    ["错误来源", "典型例子", "该用什么", "别用什么"],
    ["编程错误（bug）", "数组越界、空指针、逻辑写错", "断言 + ASan / gdb", "try/catch 兜住"],
    ["可预期的失败", "文件打不开、解析失败、参数非法", "返回值 / optional / expected", "抛异常穿过三层调用"],
    ["环境级故障", "内存耗尽、硬件掉线、驱动异常", "异常，或直接终止", "静默返回默认值"],
    ["并发问题", "数据竞争、死锁", "设计约束 + TSan 验证", "靠加 printf 猜"],
], size=11.5, row_h=0.66)
callout(s, 0.62, 5.28, 12.08, 1.45,
        [("本讲的路线：", {"color": C["blue"], "bold": True}),
         ("先把「错误怎么表达」讲清（异常 / 错误码 / optional / expected 四选一，各有适用面），\n"
          "再讲「错误怎么被抓住」——断言管不该发生的，工具链管已经发生的。\n"
          "两者分工明确：断言把问题挡在开发期，工具把问题定位到行。", {})],
        tone="blue", size=12.5)

# ============ 03 异常三件套 ============
s = blank(prs); y = body_head(s, "异常机制", "throw / try / catch：异常的三个动作", lecture=LEC)
code = """double read_sensor(int id) {
    if (id < 0)
        throw std::invalid_argument("id 必须 >= 0");   // 1 抛出
    if (!dev_.ok())
        throw DeviceError("传感器离线", id);            // 自定义类型
    return dev_.value(id);
}

int main() {
    try {                                   // 2 划定保护区
        double v = read_sensor(-1);
    } catch (const std::invalid_argument& e) {   // 3 按类型匹配
        log_error(e.what());
    } catch (const std::exception& e) {          // 基类兜底在后
        log_error(e.what());
    }
}"""
code_block(s, 0.62, 1.32, 6.55, 3.35, code, size=10.2, highlight=[3, 12], theme="light")
text(s, 7.40, 1.36, 5.30, 0.30, "三个动作，一条规则", size=14, color=C["blue"], bold=True)
paras(s, 7.40, 1.80, 5.30, 3.15, [
    ("throw 抛出的是一个对象", {"color": C["ink"], "bold": True}),
    ("抛的是类型 + 值。catch 按类型匹配，不看值，所以同类型只能有一个处理分支。", {"color": C["gray"]}),
    ("抛出后立刻离开当前函数", {"color": C["ink"], "bold": True}),
    ("throw 之后的语句不会执行，局部对象开始逐个析构——这就是下一部分的栈展开。", {"color": C["gray"]}),
    ("catch 从上往下匹配，具体类型在前", {"color": C["ink"], "bold": True}),
    ("std::exception 放最后。放前面会把所有派生类异常全吃掉。", {"color": C["gray"]}),
], size=11.5, gap=9)
callout(s, 0.62, 5.05, 12.08, 1.00,
        [("标准异常都用 std::exception 派生，what() 返回消息：", {"color": C["blue"], "bold": True}),
         ("invalid_argument · out_of_range · runtime_error · bad_alloc · bad_cast。自定义异常继承 runtime_error 最省事。", {})],
        tone="blue", size=12)

# ============ 04 栈展开（实测）============
s = blank(prs); y = body_head(s, "异常机制", "栈展开：异常往上走，局部对象往下拆", keypage=False, lecture=LEC)
code = """struct Guard {
    const char* n;
    Guard(const char* s) : n(s) {
        std::cout << "构造 " << n << "\\n";
    }
    ~Guard() {
        std::cout << "析构 " << n << "\\n";
    }
};
void c() { Guard g("c"); throw std::runtime_error("轮子堵转"); }
void b() { Guard g("b"); c(); }      // 这里的 g 也会被析构
void a() { Guard g("a"); b(); }
int main() {
    try { a(); }
    catch (const std::exception& e) {
        std::cout << "捕获: " << e.what() << "\\n";
    }
}"""
code_block(s, 0.62, 1.32, 6.35, 3.22, code, size=9.8, highlight=[9], theme="light")
out_block(s, 7.15, 1.32, 5.55, 2.02, [
    "构造 a", "构造 b", "构造 c",
    "析构 c", "析构 b", "析构 a",
    "捕获: 轮子堵转",
], size=10.5)
text(s, 7.15, 3.48, 5.55, 0.30, "为什么这条链值得记住", size=13.5, color=C["blue"], bold=True)
paras(s, 7.15, 3.86, 5.55, 1.75, [
    ("析构顺序与构造严格相反", {"color": C["ink"], "bold": True}),
    ("c 先死，a 最后死。每一层的局部对象都被正确回收，没有泄漏。", {"color": C["gray"]}),
    ("这就是 RAII 与异常能共存的原因", {"color": C["ink"], "bold": True}),
    ("只要资源交给对象管，异常怎么跳都不用写 finally。", {"color": C["gray"]}),
], size=11.2, gap=7)
callout(s, 0.62, 5.85, 12.08, 0.95,
        [("注意 b() 里的 g：", {"color": "C05621", "bold": True}),
         ("c() 抛出时 b() 还没执行完，但 g 照样被析构。异常不会跳过任何一层已构造对象的析构。", {})],
        tone="amber", size=12)

# ============ 05 捕获规范 ============
s = blank(prs); y = body_head(s, "异常机制", "捕获三条铁律：按 const 引用、具体在前、别吞掉", lecture=LEC)
code = """struct MotorError : std::runtime_error {
    int code;
    MotorError(int c)
        : std::runtime_error("motor fault"), code(c) {}
};

try { throw MotorError(7); }
catch (std::runtime_error e) {      // ✗ 按值：切片，code 丢了
    std::cout << e.what();          //   还能用，但 e.code 不存在
}

try { throw MotorError(7); }
catch (const MotorError& e) {       // ✓ 按 const 引用：完整类型
    std::cout << e.what() << " code=" << e.code;
}"""
code_block(s, 0.62, 1.32, 6.35, 2.92, code, size=10.2, highlight=[7, 12], theme="light")
out_block(s, 7.15, 1.32, 5.55, 1.30, [
    "按值捕获: what=motor fault（拿不到 code）",
    "引用捕获: what=motor fault code=7",
], size=9.8)
text(s, 7.15, 2.80, 5.55, 0.30, "三条铁律", size=13.5, color=C["blue"], bold=True)
paras(s, 7.15, 3.20, 5.55, 2.10, [
    ("① 一律 catch (const T&)", {"color": "1B7A3D", "bold": True}),
    ("按值会切片：派生类部分被切掉，多态失效，还多一次拷贝。", {"color": C["gray"]}),
    ("② catch(...) 只用来兜底并重抛", {"color": C["ink"], "bold": True}),
    ("捕获后要么记日志再 throw;，要么就地恢复；空 catch 是最坏的写法。", {"color": C["gray"]}),
    ("③ 别用异常做正常流程", {"color": C["ink"], "bold": True}),
    ("循环里靠异常判断「没找到」，比返回 optional 慢几个数量级。", {"color": C["gray"]}),
], size=11.2, gap=7)
callout(s, 0.62, 5.42, 12.08, 0.95,
        [("切片为什么危险：", {"color": "C05621", "bold": True}),
         ("catch (std::runtime_error e) 拷贝构造时，MotorError 被当作 runtime_error 复制，code 成员直接丢失。\n"
          "如果基类里有虚函数，按值捕获后调用的还是基类版本——多态在拷贝那一刻就断了。", {})],
        tone="amber", size=12)

# ============ 06 异常安全三级 + copy-and-swap ============
s = blank(prs); y = body_head(s, "异常机制", "异常安全：抛了之后，对象还剩下什么", lecture=LEC)
table(s, 0.62, 1.32, 5.75, [1.55, 2.45, 1.75], [
    ["级别", "保证什么", "典型例子"],
    ["不抛 nothrow", "失败也不抛异常", "swap、移动构造、析构"],
    ["强保证", "失败则状态回滚到调用前", "vector::push_back"],
    ["基本保证", "不泄漏，对象仍可用（状态可能变）", "大多数函数"],
    ["无保证", "可能泄漏或半损坏", "不该存在"],
], size=10.5, row_h=0.62)
code = """class Trajectory {
public:
    void swap(Trajectory& o) noexcept {
        pts_.swap(o.pts_);          // 只换指针，不抛
    }
    Trajectory& operator=(const Trajectory& o) {
        Trajectory tmp(o);          // 1 可能失败的全在这
        swap(tmp);                  // 2 最后一步保证不抛
        return *this;               // 3 强保证达成
    }
private:
    std::vector<Point> pts_;
};"""
code_block(s, 6.60, 1.32, 6.10, 2.55, code, size=9.9, highlight=[8, 9], theme="light")
text(s, 6.60, 4.08, 6.10, 0.30, "copy-and-swap：把「强保证」变成套路", size=13, color=C["blue"], bold=True)
paras(s, 6.60, 4.46, 6.10, 1.05, [
    ("先完整地复制一份副本（失败就抛，原对象没动），最后用不抛的 swap 交换。", {"color": C["gray"]}),
    ("拷贝赋值、移动赋值都能用这一招，代价是多一次临时对象。", {"color": C["gray"]}),
], size=11, gap=5)
callout(s, 0.62, 6.15, 12.08, 0.68,
        [("选级原则：", {"color": C["blue"], "bold": True}),
         ("容器和值类型给强保证，其余给基本保证就够；「不抛」只留给 swap / 移动 / 析构这三个位置。", {})],
        tone="blue", size=11.5)

# ============ 07 析构别抛 + noexcept 定义 ============
s = blank(prs); y = body_head(s, "noexcept", "析构函数别抛异常：抛了就是 terminate", lecture=LEC)
out_block(s, 0.62, 1.32, 6.05, 2.05, [
    "$ g++ -std=c++17 dtor.cpp",
    "dtor.cpp:4:14: warning: 'throw' will always",
    "  call 'terminate' [-Wterminate]",
    "terminate called after throwing an instance of",
    "  'std::runtime_error'",
    "  what():  析构里抛",
    "退出码 134",
], size=9.6, accent="C05621", label="运行结果（本机实测）")
text(s, 0.62, 3.48, 6.05, 0.30, "为什么是 terminate 而不是崩溃", size=13, color=C["blue"], bold=True)
paras(s, 0.62, 3.88, 6.05, 1.80, [
    ("栈展开途中再抛一个异常，就有两个异常同时在飞", {"color": C["ink"], "bold": True}),
    ("C++ 没有定义这种情况怎么处理，标准直接规定调用 std::terminate。", {"color": C["gray"]}),
    ("编译器已经警告你了", {"color": C["ink"], "bold": True}),
    ("-Wterminate 默认开启，看到这条警告就说明析构里有 throw。", {"color": C["gray"]}),
    ("正确做法：清理逻辑自己 try 住", {"color": C["ink"], "bold": True}),
    ("析构里必须做的事放进 try/catch，记日志，不往外抛。", {"color": C["gray"]}),
], size=11.2, gap=7)
text(s, 6.95, 1.32, 5.75, 0.30, "noexcept：一个会改变调用方行为的承诺", size=13, color=C["blue"], bold=True)
code = """void cleanup() noexcept;   // 承诺：我绝不抛

void f() noexcept {
    throw std::runtime_error("x");   // 编译过，运行即死
}
// 违反 noexcept 不进 catch，直接 terminate"""
code_block(s, 6.95, 1.72, 5.75, 1.55, code, size=9.9, highlight=[4], theme="light")
paras(s, 6.95, 3.40, 5.75, 1.48, [
    ("它不是「优化提示」，是接口契约", {"color": C["ink"], "bold": True}),
    ("noexcept 是函数类型的一部分，会影响重载决议与容器行为（下一页就是最典型的例子）。", {"color": C["gray"]}),
    ("只在这三种地方写 noexcept", {"color": C["ink"], "bold": True}),
    ("swap、移动构造 / 移动赋值、析构函数。其余位置写了就是给自己埋雷。", {"color": C["gray"]}),
], size=11.2, gap=8)
callout(s, 0.62, 5.82, 12.08, 0.66,
        [("一句话：", {"color": "C05621", "bold": True}),
         ("析构函数默认就是 noexcept。你在里面写 throw，等于在 noexcept 函数里抛——两条路都通向 terminate。", {})],
        tone="amber", size=11.5)

# ============ 08 noexcept 与 vector 扩容（实测）============
s = blank(prs); y = body_head(s, "noexcept", "为什么移动构造必须写 noexcept：vector 扩容的选择", lecture=LEC)
code = """struct Buf {
    int id;
    explicit Buf(int i) : id(i) {}
    Buf(const Buf& o) : id(o.id) { std::cout << "拷贝\\n"; }
    Buf(Buf&& o) noexcept : id(o.id) { std::cout << "移动\\n"; }
};

std::vector<Buf> v;
v.reserve(1);
v.emplace_back(1);
v.emplace_back(2);      // 容量不够，要搬走旧元素"""
code_block(s, 0.62, 1.32, 6.35, 2.48, code, size=10.0, highlight=[5, 12], theme="light")
out_block(s, 7.15, 1.32, 5.55, 1.28, [
    "扩容到 2：",
    "  移动 1",
    "size=2 cap=2",
], size=10.2, label="有 noexcept 时（本机实测）")
out_block(s, 7.15, 2.74, 5.55, 1.28, [
    "扩容到 2：",
    "  拷贝 1",
    "size=2 cap=2",
], size=10.2, accent="C05621", label="把 noexcept 删掉后（本机实测）")
text(s, 7.15, 4.14, 5.55, 0.30, "同一份代码，只差一个 noexcept", size=13, color=C["blue"], bold=True)
paras(s, 7.15, 4.52, 5.55, 1.22, [
    ("扩容要保证强异常安全：搬到一半失败必须能还原。", {"color": C["ink"], "bold": True}),
    ("移动构造若可能抛，就无法还原旧元素，标准库只好退化成拷贝。", {"color": C["gray"]}),
], size=11.2, gap=7)
callout(s, 0.62, 4.10, 6.35, 1.30,
        [("机制叫 move_if_noexcept：", {"color": C["blue"], "bold": True}),
         ("元素的移动构造是 noexcept（或没有拷贝构造）\n"
          "→ 用移动搬；否则用拷贝搬，哪怕你写了移动构造。\n\n"
          "所以移动构造写 noexcept 不是风格问题，是「你的移动会不会被调用」的问题。", {})],
        tone="blue", size=11.5)

callout(s, 0.62, 5.92, 12.08, 0.95,
        [("回看 08 讲：", {"color": C["blue"], "bold": True}),
         ("unique_ptr 的移动构造是 noexcept 的，所以 vector<unique_ptr> 扩容走移动——这正是 vector 能装「只能移动、不能拷贝」类型的原因。\n"
          "反过来，你的类写了移动构造却忘了 noexcept，vector<YourClass> 扩容会整体退化成深拷贝：性能差一个数量级，而且不报任何错。", {})],
        tone="blue", size=11.5)

# ============ 09 四选一对照表 ============
s = blank(prs); y = body_head(s, "错误处理", "四种表达失败的方式，各自的开销与代价", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [1.95, 2.15, 2.55, 2.85, 2.58], [
    ["方式", "不抛时的开销", "调用处写法", "适合", "不适合"],
    ["异常", "零（表驱动，不抛不花钱）", "try / catch 包住一段", "罕见、调用方无法就地处理", "高频路径、-fno-exceptions 环境"],
    ["错误码", "一个 int 的返回", "if (rc != OK) 立刻检查", "C 接口、实时控制循环", "容易忘检查、无法携带值"],
    ["optional", "多一个 bool", "if (auto v = f())", "只有一种失败、不需要原因", "要区分失败原因"],
    ["expected", "值 + 错误码", "if (!r) r.error()", "既要值又要原因", "C++23 才进标准库"],
], size=10.8, row_h=0.68)
callout(s, 0.62, 4.90, 12.08, 0.72,
        [("怎么选，一句话：", {"color": C["blue"], "bold": True}),
         ("失败后调用方「能就地处理」→ 返回值类（错误码 / optional / expected）；「处理不了，只能往上交」→ 异常。", {})],
        tone="blue", size=12)
text(s, 0.62, 5.88, 12.08, 0.70,
     "补充：ROS2 的 rclcpp 内部大量使用返回码（rcl_ret_t），因为实时控制循环里不允许异常开销；"
     "而 std::vector::at、std::stod 这类库函数失败只能抛，调用方必须准备 catch。",
     size=11.5, color=C["gray"])

# ============ 10 三种写法实测 ============
s = blank(prs); y = body_head(s, "错误处理", "同一个解析函数，三种写法的调用处长什么样", lecture=LEC)
code = """// 1 返回码：失败靠出参 + bool
bool parse_rc(const std::string& s, double& out);

// 2 optional：失败就是一个「空」
std::optional<double> parse_opt(const std::string& s);

// 3 异常：失败就是抛出去
double parse_ex(const std::string& s);

double v = 0;
if (!parse_rc("1.25", v)) { /* 处理失败 */ }

if (auto o = parse_opt("abc")) use(*o);
else                            fallback();

try { use(parse_ex("abc")); }
catch (const std::exception& e) { log(e.what()); }"""
code_block(s, 0.62, 1.32, 6.55, 3.00, code, size=9.9, highlight=[12, 14, 17], theme="light")
out_block(s, 7.40, 1.32, 5.30, 2.05, [
    "输入 1.25",
    "  返回码 1.250000 | optional 1.250000",
    "  异常 1.25",
    "输入 abc",
    "  返回码 失败 | optional 空",
    "  异常 stod",
], size=9.6)
text(s, 7.40, 3.52, 5.30, 0.30, "三处细节", size=13, color=C["blue"], bold=True)
paras(s, 7.40, 3.92, 5.30, 1.85, [
    ("返回码版本要传一个出参", {"color": C["ink"], "bold": True}),
    ("调用处最啰嗦，但零分配、零异常，实时循环首选。", {"color": C["gray"]}),
    ("optional 版本最像人话", {"color": C["ink"], "bold": True}),
    ("if (auto o = ...) 一行完成取值与判空，失败原因丢失。", {"color": C["gray"]}),
    ("异常版本的消息不可控", {"color": C["ink"], "bold": True}),
    ("libstdc++ 的 stod 只给 \"stod\"，想给用户看的信息得自己包一层。", {"color": C["gray"]}),
], size=10.8, gap=6)
callout(s, 0.62, 5.90, 12.08, 0.72,
        [("实测条件：", {"color": C["blue"], "bold": True}),
         ("三个函数对同一组输入（\"1.25\" / \"abc\"）返回一致的结果，差别只在调用处写法与失败信息的丰度。", {})],
        tone="blue", size=11.5)

# ============ 11 expected ============
s = blank(prs); y = body_head(s, "错误处理", "std::expected：值或错误，二选一且带原因", lecture=LEC)
code = """enum class Err { BadFormat, OutOfRange };

std::expected<double, Err> parse(const std::string& s) {
    try {
        size_t i; double v = std::stod(s, &i);
        if (i != s.size())  return std::unexpected(Err::BadFormat);
        if (v < 0 || v > 5) return std::unexpected(Err::OutOfRange);
        return v;
    } catch (...) { return std::unexpected(Err::BadFormat); }
}

auto r = parse("9");
if (!r)  log(static_cast<int>(r.error()));   // 拿到原因
else     use(*r);                            // 拿到值"""
code_block(s, 0.62, 1.32, 6.55, 2.58, code, size=9.9, highlight=[6, 7], theme="light")
out_block(s, 7.40, 1.32, 5.30, 1.45, [
    "1.25 -> ok 1.25",
    "abc  -> err 1   (BadFormat)",
    "9    -> err 2   (OutOfRange)",
], size=10.0)
text(s, 7.40, 2.96, 5.30, 0.30, "它补上了 optional 缺的那一半", size=13, color=C["blue"], bold=True)
paras(s, 7.40, 3.36, 5.30, 2.10, [
    ("optional 只能说「没有」", {"color": C["ink"], "bold": True}),
    ("expected 能说「没有，因为参数越界」。调用方据此决定重试还是报错。", {"color": C["gray"]}),
    ("失败路径零异常、零堆分配", {"color": C["ink"], "bold": True}),
    ("适合放进实时路径，也适合跨越模块边界。", {"color": C["gray"]}),
    ("C++23 才进标准库", {"color": C["ink"], "bold": True}),
    ("C++17 项目用 tl::expected 或自己写一个 Result<T,E>，接口几乎一样。", {"color": C["gray"]}),
], size=10.8, gap=7)
callout(s, 0.62, 5.58, 12.08, 0.95,
        [("expected 也不是万能的：", {"color": C["blue"], "bold": True}),
         ("错误类型要能枚举、能拷贝；它是给程序读的结构化信息，不是给人读的说明文字——后者仍然交给日志和异常。", {})],
        tone="blue", size=11.5)
std_note(s, "本页代码需 -std=c++23（g++ 13.3 起可用）")

# ============ 12 选型决策图 ============
s = blank(prs); y = body_head(s, "错误处理", "三步决策：这个失败该用什么表达", lecture=LEC)
rows = [
    ("① 失败后，调用方能不能就地处理？", "不能 → 抛异常",
     "调用方只会上报或终止，异常最省事；别让它穿过三层再返回码。"),
    ("② 是不是高频 / 实时路径，或跨 C 接口？", "是 → 返回错误码",
     "零开销，但每个调用处都要立刻 if 检查，否则等于没处理。"),
    ("③ 需要区分失败原因吗？", "需要 → expected；不需要 → optional",
     "只要「有 / 没有」用 optional；要带原因码用 expected。"),
]
for i, (q, a, note) in enumerate(rows):
    ry = 1.34 + i * 1.62
    rect(s, 0.62, ry, 5.55, 1.30, fill=C["card_bg"], radius=True)
    rect(s, 0.62, ry, 0.07, 1.30, fill=C["blue"])
    text(s, 0.90, ry + 0.16, 5.05, 0.60, q, size=12.5, color=C["ink"], bold=True,
         line_spacing=1.2)
    text(s, 0.90, ry + 0.84, 5.05, 0.30, note, size=10.5, color=C["gray"])
    arrow(s, 6.30, ry + 0.52, w=0.40, h=0.28)
    rect(s, 6.85, ry, 5.85, 1.30, fill=C["callout_bg"], radius=True)
    text(s, 7.10, ry + 0.20, 5.35, 0.36, a, size=13, color=C["blue"], bold=True)
    text(s, 7.10, ry + 0.66, 5.35, 0.46,
         ["最省事：调用方不关心细节", "最便宜：但要人工保证检查", "最清楚：失败原因可枚举"][i],
         size=10.5, color=C["gray"])
callout(s, 0.62, 6.24, 12.08, 0.62,
        [("顺序可以倒过来用：", {"color": C["blue"], "bold": True}),
         ("拿不准就先用 optional；发现需要原因，升级成 expected；发现调用方根本处理不了，才改成异常。", {})],
        tone="blue", size=11.5)

# ============ 13 assert / static_assert ============
s = blank(prs); y = body_head(s, "断言", "assert 管运行期，static_assert 管编译期", lecture=LEC)
code = """#include <cassert>

// 编译期：条件必须能常量求值，否则编译失败
static_assert(sizeof(double) == 8, "本课假设 double 是 8 字节");

template <typename T>
struct Vec {
    static_assert(std::is_arithmetic_v<T>, "Vec 只支持数值类型");
};

int main() {
    double wheel_radius = -0.1;
    // 运行期：条件为假则打印并 abort
    assert(wheel_radius > 0 && "轮半径必须为正");
}"""
code_block(s, 0.62, 1.32, 6.35, 2.95, code, size=10.0, highlight=[4, 8, 14], theme="light")
out_block(s, 7.15, 1.32, 5.55, 1.42, [
    "$ ./ass",
    "ass: ass.cpp:7: int main(): Assertion",
    "  `wheel_radius > 0 && \"轮半径必须为正\"' failed.",
    "退出码 134",
], size=9.3, accent="C05621", label="assert 失败（本机实测）")
out_block(s, 7.15, 2.88, 5.55, 1.05, [
    "$ g++ -DNDEBUG ass.cpp && ./ass",
    "继续执行",
    "退出码 0",
], size=9.6, label="加 -DNDEBUG 后（本机实测）")
text(s, 7.15, 4.10, 5.55, 0.30, "两者的分工", size=13, color=C["blue"], bold=True)
paras(s, 7.15, 4.48, 5.55, 1.45, [
    ("assert：运行期，只在 Debug 有效", {"color": C["ink"], "bold": True}),
    ("失败即 abort，附带文件名行号和你的消息。发布版被 NDEBUG 整段删掉。", {"color": C["gray"]}),
    ("static_assert：编译期，永远有效", {"color": C["ink"], "bold": True}),
    ("类型尺寸、模板参数约束——写错连二进制都产不出来。", {"color": C["gray"]}),
], size=10.8, gap=6)
callout(s, 0.62, 6.02, 12.08, 0.88,
        [("消息写在条件里的小技巧：", {"color": C["blue"], "bold": True}),
         ("assert(p > 0 && \"轮半径必须为正\") —— 那个永远为真的字符串，唯一作用是把话带到报错里；static_assert 有独立消息参数。", {})],
        tone="blue", size=11.5)

# ============ 14 断言原则 ============
s = blank(prs); y = body_head(s, "断言", "断言检查「不可能」，不检查「用户可能输入」", lecture=LEC)
code = """// ✗ 用断言校验用户输入
assert(cfg.max_speed <= 2.0);     // 用户填 5.0，发布版直接放行
// ✓ 用户输入用运行时校验 + 返回值
if (cfg.max_speed > 2.0) return Err::OutOfRange;

// ✗ 断言里写副作用
assert(open_device() == 0);       // NDEBUG 下这行整个消失
// ✓ 打开失败要处理
if (open_device() != 0) return Err::NoDevice;

// ✓ 断言只查「程序自己保证的不变量」
assert(!pts_.empty() && "求质心前必须有点");
assert(idx < size_ && "调用方已保证范围");"""
code_block(s, 0.62, 1.32, 6.55, 2.78, code, size=9.9, highlight=[12, 13], theme="light")
text(s, 7.40, 1.36, 5.30, 0.30, "三者的边界", size=13, color=C["blue"], bold=True)
table(s, 7.40, 1.76, 5.30, [1.45, 1.85, 2.00], [
    ["手段", "检查谁", "发布版"],
    ["static_assert", "类型 / 编译期常量", "保留"],
    ["assert", "内部不变量（我的 bug）", "删除"],
    ["运行时校验", "用户输入 / 外部数据", "保留"],
], size=9.8, row_h=0.58)
paras(s, 7.40, 4.24, 5.30, 2.10, [
    ("判据只有一条", {"color": C["ink"], "bold": True}),
    ("「这条条件如果为假，是谁的错？」\n是我的错 → assert；是用户或环境的错 → 运行时校验 + 返回值。", {"color": C["gray"]}),
    ("断言不是日志", {"color": C["ink"], "bold": True}),
    ("它没有级别、不能关闭、触发就 abort。需要「记录并继续」的场合一律不用 assert。", {"color": C["gray"]}),
], size=10.8, gap=7)
callout(s, 0.62, 4.34, 6.55, 1.42,
        [("副作用那一条最容易翻车：", {"color": "C05621", "bold": True}),
         ("assert(open_device() == 0) 在 Debug 下打开了设备，在 Release 下这行被预处理掉——\n"
          "设备根本没打开，而程序继续跑。表现是「Release 版行为和 Debug 版不一样」，最难查的一类 bug。\n\n"
          "规矩：断言表达式里只读不写。", {})],
        tone="amber", size=11.2)

# ============ 15 崩溃现场：堆破坏 ============
s = blank(prs); y = body_head(s, "调试", "崩溃现场：报错位置和真实错误位置常常无关", lecture=LEC)
code = """#include <iostream>
#include <vector>
int main() {
    std::vector<double> v(3, 0.0);
    for (int i = 0; i <= 3; ++i)   // i==3 越界
        v[i] = i * 1.5;            // operator[] 不检查
    double sum = 0;
    for (double x : v) sum += x;
    std::cout << "sum=" << sum << "\\n";
}"""
code_block(s, 0.62, 1.32, 5.55, 2.20, code, size=9.9, highlight=[5, 6], theme="light")
out_block(s, 6.35, 1.32, 6.35, 1.22, [
    "$ ./bug",
    "malloc(): corrupted top size",
    "退出码 134（SIGABRT）",
], size=9.8, accent="C05621", label="运行结果（本机实测）")
heap_layout(s, 0.62, 4.36, 5.55)
text(s, 6.35, 2.72, 6.35, 0.30, "这条报错为什么没用", size=13, color=C["blue"], bold=True)
paras(s, 6.35, 3.10, 6.35, 2.60, [
    ("错在第 6 行，崩在第 9 行", {"color": C["ink"], "bold": True}),
    ("越界写悄悄改掉了堆块的管理字段，第 6 行当时毫无反应。", {"color": C["gray"]}),
    ("真正的崩溃发生在下一次分配 / 释放", {"color": C["ink"], "bold": True}),
    ("glibc 在 malloc 时校验堆结构，发现被改坏才 abort——已经过去好几条语句了。", {"color": C["gray"]}),
    ("所以「堆破坏」类 bug 的现象永远滞后于原因", {"color": C["ink"], "bold": True}),
    ("靠看崩溃点反推原因，几乎不可能。需要能让越界当场暴露的工具。", {"color": C["gray"]}),
], size=10.8, gap=6)
callout(s, 0.62, 6.30, 12.08, 0.60,
        [("注意 operator[]：", {"color": "C05621", "bold": True}),
         ("它不做边界检查。要检查用 v.at(i)，代价是一次比较和可能抛出的 out_of_range。", {})],
        tone="amber", size=11.5)

# ============ 16 gdb：bt 什么时候有用 ============
s = blank(prs); y = body_head(s, "调试", "gdb 第一步永远是 bt，但 bt 不总是有用", lecture=LEC)
text(s, 0.62, 1.30, 5.90, 0.30, "情形一：空指针 —— bt 直接指到行", size=13, color=C["blue"], bold=True)
code = """double read_rpm(const Motor* m) { return m->rpm; }
double wheel_speed(const Motor* m) {
    return read_rpm(m) * 0.1;
}
Motor* left = nullptr;      // 传感器没连上
std::cout << wheel_speed(left);"""
code_block(s, 0.62, 1.70, 5.90, 1.65, code, size=9.5, highlight=[1], theme="light")
out_block(s, 0.62, 3.48, 5.90, 1.72, [
    "Program received signal SIGSEGV,",
    "  Segmentation fault.",
    "0x... in read_rpm (m=0x0) at segv.cpp:3",
    "#0  read_rpm (m=0x0) at segv.cpp:3",
    "#1  wheel_speed (m=0x0) at segv.cpp:4",
    "#2  main () at segv.cpp:7",
], size=9.2, accent="C05621", label="gdb bt（本机实测）")
text(s, 0.62, 5.32, 5.90, 0.60,
     "一眼看出：m 是 0x0，崩在解引用那一行，调用链三层齐全。", size=10.8, color=C["gray"])
text(s, 6.75, 1.30, 5.95, 0.30, "情形二：堆破坏 —— bt 全是库函数", size=13, color="C05621", bold=True)
out_block(s, 6.75, 1.70, 5.95, 2.55, [
    "Program received signal SIGABRT, Aborted.",
    "0x... in pthread_kill () from libc.so.6",
    "#2  abort () from libc.so.6",
    "#6  malloc () from libc.so.6",
    "#7  _IO_file_doallocate () from libc.so.6",
    "#8  _IO_doallocbuf () from libc.so.6",
    "#11 fwrite () from libc.so.6",
    "#12 std::__ostream_insert<...> ()",
    "       from libstdc++.so.6",
], size=9.0, accent="C05621", label="同一份 bug 的 gdb bt（本机实测）")
text(s, 6.75, 4.38, 5.95, 1.60,
     "一行都没落在你的源码上。栈里只有「谁在分配内存」，没有「谁写坏了内存」。\n"
     "这时候 bt 帮不上忙——不是 gdb 不行，是这类 bug 需要另一种观测方式。",
     size=10.8, color=C["gray"], line_spacing=1.3)
callout(s, 0.62, 6.12, 12.08, 0.78,
        [("工具选择：", {"color": C["blue"], "bold": True}),
         ("崩在明确的解引用 / 除零 → gdb bt 足够；崩在 malloc/free 里、或「跑十次错一次」→ 直接上 sanitizer，别在 gdb 里耗。", {})],
        tone="blue", size=11.5)

# ============ 17 gdb 动作清单 ============
s = blank(prs); y = body_head(s, "调试", "gdb 的七个动作，够用九成场景", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [2.30, 4.60, 5.18], [
    ["目的", "命令", "说明"],
    ["带调试信息编译", "g++ -g -O0 main.cpp", "-O2 会把变量优化没，行号也会跳"],
    ["跑起来", "run  /  run arg1 arg2", "参数跟在 run 后面，不是 gdb 的"],
    ["看调用栈", "bt  /  bt full", "bt full 连每层的局部变量一起打"],
    ["切到某一帧", "frame 2  /  up  /  down", "切过去才能看那一层的变量"],
    ["看变量", "print x  /  p *ptr  /  info locals", "p 支持表达式：p v.size()"],
    ["抓「谁改的」", "watch total", "变量一变就停，这是 printf 做不到的"],
    ["条件断点", "break bug.cpp:6 if i == 3", "循环里第 1000 次才出错时必备"],
], size=10.5, row_h=0.52)
callout(s, 0.62, 5.66, 5.90, 1.00,
        [("崩了之后才想起来调试？", {"color": C["blue"], "bold": True}),
         ("ulimit -c unlimited 打开 core，崩溃后 gdb ./a.out core 可以事后分析现场。", {})],
        tone="blue", size=11)
callout(s, 6.75, 5.66, 5.95, 1.00,
        [("watch 的价值：", {"color": C["blue"], "bold": True}),
         ("「这个变量在什么时候变成负数的」——加十处 printf 也未必找到，watch 一次就停在那行。", {})],
        tone="blue", size=11)
text(s, 0.62, 6.86, 12.08, 0.30,
     "提示：gdb 里直接回车 = 重复上一条命令；Ctrl+X A 开关源码窗口（TUI 模式）。",
     size=10.5, color=C["gray_foot"])

# ============ 18 ASan ============
s = blank(prs); y = body_head(s, "调试", "ASan：加一个编译选项，让越界当场暴露", lecture=LEC)
code = """$ g++ -std=c++17 -g -fsanitize=address bug.cpp -o bug_asan
$ ./bug_asan
=================================================================
==59656==ERROR: AddressSanitizer: heap-buffer-overflow
  on address 0x503000000058 at pc 0x555cdea21551
WRITE of size 8 at 0x503000000058 thread T0
    #0 0x555cdea21550 in main /tmp/d15/bug.cpp:6
    #1 0x7efec372c1c9 in __libc_start_main

0x503000000058 is located 0 bytes after 24-byte region
  [0x503000000040,0x503000000058)
allocated by thread T0 here:
    #0 operator new(unsigned long)
    #1 std::__new_allocator<double>::allocate(...)
    #2 std::allocator_traits<...>::allocate(...)
    #3 std::_Vector_base<double>::_M_allocate(...)
    #4 std::_Vector_base<double>::_Vector_base(...)
    #5 std::vector<double>::vector(unsigned long, ...)
    #7 0x555cdea214b4 in main /tmp/d15/bug.cpp:4"""
code_block(s, 0.62, 1.32, 6.75, 3.38, code, size=8.8, highlight=[6], theme="dark")
text(s, 7.55, 1.32, 5.15, 0.30, "怎么读这段输出", size=13, color=C["blue"], bold=True)
paras(s, 7.55, 1.72, 5.15, 2.70, [
    ("① 第一行就给结论", {"color": C["ink"], "bold": True}),
    ("heap-buffer-overflow：堆上越界。比 malloc 报错精确到类别。", {"color": C["gray"]}),
    ("② #0 就是出错那一行", {"color": C["ink"], "bold": True}),
    ("bug.cpp:6，越界写。不再需要反推。", {"color": C["gray"]}),
    ("③ 差多少也告诉你", {"color": C["ink"], "bold": True}),
    ("0 bytes after 24-byte region：正好贴在 3 个 double 之后。", {"color": C["gray"]}),
    ("④ 后半段是「谁申请的」", {"color": C["ink"], "bold": True}),
    ("bug.cpp:4，vector 构造那行——分配点与写入点分得清清楚楚。", {"color": C["gray"]}),
], size=10.6, gap=5)
steps = [("① 编译期加选项", "只有加了才生效，\n和 -g 一起用"), ("② 跑一次", "复现路径，\n让它崩出来"),
         ("③ 读 #0 改代码", "按行号定位，\n改完再跑"), ("④ 固化进 CI", "每次提交都跑，\n不让它回流")]
for i, (t, d) in enumerate(steps):
    cx = 0.62 + i * 3.06
    rect(s, cx, 4.86, 2.90, 0.95, fill=C["card_bg"], radius=True)
    rect(s, cx, 4.86, 2.90, 0.05, fill=C["blue"])
    text(s, cx + 0.18, 4.98, 2.55, 0.28, t, size=11.5, color=C["blue"], bold=True)
    text(s, cx + 0.18, 5.28, 2.55, 0.46, d, size=9.8, color=C["gray"], line_spacing=1.2)
callout(s, 0.62, 6.02, 12.08, 0.72,
        [("代价要清楚：", {"color": "C05621", "bold": True}),
         ("程序慢 2~3 倍、内存涨 2~3 倍。所以只在开发机和 CI 开，不进发布构建；发现即修，别长期带着跑。", {})],
        tone="amber", size=11.5)

# ============ 19 sanitizer 家族 ============
s = blank(prs); y = body_head(s, "调试", "四个 sanitizer 加 valgrind：各抓什么、代价多少", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [1.75, 5.05, 3.20, 2.08], [
    ["工具", "抓什么", "怎么开", "代价"],
    ["ASan", "越界、use-after-free、double free、泄漏", "-fsanitize=address", "2~3× 慢"],
    ["UBSan", "有符号溢出、空指针解引用、越界下标、非法移位", "-fsanitize=undefined", "几乎为零"],
    ["TSan", "数据竞争、死锁（16 讲实战）", "-fsanitize=thread", "5~15× 慢"],
    ["MSan", "读未初始化内存", "-fsanitize=memory（clang）", "约 3× 慢"],
    ["valgrind", "泄漏、未初始化读、越界（不用重编译）", "valgrind ./a.out", "10~50× 慢"],
], size=10.5, row_h=0.56)
out_block(s, 0.62, 4.90, 6.05, 1.60, [
    "ub.cpp:4:11: runtime error: signed integer",
    "  overflow: 2147483647 + 1 cannot be",
    "  represented in type 'int'",
    "ub.cpp:8:23: runtime error: index -1 out of",
    "  bounds for type 'int [3]'",
], size=9.0, label="UBSan 实测（./ub_s）：不崩，只是算错")
paras(s, 6.95, 4.90, 5.75, 1.65, [
    ("UB 最危险的地方：它不报错", {"color": "C05621", "bold": True}),
    ("同一份代码普通编译时输出 -2147483648，越界读读出的垃圾值看着也正常。\n"
     "程序没崩，结果错了——这类 bug 只能靠 UBSan 抓。", {"color": C["gray"]}),
], size=10.8, gap=6)
callout(s, 0.62, 6.65, 12.08, 0.45,
        [("可以叠加：-fsanitize=address,undefined 一次抓两类，CI 里常这么配。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11)

# ============ 20 VSCode 图形化调试 ============
s = blank(prs); y = body_head(s, "调试", "VSCode 图形化调试：把 gdb 的命令变成按钮", lecture=LEC)
code = """{
  "version": "0.2.0",
  "configurations": [{
    "name": "调试当前程序",
    "type": "cppdbg",
    "request": "launch",
    "program": "${workspaceFolder}/build/app",
    "MIMode": "gdb",
    "setupCommands": [{
      "text": "-enable-pretty-printing",
      "description": "vector 显示成数组"
    }]
  }, {
    "name": "附加到运行中的节点",
    "type": "cppdbg",
    "request": "attach",
    "processId": "${command:pickProcess}",
    "MIMode": "gdb"
  }]
}"""
code_block(s, 0.62, 1.32, 5.90, 3.58, code, size=10.2, highlight=[11, 12], theme="light")
text(s, 6.80, 1.32, 5.90, 0.30, "四个面板 / 四个技巧", size=13, color=C["blue"], bold=True)
items = [
    ("变量面板 = info locals", "展开 vector / map 直接看内容；pretty-printing 打开才可读。"),
    ("调用栈面板 = bt", "点任意一帧就切过去，左侧源码自动跳到那一行。"),
    ("条件断点 = break ... if", "右键断点 → 编辑条件，写 i == 3，只在命中时停。"),
    ("监视表达式 = watch", "把 v.size() 或 m->rpm 加进监视，每步自动重算。"),
]
for i, (t, d) in enumerate(items):
    cy = 1.75 + i * 0.90
    rect(s, 6.80, cy, 5.90, 0.80, fill=C["card_bg"], radius=True)
    rect(s, 6.80, cy, 0.07, 0.80, fill=C["blue"])
    text(s, 7.05, cy + 0.08, 5.45, 0.30, t, size=11.8, color=C["ink"], bold=True)
    text(s, 7.05, cy + 0.42, 5.45, 0.32, d, size=10.2, color=C["gray"])
callout(s, 0.62, 5.60, 12.08, 0.85,
        [("别只依赖界面：", {"color": C["blue"], "bold": True}),
         ("界面只是 gdb 的一层皮，背后发的还是同一条命令。会 bt / frame / watch，界面卡住或远程调试连不上时照样能干活；\n"
          "反过来只会点按钮，遇到多线程或 core 文件就没辙了。", {})],
        tone="blue", size=11.5)

# ============ 21 日志分级 ============
s = blank(prs); y = body_head(s, "日志", "日志分级：机器人跑起来之后，你只有日志", lecture=LEC)
table(s, 0.62, 1.32, 6.30, [1.10, 2.55, 2.65], [
    ["级别", "什么时候用", "机器人里的例子"],
    ["ERROR", "功能已不可用", "电机驱动器无响应"],
    ["WARN", "能继续，但偏离预期", "点云丢帧 20%"],
    ["INFO", "关键状态变化", "导航开始 / 到达"],
    ["DEBUG", "排查时才需要", "每帧位姿、控制量"],
    ["TRACE", "比 DEBUG 更细", "单次 PID 迭代中间量"],
], size=10.2, row_h=0.62)
code = """RCLCPP_INFO(this->get_logger(),
           "开始导航: goal=(%.2f, %.2f)", x, y);
RCLCPP_WARN_THROTTLE(this->get_logger(),
    *this->get_clock(), 1000, "点云丢帧 %d", lost);
RCLCPP_DEBUG(this->get_logger(),
             "cmd_vel=(%.3f, %.3f)", v, w);"""
code_block(s, 7.15, 1.32, 5.55, 1.75, code, size=9.3, highlight=[3], theme="light")
paras(s, 7.15, 3.22, 5.55, 3.00, [
    ("实时循环里别每帧打 INFO", {"color": C["ink"], "bold": True}),
    ("1 kHz 的循环打一条 INFO，光是格式化加 IO 就能把周期撑破。高频路径用 DEBUG，或 THROTTLE 限流。", {"color": C["gray"]}),
    ("日志要能回答「当时是什么状态」", {"color": C["ink"], "bold": True}),
    ("带上具体数值，别写「解析失败」——写「解析失败: 字段 wheel_base = 'abc'」。", {"color": C["gray"]}),
    ("级别是给「看日志的人」分流的", {"color": C["ink"], "bold": True}),
    ("现场只开 INFO 以上，复现时临时开 DEBUG。级别用错，等于没有日志。", {"color": C["gray"]}),
], size=10.6, gap=7)
callout(s, 0.62, 5.30, 6.30, 0.95,
        [("为什么日志比断点重要：", {"color": C["blue"], "bold": True}),
         ("断点会暂停进程。机器人一旦暂停，控制周期就断了，机械臂可能停在半空、底盘可能撞墙。\n"
          "现场调试只能靠日志和 ros2 bag，断点留给离线复现。", {})],
        tone="blue", size=11.2)

# ============ 22 常见错误 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture=LEC)
pitfalls_list(s, y, [
    ("catch 按值捕获", "catch (std::runtime_error e) 会切片，派生类的字段和多态全丢；一律 const&。"),
    ("析构函数里抛异常", "栈展开途中二次抛出直接 terminate，退出码 134；编译器其实已给 -Wterminate 警告。"),
    ("用异常兜程序自己的 bug", "越界、空指针属于编程错误，该用断言和 sanitizer 抓，catch 住只会让错误更晚暴露。"),
    ("noexcept 随手写", "写了却抛 → terminate，连 catch 都进不去；只在 swap / 移动 / 析构三处写。"),
    ("只跑 Release，从不开 sanitizer", "UB 的表现是「偶尔算错」，不崩不报；CI 里加一行 -fsanitize=address,undefined 就能挡住大半。"),
])

# ============ 23 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：亲手制造一次崩溃，再用工具抓住", lecture=LEC)
tasks_list(s, y, [
    ("制造并抓一次堆越界", "把 08 讲的智能指针 demo 改一个版本：故意让 vector 越界写一位。先用普通编译跑，记下报错原文（多半是一句 malloc 内部的话）；再用 -fsanitize=address 编译跑一次。把两次报错并排贴出来，标出各自指向哪一行。"),
    ("给解析函数加错误码", "把 14 讲的配置解析函数改成 std::expected 版本，错误枚举分三类（格式错 / 越界 / 缺字段）；再给 CMake 目标加 -fno-exceptions 编译一遍，看哪些 try/catch 变成了编译错误、必须改写成返回码。"),
], note="提示：两个任务都要求留下「改之前 / 改之后」的真实报错原文，这是以后遇到同类问题的检索关键词。")

# ============ 24 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：并发与多线程", lecture=LEC)
rect(s, 0.62, 1.60, 12.08, 2.20, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.92, 11.3, 0.45, "16 · 并发与多线程", size=24, color=C["navy"], bold=True)
text(s, 1.00, 2.52, 11.3, 1.10,
     "std::thread 与 jthread · mutex / lock_guard / unique_lock / scoped_lock\n"
     "条件变量与生产者-消费者 · atomic 与内存序 · future / promise / async · 线程池",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.05, 12.08, 1.60,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("19 页那张表里，TSan 被标注为「16 讲实战」——数据竞争正是最难用 gdb 查的一类 bug：\n"
          "它不崩、不抛，只让结果偶尔错。本讲学到的观测思路（让工具在错误发生的那一刻告诉你）会原样搬到并发里。", {})],
        tone="blue", size=12.5)
text(s, 0.62, 6.15, 12.08, 0.5, "15 · 异常、错误处理与调试 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
