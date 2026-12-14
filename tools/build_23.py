# -*- coding: utf-8 -*-
"""生成 23-性能优化与部署.pptx（F23，26 页）。

主线：F22 讲「算得对」，F23 讲「算得完」。四段：
先量化（计时/gprof 的边界）、一次流水线（四版逐刀加速）、硬件与编译器（布局/分配/访存/编译选项/向量化/并行）、
部署（预算/交叉编译/实时性）。

数据：全部来自 tools/f23_lab/ 的七组实测（g++ 11.4 -O2，2 vCPU Xeon 8457C）。
凡本机不具备条件的地方（perf/交叉工具链/PREEMPT_RT/假共享），页内一律标「未实测」，只讲机制。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from decklib import _rgb

prs = new_deck()
TOTAL = 26
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "23-性能优化与部署.pptx")
LEC = "MODULE F · 进阶 · 第 2 讲 / 共 2 讲 · F23"


def arrow(s, x, y, w=0.34, h=0.15, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or P["line"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 9.4, 1.0, "从「算对」到「算得完」", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 8.4, 0.72,
     "F22 把 4×4 乘对了；这一讲让那条流水线在目标机上真的按时跑完。",
     size=15.0, color=P["sub"])
items = [
    ("一条流水线 16.4 倍", "200 000 点、三步：191.8 ms → 11.7 ms，四版结果逐位相同"),
    ("同一个加法 126 倍", "只有访问顺序不同：顺序数组 18.8 ms，随机链 2379 ms"),
    ("你的基准可能不存在", "-O2 起，结果没人用的循环被整段删掉，测出 0.00 ms"),
]
y = 4.30
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 5.2, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 6.0, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.60
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("16.4×", "流水线", "朴素 191.8 ms → 预分配 11.7 ms"),
        ("126×", "访存", "同一个求和，只有地址不可预测"),
        ("0.00 ms", "假基准", "被删掉的循环，测出来就是零")]):
    yy = 1.72 + i * 1.62
    kpi(s, kx + 0.28, yy, 4.5, big, unit, lab, big_size=34)
closing(s, "这一讲只问一件事：剩下的时间里，时间到底花在哪。", prs, total=TOTAL)

# ------------------------------------------------------------------ 02 位置
s = page(prs)
y0 = title(s, "00 · 位置", "模块 F 到此结束：一讲讲正确，一讲讲代价",
           "E18–E21 把节点接进生态，F22 把矩阵算对，F23 把拍子压进预算。")
for i, (tag, name, sub, state, hi) in enumerate([
        ("E18", "rclcpp 基础", "类 + create_xxx", "已完成", False),
        ("E19", "服务动作与生命周期", "长任务、可取消、四状态", "已完成", False),
        ("E20", "执行器与回调组", "多线程模型与实时性", "已完成", False),
        ("E21", "tf2 插件与集成", "坐标、插件、组件化", "已完成", False),
        ("F22", "Eigen 与机器人数学", "矩阵、旋转、最小二乘", "已完成", False),
        ("F23", "性能优化与部署", "预算、剖析、上线", "本讲", True)]):
    x = M + i * 2.02
    if hi:
        rect(s, x - 0.10, y0 - 0.12, 1.99, 1.72, fill=P["wash"])
        rect(s, x - 0.10, y0 - 0.12, 0.035, 1.72, fill=P["orange"])
    text(s, x, y0 - 0.02, 1.85, 0.24, tag, size=10.0, color=P["faint"], bold=True)
    text(s, x, y0 + 0.24, 1.85, 0.50, name, size=12.0, color=P["ink"], bold=True)
    text(s, x, y0 + 0.78, 1.85, 0.44, sub, size=9.6, color=P["sub"])
    text(s, x, y0 + 1.24, 1.85, 0.24, state, size=9.6,
         color=P["orange"] if hi else P["teal"])

text(s, M, y0 + 1.92, 6.1, 0.24, "为什么这一讲不再有语法", size=11.5,
     color=P["orange"], bold=True)
body(s, M, y0 + 2.22, 6.0, [
    [("能读懂 ROS2 源码的语法，E18–E21 已经够用；F22 把数学补上。这一讲补的是**判断**："
      "哪一段该花时间、哪一段根本不该出现在热路径里。", {})],
    [("**同样一个算法,写法不同差 16 倍;同样一份源码,编译选项不同差 5 倍。**",
      {"color": P["orange"], "bold": True})],
], size=12.5, gap=10)

text(s, 7.0, y0 + 1.92, 5.35, 0.24, "这一讲结束时你应该能回答", size=11.5,
     color=P["green"], bold=True)
body(s, 7.0, y0 + 2.22, 5.35, [
    [("1. 我的流水线慢在拷贝、容器、还是访存？", {})],
    [("2. 为什么 gprof 看不出真正的热点？", {})],
    [("3. 这 20 ms 的预算，我还剩多少给算法？", {})],
], size=12.0, gap=10)
quote(s, M, y0 + 3.62, CW, 0.56,
      [("从这一讲开始，「快」必须写成数字，不能写成形容词。", {"size": 12.5})])
closing(s, "模块 F 结束 = 你会算、也会算得快；接下来只剩把两件事一起装进一个包。",
        prs, total=TOTAL)

# ------------------------------------------------------------------ 03 现场
s = page(prs)
y0 = title(s, "01 · 现场", "三个数字，都不是复杂度问题",
           "同样是 O(n)，写法差 16 倍；同样是加法，地址差 126 倍；同样加线程，1.00 倍。")
cards = [
    ("191.8 ms", "200 000 点、三步流水线", "教科书写法：按值传参、push_back 不 reserve、string 当键"),
    ("126×", "顺序数组 18.8 ms vs 随机链 2379 ms", "工作集 192 MB，加法一条没变，只有 next 指向随机位置"),
    ("1.00×", "2 个 vCPU，2 线程归约 28.8 vs 28.9 ms", "核数是承诺，算力要量：这台机器的 2 线程没有并行度"),
]
cw = 3.72
for i, (big, mid, low) in enumerate(cards):
    x = M + i * (cw + 0.46)
    rect(s, x, y0 + 0.06, 0.035, 1.72, fill=P["orange"])
    text(s, x + 0.16, y0, 3.3, 0.62, big, size=25.0, color=P["orange"], bold=True)
    text(s, x + 0.16, y0 + 0.62, 3.35, 0.50, mid, size=11.6, color=P["ink"], bold=True)
    text(s, x + 0.16, y0 + 1.14, 3.35, 0.56, low, size=10.4, color=P["sub"])

body(s, M, y0 + 2.30, 6.0, [
    [("三件事的共同点：**瓶颈都不在「算法复杂度」**。", {"bold": True})],
    [("拷贝、容器的节点、哈希的分布、cache line 的命中、编译选项 —— 这些量在复杂度里都写作 O(1)。",
      {"color": P["sub"]})],
], size=12.5, gap=9)
body(s, 7.0, y0 + 2.30, 5.35, [
    [("所以性能工作的第一步不是改代码，是**让这些 O(1) 显现出来**：", {"bold": True})],
    [("计时、调用计数、访存顺序、编译报告 —— 这一讲全部用这台机器上能拿到的数字说话。",
      {"color": P["sub"]})],
], size=12.5, gap=9)
quote(s, M, y0 + 3.34, CW, 0.62,
      [("这一讲的所有数字都出自 tools/f23_lab/：一条 ./run_all.sh，四分钟跑完 —— "
        "七组实验、四个 .cpp，页内不给无法复现的数。", {"size": 12.5})])
closing(s, "先承认「复杂度解不了这个问题」，才可能真的把它解掉。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 先量化
s = page(prs)
y0 = title(s, "02 · 先量化", "计时器写错，后面全是猜",
           "三个规矩：取最小值、绑一个核、结果必须被看见。")
code(s, M, y0 + 0.04, 6.24, '''// 一个够用的计时器：多轮 + 取最小 + 结果外泄
template <class F> double best(F&& f, int rounds = 7) {
    std::vector<double> t;
    for (int r = 0; r < rounds; ++r) {
        auto t0 = steady_clock::now();
        volatile double sink = f();   // volatile: 逼真算
        (void)sink;
        auto t1 = steady_clock::now();
        t.push_back(ms(t1 - t0));
    }
    return *std::min_element(t.begin(), t.end());   // 不是平均
}''', size=9.4, line_pt=12.4, highlight={6})

text(s, 7.10, y0 + 0.04, 5.25, 0.24, "三条规矩，各对应一个真实数字", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.10, y0 + 0.36, 5.25, [
    [("**取最小**：同一段代码 7 轮可以差一倍（3.56 / 4.02 / 6.88 ms）—— 平均会被邻居拖高，最小值才接近「这台机器能做到的」。",
      {})],
    [("**绑一个核**：taskset -c 0。不绑的话四轮里有两轮跑在刚被别的容器用过的核上。", {})],
    [("**结果必须被看见**：volatile 或打印，否则 -O2 直接把循环删了。", {})],
], size=11.6, gap=9)

text(s, M, y0 + 2.52, 6.24, 0.24, "第 15 页那张表里，dead 这一行就是这条规矩的证据",
     size=10.6, color=P["faint"])
out_block(s, 7.10, y0 + 2.66, 5.25, 1.16, [
    "sum  -O2  5.03 ms   sink=2664172.750",
    "dead -O2  0.00 ms   sink=0.000000",
], size=9.4, label="同一份源码，只差「结果有没有人要」")

quote(s, M, y0 + 2.98, 6.24, 0.86,
      [("计时器是自制的量具：量具不准，后面所有优化都是在给噪声排序。",
        {"size": 12.0})])
closing(s, "先让数字可信，再让数字变小。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 gprof
s = page(prs)
y0 = title(s, "03 · gprof", "它数得准「调了几次」，说不准「时间花在哪」",
           "本机唯一能用的剖析手段：gprof（-pg 插桩 + 采样）。perf 在本机没有。")
out_block(s, M, y0 + 0.04, 6.86, 2.06, [
    "Each sample counts as 0.01 seconds.",
    "  %   self  seconds   calls   name",
    "49.1   0.57    5,236,080  _Hashtable<string,vector<Point>>",
    "                        ::_M_find_before_node",
    "18.1   0.21        8     run_v1(const vector<Point>&)",
    "12.1   0.14        8     run_v0(vector<Point>)",
    " 9.5   0.11        8     run_v2(const vector<Point>&)",
    " 8.6   0.10        8     Pipeline::run(...)",
    " 0.9   0.01      104     _M_rehash(unsigned long)",
], size=8.7, label="gprof -O0 -pg 平铺输出（摘）")

text(s, 7.72, y0 + 0.04, 4.96, 0.24, "三条边界，决定它只配做第一步", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.72, y0 + 0.36, 4.96, [
    [("**只看得见被插桩的代码**：libc 里的 snprintf 一次都没出现 —— "
      "而 v0 慢的主因正是它（每次查表一次格式化，百万量级）。", {})],
    [("**采样 0.01 s**：200 ms 的运行只有 20 个样本，排名靠抖。", {})],
    [("**看不见等**：cache miss、缺页、锁等待，它一律记成「这个函数自己慢」。", {})],
], size=11.4, gap=8)

body(s, M, y0 + 2.62, 6.86, [
    [("但它给的**调用次数**是真的，而且很值钱：5 236 080 次 string 哈希查找、"
      "8 558 640 次 VoxelTable::find —— 这两个数直接指向了下一刀该砍哪里。",
      {"bold": True})],
], size=11.8)

quote(s, M, y0 + 3.30, CW, 0.60,
      [("用法定位：gprof 回答「谁被调了几次、谁在占 CPU」；「谁在等内存」要 perf 的计数器，"
        "而 perf 本机不可用（未实测）。", {"size": 12.0})])
closing(s, "剖面工具的价值不在排名，在「你能不能自己解释这个排名」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 章节 01
s = section(prs, "01", "一次流水线，三把刀",
            [("四版", "同一批点、同一个算法，结果逐位相同"),
             ("三刀", "去拷贝 7.1×、换容器 1.9×、预分配 1.2×"),
             ("一条判据", "每次都问：这一刀砍掉的是等待，还是算术？")],
            lecture="F23 · 实战段")
closing(s, "优化不是灵感，是四版并排放在同一张表里。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 案例总表
s = page(prs)
y0 = title(s, "04 · 流水线", "191.8 ms 到 11.7 ms，四版走完",
           "三步：ROI 过滤 → 0.05 m 体素降采样 → 用体素表算封闭度；20 万点、3.2 MB。")
table(s, M, y0 + 0.04, CW, [2.10, 6.30, 1.32, 1.16, 1.20],
      [["版本", "改了什么", "耗时", "vs 上一版", "vs v0"],
       ["v0 朴素", "按值传 vector；两处 push_back 不 reserve；string 当键；每格一个 vector",
        "191.8 ms", "—", "1.00×"],
       ["v1 去拷贝", "const& 传参；两处 reserve；键改成整数打包",
        "26.9 ms", "7.12×", "7.12×"],
       ["v2 换容器", "开放寻址平表：键/值两条数组 + 线性探测 + splitmix64 混合",
        "14.0 ms", "1.92×", "13.7×"],
       ["v3 预分配", "成员 buffer 复用；表容量一次留足；世代号代替逐帧清空",
        "11.7 ms", "1.20×", "16.4×"]],
      size=9.6, row_h=0.62,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

body(s, M, y0 + 3.26, 6.0, [
    [("**四版结果逐位相同**：kept 59435 / voxels 59435 / counts 119595 / free 142568，"
      "coord 校验和也一致 —— 全等才允许比较耗时。", {"bold": True})],
    [("没有这一步，所谓「优化」就是换了个算法在比快。", {"color": P["sub"]})],
], size=11.8, gap=8)
body(s, 7.00, y0 + 3.28, 5.35, [
    [("读法：**每一刀只动一类东西**。v1 动接口（拷贝），v2 动容器，v3 动生命周期。"
      "混在一起改，就不知道是哪一刀起了作用。", {})],
], size=11.8)
closing(s, "先能证明「结果没变」，再谈「快了 16 倍」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 第一刀
s = page(prs)
y0 = title(s, "05 · 第一刀", "砍掉三次多余的搬运：7.12 倍",
           "按值传参 + 两处增长 + 每格一个 vector —— 全是 O(1) 的常数项。")
code(s, M, y0 + 0.04, 6.28, '''Result run(std::vector<Point> pts) {          // 按值: 先复制 3.2 MB
    std::vector<Point> roi;                    // 无 reserve
    for (const auto& p : pts)
        if (ok(p)) roi.push_back(p);           // 增长 1→2→4…共 18 次 realloc

    std::unordered_map<std::string,
        std::vector<Point>> grid;              // 每格一个 vector
    for (const auto& p : roi)
        grid[key3(ix, iy, iz)].push_back(p);   // 键: snprintf + std::string

    std::vector<Point> kept;                   // 无 reserve
    for (const auto& kv : grid) kept.push_back(kv.second.front());''',
     size=8.6, line_pt=11.6, highlight={1, 4})

text(s, 7.16, y0 + 0.04, 5.52, 0.24, "三处搬运，三种代价", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.16, y0 + 0.36, 5.52, [
    [("**按值传参**：3.2 MB 进函数前复制一遍；下一步 resize 又复制一遍。改成 const& 是一次改动、零风险。",
      {})],
    [("**不 reserve**：191.8 → 26.9 ms 里，光「增长 + 搬字节」就占掉约三成。", {})],
    [("**每格一个 vector**：59 435 个格子 = 59 435 次分配；只留第一个点其实 16 字节就够。", {})],
], size=11.4, gap=8)

out_block(s, 7.16, y0 + 2.62, 5.52, 0.92, [
    "v0 191.8 ms  →  v1 26.9 ms   7.12×",
    "只改接口与容量:一行 const&、两行 reserve",
], size=9.4, label="这一刀的账")

quote(s, M, y0 + 3.00, 6.28, 0.86,
      [("这三处没有一处需要懂算法，全在「数据被搬了几次」。",
        {"size": 12.0})])
closing(s, "最快的搬运，是不搬。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 第二刀
s = page(prs)
y0 = title(s, "06 · 第二刀", "键和容器一起换：再 1.92 倍",
           "string 键的代价不在比较，在构造：每次查表都要格式化一次、分配一次。")
code(s, M, y0 + 0.04, 6.28, '''// 旧: 每次查表都造字符串
static string key3(int x, int y, int z) {
    char buf[32];
    snprintf(buf, 32, "%d_%d_%d", x, y, z);    // 格式化
    return string(buf);                        // 堆分配
}

// 新: 三个 21 位字段打包成一个 uint64,零分配
static uint64_t key64(int x, int y, int z) {
    auto u = [](int v){ return uint64_t(v + (1<<20)) & 0x1FFFFF; };
    return (u(x) << 42) | (u(y) << 21) | u(z);
}

// 平表: 两条数组 + 线性探测,没有节点、没有指针追逐
size_t i = mix64(k) & (cap_ - 1);
while (live(i) && keys_[i] != k) i = (i + 1) & (cap_ - 1);''',
     size=8.6, line_pt=11.6, highlight={5, 11, 16})

out_block(s, M, y0 + 3.44, 6.28, 0.98, [
    "v1 26.9 ms  →  v2 14.0 ms   1.92×",
    "string 哈希 5,236,080 次 → uint64 平表 0 次分配",
], size=9.2, label="这一刀的账")
text(s, 7.16, y0 + 0.04, 5.52, 0.24, "为什么平表更快，以及它新带来的两个坑", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.16, y0 + 0.36, 5.52, [
    [("unordered_map 每插一个格要一个节点分配、每查一次要追一次指针；平表是两条连续数组，"
      "一次探测通常命中同一条 cache line。", {})],
    [("**坑一：哈希不混匀 = 退化成链表**。最初用 k ^ (k>>32) 当索引，低位只由 iz 决定"
      "（iz∈[-10,40]），20 万次插入全挤在几十条探测链上 —— v2 一度比 v1 还慢。", {})],
    [("**坑二：容量估小 = 死循环**。表满后探测永远找不到空槽，50 000 点规模下进程直接挂住。",
      {})],
], size=11.2, gap=8)
closing(s, "容器的选择是「少一次间接寻址」，不是「库函数更现代」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 第三刀
s = page(prs)
y0 = title(s, "07 · 第三刀", "把分配挪到帧外：再 1.20 倍",
           "预分配不是「多留点内存」，是「每帧不再问 malloc，也不再清整张表」。")
code(s, M, y0 + 0.04, 6.28, '''// 每帧复用只做两件事: 长度清零(不还内存)、世代号 +1
void reset_used() { ++gen_; used_ = 0; }

// 槽位是否有效: 不看键,看它是不是「这一代」写进去的
bool live(size_t i) const { return gens_[i] == gen_; }

// 容量兜底: 估小了不会死循环,翻倍重排一次
void grow() {                       // 估小了就翻倍,只搬这一代的槽
    std::vector<uint64_t> ok; std::vector<uint32_t> og;
    std::vector<Cell> oc;
    ok.swap(keys_); og.swap(gens_); oc.swap(cells_);
    cap_ <<= 1; ++grows_; used_ = 0;
    keys_.assign(cap_, 0); gens_.assign(cap_, 0);
    cells_.assign(cap_, Cell{});
    for (std::size_t j = 0; j < ok.size(); ++j) {
        if (og[j] != gen_) continue;
        std::size_t i = mix64(ok[j]) & (cap_ - 1);
        while (live(i) && keys_[i] != ok[j]) i = (i + 1) & (cap_ - 1);
        keys_[i] = ok[j]; gens_[i] = gen_;
        cells_[i] = oc[j]; ++used_;
    }
}''',
     size=8.6, line_pt=11.6, highlight={2, 7})

text(s, 7.16, y0 + 0.04, 5.52, 0.24, "1.20 倍不大，但它换掉了两件事", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.16, y0 + 0.36, 5.52, [
    [("**清表的成本被算进去了**：第一版用 std::fill 把 262 144 个键清空，"
      "每帧 2 MB 写入 —— 比它省下的分配还贵。世代号把这一步变成 ++。", {})],
    [("**确定性**：帧与帧之间不再有 malloc 抖动，最坏一拍变得可预测 —— "
      "这才是控制回路真正想要的。", {})],
    [("**账**：14.0 → 11.7 ms（1.20×）；每帧 malloc 4 次 → 0 次，清表 O(容量) → O(1)。", {"bold": True})],
    [("**代价**：常驻内存变大（本讲预分配后约 7 MB 的表 + 两块 buffer）。", {"color": P["sub"]})],
], size=11.0, gap=7)
closing(s, "预分配的收益常常不在平均耗时，而在最坏一拍。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 章节 02
s = section(prs, "02", "硬件与编译器",
            [("布局", "AoS 2.0× / SoA 3.0× —— 方向取决于最热的那个循环"),
             ("访存", "同一个加法，地址不可预测就慢 126×"),
             ("编译", "-O0 到 -O2 差 5–16×，而 native 常常没用")],
            lecture="F23 · 硬件段")
closing(s, "这一段的所有结论都来自「同一份代码，只换一件事」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 布局
s = page(prs)
y0 = title(s, "08 · 布局", "AoS 与 SoA 谁快，取决于最热的循环读什么",
           "2000 万点，AoS 320 MB、SoA 240 MB，都超过 L3（195 MB）。")
table(s, M, y0 + 0.04, CW, [4.10, 1.80, 1.80, 4.38],
      [["访问模式", "AoS", "SoA", "结论"],
       ["流式只读 z", "28.3 ms", "14.0 ms", "SoA 快 2.01×（每读 4 B 跨 16 B）"],
       ["流式读 x,y,z", "32.8 ms", "16.6 ms", "SoA 快 1.97×（AoS 还拖进用不到的 intensity）"],
       ["随机取单点全字段", "35.0 ms", "104.7 ms", "AoS 快 2.99×（1 条 line 对 3 条）"]],
      size=10.4, row_h=0.52,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT])

body(s, M, y0 + 2.20, 6.0, [
    [("**流式** 看带宽：SoA 每个 cache line 全是有效数据；随机**按对象**看延迟："
      "AoS 一个点一条线，SoA 要三次独立miss。", {})],
    [("所以点云做滤波/降采样（流式）用 SoA，做单点查询/近邻（按对象）用 AoS —— 两者可以同时存在。",
      {"color": P["sub"]})],
], size=11.8, gap=9)
body(s, 7.00, y0 + 2.20, 5.35, [
    [("同一批数据、同一个加法，**只换布局就 2–3 倍**。这不是「写法风格」，是 cache line 里有效字节的比例。",
      {"bold": True})],
    [("注意：本机 L3 有 195 MB，很多课本上的「缓存实验」在这一级就失效了 —— 所以本讲把工作集做到 320 MB。",
      {"color": P["sub"]})],
], size=11.8, gap=9)
closing(s, "先问「哪个循环最热、它读哪几个字段」，再决定数据怎么摆。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 分配
s = page(prs)
y0 = title(s, "09 · 分配", "20 万次 new 的代价，主要是 cache miss",
           "同一个链表，三种建法：裸 new、unique_ptr、对象池。")
table(s, M, y0 + 0.04, 8.20, [4.40, 2.10, 1.70],
      [["做法", "耗时", "倍率"],
       ["A 每点 new / delete", "6.88 ms", "1.00×"],
       ["B unique_ptr 链表（同样 20 万次分配）", "4.07 ms", "1.69×"],
       ["C 对象池：一次分配 + 索引当下一个", "0.98 ms", "7.00×"],
       ["D push_back 不预留", "3.56 ms", "—"],
       ["D push_back 预留", "1.60 ms", "2.22×"]],
      size=10.2, row_h=0.46,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 9.10, y0 + 0.04, 3.60, 0.24, "为什么池快 7 倍", size=11.0,
     color=P["orange"], bold=True)
body(s, 9.10, y0 + 0.36, 3.60, [
    [("**不是 malloc 慢**：A→B 只换了 RAII，省 1.69×，省的是析构遍历。", {})],
    [("**是位置**：池里节点连续，遍历时预取器能提前拉；new 出来的节点散在堆里，"
      "每步一次 miss —— 就是第 14 页那 126 倍。", {})],
], size=11.0, gap=8)

body(s, M, y0 + 2.92, 8.20, [
    [("6.88 ms 里有多少是分配器、多少是「节点散在堆里」的访存，本实验分不开（要 perf 的计数器）。"
      "但**同样的遍历在池里只要 0.98 ms**，而 unique_ptr 版只省到 4.07 ms —— "
      "差距不来自 RAII，来自节点位置（设计判断）。", {"bold": True})],
], size=11.8)
quote(s, M, y0 + 3.62, CW, 0.62,
      [("对象池是 ROS2 里最常被低估的一招：点云、路径、消息都在按帧生灭，池化之后连最坏一拍都变稳。",
        {"size": 12.0})])
closing(s, "省分配器不如省「跳一次随机地址」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 访存
s = page(prs)
y0 = title(s, "10 · 访存", "同一个加法，慢 126 倍；预取救不了它",
           "1200 万节点、192 MB 工作集，四组只有访问顺序不同。")
table(s, M, y0 + 0.04, 7.30, [3.90, 1.90, 1.50],
      [["访问方式", "耗时", "相对顺序"],
       ["S 顺序数组", "18.8 ms", "1.00×"],
       ["R 随机链 ptr->next", "2379 ms", "慢 126×"],
       ["P 随机链 + prefetch(next)", "2441 ms", "0.97×（没用）"],
       ["M 索引表，一次取 8 个", "237 ms", "比 R 快 10.0×"]],
      size=10.2, row_h=0.46,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 8.20, y0 + 0.04, 4.50, 0.24, "为什么预取无效、批处理有效", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.20, y0 + 0.36, 4.50, [
    [("**预取只能提前 1 步**：next 要等上一次 load 回来才算得出来，"
      "这是一条串行依赖链，硬件也排不出并行度。", {})],
    [("**批处理把链拆开**：索引表本身是连续读（预取友好），8 个索引对应 8 次独立 load，"
      "可以同时在途 —— 这就是为什么它能快 10 倍。", {})],
    [("每节点 1.6 ns vs 198 ns：差的 196 ns 全是等内存。", {"color": P["sub"]})],
], size=11.0, gap=8)

quote(s, M, y0 + 2.50, 7.30, 0.86,
      [("链表的最大代价不是「多 8 字节指针」，是「下一个地址不可预测」。",
        {"size": 12.0})])
closing(s, "能让地址变连续就连续；不能，就把依赖拆成批。", prs, total=TOTAL)

# ------------------------------------------------------------------ 15 编译选项
s = page(prs)
y0 = title(s, "11 · 编译选项", "-O0 到 -O2 差 5–16 倍，-O3 和 native 经常白给",
           "同一份源码编五次，四个内核；单轮取最小值，绑核。")
table(s, M, y0 + 0.04, CW, [4.20, 1.46, 1.46, 1.46, 1.46, 2.04],
      [["内核（4 000 000 点）", "-O0", "-O1", "-O2", "-O3", "-O2 native"],
       ["sum：x²+y² 归约（64 MB）", "28.9", "5.10", "5.03", "4.71", "5.34"],
       ["branch：带数据相关分支", "47.3", "22.5", "23.3", "23.3", "23.4"],
       ["branchless：掩码代替 if", "52.7", "7.53", "9.80", "5.96", "8.29"],
       ["heavy：1 024 float 常驻 L1", "331.8", "36.0", "20.4", "20.6", "22.0"],
       ["dead：结果没人要", "30.8", "3.49", "0.00", "0.00", "0.00"]],
      size=9.8, row_h=0.44,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT,
              PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

body(s, M, y0 + 2.74, 6.0, [
    [("**-O0 → -O2 是决定性的一步**，但 -O1 已经拿到其中约 95% —— 所以「先开优化」比「挑档位」重要得多。", {})],
    [("**-O2 → -O3 只在能被向量化的内核上有收益**（sum 5.03→4.71），heavy 已饱和，branch 纹丝不动。", {})],
], size=11.6, gap=8)
body(s, 7.00, y0 + 2.74, 5.35, [
    [("**-march=native 四个内核全都没赢**：带宽瓶颈、已饱和、被分支挡住 —— "
      "「开 native 就变快」不是规律，是条件。", {"bold": True})],
    [("dead 那一行是警告：**-O2 起，没人要的结果会被整段删掉**。", {"color": P["orange"]})],
], size=11.6, gap=8)
closing(s, "先确认优化开着，再判断「这段代码慢不慢」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 16 向量化
s = page(prs)
y0 = title(s, "12 · 向量化", "挡住向量化的不是分支预测，是那个 if 本身",
           "GCC 11 在 -O2 不向量化、-O3 才开；报告里能直接看到「有没有被向量化」。")
out_block(s, M, y0 + 0.04, 6.10, 1.52, [
    "g++ -O3 -fopt-info-vec-optimized",
    "opt.cpp:53:42: optimized: loop vectorized",
    "              using 16 byte vectors",
    "opt.cpp:77:34: optimized: loop vectorized",
    "              using 16 byte vectors",
], size=8.6, label="向量化报告原文（GCC 11.4）")

code(s, M, y0 + 1.70, 6.10, '''// 这样写,向量化被挡在门外
float s = 0;
for (const auto& p : pts) {
    if (p.z > 0.0f) s += p.x*p.x + p.y*p.y;
    else            s += p.x * p.y;       // 分支 → 无法打包成 SIMD
}

// 改成掩码,同一个循环就能向量化
float s = 0;
for (const auto& p : pts) {
    float m = (p.z > 0.0f) ? 1.0f : 0.0f;          // 掩码
    s += m * (p.x*p.x + p.y*p.y) + (1.0f - m) * (p.x*p.y);
}''',
     size=8.6, line_pt=11.6, highlight={11, 14})

table(s, 6.90, y0 + 0.04, 5.80, [2.90, 1.50, 1.40],
      [["写法", "-O2", "-O3"],
       ["branch（带 if）", "23.3 ms", "23.3 ms"],
       ["branchless（掩码）", "9.80 ms", "5.96 ms"]],
      size=10.2, row_h=0.48, aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 6.90, y0 + 1.70, 5.80, 0.24, "三个结论", size=11.0, color=P["orange"], bold=True)
body(s, 6.90, y0 + 2.02, 5.80, [
    [("**掩码把 23.3 ms 压到 5.96 ms（3.9×）**，而且结果逐位相同（sink=1333342.750）。", {})],
    [("-O2 下写成掩码只有 9.80 ms：没向量化也省了分支预测失败 —— **两条收益是分开的**。", {})],
    [("报告说 16 byte vectors，-march=native 也没变宽 —— 本讲不主张「向量越宽越快」。", {"color": P["sub"]})],
], size=11.0, gap=8)
closing(s, "先读报告确认「被向量化了」，再谈「向量够不够宽」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 17 并行
s = page(prs)
y0 = title(s, "13 · 并行", "两个 vCPU，2 线程拿不到 2 倍 —— 这也要量",
           "hardware_concurrency() 报 2，cgroup 配额 2.0 CPU，实测却是 1.00×。")
table(s, M, y0 + 0.04, 7.90, [3.90, 1.50, 1.50, 1.00],
      [["实验", "1 线程", "2 线程", "加速"],
       ["归约 160 MB（带宽受限）", "28.9 ms", "28.8 ms", "1.00×"],
       ["计算密集 sqrt 循环", "16.1 ms", "17.3 ms", "0.93×"],
       ["两核各自累加（假共享对照）", "53.1 ms", "53.2 ms", "1.00×"]],
      size=10.0, row_h=0.48,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 8.80, y0 + 0.04, 3.90, 0.24, "所以这段只能讲机制", size=11.0,
     color=P["orange"], bold=True)
body(s, 8.80, y0 + 0.36, 3.90, [
    [("**假共享（未实测）**：两个线程写同一条 64 B cache line 上的变量，"
      "MESI 状态来回倒，性能掉到串行以下。解法是 alignas(64) 隔开。", {})],
    [("**线程数不是核数**：先量扩展曲线，再定 worker 数量。", {})],
], size=10.8, gap=8)

body(s, M, y0 + 2.10, 7.90, [
    [("这台云主机给了 2 个 vCPU 和 2.0 的配额，但**两个 vCPU 上的 2 线程并没有并行度** —— "
      "可能是同核超线程、可能是宿主挤占。结论不是「多线程没用」，是**加线程之前必须在目标机上打一次扩展曲线**。", {"bold": True})],
], size=11.8)
quote(s, M, y0 + 2.90, CW, 0.62,
      [("部署到 Jetson 或工控机上再做同一张表：经验上 4 核能拿 2.5–3.5 倍，但必须自己量 —— 这一讲只提供方法。",
        {"size": 12.0})])
closing(s, "核数是承诺，算力是实测。", prs, total=TOTAL)

# ------------------------------------------------------------------ 18 章节 03
s = section(prs, "03", "把它送到目标机上",
            [("预算", "19–20 ms 的拍子，先确定哪一段最贵"),
             ("交叉编译", "aarch64 工具链与三条验证命令（本机未实测）"),
             ("实时", "1 ms 定时在这类机器上的地板是 55 µs")],
            lecture="F23 · 部署段")
closing(s, "「跑在我电脑上很快」不是结论，是条件。", prs, total=TOTAL)

# ------------------------------------------------------------------ 19 预算
s = page(prs)
y0 = title(s, "14 · 预算", "先把 19–20 ms 拆成三段，再决定优化谁",
           "E20 实测每拍 19.1–19.6 ms；这一页给拆法，数字来自你自己的时间戳。")
table(s, M, y0 + 0.04, CW, [3.30, 4.70, 4.08],
      [["段", "怎么量", "先看什么"],
       ["算法", "包住「一次规划函数调用」的全部时间", "路径点数、迭代次数、有没有重复搜索"],
       ["内存", "包住「输入数据的拷贝与容器构造」", "有没有按值传、有没有每帧 new、有没有每帧清表"],
       ["通信", "包住「发布/序列化/等待」", "话题频率、消息大小、有没有 intra-process"]],
      size=10.0, row_h=0.52,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])

body(s, M, y0 + 2.06, 6.0, [
    [("**三对时间戳就能定位**，不需要任何剖析工具：先量整体，再量「只做算法不做搬运」，差出来的就是内存那段。", {})],
    [("本讲三刀全部砍在内存段（拷贝/容器/生命周期）—— 没有任何一刀动了算法。", {"color": P["orange"]})],
], size=11.4, gap=8)
body(s, 7.00, y0 + 2.06, 5.35, [
    [("**别用占比猜**：写「算法占 80%」必须有分子分母。本页三段的划分是**方法**，"
      "具体比例要在你的包里量出来（设计判断，不是实测）。", {})],
], size=11.4)
quote(s, M, y0 + 2.94, CW, 0.62,
      [("按「一拍还剩多少 ms」做决策：11.7 ms 的流水线装进 20 ms 的拍子，算法才有 8 ms 可花。",
        {"size": 12.0})])
closing(s, "先有分账，才有一句「这段还能再快」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 20 交叉编译
s = page(prs)
y0 = title(s, "15 · 交叉编译", "同一份源码，换一份 toolchain 文件",
           "本机没有 aarch64 工具链（无 apt 源），这一页只给写法与验证清单，未实测。")
code(s, M, y0 + 0.04, 6.28, '''# toolchain-aarch64.cmake
set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR aarch64)
set(CMAKE_C_COMPILER   aarch64-linux-gnu-gcc)
set(CMAKE_CXX_COMPILER aarch64-linux-gnu-g++)
set(CMAKE_FIND_ROOT_PATH /usr/aarch64-linux-gnu)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)

cmake -B build-arm \\
  -DCMAKE_TOOLCHAIN_FILE=toolchain-aarch64.cmake \\
  -DCMAKE_BUILD_TYPE=Release''', size=8.4, line_pt=11.2, highlight={9})

text(s, 7.16, y0 + 0.04, 5.52, 0.24, "编完先验三件事，再拷到板子上", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.16, y0 + 0.36, 5.52, [
    [("**file build-arm/app**：必须出现 ARM aarch64；出现 x86-64 就是 toolchain 文件没生效。", {})],
    [("**objdump -f build-arm/app**：看 architecture 一栏是不是 aarch64 —— 别把本机 native 编出来的带过去。", {})],
    [("**ldd**：动态库里出现主机路径 = sysroot 配错，板子上必然缺库。", {})],
], size=11.0, gap=8)

quote(s, M, y0 + 2.90, 6.28, 0.86,
      [("交叉编译的失败几乎都不是代码问题，是「你以为在编给板子，其实在编给主机」。",
        {"size": 11.5})])
body(s, M, y0 + 3.86, CW, [
    [("为什么本机不做：没有 apt 源，装不上 gcc-aarch64-linux-gnu。可替代的验证途径是 "
      "docker run --platform linux/arm64 里编一次，再把产物拷到板子 —— 本机同样没有 docker，**仍未实测**。",
      {"color": P["sub"]})],
], size=11.0)
closing(s, "编完先用 file 看一眼，比在板子上 debug 便宜一百倍。", prs, total=TOTAL)

# ------------------------------------------------------------------ 21 实时
s = page(prs)
y0 = title(s, "16 · 实时", "1 ms 定时，天花板是 55 µs 的系统性迟到",
           "1000 个周期、绑单核、普通内核（非 PREEMPT_RT）；这就是 cyclictest 测的东西。")
table(s, M, y0 + 0.04, 8.60, [3.60, 1.24, 1.24, 1.24, 1.24],
      [["做法", "p50", "p95", "p99", "max"],
       ["sleep_for(1 ms)", "55 µs", "58 µs", "85 µs", "1294 µs"],
       ["sleep_until(绝对时刻)", "54 µs", "57 µs", "88 µs", "1062 µs"],
       ["自旋等待（忙等）", "0 µs", "1770 µs", "2770 µs", "3770 µs"]],
      size=10.0, row_h=0.50,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT])

text(s, 9.50, y0 + 0.04, 3.20, 0.24, "三个读数怎么用", size=11.0,
     color=P["orange"], bold=True)
body(s, 9.50, y0 + 0.36, 3.20, [
    [("**p50 是地板**：睡眠的 55 µs 是 timer slack + 调度，跟你代码无关。", {})],
    [("**max 是风险**：1.06 ms 的一次迟到，就是一拍丢掉的时刻。", {})],
    [("**自旋更危险**：配额烧光后被限流，15/1000 个周期丢了两倍时间。", {})],
], size=10.4, gap=7)

body(s, M, y0 + 2.24, 8.60, [
    [("**要硬实时只有四件事**：PREEMPT_RT 内核、isolcpus 隔离核、SCHED_FIFO 优先级、"
      "mlockall 锁内存 —— 全部本机不具备，**未实测**，页内只给顺序。", {"bold": True})],
], size=11.6)
quote(s, M, y0 + 2.86, CW, 0.62,
      [("在普通内核上讲「1 kHz 控制环」是不严谨的：先量 p99，再说这个频率能不能稳。",
        {"size": 12.0})])
closing(s, "实时不是一个内核选项，是一整套约束的组合。", prs, total=TOTAL)

# ------------------------------------------------------------------ 22 清单
s = page(prs)
y0 = title(s, "17 · 清单", "上机前照着勾一遍，九条能靠读代码回答",
           "剩下的一条必须跑——因为只有运行时才知道它成不成立。")
checks = [
    ("我的热路径里有按值传容器吗？", "搜签名里的 vector / string"),
    ("容器建之前 reserve 了吗？", "点云、路径、结果三处最容易漏"),
    ("每个热点循环读的是哪几个字段？", "决定 AoS 还是 SoA"),
    ("每帧都在 new 吗？", "换对象池，或让容器做成员"),
    ("每帧都在清整张表吗？", "世代号比 std::fill 便宜一个量级"),
    ("哈希函数混匀了吗？", "低位只由一维决定 = 退化成链表"),
    ("编译用 Release、-O2 显式写死了吗？", "别靠 CMAKE 默认"),
    ("基准的结果有人要吗？", "没有 = 被删掉，测出 0 ms"),
    ("定时用的是 sleep_for 还是绝对时刻？", "误差会累积"),
    ("目标机上的扩展曲线量过吗？", "核数不是算力（这一条只能跑）"),
]
col_w = 5.60
for i, (q, how) in enumerate(checks):
    x = M if i < 5 else M + col_w + 0.88
    yy = y0 + 0.06 + (i % 5) * 0.94
    rect(s, x, yy, 0.16, 0.16, fill=None, line=P["line"], radius=False)
    text(s, x + 0.30, yy - 0.06, col_w - 0.30, 0.30, q, size=11.4, color=P["ink"])
    text(s, x + 0.30, yy + 0.22, col_w - 0.30, 0.24, how, size=9.8, color=P["sub"])
    if i == 9:
        text(s, x + 0.30, yy + 0.22, col_w - 0.30, 0.24, how, size=9.8,
             color=P["orange"])
closing(s, "九条读代码，一条跑一次 —— 这张纸的价值在于让你先怀疑对地方。",
        prs, total=TOTAL)

# ------------------------------------------------------------------ 23 坑
s = page(prs)
y0 = title(s, "18 · 坑", "五个坑，四个都「测得出、看不穿」",
           "全部能编过、能跑、数字还挺好看 —— 只在你决定上线那天出问题。")
traps = [
    ("01", "在 -O0 下测性能", "慢 5–16 倍，且慢的部分不是你改的那段", "Release + -O2 显式写死"),
    ("02", "基准结果没人用", "-O2 起整段删除，测出 0.00 ms", "volatile 或打印，别用「我保证它算」"),
    ("03", "拿平均耗时做判断", "邻居一挤，平均就翻倍；最坏一拍才是控制回路要的", "取最小值 + 单独看 max"),
    ("04", "哈希函数不混匀就上平表", "低位只由一维决定 → 探测链变长，比原实现更慢", "splitmix64 收尾，或先量探测长度"),
    ("05", "表满了没兜底", "线性探测找不到空槽 → 直接死循环挂住", "upsert 里 grow()，容量别按「估」写死"),
]
for i, (n, t, d, fix) in enumerate(traps):
    yy = y0 + 0.10 + i * 0.80
    text(s, M, yy, 0.60, 0.26, n, size=10.0, color=P["faint"], bold=True)
    text(s, M + 0.66, yy - 0.02, 4.20, 0.26, t, size=11.6, color=P["ink"], bold=True)
    text(s, M + 5.00, yy - 0.02, 3.60, 0.30, d, size=10.4, color=P["sub"])
    text(s, M + 8.80, yy - 0.02, 3.30, 0.30, fix, size=10.4, color=P["teal"])
    if i < 4:
        hairline(s, yy + 0.64, M, CW, color=P["line2"])

body(s, M, y0 + 4.22, CW, [
    [("五个里有四个的共同点：**错在「我以为编译器/库在替我做什么」，不在公式。**",
      {"bold": True, "color": P["orange"]})],
], size=12.0)
closing(s, "能编过、能跑、数字好看 —— 这三件事都不等于对。", prs, total=TOTAL)

# ------------------------------------------------------------------ 24 练习
s = page(prs)
y0 = title(s, "19 · 练习", "三个任务，每个都能自己验对错",
           "只用 g++ 与标准库，不需要 ROS2；全部能在本机跑完。")
tasks = [
    ("把 E20 的规划拍拆成三段",
     "在规划函数里打三对时间戳（算法 / 内存 / 通信），跑 100 拍取最小值，"
     "再把本讲流水线的四版数字贴进去对照，看哪一段最像你的包。",
     "验收：能说出「我这 19 ms 里，哪一段超过一半」，并给出理由（不是猜）"),
    ("把你手上的点云复制成四版",
     "从 v0 抄到 v3，每改一版只动一件事，并且要求四版校验和逐位相同；"
     "把 191.8 → 11.7 的每一刀单独量出来。",
     "验收：能展示「四版结果一致 + 每一刀的倍率」，差的那个版本要能说明为什么"),
    ("给一个循环写两种写法并读编译报告",
     "把带 if 的循环改写成掩码，分别用 -O2 / -O3 编译，"
     "用 -fopt-info-vec-optimized 确认哪一版被向量化。",
     "验收：能解释「为什么 -O2 下掩码只快 2.4 倍，-O3 下快 3.9 倍」"),
]
yy = y0 + 0.06
for i, (t, how, check) in enumerate(tasks, 1):
    rect(s, M, yy + 0.10, 0.035, 1.12, fill=P["orange"] if i == 1 else
         (P["blue"] if i == 2 else P["teal"]))
    text(s, M + 0.16, yy + 0.02, 0.40, 0.26, str(i), size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.62, yy - 0.02, 8.20, 0.28, t, size=12.6, color=P["ink"], bold=True)
    text(s, M + 0.62, yy + 0.30, 11.90, 0.40, how, size=10.4, color=P["sub"])
    text(s, M + 0.62, yy + 0.86, 11.90, 0.24, check, size=10.2, color=P["teal"])
    yy += 1.46
closing(s, "三个练习都只要一台电脑，不许「大概快了」—— 每个都有可比的两个数。",
        prs, total=TOTAL)

# ------------------------------------------------------------------ 25 小结
s = page(prs)
y0 = title(s, "20 · 小结", "三句话，把这一讲收成可用的判断",
           "先量化、只动一处、按预算决策 —— 三件事，三条规矩。")
three = [
    ("01", "先量化，再动手", "三个假基准（-O0、结果没人要、单次跑）会让你的优化排队排到噪声上；\n"
                             "正确做法是多轮取最小、绑核、结果外显。"),
    ("02", "一次只动一类变量", "拷贝、容器、生命周期分开改，才分得清 7.12× 与 1.92× 各是谁的功劳；\n"
                               "四版结果必须逐位相同，否则是在换算法比快。"),
    ("03", "按「还剩多少 ms」决策", "19–20 ms 的拍子拆成三段，先砍最大那块；\n"
                                  "剩下的才是算法可以花的钱。"),
]
for i, (n, t, d) in enumerate(three):
    yy = y0 + 0.10 + i * 1.24
    text(s, M, yy, 0.60, 0.26, n, size=10.0, color=P["faint"], bold=True)
    text(s, M + 0.66, yy - 0.04, 8.0, 0.30, t, size=13.4, color=P["ink"], bold=True)
    text(s, M + 0.66, yy + 0.34, 11.4, 0.60, d, size=11.0, color=P["sub"])
    if i < 2:
        hairline(s, yy + 1.06, M, CW, color=P["line2"])

text(s, M, y0 + 3.84, 6.0, 0.24, "模块 F 结束 · 24 讲全部完成", size=11.0,
     color=P["orange"], bold=True)
body(s, M, y0 + 4.14, 6.0, [
    [("A 语法 → B 类与资源 → C 数据结构 → D 现代与工程 → E ROS2 → F 数学与性能。", {"color": P["sub"]})],
], size=11.0)
body(s, 7.00, y0 + 3.84, 5.35, [
    [("下一步不是新语法，是把它们装进一个包：P1–P4 四个实战项目。", {"bold": True})],
], size=11.6)
closing(s, "会算对、也算得快 —— 剩下的事是把两件事同时装进一个可部署的包。",
        prs, total=TOTAL)

# ------------------------------------------------------------------ 26 附录
s = page(prs)
y0 = title(s, "21 · 附录", "每个数字都能复现，口径在这里",
           "g++ 11.4 -O2 · 2 vCPU Xeon 8457C · L3 195 MB；绑定单核，多轮取最小。")
code(s, M, y0 + 0.04, 6.28, '''# 一条命令,七组实验,约 4 分钟
cd tools/f23_lab && ./run_all.sh

# 单跑某一组
g++ -std=c++17 -O2 pipeline.cpp -o p && taskset -c 0 ./p 200000
g++ -std=c++17 -O2 chase.cpp    -o c && taskset -c 0 ./c
g++ -std=c++17 -O2 -pthread jitter.cpp -o j && taskset -c 0 ./j

# 看向量化有没有发生(GCC 11 要 -O3)
g++ -std=c++17 -O3 -fopt-info-vec-optimized opt.cpp -o x''',
     size=8.6, line_pt=11.6, highlight={2})

text(s, 7.16, y0 + 0.04, 5.52, 0.24, "口径与边界", size=11.0,
     color=P["orange"], bold=True)
body(s, 7.16, y0 + 0.36, 5.52, [
    [("① **一律引用倍率**：2 核共享机器上绝对毫秒有 ±20% 抖动，同一条基准三轮可差两成。", {})],
    [("② **L3 有 195 MB**：工作集小于这个数的「缓存实验」在本机会失效，所以布局实验做到 320 MB。", {})],
    [("③ **未实测的部分**：perf（本机无）、aarch64 交叉编译（无工具链）、PREEMPT_RT / cyclictest、"
      "假共享、PGO、hugepage —— 页内只讲机制，不配数字。", {"color": P["faint"]})],
], size=10.6, gap=7)

table(s, M, y0 + 2.44, 6.28, [2.20, 4.08],
      [["想验证", "最短路径"],
       ["16.4× 流水线", "pipeline.cpp：注释里四个版本各删一次"],
       ["126× 访存", "chase.cpp：把 perm 换成顺序即可"],
       ["0.00 ms 假基准", "opt.cpp dead：把 sink 那行删掉"],
       ["55 µs 地板", "jitter.cpp：换成 PREEMPT_RT 再跑"]],
      size=9.6, row_h=0.42)
closing(s, "数字能复现，结论才站得住 —— 复现不了的，宁可写成「机制」不写成「实测」。",
        prs, total=TOTAL)

prs.save(OUT)
print("saved:", OUT, len(prs.slides.__iter__.__self__._sldIdLst))
