# -*- coding: utf-8 -*-
"""生成 P3-实战-栅格A星寻路工具.pptx（16 页）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *          # noqa: F401,F403
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

prs = new_deck()
TOTAL = 16
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "P3-实战-栅格A星寻路工具.pptx")
LEC = "实战 P3 · 模块 C 之后 · 16 页"


def box(s, x, y, w, h, txt, sub=None, fill=None, line=None, size=11.0):
    rect(s, x, y, w, h, fill=fill or P["wash"], line=line or P["line2"])
    text(s, x + 0.10, y + 0.07, w - 0.20, 0.24, txt, size=size,
         color=P["ink"], bold=True)
    if sub:
        text(s, x + 0.10, y + 0.32, w - 0.20, h - 0.38, sub, size=9.4, color=P["sub"])


def arrow(s, x, y):
    text(s, x - 0.04, y - 0.02, 0.36, 0.30, "→", size=17, color=P["faint"],
         bold=True, align=PP_ALIGN.CENTER)


def ob(s, x, y, w, lines, size=9.4, label="实测输出", accent=None):
    h = 0.40 + len(lines) * size * 1.45 / 72.0
    out_block(s, x, y, w, h, lines, size=size, label=label, accent=accent)
    return y + h


def mono(s, x, y, lines, size=12.0, color=None, w=1.66):
    """等宽字符块：不加底、不标行号，用来画 ASCII 地图。"""
    h = len(lines) * size * 1.44 / 72.0 + 0.04
    paras(s, x, y, w, h,
          [([(ln, {"font": MONO, "size": size, "color": color or P["ink"]})],
            {"space_after": 0, "line_spacing": 1.20}) for ln in lines], gap=0)
    return y + h


FRAME40 = """####################
#Sx*oo....#........#
#xxx**o...#........#
#*xx**oo..#...###..#
#o**xx*oo.#...###..#
#o**xxx*oo#...###..#
#oo###xx**#........#
#..###*xx*#........#
#..###****#........#
#.....o***#........#
#.....ooo*#........#
#.......oo#........#
#...........########
#..................#
#..................#
#.....#............#
#......#...........#
#.......#..........#
#........#........G#
####################""".split("\n")

FRAME80 = """####################
#Sxxxxoo..#........#
#xxxxx*oo.#........#
#xxxxxxxoo#...###..#
#xxxxxxxxo#...###..#
#xxxxxxxxx#...###..#
#o*###xxxx#........#
#oo###xxxx#........#
#..###xxxx#........#
#....oxxxx#........#
#....ooxxx#........#
#.....ooxx#o.......#
#......oox**########
#.......oo****oo...#
#........oo****oo..#
#.....#...oo****oo.#
#......#...oo****oo#
#.......#...ooo***o#
#........#....oo*oG#
####################""".split("\n")

# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 6.6, 1.0, "P3 栅格 A* 寻路工具", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 6.6, 0.68,
     "400 个格子，82 次扩展，找到一条 22 步的路 —— 而且能看见它怎么找的。",
     size=14.5, color=P["sub"])
items = [
    ("三个容器各管一件事", "priority_queue 排序、unordered_map 存 g、RingBuffer 记最近"),
    ("启发式决定扩展多少", "八邻域 82 次扩展，四邻域 109 次 —— 路径还更长"),
    ("过程要能打印", "每 40 次扩展拍一张 ASCII 快照，看得见「搜过哪里」"),
]
y = 4.34
for t, d in items:
    rect(s, M, y + 0.03, 0.035, 0.20, fill=P["orange"])
    text(s, M + 0.18, y - 0.02, 5.2, 0.26, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.18, y + 0.26, 5.6, 0.24, d, size=11.5, color=P["sub"])
    y += 0.62

kx = 7.55
rect(s, kx, 1.55, 0.012, 4.9, fill=P["line"])
for i, (big, unit, lab) in enumerate([
        ("82", " / 400", "八邻域扩展的节点数（占全图 20%）"),
        ("26.38", " 步", "路径长度（对角 √2，直行 1）"),
        ("164", " 次入队", "其中 10 条是旧条目，出队时被丢掉")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.8, 0.62,
         [(big, {"size": 32, "bold": True,
                 "color": P["orange"] if i == 0 else P["green"]}),
          (unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.70, 4.6, 0.24, lab, size=10.8, color=P["sub"])
closing(s, "搜索算法的教学难点是「看不见」—— 这一讲把它打成图。", prs, total=TOTAL)

# ------------------------------------------------------------------ 02 路线
s = page(prs)
y0 = title(s, "00 · 路线", "四段，七步，最后能看到搜索过程",
           "数据结构（C12/C13）在这里全部落地：队列、哈希、环形缓冲各用一次。")
rows = [
    ("需求", "20×20 文本地图 → 路径 + 扩展数 + 搜索过程"),
    ("拆解", "Grid / RingBuffer / A* / main，拆成库 + 可执行"),
    ("步骤 1–2", "读地图、判越界；环形缓冲存最近 24 个扩展"),
    ("步骤 3–4", "小顶堆、A* 主循环（g/f、closed、旧条目）"),
    ("步骤 5–6", "八邻域 octile、不许切墙角、回溯路径"),
    ("步骤 7", "ASCII 快照 + 四/八邻域对比表"),
    ("验收", "路径能走通、扩展数对得上、过程图能解释"),
]
y = y0 + 0.14
for i, (t, d) in enumerate(rows, 1):
    text(s, M, y, 0.5, 0.28, f"{i:02d}", size=10.5, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 2.2, 0.30, t, size=13.0, color=P["ink"], bold=True)
    text(s, M + 2.75, y - 0.01, 9.2, 0.26, d, size=11.4, color=P["sub"])
    if i < len(rows):
        hairline(s, y + 0.46, M, CW, color=P["line2"])
    y += 0.58
quote(s, M, 5.86, CW, 0.62,
      [("和 P1/P2 的区别：这次的结果不是一张表，是一条路径 —— 所以「过程」本身要能被看见。",
        {"size": 12.0})])
closing(s, "能打印过程，才能 debug 过程。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 需求
s = page(prs)
y0 = title(s, "01 · 需求", "输入是一张 20×20 的文本地图，输出是一条路径",
           "地图用四个字符：# 墙、. 空地、S 起点、G 终点。")
yb = ob(s, M, y0 + 0.02, 6.05, [
    "####################",
    "#S........#........#",
    "#.........#........#",
    "#.........#...###..#",
    "#.........#...###..#",
    "#.........#...###..#",
    "#..###....#........#",
    "#..###....#........#",
    "#.........#........#",
    "#...........#......#",
], size=9.2, label="maps/room20.txt（节选前 10 行，共 20 行）")

body(s, M, yb + 0.20, 6.05, [
    [("地图里有两道墙：竖墙挡在 x=10，横墙横在 y=12 —— 起点在左上，终点在右下，"
      "必须绕行。", {"color": P["sub"]})],
], size=11.0)

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "要交的三样东西", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.34, 5.3, [
    [("① 一条路径 + 长度", {"bold": True})],
    [("      22 步、26.38 —— 对角记 √2", {"color": P["sub"]})],
    [("② 一份搜索统计", {"bold": True})],
    [("      扩展数、入队数、旧条目数、峰值 open", {"color": P["sub"]})],
    [("③ 搜索过程的快照", {"bold": True})],
    [("      每 N 次扩展一张 ASCII 图", {"color": P["sub"]})],
], size=11.2, gap=6)

quote(s, M, 5.86, CW, 0.62,
      [("验收标准是可算的：路径每个相邻点必须八邻域连通、不穿墙；扩展数必须与快照里 x 的个数一致。",
        {"size": 11.8})])
closing(s, "先定义「怎么算对」，再谈怎么搜。", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 拆解
s = page(prs)
y0 = title(s, "02 · 拆解", "三个容器 + 一个循环，拆成库和壳",
           "Grid 管地图，RingBuffer 管记录，astar.cpp 管搜索，main 只管打印。")
bw, bh = 2.35, 0.74
x1, x2 = M, M + 2.85
rows = [
    ("room20.txt", "20 行文本", "Grid::load()", "→ 宽度/起点/终点"),
    ("Grid", "passable(x,y)", "plan()", "→ PlanResult"),
    ("PlanResult", "路径 + 统计 + 快照", "main", "打印 / 导出"),
]
y = y0 + 0.16
for a, b, c, d in rows:
    box(s, x1, y, bw, bh, a, b)
    arrow(s, x1 + bw + 0.06, y + 0.24)
    box(s, x2, y, bw, bh, c, d)
    y += 0.98
text(s, M, y + 0.06, 5.9, 0.60,
     "库（grid_core）里没有一行 printf，壳（astar）里没有一行算法 —— P4 会用同样的办法把库装出去。",
     size=10.4, color=P["faint"])

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "文件与职责", size=11.0, color=P["orange"], bold=True)
table(s, 7.05, y0 + 0.32, 5.3, [2.30, 3.00],
      [["文件", "职责"],
       ["include/grid.hpp", "Grid、Point"],
       ["include/ring_buffer.hpp", "RingBuffer<T, N> 模板"],
       ["include/astar.hpp", "PlanResult、plan()"],
       ["src/astar.cpp", "A* 主体 + 快照"],
       ["src/main.cpp", "参数、表格、打印快照"]],
      size=9.6, row_h=0.40)

body(s, 7.05, y0 + 2.62, 5.3, [
    [("为什么拆库？", {"bold": True})],
    [("因为「搜索」和「打印」的改动频率完全不同：改地图格式只动 grid.cpp，改输出格式只动 main。",
      {"color": P["sub"]})],
], size=10.8, gap=6)

quote(s, M, 5.86, CW, 0.58,
      [("P1 拆库是为了复用，P3 拆库是为了「改一处不牵连另一处」—— 两个理由都成立。",
        {"size": 12.0})])
closing(s, "库和壳的边界：能不能不打印就完成任务？", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 步骤1 Grid
s = page(prs)
y0 = title(s, "03 · 步骤 1", "地图解析只做两件事：读进来、回答「能不能走」",
           "越界、空格、行宽不一致都在这里拦掉，A* 就不用再操心。")
yb = code(s, M, y0 + 0.02, 6.20, """Grid Grid::load(const std::string& path) {
  std::ifstream in(path);
  if (!in) throw std::runtime_error("打不开地图: " + path);
  Grid g;  std::string line;
  while (std::getline(in, line)) {
    if (g.width_ == 0) g.width_ = (int)line.size();
    if ((int)line.size() != g.width_)
      throw std::runtime_error("第 N 行宽度不一致");
    for (int x = 0; x < g.width_; ++x) {
      const char c = line[x];
      if (c == 'S') g.start_ = {x, g.height_};
      if (c == 'G') g.goal_  = {x, g.height_};
      g.cells_.push_back(c);
    }
    ++g.height_;
  }
  return g;
}

bool Grid::passable(int x, int y) const {
  if (x < 0 || y < 0 || x >= width_ || y >= height_) return false;
  return cells_[(size_t)y * width_ + x] != '#';
}""", size=9.4, line_pt=12.2, highlight={24})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "两个设计决定", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**一维数组存二维格子**：idx = y * width + x。缓存连续，"
      "而且「一个格子」就退化成一个 int，可以直接当哈希表的键。", {})],
    [("**passable 自己判越界**：调用方不用写 if，A* 里那八个邻居循环因此干净得多。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("把「越界」这件事收进最底层的函数里，是这类工具最好用的一个习惯。",
        {"size": 12.0})])
closing(s, "边界检查放在最底层，上层就敢写短代码。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 步骤2 RingBuffer
s = page(prs)
y0 = title(s, "04 · 步骤 2", "环形缓冲：容量固定，满了就挤掉最老的",
           "A* 里当「飞行记录仪」：只留最近 24 个扩展过的节点，用来画热区。")
yb = code(s, M, y0 + 0.02, 6.20, """template <class T, std::size_t N>
class RingBuffer {
 public:
  void push(const T& v) {
    if (buf_.size() < N) {
      buf_.push_back(v);
    } else {
      buf_[head_] = v;
      head_ = (head_ + 1) % N;      // 覆盖最老的那个
    }
    ++count_;
  }
  std::size_t size() const { return buf_.size(); }

  // 按「从旧到新」的顺序取第 i 个
  const T& operator[](std::size_t i) const {
    if (buf_.size() < N) return buf_[i];
    return buf_[(head_ + i) % N];
  }
 private:
  std::vector<T> buf_;  std::size_t head_ = 0, count_ = 0;
};""", size=9.6, line_pt=12.4, highlight={6, 16})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "为什么不用 vector 一直 push", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**内存有上限**：一万次扩展就存一万个节点，跑大图会吃掉几百 MB —— 而我们只要「最近几个」。", {})],
    [("**不用分配**：容量固定，push 不触发扩容，实时性可预测。", {})],
    [("**下标要绕回来**：operator[] 里 (head_ + i) % N 就是环形缓冲的全部秘密。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("「最近 N 个」是传感器、日志、搜索里反复出现的需求 —— 环形缓冲是它的标准答案。",
        {"size": 12.0})])
closing(s, "固定容量的容器，是实时系统的默认选择。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 步骤3 优先队列
s = page(prs)
y0 = title(s, "05 · 步骤 3", "std::priority_queue 默认是大顶堆，要用小顶堆得给仿函数",
           "f 小的先出 —— 这是 A* 的全部「聪明」所在。")
yb = code(s, M, y0 + 0.02, 6.20, """struct Node {
  int idx;
  double g;   // 从起点走到这里的已知代价
  double f;   // f = g + h，优先队列按它排序
};

// 仿函数：priority_queue 默认是大顶堆，这里要小顶堆
struct GreaterF {
  bool operator()(const Node& a, const Node& b) const {
    return a.f > b.f;      // 注意方向：大于号才是小顶堆
  }
};

std::priority_queue<Node, std::vector<Node>, GreaterF> open;
open.push({s_idx, 0.0, heuristic(s)});
while (!open.empty()) {
  const Node cur = open.top();  open.pop();
  ...
}""", size=9.6, line_pt=12.4, highlight={9})

body(s, M, yb + 0.24, 6.20, [
    [("第三个模板参数是「比较器」：默认 std::less 给出大顶堆，写 std::greater 或自己的仿函数才是小顶堆。", {})],
], size=11.0)

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "一个常见错误", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**比较器写反**：写成 a.f < b.f，出来的还是大顶堆，A* 退化成「先扩最远的」——"
      "结果是扩展数暴涨、路径还可能不是最短 —— 不会报错。", {})],
    [("**没有更新接口**：priority_queue 不能改堆里的元素，所以「同一格更优的 g」只能再 push 一条，"
      "旧条目出队时用 closed 丢掉。", {})],
], size=11.0, gap=8)

closing(s, "数据结构的行为，藏在它的模板参数里。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 步骤4 主循环
s = page(prs)
y0 = title(s, "06 · 步骤 4", "A* 主循环：出队、判旧、判终、扩展邻居",
           "四件事，顺序不能乱 —— 尤其「判旧」必须在「判终」之前。")
yb = code(s, M, y0 + 0.02, 6.30, """while (!open.empty()) {
  const Node cur = open.top();  open.pop();
  if (closed[cur.idx]) { ++res.skipped; continue; }   // 旧条目
  closed[cur.idx] = 1;
  recent.push(cur.idx);                               // 环形缓冲
  ++res.expanded;

  const Point p = grid.to_point(cur.idx);
  if (p == g) { /* 回溯路径，break */ }

  for (int d = 0; d < n_dirs; ++d) {
    const int nx = p.x + dx8[d], ny = p.y + dy8[d];
    if (!grid.passable(nx, ny)) continue;
    const int n_idx = grid.index(nx, ny);
    if (closed[n_idx]) continue;
    const double ng = cur.g + (d >= 4 ? kDiag : 1.0);
    auto it = g_score.find(n_idx);
    if (it != g_score.end() && it->second <= ng) continue;
    g_score[n_idx] = ng;  parent[n_idx] = cur.idx;
    open.push({n_idx, ng, ng + heuristic({nx, ny})});
  }
}""", size=9.6, line_pt=12.4, highlight={3, 5})

text(s, 7.25, y0 + 0.02, 5.1, 0.24, "两个「必须先做」", size=11.0, color=P["orange"], bold=True)
body(s, 7.25, y0 + 0.34, 5.1, [
    [("**先判旧再判终**：终点也可能先以较差的 g 入队，若先判终就会拿着差路径提前结束。", {})],
    [("**先判 closed 再查 g**：已经确定的格子不该再被改写。", {})],
    [("**比较用 <= 而不是 <**：等于时也跳过，避免同一格被反复压入（本图 10 条旧条目就是这么来的）。", {})],
], size=10.8, gap=8)

closing(s, "主循环的四个判断，顺序就是正确性。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 步骤5 邻域
s = page(prs)
y0 = title(s, "07 · 步骤 5", "八邻域用 octile，四邻域用曼哈顿；斜着走不许切墙角",
           "启发式必须「不会高估」，否则 A* 会走出一条不最短的路。")
yb = code(s, M, y0 + 0.02, 6.20, """auto heuristic = [&](const Point& p) {
  const double dx = std::fabs(p.x - g.x);
  const double dy = std::fabs(p.y - g.y);
  if (four_connected) return dx + dy;                 // 四邻域：曼哈顿
  return (dx + dy) + (kDiag - 2.0) * std::min(dx, dy); // 八邻域：octile
};

for (int d = 0; d < n_dirs; ++d) {
  const int nx = p.x + dx8[d], ny = p.y + dy8[d];
  if (!grid.passable(nx, ny)) continue;
  const bool diag = (d >= 4);
  if (diag && !(grid.passable(p.x + dx8[d], p.y) &&
                grid.passable(p.x, p.y + dy8[d]))) {
    continue;                 // 斜着不许「切墙角」
  }
  ...
}""", size=9.6, line_pt=12.4, highlight={4, 12})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "两个「必须」", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**启发式不能高估**：曼哈顿对八邻域是高估（斜走被算成两格），会破坏最优性。", {})],
    [("**不能切墙角**：只检查目标格，路径会从两堵墙的缝里穿过去 —— 机器人过不去，图上看不出来。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("启发式选对了，A* 才叫 A*：本图八邻域 82 次扩展，四邻域 109 次 —— 差的就是这个函数。",
        {"size": 12.0})])
closing(s, "搜索快不快，看启发式；对不对，看可采纳性。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 步骤6 回溯
s = page(prs)
y0 = title(s, "08 · 步骤 6", "回溯靠 parent 表，统计靠三个计数器",
           "parent 用 unordered_map 而不是数组：只有走过的格子才有父节点。")
yb = code(s, M, y0 + 0.02, 6.20, """if (p == g) {
  res.found = true;
  int at = cur.idx;
  while (true) {
    res.path.push_back(grid.to_point(at));
    auto it = parent.find(at);
    if (it == parent.end()) break;     // 到起点了
    at = it->second;
  }
  std::reverse(res.path.begin(), res.path.end());
  res.cost = g_score[cur.idx];
  break;
}""", size=10.2, line_pt=13.0, highlight={6})

body(s, M, yb + 0.24, 6.20, [
    [("统计三个计数器：expanded（真正扩展）、pushed（入队次数）、skipped（旧条目），"
      "再加一个 max_open（峰值）。", {})],
], size=11.0)

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "为什么 path 要 reverse", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("从终点沿 parent 往回走，得到的是「终点→起点」；reverse 之后才是「起点→终点」。", {})],
    [("用 unordered_map 的代价：查找 O(1) 但常数大；好处是只存走过的格子，不用开 400 个元素的数组。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("路径正确性最好验证：打印坐标，人眼扫一遍 —— 相邻两点必须只差 −1/0/+1，且都不是墙。",
        {"size": 12.0})])
closing(s, "回溯是一段十行代码，但错了整条路都错。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 ASCII 快照
s = page(prs)
y0 = title(s, "09 · 步骤 7", "把搜索过程打成 ASCII：看得见 frontier 怎么爬",
           "图例：# 墙 · . 空地 · o 开放集 · x 已扩展 · * 最近 24 个 · S/G 起终点。")
text(s, M, y0 + 0.02, 2.0, 0.22, "扩展 40 个节点", size=10.0, color=P["orange"], bold=True)
mono(s, M, y0 + 0.26, FRAME40, size=9.6)
text(s, M + 1.78, y0 + 0.02, 2.0, 0.22, "扩展 80 个节点", size=10.0, color=P["orange"], bold=True)
mono(s, M + 1.78, y0 + 0.26, FRAME80, size=9.6)

text(s, 4.45, y0 + 0.04, 7.8, 0.24, "这两张图能读出什么", size=11.0, color=P["orange"], bold=True)
body(s, 4.45, y0 + 0.36, 7.8, [
    [("**o 是 frontier**：已经发现但还没扩展的格子，永远贴在 x 的外缘。", {})],
    [("**x 连成一条带**：A* 不是「四面八方铺开」，它被启发式拉着往右下角走。", {})],
    [("**星号（*）是最近 24 个**：环形缓冲只记最近，所以热区一直跟着当前扩展点移动。", {})],
    [("**第 80 张里右下角出现 o**：墙绕过去之后，开放集重新在终点附近展开。", {})],
], size=10.8, gap=8)
body(s, 4.45, y0 + 2.62, 7.8, [
    [("这也是为什么要有「过程」：只看结果 22 步，看不出算法是不是走了弯路；"
      "看这两张图就知道它一直朝着终点在推进。", {"color": P["sub"]})],
], size=10.8)
closing(s, "搜索过程可打印，是这类算法能被讲清楚的前提。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 对比表
s = page(prs)
y0 = title(s, "10 · 实测", "八邻域 vs 四邻域：少扩展 27 次，路径短 7.6 步",
           "同一张地图、同一个 A*，只换邻域与启发式。")
ob(s, M, y0 + 0.04, CW, [
    "邻域   路径长 步数 扩展节点   入队 旧条目 峰值open",
    "八邻域     26.38     22        82      164       10        75",
    "四邻域     34.00     35       109      163        0        55",
], size=10.6, label="实测输出（tools/p3_lab/out/OBSERVED.txt）")

body(s, M, y0 + 1.42, 6.0, [
    [("路径长：26.38 vs 34.00（−22%）；步数：22 vs 35；扩展：82 vs 109（−25%）。", {"bold": True})],
    [("八邻域斜着走，少走 13 步；启发式更紧（octile 比曼哈顿更接近真实代价），所以扩展也更少。",
      {"color": P["sub"]})],
], size=11.2, gap=8)
body(s, 6.85, y0 + 1.42, 5.5, [
    [("一个反直觉的点：", {"bold": True})],
    [("四邻域的旧条目是 0 —— 因为它的邻居代价全相等，第一次发现就是最优，不会被覆盖。"
      "八邻域有 √2 和 1 两种代价，才会出现「先差后好」。", {"color": P["sub"]})],
], size=11.2, gap=8)

quote(s, M, y0 + 3.00, CW, 0.66,
      [("邻域越多，路越短、搜索越省，但实现里就多出「切墙角」和「重复入队」两件事要处理。",
        {"size": 12.0})])
closing(s, "算法选型从来不是「越强越好」，是「多出来的复杂度值不值」。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 观察
s = page(prs)
y0 = title(s, "11 · 观察", "82 / 400 = 20%：A* 只看了五分之一的格子",
           "如果换成 Dijkstra（h=0），会接近铺满 —— 这就是启发式的价值。")
for i, (big, unit, lab, col) in enumerate([
        ("20", "%", "扩展占比：82 / 400 格", P["green"]),
        ("75", " 个", "峰值 open：同时挂着的待扩展节点", P["orange"]),
        ("10", " 条", "旧条目：被 closed 挡掉的重复入队", P["green"])]):
    kpi(s, M + i * 4.1, y0 + 0.16, 3.8, big, unit, lab, color=col, big_size=34)

body(s, M, y0 + 1.56, 6.0, [
    [("峰值 open 75 说明什么：", {"bold": True})],
    [("搜索是「一带」而不是「一条线」—— 前沿有宽度。宽度取决于启发式的松紧：越松越宽、越费内存。",
      {"color": P["sub"]})],
], size=11.4, gap=8)
body(s, 6.85, y0 + 1.56, 5.5, [
    [("旧条目 10 条说明什么：", {"bold": True})],
    [("同一格会被多次压入。没有 closed 判断，这 10 条会被重复扩展，扩展数会虚高。",
      {"color": P["sub"]})],
], size=11.4, gap=8)

quote(s, M, y0 + 3.00, CW, 0.66,
      [("把这三个数和图对上：x 的个数 = expanded，o 的个数 ≈ open 大小，* 的个数 = 24（环形缓冲容量）。",
        {"size": 11.8})])
closing(s, "统计不是附加分，它是验证「图没画错」的另一种方式。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 三个坑
s = page(prs)
y0 = title(s, "12 · 三个坑", "都在这份实现里踩过",
           "每一条都能在 astar.cpp 里指出对应的一行。")
pits = [
    ("比较器方向写反，A* 变「最远优先」",
     "priority_queue 默认大顶堆，GreaterF 里必须是 a.f > b.f 才是小顶堆。写反了不会报错，"
     "只会得到一条很长的路，扩展数还可能暴涨。"),
    ("先判终点再判旧条目，会拿差路径提前收工",
     "终点可能以较差的 g 先入队。必须先 closed 判旧，再判 p == g —— 顺序换了，最优性就没了。"),
    ("斜走不查两个正交邻格，路径穿墙",
     "只检查目标格 passable，路径会从两堵墙的缝里斜穿过去。图上看着通，机器人过不去。"),
]
y = y0 + 0.26
for i, (t, d) in enumerate(pits, 1):
    rect(s, M, y + 0.06, 0.035, 0.26, fill=P["orange"])
    text(s, M + 0.20, y, 0.6, 0.30, f"{i:02d}", size=11.0, color=P["orange"], bold=True)
    text(s, M + 0.80, y - 0.04, 9.0, 0.30, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.80, y + 0.34, 10.9, 0.60, d, size=11.4, color=P["sub"])
    if i < len(pits):
        hairline(s, y + 1.06, M + 0.80, 10.9, color=P["line2"])
    y += 1.34
closing(s, "三个坑的共同点：都能跑通，只是结果不对。", prs, total=TOTAL)

# ------------------------------------------------------------------ 15 动手
s = page(prs)
y0 = title(s, "13 · 动手", "四个改动，把 A* 的「性格」摸出来",
           "每个改动都改一个数，然后看表里哪一列变了。")
tasks = [
    ("把启发式改成 h=0（Dijkstra）", "扩展数会从 82 涨到接近全图 —— 亲眼看一次「没有启发式」是什么样。"),
    ("把启发式乘 1.5（加权 A*）", "扩展数掉下来、路径变长一点 —— 这就是「快而不最优」的旋钮。"),
    ("地图上再加一堵墙", "看路径和扩展数怎么变；顺便验证「找不到路径」时程序不崩。"),
    ("把快照频率改成 --every 10", "看清 frontier 的推进速度；也顺便量一下打印本身花多少时间。"),
]
y = y0 + 0.24
for i, (t, d) in enumerate(tasks, 1):
    text(s, M, y, 0.5, 0.28, f"{i:02d}", size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 6.5, 0.30, t, size=13.5, color=P["ink"], bold=True)
    text(s, M + 0.55, y + 0.30, 10.6, 0.28, d, size=11.4, color=P["sub"])
    if i < len(tasks):
        hairline(s, y + 0.80, M + 0.55, 10.6, color=P["line2"])
    y += 0.96
quote(s, M, 5.86, CW, 0.60,
      [("每个改动都要在表里落一列：扩展数变了多少、路径长了多少 —— 只改不量，等于没做。",
        {"size": 12.0})])
closing(s, "把参数推到极端，算法才现原形。", prs, total=TOTAL)

# ------------------------------------------------------------------ 16 收尾
s = page(prs)
y0 = title(s, "14 · 收尾", "这一讲练到的三件事",
           "容器、启发式、可视化 —— 三样都在一个 20×20 的地图上。")
body(s, M, y0 + 0.14, 5.9, [
    [("**三个容器各有分工**：priority_queue 排序、unordered_map 存 g、RingBuffer 记最近。", {})],
    [("**启发式决定效率**：octile 比曼哈顿紧，八邻域 82 次扩展 vs 四邻域 109 次。", {})],
    [("**过程可视化是调试手段**：ASCII 快照让「搜过哪里」变成可检查的东西。", {})],
], size=11.8, gap=12)
body(s, 6.85, y0 + 0.14, 5.5, [
    [("**下一步**：", {"bold": True})],
    [("P4 把 P1/P2 的库装到系统里给别的工程用，再包成 ament_cmake 功能包 ——"
      "P3 的 grid_core 也是同样的结构，可以照着做。", {})],
], size=11.8, gap=8)
quote(s, M, y0 + 2.66, CW, 0.70,
      [("自查三句：路径相邻点差几格？扩展数对得上图里的 x 吗？把 h 乘 1.5 路径为什么会变长？",
        {"size": 12.0})])
out_block(s, M, 5.52, CW, 0.78, [
    '$ cd tools/p3_lab && cmake -S . -B build && cmake --build build',
    '$ ./build/astar maps/room20.txt --every 40',
], size=8.6, label='跑一遍（tools/p3_lab）', accent=P["green"])
closing(s, "P3 结束：你已经有一个能「看见自己怎么想」的寻路工具。", prs, total=TOTAL)


NOTES = ['400 个格子、82 次扩展、22 步路。三个数字先立住：82/400 是 20%，路径 26.38，入队 164 条里 10 条是旧条目。', '七步，最后能看到搜索过程。和 P1/P2 的区别：这次的结果不是一张表，是一条路径，所以「过程」本身要能被看见。', '20×20 文本地图，四个字符。两道墙：竖墙在 x=10，横墙在 y=12。要交三样：路径、统计、快照。验收标准是可算的：相邻点八邻域连通、不穿墙、扩展数等于图里 x 的个数。', 'Grid 管地图，RingBuffer 管记录，astar.cpp 管搜索，main 只管打印。库和壳的边界：能不能不打印就完成任务？', '地图解析只做两件事：读进来、回答能不能走。两个设计决定：一维数组存二维格子，idx = y * width + x；passable 自己判越界，上层就敢写短代码。', '环形缓冲容量固定，满了挤掉最老的。A* 里当飞行记录仪，只留最近 24 个扩展过的节点。下标绕回来那一下 (head_ + i) % N 就是全部秘密。', 'priority_queue 默认大顶堆，要小顶堆得给仿函数。比较器写反不报错，只是 A* 变成先扩最远的。它没有更新接口，所以同一格更优的 g 只能再 push 一条。', '主循环四件事：出队、判旧、判终、扩展。顺序不能乱，尤其判旧必须在判终之前。比较用 <= 而不是 <，等于时也跳过。', '八邻域用 octile，四邻域用曼哈顿。启发式不能高估，否则破坏最优性。斜着走不许切墙角：两个正交邻格都要能走。', '回溯靠 parent 表，统计靠三个计数器。parent 用 unordered_map，只存走过的格子。path 要 reverse。路径正确性最好验证：打印坐标，人眼扫一遍。', '把搜索过程打成 ASCII。o 是开放集，永远贴在 x 的外缘；x 连成一条带，被启发式拉着往右下角走；星号是最近 24 个，热区跟着当前扩展点移动。', '八邻域 22 步 26.38、扩展 82；四邻域 35 步 34.00、扩展 109。四邻域旧条目是 0，因为邻居代价全相等；八邻域有 √2 和 1 两种代价，才会先差后好。', '82/400 = 20%，A* 只看了五分之一的格子。峰值 open 75 说明前沿有宽度；旧条目 10 条说明同一格会被多次压入。统计是验证「图没画错」的另一种方式。', '比较器写反、先判终点再判旧条目、斜走不查正交邻格。三个坑的共同点：都能跑通，只是结果不对。', '四个改动：h=0 变 Dijkstra、h 乘 1.5 变加权 A*、加一堵墙、快照频率改成 10。每个改动都要在表里落一列。', '三个容器各有分工，启发式决定效率，过程可视化是调试手段。下一讲 P4 把库装出去、包成 ROS2 包。']
for _slide, _note in zip(prs.slides, NOTES):
    _slide.notes_slide.notes_text_frame.text = _note

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
