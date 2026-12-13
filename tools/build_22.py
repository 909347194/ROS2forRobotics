# -*- coding: utf-8 -*-
"""生成 22-Eigen与机器人数学.pptx（F22，28 页）。

主线：E18–E21 都是「把别人的东西接起来」；F22 开始「自己算」。
四段：内存里的顺序（存储/表达式/别名/Map）、旋转与位姿（表示/归一/复合/漂移/平均）、
最小二乘与协方差（正规方程/分解选型/传播）、本项目与性能（三处用法/预算/编译开关）。

数据：本讲全部数字来自 tools/f22_lab/ 的三份实测（Eigen 3.4.0 头文件 + g++ -O2，
2 核 Xeon 云主机）。凡折算而非实测的地方，页内都标了「折算」。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from decklib import _rgb

prs = new_deck()
TOTAL = 28
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "22-Eigen与机器人数学.pptx")
LEC = "MODULE F · 进阶 · 第 1 讲 / 共 2 讲 · F22"


def arrow(s, x, y, w=0.34, h=0.15, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or P["line"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 9.2, 1.0, "Eigen 与机器人数学", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 8.6, 0.68,
     "E18–E21 都在接别人的东西；这一讲开始，那些 4×4 要自己乘。",
     size=15.0, color=P["sub"])
items = [
    ("内存里有顺序", "列优先、表达式模板、别名 —— 5.8 倍差距就出在这里"),
    ("旋转有三种写法", "矩阵、四元数、轴角；谁该归一、谁不能平均"),
    ("病态题不能硬解", "正规方程把条件数平方，实测精度掉六个数量级"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 4.6, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.4, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.35
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("5.8×", "访存顺序", "同一次求和，只把内外循环换一下"),
        ("2.4×", "动态 vs 固定", "MatrixXd(4,4) 比定长 4×4 慢这么多"),
        ("6 个数量级", "精度", "正规方程 vs 列主元 QR，病态题上")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.9, 0.62,
         [(big, {"size": 30, "bold": True,
                 "color": P["orange"] if i in (0, 2) else P["green"]}),
          ("  " + unit, {"size": 11, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.60, 4.6, 0.60, lab, size=11.0, color=P["sub"])
text(s, kx + 0.45, 6.50, 5.0, 0.60,
     "本讲每个数字都能在本机复现（tools/f22_lab），口径见附录。",
     size=9.5, color=P["faint"])

# ------------------------------------------------------------------ 02 位置
s = page(prs)
y0 = title(s, "00 · 位置", "上一模块讲「怎么接起来」，这一模块讲「接上之后算什么」",
           "E21 结束时你能把节点装进别人的生态；F22 开始，生态里传的就是这些矩阵。")
for i, (tag, name, sub, state, hi) in enumerate([
        ("E18", "rclcpp 基础", "类 + create_xxx", "已完成", False),
        ("E19", "服务动作与生命周期", "长任务、可取消、四状态", "已完成", False),
        ("E20", "执行器与回调组", "多线程模型与实时性", "已完成", False),
        ("E21", "tf2 插件与集成", "坐标、插件、组件化", "已完成", False),
        ("F22", "Eigen 与机器人数学", "矩阵、旋转、最小二乘", "本讲", True),
        ("F23", "性能优化与部署", "预算、剖析、上线", "下一讲", False)]):
    x = M + i * 2.02
    if hi:
        rect(s, x - 0.10, y0 - 0.12, 1.99, 1.72, fill=P["wash"])
        rect(s, x - 0.10, y0 - 0.12, 0.035, 1.72, fill=P["orange"])
    text(s, x, y0 - 0.02, 1.85, 0.24, tag, size=10.0, color=P["faint"], bold=True)
    text(s, x, y0 + 0.24, 1.85, 0.50, name, size=12.0, color=P["ink"], bold=True)
    text(s, x, y0 + 0.78, 1.85, 0.44, sub, size=9.6, color=P["sub"])
    text(s, x, y0 + 1.24, 1.85, 0.24, state, size=9.6,
         color=P["orange"] if hi else P["teal"])

text(s, M, y0 + 1.86, 6.1, 0.24, "为什么这一讲在 ROS2 之后", size=11.5,
     color=P["orange"], bold=True)
body(s, M, y0 + 2.16, 6.0, [
    [("tf2 查询返回一个 4×4，代价地图是一张矩阵，Path 是一串位姿 —— "
      "E21 里你只是把它们传来传去，从没算过。", {})],
    [("**接下来的两讲，全部是算这些量**：这一讲算得对，下一讲算得够快。",
      {"color": P["orange"], "bold": True})],
], size=12.5, gap=10)

text(s, 7.0, y0 + 1.86, 5.35, 0.24, "这一讲结束时你应该能回答", size=11.5,
     color=P["green"], bold=True)
body(s, 7.0, y0 + 2.18, 5.35, [
    [("1. 我的循环为什么比别人的慢六倍？", {})],
    [("2. 四元数到底要不要每步归一化？", {})],
    [("3. 明明方程解出来了，为什么误差在 1e-3？", {})],
], size=12.0, gap=10)
closing(s, "先算对，再算快 —— 这一讲只管前半句。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 现场
s = page(prs)
y0 = title(s, "01 · 现场", "三个现象，都能被一个矩阵解释",
           "一个像 bug、一个像噪声、一个像性能问题 —— 其实都是同一类误差。")
cases = [("rviz 里机器人慢慢变大",
          "位移与朝向都对，可整段位姿被放大 —— 四元数 |q| = 1.01 也会被当成旋转。",
          "0.25%", P["orange"]),
         ("定位解出来差 1e-3，以为是噪声",
          "6×6 希尔伯特矩阵，真解 1..6，条件数 1.5e7；正规方程就是这个精度。",
          "误差 1.9e-3", P["blue"]),
         ("规划拍 20 ms 里有一半不在算法上",
          "每拍 1e5 次 4×4 复合，MatrixXd 每次都要堆分配，定长不用。",
          "4.8 ms", P["teal"])]
for i, (t, d, n, c) in enumerate(cases):
    x = M + i * 4.05
    rect(s, x, y0 + 0.12, 0.035, 1.62, fill=c)
    text(s, x + 0.18, y0 + 0.06, 3.55, 0.46, t, size=12.5, color=P["ink"], bold=True)
    text(s, x + 0.18, y0 + 0.60, 3.55, 0.86, d, size=10.2, color=P["sub"])
    text(s, x + 0.18, y0 + 1.34, 3.55, 0.30, n, size=15.0, color=c, bold=True)

quote(s, M, y0 + 2.02, CW, 0.62,
      [("共同点：**错都不在「算错了」，而在「表示没管好」** —— "
        "单位没归一、条件数没看、尺寸没定。", {})], size=12.2)

text(s, M, y0 + 2.92, CW, 0.24, "这一讲按这三件事的顺序展开", size=11.0,
     color=P["orange"], bold=True)
rows = [("01", "内存里的顺序", "列优先 / 表达式模板 / 别名 / Map —— 决定快慢与对错"),
        ("02", "旋转与位姿", "四种表示、归一化、复合顺序、正交性漂移、平均与插值"),
        ("03", "最小二乘与协方差", "正规方程为什么不能解病态题；不确定度怎么跟着传播")]
yy = y0 + 3.24
for a, b, c in rows:
    text(s, M, yy, 0.7, 0.24, a, size=10.0, color=P["faint"], bold=True)
    text(s, M + 0.62, yy, 3.4, 0.24, b, size=10.8, color=P["ink"], bold=True)
    text(s, M + 4.10, yy, 7.9, 0.24, c, size=10.2, color=P["sub"])
    yy += 0.38
closing(s, "三个现象，一套语言：表示、条件数、尺寸。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 分区一
s = section(prs, "01", "内存里的顺序：存储、表达式、别名、Map", [
    ("列优先", "MatrixXd 按列存；循环写反就是 5.8 倍"),
    ("表达式模板", "省掉中间矩阵，但 auto 会把它变成每次重算"),
    ("别名", "自赋值一半被拦、一半静默错，规则只有一条"),
], lecture="PART 01 · F22")
closing(s, "Eigen 快不快，一半由你的循环决定，一半由你给它的类型决定。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 存储
s = page(prs)
y0 = title(s, "02 · 存储", "Eigen 的矩阵默认按列存，你的循环大概率写反了",
           "MatrixXd = column-major：m(i, j) 的地址是 i + j * rows。")
text(s, M, y0 + 0.04, 6.3, 0.24, "内存里的排布：先一整列，再下一列", size=11.0,
     color=P["orange"], bold=True)
for j in range(4):
    x = M + j * 0.94
    rect(s, x, y0 + 0.36, 0.70, 0.42, fill=P["wash"], line=P["line2"])
    text(s, x + 0.04, y0 + 0.44, 0.62, 0.24, "列 %d" % j, size=9.6,
         color=P["ink"], bold=True, align=PP_ALIGN.CENTER)
    if j < 3:
        arrow(s, x + 0.72, y0 + 0.50, 0.18, 0.14, color=P["orange"])
text(s, M, y0 + 0.90, 6.3, 0.24,
     "所以内层循环走 i（行号）才是连续访存；走 j 则每次跳一整行。",
     size=10.5, color=P["sub"])
code(s, M, y0 + 1.24, 6.30, '''// 地址换算（一维下标）
addr(i, j) = i + j * rows;
// 行优先那张表想连续，就得把类型换掉
using RowGrid = Eigen::Matrix<double, Eigen::Dynamic,
                              Eigen::Dynamic, Eigen::RowMajor>;''',
     size=9.0, line_pt=12.0, highlight={2})

text(s, 7.10, y0 + 0.04, 5.25, 0.24, "实测：只换循环顺序", size=11.0,
     color=P["green"], bold=True)
table(s, 7.10, y0 + 0.36, 5.25, [2.45, 1.55, 1.25],
      [["遍历方式", "2000² 求和", "相对"],
       ["i 外 j 内（跳列）", "25.2 ms", "5.8×"],
       ["j 外 i 内（连续）", "4.37 ms", "1×"],
       ["RowMajor 按行", "4.36 ms", "1×"]],
      size=10.0, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
body(s, 7.10, y0 + 2.28, 5.25, [
    [("同一份数据、同一次加法，只把内外循环换一下 —— **5.8 倍**。", {"bold": True})],
    [("栅格地图、代价地图都是二维数组；索引一写反，性能就丢在这里，"
      "而且结果还是对的，所以永远查不出来。", {"color": P["faint"]})],
], size=10.2, gap=7)

body(s, M, y0 + 2.42, 6.30, [
    [("两种改法都行：**要么改循环顺序，要么改存储类型**；最怕两件事都不做，"
      "还去怪编译器。", {"bold": True})],
    [("移植提醒：别人给你的缓冲若是行优先（OpenCV、PCL 常见），"
      "要么用 Map 显式指定，要么一次转置后再算。", {"color": P["faint"]})],
], size=10.5, gap=8)

text(s, M, y0 + 3.62, CW, 0.24, "5.8 倍不是 Eigen 的问题，是缓存的问题", size=11.0,
     color=P["orange"], bold=True)
body(s, M, y0 + 3.94, CW, [
    [("一行 2000 个 double = 16 KB；跳列时每读 8 字节就要换一条 64 字节的 cache line，"
      "一条线上只用得上 1/8 —— 命中率掉到 12.5%，多出来的时间全在等内存。", {})],
], size=10.4, gap=6)
closing(s, "先问「它怎么存」，再问「我怎么遍历」；顺序对了再谈优化。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 表达式
s = page(prs)
y0 = title(s, "03 · 表达式", "表达式模板只省一次循环，auto 会让它一次也省不成",
           "A = B*C + D 不落中间矩阵；但 auto 接住的是「表达式」，不是「结果」。")
code(s, M, y0 + 0.10, 6.30, '''// 错：auto 接住的是表达式，不是结果
auto r = A * x - b;          // 此刻什么都没算
double n1 = r.norm();        // 算一遍 200x200
double n2 = r.norm();        // 又算一遍

// 对：要么显式物化，要么立即 eval
VectorXd r2 = A * x - b;     // 落内存，之后只读
auto r3 = (A * x - b).eval();''', size=9.0, line_pt=12.2, highlight={2, 9})

text(s, 7.10, y0 + 0.10, 5.25, 0.24, "实测：同一个 r，取 500 次范数", size=11.0,
     color=P["green"], bold=True)
table(s, 7.10, y0 + 0.42, 5.25, [2.30, 1.55, 1.40],
      [["写法", "500 次", "相对"],
       ["auto 表达式", "3.11 ms", "200×"],
       ["VectorXd 物化", "0.016 ms", "1×"]],
      size=10.0, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
body(s, 7.10, y0 + 1.66, 5.25, [
    [("**auto 只有两种合法用法**：接类型（auto& m = ...）与接 (expr).eval()。",
      {})],
    [("用 auto 接 A*B 的后果不是「慢一点」，是每次访问都重算一遍 —— 200 倍。",
      {"color": P["faint"]})],
], size=10.2, gap=8)

text(s, 7.10, y0 + 2.92, 5.25, 0.24, "三个必须让它落地的地方", size=10.5,
     color=P["orange"], bold=True)
for i, t in enumerate([
        "存进成员或容器：生命周期比表达式长，必须物化",
        "作为返回值：别写 auto 返回 A*B，调用方会踩同一个坑",
        "跨线程：表达式持有的是引用，别的线程改 A 就当场变数"]):
    text(s, 7.10, y0 + 3.22 + i * 0.32, 0.22, 0.24, "·", size=10.0, color=P["orange"])
    text(s, 7.36, y0 + 3.20 + i * 0.32, 4.95, 0.26, t, size=9.8, color=P["sub"])

text(s, M, y0 + 2.30, 6.30, 0.24, "表达式模板到底省了什么", size=11.0,
     color=P["orange"], bold=True)
body(s, M, y0 + 2.60, 6.30, [
    [("每个二元运算都会生成一个临时矩阵：C = A + B + D 朴素写法分配两次、多写两趟全矩阵。", {})],
    [("表达式模板把三层运算摊成一个循环，**中间结果留在寄存器里**，只写一次目标。", {})],
    [("代价是：表达式对象活下去，就得反复重算 —— 所以别让它活过一行。", {"color": P["faint"]})],
], size=10.4, gap=8)
closing(s, "表达式模板只对「一行内用完」的写法有价值；auto 会把它变成陷阱。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 别名
s = page(prs)
y0 = title(s, "04 · 别名", "同一个对象既当输入又当输出，Eigen 只兜住一半",
           "实测四种写法：两种被断言拦下、一种内部处理、一种静默算错。")
table(s, M, y0 + 0.10, 7.55, [3.30, 4.25],
      [["写法", "实测结果"],
       ["m = m.transpose()", "断言中止，提示用 transposeInPlace() 或 .eval()"],
       ["X = X.inverse()", "断言中止，提示 inverse().eval()"],
       ["A = A * A", "正确 —— 乘积内部先落临时（文档里唯一豁免）"],
       ["middleRows(1,2) = topRows(2)", "静默错，与参考差 2.6（量级 2e0）"]],
      size=9.8, row_h=0.52,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT], mono_cols=(0,))
text(s, M, y0 + 2.72, 7.55, 0.24,
     "断言原文（abort 前 stderr 的最后一行，节选）：", size=9.6, color=P["faint"])
quote(s, M, y0 + 2.96, 7.55, 0.62,
      [("aliasing detected during transposition, use transposeInPlace() "
        "or evaluate the rhs into a temporary using .eval()", {"size": 10.0})],
      size=10.0)

text(s, M, y0 + 3.76, 7.55, 0.24, "为什么乘积能豁免，转置和求逆不能", size=10.5,
     color=P["orange"], bold=True)
body(s, M, y0 + 4.04, 7.55, [
    [("乘积表达式带「先求值再赋值」的标记，Eigen 看到它就先算到临时；"
      "转置与求逆是「就地可写」的谓词，只能靠运行期断言兜住。", {})],
    [("块赋值两头都不沾 —— 既没有标记，也不触发断言，所以只能自己 eval。", {"color": P["faint"]})],
], size=9.8, gap=6)

text(s, 8.55, y0 + 0.10, 3.85, 0.24, "一条规则就够了", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.55, y0 + 0.42, 3.85, [
    [("**只要左右两边可能是同一块内存，右边先 .eval()**。", {"bold": True})],
    [("代价是一次临时分配；收益是把「错得无声」换成「慢一点但正确」。", {})],
    [("块重叠最危险：不 abort、不报警，数字直接错。", {"color": P["orange"]})],
], size=10.2, gap=8)

text(s, 8.55, y0 + 1.92, 3.85, 0.24, "查代码时搜这三处", size=10.5,
     color=P["orange"], bold=True)
for i, t in enumerate(["= m.transpose()：等号两边同名",
                       ".inverse() 前面是同一个变量",
                       "两个 topRows / middleRows 的行区间有交集"]):
    text(s, 8.55, y0 + 2.22 + i * 0.34, 0.20, 0.24, "·", size=9.6, color=P["orange"])
    text(s, 8.78, y0 + 2.20 + i * 0.34, 3.55, 0.30, t, size=9.6, color=P["sub"])
closing(s, "转置和求逆会拦住你，乘积会帮你；块重叠不会提醒你 —— 所以自己 eval。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 Map
s = page(prs)
y0 = title(s, "05 · Map", "别人的内存不用拷，直接当矩阵算",
           "Map 只记指针、尺寸与步长；构造耗时实测为 0，拷贝 8 MB 要 0.58 ms。")
code(s, M, y0 + 0.10, 6.30, '''// 把外面的缓冲当作矩阵
std::vector<double> buf(rows * cols);
Eigen::Map<Eigen::MatrixXd> view(
    buf.data(), rows, cols);   // 列优先，与 MatrixXd 一致

view(2, 1) = 1.0;              // 改的就是 buf，没有拷贝
// 只读：Map<const MatrixXd>
// 行优先：再加 RowMajor 模板参数''',
     size=9.0, line_pt=12.0, highlight={4})

text(s, 7.10, y0 + 0.10, 5.25, 0.24, "实测 1000×1000（8 MB）", size=11.0,
     color=P["green"], bold=True)
table(s, 7.10, y0 + 0.42, 5.25, [2.55, 1.45, 1.25],
      [["动作", "耗时", "备注"],
       ["构造 Map", "0.0000 ms", "只记元数据"],
       ["MatrixXd copy", "0.583 ms", "真搬 8 MB"]],
      size=10.0, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
body(s, 7.10, y0 + 1.62, 5.25, [
    [("view.data() == buf 为 true —— 零拷贝是真的。", {"color": P["faint"]})],
], size=10.0, gap=6)

text(s, M, y0 + 2.10, 6.30, 0.24, "零拷贝换来的三件事，得自己负责", size=11.0,
     color=P["orange"], bold=True)
risks = [("生命周期", "buf 先于 Map 失效 → 悬空指针，报错在很远的地方"),
         ("尺寸与步长", "写错不越界检查，算出垃圾也不报错"),
         ("对齐", "Eigen 默认按 8 字节对齐；要 SSE 16 字节对齐得自己保证")]
yy = y0 + 2.42
for a, b in risks:
    rect(s, M, yy + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, yy - 0.03, 1.45, 0.26, a, size=10.8, color=P["ink"], bold=True)
    text(s, M + 1.70, yy - 0.02, 4.60, 0.26, b, size=10.4, color=P["sub"])
    yy += 0.38
body(s, 7.10, y0 + 2.05, 5.25, [
    [("本项目最典型的一处：TF 查出来的 4×4 就在消息里，**用 Map 读，别 copy**；"
      "但只能当拍用完，不能存下来。", {"bold": True})],
], size=10.2, gap=6)
closing(s, "Map 把「拷贝」换成「借用」；借来的东西别留着过夜。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 分区二
s = section(prs, "02", "旋转与位姿：四种表示、一条复合链", [
    ("四种表示", "矩阵 / 四元数 / 轴角 / 欧拉 —— 各有各的失效方式"),
    ("归一化", "不是防角度错，是防整段位姿被等比例放大"),
    ("漂移与平均", "double 十万次才 1e-12；但分量平均会错到反方向"),
], lecture="PART 02 · F22")
closing(s, "旋转的坑不在公式，在「你用的是哪一种表示」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 表示
s = page(prs)
y0 = title(s, "06 · 表示", "四种写法，存储差 5 倍，失效方式各不相同",
           "记住每个的「什么时候用」与「怎么坏」，比记住公式有用。")
table(s, M, y0 + 0.10, CW, [2.55, 2.05, 2.35, 2.60, 2.53],
      [["表示", "存多少", "复合一次", "该用在哪", "怎么坏"],
       ["旋转矩阵 Matrix3d", "9 double = 72 B", "27 次乘加", "批量点变换、SLAM 后端",
        "复合久了不正交，要重正交化"],
       ["四元数 Quaterniond", "4 double = 32 B", "16 次乘加", "姿态积分、插值、消息传输",
        "不归一 → 位姿被缩放（0.25%/1%）"],
       ["轴角 AngleAxisd", "4 double = 32 B", "先转矩阵再乘", "参数化、增量旋转、yaml 配置",
        "角接近 0 或 π 时轴退化"],
       ["欧拉角（yaw/pitch/roll）", "3 double = 24 B", "不能直接复合", "人机界面、配置文件",
        "万向锁；顺序不同结果不同"]],
      size=9.8, row_h=0.62,
      aligns=[PP_ALIGN.LEFT] * 5)
body(s, M, y0 + 3.55, CW, [
    [("位姿另算：Isometry3d 存 3×3 + t（96 B），Matrix4d 存 16 double（128 B）。"
      "**存得少不等于算得快** —— 第 08 页有实测。", {"bold": True})],
], size=10.4, gap=6)
closing(s, "姿态用四元数存、用矩阵算、用轴角度人 —— 三种角色，别混。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 归一化
s = page(prs)
y0 = title(s, "07 · 归一化", "四元数不归一，错的不是角度，是尺度",
           "10 万次复合后 double 漂 2.8e-13、float 漂 1.7e-3；|q|=1.01 会把位姿放大。")
table(s, M, y0 + 0.10, 7.55, [3.60, 1.75, 2.20],
      [["条件（10 万次 × 0.01 rad）", "|q| - 1", "结论"],
       ["double，不归一", "-2.8e-13", "自己几乎不漂"],
       ["double，每 1000 步归一", "0", "保险，成本可忽略"],
       ["float，不归一", "-1.7e-3", "真的会漂"]],
      size=9.8, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
text(s, 8.55, y0 + 0.10, 3.85, 0.24, "|q| = 1.01 的后果", size=11.0,
     color=P["orange"], bold=True)
table(s, 8.55, y0 + 0.42, 3.85, [2.30, 1.55],
      [["量", "实测"],
       ["1 m 的点变成", "1.0025 m"],
       ["放大", "0.25%"],
       ["det(R)", "1.0050"]],
      size=9.8, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT])

code(s, M, y0 + 2.15, 7.55, '''// 三种来源必须归一：消息、文件、自己算的平均
Eigen::Quaterniond q_in(raw_w, raw_x, raw_y, raw_z);
q_in.normalize();                      // 4 次乘 + 1 次开方

// 长期积分：每 N 步归一一次（N 取 1e3 足够）
if (++n % 1000 == 0) q.normalize();''', size=9.0, line_pt=12.0, highlight={3, 7})

body(s, 8.55, y0 + 2.15, 3.85, [
    [("结论要修正：**双精度下「会漂」是传说**，别为它写复杂的重正交化。", {"bold": True})],
    [("真正需要归一的是：消息里来的 q、float 积分、以及任何「平均」出来的 q。",
      {"color": P["faint"]})],
], size=10.0, gap=6)
body(s, M, y0 + 3.30, 7.55, [
    [("为什么「缩放」比「转错」更隐蔽：位姿看着一直是对的，只是机器人整体变大 —— "
      "rviz 里几乎看不出来，点云匹配时却处处偏 1%。", {})],
], size=10.2, gap=6)
closing(s, "归一化防的是尺度，不是角度；该防的是输入不干净。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 复合
s = page(prs)
y0 = title(s, "08 · 复合", "复合顺序错一次，整条链都反了",
           "左乘换父坐标系、右乘换子坐标系；两种 4×4 的耗时实测差 2.2 倍。")
code(s, M, y0 + 0.10, 6.30, '''// 位姿链：map <- odom <- base
Isometry3d T_map_base =
    T_map_odom * T_odom_base;        // 左乘 = 沿链往上

// 点变换只能右乘
Vector3d p_map = T_map_base * p_base;

// tf2 的 Transform 不是 Isometry3d：
// 内部是 Matrix3x3 + Vector3，没有「正交」保证
Isometry3d T = toIsometry(msg.transform);   // 转换时检查 det''',
     size=8.8, line_pt=11.6, highlight={3, 6})

text(s, 7.10, y0 + 0.10, 5.25, 0.24, "实测：复合 100 万次 4×4", size=11.0,
     color=P["green"], bold=True)
table(s, 7.10, y0 + 0.42, 5.25, [2.35, 1.50, 1.40],
      [["类型", "耗时", "备注"],
       ["Isometry3d", "19.9 ms", "3×3 + t"],
       ["Matrix4d", "8.9 ms", "更快的那个"],
       ["MatrixXd(4,4)", "48.1 ms", "每次堆分配"]],
      size=10.0, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
body(s, 7.10, y0 + 2.36, 5.25, [
    [("**别以为 Isometry 一定更快**：4×4 乘法先向量化，Isometry3d 的 operator* 还要处理"
      "别名与 3×3+平移两条路径。", {"bold": True})],
    [("动态尺寸是固定的 2.4 倍 —— 「方便」的代价在这里。", {"color": P["faint"]})],
], size=10.0, gap=7)

body(s, M, y0 + 2.60, 6.30, [
    [("顺序检查法：把单位矩阵代进去，看结果是不是「原点落在预期位置」。"
      "左乘右乘写错不会报错，只会让机器人往错的方向走。", {})],
    [("tf2 里 lookupTransform(target, source) 返回的是 **target <- source** 的变换，"
      "和 Eigen 的 T_target_source 同向 —— 这一点搞反的人最多。", {"color": P["faint"]})],
], size=10.2, gap=8)
closing(s, "复合是一条链，左乘往上游走；点变换永远往右乘。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 正交性
s = page(prs)
y0 = title(s, "09 · 漂移", "正交性会慢慢丢，double 丢得慢到可以不管",
           "10 万次矩阵复合：double 掉 1e-12，float 掉 1e-3。")
table(s, M, y0 + 0.10, CW, [3.20, 3.10, 3.10, 2.68],
      [["量（10 万次复合）", "double", "float", "怎么看"],
       ["det(R) - 1", "-2.9e-12", "-1.8e-3", "尺度是否还在 1"],
       ["|RᵀR - I|", "7.1e-12", "2.2e-3", "角度是否还正交"],
       ["q → R → q 往返", "0", "—", "双精度足够，不用特判"],
       ["结论", "可以不管", "要定期归一/重正交", "按数据类型决定策略"]],
      size=10.0, row_h=0.56,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
body(s, M, y0 + 2.98, 7.55, [
    [("float 的 1.8e-3 落在位姿里，就是千分之几的缩放；一个 1 m 的机身会「长」2 mm。"
      "单次无所谓，累到建图后端就是系统性偏差。", {})],
], size=10.4, gap=6)
text(s, 8.55, y0 + 2.98, 3.85, 0.24, "所以策略是", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.55, y0 + 3.26, 3.85, [
    [("double 链路：不用管。", {})],
    [("float 链路（相机、IMU、嵌入式）：每千步归一，或每帧从四元数重建矩阵。", {})],
], size=10.0, gap=7)
closing(s, "漂移是数据类型的问题，不是公式的问题。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 平均
s = page(prs)
y0 = title(s, "10 · 平均与插值", "四元数不能分量平均，除非你先对齐半球",
           "差 3.2 rad 的两个姿态，直接平均错到 2.000 rad；对齐后是短路径 1.142。")
table(s, M, y0 + 0.10, 7.55, [3.40, 1.90, 2.25],
      [["做法", "结果", "对不对"],
       ["+0.4 与 -0.4 分量相加", "|q| = 1.960", "角度对、尺度错"],
       ["0.4 与 3.6 直接平均", "2.000 rad", "错"],
       ["先 dot<0 翻转再平均", "1.142 rad", "对（等价 -1.142）"]],
      size=9.8, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
code(s, M, y0 + 2.05, 7.55, '''// 插值：走大圆，不是走直线
Quaterniond q = q0.slerp(t, q1);

// 平均：先对齐半球，再相加，最后归一
Quaterniond q1c = q1;
if (q0.dot(q1c) < 0) q1c.coeffs() *= -1;
Quaterniond mean(q0.coeffs() + q1c.coeffs());
mean.normalize();''', size=9.0, line_pt=12.0, highlight={2, 7})
text(s, 8.55, y0 + 0.10, 3.85, 0.24, "为什么分量平均会错", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.55, y0 + 0.42, 3.85, [
    [("q 与 -q 是同一个旋转。**没对齐时，两个「相同」的姿态会被算成相差 2π**。",
      {"bold": True})],
    [("差角超过 π 时，线性平均走的是长路径 —— 结果落在反方向中线附近。", {})],
], size=10.2, gap=8)
closing(s, "四元数平均只有两步：对齐半球、归一化；跳过任何一步都会错。", prs, total=TOTAL)

# ------------------------------------------------------------------ 15 分区三
s = section(prs, "03", "最小二乘与协方差：解得出 ≠ 解得对", [
    ("正规方程", "把条件数平方，病态题上精度掉六个数量级"),
    ("分解选型", "4×4 求逆 26 ns，LU 求解 103 ns —— 小尺寸反着来"),
    ("协方差传播", "J Σ Jᵀ 一路传到 rviz 的椭圆里"),
], lecture="PART 03 · F22")
closing(s, "「解出来了」不是验收标准，「误差多大」才是。", prs, total=TOTAL)

# ------------------------------------------------------------------ 16 正规方程
s = page(prs)
y0 = title(s, "11 · 最小二乘", "正规方程把条件数平方，病态题上直接崩",
           "Hilbert 6×6，条件数 1.5e7：正规方程 1.9e-3，列主元 QR 5.7e-10。")
table(s, M, y0 + 0.10, 7.55, [3.30, 2.10, 2.15],
      [["解法", "误差", "评价"],
       ["(HᵀH) / Hᵀy，LDLT", "1.9e-3", "最常用、最不该用"],
       ["colPivHouseholderQr", "5.7e-10", "通用最小二乘首选"],
       ["H.inverse() * y", "4.3e-9", "比 QR 还差一档"]],
      size=9.8, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])
text(s, 8.55, y0 + 0.10, 3.85, 0.24, "为什么", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.55, y0 + 0.42, 3.85, [
    [("A 的条件数是 κ，则 **AᵀA 的条件数是 κ²**。", {"bold": True})],
    [("κ = 1.5e7 → κ² = 2.3e14，而 double 只有 1e-16 的底 —— 误差量级被这组数直接决定。", {})],
], size=10.2, gap=7)

code(s, M, y0 + 2.10, 7.55, '''// 病态最小二乘的正确做法
VectorXd x = A.colPivHouseholderQr().solve(b);   // 首选
// 真要秩亏/接近秩亏：SVD（慢，但能给出最小范数解）
VectorXd x2 = A.jacobiSvd(ComputeThinU | ComputeThinV).solve(b);

// 正规方程只适合「κ 小且已知」的场景（如加权的 2D 直线拟合）
VectorXd x3 = (A.transpose() * A).ldlt()
                  .solve(A.transpose() * b);''', size=8.8, line_pt=11.6, highlight={2, 4})
closing(s, "条件数一过 1e6，就别用正规方程；这一步决定误差的量级。", prs, total=TOTAL)

# ------------------------------------------------------------------ 17 分解选型
s = page(prs)
y0 = title(s, "12 · 分解选型", "按尺寸和条件数选，不按教科书顺序选",
           "小尺寸：闭式求逆反而快；大尺寸：一律走分解，别求逆。")
table(s, M, y0 + 0.10, CW, [2.35, 2.35, 3.00, 2.20, 2.18],
      [["分解", "前提", "什么时候用", "复杂度", "坑"],
       ["LLT", "对称正定", "协方差矩阵、信息矩阵", "n³/3", "非正定直接返回失败"],
       ["LDLT", "对称（半正定也行）", "协方差、加权正规方程", "n³/3", "不做主元，数值略脆"],
       ["HouseholderQR", "任意", "一般最小二乘（κ 小）", "2n³/3", "秩亏时不报错"],
       ["colPivHouseholderQr", "任意", "默认选它", "2n³/3", "慢一点，稳得多"],
       ["JacobiSVD", "任意", "秩判断、最小范数解", "~10n³", "最慢，别进控制回路"],
       ["partialPivLu / inverse", "方阵且 κ 小", "4×4、6×6 的定长小矩阵", "n³/3", "inverse 精度差一档"]],
      size=9.6, row_h=0.50,
      aligns=[PP_ALIGN.LEFT] * 5)
body(s, M, y0 + 3.76, CW, [
    [("实测：4×4 求逆 **26 ns**，partialPivLu().solve **103 ns** —— "
      "小矩阵上「求逆再乘」省的是分解开销，代价是精度（表中 4.3e-9 vs 5.7e-10）。",
      {"bold": True})],
], size=10.2, gap=6)
closing(s, "选型两条线：尺寸决定要不要分解，条件数决定用哪一种。", prs, total=TOTAL)

# ------------------------------------------------------------------ 18 协方差
s = page(prs)
y0 = title(s, "13 · 协方差传播", "不确定度也会跟着矩阵走",
           "Σ_y = J Σ_x Jᵀ：一个 6×6 从里程计一路传到 rviz 的椭圆里。")
code(s, M, y0 + 0.10, 6.30, '''// 里程计给的是 6x6 协方差（x y z roll pitch yaw）
Matrix6d S_in = odom_cov;             // 来自 nav_msgs/Odometry

// SE(3) 的 6x6 伴随：Eigen 没有现成函数，自己拼
Matrix6d J = se3_adjoint(T_delta);    // [[R, 0],[ [t]x R, R ]]

Matrix6d S_out = J * S_in * J.transpose();
S_out = (S_out + S_out.transpose()) * 0.5;   // 对称化''',
     size=8.8, line_pt=11.8, highlight={4, 7})

text(s, M, y0 + 2.06, 6.30, 0.24,
     "命名坑：Eigen 的 .adjoint() 是 adjugate（伴随矩阵），不是李群的伴随，别拿它顶替。",
     size=9.6, color=P["orange"])

text(s, 7.10, y0 + 0.10, 5.25, 0.24, "传错的三个典型症状", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.10, y0 + 0.42, 5.25, [
    [("rviz 的协方差椭圆巨大或细成一条线 → 填了位置方差、没填角度方差。", {})],
    [("椭圆跟着机器人一起转 → 忘了乘 J，直接把输入协方差抄了进去。", {})],
    [("矩阵不对称、对角为负 → 数值上没做对称化，后面 LLT 会失败。", {})],
], size=10.0, gap=7)

body(s, M, y0 + 2.55, 6.30, [
    [("**这一步比看起来重要**：E21 里 Nav2 的代价地图、定位模块都靠这个 6×6 "
      "决定「信多少」。填错它，规划器会绕开一片本来能走的地方。", {"bold": True})],
], size=10.4, gap=6)
closing(s, "协方差不是装饰：它决定别人信你多少，以及敢不敢往那儿走。", prs, total=TOTAL)

# ------------------------------------------------------------------ 19 分区四
s = section(prs, "04", "落到本项目：三处用法、一笔预算", [
    ("三处", "栅格索引、位姿序列、TF 的 4×4 —— 各有一个正确类型"),
    ("预算", "规划拍 19–20 ms 里，Eigen 能占多少（按实测折算）"),
    ("编译", "O0 与 O2 之间是两个数量级"),
], lecture="PART 04 · F22")
closing(s, "知识要落到「这一版代码该改哪一行」才算学完。", prs, total=TOTAL)

# ------------------------------------------------------------------ 20 三处用法
s = page(prs)
y0 = title(s, "14 · 三处", "本项目里 Eigen 只用三个地方，每处都有一个正确类型",
           "别按「哪个好用」选，按「数据多长、活多久、谁给的」选。")
table(s, M, y0 + 0.10, CW, [2.50, 3.45, 3.00, 3.13],
      [["场景", "该用什么", "为什么", "实测依据"],
       ["代价地图 / 栅格索引", "RowMajor 栅格 + 指针行遍历", "5.8 倍就差在遍历顺序",
        "[A] 25.2 vs 4.37 ms"],
       ["规划出的 190 m 位姿序列", "定长 Matrix4d 或 Isometry3d 数组", "1e4~1e5 次复合是热点",
        "[G] 48.1 vs 19.9 vs 8.9 ms"],
       ["TF 查询来的 4×4 与点云", "Map 直接读消息缓冲，当拍用完", "8 MB 一次拷贝 0.58 ms",
        "[H] 0.0000 vs 0.583 ms"]],
      size=9.8, row_h=0.66,
      aligns=[PP_ALIGN.LEFT] * 4)
text(s, M, y0 + 3.12, CW, 0.24, "反过来，这三处不该做的选择", size=11.0,
     color=P["orange"], bold=True)
bad = [("用 MatrixXd 存每拍的位姿", "每次复合都堆分配，2.4 倍"),
       ("把点云拷进临时 MatrixXd 再算", "8 MB 白搬一遍，占 0.58 ms"),
       ("自己写一个「行列都连续」的嵌套循环", "必有一半是跳着走的，5.8 倍")]
yy = y0 + 3.44
for a, b in bad:
    rect(s, M, yy + 0.03, 0.035, 0.20, fill=P["blue"])
    text(s, M + 0.18, yy - 0.03, 4.60, 0.26, a, size=10.4, color=P["ink"], bold=True)
    text(s, M + 4.90, yy - 0.02, 7.15, 0.26, b, size=10.2, color=P["sub"])
    yy += 0.38
closing(s, "三处三型：栅格用行优先，位姿用定长，点云用 Map。", prs, total=TOTAL)

# ------------------------------------------------------------------ 21 预算
s = page(prs)
y0 = title(s, "15 · 预算", "规划拍 19–20 ms，Eigen 最多吃掉其中的 25%",
           "E20 实测每拍 19.1–19.6 ms；这里按第 08 页的复合耗时线性折算。")
table(s, M, y0 + 0.10, CW, [3.05, 2.45, 2.20, 2.20, 2.18],
      [["每拍做的事", "次数", "MatrixXd", "Matrix4d", "Isometry3d"],
       ["4×4 复合", "1e4", "0.48 ms", "0.089 ms", "0.199 ms"],
       ["4×4 复合", "1e5", "4.81 ms", "0.89 ms", "1.99 ms"],
       ["占 19.5 ms 的比例", "1e5", "25%", "4.6%", "10%"]],
      size=10.0, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT])
body(s, M, y0 + 2.10, CW, [
    [("**这张表是折算，不是本项目真跑的分账**：把第 08 页「1e6 次 = 48.1 / 8.9 / 19.9 ms」"
      "按次数线性缩下来，前提是复合之间没有依赖链、没有缓存失效。", {"color": P["faint"]})],
    [("真正做这件事的方法：在你自己的规划函数里打两对时间戳，一对包住「全部 Eigen 调用」，"
      "一对包住「全部位姿复合」，跑 100 拍取中位 —— 这是第 16 讲的老办法，这里只是换了个对象。",
      {"bold": True})],
], size=10.4, gap=8)
closing(s, "预算不是猜出来的，是把「每拍多少次什么运算」数出来算的。", prs, total=TOTAL)

# ------------------------------------------------------------------ 22 编译
s = page(prs)
y0 = title(s, "16 · 编译", "同一份 Eigen 代码，O0 与 O2 差两个数量级",
           "Eigen 靠内联把表达式摊平；关掉优化 = 退化成逐元素函数调用。")
table(s, M, y0 + 0.10, 7.58, [2.18, 2.70, 2.70],
      [["编译选项", "列序遍历 2000²", "Isometry3d 复合 1e6"],
       ["-O0", "175 ms", "4926 ms"],
       ["-O2", "3.8 ms", "20.2 ms"],
       ["-O3", "4.2 ms", "3.8 ms"]],
      size=9.6, row_h=0.48,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])
text(s, 8.42, y0 + 0.10, 4.28, 0.24, "怎么读这张表", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.42, y0 + 0.42, 4.28, [
    [("**-O0 → -O2 是决定性的一步**：两个数量级。调试构建测性能等于没测。", {"bold": True})],
    [("-O3 那列只跑了一轮，云主机频率浮动，3.8 vs 20.2 不可当真 —— 量级可信、小数不可信。",
      {"color": P["faint"]})],
], size=9.8, gap=7)

body(s, M, y0 + 2.05, 7.58, [
    [("落到本项目的规矩：**性能数字只许在 Release 构建里取**；"
      "CMake 里 CMAKE_BUILD_TYPE=Release 与 -O2 必须显式写死，别靠默认。", {"bold": True})],
    [("调试期要断点就单独开一个 build-debug 目录，两个目录别混着量。", {"color": P["faint"]})],
], size=10.4, gap=8)
closing(s, "先确认优化开着，再谈「Eigen 慢」；不然你测的是自己没编译对。", prs, total=TOTAL)

# ------------------------------------------------------------------ 23 坑
s = page(prs)
y0 = title(s, "17 · 坑", "五个坑，四个是「类型或顺序」选错",
           "全部能编译、能跑、结果看着合理 —— 只在验收时出事。")
pits = [("01", "auto 接住矩阵表达式", "每次都重算；本讲实测 200 倍", "改成显式类型或 .eval()"),
        ("02", "循环顺序与存储不匹配", "数据对、时间错；栅格上丢 5.8 倍", "改循环，或换 RowMajor"),
        ("03", "自赋值不 eval", "转置/求逆直接 abort；块重叠静默错", "右边一律 .eval()"),
        ("04", "float 四元数长期积分不归一", "位姿被等比放大，1 m 变 1.0025 m", "每千步归一"),
        ("05", "病态最小二乘用正规方程", "条件数平方，误差 1.9e-3 而非 5.7e-10", "换 colPivHouseholderQr")]
yy = y0 + 0.10
for a, b, c, d in pits:
    text(s, M, yy, 0.6, 0.24, a, size=10.0, color=P["faint"], bold=True)
    text(s, M + 0.62, yy - 0.02, 4.50, 0.26, b, size=11.0, color=P["ink"], bold=True)
    text(s, M + 5.10, yy - 0.02, 3.60, 0.44, c, size=10.0, color=P["sub"])
    text(s, M + 8.85, yy - 0.02, 3.20, 0.44, d, size=10.0, color=P["teal"])
    yy += 0.74
    if a != "05":
        hairline(s, yy - 0.18, M, CW, color=P["line2"])
text(s, M, yy + 0.10, CW, 0.24,
     "五个里四个的共同点：错在「选了什么类型」，不在「公式写了什么」。",
     size=10.6, color=P["orange"], bold=True)
closing(s, "公式几乎不会写错；类型和顺序几乎一定会选错。", prs, total=TOTAL)

# ------------------------------------------------------------------ 24 练习
s = page(prs)
y0 = title(s, "18 · 练习", "三个任务，每个都能自己验对错",
           "只用 Eigen 与标准库，不需要 ROS2。")
tasks = [("1", "把 E20 的规划拍拆出 Eigen 分账",
          "在规划函数里打两对时间戳（全部 Eigen / 只有位姿复合），跑 100 拍取中位，"
          "再按本讲第 08 页把「1e5 次 4×4 复合」的实测值贴上去，看两者差多少。",
          "验收：能说出「折算值高估还是低估」，并解释为什么（依赖链 / 缓存）"),
         ("2", "重放三个别名现场",
          "写三行：自转置、自求逆、块重叠复制。先用不带 .eval() 的版本跑一遍，"
          "记录哪两个 abort、哪一个静默错；再逐个修好。",
          "验收：能背出「乘积安全、转置与求逆 abort、块重叠静默错」这条边界"),
         ("3", "用 Hilbert 6 把三种解法排个序",
          "用 colPivHouseholderQr、inverse、正规方程各解一次，量误差；再把阶数提到 8 看谁先崩。",
          "验收：误差随 κ² 增长的曲线能被你自己复现出来")]
yy = y0 + 0.10
for a, b, c, d in tasks:
    rect(s, M, yy + 0.02, 0.035, 1.24, fill=[P["orange"], P["blue"], P["teal"]][int(a) - 1])
    text(s, M + 0.18, yy - 0.04, 0.42, 0.28, a, size=12.0, color=P["faint"], bold=True)
    text(s, M + 0.62, yy - 0.04, 8.4, 0.28, b, size=12.0, color=P["ink"], bold=True)
    text(s, M + 0.62, yy + 0.30, 11.2, 0.52, c, size=10.0, color=P["sub"])
    text(s, M + 0.62, yy + 0.90, 11.2, 0.26, d, size=9.6, color=P["teal"])
    yy += 1.44
closing(s, "三个练习都只要一台电脑，不许「大概对」—— 每个都有可比的数字。", prs, total=TOTAL)

# ------------------------------------------------------------------ 25 清单
s = page(prs)
y0 = title(s, "19 · 清单", "上机前照着勾一遍，十条里有七条能靠读代码回答",
           "剩下三条必须跑一次，因为它们只在运行期成立。")
checks = [("我的内层循环走的是不是连续下标？", "列优先就走 i，行优先就走 j"),
          ("栅格用了 RowMajor 还是默认列优先？", "两者只选一个，写进类型别名"),
          ("有没有 auto 接住矩阵表达式？", "搜 auto 后面跟运算符号的地方"),
          ("自赋值处都 eval 了吗？", "搜 = 号两边同名变量的地方"),
          ("位姿是定长类型还是 MatrixXd？", "热点循环里不该出现 MatrixXd"),
          ("四元数来源归一化了吗？", "消息、文件、平均三种来源都要归一"),
          ("最小二乘用的是哪种分解？", "条件数大于 1e6 就换 QR/SVD"),
          ("协方差做了对称化吗？", "(S + Sᵀ)/2，否则 LLT 可能失败"),
          ("Map 的生命周期管住了吗？", "缓冲比 Map 活得久"),
          ("性能数字是在 Release 下取的吗？", "-O0 下量出来的数没有意义")]
for i, (a, b) in enumerate(checks):
    col = 0 if i < 5 else 1
    x = M + col * 6.10
    y = y0 + 0.10 + (i % 5) * 0.94
    rect(s, x, y + 0.04, 0.16, 0.16, fill=P["bg"], line=P["line"])
    text(s, x + 0.28, y - 0.02, 5.40, 0.26, a, size=10.6, color=P["ink"])
    text(s, x + 0.28, y + 0.26, 5.40, 0.24, b, size=9.6, color=P["faint"])
closing(s, "这张清单不是检查表，是上机前五分钟的排雷。", prs, total=TOTAL)

# ------------------------------------------------------------------ 26 小结
s = page(prs)
y0 = title(s, "20 · 小结", "三句话，把这一讲收成可用的判断",
           "存储、表示、条件数 —— 三件事，三条规矩。")
sums = [("先问它怎么存，再问怎么算",
         "列优先 / 行优先决定访存；auto 接表达式会让它每次重算。两条加起来就是 5.8 倍与 200 倍。"),
        ("同一个对象既读又写，就 eval",
         "转置与求逆会被断言拦下，乘积被内部豁免，块重叠静默错 —— 只有一条通用解：先落临时。"),
        ("病态题看条件数，不看解法名",
         "正规方程把 κ 平方；1.5e7 的题上差六个数量级。选分解，不选「听说很好」的那个。")]
yy = y0 + 0.30
for i, (h, d) in enumerate(sums):
    text(s, M, yy, 0.8, 0.34, "%02d" % (i + 1), size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.80, yy - 0.04, 8.0, 0.34, h, size=15.0, color=P["green"], bold=True)
    text(s, M + 0.80, yy + 0.36, 10.6, 0.60, d, size=10.6, color=P["sub"])
    yy += 1.14
    if i < 2:
        hairline(s, yy - 0.22, M, CW, color=P["line2"])
text(s, M, y0 + 3.62, CW, 0.50,
     "模块 F 还剩一讲：把这些算得够快。F23 讲预算、剖析与上线。",
     size=11.0, color=P["faint"])
closing(s, "这一讲只管算对；下一讲管算快。", prs, total=TOTAL)

# ------------------------------------------------------------------ 27 下一讲
s = page(prs)
y0 = title(s, "21 · 下一讲", "F23：性能优化与部署",
           "同一套代码，从「算对」到「每一拍都算得完」。")
blocks = [("预算从哪来", "把 19–20 ms 拆成算法、内存、通信三段，先找最大那块"),
          ("剖析工具", "perf / 时间戳 / 计数三条路，各能回答什么问题"),
          ("上线三条线", "线程模型、编译开关、降频与丢帧 —— 什么时候允许降级")]
yy = y0 + 0.16
for i, (h, d) in enumerate(blocks):
    rect(s, M, yy + 0.04, 0.035, 0.72, fill=P["teal"])
    text(s, M + 0.18, yy - 0.04, 4.4, 0.30, h, size=12.5, color=P["ink"], bold=True)
    text(s, M + 0.18, yy + 0.30, 5.4, 0.34, d, size=10.2, color=P["sub"])
    yy += 0.90

text(s, 6.60, y0 + 0.16, 5.80, 0.24, "本讲代码的去处", size=11.0,
     color=P["orange"], bold=True)
code(s, 6.60, y0 + 0.48, 5.80, '''tools/f22_lab/
├── eigen_lab.cpp     # 九组实测（访存/表达式/别名/四元数/正交/最小二乘/定长/Map/平均）
├── alias_demo.cpp    # 复现断言：./demo 1 会 abort
├── alias_check.cpp   # 复核：乘积安全、块重叠静默错
└── README.md         # 编译选项、全部实测数字与口径''', size=8.6, line_pt=11.6)
quote(s, M, y0 + 3.30, CW, 0.62,
      [("F22 讲「怎么算对」，F23 讲「怎么算得快」—— 两讲的数字都来自同一台机器、同一套脚本。",
        {})], size=11.5)
closing(s, "算对之后才谈快；顺序反了会把正确的东西优化掉。", prs, total=TOTAL)

# ------------------------------------------------------------------ 28 附录
s = page(prs)
y0 = title(s, "22 · 附录", "每个数字都能复现，口径在这里",
           "Eigen 3.4.0 头文件 + g++ 11.4 + -O2；单机 2 核 Xeon 云主机。")
code(s, M, y0 + 0.14, 7.35, '''# 1) 取头文件（本机没有 apt 源里的 Eigen 包）
git clone --depth 1 --branch 3.4.0 \\
    https://gitlab.com/libeigen/eigen.git /tmp/eigen34

# 2) 编实测（约 10 秒）
g++ -std=c++17 -O2 -I /tmp/eigen34 eigen_lab.cpp -o lab && ./lab

# 3) 复现断言（进程会 abort，stderr 是 Eigen 原文）
g++ -std=c++17 -O2 -I /tmp/eigen34 alias_demo.cpp -o demo
./demo 1''', size=9.0, line_pt=12.0)

text(s, 8.25, y0 + 0.12, 4.45, 0.24, "口径与边界", size=11.0, color=P["orange"],
     bold=True)
body(s, 8.25, y0 + 0.42, 4.45, [
    [("① 版本：Eigen 3.4.0 来自 git 分支，与 Ubuntu 24.04 的 libeigen3-dev 同版本；"
      "本机装不了那个包（apt 源不可用），所以走 git。", {})],
    [("② 单机单次：每项取 5 次运行中位，绝对值随频率浮动 —— **引用倍率，别引用毫秒**。", {})],
    [("③ 第 15 页的预算分账是「按次数线性折算」，页内已标注；真正分账要在自己的函数里打时间戳。",
      {"color": P["orange"]})],
], size=9.6, gap=6)

text(s, M, y0 + 2.30, CW, 0.24, "怎么自己验一遍（都不需要 ROS2）", size=11.0,
     color=P["green"], bold=True)
table(s, M, y0 + 2.62, 7.35, [3.30, 4.05],
      [["想验证", "最短路径"],
       ["访存顺序 5.8 倍", "eigen_lab 的 [A] 段，只改两个 for 的顺序"],
       ["auto 200 倍", "[B] 段，把 VectorXd 换回 auto 即可"],
       ["别名三种结局", "alias_demo 的三个 mode + alias_check 的数值比对"],
       ["正规方程精度", "[F] 段，把 ldlt 换成 colPivHouseholderQr"]],
      size=9.6, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
text(s, 8.25, y0 + 2.62, 4.45, 0.90,
     "四条都能在两分钟内跑完；跑不动就说明工具链还没对齐版本。",
     size=10.0, color=P["sub"])
closing(s, "数字能复现，结论才站得住 —— 复现不了的，宁可写成「机制」不写成「实测」。",
        prs, total=TOTAL)

prs.save(OUT)
print("saved:", OUT, len(prs.slides.__iter__.__self__._sldIdLst))
