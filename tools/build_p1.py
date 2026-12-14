# -*- coding: utf-8 -*-
"""生成 P1-实战-激光扫描统计器.pptx（14 页）。

四段结构：需求 → 拆解 → 逐步实现（每步可运行）→ 验收清单。
页内所有数字都出自 tools/p1_lab/ 的实测（out/OBSERVED.txt）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *          # noqa: F401,F403
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from decklib import _rgb

prs = new_deck()
TOTAL = 14
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "P1-实战-激光扫描统计器.pptx")
LEC = "实战 P1 · 模块 A 之后 · 14 页"


def box(s, x, y, w, h, txt, sub=None, fill=None, line=None, size=11.0):
    rect(s, x, y, w, h, fill=fill or P["wash"], line=line or P["line2"])
    text(s, x + 0.10, y + 0.07, w - 0.20, 0.24, txt, size=size,
         color=P["ink"], bold=True)
    if sub:
        text(s, x + 0.10, y + 0.32, w - 0.20, h - 0.38, sub, size=9.4, color=P["sub"])


def arrow(s, x, y, w=0.30, h=0.13, color=None):
    text(s, x - 0.04, y - 0.02, 0.36, 0.30, "→", size=17, color=P["faint"],
         bold=True, align=PP_ALIGN.CENTER)


def ob(s, x, y, w, lines, size=9.4, label="实测输出", accent=None):
    """out_block 自动算高度，返回底部 y。"""
    h = 0.40 + len(lines) * size * 1.45 / 72.0
    out_block(s, x, y, w, h, lines, size=size, label=label, accent=accent)
    return y + h


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 6.6, 1.0, "P1 激光扫描统计器", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 6.6, 0.68,
     "4320 个测距值，最后要收敛成三个能拿去做决定的数。",
     size=15.0, color=P["sub"])
items = [
    ("输入是一段日志", "12 帧 × 360 束，带噪声、带掉线、带超出量程的 inf"),
    ("输出是三个数", "最近障碍（多近、在哪个方向）、平均距离、距离直方图"),
    ("工程是多文件的", "头文件 + 实现 + main + CMakeLists，第一次把「库」和「壳」分开"),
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
        ("4320", " 个数", "12 帧 × 360 束，一行一个测距值"),
        ("95.7", "% 有效", "4136 个量得到；剩下 184 个是 0 或 inf"),
        ("0.809", " m", "全段最近障碍，出现在 -91°（正右方）")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.9, 0.62,
         [(big, {"size": 34, "bold": True,
                 "color": P["orange"] if i != 1 else P["green"]}),
          (unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.70, 4.6, 0.24, lab, size=11.0, color=P["sub"])
closing(s, "读日志、算统计、印表格 —— 后面 P4 会把这三个数搬进 ROS2 节点。",
        prs, total=TOTAL)

# ------------------------------------------------------------------ 02 路线
s = page(prs)
y0 = title(s, "00 · 路线", "四段，五步，每步都能跑",
           "每一步结束都有一个可执行文件，能对着屏幕说「它现在能做什么」。")
rows = [
    ("需求", "输入长什么样、输出要哪三个数、验收怎么算过"),
    ("拆解", "三个结构体、四个函数、两个 CMake 目标"),
    ("步骤 1–2", "把 CSV 读进来：处理 inf / NaN / 半行 / 帧号乱序"),
    ("步骤 3–5", "判有效 → 出统计 → 出直方图 → 写回 CSV"),
    ("验收", "12 帧表、汇总、直方图三样都能对上"),
]
y = y0 + 0.24
for i, (t, d) in enumerate(rows, 1):
    text(s, M, y, 0.5, 0.30, f"{i:02d}", size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 2.2, 0.30, t, size=14.5, color=P["ink"], bold=True)
    text(s, M + 2.75, y - 0.01, 9.2, 0.28, d, size=12.0, color=P["sub"])
    if i < len(rows):
        hairline(s, y + 0.56, M, CW, color=P["line2"])
    y += 0.72
quote(s, M, 5.86, CW, 0.66,
      [("全篇只用标准库：没有 ROS、没有第三方依赖。P1 的全部复杂度都在「数据干不干净」上。",
        {"size": 12.5})])
closing(s, "先把数据看清楚，再谈算法。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 需求
s = page(prs)
y0 = title(s, "01 · 需求", "输入是 4320 行文本，输出只要三个数",
           "日志来自一台 2D 激光雷达：10 Hz，每帧 360 束，-180°..179°，量程 0.12..8.00 m。")
yb = ob(s, M, y0 + 0.02, 6.10, [
    "frame,stamp,beam,angle_deg,range_m",
    "0,0.0,0,−180,2.016",
    "0,0.0,1,−179,2.007",
    "...",
    "0,0.0,42,−138,inf        <- 门洞方向，打不到东西",
    "0,0.0,43,−137,0.000      <- 掉线",
    "1,0.1,0,−180,2.019",
], size=9.8, label="扫描日志 data/scan_room.csv（表头 + 节选）")

body(s, M, yb + 0.22, 6.10, [
    [("一帧 360 行、一段 12 帧，共 4320 行。", {"bold": True})],
    [("同一帧的角度是连续的：第 i 束的角度 = angle_min + i × angle_increment ——"
      "所以 CSV 里那一列 angle_deg 其实可以不存，是冗余信息。", {"color": P["sub"]})],
], size=11.6, gap=8)

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "要交的三个数", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.34, 5.3, [
    [("① 最近障碍：多近、在哪个方向", {"bold": True})],
    [("      0.809 m @ −91° —— 扫到柱子了", {"color": P["sub"]})],
    [("② 平均距离：全段 3.239 m", {"bold": True})],
    [("      只统计有效束，否则会被 0 拉低", {"color": P["sub"]})],
    [("③ 距离直方图：16 格，0.5 m 一格", {"bold": True})],
    [("      看分布形状，而不是看均值", {"color": P["sub"]})],
], size=11.4, gap=7)

quote(s, M, 5.86, CW, 0.62,
      [("「无效」有两种：0.0 是掉线或贴脸，inf 是超出量程（门洞方向打不到东西）。"
        "混在一起算平均，结果一定错。", {"size": 12.0})])
closing(s, "需求写清楚，后面每一行代码都有出处。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 拆解
s = page(prs)
y0 = title(s, "02 · 拆解", "三个结构体、四个函数、两个目标",
           "数据流是一条直线：文件 → 结构体 → 统计 → 打印。没有环，没有全局状态。")

bw, bh = 2.35, 0.74
x1, x2 = M, M + 2.85
rows = [
    ("scan_room.csv", "4320 行文本", "load_scan_log()", "解析 + 容错"),
    ("ScanLog", "frames + 量程", "analyze()", "FrameStats"),
    ("FrameStats", "12 帧统计", "histogram()", "16 格分箱"),
]
y = y0 + 0.16
for a, b, c, d in rows:
    box(s, x1, y, bw, bh, a, b)
    arrow(s, x1 + bw + 0.06, y + 0.24)
    box(s, x2, y, bw, bh, c, d)
    y += 0.98
text(s, M, y + 0.06, 5.9, 0.60,
     "左列是数据、右列是函数；每个框都能在文件里指出一行。两个 CMake 目标："
     "scan_core（静态库，装「算」）与 scan_stats（可执行，装「壳」）。",
     size=10.4, color=P["faint"])

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "文件与目标", size=11.0, color=P["orange"], bold=True)
table(s, 7.05, y0 + 0.32, 5.3, [2.15, 3.15],
      [["文件", "内容"],
       ["include/laser_scan.hpp", "三个结构体 + 四个声明"],
       ["src/laser_scan.cpp", "解析、判定、统计、直方图"],
       ["src/main.cpp", "参数、打印、导出"],
       ["CMakeLists.txt", "scan_core 库 + scan_stats 可执行"]],
      size=9.8, row_h=0.40)

body(s, 7.05, y0 + 2.56, 5.3, [
    [("为什么把统计放进静态库？", {"bold": True})],
    [("因为 P4 要把它装到系统里给别的工程用。现在分开，后面就不用重写。", {"color": P["sub"]})],
], size=11.2, gap=6)

quote(s, M, 5.86, CW, 0.58,
      [("头文件里只放声明与结构体，实现全在 .cpp —— 改实现不用重编所有包含它的文件。",
        {"size": 12.0})])
closing(s, "拆解的标准：每个框都能在代码里指出一行。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 步骤1 结构体
s = page(prs)
y0 = title(s, "03 · 步骤 1", "三个结构体，把「一帧」和「一段」分开",
           "字段名照抄 sensor_msgs::msg::LaserScan —— 真机上就是这几个量。")
code(s, M, y0 + 0.02, 6.35, """struct ScanFrame {
  int seq = 0;
  double stamp = 0.0;
  std::vector<float> ranges;   // 360 个测距值，单位 m
};

struct ScanLog {
  float angle_min_deg = -180.0f;
  float angle_increment_deg = 1.0f;
  float range_min = 0.12f;     // 小于它算贴脸
  float range_max = 8.0f;      // 大于它算没回波
  std::vector<ScanFrame> frames;
};

struct FrameStats {            // 一帧的统计结果
  int seq = 0, total = 0, valid = 0;
  int dropped_zero = 0, dropped_far = 0;
  float min_range = 0.0f, min_angle_deg = 0.0f;
  float mean_range = 0.0f;
};""", size=9.2, line_pt=12.0, highlight={15})

text(s, 7.30, y0 + 0.02, 5.05, 0.24, "为什么这样分", size=11.0, color=P["orange"], bold=True)
body(s, 7.30, y0 + 0.34, 5.05, [
    [("**几何参数放 ScanLog**：一段日志里它们不变，一帧一帧重复存是浪费。", {})],
    [("**角度不存**：存 angle_min 和 increment，第 i 束的角度是算出来的。"
      "sensor_msgs 也是这么干的。", {})],
    [("**统计另开结构**：统计是「算出来的东西」，不该混进原始数据里 —— "
      "否则下一帧覆盖时你分不清哪个是量到的。", {})],
], size=11.2, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("ranges 用 float 不用 double：真机消息里就是 float32，1 cm 精度的测距用 double 是浪费内存。",
        {"size": 12.0})])
closing(s, "结构体设计的第一问：哪些字段是「同一段共享」的？", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 步骤2 解析
s = page(prs)
y0 = title(s, "04 · 步骤 2", "解析要能容错：inf、NaN、半行、乱序帧",
           "真机日志不会整齐。解析器的任务不是「读对」，是「读不崩」。")
code(s, M, y0 + 0.02, 6.55, """float parse_range(const std::string& tok) {
  if (tok == "inf" || tok == "+inf")
    return std::numeric_limits<float>::infinity();
  if (tok == "nan") return std::numeric_limits<float>::quiet_NaN();
  return std::stof(tok);
}

while (std::getline(in, line)) {
  if (line.empty()) continue;                  // 空行跳过
  ...                                        // 按逗号切列
  if (cols.size() < 5) continue;               // 半行就丢掉，不崩
  const int seq  = std::stoi(cols[0]);
  const int beam = std::stoi(cols[2]);
  if (seq >= (int)index.size()) index.resize(seq + 1, -1);
  if (index[seq] < 0) { ... }                  // 第一次见这帧就开一条
  f.ranges[beam] = parse_range(cols[4]);
}""", size=9.0, line_pt=11.6, highlight={2, 11, 15})

text(s, 7.45, y0 + 0.02, 4.9, 0.24, "三处容错，各自防一件事", size=11.0, color=P["orange"], bold=True)
body(s, 7.45, y0 + 0.34, 4.9, [
    [("**inf / nan 先认出来**：std::stof(\"inf\") 会抛 invalid_argument，"
      "整段日志在第 43 行就断了。", {})],
    [("**按 beam 号写，不按出现顺序**：乱序或跳帧都不会错位。", {})],
    [("**用 index[seq] 找帧**：日志中间缺一帧时，frames 里不会有空洞。", {})],
], size=11.2, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("这一段的实测：4320 行里读出 12 帧 × 360 束，没有一行被丢掉，也没有一帧是空的。",
        {"size": 12.0})])
closing(s, "解析器的验收标准：拿一份坏日志，它不该崩，只该少读几行。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 步骤3 有效值
s = page(prs)
y0 = title(s, "05 · 步骤 3", "「无效」有两种，判定要写成「同时满足」",
           "0.0 是掉线，inf 是超量程；NaN 会让取反写法全票通过。")
yb = code(s, M, y0 + 0.02, 6.30, """bool is_valid(float r, float range_min, float range_max) {
  // 写成「同时满足」，不是「不满足的取反」
  return std::isfinite(r) && r >= range_min && r <= range_max;
}

for (int i = 0; i < st.total; ++i) {
  const float r = frame.ranges[i];
  if (is_valid(r, log.range_min, log.range_max)) {
    ++st.valid; sum += r;
    if (st.valid == 1 || r < st.min_range) {
      st.min_range = r;
      st.min_angle_deg = log.angle_min_deg + i * log.angle_increment_deg;
    }
  } else if (r == 0.0f) {
    ++st.dropped_zero;         // 掉线 / 贴脸
  } else {
    ++st.dropped_far;          // inf、NaN、超量程
  }
}""", size=9.4, line_pt=12.4, highlight={2, 17})

ob(s, M, yb + 0.18, 6.30, [
    "帧 0: 有效 344  掉线 5  超量程 11",
    "全段: 有效 4136 / 4320 (95.7%)  掉线 35  超量程 149",
], size=9.6, label="实测计数（12 帧合计）")

text(s, 7.20, y0 + 0.02, 5.15, 0.24, "为什么要分开记", size=11.0, color=P["orange"], bold=True)
body(s, 7.20, y0 + 0.34, 5.15, [
    [("**0 和 inf 是两种故障**：0 多半是镜头被挡或掉线，inf 是前方太空（门洞、走廊）。"
      "前者说明传感器脏了，后者说明场景空 —— 处理方式完全不同。", {})],
    [("**NaN 的坑**：!(r >= min && r <= max) 对 NaN 的结果是 !(false) = true，"
      "NaN 会被当成有效值混进平均。", {})],
    [("**计数比百分比有用**：95.7% 是结论，35 / 149 是证据。", {})],
], size=11.2, gap=8)

closing(s, "把「无效」分类，才知道该修传感器还是该换场景。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 步骤4 单帧统计
s = page(prs)
y0 = title(s, "06 · 步骤 4", "最近障碍是个「值 + 方向」，不是单个最小值",
           "只给距离不给角度，等于说「有东西在附近」——没法决策。")
yb = ob(s, M, y0 + 0.02, 6.55, [
    "frame   valid  drop0  dropFar  min_range    @angle  mean_range",
    "0         344      5       11      1.134      -52°       3.174",
    "1         348      1       11      1.076      -50°       3.186",
    "...",
    "10        345      2       13      0.809      -91°       3.283",
    "11        345      1       14      0.809      -93°       3.293",
], size=10.6, label="实测输出（节选，完整 12 行见 out/OBSERVED.txt）")

yb2 = code(s, M, yb + 0.20, 6.55, """if (st.valid == 1 || r < st.min_range) {   // 第一个有效值也要认
  st.min_range = r;
  st.min_angle_deg = log.angle_min_deg + i * log.angle_increment_deg;
}""", size=10.6, line_pt=14.0, highlight={3})

text(s, 7.30, y0 + 0.02, 5.05, 0.24, "读这张表要读出什么", size=11.0, color=P["orange"], bold=True)
body(s, 7.30, y0 + 0.34, 5.05, [
    [("**最近距离一路变小**：1.134 → 0.809 m。机器人沿直线走，正从柱子上方经过。", {})],
    [("**角度一路右转**：−52° → −93°，从右前方转到正右方 —— 这就是「经过」的几何证据。", {})],
    [("**valid 在 341~348 之间抖**：掉线是随机的，一帧掉 1~6 束都正常。", {})],
], size=11.2, gap=8)

quote(s, M, min(5.86, yb2 + 0.55), CW, 0.62,
      [("同一份数据，命令行表格和 P4 的 ROS2 节点算出的数完全一致（344 / 1.134 / −52° / 3.174）——"
        "因为它们调的是同一个函数。", {"size": 12.0})])
closing(s, "统计表要能读出「机器人在动」，不只是「数字在变」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 步骤5 直方图
s = page(prs)
y0 = title(s, "07 · 步骤 5", "直方图比均值诚实：均值 3.24 m，其实一半在 2.5 m 以内",
           "16 格铺 0..8 m，每格 0.5 m；最后一格右闭，不会越界。")
yb = code(s, M, y0 + 0.02, 5.70, """std::vector<int> histogram(const ScanLog& log,
                          int bins, float lo, float hi) {
  std::vector<int> hist(bins, 0);
  const float step = (hi - lo) / bins;
  for (const ScanFrame& f : log.frames)
    for (float r : f.ranges) {
      if (!is_valid(r, log.range_min, log.range_max))
        continue;
      int b = (int)((r - lo) / step);
      if (b < 0) b = 0;
      if (b >= bins) b = bins - 1;   // 最后一格右闭
      ++hist[b];
    }
  return hist;
}""", size=9.2, line_pt=12.2, highlight={13})

text(s, M, yb + 0.24, 5.70, 0.24, "分布形状里藏着场景", size=11.0, color=P["orange"], bold=True)
body(s, M, yb + 0.56, 5.70, [
    [("峰值在 2.5–3.0 m（927 束），2.0–2.5 m 有 695 束 —— 两个峰挤在一起，"
      "正是 8×6 m 房间四面墙在距离轴上的投影。", {})],
    [("均值 3.239 m 把两个峰抹成一个数；直方图能看出「有两面墙、分别在 2.3 m 和 2.8 m」。", {})],
], size=11.0, gap=7)

ob(s, 6.62, y0 + 0.02, 5.72, [
    " 2.0- 2.5 m  ##############################  695",
    " 2.5- 3.0 m  ################################ 927",
    " 3.0- 3.5 m  #####################         481",
    " 3.5- 4.0 m  #############################  669",
    " 5.5- 6.0 m  ###########                    245",
    " 6.5- 7.0 m                                     8",
], size=9.4, label="实测直方图（节选 6 格，共 16 格）")
body(s, 6.62, y0 + 2.60, 5.72, [
    [("自检：16 格合计 = 4136，正好等于有效束数。", {"bold": True})],
    [("直方图如果和 valid 对不上，说明分箱时把无效值算进去了 —— 这是最好用的一条校验。",
      {"color": P["sub"]})],
], size=11.0, gap=6)
closing(s, "分布形状里藏着场景结构，均值里什么都没有。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 步骤6 命令行
s = page(prs)
y0 = title(s, "08 · 步骤 6", "命令行只做三件事：读参数、调库、印表",
           "main.cpp 里没有算法 —— 这一条守住了，P4 才能把算法原样搬走。")
code(s, M, y0 + 0.02, 6.45, """int main(int argc, char** argv) {
  std::string path = argv[1];
  int bins = 16;  std::string out_csv;
  for (int i = 2; i < argc; ++i) {
    const std::string arg = argv[i];
    if (arg == "--bins" && i + 1 < argc) bins = std::stoi(argv[++i]);
    else if (arg == "--csv" && i + 1 < argc) out_csv = argv[++i];
  }
  ScanLog log = laserlab::load_scan_log(path);   // 读
  std::vector<FrameStats> stats;
  for (const auto& f : log.frames)
    stats.push_back(laserlab::analyze(f, log));  // 算
  print_table(stats);                            // 印
  print_histogram(laserlab::histogram(log, bins, 0.0f, log.range_max),
                  0.0f, log.range_max);
  if (!out_csv.empty()) write_csv(out_csv, stats);
  return 0;
}""", size=9.0, line_pt=11.6, highlight={10, 13})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "三个参数，覆盖三种用法", size=11.0, color=P["orange"], bold=True)
table(s, 7.15, y0 + 0.34, 5.2, [1.90, 3.30],
      [["命令", "用途"],
       ["./scan_stats x.csv", "默认 16 格，印表 + 直方图"],
       ["--bins 32", "分箱更细，看双峰"],
       ["--csv out.csv", "逐帧统计落盘，给下一步用"]],
      size=9.6, row_h=0.42)

body(s, 7.15, y0 + 2.34, 5.2, [
    [("**参数解析手写，不上第三方库**：P1 阶段只需要 --key value 这一种形态，"
      "手写十行比引一个依赖更清楚。", {})],
], size=11.2)

quote(s, M, 5.86, CW, 0.62,
      [("main 里只有「读参数 / 调函数 / 打印」三件事 —— 这三件事在 P4 里会原样换成 ROS2 的壳。",
        {"size": 12.0})])
closing(s, "壳可以换，算法不动。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 汇总页
s = page(prs)
y0 = title(s, "09 · 结果", "跑完这一段，手上有什么",
           "12 帧、4320 束、3 个统计量、1 张直方图、1 个 CSV。")
for i, (big, unit, lab, col) in enumerate([
        ("4136", " 束", "有效测距（95.7%）", P["green"]),
        ("0.809", " m", "最近障碍（−91°）", P["orange"]),
        ("3.239", " m", "全段平均距离", P["green"]),
        ("149", " 束", "超量程（门洞方向）", P["orange"])]):
    kpi(s, M + i * 3.12, y0 + 0.22, 2.9, big, unit, lab, color=col, big_size=34)

body(s, M, y0 + 1.60, 6.0, [
    [("三个数分别回答三个问题：", {"bold": True})],
    [("① 最近障碍 → 现在会不会撞；② 平均距离 → 这个房间有多空；"
      "③ 直方图 → 障碍在距离轴上怎么分布。", {"color": P["sub"]})],
], size=11.6, gap=8)
body(s, 6.9, y0 + 1.60, 5.4, [
    [("拿去做决策：", {"bold": True})],
    [("最近障碍 < 0.25 m 就该减速；连续 3 帧掉线 > 20% 就该报警查镜头；"
      "直方图 6–8 m 出现峰说明前方有长走廊。", {"color": P["sub"]})],
], size=11.6, gap=8)

quote(s, M, y0 + 3.06, CW, 0.72,
      [("验收清单（可执行）：① 12 行表逐帧 valid 与 CSV 对得上；② 汇总 4136/4320；"
        "③ 直方图 16 格合计 = 4136；④ 加 --bins 32 能重跑不崩。", {"size": 11.6})])
closing(s, "能被别人复算的数，才敢写进课件。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 三个坑
s = page(prs)
y0 = title(s, "10 · 三个坑", "都在这份数据里出现过",
           "每一条都能在本目录的代码里指出对应的一行。")
pits = [
    ("NaN 会骗过取反写法",
     "if (!(r >= min && r <= max)) 对 NaN 判为 true，于是 NaN 被当成有效值。"
     "改成「同时满足」后，NaN 自然落在 dropped_far 里。"),
    ("角度是算出来的，不是读出来的",
     "CSV 里那列 angle_deg 只是给人看的。代码里只用下标算：angle_min + i * increment，"
     "所以那列写错了也不会有人发现 —— 冗余数据要主动校验。"),
    ("0 和 inf 混在一起，平均就没意义",
     "35 个 0 会让均值掉 0.03 m，149 个 inf 直接让均值变 inf。"
     "分开计数，才有「95.7% 有效」这个能对外说的数。"),
]
y = y0 + 0.26
for i, (t, d) in enumerate(pits, 1):
    rect(s, M, y + 0.06, 0.035, 0.26, fill=P["orange"])
    text(s, M + 0.20, y, 0.6, 0.30, f"{i:02d}", size=11.0, color=P["orange"], bold=True)
    text(s, M + 0.80, y - 0.04, 6.0, 0.30, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.80, y + 0.34, 10.9, 0.60, d, size=11.4, color=P["sub"])
    if i < len(pits):
        hairline(s, y + 1.06, M + 0.80, 10.9, color=P["line2"])
    y += 1.34
closing(s, "坑不在语法里，在「数据的形状」里。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 动手任务
s = page(prs)
y0 = title(s, "11 · 动手", "三个改动，从「能跑」到「有用」",
           "每个改动都能在十分钟内做完，且立刻能看到数字变化。")
tasks = [
    ("加一个 --min-angle 过滤",
     "只统计 [-90°, 90°] 前方的束，看最近障碍和直方图怎么变（应该只剩前方墙面）。"),
    ("把角度约定改成 0..360",
     "改 angle_min=0、increment=1，重跑并对比：min_angle 从 -91° 变成 269°。"),
    ("统计改成「中位数」",
     "把 mean_range 换成对有效值排序取中位数，看它和均值差多少（这份数据差 0.27 m）。"),
]
y = y0 + 0.30
for i, (t, d) in enumerate(tasks, 1):
    text(s, M, y, 0.5, 0.28, f"{i:02d}", size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 6.0, 0.30, t, size=14.0, color=P["ink"], bold=True)
    text(s, M + 0.55, y + 0.32, 10.6, 0.28, d, size=11.4, color=P["sub"])
    if i < len(tasks):
        hairline(s, y + 0.86, M + 0.55, 10.6, color=P["line2"])
    y += 1.10
quote(s, M, 5.86, CW, 0.62,
      [("每个任务都要回答一句：「数字变了多少，为什么」——只改代码不解释，等于没做。",
        {"size": 12.0})])
closing(s, "改一处、跑一次、说清为什么。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 收尾
s = page(prs)
y0 = title(s, "12 · 收尾", "这一讲真正练到的是什么",
           "不是激光，是「把一段脏数据变成可解释的数字」这套动作。")
body(s, M, y0 + 0.16, 5.9, [
    [("**结构体先于算法**：先想清楚一帧、一段、一份统计各有哪些字段，再写循环。", {})],
    [("**容错是需求的一部分**：inf / NaN / 半行 / 乱序，四条都在真实日志里出现过。", {})],
    [("**库与壳分离**：main 里没有算法，P4 才能把它原封不动搬进 ROS2 节点。", {})],
], size=12.0, gap=12)
body(s, 6.8, y0 + 0.16, 5.5, [
    [("**下一步**：", {"bold": True})],
    [("P2 会把「一帧的统计」升级成「一段时间的轨迹」，引入类、运算符重载、"
      "智能指针和多态；P4 会把这里的库装到系统里，再用 ament_cmake 包成节点。", {})],
], size=12.0, gap=8)
quote(s, M, y0 + 2.72, CW, 0.70,
      [("交作业前自查三句：CSV 缺一行会不会崩？NaN 会不会混进平均？"
        "换个 angle_min 结果对不对？", {"size": 12.2})])
out_block(s, M, 5.4, CW, 0.78, [
    '$ cd tools/p1_lab && cmake -S . -B build && cmake --build build',
    '$ ./build/scan_stats data/scan_room.csv --csv out/stats.csv',
], size=8.6, label='跑一遍（tools/p1_lab）', accent=P["green"])
closing(s, "P1 结束：你已经有一个能对着真机日志说话的统计器。", prs, total=TOTAL)


NOTES = ['开场先给结论：这一段日志有 4320 个测距值，最后要收敛成三个能拿去做决定的数——最近障碍、平均距离、距离直方图。这一讲不写算法，写的是把脏数据变成可信数字的全过程。', '五步走，每一步结束都有一个能跑的可执行文件。强调这不是先讲完理论再动手，而是每一步都能对着屏幕说清楚它现在能做什么。', '先看输入：CSV 五列，一帧 360 行，一段 12 帧。指出 angle_deg 那一列是冗余的——同一帧的角度连续，可以用 angle_min + i × increment 算出来。再看两个坑：inf 是门洞方向，0.000 是掉线。最后落到三个交付物。', '三个结构体、四个函数、两个 CMake 目标。数据流是一条直线，没有环、没有全局状态。重点讲 scan_core 和 scan_stats 的分工：库装「算」，壳装「打印」——这个边界在 P4 会原样搬走。', '先定数据形状。ScanFrame 是一帧，ScanLog 是一段，FrameStats 是算出来的结果。三个结构体各管一层。问一句：哪些字段是一段共享的？哪些是每帧都变的？', '解析器的任务不是读对，是读不崩。三处容错：inf/nan 先认出来（否则 stof 直接抛异常）、按 beam 号写（乱序不错位）、用 index[seq] 找帧（缺帧不留空洞）。', '无效有两种：0 是掉线或贴脸，inf 是超量程。判定写成「同时满足」，不要写成取反——NaN 会让取反写法全票通过。计数要分开记，因为两种故障的处理方式完全不同。', '最近障碍是「值 + 方向」。表里能看到 1.134 一路降到 0.809，角度从 -52° 转到 -93°——这不是数字在变，是机器人在从柱子旁边经过。最后一句：命令行和 P4 的节点算出同一组数，因为调的是同一个函数。', '直方图比均值诚实。均值 3.239 把两个峰抹平了；直方图能看出 2.0–2.5 和 2.5–3.0 两个峰，那是房间两面墙在距离轴上的投影。自检：16 格合计必须等于有效束数 4136。', 'main 里只有三件事：读参数、调库、印表，没有算法。三个参数对应三种用法。强调壳可以换、算法不动——这就是 P4 能复用的原因。', '收一下手上的东西：12 帧、4320 束、4136 个有效、最近 0.809、平均 3.239、一张直方图、一个 CSV。然后讲这些数能拿去做决策，以及可执行的验收清单。', '三个坑都在数据里：NaN 骗过取反写法；角度是算出来的不是读出来的；0 和 inf 混在一起平均就没意义。共同点：都能跑通，只是结果不对。', '三个十分钟能做完的改动：加角度过滤、把角度约定改成 0..360、把均值换成中位数。要求每改一处都跑一次，并说清数字为什么变。', '这一讲练的不是激光，是把脏数据变成可解释数字的动作。结构体先于算法、容错是需求、库壳分离。下一讲 P2 会把这套动作升级成一段时间的轨迹。']
for _slide, _note in zip(prs.slides, NOTES):
    _slide.notes_slide.notes_text_frame.text = _note

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
