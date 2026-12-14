# -*- coding: utf-8 -*-
"""生成 24-附录-C++十三个坑实测.pptx（附录 A，20 页）。

这一讲不是新知识,是对前面 24 讲做的一次"取证"：
  1. 24 个 pptx 里 413 个代码块全抽出来,用真编译器过一遍（tools/audit_code.py）
  2. 13 个"讲得出、但不好证明"的点做成可复现实验（tools/cpp_lab/,13 个 cpp）
  3. 每个坑一页：左边是能编过的代码,右边是本机真实输出

所有数字来自 tools/cpp_lab/OBSERVED.txt（g++ 11.4 -O2,x86_64,2 vCPU）。
本机测不出来的（x86 上的 relaxed 重排、严格别名）,页内明写「测不出」,不编数据。

排版约定：代码行硬限 78 字符（9.0 pt,内宽 6.05 in）；
输出块高度按行数算（ob()）；正文一律用 body() 估高,下界 6.52 in。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import decklib_paper as _DP
from decklib_paper import *
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ---- decklib 的 text() 不解析反引号,本讲正文大量用反引号标代码名,统一去掉
_orig_text = _DP.text


def _no_tick(t):
    if isinstance(t, str):
        return t.replace("`", "")
    if isinstance(t, tuple):
        return (_no_tick(t[0]), t[1] if len(t) > 1 else {})
    if isinstance(t, list):
        return [_no_tick(x) for x in t]
    return t


def text(s, x, y, w, h, runs, **kw):
    return _orig_text(s, x, y, w, h, _no_tick(runs), **kw)


_DP.text = text
_orig_table = _DP.table


def table(s, x, y, w, col_w, rows, **kw):
    return _orig_table(s, x, y, w, col_w,
                       [[_no_tick(c) for c in r] for r in rows], **kw)


_DP.table = table

prs = new_deck()
TOTAL = 23
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "24-附录-C++十三个坑实测.pptx")
LEC = "附录 A · 审查与实测 · 全 24 讲之后"


def pit(no, name, sub):
    s = page(prs)
    return s, title(s, "%s · 坑" % no, name, sub)


def ob(s, x, y, w, lines, label="实测输出", accent=None, size=9.0):
    """out_block,高度按行数算,返回底部 y。"""
    h = 0.44 + len(lines) * (size * 1.52 / 72.0)
    out_block(s, x, y, w, h, lines, size=size, label=label,
              accent=accent or P["teal"], gap=1.2)
    return y + h


# ================================================================== 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 9.6, 1.0, "把「讲清楚」换成「跑给你看」", size=38,
     color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 8.6, 0.72,
     "24 讲里有些话是结论。这一讲把结论逐条变成能复现的实验：\n"
     "413 个代码块真编译，13 个坑真跑一遍。", size=15.0, color=P["sub"])
items = [
    ("413 块代码，30 处编不过", "26 个不是源码，3 个是片段，1 个是真错 —— 已修"),
    ("13 个坑，13 个可复现程序", "每个 40–90 行，一条命令跑出本文所有输出"),
    ("两处老实说「测不出」", "x86 上 relaxed 重排与严格别名都不现形"),
]
y = 4.34
for t_, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 5.4, 0.26, t_, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 6.4, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.90
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("413", "块", "24 个 pptx 里抽出的代码块"),
        ("13", "个", "可复现实验，带真实输出"),
        ("1", "处", "真错：npos 少了 std::string::")]):
    kpi(s, kx + 0.28, 1.72 + i * 1.62, 4.3, big, unit, lab, big_size=34)
closing(s, "这一讲的目标只有一个：让前面每一句断言的出处都能被指出来。",
        prs, total=TOTAL)


# ================================================================== 02 位置
s = page(prs)
y0 = title(s, "00 · 位置", "附录不是补充知识，是把前面的话补上证据",
           "24 讲讲完，回头看一遍：哪些是查过手册的，哪些是本机跑过的。")
body(s, M, y0 + 0.02, 6.05, [
    ("前面 24 讲的写法", {"bold": True, "color": P["green"]}),
    ("体系是完整的。但很多页只有一句结论，比如「std::move 不移动」"
     "「没有虚析构会泄漏」。结论对，读者却没法验证。", {}),
    ("", {}),
    ("这一讲补的三件事", {"bold": True, "color": P["green"]}),
    ("① 审查：413 个代码块送进真编译器，看有没有糊弄过去的错。", {}),
    ("② 实测：13 个最容易被讲成口号的点，各写一个能跑的程序。", {}),
    ("③ 标注：本机测不出来的，写「测不出」并说明原因。", {}),
], size=12.0, gap=6)
quote(s, 7.00, y0 + 0.02, 5.70, 1.46,
      [("为什么值得单独做一讲：", {"bold": True, "color": P["orange"]}),
       ("代码块是教学材料里最容易烂的部分 —— 改版时没人会重新编一遍。"
        "把「能不能编过」变成一条脚本，以后每次改课件都能顺手验。", {})],
      size=11.4)
fy = y0 + 1.66
text(s, 7.00, fy, 5.70, 0.26, "审查工具的判定分档（不是「编不过 = 错」）",
     size=12.0, color=P["ink"], bold=True)
rows = [
    ["判定", "含义", "块数"],
    ["OK / OK(f)", "补头文件编过 / 包一层函数体编过", "47 / 22"],
    ["ROS", "用 rclcpp、tf2，本机无 ROS2", "56"],
    ["NUZ", "输出块、目录树、命令行、概念标签", "32"],
    ["CTX", "只缺上下文（自定义类型、外层变量）", "226"],
    ["SYN / SEM", "语法 / 语义错误 —— 真要修的", "30"],
]
table(s, 7.00, fy + 0.32, 5.70, [1.00, 3.80, 0.90], rows, size=9.4, row_h=0.45,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT])
closing(s, "判定分档的意义：把「片段」和「错误」分开，才不会被 226 条噪声淹掉那 30 条。",
        prs, total=TOTAL)


# ================================================================== 03 结果
s = page(prs)
y0 = title(s, "00 · 结果", "30 处「编不过」里只有 1 处是真错",
           "把 30 条逐条重读，按「它到底是不是源码」归类。")
rows = [
    ["归类", "条数", "长什么样", "处理"],
    ["不是源码：JSON", "4", "launch.json / tasks.json 的片段", "误判"],
    ["不是源码：命令行", "6", "-DCMAKE_PREFIX_PATH=… 、cmake …", "误判"],
    ["不是源码：输出块", "7", "0、200 ms、/scan、回调耗时", "误判"],
    ["不是源码：概念标签", "6", "jthread、vector / deque、[=] [&]", "误判"],
    ["教学片段（有意为之）", "3", "顶层 if、只有 for 头、只声明", "保留"],
    ["真错：npos 未限定", "1", "if (eq == npos) 缺 std::string::", "已修"],
    ["环境抖动（重跑即过）", "3", "zig 缓存写入失败等", "忽略"],
]
table(s, M, y0 + 0.02, 8.00, [2.30, 0.75, 3.85, 1.10], rows, size=9.6,
      row_h=0.44, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])
quote(s, M, y0 + 3.62, 8.00, 0.98,
      [("读法：", {"bold": True, "color": P["orange"]}),
       ("30 这个数字没有意义，有意义的是「只有 1 条需要改」。反过来说，"
        "如果一个课件的 SYN 占比超过两成，那一定是生成器写错了，不是代码写得深。", {})],
      size=11.0)
text(s, 8.95, y0 + 0.02, 3.75, 0.26, "分布（按讲次）", size=12.0,
     color=P["ink"], bold=True)
body(s, 8.95, y0 + 0.38, 3.75, [
    ("11 / 12 讲：容器与数据结构", {"bold": True}),
    ("标记最多（7 条），全是「只有循环头」「只有 struct 成员」这类片段 —— "
     "这两讲本来就用短片段讲结构。", {}),
    ("", {}),
    ("18 讲：rclcpp 基础", {"bold": True}),
    ("标记 5 条，全是 /scan、200 ms 这类话题名与耗时。", {}),
], size=10.6, gap=5)
closing(s, "审查的价值不在抓错，而在把「哪些编不过是可以接受的」写成规则。",
        prs, total=TOTAL)


# ================================================================== 04 真错
s = page(prs)
y0 = title(s, "00 · 真错", "npos 是一个静态成员，不是全局名字",
           "第 14 讲「三版对照」里，C++03 与 C++17 两栏都写了 if (eq == npos)。")
code(s, M, y0 + 0.02, 5.85,
     'auto eq = line.find(\'=\');\n'
     'if (eq == npos) continue;                // ✗ 编不过：npos 不在作用域\n'
     'if (eq == std::string::npos) continue;   // ✓ 静态成员必须带类名',
     size=9.2, highlight=[2])
yy = ob(s, 7.05, y0 + 0.02, 5.65,
        ["$ g++ -std=c++20 -fsyntax-only p11.cpp",
         "p11.cpp:2:12: error: use of undeclared",
         "      identifier 'npos'",
         "1 error generated."],
        label="真编译的报错（第 14 讲 p11）", accent=P["orange"])
text(s, 7.05, yy + 0.16, 5.65, 0.26, "修法两种，选一种写进规范", size=12.0,
     color=P["ink"], bold=True)
body(s, 7.05, yy + 0.50, 5.65, [
    ("① 全写 std::string::npos（本讲采用，不依赖 using）", {}),
    ("② 文件顶写 using std::string; 之后写 string::npos", {}),
    ("不要用「加一句 using namespace std;」—— 它把整个 std 拽进全局作用域，"
     "在头文件里尤其危险。", {}),
], size=10.4, gap=5)
text(s, M, y0 + 1.32, 5.85, 0.26, "为什么这个错值得单独一页", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y0 + 1.66, 5.85, [
    ("① 它长得像对的", {"bold": True}),
    ("npos 在很多代码里确实能编过 —— 那些文件顶上写了 using namespace std;，"
     "或者原本就写作 std::string::npos。抄片段时把前缀丢了，肉眼极难发现。", {}),
    ("② 它是编译器唯一抓到的那类错", {"bold": True}),
    ("语法错、括号不配对，写的时候就会崩；唯有「作用域里有没有这个名字」，"
     "要真编一遍才现形 —— 这也正是先做审查、再讲坑的理由。", {}),
], size=10.4, gap=6)
closing(s, "这一处已改回生成器 tools/build_14.py 并重新出片 —— 课件也有它的回归测试。",
        prs, total=TOTAL)


# ================================================================== 章节 01
section(prs, "01", "语言机制：四个坑", [
    ("std::move 不移动", "它只是 static_cast；真正搬东西的是移动构造"),
    ("两跳就退化成拷贝", "T&& 形参在函数体里是左值，漏一次 forward 全白费"),
    ("切片与无虚析构", "按值传参切掉派生部分；非虚析构跳过整段析构"),
    ("初始化与析构顺序", "按声明序构造、逆序析构；构造抛异常只清已完成的"),
], lecture="附录 A · 第 1 组 / 共 3 组")


# ================================================================== 05 坑1
s, y0 = pit("01", "std::move 从头到尾没有移动过任何东西",
            "它只做一件事：把左值转成右值引用，让重载决议去选移动构造。")
code(s, M, y0 + 0.02, 6.30,
     'std::string s = "aaaaaaaaaaaaaaaaaaaaaaaa";\n'
     'std::string d = std::move(s);   // 选到移动构造 → 指针被搬走\n'
     'const std::string c = "cccc";\n'
     'std::string e = std::move(c);   // const 右值 → 只能绑 const&,退化拷贝',
     size=9.0, highlight=[1, 3])
body(s, M, y0 + 1.10, 6.30, [
    ("① 移动之后源对象「有效但未指定」", {"bold": True, "color": P["green"]}),
    ("只保证能析构、能重新赋值。libstdc++ 的 string 被搬空，但标准没要求这样。", {}),
    ("② 返回局部对象时别写 std::move", {"bold": True, "color": P["green"]}),
    ("return std::move(a); 会掐掉 NRVO，本来零次构造变成一次移动。", {}),
    ("③ 容器里的元素被 move 走，元素还在", {"bold": True, "color": P["green"]}),
    ("size 不变，只是那个位置的内容被掏空 —— 别把「move 掉」当成「删掉」。", {}),
    ("④ 能不能真移动，看三件事", {"bold": True, "color": P["green"]}),
    ("形参是不是 T&&、类型有没有移动构造、对象是不是 const。缺一个就静默退化。", {}),
], size=10.6, gap=5)
quote(s, 7.00, y0 + 0.02, 5.70, 1.06,
      [("为什么这一条最值得先讲：", {"bold": True, "color": P["orange"]}),
       ("因为它是后面十几页的地基 —— 转发、容器、异常安全，全建在"
        "「移动是重载决议的结果，不是语法动作」这个前提上。", {})], size=10.6)
yy = ob(s, 7.00, y0 + 1.24, 5.70,
        ["同一个 std::move:",
         "  std::string  -> 搬指针，O(1)",
         "  const string -> 整段拷贝，O(n)",
         "  没有移动构造 -> 编译不过或退化成拷贝"],
        label="两种命运的分界线", accent=P["orange"], size=9.0)
closing(s, "std::move 是「允许你搬」的许可证，不是「已经搬了」的事实。",
        prs, total=TOTAL)


# ================================================================== 06 坑1 实测
s = page(prs)
y0 = title(s, "01 · 实测", "const 加 std::move，打印出来的是 [cpy ctor]",
           "tools/cpp_lab/01_move_semantics.cpp，四组对照一次跑完。")
code(s, M, y0 + 0.02, 6.20,
     'struct Traced {\n'
     '  Traced(Traced&& o) noexcept : name(std::move(o.name)) {\n'
     '    o.name = "<moved>";\n'
     '    printf("  [move ctor]  %s\\n", name.c_str()); }\n'
     '};\n'
     'const Traced c{"const_obj"};\n'
     'Traced t{std::move(c)};      // 期望 move,实际 cpy',
     size=8.8, highlight=[7])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["== 一、const + std::move ==",
         "  [cpy ctor]   const_obj    ← 没有 move",
         "",
         "== 二、移动后的源对象 ==",
         "  s.size()=0  s.empty()=1  d.size()=53",
         "",
         "== 三、NRVO ==",
         "  nrvo_ok():      (无输出)",
         "  nrvo_blocked(): [move ctor] a"],
        label="实测输出（本机 g++ 11.4 -O2）", accent=P["green"], size=8.6)
quote(s, 7.00, yy + 0.14, 5.70, 0.86,
      [("注意第三段：", {"bold": True, "color": P["orange"]}),
       ("nrvo_ok 一行都没有，nrvo_blocked 反而多一次移动 —— 写 std::move "
        "让编译器失去了「原地构造」的机会。", {})], size=10.2)
y2 = ob(s, M, y0 + 1.62, 6.20,
        ["== 四、容器元素被 move 走之后 ==",
         "  v.size()=3  v[1]=\"\"(空但对象还在)",
         "  taken=\"bbb\""],
        label="同一份输出的第四段", accent=P["orange"], size=8.6)
text(s, M, y2 + 0.12, 6.20, 0.26, "怎么在自己代码里查这件事", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y2 + 0.46, 6.20, [
    ("给怀疑的类型临时加一个带打印的移动构造与拷贝构造，跑一遍就知道走了哪条路 —— "
     "比读十遍重载决议规则快。", {}),
    ("移动语义的坑几乎全是「静默」的：编译过、结果也对，只有次数不对。"
     "性能敏感的路径上值得留一个计数器。", {}),
], size=10.4, gap=5)
quote(s, M, 5.42, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("publish(std::move(msg)) 之后就别再读 msg（内容已被搬空）；"
        "函数返回大对象时写 return x; 而不是 return std::move(x); —— "
        "前者编译器可能原地构造，后者一定多一次移动。", {})], size=10.8)
closing(s, "「写了 move 却没有 move」不需要运行时才现形 —— 加一个打印就能看见。",
        prs, total=TOTAL)


# ================================================================== 07 坑2
s, y0 = pit("02", "T&& 形参进了函数体就变成左值",
            "所以要 std::forward；漏一次，后面每一层都是拷贝。")
code(s, M, y0 + 0.02, 6.30,
     '// 四个版本只差一行（模板头都是 template <typename T>）\n'
     'void layer_bad(T&& v)  { Probe p = v; }                    // 拷贝\n'
     'void layer_good(T&& v) { Probe p = std::forward<T>(v); }   // 移动\n'
     'void relay_bad(T&& v)  { layer_bad(v); }                   // 两跳全丢\n'
     'void relay_good(T&& v) { layer_good(std::forward<T>(v)); }',
     size=8.6, highlight=[2, 3])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["layer_bad (Probe{}):   [copy]",
         "layer_good(Probe{}):   [move]",
         "relay_bad (Probe{}):   [copy]",
         "relay_good(Probe{}):   [move]"],
        label="四组对照（Probe 的拷贝/移动都有打印）", accent=P["green"], size=8.6)
quote(s, 7.00, yy + 0.14, 5.70, 0.94,
      [("为什么函数体里会变左值：", {"bold": True, "color": P["orange"]}),
       ("形参 v 是「有名字的对象」。C++ 里任何有名字的东西都是左值 —— "
        "哪怕类型写着 T&&。名字本身就是地址。", {})], size=10.2)
text(s, M, y0 + 1.52, 6.30, 0.26, "推导规则只有一张表", size=12.0,
     color=P["ink"], bold=True)
rows = [
    ["实参", "T 推导为", "T&& 折叠为", "结果"],
    ["int&", "int&", "int& & → int&", "左值引用"],
    ["const int&", "const int&", "const int&", "左值引用"],
    ["int（右值）", "int", "int&&", "右值引用"],
    ["std::move(x)", "int", "int&&", "右值引用"],
]
table(s, M, y0 + 1.88, 6.30, [1.45, 1.55, 2.05, 1.25], rows, size=9.4,
      row_h=0.42, aligns=[PP_ALIGN.LEFT] * 4)
text(s, 7.00, yy + 1.16, 5.70, 0.26, "三种写法，只有一种叫万能引用", size=12.0,
     color=P["ink"], bold=True)
body(s, 7.00, yy + 1.50, 5.70, [
    ("T&& 且有推导 → 万能引用", {"bold": True}),
    ("左值进来 T 是 U&，右值进来 T 是 U。", {}),
    ("Foo&& 没有推导 → 纯右值引用", {"bold": True}),
    ("写死类型，左值直接编不过。", {}),
    ("T&& 但 T 被显式指定 → 也不是万能引用", {"bold": True}),
    ("T 已定死，退化成普通引用 —— 这类错能编过，最难查。", {}),
], size=10.0, gap=4)
closing(s, "判断标准很硬：模板 + T&& + T 由实参推导，三个条件同时成立才是万能引用。",
        prs, total=TOTAL)


# ================================================================== 08 坑3
s, y0 = pit("03", "切片切掉的是行为，非虚析构切掉的是整段清理",
            "两件事常一起出现：按值传多态基类 + 基类没有 virtual ~Base()。")
code(s, M, y0 + 0.02, 6.20,
     'struct Base { virtual void who() const; };      // 缺 virtual ~Base()\n'
     'struct Derived : Base { ~Derived(); void who() const override; };\n'
     '\n'
     'void take_by_value(Base b) { b.who(); }         // 切片：打 Base\n'
     'Base* p = new Derived; delete p;                // 少一次 ~Derived()',
     size=8.8, highlight=[1, 4, 5])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["== 一、切片 ==",
         "  Base() 里调 who():  who(): Base   ← 构造期不派发",
         "  按值传参:  who(): Base            ← 被切了",
         "  传引用:    who(): Derived",
         "  sizeof(Base)=40  sizeof(Derived)=72",
         "",
         "== 二、delete 非虚析构的基类指针 ==",
         "  BadBase() / BadDerived() / ~BadBase()",
         "  ← ~BadDerived 没跑"],
        label="实测输出（03_slicing_virtual.cpp）", accent=P["orange"], size=8.6)
text(s, M, y0 + 1.58, 6.20, 0.26, "三个可以立刻用上的判断", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y0 + 1.92, 6.20, [
    ("① 有虚函数，析构就必须是 virtual", {"bold": True}),
    ("否则 delete 基类指针只跑基类析构，派生部分泄漏。标准里是未定义行为，"
     "实际表现是「安静地漏」。", {}),
    ("② 多态接口的参数用 const Base& 或 Base*", {"bold": True}),
    ("按值传参会切片：派生状态留在原地，函数里看到的是被截断的基类对象。", {}),
    ("③ 构造/析构期调虚函数，派发不到最派生类", {"bold": True}),
    ("本机实测打印 who(): Base —— 那时 vptr 还指着基类表。", {}),
], size=10.2, gap=5)
quote(s, M, 5.60, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("ROS2 节点的基类 rclcpp::Node 有虚析构；自己写的插件基类也必须加 —— pluginlib 卸载时"
        "按基类指针 delete，少一个 virtual 就是每卸载一次漏一个对象。", {})], size=10.6)
closing(s, "切片是编译期静默发生的行为替换；非虚析构是运行期静默发生的清理丢失。",
        prs, total=TOTAL)


# ================================================================== 09 坑4
s, y0 = pit("04", "成员按声明顺序构造，与初始化列表的书写顺序无关",
            "构造抛异常时，已构造完的成员会被析构，当前类的析构函数不会执行。")
code(s, M, y0 + 0.02, 6.20,
     'struct Order {\n'
     '  Noisy a{"a"}, b{"b"}, c{"c"};\n'
     '  Order() : c("c"), b("b"), a("a") {}  // 写的逆序，实际仍 a→b→c\n'
     '};\n'
     'struct BadOrder { int a; int b;\n'
     '  BadOrder()  : a(b+1), b(10) {} };    // b 还没初始化\n'
     'struct GoodOrder { int b; int a;\n'
     '  GoodOrder() : b(10), a(b+1) {} };    // 声明在前才安全',
     size=8.4, highlight=[3, 6])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["== 一、声明序 vs 列表序 ==",
         "  + a-first-declared",
         "  + b-second-declared",
         "  + c-third-declared",
         "  ~Order() 之后: -c, -b, -a",
         "",
         "== 二、列表里引用未初始化成员 ==",
         "  BadOrder : a=1 b=10    ← 期望 11",
         "  GoodOrder: a=11 b=10"],
        label="实测输出（04_raii_order.cpp）", accent=P["green"], size=8.4)
y2 = ob(s, M, y0 + 2.02, 6.20,
        ["== 三、构造抛异常 ==",
         "  + first  + second",
         "  - second - first      ← 成员自己收尾",
         "  caught: 构造失败       ← ~Thrower() 没打印"],
        label="同一份输出的第三段（最有价值的一段）", accent=P["orange"], size=8.6)
text(s, 7.00, yy + 0.14, 5.70, 0.26, "g++ -Wreorder 会提前告诉你", size=12.0,
     color=P["ink"], bold=True)
body(s, 7.00, yy + 0.48, 5.70, [
    ("warning: 'Order::c' will be initialized after", {"font": MONO, "size": 8.8}),
    ("把 -Wreorder 加进编译选项，这一整类错在编译期就没了。", {}),
    ("至于「构造失败要不要手工清理」：不要。", {"bold": True}),
    ("本机实测 ~Thrower() 一次都没打印 —— 对象从未构造完成，析构函数不该也不会被调用；"
     "而 first/second 自己析构了。", {}),
], size=10.0, gap=4)
quote(s, M, 5.60, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("ROS2 节点里常见 pub_ 与依赖它的 ctrl_：按依赖顺序声明（pub_ 在前），"
        "别指望初始化列表把顺序改回来。", {})], size=10.6)
closing(s, "初始化列表的顺序只是给读代码的人看的，机器只认声明顺序。",
        prs, total=TOTAL)


# ================================================================== 章节 02
section(prs, "02", "内存与未定义行为", [
    ("悬垂四种来源", "局部引用、已释放对象、逃逸 lambda、失效迭代器"),
    ("UB 与优化档", "同一个源文件，-O0 与 -O2 给出不同答案"),
    ("严格别名", "本机 x86 测不出，但规则必须守"),
    ("shared_ptr 成环", "引用计数永远掉不到 0，析构一次都不打印"),
    ("内存序", "x86 上 relaxed 也不重排，要靠 TSan 与规则"),
], lecture="附录 A · 第 2 组 / 共 3 组")


# ================================================================== 10 坑5
s, y0 = pit("05", "悬垂不是一种错，是四种不同的错",
            "共同点：关掉 sanitizer 之后全都「看起来正常」。")
rows = [
    ["来源", "代码形态", "ASan 报什么", "怎么改"],
    ["返回局部引用", "const T& f() { T t; return t; }", "本机 SEGV(0x8)", "按值返回，靠 RVO"],
    ["指向已释放对象", "auto p = make_unique<T>(); return *p;", "heap-use-after-free", "shared_ptr 共管"],
    ["lambda 捕获引用", "return [&x]{ return x; }", "stack-use-after-return", "按值捕获"],
    ["扩容后引用失效", "const auto& r = v[0]; v.push_back(…);", "不报（覆盖不到）", "reserve 或下标"],
]
table(s, M, y0 + 0.02, 8.15, [1.85, 3.20, 1.95, 1.15], rows, size=9.0,
      row_h=0.70, aligns=[PP_ALIGN.LEFT] * 4)
quote(s, M, y0 + 3.26, 8.15, 0.92,
      [("为什么必须分开跑：", {"bold": True, "color": P["orange"]}),
       ("一个进程里连着做四件事，ASan 在第一个错误处就 abort，后面三个你看不到。"
        "所以 05 这个程序做成了 ./d 1|2|3|4 逐例运行。", {})], size=10.4)
text(s, 8.95, y0 + 0.02, 3.75, 0.26, "ASan 原文（节选）", size=12.0,
     color=P["ink"], bold=True)
yy = ob(s, 8.95, y0 + 0.38, 3.75,
        ["case 2: heap-use-after-free",
         "  #0 string::_M_data()",
         "  #1 string::c_str()",
         "",
         "case 3: stack-use-after-return",
         "  #0 operator() 05:35"],
        label="逐例运行", accent=P["orange"], size=8.2)
body(s, 8.95, yy + 0.14, 3.75, [
    ("case 1 反而是 SEGV", {"bold": True}),
    ("return s; 在 -O1 下直接崩在 printf 里，ASan 都来不及解释。"
     "这恰好说明悬垂的表现不可预测：可能崩、可能读到旧值、可能什么都不发生。", {}),
], size=9.8, gap=4)
closing(s, "判断悬垂只有两条路：规则（不返回引用到局部）与工具（ASan 常开）。",
        prs, total=TOTAL)


# ================================================================== 11 坑6
s, y0 = pit("06", "未定义行为不是「结果随机」，是「编译器不用按你想的做」",
            "同一个源文件、同一个 libc，只换优化档，两个答案都「合法」。")
code(s, M, y0 + 0.02, 6.20,
     'int overflow(int x) { return x + 1 > x; }   // 折叠成 true\n'
     'unsigned shl(unsigned v, int n) { return v << n; }  // n 必须 < 32\n'
     'int loop() { int i = 0; while (i >= 0) ++i; return i; }  // 没有出口\n'
     '\n'
     'bool ovf = __builtin_add_overflow(INT_MAX, 1, &out);  // 正确写法',
     size=8.6, highlight=[1, 2, 3])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["== -O0 ==",
         "  INT_MAX+1 > INT_MAX  = 1",
         "  1u << 32             = 0x1",
         "  未初始化数组求和      = 880837068",
         "",
         "== -O2 ==",
         "  INT_MAX+1 > INT_MAX  = 1",
         "  1u << 32             = 0x0",
         "  未初始化数组求和      = 0"],
        label="同一份源码，两种优化档", accent=P["orange"], size=8.6)
text(s, M, y0 + 1.50, 6.20, 0.26, "三处差异各自说明什么", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y0 + 1.84, 6.20, [
    ("移位：合法结果是 0（32 位模），-O0 走 CPU 的 shl 只取低 5 位得 0x1。"
     "同一个非法操作两条路给出两个答案 —— 这就是 UB 的定义。", {}),
    ("未初始化：-O0 读栈上残留，-O2 把整段求和折成 0。", {}),
    ("循环：加 5 亿步上限才没挂死。去掉上限，-O2 编出来就是死循环 —— "
     "因为「i 会溢成负数」在 UB 下不能假设。", {}),
], size=10.2, gap=5)
quote(s, 7.00, yy + 0.14, 5.70, 1.38,
      [("本机可以带走的四条：", {"bold": True, "color": P["orange"]}),
       ("① 溢出检查用 __builtin_add_overflow；② 需要回绕就用 uint32_t；"
        "③ 变量声明即初始化；④ 测试时开 -fsanitize=undefined —— 它当场给行号，"
        "而不是让你上线后猜。", {})], size=10.2)
closing(s, "凡是「我测过，结果是 X」的 UB，换个编译器就可能是 Y。",
        prs, total=TOTAL)


# ================================================================== 12 坑7
s, y0 = pit("07", "严格别名：这条规则本机测不出，所以只能靠纪律",
            "同一对象只能用它的真实类型、或 char / unsigned char / std::byte 访问。")
code(s, M, y0 + 0.02, 6.20,
     'float f = 1.0f;\n'
     'int a = *reinterpret_cast<int*>(&f);   // UB：用 int 访问 float\n'
     'int b; std::memcpy(&b, &f, 4);          // OK：唯一合法的位重解释\n'
     'auto c = std::bit_cast<int>(f);         // C++20 的标准写法',
     size=9.0, highlight=[2, 3])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["-O2                   : 0x3f800000",
         "-O2 -fno-strict-alias : 0x3f800000",
         "memcpy                : 0x3f800000"],
        label="实测：两种编译选项，输出一模一样", accent=P["orange"], size=8.8)
text(s, M, y0 + 1.34, 6.20, 0.26, "为什么测不出，还是一条必须守的规则", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y0 + 1.68, 6.20, [
    ("x86 的 load/store 不会因为「类型不同」而读到旧值 —— 它没有那种缓存层级。"
     "真会咬人的是 ARM（aarch64，也就是 Jetson、树莓派、多数机器人主板）："
     "编译器把值留在寄存器里，两个类型不同的指针写同一块内存时，读回来的就是旧值。", {}),
    ("所以这次「测不出」不是规则失效，而是没有触发条件。这类代码在机器人项目里"
     "常出现在「结构体当字节流发出去」的地方 —— 那里必须用 memcpy 或 char*。", {}),
], size=10.4, gap=6)
quote(s, 7.00, yy + 0.14, 5.70, 1.46,
      [("四条合法通道：", {"bold": True, "color": P["orange"]}),
       ("① memcpy / std::bit_cast 读位模式；② char*、unsigned char*、std::byte* 看字节；"
        "③ union 双关在 C++ 里仍是 UB（只在 C 里允许）；④ 真要跨类型访问，"
        "把 -fno-strict-aliasing 写进编译选项并注明原因。", {})], size=10.2)
quote(s, M, 5.60, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("Pose2D{double x, y, theta} 直接 memcpy 进 uint8_t[24] 发走是合法的；"
        "把那段字节 reinterpret_cast 成 float* 再读，就是 UB。", {})], size=10.6)
closing(s, "测不出的 UB 才是最难查的 —— 它只在你换架构的那天才出现。",
        prs, total=TOTAL)


# ================================================================== 13 坑8
s, y0 = pit("08", "shared_ptr 的引用计数，遇上环就永远掉不到 0",
            "两个对象互持，作用域结束一个析构函数都不打印 —— 不是延迟释放，是泄漏。")
code(s, M, y0 + 0.02, 6.20,
     'struct Node {\n'
     '  std::shared_ptr<Node> peer;   // 互持 → 环\n'
     '  ~Node() { printf("  - ~Node\\n"); }\n'
     '};\n'
     'auto a = make_shared<Node>(); auto b = make_shared<Node>();\n'
     'a->peer = b; b->peer = a;      // 两个 use_count 都是 2',
     size=8.6, highlight=[1, 5])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["== ① 循环引用 ==",
         "  a.use_count=2  b.use_count=2",
         "  （作用域结束，没有 ~Node 输出）",
         "",
         "== ①修正：weak_ptr 打断环 ==",
         "  a.use_count=1",
         "  - ~WeakNode(B) 析构了",
         "  - ~WeakNode(A) 析构了"],
        label="实测输出（08_smart_ptr_trap.cpp）", accent=P["green"], size=8.4)
y2 = ob(s, M, y0 + 1.96, 6.20,
        ["== ② shared_from_this 用错 ==",
         "  栈对象调用 -> bad_weak_ptr",
         "  在 shared_ptr 里 -> use_count=2",
         "== ③ unique_ptr 转 shared_ptr ==",
         "  s 接管后 u.get()=(nil)  use_count=1"],
        label="另外两个坑", accent=P["orange"], size=8.6)
text(s, 7.00, yy + 0.14, 5.70, 0.26, "四条纪律", size=12.0, color=P["ink"], bold=True)
body(s, 7.00, yy + 0.48, 5.70, [
    ("① 有反向引用就用 weak_ptr。", {}),
    ("② shared_from_this 只对已被 shared_ptr 管着的对象有效 —— 构造期调、栈对象调都会抛。", {}),
    ("③ 转移所有权一律 std::move，绝不让两个智能指针管同一块裸内存。", {}),
    ("④ 绝不用裸指针构造 shared_ptr：同一指针造两次就是两个控制块、两次 delete。", {}),
], size=9.8, gap=4)
closing(s, "引用计数是「有多少人持有」的账本，环就是账本自己持有自己。",
        prs, total=TOTAL)


# ================================================================== 14 坑9
s, y0 = pit("09", "内存序：x86 上几乎测不出来，但代码仍可能是错的",
            "同一台机器上 relaxed 也「碰巧正确」，因为 x86 的写-写顺序天然不乱。")
code(s, M, y0 + 0.02, 6.20,
     '// 生产者                        // 消费者\n'
     'data = 42;                       while (!flag.load(mode)) {}\n'
     'flag.store(true, mode);          if (data != 42) ++bad;',
     size=8.8, highlight=[1, 2])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["relaxed          200000 轮：坏 = 0",
         "release/acquire  200000 轮：坏 = 0"],
        label="实测：两种内存序都「没问题」", accent=P["orange"], size=8.6)
text(s, M, y0 + 1.14, 6.20, 0.26, "既然测不出，为什么还要写 release/acquire",
     size=12.0, color=P["ink"], bold=True)
body(s, M, y0 + 1.48, 6.20, [
    ("x86 保证读读、写写、读写都不重排，只有写读可能重排。所以 store(data) 一定在"
     "store(flag) 之前被别的核看到 —— relaxed 也成立。换到 ARM，store 之间可以乱序，"
     "这段代码就会读到 data=0。", {}),
    ("真正能在 x86 上抓到的，是「连原子性都没有」的那种错 —— 见最后一页的 TSan 实验。", {}),
], size=10.4, gap=6)
quote(s, 7.00, yy + 0.14, 5.70, 1.28,
      [("一条实践规则：", {"bold": True, "color": P["orange"]}),
       ("「数据 + 就绪标志」这种模式，标志一定用 release/acquire（或默认 seq_cst）；"
        "只有纯计数器、统计量才用 relaxed。seq_cst 在 x86 上的额外代价接近零 —— "
        "拿不准就写它。", {})], size=10.2)
quote(s, M, 5.60, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("sensor 回调线程写 latest_scan_、controller 线程读它：别用普通成员加一个 bool ready_，"
        "用 mutex，或 C++20 的原子 shared_ptr。", {})], size=10.6)
closing(s, "内存序是写给两种人看的：编译器和另一颗核。只在一台 x86 上验证等于没验。",
        prs, total=TOTAL)


# ================================================================== 15 坑10
s, y0 = pit("10", "没写 noexcept 的移动构造，会让 vector 悄悄退回拷贝",
            "为了保住强异常保证，容器只敢用 noexcept 的移动。")
code(s, M, y0 + 0.02, 6.20,
     'struct A { A(A&& o)          : v(o.v) {} };   // 没有 noexcept\n'
     'struct B { B(B&& o) noexcept : v(o.v) {} };   // 有 noexcept\n'
     'vector<A> a; a.reserve(1); for (…) a.emplace_back(i);  // 全走拷贝\n'
     'vector<B> b; b.reserve(1); for (…) b.emplace_back(i);  // 全走移动',
     size=8.6, highlight=[1, 3])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["移动构造没有 noexcept: copy=63 move=0",
         "移动构造标了 noexcept : copy=0  move=63",
         "",
         "resize 抛 bad_alloc 后：",
         "  对象仍然 size=8    ← 强保证成立"],
        label="实测输出（10_exception_safety.cpp）", accent=P["green"], size=8.6)
text(s, M, y0 + 1.40, 6.20, 0.26, "拷贝交换为什么天然满足强保证", size=12.0,
     color=P["ink"], bold=True)
code(s, M, y0 + 1.74, 6.20,
     'Buffer& operator=(Buffer o) {   // 按值传参：拷贝在函数外完成\n'
     '  swap(o);                      // 只剩交换，永不抛\n'
     '  return *this;\n'
     '}',
     size=8.8, highlight=[2])
text(s, 7.00, yy + 0.14, 5.70, 0.26, "三级保证，分别用在哪儿", size=12.0,
     color=P["ink"], bold=True)
body(s, 7.00, yy + 0.48, 5.70, [
    ("不抛（noexcept）", {"bold": True}),
    ("析构、移动构造、移动赋值、swap。少一个，容器性能与保证都退化。", {}),
    ("强保证", {"bold": True}),
    ("拷贝赋值、配置加载：要么完整成功，要么完全没发生。", {}),
    ("基本保证", {"bold": True}),
    ("其余成员函数：不泄漏、不留下坏对象。", {}),
], size=9.8, gap=4)
quote(s, M, 5.60, 12.08, 0.92,
      [("工程里的样子：", {"bold": True, "color": P["orange"]}),
       ("std::vector<std::string> 的消息数组一次扩容要搬几千个串：移动构造标了 noexcept 就搬指针，"
        "没标就整段拷贝。", {})], size=10.6)
closing(s, "noexcept 不是礼貌用语，它是容器决定走哪条路的开关。",
        prs, total=TOTAL)


# ================================================================== 章节 03
section(prs, "03", "类型、数字与并发", [
    ("模板推导", "按值丢 const 与引用，数组退化成指针"),
    ("auto 与 decltype", "差一步就少了那个 &"),
    ("数字陷阱", "无符号回绕、size_t 相减、0.1+0.2"),
    ("数据竞争", "-O2 把循环折成一次加法，结果「正确」但仍是 UB"),
], lecture="附录 A · 第 3 组 / 共 3 组")


# ================================================================== 16 坑11
s, y0 = pit("11", "模板推导只有一张表，但每一行都能咬人",
            "按值形参：丢 const、丢引用、数组退化成指针 —— 三件事同时发生。")
yy = ob(s, M, y0 + 0.02, 5.85,
        ["by_value(ci)   -> T=i     const 被剥掉",
         "by_value(arr)  -> T=Pi    数组退化成指针",
         "by_value(\"lit\")-> T=PKc   const char*",
         "",
         "fwd(x)  -> T = U&   （左值）",
         "fwd(1)  -> T = U    （右值）",
         "",
         "auto a1 = rs;             s 不变（拷贝）",
         "decltype(auto) a2 = rs;   s 变了（引用）",
         "",
         "arr_size(arr) = 5    ← 只有引用形参保住 N"],
        label="实测输出（11_template_deduction.cpp）", accent=P["green"], size=8.2)
code(s, 6.85, y0 + 0.02, 5.85,
     'template <typename T> T by_value(T);\n'
     'template <typename T>\n'
     'decltype(auto) first(C& c) { return c[0]; }\n'
     '\n'
     'auto a = rs;             // 拷贝，丢掉引用\n'
     'decltype(auto) b = rs;   // 保引用',
     size=8.8, highlight=[3, 5])
text(s, 6.85, y0 + 1.62, 5.85, 0.26, "记三句话就够", size=12.0, color=P["ink"], bold=True)
body(s, 6.85, y0 + 1.96, 5.85, [
    ("① typeid 区分不了引用", {"bold": True}),
    ("typeid 会剥掉引用与 cv 限定 —— 本讲第一次写就踩了，改成 "
     "std::is_reference_v<decltype(…)> 才看得出差别。", {}),
    ("② 想原样转发只有一条路", {"bold": True}),
    ("T&& + std::forward<T>，别的写法都会静默退化。", {}),
    ("③ 模板里按类型分支用 if constexpr", {"bold": True}),
    ("丢弃的分支不实例化，但必须语法正确 —— 它仍在同一个函数里。", {}),
], size=10.0, gap=4)
closing(s, "推导规则不难，难的是它每次都悄悄发生，不报错。", prs, total=TOTAL)


# ================================================================== 17 坑12
s, y0 = pit("12", "数字类型：几乎每个坑都能静默通过编译",
            "无符号回绕、size_t 相减、浮点比较、double 只有 53 位尾数。")
rows = [
    ["写法", "实测结果", "该怎么办"],
    ["1u + (-2)", "4294967295", "别让有符号与无符号混算"],
    ["size_t(3) - size_t(5)", "18446744073709551614", "减之前先判大小"],
    ["0.1 + 0.2 == 0.3", "false（0.30000000000000004）", "用容差或整数化"],
    ["(long long)(double)(2^53+1)", "9007199254740992（丢 1）", "大整数别过 double"],
    ["(char)200 当整数", "-56（x86 上 char 有符号）", "字节流用 uint8_t"],
]
table(s, M, y0 + 0.02, 7.65, [2.35, 3.10, 2.20], rows, size=10.0, row_h=0.56,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])
quote(s, M, y0 + 3.26, 7.65, 1.00,
      [("机器人工程里最贵的一条：", {"bold": True, "color": P["orange"]}),
       ("时间戳一律 int64_t 纳秒，不用 double 秒。double 只有 53 位尾数，"
        "纳秒时间戳在第 104 天左右开始掉精度 —— 跑三个月的机器人，时间会悄悄变粗。", {})],
      size=10.4)
text(s, 8.45, y0 + 0.02, 4.25, 0.26, "让编译器替你看", size=12.0,
     color=P["ink"], bold=True)
yy = ob(s, 8.45, y0 + 0.38, 4.25,
        ["-Wall -Wextra",
         "-Wconversion",
         "-Wsign-compare",
         "-Wshadow",
         "-fsanitize=undefined,address"],
        label="建议的编译选项", accent=P["teal"], size=8.8)
body(s, 8.45, yy + 0.14, 4.25, [
    ("-Wconversion 抓「隐式窄化」，是这几条里最能出活的一个 —— "
     "代价是旧代码通常报几百条，需要分批清。", {}),
    ("倒序循环写 for (size_t k = 3; k-- > 0;)，写 k >= 0 是死循环。", {}),
], size=9.8, gap=4)
closing(s, "这些坑的共同点：编译器默认不警告，运行不报错，只是数错了。",
        prs, total=TOTAL)


# ================================================================== 18 坑13
s, y0 = pit("13", "数据竞争：-O2 让结果「正确」，那才是最坏的情况",
            "普通 int 被两个线程各自增百万次，本该丢几十万；实测一次不丢。")
code(s, M, y0 + 0.02, 6.10,
     'static int g_plain = 0;\n'
     'void bump() { for (int i = 0; i < 1000000; ++i) ++g_plain; }\n'
     '\n'
     '// 反汇编（-O2）：整段 2e6 次循环被折成一条指令\n'
     '//   addl  $0xf4240, 0x2b06(%rip)   # g_plain',
     size=8.6, highlight=[2, 4])
yy = ob(s, 7.00, y0 + 0.02, 5.70,
        ["plain    : 总数=2000000  丢失=0",
         "volatile : 总数=1307517  丢失=692483",
         "atomic   : 总数=2000000  丢失=0",
         "",
         "TSan 对 plain 版：",
         "  WARNING: ThreadSanitizer: data race",
         "    Read of size 4 by thread T2",
         "    Previous write by thread T1"],
        label="实测（13_race_tsan.cpp，-O2，2 vCPU）", accent=P["orange"], size=8.2)
text(s, M, y0 + 1.46, 6.10, 0.26, "三种写法，三种「结果正确」", size=12.0,
     color=P["ink"], bold=True)
body(s, M, y0 + 1.80, 6.10, [
    ("plain 的 0 丢失是假象", {"bold": True}),
    ("编译器看不到任何同步，有权假设这块内存只有自己用，于是把 100 万次自增合成一次加法。"
     "结果对，代码仍然是 UB。", {}),
    ("volatile 把优化按住了，竞争立刻现形", {"bold": True}),
    ("丢 69 万次。它是「让编译不优化」的工具，不是同步工具 —— 不提供原子性，也不提供顺序。", {}),
    ("atomic 才真的对", {"bold": True}),
    ("一次不丢，TSan 也干净。计数器用 fetch_add(1, relaxed) 就够。", {}),
], size=10.0, gap=4)
quote(s, 7.00, yy + 0.14, 5.70, 1.32,
      [("结论：", {"bold": True, "color": P["orange"]}),
       ("数据竞争不能靠「跑出来看结果对不对」判断 —— 优化器会帮你把它藏起来。"
        "唯一可靠的判据是 TSan：-fsanitize=thread，它会在两个线程的栈上指出同一行。", {})],
      size=10.2)
closing(s, "最危险的不是偶尔算错，而是它算对了 —— 然后你把它当成对的。",
        prs, total=TOTAL)


# ================================================================== 19 自查
s = page(prs)
y0 = title(s, "04 · 自查", "以后写 C++ 的第一分钟就能过一遍的清单",
           "前面 13 个坑的压缩版：左边是问题，右边是当场能做的动作。")
rows = [
    ["问题", "动作"],
    ["这个多态基类有 virtual 析构吗？", "没有 → 立刻加；并检查所有按值传参处"],
    ["移动构造 / 移动赋值 / swap 有 noexcept 吗？", "没有 → 加；否则容器退回拷贝"],
    ["被捕获的东西活得比 lambda 久吗？", "会 → 按值捕获，或改用 shared_ptr 共管"],
    ["返回的是引用 / 指针 / string_view 吗？", "是 → 确认被指对象活得更久，否则按值返回"],
    ["模板里用了 T&& 吗？", "用 → 逐层检查每个转发都有 std::forward<T>"],
    ["容器里存了引用 / 循环里有 push_back 吗？", "有 → 先 reserve，或改用下标"],
    ["有跨线程共享的普通变量吗？", "有 → atomic 或 mutex，并跑一遍 TSan"],
    ["有指针算术 / 溢出 / 移位吗？", "有 → 开 -fsanitize=undefined 跑测试"],
    ["有时间戳用 double 秒吗？", "有 → 改 int64_t 纳秒"],
]
table(s, M, y0 + 0.02, 8.10, [4.00, 4.10], rows, size=9.4, row_h=0.46,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
text(s, 8.90, y0 + 0.02, 3.80, 0.26, "复现这一讲的全部输出", size=12.0,
     color=P["ink"], bold=True)
code(s, 8.90, y0 + 0.38, 3.80,
     'cd tools/cpp_lab\n'
     './run_all.sh\n'
     '# 约 4 分钟\n'
     '# 结果写进 OBSERVED.txt',
     size=8.8)
yy = ob(s, 8.90, y0 + 1.50, 3.80,
        ["01 move   02 forward",
         "03 切片   04 顺序",
         "05 悬垂   06 UB",
         "07 别名   08 智能指针",
         "09 内存序 10 noexcept",
         "11 推导   12 数字",
         "13 数据竞争"],
        label="13 个实验一览", accent=P["teal"], size=8.0)
closing(s, "清单会过时，习惯不会：凡是我说「应该」的地方，都值得跑一遍。",
        prs, total=TOTAL)


# ================================================================== 20 尾页
s = page(prs)
text(s, M, 1.10, CW, 0.24, "附录 A · 结束", size=11.5, color=P["orange"], bold=True)
text(s, M, 1.44, 11.0, 0.72, "下一讲回到主线之前，先把这一讲的东西用起来",
     size=26, color=P["green"], bold=True)
rect(s, M, 2.28, 0.92, 0.04, fill=P["orange"])
body(s, M, 2.56, 11.6, [
    ("① 把 tools/audit_code.py 挂进改课件的流程", {"bold": True, "color": P["green"]}),
    ("每次重建 pptx 之后跑一遍。它现在能区分「片段」与「错误」，剩下的 30 条里"
     "凡是 SYN 都要么修，要么在页面上注明「这是片段」。", {}),
    ("", {}),
    ("② 把 tools/cpp_lab/ 当成语法手册的活页", {"bold": True, "color": P["green"]}),
    ("13 个程序每个都自成一个最小可复现例。忘了 std::forward 写在哪，跑 02；"
     "忘了异常安全三级怎么写，跑 10。", {}),
    ("", {}),
    ("③ 把三条命令记成肌肉记忆", {"bold": True, "color": P["green"]}),
    ("日常 -Wall -Wextra -Wconversion；测试 -fsanitize=address,undefined；"
     "并发 -fsanitize=thread。这三条能挡住本讲 13 个坑里的 11 个。", {}),
], size=12.0, gap=6)
quote(s, M, 5.62, 11.6, 0.72,
      [("剩下两个（严格别名、内存序）挡不住 —— 它们只在换架构那天出现，只能靠规则。",
        {"bold": True, "color": P["orange"]})], size=11.5)
closing(s, "附录 A 完。正文 24 讲 + 本附录 1 讲。", prs, total=TOTAL)

prs.save(OUT)
print("saved:", os.path.abspath(OUT), "pages:", len(prs.slides._sldIdLst))