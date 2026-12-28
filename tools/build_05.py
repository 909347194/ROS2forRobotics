# -*- coding: utf-8 -*-
"""生成 05-数组字符串vector与CMake.pptx（37 页，暖白纸感 · 墨绿主线）。

主线：PART 01 数据怎么装（C 数组 → std::array → std::string → std::vector
      → 迭代器与失效 → 二维存储 → 激光练习）
      PART 02 工程怎么建（为什么构建 → 三行骨架 + 四命令 → 拆三文件
      → add_library → PUBLIC/PRIVATE → out-of-source → 工程模板 → VSCode）

全部示例代码在 tools/05_lab 真实编译运行（Ubuntu 22.04 / g++ 11.4 / cmake 3.22，
-O2，另有标注除外），本文件引用的每个数字、告警与 ASan 报告均取自
tools/05_lab/OBSERVED.txt；benchmark 倍数随机器变化，页内已注明边界。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decklib_paper import *          # noqa: F401,F403
from decklib import _rgb
from figlib import shape, arrow
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE

TOTAL = 37
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "docs", "LearningCPP", "05-数组字符串vector与CMake.pptx")

SOFT_GREEN = "DCE8E1"
SOFT_ORANGE = "F3E2D2"


# ------------------------------------------------------------------ 通用版式
def add_note(s, txt):
    s.notes_slide.notes_text_frame.text = txt


def page_head(s, kicker, head, sub=None):
    """页眉：小节标签 + 陈述句标题 + 可选口径；返回正文起始 y。"""
    text(s, M, 0.36, CW, 0.26, kicker, size=14, color=P["orange"], bold=True)
    text(s, M, 0.62, CW, 0.52, head, size=28, color=P["green"], bold=True)
    if sub:
        text(s, M, 1.17, CW, 0.28, sub, size=15.5, color=P["sub"])
        hairline(s, 1.56, M, CW)
        return 1.72
    hairline(s, 1.24, M, CW)
    return 1.40


def foot(s, prs, txt):
    hairline(s, 6.98, M, CW, color=P["line2"])
    text(s, M, 7.07, CW - 1.5, 0.24, txt, size=12.5, color=P["faint"])
    n = len(prs.slides)
    text(s, W - M - 1.3, 7.07, 1.3, 0.24, f"{n:02d} / {TOTAL}", size=12.5,
         color=P["faint"], align=PP_ALIGN.RIGHT)


def sublabel(s, x, y, w, txt, color=None):
    text(s, x, y, w, 0.28, txt, size=15, color=color or P["green"], bold=True)


def out_panel(s, x, y, w, h, lines, size=11.7):
    """实测输出：浅底 + 左侧色条，等宽字体。"""
    rect(s, x, y, w, h, fill=P["wash"])
    rect(s, x, y, 0.055, h, fill=P["teal"])
    yy = y + 0.14
    step = size * 1.36 / 72.0
    for ln in lines:
        if ln:
            text(s, x + 0.18, yy, w - 0.26, step + 0.02, ln, size=size,
                 color=P["ink"], font=MONO, align=PP_ALIGN.LEFT)
        yy += step


def cards3(s, y, items, title_size=18, body_size=17, body_h=0.88):
    """三列编号要点：细线 + 编号，不用卡片框。"""
    gap = 0.36
    w = (CW - gap * 2) / 3.0
    x = M
    for i, (t, d) in enumerate(items):
        hairline(s, y, x, w, color=P["line"])
        text(s, x, y + 0.10, 0.55, 0.26, f"0{i + 1}", size=13.5,
             color=P["orange"], bold=True)
        text(s, x + 0.54, y + 0.06, w - 0.54, 0.32, t, size=title_size,
             color=P["ink"], bold=True)
        text(s, x, y + 0.48, w, body_h, d, size=body_size, color=P["sub"],
             line_spacing=1.28)
        x += w + gap


def nlist(s, x, y, w, items, tsize=18, dsize=16, gap=0.18):
    """纵向编号要点，返回底部 y。"""
    for i, (t, d) in enumerate(items):
        text(s, x, y + 0.01, 0.50, 0.28, f"0{i + 1}", size=13.5,
             color=P["orange"], bold=True)
        text(s, x + 0.50, y - 0.03, w - 0.50, 0.32, t, size=tsize,
             color=P["ink"], bold=True)
        if d:
            text(s, x + 0.50, y + 0.31, w - 0.50, 0.66, d, size=dsize,
                 color=P["sub"], line_spacing=1.28)
            y += 0.31 + 0.62 + gap
        else:
            y += 0.36 + gap
    return y


def part_page(prs, num, name, points, lecture, sub=None):
    s = page(prs)
    text(s, M + 0.10, 1.28, 3.6, 1.75, num, size=110, color=P["line"], bold=True)
    text(s, M + 0.12, 3.20, 7.4, 0.30, lecture, size=15, color=P["orange"], bold=True)
    text(s, M + 0.12, 3.54, 7.4, 0.66, name, size=32, color=P["green"], bold=True)
    rect(s, M + 0.12, 4.38, 1.0, 0.05, fill=P["orange"])
    if sub:
        text(s, M + 0.12, 4.66, 6.9, 0.72, sub, size=17, color=P["sub"],
             line_spacing=1.30)
    y = 1.50
    for i, (t, d) in enumerate(points, 1):
        text(s, 7.70, y, 0.60, 0.30, f"0{i}", size=15, color=P["faint"], bold=True)
        text(s, 8.16, y - 0.04, 4.5, 0.34, t, size=18.5, color=P["ink"], bold=True)
        text(s, 8.16, y + 0.36, 4.5, 0.62, d, size=15.5, color=P["sub"],
             line_spacing=1.28)
        y += 1.18
    return s


def code_page(prs, kicker, head, code_text, out_lines, cards, sub=None,
              code_size=12.5, out_size=11.7, code_w=6.05, gap=0.34,
              out_label="运行结果（本机实测）", code_label="代码",
              out_h=None, highlight=None, cards_y=None, quote_txt=None,
              quote_size=17, card_title_size=18, card_body_size=17,
              card_body_h=0.88, extra_top=None):
    """标准代码页：左代码、右实测输出、下三条要点。"""
    s = page(prs)
    y = page_head(s, kicker, head, sub)
    out_w = CW - code_w - gap
    sublabel(s, M, y, code_w, code_label, color=P["green"])
    sublabel(s, M + code_w + gap, y, out_w, out_label, color=P["teal"])
    ytop = y + 0.32
    bottom = code(s, M, ytop, code_w, code_text, size=code_size,
                  highlight=highlight)
    oh = out_h or max(1.20, len(out_lines) * out_size * 1.36 / 72.0 + 0.30)
    out_panel(s, M + code_w + gap, ytop, out_w, oh, out_lines, size=out_size)
    cy = cards_y if cards_y is not None else max(5.05, max(bottom, ytop + oh) + 0.26)
    if cy - max(bottom, ytop + oh) > 0.50:
        hairline(s, cy - 0.22, M, CW)
    cards3(s, cy, cards, title_size=card_title_size, body_size=card_body_size,
           body_h=card_body_h)
    if quote_txt:
        quote(s, M, 6.30, CW, 0.52, quote_txt, size=quote_size)
    return s


# ================================================================ 01 封面
def p01(prs):
    s = page(prs)
    rect(s, 0, 0, 0.14, H, fill=P["green"])
    text(s, 1.05, 0.78, 7.6, 0.28, "LearningCPP · 模块 A 入门 · 第 05 讲",
         size=15, color=P["orange"], bold=True)
    text(s, 1.05, 1.28, 7.2, 1.55, "数组、字符串、vector\n与 CMake",
         size=38, color=P["green"], bold=True, line_spacing=1.12)
    text(s, 1.05, 3.00, 7.2, 0.42, "把数据装进容器，把文件编成工程。",
         size=20, color=P["sub"])
    rect(s, 1.05, 3.62, 1.1, 0.05, fill=P["orange"])

    facts = [
        ("PART 01 · 容器", "数组 · string · vector"),
        ("PART 02 · CMake", "三行骨架 · 四命令 · 工程模板"),
        ("本机实测", "g++ 11.4 · cmake 3.22"),
    ]
    x = 1.05
    for i, (t, d) in enumerate(facts):
        if i > 0:
            rect(s, x - 0.30, 4.12, 0.012, 0.62, fill=P["line"])
        text(s, x, 4.08, 2.85, 0.30, t, size=16, color=P["green"], bold=True)
        text(s, x, 4.44, 2.85, 0.28, d, size=13.5, color=P["sub"])
        x += 2.92

    # 右侧目录
    items = [
        ("01", "数组与 std::array", "C 数组的 3 个边界"),
        ("02", "std::string", "文本、npos、c_str 视图"),
        ("03", "std::vector", "size / capacity 与扩容"),
        ("04", "迭代器与二维数据", "失效规则与存储布局"),
        ("05", "CMake 最小工程", "四命令 + 工程目录模板"),
    ]
    y0, step = 1.10, 0.94
    for i, (num, t, d) in enumerate(items):
        y = y0 + i * step
        text(s, 8.95, y + 0.04, 0.55, 0.26, num, size=14, color=P["orange"], bold=True)
        text(s, 9.52, y - 0.04, 3.25, 0.32, t, size=18, color=P["ink"], bold=True)
        text(s, 9.52, y + 0.34, 3.25, 0.26, d, size=13.5, color=P["sub"])
        if i < len(items) - 1:
            hairline(s, y + 0.76, 8.95, 3.75, color=P["line2"])

    quote(s, 1.05, 5.55, 11.7, 0.72,
          "前置：A04 内存四区与指针。学完能：用三种容器装数据，用四条 CMake 命令建多文件工程。",
          size=16.5)
    foot(s, prs, "A05 · 模块 A 收官讲 · 示例全部在本机编译运行（tools/05_lab）")
    add_note(s, "今天是模块 A 的收官讲，分两段：先讲数据怎么装进容器，再讲怎么用 CMake 把多个文件组织成工程。所有示例都在本机真跑过，输出就贴在每页右边。")


# ================================================================ 02 路线图
def p02(prs):
    s = page(prs)
    page_head(s, "本讲路线", "这一讲解决两个问题：数据怎么装、工程怎么建")

    def block(x, w, tag, rows):
        text(s, x, 1.52, w, 0.30, tag, size=16, color=P["orange"], bold=True)
        hairline(s, 1.90, x, w)
        y = 2.04
        for i, (t, d) in enumerate(rows, 1):
            text(s, x, y + 0.02, 0.45, 0.26, f"0{i}", size=13.5,
                 color=P["faint"], bold=True)
            text(s, x + 0.45, y - 0.03, w - 0.45, 0.32, t, size=18,
                 color=P["ink"], bold=True)
            text(s, x + 0.45, y + 0.32, w - 0.45, 0.28, d, size=14.5,
                 color=P["sub"])
            y += 0.80

    block(M, 5.85, "PART 01 · 容器（p3–p22）", [
        ("C 数组：定长、不检查、传参退化", "p5–p7 · 三个边界一次看清"),
        ("std::string：文本、npos、c_str 视图", "p8–p11 · 九组接口速查"),
        ("std::vector：size / capacity / reserve", "p12–p16 · 扩容三步与失效实测"),
        ("迭代器、range-for 与二维存储", "p17–p20 · 失效规则与操作速查"),
        ("综合练习：一帧 360 点激光", "p21–p22 · 容器怎么选"),
    ])
    block(6.83, 5.85, "PART 02 · CMake（p23–p37）", [
        ("为什么需要构建系统", "p24 · 裸 g++ 的痛点与 CMake 的分工"),
        ("三行骨架 + 四个命令", "p25 · add_* 与 target_*"),
        ("三文件 → CMakeLists → 库 + 链接", "p26–p29 · target 关系图"),
        ("PUBLIC / PRIVATE 与 out-of-source", "p30–p31 · 改一个词就报错"),
        ("工程目录模板 + VSCode", "p32–p33 · 后面 18 讲都照它摆"),
    ])
    quote(s, M, 6.22, CW, 0.56,
          "容器一上量就会跨文件——所以 PART 01 讲数据怎么装，紧接着 PART 02 讲工程怎么建。",
          size=17)
    foot(s, prs, "两个部分、37 页：容器 22 页 + CMake 15 页")
    add_note(s, "这一页是本讲的地图：左边是容器，从 C 数组一路走到 vector、迭代器和二维存储；右边是 CMake，从为什么需要构建系统讲到工程目录模板。两边在最后会合：把激光代码拆成库，用 CMake 编起来。")


# ================================================================ 03 PART 01
def p03(prs):
    s = part_page(prs, "01", "容器：数据怎么装",
                  [("C 数组：能用，但要看清边界", "长度写死、越界不检查、传参退化成指针"),
                   ("三个标准容器", "定长 array、文本 string、变长 vector，各补一个短板"),
                   ("扩容与失效：vector 的核心代价", "size 与 capacity、reserve、旧指针失效"),
                   ("把容器用到激光数据上", "一帧 360 点：reserve + range-for + 统计")],
                  "A05 · PART 01 · 数组 / 字符串 / vector",
                  sub="机器人里的数据，几乎都是“一串同类的东西”。这一部分只回答一个问题：这一串怎么装才不出错。")
    foot(s, prs, "PART 01 · 容器：从 C 数组的边界走到 vector 的扩容与失效")
    add_note(s, "进入第一部分：容器。我们不会按手册罗列接口，而是沿着一条主线走：C 数组能用但有三个边界，std::array、std::string、std::vector 分别补上哪个短板，最后讲清楚 vector 扩容的代价。")


# ================================================================ 04 场景引入
def p04(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · 引入", "机器人程序里的数据，先问三个问题",
                  "一帧激光、一个话题名、一帧点云——数据形态不同，容器就不同")
    cards3(s, y + 0.02, [
        ("固定长度 → std::array",
         "一帧 360 点激光，长度编译期已知：std::array<LaserPoint, 360>，栈上分配、传参不退化。"),
        ("文本 → std::string",
         "话题名 \"/scan\"、frame_id \"base_link\"、参数路径：拼接、查找、截取都是日常操作。"),
        ("变长 → std::vector",
         "点数运行期才知道、尾部不断 push_back：连续内存、容量不够自动扩容。"),
    ], body_h=1.10)
    code(s, M, 3.86, CW, r'''struct LaserPoint { float angle; float range; };

std::array<LaserPoint, 360> fixed;   // 固定长度：栈上、不退化
std::string topic = "/scan";        // 文本：话题名、frame_id
std::vector<LaserPoint> scan;       // 变长：点数运行期才知道''', size=14.5)
    quote(s, M, 5.92, CW, 0.56,
          "判断顺序：要不要变长？→ 是不是文本？→ 要不要随机访问？先想操作，再选容器。",
          size=17)
    foot(s, prs, "PART 01 · 引入：三种数据形态对应三种容器")
    add_note(s, "先看机器人里的三个真实数据：一帧 360 点激光，长度已知，用 std::array；话题名是文本，用 std::string；点云点数运行期才知道，用 std::vector。判断顺序是：要不要变长、是不是文本、要不要随机访问。")


# ================================================================ 05 C 数组
def p05(prs):
    s = code_page(prs, "PART 01 · 容器 · C 数组（1/3）",
              "C 数组：连续一段栈内存，长度写在类型里",
              r'''int a[3] = {1, 2, 3};
a[0] = 10;                  // 下标改元素
int sum = 0;
for (int i = 0; i < 3; ++i)
    sum += a[i];            // 下标遍历''',
              ["sizeof(a)=12  sizeof(a[0])=4",
               "元素个数 = 12 / 4 = 3",
               "a = {10, 2, 3}  求和 = 15"],
              [("长度编译期固定",
                "int a[3] 的类型里就写着 3；想换长度只能改代码、重新编译。"),
               ("下标不检查",
                "越界读写是未定义行为：编译不报错，运行时可能悄悄改坏别的变量。"),
               ("连续内存",
                "元素首尾相接，sizeof(a) 一次就能算出整块占多少字节。")],
              card_body_h=0.92)
    foot(s, prs, "PART 01 · C 数组：声明、初始化、下标遍历")
    add_note(s, "先看最基础的 C 数组：长度写在类型里，内存连续，sizeof 可以一次拿到整块字节数。但下标不做检查，越界是未定义行为——后面的容器都在补这个短板。")
    return s


# ================================================================ 06 退化
def p06(prs):
    s = code_page(prs, "PART 01 · 容器 · C 数组（2/3）",
                  "C 数组传进函数：长度信息会丢",
                  r'''int sum_c_array(int p[], int n) {
    int s = 0;
    for (int i = 0; i < n; ++i) s += p[i];
    printf("%zu\n", sizeof(p));  // 8 字节：指针
    return s;
}

int main() {
    int a[3] = {1, 2, 3};
    printf("%d\n", sum_c_array(a, 3));
}''',
                  ["g++ 告警（-Wsizeof-array-argument）:",
                   "  'sizeof' on array function parameter",
                   "  'p' will return size of 'int*'",
                   "[main]     sizeof(a) = 12 字节（数组）",
                   "[函数内]   sizeof(p) = 8 字节（指针）",
                   "[main]     求和 = 15"],
                  [("形参 int p[] 就是 int*",
                    "方括号在这里只是写法，函数拿到的只是一个指针。"),
                   ("长度必须另外传",
                    "所以函数签名里总有第二个参数 n；传错 n 同样会越界。"),
                   ("std::array 不退化",
                    "按 const 引用传 std::array，size() 在函数里仍然可用。")],
                  code_size=12, out_size=11.3, card_body_h=0.92)
    foot(s, prs, "PART 01 · C 数组传参：退化成指针，长度单独传")
    add_note(s, "C 数组一旦传进函数，形参 int p[] 就等价于 int*，sizeof(p) 只剩 8 字节。编译器会用 -Wsizeof-array-argument 提醒你。所以老接口总要多传一个长度 n，传错一样越界。下一页看 std::array 怎么避免这件事。")
    return s


# ================================================================ 07 std::array
def p07(prs):
    s = code_page(prs, "PART 01 · 容器 · std::array（3/3）",
                  "std::array：长度跟着类型走，不再退化",
                  r'''std::array<int, 3> b{4, 5, 6};
b[1] = 5;             // 下标：不检查
b.at(1);              // 带检查：越界抛异常
b.size();             // 3
for (int v : b) ...   // 范围 for

std::array<int, 3> y{};  // {} 零初始化''',
                  ["b.size()=3  b[1]=5  b.at(1)=5",
                   "求和 = 15",
                   "b.at(10) 抛出:",
                   "  array::at: __n (which is 10)",
                   "  >= _Nm (which is 3)",
                   "y = {0, 0, 0}"],
                  [("长度是类型的一部分",
                    "std::array<int, 3>：3 写在类型里，按引用传参也不丢。"),
                   ("[] 与 at() 的分工",
                    "下标快但不查；at() 越界抛 out_of_range，调试期优先用。"),
                   ("和 C 数组一样在栈上",
                    "不分配堆内存；现代 C++ 替代定长 C 数组的首选。")],
                  out_h=1.85, card_body_h=0.92)
    foot(s, prs, "PART 01 · std::array：长度是类型的一部分，不退化")
    add_note(s, "std::array 把长度写进类型：std::array<int, 3>。按 const 引用传参时不退化，函数里还能用 size()。访问元素有两种：operator[] 不检查，at() 越界抛 out_of_range。它和 C 数组一样在栈上，不分配堆内存。")
    return s


# ================================================================ 08 string 基础
def p08(prs):
    s = code_page(prs, "PART 01 · 容器 · std::string（1/3）",
                  "std::string：一块连续字符 + 自己记长度",
                  r'''std::string topic = "/scan";
topic += "_raw";          // 原地追加
topic.size();             // 9
topic.find("scan");       // 1
topic.find("lidar") == std::string::npos;
topic.substr(0, 4);       // 截取
topic.c_str();            // 只读视图''',
                  ["topic=\"/scan\"  size=5",
                   "+= \"_raw\" -> \"/scan_raw\"",
                   "  size=9",
                   "find(\"scan\") = 1",
                   "find(\"lidar\") == npos ? 1",
                   "npos = 18446744073709551615"],
                  [("长度独立保存",
                    "不靠结尾 '\\0' 判断长度；中间可有 NUL，但交给 C 接口会截断。"),
                   ("find 找不到返回 npos",
                    "npos 是最大无符号整数，不能拿 int 的 -1 来比较。"),
                   ("文本与二进制分开",
                    "点云、图像用 vector<uint8_t>，避免编码与 NUL 混淆。")],
                  out_h=1.95, card_body_h=0.95)
    foot(s, prs, "PART 01 · std::string：文本用 string，二进制用字节容器")
    add_note(s, "std::string 内部是一块连续字符，但长度是自己记的，不靠结尾的 0。找子串找不到时返回 npos——它是最大无符号整数，千万别用 int 的 -1 去比。文本用它，点云和图像这种二进制数据用 vector<uint8_t>。")
    return s


# ================================================================ 09 string 操作
def p09(prs):
    s = code_page(prs, "PART 01 · 容器 · std::string（2/3）",
                  "截取越界会抛异常，数值转换要防非法输入",
                  r'''std::string frame = "base_link";
frame.substr(0, 4);        // "base"
frame.substr(99);          // 越界：抛 out_of_range

double step = std::stod("0.001");
int n = std::stoi("360");
std::to_string(step);      // "0.001000"
std::stod("not-a-number"); // 非法：抛 invalid_argument''',
                  ["\"base_link\".substr(0, 4) = \"base\"",
                   "substr(99) 抛出:",
                   "  basic_string::substr: __pos (which is 99)",
                   "  > this->size() (which is 9)",
                   "stod(\"0.001\")=0.001  stoi(\"360\")=360",
                   "to_string(0.001) = \"0.001000\"",
                   "from_chars(\"1.5e-3\")=0.0015  错误码=0",
                   "stod(\"not-a-number\") 抛出: stod"],
                  [("越界不静默",
                    "substr 越界抛 std::out_of_range；先检查 pos < size()。"),
                   ("非法输入抛异常",
                    "stod / stoi 解析失败抛 invalid_argument；生产代码要 try/catch。"),
                   ("性能敏感用 from_chars",
                    "C++17，不抛异常、返回错误码；解析 CSV 与参数优先。")],
                  code_size=12, out_size=11.0, out_h=2.55, card_body_h=0.92)
    foot(s, prs, "PART 01 · std::string：截取、比较、数值互转")
    add_note(s, "截取越界不会静默截断，substr 直接抛 out_of_range。字符串和数值互转用 stod、stoi、to_string，但输入非法时会抛异常，生产代码要接住。性能敏感的地方用 C++17 的 from_chars，它不抛异常，返回错误码。")
    return s


# ================================================================ 10 string 接口表
def p10(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::string（3/3）",
                  "string 九组接口：按操作找函数",
                  "只列 ROS2 代码里最常用的；完整签名查 cppreference")
    rows = [
        ["类别", "代表接口", "机器人里的用处"],
        ["构造 / 赋值", "string s = \"/scan\";  s = \"odom\";", "话题名、frame_id"],
        ["长度 / 判空", "size()  ·  empty()", "判断参数或话题名是否为空"],
        ["访问元素", "[]  ·  at()  ·  front()  ·  back()", "取 frame_id 首字符判断类型"],
        ["查找", "find()  ·  rfind()  ·  npos", "判断话题前缀 / 后缀"],
        ["截取", "substr(pos, n)", "切出命名空间前缀"],
        ["修改", "+=  ·  append()  ·  insert()  ·  erase()", "拼话题名、去前后缀"],
        ["比较", "compare()  ·  ==  ·  starts_with()（C++20）", "比较坐标系名"],
        ["数值互转", "stod  ·  stoi  ·  to_string  ·  from_chars", "解析参数与 CSV"],
        ["C 接口", "c_str()  ·  data()  ·  string_view", "对接 C API 与零拷贝视图"],
    ]
    table(s, M, y + 0.04, CW, [1.70, 5.35, 5.03], rows, size=14.5, row_h=0.45)
    text(s, M, 6.30, CW, 0.40,
         "本讲展开最常用的五组：拼接、查找、截取、数值互转、c_str 视图。", size=16,
         color=P["sub"])
    foot(s, prs, "PART 01 · std::string：九组接口速查")
    add_note(s, "这一页当字典用：九组接口按操作分类，右边是机器人里的典型用处。不需要背，写代码时知道该找哪一行就行。")
    return s


# ================================================================ 11 视图
def p11(prs):
    s = code_page(prs, "PART 01 · 容器 · std::string（3/3）",
                  "c_str() 与 string_view 只是视图，不是所有者",
                  r'''const char* p;
{
    std::string t = "/odom";
    p = t.c_str();
}                          // t 析构：p 悬垂
std::cout << p;            // 读到残留（未定义行为）

std::string_view sv = std::string("/scan_raw");
// 临时串立刻销毁，sv 悬垂''',
                  ["作用域外读 p: [/odom]",
                   "  // 悬垂，读到残留（未定义行为）",
                   "string_view size=9 读内容: [/scan_raw]",
                   "  // 悬垂"],
                  [("视图不拥有内存",
                    "c_str()、data()、string_view 都指向原串；原串改动或销毁就失效。"),
                   ("读到残留 ≠ 安全",
                    "内存没被复用时看似正常；一旦被重写，就是未定义行为。"),
                   ("长期持有就复制",
                    "要保存就存成 std::string，不要存裸指针或 string_view。")],
                  out_h=1.60, card_body_h=0.95)
    foot(s, prs, "PART 01 · std::string：c_str() / string_view 的生命周期")
    add_note(s, "c_str() 和 string_view 都只是视图，不拥有内存。作用域结束时原串一析构，指针就悬垂。本机实测还能读到残留内容，但这不代表安全——内存一被复用就是未定义行为。需要长期持有就复制成 std::string。")
    return s


# ================================================================ 12 vector 概念
def p12(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（1/7）",
                  "vector：变长的一块连续堆内存")

    sublabel(s, M, y, 6.2, "一帧激光在 vector 里的样子")
    y0 = y + 0.42
    text(s, M + 0.05, y0, 2.9, 0.28, "size = 5（已有元素）", size=14.5,
         color=P["green"], bold=True)
    text(s, M + 3.05, y0, 3.2, 0.28, "capacity = 8（已分配 8 格）", size=14.5,
         color=P["orange"], bold=True)
    cell_w, cell_h, cgap = 0.72, 0.60, 0.05
    cx = M + 0.15
    cy = y0 + 0.38
    for i in range(8):
        fill = SOFT_GREEN if i < 5 else P["wash"]
        line = P["green"] if i < 5 else P["line"]
        rect(s, cx + i * (cell_w + cgap), cy, cell_w, cell_h, fill=fill, line=line)
        if i < 5:
            text(s, cx + i * (cell_w + cgap), cy + 0.14, cell_w, 0.30,
                 f"p{i}", size=13, color=P["green"], bold=True, align=PP_ALIGN.CENTER)
    text(s, M + 0.05, cy + cell_h + 0.10, 6.2, 0.30,
         "data() → 第 0 格；8 格连续 = capacity × sizeof(LaserPoint)",
         size=12.5, color=P["sub"], font=MONO)
    lines = [("size", "已有元素数：用到第几格", P["green"]),
             ("capacity", "已分配格子数：能装多少，恒有 capacity ≥ size", P["orange"]),
             ("超出 capacity", "扩容三步：申请新块 → 搬元素 → 释放旧块", P["ink"])]
    ly = cy + cell_h + 0.62
    for t1, t2, col in lines:
        text(s, M, ly, 1.45, 0.30, t1, size=15.5, color=col, bold=True)
        text(s, M + 1.55, ly + 0.01, 4.75, 0.30, t2, size=14.0, color=P["sub"])
        ly += 0.44

    sublabel(s, 6.95, y, 5.75, "典型用法")
    code(s, 6.95, y + 0.34, 5.75, r'''std::vector<LaserPoint> scan;
scan.reserve(360);   // 已知 360 点，先留位
for (...) {
    scan.push_back({angle, range});
}
scan.data();         // 首地址，可传 C 接口''', size=12.5)
    text(s, 6.95, y + 2.30, 5.75, 0.70,
         "vector 对象本身只有三个字段：data 指针、size、capacity；接口与 array 基本一致。",
         size=15.5, color=P["sub"], line_spacing=1.30)

    cards3(s, 5.15, [
        ("运行期才知道长度",
         "std::array 长度编译期固定；激光点数、点云点数常常运行期才定。"),
        ("连续内存，缓存友好",
         "元素首尾相接；遍历按地址顺序走，缓存命中率高。"),
        ("接口与 array 一致",
         "下标、范围 for、迭代器都支持；换容器几乎不用改代码。"),
    ], body_h=0.86)
    foot(s, prs, "PART 01 · std::vector：data / size / capacity 三个字段")
    add_note(s, "vector 是变长容器：内部一块连续堆内存，三个关键量是 data 首地址、size 已有元素数、capacity 已分配格子数。已知长度就先 reserve，超出 capacity 才触发扩容。它的接口和 array 基本一致，所以切换成本很低。")
    return s


# ================================================================ 13 size & capacity
def p13(prs):
    s = code_page(prs, "PART 01 · 容器 · std::vector（2/7）",
                  "size 与 capacity：两个长度，差一次“扩容”",
                  r'''std::vector<int> v;
for (int i = 0; i < 20; ++i) {
    v.push_back(i);
    std::cout << v.size() << " / "
              << v.capacity() << "\n";
}''',
                  ["size=1   capacity=1",
                   "size=2   capacity=2",
                   "size=3   capacity=4",
                   "size=5   capacity=8",
                   "size=9   capacity=16",
                   "size=17  capacity=32"],
                  [("size ≤ capacity",
                    "size 是已有元素数，capacity 是已分配格子数；恒有 capacity ≥ size。"),
                   ("没超容量不分配",
                    "插入没超 capacity 直接放；超了才触发扩容，容量按 2 倍增长。"),
                   ("clear 不释放容量",
                    "clear() 只把 size 归零，capacity 保留（p20 实测：size=0，capacity=1）。")],
                  out_h=2.05, card_body_h=0.95)
    foot(s, prs, "PART 01 · std::vector：capacity 按 2 倍增长")
    add_note(s, "这一页是本机实测的容量轨迹：size 从 1 涨到 17，capacity 依次是 1、2、4、8、16、32，每次满了就翻倍。size 是已有元素数，capacity 是已分配格子数，永远 capacity 大于等于 size。")
    return s


# ================================================================ 14 扩容三步
def p14(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（3/7）",
                  "扩容三步：申请新块、搬元素、释放旧块",
                  "示意图：旧块 4 格已满，插入第 5 个元素 → 申请 8 格新块")

    def cells(x, y, n, used, label):
        w, h, gap = 0.58, 0.58, 0.05
        text(s, x, y - 0.34, n * (w + gap), 0.28, label, size=14.5,
             color=P["sub"], bold=True)
        for i in range(n):
            fill = SOFT_GREEN if i < used else P["wash"]
            line = P["green"] if i < used else P["line"]
            rect(s, x + i * (w + gap), y, w, h, fill=fill, line=line)
            if i < used:
                text(s, x + i * (w + gap), y + 0.12, w, 0.30, str(i + 1),
                     size=14, color=P["green"], bold=True, align=PP_ALIGN.CENTER)

    cells(M + 0.15, y + 0.60, 4, 4, "旧内存：capacity = 4")
    arrow_shape = shape(s, MSO_SHAPE.RIGHT_ARROW, M + 3.55, y + 0.72, 0.85, 0.34,
                        fill=P["orange"])
    cells(M + 4.85, y + 0.60, 8, 3, "新内存：capacity = 8（搬入 4 旧 + 1 新）")
    text(s, M + 0.15, y + 1.42, 12.0, 0.30,
         "① 申请 8 格新内存   ② 把旧 4 个元素逐个复制/移动过去   ③ 释放旧块，内部指针改指新块",
         size=17, color=P["ink"], bold=True)
    hairline(s, y + 2.02, M, CW)
    cards3(s, y + 2.24, [
        ("翻倍 = 均摊 O(1)",
         "多留一倍空间：扩容次数变 log N 次，总搬家成本摊到每次插入是常数。"),
        ("代价是搬家",
         "分配、复制、释放三步都要时间——反复扩容就反复搬。"),
        ("旧地址全部失效",
         "指向旧块的指针、引用、迭代器全部悬垂；reserve 提前堵住。"),
    ], body_h=0.98)
    quote(s, M, 6.24, CW, 0.56,
          "这正是 A04「悬垂指针」在容器里的翻版：内存搬家了，旧地址就不能再用。",
          size=17)
    foot(s, prs, "PART 01 · std::vector：扩容三步与旧地址失效")
    add_note(s, "为什么扩容贵？看这三步：申请更大的新内存，把旧元素逐个搬过去，再释放旧块、把内部指针改过去。翻倍的好处是均摊下来每次插入是常数时间；代价是搬家，以及所有指向旧块的指针、引用、迭代器全部失效。")
    return s


# ================================================================ 15 reserve 实测
def p15(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（4/7） · 关键页",
                  "提前 reserve 值多少：200 万点，本机实测",
                  "Point 32 字节 · N = 2,000,000 · 5 轮合计 · g++ 11.4 -O2 · 本机 2 vCPU")

    sublabel(s, M, y, 6.2, "耗时（毫秒，越小越快）")
    bars = [("A 不 reserve", 307.16, P["orange"]),
            ("B reserve(N)", 146.59, P["teal"])]
    for i, (label, val, col) in enumerate(bars):
        by = y + 0.48 + i * 0.70
        text(s, M, by, 1.75, 0.30, label, size=15.5, color=P["ink"], bold=True)
        rect(s, M + 1.85, by + 0.03, 2.65, 0.30, fill=P["wash"])
        rect(s, M + 1.85, by + 0.03, 2.65 * val / 320.0, 0.30, fill=col)
        text(s, M + 4.62, by, 1.45, 0.30, f"{val} ms", size=14.5, color=col, bold=True)
    ky = y + 2.02
    text(s, M, ky - 0.08, 2.2, 0.86,
         [("2.10", {"size": 48, "bold": True, "color": P["orange"]}),
          ("×", {"size": 22, "color": P["sub"]})])
    text(s, M + 2.15, ky + 0.06, 4.0, 0.30, "提速（本机单次测量，随机器变化）",
         size=15, color=P["sub"])
    text(s, M, ky + 0.86, 6.2, 0.80,
         "A 组反复扩容：分配新块、搬 2 百万元素、释放旧块；B 组一次留够，循环里不再搬家。",
         size=15, color=P["sub"], line_spacing=1.30)

    sublabel(s, 6.86, y, 5.84, "对照代码")
    code(s, 6.86, y + 0.34, 5.84, r'''std::vector<Point> a;          // A：不 reserve
for (int i = 0; i < N; ++i)
    a.push_back(Point{...});

std::vector<Point> b;
b.reserve(N);                  // B：一次留够
for (int i = 0; i < N; ++i)
    b.push_back(Point{...});''', size=12.5)
    quote(s, M, 6.10, CW, 0.68,
          "结论：已知长度就先 reserve。反复扩容的成本是「分配 + 拷贝 + 释放」× log N 次；倍数随机型与机器变化，方向不变。",
          size=16.5)
    foot(s, prs, "PART 01 · reserve 实测：307.16 ms → 146.59 ms（2.10×）")
    add_note(s, "这一页是实测：200 万个 32 字的点，5 轮合计。不 reserve 是 307 毫秒，先 reserve 是 147 毫秒，约 2.1 倍。倍数会随机器和元素大小变化，但方向稳定：已知长度就先 reserve。")
    return s


# ================================================================ 16 ASan
def p16(prs):
    s = code_page(prs, "PART 01 · 容器 · std::vector（5/7） · 失效现场",
                  "扩容后旧指针失效：ASan 直接报 heap-use-after-free",
                  r'''std::vector<int> v{1, 2, 3};
int* p = &v[0];           // 指向旧内存
for (int i = 4; i <= 10; ++i)
    v.push_back(i);       // 扩容：旧块被释放
*p = 42;                  // 悬垂写：use-after-free''',
                  ["==ERROR: AddressSanitizer: heap-use-after-free",
                   "WRITE of size 4 at 0x502000000010 thread T0",
                   "    #0 ... in main .../invalid.cpp:8",
                   "freed by thread T0 here:",
                   "    #1 ... new_allocator<int>::deallocate",
                   "       （vector 扩容时释放旧块）"],
                  [("旧地址已经交还",
                    "扩容释放旧块后，p 仍指着它：读是 use-after-free，写更危险。"),
                   ("没崩不代表对",
                    "普通编译下可能悄悄覆盖别的数据，属未定义行为。"),
                   ("三条对策",
                    "先 reserve；扩容后重新取 begin()/data()；别在遍历中改容器结构。")],
                  code_size=12.5, out_size=11.0, out_h=2.15,
                  code_label="invalid.cpp（-fsanitize=address -g -O0）",
                  out_label="ASan 输出（节选，本机实测）", card_body_h=0.95)
    foot(s, prs, "PART 01 · std::vector：扩容后旧指针悬垂，ASan 抓 heap-use-after-free")
    add_note(s, "为什么不让你写悬垂指针？看 AddressSanitizer 的真实输出：扩容把旧块释放了，再写 *p 立刻报 heap-use-after-free，栈帧精确指到 invalid.cpp 第 8 行。普通编译下它可能不崩，但那是未定义行为。")
    return s


# ================================================================ 17 迭代器
def p17(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（6/7）",
                  "迭代器与 range-for：写法不同，底层都是 begin / end")
    sublabel(s, M, y, 6.2, "三种遍历写法")
    code(s, M, y + 0.34, 6.2, r'''std::vector<int> v = {1, 2, 3};
for (auto it = v.begin(); it != v.end(); ++it)
    std::cout << *it << " ";     // 1 2 3

for (const auto& p : scan)       // 只读：不拷贝
    use(p);

for (auto& p : scan)             // 要改元素：加引用
    p.range *= 0.9f;''', size=13.5)
    sublabel(s, 7.02, y, 5.68, "三条语义")
    nlist(s, 7.02, y + 0.40, 5.68, [
        ("半开区间 [begin, end)", "end 不指向有效元素，循环条件是 != end"),
        ("只读用 const auto&", "不拷贝也不再改；cbegin()/cend() 拿到 const 迭代器"),
        ("改结构就失效", "push_back / erase 之后旧迭代器作废，必须重新取"),
    ], tsize=17.5, dsize=15.5, gap=0.16)
    quote(s, M, 5.62, CW, 0.56,
          "默认写 for (const auto& x : v)：零拷贝且只读；要改再改成 auto&。",
          size=17)
    foot(s, prs, "PART 01 · 迭代器与 range-for：begin / end 半开区间")
    add_note(s, "迭代器就是泛化的指针：begin 指第一个，end 指末尾之后，循环条件写 != end。range-for 展开以后用的还是迭代器。默认写 const auto&，既不拷贝也防止误改；要改元素才去掉 const。")
    return s


# ================================================================ 18 循环改容器
def p18(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（6/7）",
                  "range-for 里 push_back：正在遍历的 vector 被你改了")
    sublabel(s, M, y, 6.2, "错误：边遍历边加", color=P["orange"])
    code(s, M, y + 0.34, 6.2, r'''for (auto& p : scan) {
    scan.push_back(p);   // 扩容 → 迭代器失效
    // 未定义行为：可能崩溃，也可能悄悄错数据
}''', size=12.5)
    sublabel(s, M, y + 1.72, 6.2, "正确：先留够，再用下标循环", color=P["green"])
    code(s, M, y + 2.06, 6.2, r'''std::size_t n = scan.size();
scan.reserve(n * 2);              // 先留够，防止扩容
for (std::size_t i = 0; i < n; ++i)
    scan.push_back(scan[i]);      // 下标不受扩容影响''', size=13.0)

    sublabel(s, 7.02, y, 5.68, "为什么危险")
    nlist(s, 7.02, y + 0.40, 5.68, [
        ("range-for 背后是迭代器", "展开后缓存了 begin/end，改结构就失效"),
        ("先算好边界", "循环条件是旧的 end；增删元素后它已经不对了"),
        ("要增删：下标 + reserve", "先 reserve 够，或用下标循环；不要边遍历边改结构"),
    ], tsize=17.5, dsize=15.5, gap=0.16)
    quote(s, M, 5.62, CW, 0.56,
          "记住一句话：遍历期间容器的结构不许变；要变就先预留，或者重新开始一轮。",
          size=17)
    foot(s, prs, "PART 01 · std::vector：遍历中改结构的陷阱")
    add_note(s, "range-for 看起来很安全，但它背后仍是迭代器。循环里 push_back 触发扩容，迭代器立刻失效，继续走就是未定义行为。正确做法是先算好 n、先 reserve 够，再用下标循环。")
    return s


# ================================================================ 19 二维数据
def p19(prs):
    s = code_page(prs, "PART 01 · 容器 · 二维数据",
                  "二维数据两种存法：嵌套 vector vs 一维 + 索引",
                  r'''// A 嵌套：每行一块独立内存
std::vector<std::vector<float>> g(
    3, std::vector<float>(4, 0.f));
g[r][c] = v;

// B 一维 + 索引：一整块连续
std::vector<float> g(3 * 4, 0.f);
g[r * 4 + c] = v;''',
                  ["A 第0行=0x5643fc779f30  第1行=...9f50",
                   "  第2行=0x5643fc779f70",
                   "  行间差 32 / 32 字节（行宽 16）→ 不连续",
                   "B 首元素=0x5643fc779f90  末元素=...9fbc",
                   "  首尾差 44 字节 = 11 × sizeof(float)",
                   "  → 一整块连续",
                   "两种存法求和一致: 是（138）"],
                  [("嵌套：每行一次分配",
                    "3 行就是 4 次分配（1 外层 + 3 行）；行与行不连续，缓存不友好。"),
                   ("一维：整块连续",
                    "只分配 1 次；索引自己算 r * COLS + c，按行访问命中率最高。"),
                   ("栅格与点云优先一维",
                    "连续内存可以直接 data() 给 C 接口，也更易被缓存与 SIMD 命中。")],
                  code_size=12.0, out_size=10.8, out_h=2.45, card_body_h=0.92)
    foot(s, prs, "PART 01 · 二维数据：嵌套 vector vs 一维 + 索引（本机实测地址）")
    add_note(s, "二维数据有两种存法。嵌套 vector 每行单独分配，实测行间差 32 字节，而行宽只有 16 字节，说明行与行中间隔着分配开销，不连续。一维加索引只分配一整块，首尾差正好是 11 个 float，完全连续。栅格地图、图像、点云都建议用一维。")
    return s


# ================================================================ 20 vector 速查
def p20(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · std::vector（7/7）",
                  "vector 高频操作速查",
                  "左侧写法来自本讲示例；右侧是容易踩的点")
    rows = [
        ["操作", "写法", "要点"],
        ["尾部添加", "push_back(v)  /  emplace_back(args...)", "emplace 就地构造，少一次拷贝"],
        ["访问元素", "v[i]  /  v.at(i)", "at 带检查抛异常；[] 越界是未定义行为"],
        ["首尾元素", "front()  /  back()", "空 vector 上调用是未定义行为"],
        ["数据指针", "v.data()", "连续内存，可传 C 接口；扩容后失效"],
        ["清空", "clear()", "size 归零，capacity 保留"],
        ["真正释放", "shrink_to_fit()", "非强制；或 vector<T>().swap(v)"],
    ]
    table(s, M, y + 0.04, CW, [1.85, 4.85, 5.38], rows, size=14.5, row_h=0.46)
    out_panel(s, M, y + 3.44, CW, 1.18, [
        "emplace_back 后 size=1",
        "clear() 后 size=0  capacity=1（容量保留）",
        "shrink_to_fit() 后 capacity=0",
    ], size=13.0)
    text(s, M, 6.48, CW, 0.36,
         "对比 C 数组：vector 帮你管内存，但 data() 拿到的指针扩容后同样失效。",
         size=16, color=P["sub"])
    foot(s, prs, "PART 01 · std::vector：高频操作速查")
    add_note(s, "这一页是速查表：push_back 和 emplace_back、[] 和 at、data 和 clear、shrink_to_fit。实际输出在下面：clear 之后 size 是 0，但 capacity 还保留着 1；shrink_to_fit 之后容量才真正归零。")
    return s


# ================================================================ 21 激光练习
def p21(prs):
    s = code_page(prs, "PART 01 · 容器 · 综合练习",
                  "把容器用起来：一帧 360 点激光的最近障碍与平均距离",
                  r'''struct LaserPoint { float angle; float range; };

std::vector<LaserPoint> scan;
scan.reserve(360);               // 已知 360 点
for (int i = 0; i < 360; ++i) {
    float angle = ...;           // 合成一帧
    scan.push_back({angle, range});
}
float nearest = scan[0].range;
double sum = 0.0;
for (const auto& p : scan) {     // 只读遍历
    if (p.range < nearest) nearest = p.range;
    sum += p.range;
}''',
                  ["点数=360  size=360  capacity=360",
                   "最近障碍=0.800 m @ 0.0°",
                   "平均距离=1.755 m"],
                  [("reserve 一次到位",
                    "capacity=360 从头到尾没扩容，循环里没有搬家。"),
                   ("range-for 只读",
                    "const auto& 不拷贝；点云里每个点几十字节时，差距会放大。"),
                   ("下一站 P1 实战",
                    "《激光扫描统计器》会读 CSV、输出直方图——多文件 + 文件读。")],
                  code_size=12.0, out_size=11.4, out_h=1.50, card_body_h=0.95)
    foot(s, prs, "PART 01 · 综合练习：360 点激光 = vector + reserve + range-for")
    add_note(s, "把前面学到的合起来：已知 360 点，先 reserve；循环里 push_back 合成一帧；再用 const auto& 遍历求最近距离和平均距离。实测 capacity 从头到尾都是 360，没有发生扩容。这就是下一讲 P1 实战的雏形。")
    return s


# ================================================================ 22 容器选择
def p22(prs):
    s = page(prs)
    y = page_head(s, "PART 01 · 容器 · 收尾",
                  "容器怎么选：先看操作，再选容器",
                  "标“B11”的容器本讲不展开，后面会系统讲")
    rows = [
        ["需求", "选谁", "理由"],
        ["固定长度的小数组", "std::array", "不分配堆内存、传参不退化"],
        ["变长、尾部增删", "std::vector", "连续内存、缓存友好"],
        ["文本 / 路径 / 话题名", "std::string", "拼接、查找、截取方便"],
        ["频繁头插 / 双端操作", "std::deque", "两端插入都快（B11 讲）"],
        ["按键查参数", "std::unordered_map", "平均 O(1) 查找（B11 讲）"],
    ]
    table(s, M, y + 0.10, CW, [3.10, 3.60, 5.38], rows, size=16, row_h=0.62)
    quote(s, M, 5.72, CW, 0.80,
          "这一讲只展开前三种：array 定长、string 文本、vector 变长。判断顺序：会变长吗？是文本吗？要随机访问吗？——先想操作，再选容器。",
          size=16.5)
    foot(s, prs, "PART 01 · 容器选择速查：array / string / vector")
    add_note(s, "最后把容器选择收一下：固定长度用 array，变长用 vector，文本用 string；deque 和 unordered_map 到 B11 再展开。判断顺序始终是：要不要变长、是不是文本、要不要随机访问。")
    return s


# ================================================================ 23 PART 02 章节
def p23(prs):
    s = part_page(prs, "02", "CMake 最小工程",
                  [("为什么需要构建系统", "多文件、改一个头文件只重编受影响的部分"),
                   ("三行骨架 + 四个命令", "add_executable / add_library / include / link"),
                   ("PUBLIC 与 out-of-source", "头文件路径传给下游；build/ 与源码分离"),
                   ("工程目录模板", "include / src / app 分层，后面 18 讲都照它摆")],
                  "A05 · PART 02 · CMake 最小必要子集",
                  sub="CMake 不是文件列表，是 target 之间的关系。这一部分只讲四个命令，够你把多文件工程编起来。")
    foot(s, prs, "PART 02 · CMake 最小工程：三行骨架 + 四个命令")
    add_note(s, "第二部分：CMake。很多同学觉得 CMake 语法多，其实入门只需要四个命令。这一部分的目标：把三个文件组织成一个工程，先直接编译，再拆成库和可执行文件，最后记住一套目录模板。")
    return s


# ================================================================ 24 为什么
def p24(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 为什么",
                  "为什么需要构建系统：别把编译命令写在脑子里")
    sublabel(s, M, y, 6.2, "裸 g++ 的痛点", color=P["orange"])
    code(s, M, y + 0.34, 6.2, r'''g++ main.cpp laser.cpp pose.cpp \
    utils.cpp driver.cpp ... \
    -I include -o app
# 改一个头文件：全都重编
# 换编译器：命令行重写''', size=13)
    sublabel(s, 7.02, y, 5.68, "CMake 解决什么")
    nlist(s, 7.02, y + 0.40, 5.68, [
        ("依赖管理", "改了哪份，只重编受影响的 target"),
        ("跨平台", "同一份 CMakeLists 生成不同编译器的构建工程"),
        ("与 ROS2 同源", "ament_cmake 就是 CMake 加一层约定"),
    ], tsize=18, dsize=15.5, gap=0.20)
    quote(s, M, 5.90, CW, 0.80,
          "CMake 是两段式：configure 生成构建系统，build 再编译链接。本讲只讲四个命令（A05）；依赖查找、install/export 与 ament 在 D17。",
          size=16.5)
    foot(s, prs, "PART 02 · 为什么需要构建系统：依赖、跨平台、与 ROS2 同源")
    add_note(s, "为什么不用裸 g++？一个两个文件还行，文件一多，命令行会越写越长；改一个头文件全都要重编；换个编译器又得重写命令行。CMake 解决的是依赖管理、跨平台，以及和 ROS2 的 ament_cmake 同源。")
    return s


# ================================================================ 25 骨架 + 四命令
def p25(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 三行骨架",
                  "CMakeLists.txt：三行骨架 + 四个命令")
    sublabel(s, M, y, 5.9, "最小骨架")
    code(s, M, y + 0.34, 5.9, r'''cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)
add_executable(app main.cpp)''', size=13, highlight={1, 2, 3})
    sublabel(s, 6.75, y, 5.95, "四个命令（本讲全部内容）")
    rows = [
        ["命令", "作用"],
        ["add_executable", "造可执行 target"],
        ["add_library", "造库 target"],
        ["target_include_directories", "给 target 加头文件搜索路径"],
        ["target_link_libraries", "声明 target 之间的链接关系"],
    ]
    table(s, 6.75, y + 0.34, 5.95, [2.75, 3.20], rows, size=13.5, row_h=0.58)
    cards3(s, 4.95, [
        ("三行骨架各管一件事",
         "最低版本、工程名、第一个可执行 target；后面的命令都围绕 target 展开。"),
        ("四个命令都围绕 target",
         "理解 CMake 的钥匙：不是把文件罗列出来，而是声明 target 与它们的关系。"),
        ("本讲不展开的",
         "find_package、install/export、生成器表达式——留到 D17 讲。"),
    ], body_h=0.92)
    foot(s, prs, "PART 02 · CMake 三行骨架 + 四个命令")
    add_note(s, "CMakeLists 的最小骨架就三行：最低版本、工程名、第一个可执行 target。本讲讲四个命令：add_executable、add_library、target_include_directories、target_link_libraries。记住：CMake 不是文件列表，是 target 之间的关系。")
    return s


# ================================================================ 26 三文件
def p26(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 代码演示",
                  "代码演示：把激光代码拆成三个文件",
                  "分工：.h 放声明，.cpp 放定义，main.cpp 只负责组装")
    x = M
    w = 3.86
    gap = 0.25
    code(s, x, y + 0.06, w, r'''// laser.h：只放声明
#pragma once
struct LaserPoint {
  float angle;
  float range;
};
float nearest(
  const LaserPoint*, int);''', size=12.0)
    code(s, x + w + gap, y + 0.06, w, r'''// laser.cpp：放实现
#include "laser.h"
float nearest(
    const LaserPoint* p,
    int n) {
  float m = p[0].range;
  for (int i = 1; i < n; ++i)
    if (p[i].range < m)
      m = p[i].range;
  return m;
}''', size=12.0)
    code(s, x + 2 * (w + gap), y + 0.06, w, r'''// main.cpp：只负责组装
#include <iostream>
#include "laser.h"
int main() {
  LaserPoint pts[] = {
    {0.0f, 1.0f}, {1.0f, 0.5f},
    {2.0f, 2.0f},
  };
  std::cout
      << nearest(pts, 3)
      << "\n";
}''', size=12.0)
    quote(s, M, 5.52, CW, 0.62,
          "拆分依据：每个文件单一职责——改激光算法只动 laser.cpp，换入口只动 main.cpp，接口声明在 laser.h。",
          size=17)
    foot(s, prs, "PART 02 · 三文件分工：laser.h / laser.cpp / main.cpp")
    add_note(s, "把一坨代码拆成三个文件：laser.h 只放声明和结构体，laser.cpp 放实现，main.cpp 负责组装。每个文件只做一件事——以后改算法只动 laser.cpp，换入口只动 main.cpp。")
    return s


# ================================================================ 27 add_executable 直编
def p27(prs):
    s = code_page(prs, "PART 02 · CMake · 第一步",
                  "第一步：用 add_executable 把三个文件编成一个可执行",
                  r'''cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)

add_executable(app src/laser.cpp app/main.cpp)
target_include_directories(app PRIVATE include)''',
                  ["构建日志（cmake --build build）:",
                   "[ 33%] Building CXX object .../laser.cpp.o",
                   "[ 66%] Building CXX object .../main.cpp.o",
                   "[100%] Linking CXX executable app",
                   "[100%] Built target app",
                   "运行: nearest = 0.5"],
                  [("三行骨架",
                    "最低版本、工程名、语言 CXX；任何 CMakeLists 都从这三行开始。"),
                   ("add_executable 直编",
                    "所有 .cpp 直接编进 app：能跑，但 laser 不能被别的程序复用。"),
                   ("改一处只重编一处",
                    "构建系统按时间戳判断，只重新编译受影响的 .o。")],
                  code_size=12.5, out_size=11.0, out_h=2.05, card_body_h=0.92)
    foot(s, prs, "PART 02 · CMake 第一步：add_executable 直编三个文件")
    add_note(s, "先跑通再优化：用 add_executable 把 src/laser.cpp 和 app/main.cpp 一起编进 app，再加一句 include 路径。构建日志四行，运行输出 nearest = 0.5。问题是 laser 没法给别的程序复用——下一页拆成库。")
    return s


# ================================================================ 28 add_library
def p28(prs):
    s = code_page(prs, "PART 02 · CMake · 第二步",
                  "第二步：把 laser 抽成库，app 只负责链接",
                  r'''add_library(laser src/laser.cpp)
target_include_directories(laser
  PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)
add_executable(app app/main.cpp)
target_link_libraries(app PRIVATE laser)''',
                  ["[ 25%] Building CXX object .../laser.cpp.o",
                   "[ 50%] Linking CXX static library liblaser.a",
                   "[ 75%] Building CXX object .../main.cpp.o",
                   "[100%] Linking CXX executable app",
                   "[100%] Built target app",
                   "nearest = 0.5",
                   "--- nm -C liblaser.a ---",
                   "T nearest(LaserPoint const*, int)"],
                  [("add_library 造库",
                    "生成静态库 liblaser.a；laser 成为独立的 target。"),
                   ("PUBLIC 传头文件路径",
                    "app 能 #include \"laser.h\"，靠的就是这句向下游传播。"),
                   ("target_link_libraries",
                    "声明 app 依赖 laser：链接顺序与依赖关系自动处理。")],
                  code_size=12.0, out_size=10.8, out_h=2.65,
                  code_label="CMakeLists.txt（在 27 页三行骨架之后）",
                  card_body_h=0.95)
    foot(s, prs, "PART 02 · CMake 第二步：add_library + target_link_libraries")
    add_note(s, "第二步把 laser.cpp 抽成静态库 target，再让 app 链接它。注意 target_include_directories 必须写 PUBLIC：laser 自己编译要用 include 目录，链接它的 app 也要用。构建日志里可以看到 liblaser.a 单独生成，最后 app 链接成功。")
    return s


# ================================================================ 29 target 关系图
def p29(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · target 关系",
                  "target 关系图：库 target 与可执行 target",
                  "实线箭头：编译 / 链接依赖；虚线：PUBLIC 头文件路径的传播")

    def tb(x, yy, w, h, title, sub, tone):
        c = {"green": P["green"], "orange": P["orange"], "blue": P["blue"],
             "teal": P["teal"]}[tone]
        rect(s, x, yy, w, h, fill=P["bg"], line=c, line_w=1.2)
        text(s, x + 0.10, yy + 0.12, w - 0.20, 0.32, title, size=16,
             color=c, bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 0.10, yy + 0.50, w - 0.20, 0.30, sub, size=13,
             color=P["sub"], align=PP_ALIGN.CENTER)

    yy = y + 0.28
    tb(M + 0.05, yy, 2.85, 0.92, "laser.cpp", "src/laser.cpp", "orange")
    tb(4.35, yy, 3.35, 0.92, "laser（静态库 target）", "产物 liblaser.a", "green")
    tb(8.35, yy, 3.45, 0.92, "app（可执行 target）", "产物 app · 输出 nearest = 0.5", "blue")
    arrow(s, 3.10, yy + 0.37, 1.05, 0.18)
    arrow(s, 7.90, yy + 0.37, 0.30, 0.18)

    tb(M + 0.05, yy + 1.20, 2.85, 0.80, "laser.h", "include/laser.h", "green")
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(3.52), Inches(yy + 1.60),
                                Inches(10.05), Inches(yy + 1.60))
    ln.line.color.rgb = _rgb(P["green"])
    ln.line.width = Pt(1.2)
    ln.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    text(s, 3.65, yy + 1.18, 5.0, 0.32,
         "PUBLIC include 路径：laser → app", size=14, color=P["green"], bold=True)
    text(s, 8.35, yy + 1.14, 3.45, 0.34,
         "app 因此能 #include \"laser.h\"", size=13.5, color=P["sub"])

    cards3(s, y + 2.60, [
        ("一个 target 一个产物",
         "laser 产出 liblaser.a，app 产出可执行文件；各自独立编译。"),
        ("关系用命令声明",
         "include 路径、链接关系都挂在 target 上，CMake 自动排依赖顺序。"),
        ("下游只认 target 名",
         "app 只写 target_link_libraries(app PRIVATE laser)，不用填源文件路径。"),
    ], body_h=0.92)
    quote(s, M, 6.24, CW, 0.56,
          "D17 会在这张图上再加一层「导出 → 被 find_package」；现在先把「库 target + 可执行 target」这对关系记牢。",
          size=16.5)
    foot(s, prs, "PART 02 · CMake target 关系图")
    add_note(s, "这张图把关系画出来：laser.cpp 编成静态库 target，产物 liblaser.a；laser.h 在 include 目录，通过 PUBLIC 路径传给下游；app 通过 target_link_libraries 链接 laser，产物是可执行文件。理解 target 和 target 的关系，CMake 就不再是文件列表。")
    return s


# ================================================================ 30 PUBLIC/PRIVATE
def p30(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 可见性",
                  "PUBLIC / PRIVATE：改一个词，下游立刻编不过")
    sublabel(s, M, y, 6.0, "把 PUBLIC 改成 PRIVATE 后（本机实测节选）", color=P["orange"])
    out_panel(s, M, y + 0.34, 5.95, 1.95, [
        ".../cmake_private/app/main.cpp:3:10:",
        "  fatal error: laser.h: No such file",
        "  or directory",
        "    3 | #include \"laser.h\"",
        "      |          ^~~~~~~~~",
        "compilation terminated.",
    ], size=11.5)
    sublabel(s, 6.80, y, 5.90, "三种可见性")
    rows = [
        ["关键字", "传播范围"],
        ["PRIVATE", "只自己用，不传给下游"],
        ["PUBLIC", "自己用 + 传给下游（头文件路径选它）"],
        ["INTERFACE", "自己不编，只传给下游"],
    ]
    table(s, 6.80, y + 0.34, 5.90, [1.75, 4.15], rows, size=14.5, row_h=0.60)
    cards3(s, y + 2.62, [
        ("头文件为什么 PUBLIC",
         "laser.h 被 app 包含；include 路径不传给下游，app 就找不到它。"),
        ("改的是关系不是清单",
         "PRIVATE / PUBLIC 描述 target 之间怎么传播信息。"),
        ("违反了立刻暴露",
         "找不到头文件是编译期错误，不会悄悄带病运行。"),
    ], body_h=0.95)
    quote(s, M, 6.18, CW, 0.56,
          "一句话：target_include_directories 的 PUBLIC，就是给“链接我的人”也开这扇门。",
          size=17)
    foot(s, prs, "PART 02 · CMake：PUBLIC / PRIVATE 实测")
    add_note(s, "把 PUBLIC 改成 PRIVATE 会怎样？下游 app 编译时直接 fatal error：找不到 laser.h。因为 include 路径没有传播给链接它的 target。PRIVATE 只自己用，PUBLIC 自己用也传给下游，INTERFACE 自己不编只传下游。")
    return s


# ================================================================ 31 out-of-source
def p31(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 构建目录",
                  "out-of-source：构建产物不进源码目录")
    sublabel(s, M, y, 5.9, "推荐：独立 build 目录", color=P["green"])
    code(s, M, y + 0.34, 5.9, r'''cmake -S . -B build
cmake --build build
# 产物全在 build/ 里
# rm -rf build 即可完全重来''', size=13)
    sublabel(s, 6.75, y, 5.95, "不推荐：就地 cmake .", color=P["orange"])
    code(s, 6.75, y + 0.34, 5.95, r'''cmake .        # 缓存撒进源码目录
make
# CMakeCache.txt / CMakeFiles/
# 混在源码里，git 难清理''', size=13)
    rows = [
        ["对比", "out-of-source（-B build）", "就地（cmake .）"],
        ["源码目录", "干净，只有源码与 CMakeLists", "混入缓存与构建产物"],
        ["多配置", "build-debug / build-release 并存", "互相覆盖，只能重来"],
    ]
    table(s, M, y + 1.90, CW, [2.30, 5.20, 4.58], rows, size=15.5, row_h=0.56)
    quote(s, M, 5.98, CW, 0.56,
          "把 build/ 写进 .gitignore——这是工程目录模板的第一条纪律。",
          size=17)
    foot(s, prs, "PART 02 · CMake：out-of-source 构建")
    add_note(s, "构建时永远用 cmake -S . -B build，再 cmake --build build。这样源码目录是干净的，删掉 build 目录就能完全重来，还能同时存在 debug 和 release 两套构建。千万别在源码里就地 cmake .。")
    return s


# ================================================================ 32 工程目录模板
def p32(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · 工程模板",
                  "工程目录模板：后面 18 讲都照它摆")
    # 左侧树
    rect(s, M, y + 0.04, 5.75, 3.90, fill=P["codebg"], line=P["line2"])
    tree_lines = [
        "my_pkg/",
        "  CMakeLists.txt",
        "  include/",
        "    my_pkg/",
        "      laser.h",
        "  src/",
        "    laser.cpp",
        "  app/",
        "    main.cpp",
        "  build/            # 不进 git",
        "  .gitignore",
    ]
    ty = y + 0.18
    for ln in tree_lines:
        text(s, M + 0.22, ty, 5.3, 0.28, ln, size=14.5, color=P["ink"],
             font=MONO, align=PP_ALIGN.LEFT)
        ty += 0.31
    sublabel(s, 6.75, y, 5.95, "配套约定")
    nlist(s, 6.75, y + 0.40, 5.95, [
        ("include/<pkg>/ 防重名", "头文件按包名放一层，多个库共存不冲突"),
        ("src/ 放实现，app/ 放 main", "库代码和入口分离，app 只负责组装"),
        ("build/ 不进版本库", "写进 .gitignore；CMakeLists 指向 include/ 与 src/"),
        ("统一用绝对路径变量", "${CMAKE_CURRENT_SOURCE_DIR}，不写相对路径"),
    ], tsize=16.5, dsize=14.5, gap=0.10)
    quote(s, M, 6.20, CW, 0.56,
          "这是本讲最重要的工程约定——后面所有讲次的代码演示都在这个目录里展开。",
          size=17)
    foot(s, prs, "PART 02 · 工程目录模板：include / src / app / build")
    add_note(s, "这是本讲最重要的工程约定：一个包 my_pkg，CMakeLists.txt、include/my_pkg、src、app、build、.gitignore。头文件按包名放一层，实现放 src，入口放 app，build 不进 git。后面十八讲的代码演示都按这个骨架摆。")
    return s


# ================================================================ 33 VSCode
def p33(prs):
    s = page(prs)
    y = page_head(s, "PART 02 · CMake · VSCode",
                  "VSCode 接上 CMake Tools：从 F5 到一键构建")
    sublabel(s, M, y, 5.95, "装好扩展后做三件事")
    nlist(s, M, y + 0.40, 5.95, [
        ("安装 CMake Tools 扩展", "识别 CMakeLists，状态栏选 target、点一键构建"),
        ("选构建目录 build/", "与命令行一致：out-of-source，不要选源码目录"),
        ("F5 调试 build/app", "launch.json 的 program 指到 build/ 下的产物"),
    ], tsize=17.5, dsize=15.5, gap=0.18)
    sublabel(s, 6.80, y, 5.90, "与 A01 的唯一差别")
    code(s, 6.80, y + 0.34, 5.90, r'''// A01：program 指向 g++ 产物
"program": "${workspaceFolder}/hello"

// A05 起：指向 build/ 里的产物
"program": "${workspaceFolder}/build/app"''', size=12.5)
    quote(s, M, 5.90, CW, 0.80,
          "A01 已经配好 cppdbg 直接调试 g++ 产物；A05 加装 CMake Tools 后只把 program 路径换成 build/ 下——不是重学一套。",
          size=16.5)
    foot(s, prs, "PART 02 · VSCode + CMake Tools：构建目录与 launch.json")
    add_note(s, "VSCode 这边只做三件事：装 CMake Tools 扩展，选 build 作为构建目录，然后把 launch.json 里的 program 从 hello 改成 build/app。A01 已经配好的 cppdbg 不用重学，只改一个路径。")
    return s


# ================================================================ 34 常见错误
def p34(prs):
    s = page(prs)
    y = page_head(s, "本讲收尾", "本讲常见错误清单")
    items = [
        ("vector 扩容后旧指针 / 迭代器失效",
         "先 reserve；扩容后重新取 begin()/data()；别在遍历中改结构。"),
        ("target_include_directories 没写 PUBLIC",
         "库头文件路径不传给下游，app 找不到 laser.h（p30 实测）。"),
        ("就地 cmake . 污染源码目录",
         "用 cmake -S . -B build，并把 build/ 写进 .gitignore。"),
        ("range-for 里 push_back",
         "改结构触发扩容、迭代器失效；用下标循环或先 reserve。"),
        ("c_str() / string_view 长期保存",
         "它们只是视图，原串销毁即悬垂；长期持有就复制成 string。"),
    ]
    yy = y + 0.05
    for i, (t, d) in enumerate(items, 1):
        text(s, M, yy + 0.02, 0.55, 0.30, f"0{i}", size=14, color=P["orange"], bold=True)
        text(s, M + 0.60, yy - 0.02, CW - 0.60, 0.32, t, size=18.5,
             color=P["ink"], bold=True)
        text(s, M + 0.60, yy + 0.36, CW - 0.60, 0.30, d, size=15.5,
             color=P["sub"])
        if i < len(items):
            hairline(s, yy + 0.84, M, CW, color=P["line2"])
        yy += 0.93
    foot(s, prs, "本讲收尾 · 常见错误清单：五条都能在正文页找到实测")
    add_note(s, "把这节最容易错的地方集中再过一遍：扩容后旧指针失效、include 路径忘写 PUBLIC、就地 cmake、range-for 里改容器、c_str 长期保存。这五条每一条在前面的页里都有实测或报错原文。")
    return s


# ================================================================ 35 动手任务
def p35(prs):
    s = page(prs)
    y = page_head(s, "本讲收尾", "动手任务：把本讲装进自己的工程")
    tasks = [
        ("任务 1 · 激光扫描统计器（P1 热身）", [
            "按工程目录模板建 my_pkg：定义 LaserPoint，读 360 点激光存进 vector。",
            "先不 reserve 记录耗时，再加 reserve(360) 对比；求最近障碍距离并打印。",
            "验收：cmake -S . -B build && cmake --build build 能编过，输出最近距离与耗时对比。",
        ], "orange"),
        ("任务 2 · 把激光代码拆成库", [
            "拆成 laser.h / laser.cpp / main.cpp 三个文件。",
            "写 CMakeLists：add_library + target_link_libraries 把 app 连到 laser。",
            "故意把 PUBLIC 改成 PRIVATE 看报错；验收：能解释为什么找不到头文件。",
        ], "green"),
    ]
    yy = y + 0.10
    for title, lines, tone in tasks:
        rect(s, M, yy + 0.04, 0.06, 1.58, fill=P[tone])
        text(s, M + 0.28, yy, CW - 0.4, 0.34, title, size=20, color=P[tone], bold=True)
        ly = yy + 0.50
        for ln in lines:
            text(s, M + 0.28, ly, CW - 0.4, 0.30, "· " + ln, size=16,
                 color=P["ink"], line_spacing=1.25)
            ly += 0.42
        yy += 2.30
    quote(s, M, 6.16, CW, 0.56,
          "任务 1 就是 P1 实战的雏形——A05 之后会用完整的 P1《激光扫描统计器》收尾。",
          size=17)
    foot(s, prs, "本讲收尾 · 动手任务：建工程、拆库、改 PUBLIC/PRIVATE")
    add_note(s, "留两个动手任务：任务一把激光统计做成一个 CMake 工程，比较 reserve 和不 reserve 的耗时；任务二把代码拆成库，故意把 PUBLIC 改成 PRIVATE 看报错。这两个任务就是后面 P1 实战的雏形。")
    return s


# ================================================================ 36 小结
def p36(prs):
    s = page(prs)
    y = page_head(s, "本讲收尾", "本讲小结：A 模块收官")
    blocks = [
        ("容器", "固定长度用 std::array，变长用 std::vector，文本用 std::string；先想操作，再选容器。"),
        ("扩容", "size 与 capacity、倍增规律、reserve 提速、迭代器失效——都来自“搬家”。"),
        ("CMake", "三行骨架 + 四个命令；CMake 是 target 之间的关系，不是文件列表。"),
        ("工程模板", "include / src / app 分层，build/ 隔离，PUBLIC 传头文件——后面 18 讲照它摆。"),
    ]
    for i, (t, d) in enumerate(blocks):
        col = i % 2
        row = i // 2
        x = M + col * 6.10
        yy = y + 0.10 + row * 1.72
        text(s, x, yy, 0.55, 0.30, f"0{i + 1}", size=14, color=P["orange"], bold=True)
        text(s, x + 0.58, yy - 0.04, 5.20, 0.34, t, size=20, color=P["green"], bold=True)
        text(s, x + 0.58, yy + 0.40, 5.20, 0.86, d, size=16.5, color=P["ink"],
             line_spacing=1.28)
        hairline(s, yy + 1.32, x, 5.70, color=P["line2"])
    quote(s, M, 5.72, CW, 0.80,
          "一句话：A 模块到此收官——你会用容器装数据、用 CMake 建工程。下一讲进入 B 模块：类与对象，C++ 真正的门槛。",
          size=17)
    foot(s, prs, "本讲小结：容器 + 扩容 + CMake + 工程模板")
    add_note(s, "小结一下：容器三件套 array、string、vector，先想操作再选容器；扩容的核心是 size 与 capacity 以及搬家；CMake 记住 target 之间的关系和四命令；工程模板 include/src/app/build 分工。A 模块到这里收官。")
    return s


# ================================================================ 37 下一讲
def p37(prs):
    s = page(prs)
    y = page_head(s, "下一讲 · 模块 B 核心", "06 类与对象与运算符重载")
    nlist(s, M, y + 0.10, 7.6, [
        ("struct 与 class 的唯一区别", "构造函数与成员初始化列表"),
        ("对象模型", "成员变量与成员函数分开存放、空对象 1 字节、this 指针"),
        ("运算符重载", "+ << ++ = [] () 六种写法——Eigen 与 tf2 全靠它"),
    ], tsize=19, dsize=16, gap=0.26)
    # 关键词
    kws = ["class", "this", "运算符重载", "接口设计"]
    kx = M
    for k in kws:
        w = 0.35 + 0.16 * len(k)
        rect(s, kx, 5.45, w, 0.48, fill=None, line=P["green"], line_w=1.0)
        text(s, kx, 5.51, w, 0.36, k, size=14.5, color=P["green"], bold=True,
             align=PP_ALIGN.CENTER)
        kx += w + 0.22
    quote(s, M, 6.18, CW, 0.56,
          "模块 B 核心从这里开始：读懂 ROS2 源码里的类层次，先过“类与对象”这一关。",
          size=17)
    foot(s, prs, "下一讲预告 · 06 类与对象与运算符重载（模块 B 核心）")
    add_note(s, "下一讲进入模块 B：类与对象。会讲 struct 和 class 的唯一区别、构造和初始化列表、对象模型、this 指针，以及六种运算符重载。Eigen 和 tf2 的写法全靠这一讲。")
    return s


# ================================================================ 主流程
def main():
    prs = new_deck()
    for fn in (p01, p02, p03, p04, p05, p06, p07, p08, p09, p10, p11, p12,
               p13, p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24,
               p25, p26, p27, p28, p29, p30, p31, p32, p33, p34, p35, p36, p37):
        fn(prs)
    assert len(prs.slides) == TOTAL, len(prs.slides)
    prs.save(OUT)
    print("saved:", OUT, "slides:", len(prs.slides))


if __name__ == "__main__":
    main()