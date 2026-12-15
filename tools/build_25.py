# -*- coding: utf-8 -*-
"""生成 25-C++核心面试20题.pptx（40 页）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *          # noqa: F401,F403
from pptx.enum.text import PP_ALIGN

prs = new_deck()
TOTAL = 40
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "25-C++核心面试20题.pptx")
LEC = "LearningCPP · 最后一讲 · 40 页"


def rc(t, size, color=None):
    """把 `code` 拆成等宽 run；**bold** 留给 _md 处理。"""
    out = []
    for i, seg in enumerate(t.split("`")):
        if not seg:
            continue
        opt = {}
        if i % 2 == 1:
            opt = {"font": MONO, "size": size - 0.8}
        if color:
            opt["color"] = color
        out.append((seg, opt))
    return out


def ob(s, x, y, w, lines, size=9.0, label="实测（g++ 13.3 / x86-64）", accent=None):
    h = 0.40 + len(lines) * size * 1.45 / 72.0
    out_block(s, x, y, w, h, lines, size=size, label=label, accent=accent)
    return y + h


def right_blocks(s, x, y, w, blocks):
    for kind, payload, opt in blocks:
        opt = dict(opt or {})
        if kind == "code":
            y = code(s, x, y, w, payload, **opt)
        elif kind == "out":
            y = ob(s, x, y, w, payload, **opt)
        elif kind == "body":
            sz = opt.pop("size", 9.8)
            y = body(s, x, y, w, [rc(t, sz) for t in payload], size=sz, **opt)
        elif kind == "table":
            col_w = opt.pop("col_w")
            row_h = opt.pop("row_h", 0.38)
            size = opt.pop("size", 8.4)
            table(s, x, y, w, col_w, payload, size=size, row_h=row_h, **opt)
            y += row_h * len(payload)
        y += 0.16
    return y


def q_page(q):
    s = page(prs)
    text(s, M, 0.50, CW, 0.20, q["kicker"], size=10.6, color=P["orange"], bold=True)
    text(s, M, 0.72, CW, 0.44, q["q"], size=22.6, color=P["green"], bold=True)
    y = body(s, M, 1.22, CW, [[(q["a"], {})]], size=12.0, gap=0, lh=1.34)
    hairline(s, y + 0.09)
    y0 = y + 0.24

    yy = y0
    text(s, M, yy, 2.0, 0.22, "答案骨架", size=10.2, color=P["orange"], bold=True)
    yy += 0.25
    yy = body(s, M, yy, 6.35, [rc(p, 11.0) for p in q["points"]],
              size=11.0, gap=7, lh=1.36)
    if q.get("follow"):
        yy += 0.10
        text(s, M, yy, 2.0, 0.22, "追问", size=10.2, color=P["orange"], bold=True)
        yy += 0.23
        yy = body(s, M, yy, 6.35, [rc(t, 10.2, P["sub"]) for t in q["follow"]],
                  size=10.2, color=P["sub"], gap=4, lh=1.32)

    yb = right_blocks(s, 7.25, y0, 5.45, q["right"])

    quote(s, M, 5.98, 6.35, 0.56,
          rc("**在本课**  " + q["course"], 10.0), tone="green")
    quote(s, 7.25, 5.98, 5.45, 0.56,
          rc("**常见错答**  " + q["wrong"], 10.0))
    closing(s, q["takeaway"], prs, total=TOTAL)
    if yy > 5.92:
        print("WARN left overflow Q%02d  %.2f" % (q["num"], yy))
    if yb > 5.92:
        print("WARN right overflow Q%02d  %.2f" % (q["num"], yb))
    return q["note"]


def module_page(num, name, desc, questions, takeaway, lead):
    s = page(prs)
    text(s, M, 1.15, 3.0, 1.6, num, size=110, color=P["line"], bold=True)
    text(s, M, 3.38, 6.0, 0.26, "MODULE " + num + " · 4 题 · 约 12 分钟",
         size=10.4, color=P["orange"], bold=True)
    text(s, M, 3.66, 6.2, 0.60, name, size=28, color=P["green"], bold=True)
    rect(s, M, 4.40, 0.9, 0.035, fill=P["orange"])
    body(s, M, 4.60, 5.5, [[(desc, {})]], size=11.6, color=P["sub"])
    y = 1.58
    for qn, qt in questions:
        text(s, 7.35, y, 0.55, 0.24, "Q%02d" % qn, size=10.4,
             color=P["orange"], bold=True)
        text(s, 7.95, y - 0.03, 4.65, 0.30, qt, size=12.8, color=P["ink"], bold=True)
        y += 1.02
    quote(s, M, 5.98, CW, 0.56, [("**这一组的动作**  " + lead, {"size": 10.4})],
          tone="green")
    closing(s, takeaway, prs, total=TOTAL)
    return desc


# ================================================================== 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 7.2, 1.0, "C++ 核心面试 20 题", size=38, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 6.5, 0.68,
     "20 道题，5 个模块；每一道都能回到 P1–P4 的某一行代码。",
     size=14.5, color=P["sub"])
items = [
    ("先答，再看", "每题先给一句话答案，再展开机制与边界"),
    ("三样东西", "结论、一张机制图、一个「什么时候不成立」"),
    ("数字是实测的", "sizeof / 扩容 / 分配次数来自 tools/interview_lab"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 5.2, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.8, 0.24, d, size=11.2, color=P["sub"])
    y += 0.62

kx = 7.55
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("20", " 题", "5 个模块 × 4 题，覆盖对象模型到工程"),
        ("5", " 组", "对象 / 构造 / 多态 / STL / 并发与工程"),
        ("60", " 分钟", "通读一遍；第二遍只看题目自测")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.8, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i == 0 else P["green"]}),
          (unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.70, 4.6, 0.24, lab, size=10.6, color=P["sub"])
closing(s, "面试考的不是背了多少，是能不能把机制讲成一张图。", prs, total=TOTAL)
N01 = "开场先定调：这不是题库，是 20 次「把机制讲清楚」的练习。三个数字：20 题、5 组、60 分钟通读。提醒大家，后面每一页的实测数字都来自 tools/interview_lab，可以自己跑。"

# ================================================================== 02 用法
s = page(prs)
y0 = title(s, "00 · 用法", "先自己答，再翻页 —— 20 道题按同一个模子讲",
           "面试官不缺背答案的人，缺能把机制和取舍讲清楚的人。")
cols = [
    ("01", "先盖住答案", "看到题目，用 30 秒说结论；说不出来再看。能说出来的题，第二遍直接跳过。"),
    ("02", "每题只记三样", "一句话结论、一张机制图、一个边界 —— 边界就是「什么时候这个答案不成立」。"),
    ("03", "把「在本课」换成你的项目", "P1–P4 只是素材；面试时讲你自己写的那一段，数字要能解释来源。"),
]
for i, (n, t, d) in enumerate(cols):
    x = M + i * 4.10
    text(s, x, y0 + 0.10, 0.6, 0.24, n, size=10.4, color=P["faint"], bold=True)
    text(s, x, y0 + 0.40, 3.75, 0.30, t, size=14.5, color=P["green"], bold=True)
    body(s, x, y0 + 0.80, 3.75, [[(d, {})]], size=10.8, color=P["sub"])

text(s, M, 4.48, 4.0, 0.24, "回答顺序（每题都按这四步）",
     size=10.4, color=P["orange"], bold=True)
steps = [("结论", "先给一句话，别铺垫"), ("机制", "vptr / 控制块 / 扩容"),
         ("例子", "P1–P4 里的某一行"), ("边界", "什么时候不成立")]
for i, (t, d) in enumerate(steps):
    x = M + i * 3.08
    rect(s, x, 4.82, 2.82, 0.70, fill=P["wash"])
    rect(s, x, 4.82, 0.05, 0.70, fill=P["orange"] if i == 0 else P["green"])
    text(s, x + 0.18, 4.88, 2.5, 0.26, t, size=12.0, color=P["ink"], bold=True)
    text(s, x + 0.18, 5.16, 2.55, 0.24, d, size=9.6, color=P["sub"])
quote(s, M, 5.98, CW, 0.56,
      [("用法建议：第一遍通读 60 分钟；第二遍只看目录和题目自测；面试前一天只看「追问」和「常见错答」。",
        {"size": 11.2})])
closing(s, "先能一句话说清，再展开；展开时先讲机制，最后讲代价。", prs, total=TOTAL)
N02 = "讲使用方法：每题先自己答，再看答案。强调「边界」比「定义」值钱——能说出什么时候不成立，才是真懂。回答顺序固定四步：结论、机制、例子、边界。"

# ================================================================== 03 地图
s = page(prs)
y0 = title(s, "00 · 地图", "20 题，5 组，一条主线：从对象长什么样到怎么交付",
           "每组 4 题，前两题考机制，后两题考边界与取舍。")
rows = [
    ["模块", "四道题", "这一组在考什么"],
    ["01 对象与内存", "Q01 sizeof  Q02 多继承指针调整  Q03 new[] 与 cookie  Q04 对齐与 padding",
     "对象在内存里到底长什么样"],
    ["02 构造·拷贝·移动", "Q05 Rule of 0/3/5  Q06 std::move  Q07 RVO  Q08 noexcept 移动",
     "资源怎么进来、怎么传出去"],
    ["03 多态与类型", "Q09 虚调用  Q10 虚析构  Q11 重载重写隐藏  Q12 菱形继承与 dynamic_cast",
     "动态绑定的机制与边界"],
    ["04 模板与 STL", "Q13 模板与 ODR  Q14 容器选型  Q15 priority_queue  Q16 迭代器失效",
     "编译期机制与容器行为"],
    ["05 资源·并发·工程", "Q17 智能指针控制块  Q18 atomic 与内存序  Q19 条件变量与线程  Q20 头文件与 ABI",
     "现代 C++ 的日常：所有权、同步、构建"],
]
table(s, M, y0 + 0.10, CW, [1.95, 6.55, 3.58], rows, size=9.4, row_h=0.62)
body(s, M, 5.86, CW, [[("为什么是这 20 道：它们覆盖了 C++ 面试最常追问的五条线，且每一条都能在本课 P1–P4 里找到落点。",
                        {"color": P["sub"]})]], size=10.4)
closing(s, "先按组过一遍，再按题号自测 —— 地图比顺序更重要。", prs, total=TOTAL)
N03 = "过一遍地图：五组题分别对应对象模型、构造移动、多态、模板 STL、资源并发工程。告诉大家每组的前两题考机制，后两题考边界，复习时可以按组刷。"

# ================================================================== 04 评分
s = page(prs)
y0 = title(s, "01 · 评分", "同一个问题，三种回答，三个档",
           "以「虚函数怎么实现」为例：知道只是及格线，讲清机制、说清代价才是通过。")
levels = [
    ("知道", "「虚函数靠虚函数表实现。」", "背过定义，但画不出对象里有什么、表在哪、调用怎么发生。", P["faint"]),
    ("讲清", "「对象头有 vptr，指向按类共享的 vtable；调用是取 vptr、按固定槽位取地址、间接跳转。」",
     "能画出布局，能解释构造期为什么不会多态。", P["green"]),
    ("有取舍", "「虚调用多两次访存；热路径可以 final 去虚化、CRTP 或 variant + visit；代价是代码复杂度和编译期。」",
     "知道什么时候不该用，以及替代方案的代价。", P["orange"]),
]
for i, (t, said, why, color) in enumerate(levels):
    x = M + i * 4.10
    text(s, x, y0 + 0.08, 0.6, 0.24, "0%d" % (i + 1), size=10.4, color=color, bold=True)
    text(s, x, y0 + 0.36, 3.75, 0.32, t, size=17.0, color=color, bold=True)
    body(s, x, y0 + 0.82, 3.75, [[(said, {"color": P["ink"]})]], size=10.2, lh=1.38)
    body(s, x, y0 + 1.62, 3.75, [[(why, {"color": P["sub"]})]], size=9.8, lh=1.34)

text(s, M, 4.42, 6.0, 0.24, "面试官通常往这三个方向追问", size=10.4, color=P["orange"], bold=True)
probes = [("机制", "「它怎么实现的？」—— 要你画出布局或调用链"),
          ("边界", "「什么时候不成立？」—— 要你说出前提与反例"),
          ("取舍", "「还有别的办法吗？」—— 要你说出代价")]
for i, (t, d) in enumerate(probes):
    x = M + i * 4.10
    rect(s, x, 4.76, 3.82, 0.80, fill=P["wash"])
    rect(s, x, 4.76, 0.05, 0.80, fill=P["green"])
    text(s, x + 0.20, 4.84, 3.4, 0.26, t, size=12.2, color=P["ink"], bold=True)
    text(s, x + 0.20, 5.14, 3.45, 0.24, d, size=9.6, color=P["sub"])

quote(s, M, 5.98, CW, 0.56,
      [("三个减分项：把话说绝对（「一定」「所有」）、背术语不说人话、不知道装知道 —— 第三种最致命。",
        {"size": 11.0})])
closing(s, "能说出「什么时候不成立」，比背出定义高一档。", prs, total=TOTAL)
N04 = "评分标准分三档：知道、讲清、有取舍。用虚函数举例，让大家感受三种回答的差距。提醒三个减分项，尤其「不知道装知道」——面试官一问追问就露。"

# ================================================================== 模块一
N05 = module_page("01", "对象与内存", "对象在内存里长什么样：sizeof、对齐、vptr、数组 cookie。",
                  [(1, "空类 sizeof 是多少？"),
                   (2, "多继承下指针为什么会偏移？"),
                   (3, "new[] 为什么要 cookie？"),
                   (4, "内存对齐在优化什么？")],
                  "先能画出布局，再谈性能。",
                  "四题共用一步：先画出内存布局，再算偏移与开销。")

Q = []
Q.append(dict(
    num=1, kicker="Q01 · 对象与内存",
    q="空类 sizeof 是多少？加虚函数、加 int、加 static 各变成多少？",
    a="空类至少 1 字节（保证每个对象有唯一地址）；加虚函数多一个 vptr（64 位下 8 字节）；加 int 是 4；static 成员不占对象空间。",
    points=[
        "**为什么不是 0**：`new Empty[10]` 要能算出 10 个不同地址；标准要求完整对象 `sizeof >= 1`。",
        "**vptr**：有虚函数的类，对象里藏一个指向虚表的指针；`Poly` 8 字节，`PolyInt` 变成 16（vptr 8 + int 4 + pad 4）。",
        "**对齐**：`char + double + int` 是 24，不是 13 —— double 要 8 字节对齐，中间补 7，尾部补 4。",
        "**static**：在静态区，所有对象共享一份，不进 sizeof；空基类还能靠 EBO 不占空间（`unique_ptr` 只有一个指针）。",
    ],
    follow=[
        "空基类优化（EBO）是什么？为什么 `unique_ptr` 默认只有一个指针大？",
        "`sizeof` 和 `alignof` 分别回答什么问题？",
    ],
    course="P1 的 `FrameStats` 是 5 个 int + 3 个 float = 32 字节，一帧统计只占 32 字节，比 360 个 float 小两个数量级。",
    right=[
        ("code", """struct Empty {};
struct OneInt { int x; };
struct Poly { virtual ~Poly(); virtual int f(); };
struct PolyInt { virtual ~PolyInt(); int x; };
struct CharDoubleInt { char c; double d; int i; };
struct FrameStats { int seq, total, valid;
                    int dropped_zero, dropped_far;
                    float min_range, min_angle, mean; };""",
         {"size": 9.2, "line_pt": 11.8}),
        ("out", [
            "Empty            1     align 1",
            "OneInt           4     align 4",
            "Poly             8     align 8   <- vptr",
            "PolyInt         16     align 8   <- vptr + int + pad",
            "CharDoubleInt   24     align 8   <- 1 + 7 + 8 + 4 + 4",
            "FrameStats      32",
            "unique_ptr<A>    8     shared_ptr<A> 16",
        ], {"size": 8.8, "label": "实测：sizeof / alignof（-O0）"}),
    ],
    wrong="「空类是 0」「static 成员每个对象一份」—— 前者违反对象地址唯一，后者混淆了静态区。",
    takeaway="对象的大小，是布局、对齐、vptr 三件事加起来的结果。",
    note="Q1 从 sizeof 切入对象模型。先讲为什么不是 0，再讲 vptr 和对齐，最后 static 和 EBO。让学生记住：sizeof 不是背出来的，是按布局算出来的。",
))

Q.append(dict(
    num=2, kicker="Q02 · 对象与内存",
    q="多继承下 Derived* 转 Base2* 为什么指针值会变？C 有几张虚表？",
    a="每个多态基类子对象都要有自己的 vptr；B 子对象排在 A 之后，所以 C* 与 B* 指向不同地址，编译器转换时加偏移。",
    points=[
        "**布局**：`A` 子对象 @0（vptr@0、a@8），`B` 子对象 @16（vptr@16、b@24），`c` 填进 B 的尾部 padding @28，`sizeof(C)=32`。",
        "**两张表**：通过 `A*` 调 `f` 走 A-in-C 的表，通过 `B*` 调 `g` 走 B-in-C 的表；两个 override 分别填进两张表。",
        "**转换**：`static_cast<B*>(pc)` 编译期加 16；`reinterpret_cast<B*>(pc)` 不加，拿到野指针 —— 多继承下 `void*` 往返也必须用 `static_cast`。",
        "**虚继承**：菱形继承时祖先只留一份，通过 vbtable 存偏移，访问多一次间接寻址；构造由最派生类负责。",
    ],
    follow=[
        "为什么 `dynamic_cast` 能处理虚继承，而 `static_cast` 不行？",
        "多继承的真实代价是什么？为什么很多规范建议「组合优于继承」？",
    ],
    course="P2 的 `Filter` 是单继承、单虚表；`unique_ptr<Filter>` 删除 `LowPass` 时靠虚析构找到正确的析构函数。",
    right=[
        ("code", """struct A { int a = 1; virtual ~A() {} virtual int f(); };
struct B { int b = 2; virtual ~B() {} virtual int g(); };
struct C : A, B { int c = 3;
                  int f() override; int g() override; };

C obj;
C* pc = &obj;  A* pa = &obj;  B* pb = &obj;
// 布局：vptr@0  a@8  vptr@16  b@24  c@28
// sizeof(C) = 32；pb 比 pc 大 16 字节""",
         {"size": 9.0, "line_pt": 11.6}),
        ("out", [
            "sizeof(C) = 32   (char*)pb - (char*)pc = 16",
            "offsets: a=8  b=24  c=28",
            "vptr@A = 0x...a08   vptr@B = 0x...a38",
            "pa->f() = 10   pb->g() = 20",
        ], {"size": 8.8, "label": "实测：偏移与两张虚表"}),
    ],
    wrong="「指针转换不改变地址」「多继承就是多几张表，没什么代价」—— 指针调整和 this 偏移都是真实成本。",
    takeaway="多继承的第一个坑不是二义性，是指针值会变。",
    note="Q2 讲多继承布局。先给出实测偏移 16 和两张虚表，再讲 static_cast 与 reinterpret_cast 的区别。追问落到 void* 往返和虚继承。",
))

Q.append(dict(
    num=3, kicker="Q03 · 对象与内存",
    q="new/delete 和 malloc/free 差在哪？为什么 new[] 必须配 delete[]？",
    a="new = 分配 + 构造，delete = 析构 + 释放；malloc/free 只管字节。new[] 对非平凡析构类型会多分配一个隐藏的「元素个数」，delete[] 靠它逐个析构。",
    points=[
        "**语义**：`new T(args)` 先 `operator new(sizeof(T))` 再 placement new 构造，失败抛 `bad_alloc`；`malloc` 只给字节，失败返回 `nullptr`，不调构造。",
        "**cookie**：`new int[10]` 要 40 字节；`new X[10]`（X 有析构）要 48 字节，多 8 字节存元素个数 —— `delete[]` 才知道要析构 10 次。",
        "**混用是 UB**：`delete` 只析构一个对象，`delete[]` 才读 cookie；平凡析构类型通常不写 cookie，所以「有时没事」更危险。",
        "**placement new**：在已有内存上构造，必须手动调析构；C++17 起配合 `std::launder` 处理 const/union 复用。",
    ],
    follow=[
        "`operator new` 可以重载吗？`new` 失败会调 `new_handler` 吗？",
        "`std::make_shared` 为什么只分配一次？它和 `shared_ptr(new T)` 的差别是什么？",
    ],
    course="P4 的 `make_shared` 把对象和控制块放进同一块 `operator new` 内存，实测分配次数 1 次 vs 2 次。",
    right=[
        ("code", """int* p1 = new int[10];     // 40 字节，无 cookie
X*   p2 = new X[10];       // X 有析构：48 = 40 + 8
delete[] p2;               // 读 cookie，析构 10 次

// 语义对照
new T(args) == operator new(sizeof(T)) + 构造
delete p    == p->~T() + operator delete(p)
malloc(n)   == 只拿 n 字节，不构造、不抛异常

// placement new：在已有内存上构造
void* buf = ::operator new(sizeof(T));
T* obj = new (buf) T();    // 必须手动 obj->~T()""",
         {"size": 8.9, "line_pt": 11.5}),
        ("out", [
            "new int[10]       向分配器要了 40 字节",
            "new WithDtor[10]  向分配器要了 48 字节",
            "make_shared<W>    分配 1 次",
            "shared_ptr(new W) 分配 2 次",
        ], {"size": 8.8, "label": "实测：分配器收到的字节数"}),
    ],
    wrong="「delete 会自动判断是数组还是单个」「malloc 的内存可以用 delete」—— 两者都是 UB。",
    takeaway="new/delete 是「对象生命周期」，malloc/free 只是「字节」。",
    note="Q3 讲 new/delete 的语义差和数组 cookie。用实测的 40 vs 48 字节说明 cookie 存在；再提 placement new 和 launder。追问引到 make_shared 的一次分配。",
))

Q.append(dict(
    num=4, kicker="Q04 · 对象与内存",
    q="struct { char c; double d; int i; } 多大？内存对齐在优化什么？",
    a="24 字节：c@0，d@8（补 7），i@16，尾部补 4 到 8 的倍数。对齐让访存落在对齐的总线事务和单个 cache line 里，也是原子性与 SIMD 的前提。",
    points=[
        "**规则**：每个成员放在「自身大小」的倍数上；结构体大小是其最大对齐的倍数。重排成 `double, int, char` 只要 16 字节。",
        "**为什么**：x86 未对齐访问会慢（跨 cache line 要两次），ARM 上可能直接 fault；`std::atomic`、SSE/AVX 指令都要求对齐。",
        "**控制手段**：`alignas(64)` 让结构独占 cache line（避免 false sharing）；`#pragma pack(1)` 取消填充，协议解析常用但要付性能代价。",
        "**false sharing**：两个线程写同一 cache line 的不同变量，缓存一致性让这行来回失效 —— 把变量放到不同 cache line。",
    ],
    follow=[
        "为什么 `struct { char c; int i; }` 是 8 而不是 5？尾部 padding 能不能省？",
        "`alignas` 和 `__attribute__((aligned))` 有什么区别？",
    ],
    course="P3 的 `Grid` 用一维 `vector<char>` 存格子，`idx = y * width + x` —— 连续访问不跳行，是最简单的缓存友好。",
    right=[
        ("code", """struct Bad  { char c; double d; int i; };  // 24
struct Good { double d; int i; char c; };  // 16
static_assert(sizeof(Bad) == 24);

struct alignas(64) Counter {   // 独占一条 cache line
  std::atomic<long> v{0};
};

#pragma pack(push, 1)
struct Wire { uint8_t type; uint32_t len; };  // 5 字节
#pragma pack(pop)""",
         {"size": 9.0, "line_pt": 11.6}),
        ("out", [
            "CharDoubleInt  24  align 8",
            "  c@0  d@8  i@16   尾部 4 字节 padding",
            "重排为 double,int,char -> 16",
            "alignof(max_align_t) = 16",
        ], {"size": 8.8, "label": "实测：布局与重排"}),
    ],
    wrong="「对齐是为了省内存」（通常更费）「packed 永远更好」（牺牲性能与可移植性）。",
    takeaway="对齐是用一点内存，换访存次数和原子性。",
    note="Q4 讲对齐。先算 24，再讲重排成 16；解释对齐的三个理由，最后落到 false sharing 和 alignas。",
))

Q.append(dict(
    num=5, kicker="Q05 · 构造与移动",
    q="什么是 Rule of Three / Five / Zero？CsvWriter 为什么 = delete 拷贝？",
    a="只要类管理资源（析构要释放），就必须同时想清楚拷贝构造、拷贝赋值、移动构造、移动赋值；能全交给成员对象（unique_ptr、ofstream）就一个都不写 —— 这就是 Zero。",
    points=[
        "**Three**：析构、拷贝构造、拷贝赋值。编译器生成的是逐成员拷贝，会拷出两个句柄，析构时双重释放。",
        "**Five**：C++11 加移动构造/移动赋值；声明了任一，其余不会隐式生成 —— 要 `= default` 明确表态。",
        "**Zero**：成员都是 RAII 类型时，五个都不写，编译器生成的版本就是对的。",
        "**CsvWriter**：持有 `ofstream`，拷贝会让两个对象析构同一个文件；`= delete` 把错误从运行期挪到编译期。",
    ],
    follow=[
        "`= default` 和空函数体有什么区别？",
        "为什么移动构造最好标 `noexcept`？（Q08 展开）",
    ],
    course="P2 的 `CsvWriter` 五行代码里有两个 `= delete`；析构只 flush，close 交给 `ofstream` 自己的析构。",
    right=[
        ("code", """class CsvWriter {
 public:
  explicit CsvWriter(const std::string& path) : out_(path) {
    if (!out_) throw std::runtime_error("open");
  }
  ~CsvWriter() { if (out_) out_.flush(); }

  CsvWriter(const CsvWriter&) = delete;
  CsvWriter& operator=(const CsvWriter&) = delete;
  CsvWriter(CsvWriter&&) = default;
 private:
  std::ofstream out_;
};""",
         {"size": 9.0, "line_pt": 11.6, "highlight": {8, 9}}),
        ("body", [
            "**为什么不用裸 FILE\\***：忘记 fclose 不报错，等描述符耗尽才崩，崩的位置离出错点很远。",
            "**异常安全**：中途 throw，裸指针就漏了；RAII 对象在栈展开时自动析构。",
        ], {"size": 9.8, "gap": 5}),
    ],
    wrong="「写了析构就不用管拷贝」—— 最危险，会双重释放；「移动构造可以抛」—— 会让 vector 退回拷贝。",
    takeaway="五个特殊成员函数，要么全写，要么全不写。",
    note="Q5 讲 Rule of Three/Five/Zero。用 P2 的 CsvWriter 做例子，说明 delete 拷贝是把运行期 bug 挪到编译期。追问 default 与空函数体的区别。",
))

Q.append(dict(
    num=6, kicker="Q06 · 构造与移动",
    q="std::move 到底移动了什么？为什么被移动后的对象还能析构？",
    a="它什么都没移动，只是一个 static_cast<T&&>，把表达式变成右值，让重载决议选到移动构造/赋值。真正的「移动」是移动构造里逐个成员转移资源。",
    points=[
        "**值类别**：有名字的是左值；`std::move(x)` 的结果是将亡值（xvalue），但 `x` 本身还是左值 —— 所以可以 `std::move(x)` 两次（虽然没意义）。",
        "**移动后**：标准只要求「有效但未指定」—— 能析构、能重新赋值；不能假设它为空。`int` 被移动后值不变。",
        "**forward**：只在转发引用（`T&&` 且 T 被推导）里用；引用折叠 `& && -> &` 保留调用方的值类别。",
        "**小心**：对 `const T` 用 move 会退化成拷贝；对要返回的局部变量用 move 反而阻止 NRVO（Q07）。",
    ],
    follow=[
        "为什么 `std::move` 之后还能对对象赋值？标准对 moved-from 状态有什么要求？",
        "完美转发为什么需要 `std::forward`，直接 `std::move` 不行吗？",
    ],
    course="P2 的 `Pose` 是三个 double，移动和拷贝一样；真正从移动受益的是 `vector<float>`、`string` 这种持有堆内存的成员。",
    right=[
        ("code", """template <class T>
void swap(T& a, T& b) {
  T tmp = std::move(a);   // 只是 cast<T&&>
  a = std::move(b);
  b = std::move(tmp);
}

std::string s = "lidar";
std::string t = std::move(s);  // 搬走指针，s 变空
// 标准只保证 s「有效但未指定」：
// 能析构、能赋值；不要写 if (s.empty())

template <class T>
void f(T&& x) { g(std::forward<T>(x)); }  // 保留值类别""",
         {"size": 8.9, "line_pt": 11.5, "highlight": {3}}),
        ("body", [
            "**移动构造长什么样**：`ptr_(o.ptr_)`，然后把 `o.ptr_ = nullptr` —— 所有权转移，不是复制字节。",
        ], {"size": 9.8}),
    ],
    wrong="「std::move 会清空原对象」「所有类型 move 都比 copy 快」—— POD 就是逐字节拷贝。",
    takeaway="move 是类型转换，移动构造才是动作。",
    note="Q6 讲 move 的本质是 cast。强调 moved-from 是有效但未指定，不能依赖实现。再讲 forward 与引用折叠，最后提醒 const 和 return 两个坑。",
))

Q.append(dict(
    num=7, kicker="Q07 · 构造与移动",
    q="return x; 和 return std::move(x); 有什么区别？RVO 是强制的吗？",
    a="返回局部变量时编译器可以直接在调用方位置构造（NRVO，允许但非强制）；return std::move(x) 把 x 变成右值，反而阻止 NRVO，强制多一次移动。",
    points=[
        "**C++17 起**：返回纯右值（如 `return T();`）是强制复制消除，不经过拷贝/移动构造。",
        "**NRVO**：针对具名局部变量，标准仍允许编译器不做；`-fno-elide-constructors` 可以关掉。",
        "**实测（-O0）**：`return t` 0 拷贝 0 移动；`return std::move(t)` 1 次移动。",
        "**什么时候该 move**：返回成员变量、返回参数（不能 NRVO）、把资源交给别的对象时。",
    ],
    follow=[
        "返回 `std::unique_ptr` 为什么能成立？它不能拷贝。",
        "如果移动构造被 delete 了，`return t` 还能编译吗？",
    ],
    course="P2 的 `make_filter` 返回 `unique_ptr<Filter>`，`auto fl = make_filter(spec)` 全程没有拷贝，靠移动 + 消除。",
    right=[
        ("code", """struct Tracked {
  Tracked(const Tracked&) { ++copies; }
  Tracked(Tracked&&) noexcept { ++moves; }
};
Tracked make_local() {
  Tracked t;
  return t;              // NRVO：在调用方位置构造
}
Tracked make_move() {
  Tracked t;
  return std::move(t);   // 阻止 NRVO，强制移动
}""",
         {"size": 9.0, "line_pt": 11.6}),
        ("out", [
            "return t;          copies=0  moves=0",
            "return std::move   copies=0  moves=1",
        ], {"size": 9.0, "label": "实测：-O0，计数构造/移动"}),
        ("body", [
            "加 `-fno-elide-constructors` 后 `return t` 也会变成一次移动：NRVO 是优化，不是保证。",
        ], {"size": 9.4, "color": P["sub"]}),
    ],
    wrong="「return std::move 更快」（恰恰相反）「RVO 是优化，所以必须有拷贝构造」（C++17 起纯右值不需要）。",
    takeaway="不要给要返回的局部变量套 std::move。",
    note="Q7 讲 RVO/NRVO。用实测的 0 移动 vs 1 移动说明 return std::move 的害处；区分 C++17 强制消除（纯右值）和 NRVO（允许）。",
))

Q.append(dict(
    num=8, kicker="Q08 · 构造与移动",
    q="为什么移动构造最好标 noexcept？push_back 和 emplace_back 差在哪？",
    a="vector 扩容要保证强异常安全：如果移动可能抛，它宁可拷贝旧元素（拷贝失败原容器不变）；只有 noexcept 移动才会被采用。emplace_back 原地构造，省一次临时对象。",
    points=[
        "**实测**：64 个元素扩容，`noexcept` 移动 → 63 次移动 0 次拷贝；不标 → 63 次拷贝 0 次移动。",
        "**扩容**：libstdc++ 2 倍（1,2,4,…,1024），MSVC 1.5 倍；`reserve` 一次算准可省掉全部搬移。",
        "**emplace_back(args...)** 用 args 直接构造；`push_back(T(args))` 先构造再移动（可能被优化掉，但语义上多一步）。",
        "**不是永远更好**：`emplace_back` 对 `initializer_list` 有歧义、显式构造更难读、异常安全边界更难看。",
    ],
    follow=[
        "`vector<bool>` 为什么特殊？`&v[0]` 为什么编译不过？",
        "`reserve` 和 `resize` 的区别？`resize` 会构造元素吗？",
    ],
    course="P1 的 `ScanFrame::ranges` 每帧固定 360 个 float，先 `resize(360)` 再按 beam 写，比 360 次 `push_back` 少 8 次扩容。",
    right=[
        ("code", """struct Fast { Fast(Fast&&) noexcept {} };
struct Slow { Slow(Slow&&) {} };  // 未标 noexcept

std::vector<Slow> v;
for (int i = 0; i < 64; ++i) v.emplace_back();
// 扩容时为了强异常保证，改调用拷贝构造

std::vector<Fast> f;
f.reserve(64);              // 一次分配，后面不再搬
f.emplace_back();""",
         {"size": 9.0, "line_pt": 11.6}),
        ("out", [
            "noexcept 移动:   copies=0  moves=63",
            "无 noexcept 移动: copies=63 moves=0",
            "vector 容量: 1 2 4 8 16 32 64 ... 1024",
        ], {"size": 8.8, "label": "实测：64 元素扩容"}),
    ],
    wrong="「扩容是 2 倍，所以永远先 reserve 到最大」（浪费内存）「emplace_back 一定比 push_back 快」。",
    takeaway="noexcept 不是装饰，它决定 vector 走移动还是拷贝。",
    note="Q8 讲 noexcept 移动与扩容。实测 63 moves vs 63 copies 是最有说服力的数字；再讲 reserve 和 emplace_back 的边界。",
))

NOTES = [N01, N02, N03, N04, N05]
for q in Q[:4]:
    q_page(q)
    NOTES.append(q["note"])

# ================================================================== 模块二
N10 = module_page("02", "构造、拷贝与移动", "资源怎么进来、怎么传出去：RAII、move、RVO、扩容。",
                  [(5, "Rule of 0 / 3 / 5"),
                   (6, "std::move 做了什么"),
                   (7, "RVO 与 return move"),
                   (8, "noexcept 移动与扩容")],
                  "资源的所有权写清楚了，代码就短了。",
                  "四题共用一步：先说清所有权归谁，再说编译器替你做了什么。")
NOTES.append(N10)
for q in Q[4:]:
    q_page(q)
    NOTES.append(q["note"])


# ================================================================== Q09-Q12
Q = []
Q.append(dict(
    num=9, kicker="Q09 · 多态与类型",
    q="虚函数调用在汇编里发生了什么？构造函数里调虚函数为什么不会多态？",
    a="对象头存 vptr → 取 vtable → 按固定槽位取函数地址 → 间接调用。构造期 vptr 先指向当前类，进入派生类构造时才改写，所以基类构造里只能调到基类版本。",
    points=[
        "**汇编（-O2）**：`movq (%rdi), %rax; jmp *16(%rax)` —— 两次访存加一次间接跳转；偏移 16 是 `f` 在表里的槽位（前两个槽是析构 D1/D0）。",
        "**vtable 按类共享**：对象里只有 vptr；同一个槽位在派生类表里被替换成 override 的地址，这就是多态。",
        "**构造/析构期**：基类构造时 vptr 指向基类表；派生类成员还没构造，调派生版本会访问未初始化成员，所以标准规定不这么做。",
        "**override / final**：`override` 让签名写错编译失败；`final` 允许去虚化，编译器确认动态类型后可以内联。",
    ],
    follow=[
        "虚函数一定能内联吗？什么情况下编译器能去虚化？",
        "构造函数能不能是虚函数？为什么？",
    ],
    course="P2 的 `Filter::push` 是纯虚函数，`main` 只拿 `Filter*`；`LowPass` 和 `MovingAverage` 各自填自己的槽位。",
    right=[
        ("code", """// g++ -std=c++17 -O2 -S vcall.cpp
struct Base {
  virtual ~Base() = default;
  virtual int f(int x) const { return x + 1; }
};
struct Derived : Base {
  int f(int x) const override { return x * 2; }
};

int call_f(const Base* p, int x) { return p->f(x); }

// 生成的汇编（x86-64，-O2）：
//   movq  (%rdi), %rax   ; 取对象头的 vptr
//   jmp   *16(%rax)      ; 跳 vtable 偏移 16 的槽位""",
         {"size": 9.0, "line_pt": 11.6, "highlight": {12, 13}}),
        ("out", [
            "CtorBase() 里 who() -> Base",
            "构造完再调用 who() -> Derived",
        ], {"size": 9.0, "label": "实测：构造期虚调用"}),
    ],
    wrong="「每个对象一张虚表」（表按类共享）「虚调用一定慢很多」（可预测的间接跳转，通常只差几纳秒）。",
    takeaway="虚调用就是「取 vptr、查槽位、跳过去」三件事。",
    note="Q9 讲虚调用的汇编，两条指令足够震撼。再讲槽位和构造期 vptr 分阶段设置。追问落到去虚化与内联。",
))

Q.append(dict(
    num=10, kicker="Q10 · 多态与类型",
    q="为什么基类析构函数要写成 virtual？delete base_ptr 时发生了什么？",
    a="通过基类指针 delete 派生对象时，如果析构不是虚的，只调基类析构 → 派生类成员泄漏、行为未定义；虚析构让 delete 沿 vtable 调到派生类析构，再自动链回基类。",
    points=[
        "**非虚**：`delete p` 只做 `p->~Base()` 再释放内存，`Derived` 的 `vector` 等成员不析构 —— 未定义行为。",
        "**虚**：编译器通过 vptr 调到 `Derived::~Derived()`，它析构自己的成员后自动调用 `~Base()`。",
        "**规则**：要被多态使用的基类就把析构写虚；不打算被继承的类加 `final`。",
        "**shared_ptr 例外**：构造时记住删除器（类型擦除），基类析构非虚也能正确删除 —— 这是 `shared_ptr` 的机制，不是语言规则。",
    ],
    follow=[
        "析构函数可以是纯虚的吗？纯虚析构为什么还要给函数体？",
        "构造函数为什么不能是虚的？（Q09 已问，换角度：虚表什么时候建好？）",
    ],
    course="P2 的 `Filter` 第一行就是 `virtual ~Filter() = default;`，`unique_ptr<Filter>` 才能安全持有 `LowPass`。",
    right=[
        ("code", """struct Base {
  virtual ~Base() = default;   // 少了 virtual 会怎样？
  virtual void tick() = 0;
};
struct Derived : Base {
  std::vector<float> buf;      // 持有堆内存
  void tick() override {}
};

Base* p = new Derived;
delete p;   // 非虚析构：只调 ~Base，buf 不析构
            // → 内存泄漏 + 未定义行为""",
         {"size": 9.0, "line_pt": 11.6, "highlight": {2, 11}}),
        ("body", [
            "**判断标准**：这个类会不会被基类指针持有并 delete？会，就写虚析构。",
            "**代价**：多一个 vptr（如果本来没有），以及一次间接调用。",
        ], {"size": 9.8, "gap": 5}),
    ],
    wrong="「有虚函数就自动虚析构」（不会）「析构虚了会拖慢所有成员函数」（只影响析构调用）。",
    takeaway="多态基类的析构，必须是 virtual。",
    note="Q10 讲虚析构。用「delete base_ptr 只调基类析构」说明后果，再给规则；最后补 shared_ptr 删除器的例外，显示你读过实现。",
))

Q.append(dict(
    num=11, kicker="Q11 · 多态与类型",
    q="重载、重写、隐藏怎么区分？为什么不要重写带默认参数的虚函数？",
    a="重载是同一作用域同名不同参；重写是派生类覆盖基类虚函数（签名一致）；隐藏是派生类同名函数把基类所有同名重载挡住（不管参数）。默认参数静态绑定，虚函数体动态绑定。",
    points=[
        "**重载**：编译期按实参选；返回类型不参与重载决议。",
        "**重写**：运行期按动态类型选；基类函数必须是 virtual、签名一致（协变返回除外）；写 `override` 让编译器检查。",
        "**隐藏**：`Derived::g(double)` 会隐藏 `Base::g()` 和 `Base::g(int)`；要保留就 `using Base::g;`。",
        "**默认参数**：通过基类指针调用，默认参数取基类版本、函数体取派生版本 —— 最经典的坑。",
    ],
    follow=[
        "`override` 和 `final` 各解决什么问题？",
        "为什么 `using Base::f;` 能解决隐藏？名字查找发生在哪个阶段？",
        "同名静态成员算隐藏还是继承？（B09 有本机实测：两个独立计数器）",
    ],
    course="B09「同名成员的三种命运」讲过隐藏/重写/重载与 `using` 解法；P3 的 `GreaterF::operator()` 与 `std::greater` 是重载，`LowPass::push` 对 `Filter::push` 是重写，`override` 保证签名没错。",
    right=[
        ("code", """struct Base {
  virtual void f(int x = 10) const { /* ... */ }
  void g() {}
  void g(int) {}
};
struct Derived : Base {
  void f(int x = 20) const override { /* ... */ }
  void g(double) {}     // 隐藏 Base::g() 和 Base::g(int)
  // using Base::g;     // 想保留基类重载就加这句
};

Base* p = new Derived;
p->f();   // 默认参数取 10，函数体走 Derived::f""",
         {"size": 9.0, "line_pt": 11.6, "highlight": {10}}),
        ("body", [
            "**名字查找先于类型检查**：先找到 `Derived::g` 这个名字，就不再往基类找，所以所有 `g` 都被隐藏。",
            "**默认参数是签名的一部分**：虚函数表里只存函数地址，不存默认值。",
        ], {"size": 9.6, "gap": 5}),
    ],
    wrong="「参数不同就是重写」（那是隐藏或重载）「加了 virtual 就一定能重写」（签名不一致就是新函数）。",
    takeaway="默认参数看静态类型，虚函数体看动态类型。",
    note="Q11 讲 overload/override/hide 三个词。重点讲名字隐藏和默认参数的静态绑定，这两个是面试官最爱追问的细节。",
))

Q.append(dict(
    num=12, kicker="Q12 · 多态与类型",
    q="菱形继承的问题是什么？虚继承的代价？什么时候用 dynamic_cast？",
    a="菱形继承会让共同祖先出现两份 → 二义性和重复数据；虚继承让祖先只留一份，代价是 vbtable 间接寻址和构造顺序由最派生类负责。dynamic_cast 用于运行期安全向下转型，靠 RTTI 查表。",
    points=[
        "**菱形**：`D : B1, B2`，`B1 : A`，`B2 : A` → `D` 里有两份 `A`，`d.x` 二义。",
        "**虚继承**：`B1 : virtual A`、`B2 : virtual A` → 一份 `A`，偏移存在 vbtable；`sizeof` 变大，访问多一次间接。",
        "**dynamic_cast**：失败返回 `nullptr`（引用版抛 `bad_cast`）；要求基类多态（有虚函数）。",
        "**成本**：沿 RTTI 继承图查表；高频路径改用 `variant` + `visit` 或虚函数。很多项目用 `-fno-rtti` 直接禁掉。",
    ],
    follow=[
        "为什么 `dynamic_cast` 不能用于非多态类型？",
        "虚继承下为什么构造函数要由最派生类调用虚基类的构造函数？",
    ],
    course="P4 的插件与回调组大量用多态，但每帧 360 束的热路径里没有一处 `dynamic_cast`。",
    right=[
        ("code", """struct A { int x; };
struct B1 : virtual A {};
struct B2 : virtual A {};
struct D : B1, B2 {};      // 只有一份 A

Base* p = get();
if (auto* d = dynamic_cast<Derived*>(p)) d->work();
// 失败时 d == nullptr；引用版抛 std::bad_cast""",
         {"size": 9.0, "line_pt": 11.6}),
        ("table", [
            ["cast", "什么时候用", "代价 / 风险"],
            ["static_cast", "相关类型的编译期转换", "不检查，错了是 UB"],
            ["dynamic_cast", "多态类型向下转型", "查 RTTI，慢；可返回空"],
            ["const_cast", "去掉 const", "改真正 const 对象是 UB"],
            ["reinterpret_cast", "位重解释 / 与 C 互操作", "最危险，几乎不该用"],
        ], {"col_w": [1.35, 2.15, 1.95], "size": 8.2, "row_h": 0.42}),
    ],
    wrong="「虚继承是为了省内存」（通常更费）「dynamic_cast 就是 static_cast 加个检查」（机制完全不同）。",
    takeaway="多继承要会画布局，向下转型要能说出代价。",
    note="Q12 讲菱形继承与虚继承的代价，再落到 dynamic_cast。右侧用四种 cast 的对照表，把「什么时候用哪个」一次说清。",
))

# ================================================================== 模块三
N20 = module_page("03", "多态与类型系统", "动态绑定的机制与边界：虚表、虚析构、名字隐藏、菱形继承。",
                  [(9, "虚调用与构造期虚调用"),
                   (10, "虚析构与 delete"),
                   (11, "重载 / 重写 / 隐藏"),
                   (12, "菱形继承与 dynamic_cast")],
                  "动态多态不是魔法，是一张表和一个指针。",
                  "四题共用一步：先画出 vptr 与虚表，再谈边界与取舍。")
NOTES.append(N20)
for q in Q:
    q_page(q)
    NOTES.append(q["note"])

# ================================================================== Q13-Q16
Q = []
Q.append(dict(
    num=13, kicker="Q13 · 模板与 STL",
    q="为什么模板的定义要写在头文件里？inline、static、ODR 各管什么？",
    a="模板在实例化时才生成代码，编译器需要看到完整定义；每个用到它的 .cpp 都会生成一份，靠 ODR 与链接器的 COMDAT 合并。inline 允许每 TU 一份相同定义；static 把名字限制在本 TU。",
    points=[
        "**模板**：头文件放定义；或用 `extern template` 抑制重复实例化，在一个 .cpp 显式实例化。",
        "**ODR**：类、内联函数、模板允许每个 TU 有一份相同定义；非内联函数和全局变量整个程序只能一个定义。",
        "**inline 变量（C++17）**：头文件里定义全局常量不违反 ODR，header-only 库常用。",
        "**static 的三种含义**：局部静态（生命周期到程序结束）、文件作用域（内部链接）、类静态成员（属于类；C++17 起可 `inline static`）。",
    ],
    follow=[
        "类里的 `static const int` 为什么有时不用类外定义，有时必须？",
        "头文件里定义非 inline 全局变量会怎样？（链接期 multiple definition）",
    ],
    course="P3 的 `RingBuffer<T, N>` 整个写在头文件；P1 的 `laser_scan.cpp` 里定义、头文件只放声明 —— 两种链接模型。",
    right=[
        ("code", """// ring_buffer.hpp —— 模板定义整个放头文件
template <class T, std::size_t N>
class RingBuffer {
 public:
  void push(const T& v) { /* ... */ }
 private:
  std::vector<T> buf_;
};
// 每个包含它的 .cpp 都会实例化一份，靠 ODR 合并

// 只想实例化一次：
//   ring_buffer.hpp: extern template class RingBuffer<int, 24>;
//   ring_buffer.cpp: template class RingBuffer<int, 24>;""",
         {"size": 8.9, "line_pt": 11.5}),
        ("body", [
            "**为什么模板不能放 .cpp**：编译 `main.cpp` 时只看到声明，链接器找不到 `RingBuffer<int,24>::push` 的符号。",
            "**inline 首先是链接属性**，其次才是「建议内联」。",
        ], {"size": 9.6, "gap": 5}),
    ],
    wrong="「模板放 .cpp 只要声明了就行」（链接期 undefined reference）「inline 只是优化建议」（它改变链接规则）。",
    takeaway="模板是「用的时候才生成」，所以定义必须让用的人看见。",
    note="Q13 讲模板与 ODR。先说清模板实例化模型，再讲 inline 的链接含义和 static 的三种用法。追问落在 static const 成员的定义规则。",
))

Q.append(dict(
    num=14, kicker="Q14 · 模板与 STL",
    q="vector / deque / list / map / unordered_map 怎么选？",
    a="先看访问模式：连续遍历和随机访问选 vector；两端进出选 deque；中间频繁插删且要稳定迭代器选 list；有序查找选 map；只要平均 O(1) 查找选 unordered_map。",
    points=[
        "**vector**：连续内存、缓存最友好、尾部摊还 O(1)；中间插删 O(n)。默认从它开始选。",
        "**deque**：分段连续，`push_front` O(1)，没有 `capacity()`/`reserve`，迭代器更重。",
        "**list**：每节点一次分配、指针跳转缓存不友好；`splice` O(1) 是它少数不可替代的场景。",
        "**map vs unordered_map**：红黑树 O(log n) 最坏稳定且有序；哈希平均 O(1)、最坏 O(n)，要 `reserve` 和 `max_load_factor`，节点更大。",
    ],
    follow=[
        "`unordered_map` 的 `operator[]` 为什么会插入元素？只查不改该用什么？",
        "为什么说「小数据量时 map 常常比 unordered_map 快」？",
    ],
    course="P3 的 `g_score` 用 `unordered_map<int,double>`（只存走过的格子），`open` 用 `vector` 底的 `priority_queue`。",
    right=[
        ("table", [
            ["容器", "结构", "查找", "插删", "什么时候用"],
            ["vector", "连续数组", "O(1)", "尾 O(1) / 中 O(n)", "默认选择；遍历、缓存友好"],
            ["deque", "分段数组", "O(1)", "两端 O(1)", "队列、双端进出"],
            ["list", "双向链表", "O(n)", "已知位置 O(1)", "splice、稳定迭代器"],
            ["map", "红黑树", "O(log n)", "O(log n)", "有序、最坏稳定"],
            ["unordered_map", "哈希桶", "平均 O(1)", "平均 O(1)", "只查键、不要求顺序"],
        ], {"col_w": [1.15, 1.05, 0.80, 1.20, 1.25], "size": 8.4, "row_h": 0.58}),
    ],
    wrong="「list 插删 O(1) 所以总比 vector 快」（找位置 O(n) + 缓存不友好）「unordered_map 一定比 map 快」。",
    takeaway="容器选型先问访问模式，再问最坏情况。",
    note="Q14 用一张表把五种容器一次对比。强调 vector 是默认选择，list 只有 splice 等少数场景；map 与 unordered_map 的取舍要能说到最坏情况和内存。",
))

Q.append(dict(
    num=15, kicker="Q15 · 模板与 STL",
    q="priority_queue 默认是大顶堆还是小顶堆？比较器怎么写？",
    a="默认 std::less → 大顶堆；要小顶堆传 std::greater<T> 或自定义仿函数，让「优先级低」的比较返回 true（即 a.f > b.f）。",
    points=[
        "**模板签名**：`priority_queue<T, Container=vector<T>, Compare=less<T>>`；`top()` 是「最大」的那个。",
        "**仿函数**：`struct GreaterF { bool operator()(const Node& a, const Node& b) const { return a.f > b.f; } };` —— 比较器回答「a 是否排在 b 后面」。",
        "**不能改堆内元素**：没有 `update()`；改 key 只能再 push 一条，出队时用 `closed` 丢掉旧条目（P3 实测 10 条）。",
        "**建堆**：一次 `make_heap` O(n)；逐个 push 是 O(n log n)。",
    ],
    follow=[
        "`priority_queue` 的 `top()` 为什么返回 const 引用？",
        "如果要支持 decrease-key，该换什么数据结构？",
    ],
    course="P3 的 `GreaterF` 就是这三行；写反了不报错，只是 A* 变成「先扩最远的」。",
    right=[
        ("code", """struct Node { int idx; double g, f; };
struct GreaterF {                 // 小顶堆：f 小的先出
  bool operator()(const Node& a, const Node& b) const {
    return a.f > b.f;             // 写反就成大顶堆
  }
};
std::priority_queue<Node, std::vector<Node>, GreaterF> open;
open.push({s, 0.0, h(s)});
while (!open.empty()) {
  Node cur = open.top(); open.pop();  // top 是 f 最小的
  if (closed[cur.idx]) continue;      // 旧条目
  ...
}""",
         {"size": 9.0, "line_pt": 11.6, "highlight": {4}}),
        ("out", [
            "priority_queue<int> 弹出: 5 4 3 1 1",
            "（默认 less -> 大顶堆）",
        ], {"size": 9.0, "label": "实测：默认比较器"}),
    ],
    wrong="「传 greater 得到大顶堆」（反了）「priority_queue 支持删除任意元素」（不支持）。",
    takeaway="比较器的方向，决定堆顶是谁。",
    note="Q15 讲 priority_queue 的比较器。默认大顶堆，要小顶堆得让比较器反过来；再讲没有 update 接口，所以 A* 里靠 closed 丢旧条目。",
))

Q.append(dict(
    num=16, kicker="Q16 · 模板与 STL",
    q="vector 插入、map 删除、unordered_map rehash 各让什么失效？",
    a="vector 扩容让所有迭代器/指针/引用失效，erase 让被删位置及之后失效；map/set 删除只让被删的那个失效；unordered_map rehash 让迭代器失效，但引用/指针仍有效（节点没搬）。",
    points=[
        "**规则来源**：容器有没有搬动元素、有没有重新哈希。",
        "**vector**：`push_back` 可能扩容 → 全部失效；`reserve(n)` 提前避免；`erase` 返回下一个有效迭代器。",
        "**map**：节点式，插入不影响其他迭代器；`erase(it)` 只失效 `it`，循环里写 `it = m.erase(it)`。",
        "**unordered_map**：rehash 只改桶数组，节点本身不动 → 引用/指针有效，迭代器失效。",
    ],
    follow=[
        "范围 for 里 `v.push_back` 为什么危险？怎么避免？",
        "`std::sort` 为什么要求随机访问迭代器？`list` 为什么用自己的 `sort`？",
    ],
    course="P3 主循环里遍历邻居、往 `open` push，不持有 `open` 的迭代器 —— 自然避开了失效问题。",
    right=[
        ("code", """std::vector<int> v{1, 2, 3};
auto it = v.begin();
v.push_back(4);        // 可能扩容 → it 失效（UB）
v.reserve(16);         // 提前分配，之后指针稳定

std::map<int, int> m;
for (auto it = m.begin(); it != m.end(); )
  it = m.erase(it);    // 只失效被删的那个

std::unordered_map<int, int> h;
h.reserve(1024);       // rehash：迭代器失效，引用仍有效

v.erase(std::remove(v.begin(), v.end(), 2), v.end());""",
         {"size": 8.9, "line_pt": 11.5}),
        ("body", [
            "**erase-remove**：`remove` 只是把要保留的元素往前挪，不删容器；必须再 `erase` 一次。",
        ], {"size": 9.4}),
    ],
    wrong="「map 删除一个元素会让其他迭代器失效」「unordered_map 扩容后引用也失效」。",
    takeaway="先问容器有没有搬元素，再问迭代器会不会失效。",
    note="Q16 讲迭代器失效。按容器分类：vector 扩容全失效、map 只失效被删、unordered_map rehash 迭代器失效但引用有效。补 erase-remove 惯用法。",
))

# ================================================================== 模块四
N30 = module_page("04", "模板与 STL", "编译期机制与容器行为：ODR、选型、堆、迭代器失效。",
                  [(13, "模板与 ODR"),
                   (14, "容器选型"),
                   (15, "priority_queue 比较器"),
                   (16, "迭代器失效")],
                  "STL 的每个行为，都能从它的数据结构推出来。",
                  "四题共用一步：先说数据结构，再说编译期规则与失效条件。")
NOTES.append(N30)
for q in Q:
    q_page(q)
    NOTES.append(q["note"])

# ================================================================== Q17-Q20
Q = []
Q.append(dict(
    num=17, kicker="Q17 · 资源、并发与工程",
    q="unique_ptr 为什么是零开销？shared_ptr 的控制块里有什么？",
    a="unique_ptr 的默认删除器是空类，靠 EBO 不占空间，大小就是一个指针；shared_ptr 是「对象指针 + 控制块指针」两个指针，控制块里有强/弱计数、删除器、分配器。",
    points=[
        "**实测**：`sizeof(unique_ptr<A>)=8`，`sizeof(shared_ptr<A>)=16`。",
        "**控制块**：强计数（析构对象）、弱计数（析构控制块）、删除器、分配器；`make_shared` 把对象和控制块放一块内存（1 次分配 vs 2 次），但 `weak_ptr` 会让整块内存等到弱计数归零才释放。",
        "**循环引用**：`a->next=b; b->next=a` → 强计数各 2，离开作用域都不析构；用 `weak_ptr` 打破。",
        "**线程安全**：引用计数的增减是原子的；但同一个 `shared_ptr` 对象的读写、以及所指对象的访问都不是。",
    ],
    follow=[
        "`enable_shared_from_this` 为什么在构造函数里调用会抛 `bad_weak_ptr`？",
        "`shared_ptr` 能管理数组吗？`unique_ptr<T[]>` 呢？",
    ],
    course="P2 的 `make_filter` 返回 `unique_ptr<Filter>`，两个轮子各一个实例 —— 所有权唯一、不共享，所以不用 `shared_ptr`。",
    right=[
        ("code", """auto p = std::make_shared<Widget>(1);  // 1 次分配
std::weak_ptr<Widget> w = p;
p.reset();       // 对象析构，控制块还在
                 // w.expired() == true
w.reset();       // 控制块这时才释放

struct Node { std::shared_ptr<Node> next; };
a->next = b;  b->next = a;  // 强计数各 2
                            // 谁都不析构

struct Bad : std::enable_shared_from_this<Bad> {
  Bad() { shared_from_this(); }  // 抛 bad_weak_ptr
};""",
         {"size": 8.9, "line_pt": 11.5}),
        ("out", [
            "sizeof(unique_ptr<A>) = 8",
            "sizeof(shared_ptr<A>) = 16",
            "shared_ptr(new Widget): 分配 2 次",
            "make_shared<Widget>:    分配 1 次",
            "循环引用: use_count 2 / 2",
        ], {"size": 8.8, "label": "实测：大小、分配次数、循环引用"}),
    ],
    wrong="「make_shared 一定省内存」（对象大且有 weak_ptr 时内存会延迟释放）「shared_ptr 线程安全，所以对象访问也安全」。",
    takeaway="unique_ptr 管独占，shared_ptr 管共享，weak_ptr 管观察。",
    note="Q17 讲两种智能指针的实现差异。用 sizeof 8/16 和分配次数 1/2 建立直觉，再讲控制块、循环引用、enable_shared_from_this 的坑。",
))

Q.append(dict(
    num=18, kicker="Q18 · 资源、并发与工程",
    q="std::atomic 和 volatile 有什么区别？memory_order 怎么选？",
    a="volatile 只保证每次都从内存读、不被优化掉，不保证原子性和顺序；atomic 保证原子性与可见性，还能指定内存序。计数用 relaxed；「写数据 → 置标志」用 release/acquire；不确定就用默认 seq_cst。",
    points=[
        "**volatile 的用途**：MMIO 寄存器、信号处理里的 `sig_atomic_t`；它不是线程同步工具。",
        "**atomic**：`load/store/fetch_add/compare_exchange`；默认 `seq_cst` 是最严的全序，最贵也最不容易错。",
        "**release/acquire**：写方 `store(release)`，读方 `load(acquire)` 看到标志为 true 后，之前写的所有数据都可见（happens-before）。",
        "**relaxed**：只保证该变量自身的原子性，不建立跨变量顺序；适合统计计数器。",
    ],
    follow=[
        "`atomic<bool>` 一定 lock-free 吗？怎么查？",
        "`compare_exchange` 的 CAS 循环怎么写？失败时 `expected` 会怎样？",
    ],
    course="P4 节点用单线程 executor，回调串行执行，所以统计成员不需要锁 —— 先确定线程模型，再决定要不要同步。",
    right=[
        ("code", """std::atomic<bool> ready{false};
int payload = 0;
// 写线程：先写数据，再 release 发布
payload = 42;
ready.store(true, std::memory_order_release);
// 读线程：acquire 看到 true，之前的写都可见
if (ready.load(std::memory_order_acquire))
  assert(payload == 42);      // 不会失败
// 统计计数器：只求原子，不求顺序
hits.fetch_add(1, std::memory_order_relaxed);""",
         {"size": 8.8, "line_pt": 11.2}),
        ("table", [
            ["内存序", "保证什么", "什么时候用"],
            ["relaxed", "只保证本变量原子", "计数器、统计"],
            ["release / acquire", "配对建立 happens-before", "发布数据 / 取数据"],
            ["seq_cst（默认）", "全局单一顺序", "拿不准时就用它"],
        ], {"col_w": [1.55, 1.95, 1.95], "size": 8.2, "row_h": 0.38}),
    ],
    wrong="「volatile 可以代替 atomic」「atomic 变量之间的操作一定按代码顺序执行」（relaxed 不保证）。",
    takeaway="先问「要不要顺序」，再问「要不要原子」。",
    note="Q18 讲 atomic 与 volatile 的区别，重点在内存序。用「写数据再置标志」这个最经典的发布模式讲 release/acquire，计数器讲 relaxed，默认 seq_cst。",
))

Q.append(dict(
    num=19, kicker="Q19 · 资源、并发与工程",
    q="条件变量为什么必须配合谓词循环？std::thread 析构时会发生什么？",
    a="wait 可能虚假唤醒，也可能在「检查完条件、进入等待」之间错过通知，所以必须 wait(lock, pred) 循环检查；std::thread 析构时如果还 joinable，会直接 std::terminate。",
    points=[
        "**三件套**：`mutex` + `condition_variable` + 谓词；`wait(lock, pred)` 内部就是 `while(!pred()) wait(lock);`。",
        "**为什么不用忙等/sleep**：忙等浪费 CPU；`sleep_for` 要么睡过头要么醒太早。",
        "**线程生命周期**：必须 `join()` 或 `detach()`；C++20 `std::jthread` 析构自动 join + `stop_token`。",
        "**通知时机**：改完共享状态（持锁）再 `notify_one`；不持锁 notify 也可以，但要注意丢失唤醒。",
    ],
    follow=[
        "`notify_one` 和 `notify_all` 怎么选？",
        "为什么条件变量要搭配 mutex，而不能单独用？",
    ],
    course="P4 的节点用单线程 executor，回调串行执行；P2 的滤波器每个实例一份状态 —— 都是「先避免共享」，再谈同步。",
    right=[
        ("code", """std::mutex m;
std::condition_variable cv;
std::queue<Task> q;
bool stop = false;

// 消费者
std::unique_lock<std::mutex> lk(m);
cv.wait(lk, [&]{ return stop || !q.empty(); });
if (stop && q.empty()) return;
Task t = std::move(q.front());
q.pop();
lk.unlock();

// 生产者
{ std::lock_guard<std::mutex> g(m); q.push(t); }
cv.notify_one();""",
         {"size": 8.9, "line_pt": 11.5, "highlight": {9}}),
        ("body", [
            "**谓词版 wait 等价于**：`while (!pred()) cv.wait(lk);` —— 每次醒来都重新检查。",
            "**丢通知**：先检查条件、还没进入 wait 时通知到了，就会永远睡下去；谓词 + 持锁修改状态能避免。",
        ], {"size": 9.6, "gap": 5}),
    ],
    wrong="「wait 只会在 notify 时醒」（会虚假唤醒）「thread 析构会自动 join」（直接 terminate）。",
    takeaway="条件变量永远配谓词；线程永远要 join 或 detach。",
    note="Q19 讲条件变量与线程生命周期。谓词循环的两个理由：虚假唤醒和丢失唤醒。再强调 thread 析构不 join 会 terminate，提 C++20 jthread。",
))

Q.append(dict(
    num=20, kicker="Q20 · 资源、并发与工程",
    q="为什么改了类的私有成员，也要重编所有包含它的文件？PImpl 解决了什么？",
    a="头文件里的类定义决定了 sizeof、成员偏移和内联函数的代码；改私有成员会改变对象布局，旧的目标文件按旧偏移访问就是 ABI 不兼容。PImpl 把实现藏到指针后面，头文件只留一个指针，布局不变。",
    points=[
        "**编译单元**：每个 `.cpp` 独立编译；`#include` 是文本替换，头文件变了，所有包含它的 TU 都要重编。",
        "**ODR / 链接**：声明告诉编译器「有这个东西」，定义由链接器找；缺定义是链接错误，重复定义是 ODR 违反。",
        "**ABI**：名字修饰（`extern \"C\"` 关闭）、对象布局、虚表布局、异常传播、`std::string` 的实现（SSO 布局改过，C++11 ABI 分界）。",
        "**PImpl**：`class Foo { struct Impl; std::unique_ptr<Impl> p_; };` 头文件只依赖指针；代价是一次间接寻址 + 一次堆分配。",
    ],
    follow=[
        "为什么 `extern \"C\"` 能让 C 调用 C++ 函数？哪些东西不能跨这个边界？",
        "如果只想改实现不想动头文件，除了 PImpl 还有什么办法？",
    ],
    course="P4 的 `laserlib` 导出 target + 头文件；`install(EXPORT)` 保证 consumer 拿到同一份布局 —— 只拷头文件不拷库，链接期就会炸。",
    right=[
        ("code", """// foo.h
class Foo {
 public:
  void api();
 private:
  int a_;              // 改成 long → sizeof 变
  std::string name_;   // 布局也变
};                     // 所有包含它的 .cpp 都要重编

// PImpl：头文件只暴露一个指针
class Foo {
 public:
  void api();
 private:
  struct Impl;
  std::unique_ptr<Impl> p_;
};""",
         {"size": 8.9, "line_pt": 11.2, "highlight": {11}}),
        ("body", [
            "**代价**：每次调用多一次指针跳转；构造时多一次堆分配；实现类要定义在 .cpp 里（析构函数也得在 .cpp 定义）。",
            "**收益**：改实现不重编调用方，头文件依赖大幅减少，ABI 稳定。",
        ], {"size": 9.6, "gap": 5}),
    ],
    wrong="「私有成员改了不影响调用方」（布局变了就影响）「头文件只是声明，改了进去也不影响」。",
    takeaway="头文件是 ABI 的一部分，不是注释。",
    note="Q20 讲编译链接与 ABI。从「改私有成员为什么重编」切入，讲 TU、ODR、名字修饰和 PImpl 的取舍。最后回到 P4 的 install/EXPORT。",
))

# ================================================================== 模块五
N40 = module_page("05", "资源、并发与工程", "现代 C++ 的日常：所有权、同步、构建与 ABI。",
                  [(17, "智能指针与控制块"),
                   (18, "atomic 与内存序"),
                   (19, "条件变量与线程"),
                   (20, "头文件、链接与 ABI")],
                  "写到能交付，才算真的会。",
                  "四题共用一步：先讲清机制，再讲清工程上的代价。")
NOTES.append(N40)
for q in Q:
    q_page(q)
    NOTES.append(q["note"])

# ================================================================== 加分项 1
s = page(prs)
y0 = title(s, "加分项 1 · 对象模型", "虚表里到底存了什么：offset、typeinfo、函数指针",
           "Itanium ABI（GCC/Clang）下，vtable 前两个槽不是函数地址。")
body(s, M, y0 + 0.08, 6.2, [
    [("**槽位**：-2 是 offset-to-top（多继承时调整 this），-1 是 typeinfo 指针，0 起才是虚函数；虚析构占两个槽（D1 完整对象版、D0 删除版）。", {})],
    [("**派生类表**：先复制基类表的槽位，再把 override 的槽替换成自己的函数地址；多继承时每个基类子对象各有一张表。", {})],
    [("**RTTI**：`typeid` 取的就是 -1 槽；`dynamic_cast` 沿继承图查表，失败返回 `nullptr`（引用版抛 `bad_cast`）；`-fno-rtti` 后两者都不可用。", {})],
    [("**看反汇编**：虚调用是 `mov (%rdi), %rax; jmp *16(%rax)` —— 偏移 16 就是 `f` 的槽位。", {})],
], size=11.0, gap=10)
yb = code(s, 7.25, y0 + 0.02, 5.45, """struct Base {
  virtual ~Base() = default;
  virtual int f() const { return 1; }
};
struct Derived : Base {
  int f() const override { return 2; }
};

void dump(const Base& b) {
  const std::type_info& ti = typeid(b);
  char* n = abi::__cxa_demangle(ti.name(), 0, 0, 0);
  std::printf("%s\\n", n);
}""", size=9.0, line_pt=11.6)
yb = ob(s, 7.25, yb + 0.16, 5.45, [
    "Base    -> typeid(b).name() = 4Base",
    "Derived -> typeid(b).name() = 7Derived",
    "sizeof(Base)=8  sizeof(Derived)=8",
], size=8.8, label="实测：typeid 的修饰名与还原")
quote(s, M, 5.98, CW, 0.56,
      [("面试官问「虚表里有什么」，能答出 offset 和 typeinfo 的人，通常也读得懂反汇编。", {"size": 11.2})])
closing(s, "虚表不是一张函数指针数组，是对象模型的一张地图。", prs, total=TOTAL)
NOTES.append("加分项一：虚表布局。讲清 -2/-1 槽、派生类表怎么替换槽位、RTTI 从哪来，以及 -fno-rtti。能讲到这一层，Q9 就明显比只背「虚表」的人高一档。")

# ================================================================== 加分项 2
s = page(prs)
y0 = title(s, "加分项 2 · 手写题", "手写一个 shared_ptr：三条不变量",
           "拷贝加一、析构减一、减到零才 delete —— 其余都是围绕这三句的工程细节。")
yb = code(s, M, y0 + 0.02, 7.30, """template <class T>
class SharedPtr {
 public:
  explicit SharedPtr(T* p = nullptr)
      : p_(p), n_(p ? new std::atomic<long>(1) : nullptr) {}
  SharedPtr(const SharedPtr& o) : p_(o.p_), n_(o.n_) {
    if (n_) n_->fetch_add(1, std::memory_order_relaxed);
  }
  SharedPtr& operator=(SharedPtr o) { swap(o); return *this; }
  ~SharedPtr() {
    if (n_ && n_->fetch_sub(1, std::memory_order_acq_rel) == 1) {
      delete p_;  delete n_;
    }
  }
  T* get() const { return p_; }
  long use_count() const { return n_ ? n_->load() : 0; }
  void swap(SharedPtr& o) noexcept {
    std::swap(p_, o.p_);  std::swap(n_, o.n_);
  }
 private:
  T* p_;
  std::atomic<long>* n_;
};""", size=8.6, line_pt=10.8, highlight={7, 11})
body(s, 8.20, y0 + 0.04, 4.5, [
    [("**三条不变量**", {"bold": True, "color": P["orange"]})],
    [("拷贝构造加一；析构减一；减到零才 `delete p_`。", {})],
    [("**copy-and-swap**", {"bold": True, "color": P["orange"]})],
    [("参数按值传：先拷贝，失败不影响 `*this`；自赋值也安全。", {})],
    [("**还差什么**", {"bold": True, "color": P["orange"]})],
    [("`weak_ptr`（弱计数）、删除器（类型擦除）、`make_shared`（合并分配）、别名构造、数组特化。", {})],
    [("**线程边界**", {"bold": True, "color": P["orange"]})],
    [("计数原子；对象访问不原子 —— 那是调用方的事。", {})],
], size=9.8, gap=3)
quote(s, M, 5.98, CW, 0.56,
      [("写不出来别慌：先说三条不变量，再写构造/拷贝/析构，最后补 copy-and-swap —— 面试官看的是顺序。", {"size": 10.8})])
closing(s, "手写智能指针，考的是所有权，不是模板语法。", prs, total=TOTAL)
NOTES.append("加分项二：手写 shared_ptr。先讲三条不变量，再带读代码：拷贝加一、析构减一、copy-and-swap。最后主动说还差什么（weak_ptr、删除器、make_shared），显示知识边界。")

# ================================================================== 加分项 3
s = page(prs)
y0 = title(s, "加分项 3 · 并发", "内存序：发布一帧激光数据",
           "「写数据 → 置标志 → 读标志 → 读数据」是 release/acquire 最典型的用法。")
body(s, M, y0 + 0.08, 6.2, [
    [("**happens-before**：同一线程内 sequenced-before；release store 与读到它的 acquire load 建立 synchronizes-with，于是 ① 对 ④ 可见。", {})],
    [("**为什么 relaxed 不行**：编译器/CPU 可以重排两个无关变量的访问；relaxed 只保证 `ready` 自身原子，不建立跨变量顺序。", {})],
    [("**seq_cst**：全局单一顺序，默认；代价是内存屏障。先写对，profile 确认瓶颈再放松。", {})],
    [("**实践**：用 `std::atomic` 而不是 `volatile`；用 `atomic_thread_fence` 只在确实需要时。", {})],
], size=11.0, gap=10)
yb = code(s, 7.25, y0 + 0.02, 5.45, """std::atomic<bool> ready{false};
int payload = 0;

// 写线程
payload = 42;                                  // ①
ready.store(true, std::memory_order_release);  // ②

// 读线程
while (!ready.load(std::memory_order_acquire)) {} // ③
assert(payload == 42);                         // ④ 一定成立""",
           size=9.0, line_pt=11.6, highlight={5, 9})
yb = ob(s, 7.25, yb + 0.16, 5.45, [
    "// 错法：两处都用 relaxed",
    "payload = 42;",
    "ready.store(true, std::memory_order_relaxed);",
    "// 读线程可能看到 ready==true，payload 仍是 0",
], size=8.8, label="对照：relaxed 为什么不建立顺序", accent=P["orange"])
quote(s, M, 5.98, CW, 0.56,
      [("能画出「谁先于谁」的箭头，内存序就不用背了：release 是箭头起点，acquire 是箭头终点。", {"size": 11.0})])
closing(s, "内存序是「可见性」的规则，不是「原子性」的规则。", prs, total=TOTAL)
NOTES.append("加分项三：内存序。用发布一帧数据讲 release/acquire，再给 relaxed 的反例。强调先写对（默认 seq_cst），再优化；能画出 happens-before 箭头就足够了。")

# ================================================================== 现场写代码 1
s = page(prs)
y0 = title(s, "现场写代码 1 · Rule of Five", "手写 String：把五个特殊成员函数写全",
           "面试官看的是：自赋值、异常安全、移动后状态、new[]/delete[] 配对。")
yb = code(s, M, y0 + 0.02, 7.30, """class String {
 public:
  String(const char* s = "") : n_(std::strlen(s)), p_(new char[n_ + 1]) {
    std::memcpy(p_, s, n_ + 1);
  }
  String(const String& o) : n_(o.n_), p_(new char[n_ + 1]) {
    std::memcpy(p_, o.p_, n_ + 1);
  }
  String(String&& o) noexcept : n_(o.n_), p_(o.p_) {
    o.p_ = nullptr;  o.n_ = 0;
  }
  String& operator=(String o) { swap(o); return *this; }
  ~String() { delete[] p_; }
  void swap(String& o) noexcept {
    std::swap(n_, o.n_);  std::swap(p_, o.p_);
  }
 private:
  std::size_t n_;
  char* p_;
};""", size=8.8, line_pt=11.0, highlight={12, 14})
body(s, 8.20, y0 + 0.04, 4.5, [
    [("**自赋值**：`s = s` 走 copy-and-swap，先拷贝再交换，安全。", {})],
    [("**异常安全**：先 `new` 成功再改成员；失败原对象不变。", {})],
    [("**移动后**：`o.p_ = nullptr`，`delete[] nullptr` 是合法的。", {})],
    [("**配对**：`new[]` 配 `delete[]`，不能配 `delete`。", {})],
    [("**加分**：`noexcept` 移动、`swap`、`c_str()`、`operator<<`。", {})],
    [("**不必写**：SSO —— 说清「标准库做了，手写不要求」即可。", {})],
], size=9.8, gap=5)
quote(s, M, 5.98, CW, 0.56,
      [("顺序建议：构造函数 → 析构 → 拷贝构造 → 拷贝赋值（copy-and-swap）→ 移动构造；每写一个说一句为什么。", {"size": 10.6})])
closing(s, "五个函数写全，String 就成立；写不全，就是双重释放。", prs, total=TOTAL)
NOTES.append("现场写代码一：String。提醒学生按顺序写：构造、析构、拷贝、赋值、移动；赋值用 copy-and-swap 一举解决自赋值和异常安全。边写边说出每个决定的理由。")

# ================================================================== 现场写代码 2
s = page(prs)
y0 = title(s, "现场写代码 2 · 并发", "手写有界队列：生产者-消费者",
           "三个考点：谓词等待、两把条件变量、退出时 notify_all。")
yb = code(s, M, y0 + 0.02, 7.30, """template <class T>
class BoundedQueue {
 public:
  explicit BoundedQueue(std::size_t cap) : cap_(cap) {}
  void push(T v) {
    std::unique_lock<std::mutex> lk(m_);
    not_full_.wait(lk, [&]{ return q_.size() < cap_ || stop_; });
    if (stop_) return;
    q_.push(std::move(v));  not_empty_.notify_one();
  }
  bool pop(T& out) {
    std::unique_lock<std::mutex> lk(m_);
    not_empty_.wait(lk, [&]{ return !q_.empty() || stop_; });
    if (q_.empty()) return false;
    out = std::move(q_.front());  q_.pop();
    not_full_.notify_one();
    return true;
  }
 private:
  std::mutex m_;
  std::condition_variable not_full_, not_empty_;
  std::queue<T> q_;
  std::size_t cap_;
  bool stop_ = false;
};""", size=8.6, line_pt=10.8, highlight={7, 13})
body(s, 8.20, y0 + 0.04, 4.5, [
    [("**谓词**：`wait(lk, pred)` 防虚假唤醒和丢通知。", {})],
    [("**两把条件变量**：队列满等 `not_full_`，空等 `not_empty_`；共用一个会互相误唤醒。", {})],
    [("**notify 时机**：改完队列再 notify；持锁 notify 合法，但唤醒的线程要再等锁。", {})],
    [("**退出**：`stop_ = true` 后 `notify_all()` 两个条件变量，否则消费者永远睡。", {})],
    [("**C++20**：`std::jthread` + `stop_token` 可以省掉手写 stop_。", {})],
], size=9.8, gap=5)
quote(s, M, 6.06, CW, 0.54,
      [("写完自查：有没有在 wait 外层写 if？有没有在持锁时 notify_all？stop 时两个 cv 都叫醒了吗？", {"size": 10.6})])
closing(s, "并发题先讲不变量（队列不空/不满），再写条件变量。", prs, total=TOTAL)
NOTES.append("现场写代码二：有界队列。先讲不变量：push 等不满、pop 等不空；再写代码。重点问三个自查：谓词、两个 cv、退出 notify_all。")

# ================================================================== 速查 1
def rapid(title_txt, rows, takeaway, page_note):
    s = page(prs)
    y0 = title(s, "速查 · 30 秒一题", title_txt,
               "答不上来的，回到对应 Q 号；能一句话说清就够。")
    table(s, M, y0 + 0.02, CW, [2.65, 6.05, 3.38], rows,
          size=8.6, row_h=0.36)
    closing(s, takeaway, prs, total=TOTAL)
    return page_note


N = rapid("语言与对象（12 问）", [
    ["问题", "一句话答案", "坑 / 追问"],
    ["const 和 constexpr 区别", "const 可运行期初始化；constexpr 要求编译期可求值，隐含 const", "constexpr 函数也能运行期调用"],
    ["#define 和 const 区别", "宏是文本替换，无类型无作用域；const 有类型检查", "宏参数会被多次求值"],
    ["引用和指针的区别", "引用必须绑定、不可改绑、无空引用；指针可空可改", "引用不是对象，不能取「引用的引用」"],
    ["四种 cast 各管什么", "static 相关类型；dynamic 多态转型；const_cast 去 const；reinterpret 位重解释", "后两个尽量不用"],
    ["数组和指针的区别", "数组 sizeof 是整个数组；传参后退化成指针", "void f(int a[10]) 就是 int*"],
    ["strlen 和 sizeof 区别", "strlen 运行期数到 \\0；sizeof 编译期含 \\0", "对指针用 sizeof 只有 8"],
    ["static 的四种含义", "局部静态 / 文件作用域 / 类静态成员 / 类静态函数", "局部静态 C++11 起线程安全"],
    ["成员初始化顺序", "按声明顺序，不按初始化列表顺序", "-Wreorder 会警告"],
    ["explicit 干什么", "禁止隐式转换和拷贝初始化", "单参构造、转换运算符"],
    ["mutable 什么时候用", "const 成员函数里仍要改的成员：缓存、互斥量", "逻辑 const 与物理 const"],
    ["构造和析构顺序", "基类 → 成员 → 自身构造；析构相反", "成员按声明顺序构造"],
    ["为什么用 nullptr", "NULL 可能是 0，重载会选 int；nullptr 是 nullptr_t", "模板转发里更安全"],
], "速查不是新知识，是自测的索引。", "速查一：12 个语言与对象小题。让学生盖住中间一列自测；答不出的回到对应 Q 号，不在这里展开。")
NOTES.append(N)

N = rapid("现代 C++ 与工程（12 问）", [
    ["问题", "一句话答案", "坑 / 追问"],
    ["auto 会去掉什么", "引用和顶层 const；要保留用 decltype(auto) 或 auto&", "auto x = v[0] 可能拷贝"],
    ["结构化绑定是什么", "C++17 把 pair / tuple / 结构体拆成名字", "绑定的是成员的引用"],
    ["optional / variant 何时用", "可空值 / 类型安全的 union", "访问 variant 用 std::visit"],
    ["string_view 的坑", "不拥有内存，悬空即 UB；不保证 \\0 结尾", "别返回局部 string 的 view"],
    ["std::function 的开销", "类型擦除，可能堆分配 + 间接调用", "热路径用模板或函数指针"],
    ["lambda 捕获 [=] 的坑", "C++17 前捕 this，C++17 起捕 *this", "明确 [this] 或 [=, this]"],
    ["线程安全单例怎么写", "局部静态变量（Meyers Singleton），C++11 起初始化线程安全", "还要考虑析构顺序与测试替换"],
    ["内存泄漏怎么查", "ASan / Valgrind；先看所有权，再上工具", "-fsanitize=address,leak"],
    ["reserve 和 resize 区别", "reserve 只改容量；resize 改 size 并构造元素", "resize 后可直接下标写"],
    ["vector<bool> 有什么特殊", "位压缩代理，不能取地址，不是真正容器", "并发写不同位会竞争"],
    ["<=> 和 concepts 是什么", "C++20 三路比较 / 编译期约束", "面试提一句即可，别硬扯"],
    ["为什么局部静态线程安全", "C++11 保证只初始化一次，编译器插入 guard", "后续修改仍要自己同步"],
], "能答出 8 成，C++ 基础就过关了。", "速查二：现代 C++ 与工程小题。提醒不要每个都展开，面试时点到为止；能接住追问才是加分。")
NOTES.append(N)

# ================================================================== 策略
s = page(prs)
y0 = title(s, "面试策略", "把 P1–P4 讲成一段项目经历",
           "面试官问「你做过什么」，你要给的不是课程名，是问题、动作和数字。")
text(s, M, y0 + 0.06, 5.0, 0.24, "30 秒模板", size=10.4, color=P["orange"], bold=True)
body(s, M, y0 + 0.38, 5.55, [
    [("**背景**：一套离线机器人日志工具链 —— 激光、里程计、栅格地图。", {})],
    [("**任务**：把脏数据变成可解释的数字：统计、轨迹、搜索。", {})],
    [("**行动**：拆库、RAII、多态、CMake 导出、包成 ROS2 节点。", {})],
    [("**结果**：4136/4320 有效；闭合 0.401 → 0.252；A* 82 次扩展；4 条 gtest 全绿。", {})],
], size=10.6, gap=7)
body(s, M, y0 + 2.60, 5.55, [
    [("**三条提醒**：数字要能解释来源；说清取舍（为什么不用 shared_ptr）；说「我」不说「我们」。", {"color": P["sub"]})],
], size=9.8)
rows = [
    ["面试官可能问", "你接哪一讲", "关键数字"],
    ["你写过什么 C++ 项目？", "P1–P4 全景", "4320 行 / 600 行 / 400 格"],
    ["RAII 用过吗？", "P2 CsvWriter", "五个 writer 无一处 close()"],
    ["多态怎么用？", "P2 Filter", "五组配置一张表"],
    ["模板 / STL 呢？", "P3 RingBuffer / 堆", "82 次扩展、10 条旧条目"],
    ["怎么保证可复用？", "P4 install/EXPORT", "4 条 gtest、数值逐位一致"],
]
table(s, 6.75, y0 + 0.06, 5.95, [2.05, 1.75, 2.15], rows,
      size=8.8, row_h=0.58)
quote(s, M, 5.98, CW, 0.56,
      [("面试官不指望你做过火箭；他看的是：这件事里哪些决定是你做的，为什么，结果怎么量。", {"size": 11.0})])
closing(s, "项目不在多，在能不能被追问三层还站得住。", prs, total=TOTAL)
NOTES.append("策略页：把 P1–P4 讲成项目。给 30 秒模板：背景、任务、行动、结果；再给一张「面试官问 → 你接哪一讲」的对照表。提醒说「我」不说「我们」。")

# ================================================================== 复习计划
s = page(prs)
y0 = title(s, "复习计划", "7 天，把 20 题过两遍",
           "第一遍按模块读，第二遍只抽题自测；每天留 20 分钟出声讲。")
rows = [
    ["天", "内容", "当天产出 / 自测"],
    ["Day 1", "Q01–Q04 对象与内存", "白纸画出 sizeof 与多继承布局"],
    ["Day 2", "Q05–Q08 构造、拷贝、移动", "能解释 63 moves vs 63 copies"],
    ["Day 3", "Q09–Q12 多态与类型", "默写虚调用两条汇编指令"],
    ["Day 4", "Q13–Q16 模板与 STL", "说出三种迭代器失效"],
    ["Day 5", "Q17–Q19 智能指针与并发", "手写 20 行 shared_ptr"],
    ["Day 6", "Q20 + 两道手写题", "String / 有界队列各写一遍"],
    ["Day 7", "模拟面：抽 5 题", "每题 60 秒，录音回听"],
]
table(s, M, y0 + 0.06, 7.30, [0.85, 3.15, 3.30], rows, size=9.2, row_h=0.48)
text(s, 8.20, y0 + 0.06, 4.5, 0.24, "自测清单", size=10.4, color=P["orange"], bold=True)
body(s, 8.20, y0 + 0.38, 4.5, [
    [("□ 每题能用一句话答出结论", {})],
    [("□ 能画出至少 5 张机制图", {})],
    [("□ 能说出 5 个「什么时候不成立」", {})],
    [("□ 能手写 String 与 shared_ptr", {})],
    [("□ 能用 P1–P4 讲一个 60 秒项目", {})],
    [("□ 被追问三层不慌", {})],
], size=10.4, gap=8)
quote(s, M, 5.98, CW, 0.56,
      [("自测方法：在题号上打勾，答不出的回到对应页；第二遍只过没打勾的题。", {"size": 11.0})])
closing(s, "计划不是给别人看的，是让你在面试前一天知道该看什么。", prs, total=TOTAL)
NOTES.append("复习计划：7 天怎么过 20 题。第一天到第六天按模块，第七天模拟面抽 5 题录音。右侧自测清单可以当打卡用；第二遍只过没打勾的题。")

# ================================================================== 参考资料
s = page(prs)
y0 = title(s, "参考资料", "题目怎么挑的，数字从哪来",
           "按高频程度与本课覆盖度挑选，不按某一家公司的题库；所有数字可复现。")
refs = [
    ("huihut/interview", "github.com/huihut/interview", "38k+ stars 的 C/C++ 面试知识地图：语言、STL、OS、网络、链接装载。用来对照覆盖面。"),
    ("cppreference", "en.cppreference.com", "语言规则与标准库的最终裁判：RVO、memory_order、容器失效规则都以它为准。"),
    ("ISO C++ FAQ", "isocpp.org/wiki/faq", "语义边界的权威问答：构造期虚调用、moved-from 状态、ODR 都有明确说法。"),
    ("C++ Core Guidelines", "isocpp.github.io/CppCoreGuidelines", "工程实践与取舍：RAII、所有权、规则集；用来回答「为什么这样写」。"),
    ("Effective Modern C++", "Scott Meyers, 2014", "移动语义、智能指针、并发 42 条；Q05–Q19 的很多说法来自这里。"),
    ("本课 P1–P4 + interview_lab", "docs/LearningCPP/P1…P4 · tools/interview_lab", "所有 sizeof、偏移、扩容、分配次数的实测出处；命令见 README。"),
]
y = y0 + 0.06
for name, url, why in refs:
    text(s, M, y, 0.30, 0.24, "·", size=16, color=P["orange"], bold=True)
    text(s, M + 0.22, y - 0.02, 3.35, 0.26, name, size=12.0, color=P["ink"], bold=True)
    text(s, M + 3.65, y + 0.02, 3.55, 0.22, url, size=8.8, color=P["blue"], font=MONO)
    text(s, M + 7.30, y - 0.01, 4.75, 0.24, why, size=9.4, color=P["sub"])
    y += 0.66
quote(s, M, 5.98, CW, 0.56,
      [("检索时间 2026-12；版本基线 g++ 13.3 / x86-64 / libstdc++，换平台布局可能不同，方法不变。", {"size": 10.6})])
closing(s, "先看权威资料，再看面经；顺序反了会被带偏。", prs, total=TOTAL)
NOTES.append("参考资料页：说明题目怎么挑的——高频 + 本课覆盖度，不按某家公司题库。列六个来源，强调 cppreference 和 Core Guidelines 是最终裁判，面经只用来对照。")

# ================================================================== 收尾
s = page(prs)
y0 = title(s, "最后一页", "面试的最后一公里，是把你知道的讲成对方能复述的",
           "20 题只是地图；真正上场，靠的是你自己的那几句话。")
body(s, M, y0 + 0.18, 5.9, [
    [("**先说结论**：一句话能让对方点头，再展开。", {})],
    [("**讲成图**：vptr、控制块、扩容、happens-before —— 能画出来的，才算真懂。", {})],
    [("**说清边界**：什么时候不成立、代价是什么、替代方案是什么。", {})],
], size=12.2, gap=14)
body(s, 6.85, y0 + 0.18, 5.5, [
    [("**下一步**：", {"bold": True})],
    [("把 P1–P4 里你最熟的一讲，压缩成 60 秒的项目讲述；再找同学互相追问三层。", {})],
], size=12.0, gap=8)
quote(s, M, y0 + 2.72, CW, 0.70,
      [("25 讲到此结束 —— 接下来是你自己的项目、自己的数字、自己的取舍。", {"size": 12.4})])
out_block(s, M, 5.40, CW, 0.78, [
    "$ cd tools/interview_lab && g++ -std=c++17 -O0 probe.cpp -o probe && ./probe",
    "$ g++ -std=c++17 -O2 -S vcall.cpp -o vcall.s   # 看虚调用的两条指令",
], size=8.6, label="想自己复算这些数字（tools/interview_lab）", accent=P["green"])
closing(s, "20 题不是终点：能把它们讲成自己的话，才是。", prs, total=TOTAL)
NOTES.append("收尾：回到三件事——先说结论、讲成图、说清边界。布置作业：把最熟的一讲压成 60 秒项目讲述，互相追问三层。最后提醒 interview_lab 可以复算所有数字。")

# ================================================================== notes + save
for slide, note in zip(prs.slides, NOTES):
    slide.notes_slide.notes_text_frame.text = note

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst), "notes:", len(NOTES))
