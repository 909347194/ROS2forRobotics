# -*- coding: utf-8 -*-
"""生成 P2-实战-里程计轨迹记录器.pptx（16 页）。

数字全部来自 tools/p2_lab/ 的实测（out/OBSERVED.txt）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from decklib_paper import *          # noqa: F401,F403
from pptx.enum.text import PP_ALIGN

prs = new_deck()
TOTAL = 16
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "P2-实战-里程计轨迹记录器.pptx")
LEC = "实战 P2 · 模块 B 之后 · 16 页"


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


# ------------------------------------------------------------------ 01 封面
s = page(prs)
text(s, M, 1.28, 8.0, 0.24, LEC, size=11.5, color=P["orange"], bold=True)
text(s, M, 1.62, 6.6, 1.0, "P2 里程计轨迹记录器", size=40, color=P["green"], bold=True)
rect(s, M, 2.62, 0.92, 0.04, fill=P["orange"])
text(s, M, 2.86, 6.6, 0.68,
     "600 行轮速，积出一条闭合的轨迹 —— 然后看误差从哪来。",
     size=15.0, color=P["sub"])
items = [
    ("先把位姿当成一个数", "Pose 有 + * << 三个运算符，位姿才不是「三个 double」"),
    ("再把滤波器当成一类东西", "抽象基类 + 两个实现，调用方只认 Filter*"),
    ("最后看数字怎么说", "滤波降 RMS 不降闭合；轮距差 2 cm 让误差翻 2.5 倍"),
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
        ("0.401", " m", "raw 的闭合误差（30 s 一圈）"),
        ("0.120", " m", "RMS 最低的一组：ema:0.15"),
        ("0.992", " m", "轮距装错 2 cm 之后的闭合误差")]):
    yy = 1.72 + i * 1.62
    text(s, kx + 0.45, yy, 4.8, 0.62,
         [(big, {"size": 32, "bold": True,
                 "color": P["orange"] if i != 1 else P["green"]}),
          (unit, {"size": 12, "color": P["sub"]})])
    text(s, kx + 0.45, yy + 0.70, 4.6, 0.24, lab, size=10.8, color=P["sub"])
closing(s, "这一讲的主角是「数据怎么流过一个类」，不是滤波公式。", prs, total=TOTAL)

# ------------------------------------------------------------------ 02 路线
s = page(prs)
y0 = title(s, "00 · 路线", "四段，六步，每一步都能单独跑",
           "积分、滤波、写文件三件事各是一个类，main 只负责把它们串起来。")
rows = [
    ("需求", "轮速 CSV + 真值轨迹 → 对比表 + 五条轨迹 CSV"),
    ("拆解", "Pose / Filter / CsvReader / integrate 四个零件"),
    ("步骤 1–2", "位姿运算符、RAII 的文件读写"),
    ("步骤 3–4", "抽象基类、两个实现、工厂 + unique_ptr"),
    ("步骤 5–6", "积分（v, ω）与指标（RMS / 闭合 / 航向）"),
    ("验收", "五组配置能排成一张表，且能解释每一列"),
]
y = y0 + 0.20
for i, (t, d) in enumerate(rows, 1):
    text(s, M, y, 0.5, 0.30, f"{i:02d}", size=11.0, color=P["faint"], bold=True)
    text(s, M + 0.55, y - 0.03, 2.2, 0.30, t, size=14.0, color=P["ink"], bold=True)
    text(s, M + 2.75, y - 0.01, 9.2, 0.28, d, size=12.0, color=P["sub"])
    if i < len(rows):
        hairline(s, y + 0.52, M, CW, color=P["line2"])
    y += 0.66
quote(s, M, 5.86, CW, 0.66,
      [("整份日志 30 秒、走 9.6 米，真值回到起点（闭合误差 0）—— 所以「差多少」是个有意义的数。",
        {"size": 12.5})])
closing(s, "先有真值，才有资格谈误差。", prs, total=TOTAL)

# ------------------------------------------------------------------ 03 需求
s = page(prs)
y0 = title(s, "01 · 需求", "输入两列轮速，输出一张能比较的表",
           "日志 20 Hz、600 行；真值单独一份，只用来打分。")
yb = ob(s, M, y0 + 0.02, 5.95, [
    "t,v_left,v_right",
    "0.00,0.37416,0.36021",
    "0.05,0.36398,0.37440",
    "...",
    "20.00,0.18431,0.22319     <- 右轮打滑开始",
    "20.05,0.18102,0.17965",
    "...",
    "29.95,0.20314,0.21288",
], size=9.8, label="轮速日志 data/wheel_speeds.csv（表头 + 节选）")

body(s, M, yb + 0.22, 5.95, [
    [("真值另存 truth.csv（t,x,y,yaw）：差速底盘绕圆角正方形一圈，理论闭合误差 0。", {"color": P["sub"]})],
], size=11.2)

text(s, 6.95, y0 + 0.02, 5.4, 0.24, "要交的两样东西", size=11.0, color=P["orange"], bold=True)
body(s, 6.95, y0 + 0.34, 5.4, [
    [("① 一张对比表：五组配置 × 五列指标", {"bold": True})],
    [("      RMS / 闭合 / 终点 x,y / 航向误差", {"color": P["sub"]})],
    [("② 五条轨迹 CSV（t,x,y,yaw）", {"bold": True})],
    [("      给 rviz2 或 matplotlib 画图用", {"color": P["sub"]})],
], size=11.4, gap=6)

body(s, 6.95, y0 + 2.20, 5.4, [
    [("验收：", {"bold": True})],
    [("同一份数据换滤波器，闭合误差能解释、RMS 能排序；"
      "把轮距改 2 cm 能看出误差变大 —— 而不是只会跑通。", {})],
], size=11.2, gap=6)

quote(s, M, 5.86, CW, 0.62,
      [("注意 20.00–20.95 这一段：右轮速被砍掉 12% —— 打滑。它是这一讲后面所有讨论的引子。",
        {"size": 12.0})])
closing(s, "数据里埋了一个故障，代码能不能看出来？", prs, total=TOTAL)

# ------------------------------------------------------------------ 04 拆解
s = page(prs)
y0 = title(s, "02 · 拆解", "四个零件：位姿、滤波器、文件、积分",
           "每个零件一个文件，接口先定死，实现可以换。")
bw, bh = 2.35, 0.74
x1, x2 = M, M + 2.85
rows = [
    ("wheel_speeds.csv", "t, v_left, v_right", "load_wheel_csv()", "→ vector<WheelSample>"),
    ("WheelSample", "时间 + 左右轮速", "integrate()", "v, ω → Pose"),
    ("Pose 轨迹", "600 个位姿", "metrics()", "RMS / 闭合 / 航向"),
]
y = y0 + 0.16
for a, b, c, d in rows:
    box(s, x1, y, bw, bh, a, b)
    arrow(s, x1 + bw + 0.06, y + 0.24)
    box(s, x2, y, bw, bh, c, d)
    y += 0.98
text(s, M, y + 0.06, 5.9, 0.70,
     "横着看是数据流，竖着看是三段：读 → 算 → 打分。滤波器和文件读写是插在中间的两个可替换件。",
     size=10.4, color=P["faint"])

text(s, 7.05, y0 + 0.02, 5.3, 0.24, "文件与职责", size=11.0, color=P["orange"], bold=True)
table(s, 7.05, y0 + 0.32, 5.3, [2.30, 3.00],
      [["文件", "职责"],
       ["pose.hpp/.cpp", "Pose + 运算符重载 + wrap_angle"],
       ["filter.hpp/.cpp", "Filter 基类、LowPass、MovingAverage、工厂"],
       ["csv.hpp/.cpp", "CsvReader / CsvWriter（RAII）"],
       ["odom.hpp/.cpp", "读 CSV、积分、屏蔽打滑段"],
       ["main.cpp", "配置列表、对比表、写轨迹"]],
      size=9.6, row_h=0.40)

body(s, 7.05, y0 + 2.72, 5.3, [
    [("为什么要抽象基类？", {"bold": True})],
    [("main 里那张表是「按字符串列表循环」跑出来的 —— 加一种滤波器不用改 main。", {"color": P["sub"]})],
], size=11.0, gap=6)

quote(s, M, 5.86, CW, 0.58,
      [("P1 的函数是「一个函数做一件事」；P2 开始出现「一类东西做一件事」—— 这就是类。",
        {"size": 12.0})])
closing(s, "接口定死的收益：main 不需要认识任何具体滤波器。", prs, total=TOTAL)

# ------------------------------------------------------------------ 05 步骤1 Pose
s = page(prs)
y0 = title(s, "03 · 步骤 1", "位姿要有自己的运算符，才配叫一个类型",
           "三个 double 放进 struct 只是打包；有了运算符，才谈得上「位姿运算」。")
yb = code(s, M, y0 + 0.02, 6.20, """struct Pose {
  double x = 0.0, y = 0.0, theta = 0.0;
};

// 合成：a 之后再走 b（小角度下按分量相加）
inline Pose operator+(const Pose& a, const Pose& b) {
  return {a.x + b.x, a.y + b.y, a.theta + b.theta};
}

// 缩放：把一段增量按比例摊开
inline Pose operator*(const Pose& p, double k) {
  return {p.x * k, p.y * k, p.theta * k};
}

inline std::ostream& operator<<(std::ostream& os, const Pose& p) {
  os << "(" << p.x << ", " << p.y << ", " << p.theta << ")";
  return os;
}""", size=9.0, line_pt=11.8, highlight={6})

body(s, M, yb + 0.24, 6.20, [
    [("积分里就写成一行：p = p + d; —— 比手写三个分量更不容易写错顺序。", {})],
], size=11.2)

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "两个提醒", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**角度不能直接加**：0.1 + 6.2 会超过 2π。所以另给 wrap_angle()，"
      "只在算「航向误差」时折回 (−π, π]。", {})],
    [("**小角度近似**：operator+ 把角度按分量相加，对 0.05 s 的步长够用；"
      "真正做位姿图优化要上 SE(2) 复合，那是另一门课。", {})],
    [("**operator<< 值得写**：调试时 std::cout << pose 比打印三个字段快得多。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("运算符重载不是炫技：它让「积分」和「打分」这两段代码都短了一截，也少了一类错。",
        {"size": 12.0})])
closing(s, "自定义类型的第一件事：给它定义运算。", prs, total=TOTAL)

# ------------------------------------------------------------------ 06 步骤2 RAII
s = page(prs)
y0 = title(s, "04 · 步骤 2", "RAII：把「关闭文件」绑在对象生命周期上",
           "拷贝被 delete，析构即落盘 —— 忘不掉，也拷不坏。")
yb = code(s, M, y0 + 0.02, 6.30, """class CsvWriter {
 public:
  explicit CsvWriter(const std::string& path) : out_(path) {
    if (!out_) throw std::runtime_error("写不了文件: " + path);
  }
  ~CsvWriter() { if (out_) out_.flush(); }   // 析构即落盘

  CsvWriter(const CsvWriter&) = delete;      // 句柄不该被拷贝
  CsvWriter& operator=(const CsvWriter&) = delete;

  void row(const std::string& line) { out_ << line << '\\n'; }

 private:
  std::ofstream out_;
};""", size=9.2, line_pt=12.0, highlight={5, 7})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "为什么不用裸 FILE*", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**忘记 fclose 不报错**，等到几千个描述符耗尽才崩，而且崩的位置离出错点很远。", {})],
    [("**异常安全**：中途 throw，裸指针就漏了；RAII 对象在栈展开时自动析构。", {})],
    [("**delete 拷贝**：文件句柄被拷贝成两份，析构会关两次 —— 这类 bug 极难查。", {})],
], size=11.0, gap=8)

body(s, M, yb + 0.24, 6.30, [
    [("写五条轨迹各一个 CsvWriter：循环里创建、循环末自动析构，没有一处 close()。", {})],
], size=11.2)

quote(s, M, 5.86, CW, 0.62,
      [("判断一个类设不设计成 RAII：问「它是否持有一个必须被释放的资源」—— 文件、锁、socket、内存。",
        {"size": 11.8})])
closing(s, "资源管理写对了，后面所有代码都短。", prs, total=TOTAL)

# ------------------------------------------------------------------ 07 步骤3 多态
s = page(prs)
y0 = title(s, "05 · 步骤 3", "一个抽象基类，两个实现，调用方只认基类",
           "低通与滑动均值都只做一件事：push 进一个数，吐出滤波后的数。")
yb = code(s, M, y0 + 0.02, 6.30, """class Filter {
 public:
  virtual ~Filter() = default;
  virtual double push(double v) = 0;
  virtual const char* name() const = 0;
};

class LowPass : public Filter {
 public:
  explicit LowPass(double alpha) : alpha_(alpha) {}
  double push(double v) override {
    y_ = has_ ? alpha_ * v + (1.0 - alpha_) * y_ : v;
    has_ = true;
    return y_;
  }
  const char* name() const override { return "ema"; }
 private:
  double alpha_, y_ = 0.0;  bool has_ = false;
};""", size=9.0, line_pt=11.8, highlight={9, 10})

body(s, M, yb + 0.24, 6.30, [
    [("MovingAverage 用 std::deque 当窗口：满了挤掉最老的一个，sum_ 跟着加减，O(1)。", {})],
], size=11.2)

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "三个细节", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**虚析构必须写**：否则 delete 基类指针时，派生类的成员不会析构。", {})],
    [("**has_ 标记**：第一帧没有历史值，直接返回原值 —— 否则初值 0 会把第一帧拉低一半。", {})],
    [("**override 是检查**：签名写错编译器立刻报错，不写就变成「悄悄多了一个新函数」。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("多态不是「为了继承而继承」：这里换来的是「main 里加一行配置就能多跑一组实验」。",
        {"size": 12.0})])
closing(s, "接口统一了，比较才公平。", prs, total=TOTAL)

# ------------------------------------------------------------------ 08 步骤4 工厂
s = page(prs)
y0 = title(s, "06 · 步骤 4", "工厂返回 unique_ptr；左右轮各要一个实例",
           "配置是字符串（ema:0.15 / ma:5），具体类型由工厂决定。")
yb = code(s, M, y0 + 0.02, 6.30, """std::unique_ptr<Filter> make_filter(const std::string& spec) {
  if (spec == "raw" || spec.empty()) return nullptr;
  const size_t colon = spec.find(':');
  const std::string kind = spec.substr(0, colon);
  const double param = std::stod(spec.substr(colon + 1));
  if (kind == "ema") return std::make_unique<LowPass>(param);
  if (kind == "ma")  return std::make_unique<MovingAverage>((size_t)param);
  throw std::invalid_argument("不认识的滤波器: " + kind);
}

// main 里每个配置建两个：左轮一个、右轮一个
auto fl = make_filter(spec);
auto fr = make_filter(spec);
const OdomResult od = integrate(samples, fl.get(), fr.get());""", size=8.9, line_pt=11.6, highlight={10, 11})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "为什么不能共用一个", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("滤波器有状态（y_ 或窗口）。左轮 push 完再 push 右轮，两边就读到对方的历史 ——"
      "结果是两轮速被平均，ω 恒等于 0，车永远不转弯。", {})],
    [("这类 bug 不崩不报错，只是「结果不对」，所以工厂里必须把「一次调用建一个新对象」写清楚。", {})],
], size=11.0, gap=8)

body(s, M, yb + 0.24, 6.30, [
    [("用 unique_ptr 而不是 shared_ptr：滤波器不共享，所有权唯一，析构时机确定。", {})],
], size=11.2)

quote(s, M, 5.86, CW, 0.62,
      [("「有状态的组件」是并发的头号 bug 源：能每个实例一份，就别共享。", {"size": 12.0})])
closing(s, "工厂让配置变成数据，unique_ptr 让所有权变成纪律。", prs, total=TOTAL)

# ------------------------------------------------------------------ 09 步骤5 积分
s = page(prs)
y0 = title(s, "07 · 步骤 5", "差速模型就两行：v 取平均，ω 除以轮距",
           "中值法：先用旧朝向走半步，再用新朝向走半步。")
yb = code(s, M, y0 + 0.02, 6.20, """for (const WheelSample& s : samples) {
  const double dt = s.t - prev_t;
  prev_t = s.t;
  const double vl = fl ? fl->push(s.v_left) : s.v_left;
  const double vr = fr ? fr->push(s.v_right) : s.v_right;

  const double v = 0.5 * (vl + vr);
  const double w = (vr - vl) / kWheelBase;      // 轮距 0.30 m

  const double th_mid = p.theta + 0.5 * w * dt;
  const Pose d{v * std::cos(th_mid) * dt,
               v * std::sin(th_mid) * dt, w * dt};
  p = p + d;
  res.length += std::fabs(v) * dt;
}""", size=9.2, line_pt=12.0, highlight={7, 8})

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "两个容易写错的地方", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**dt 用相邻时间差，不要写死 0.05**：日志一丢帧，写死 dt 就等于自己造了一段假运动。", {})],
    [("**先算 v 再算 w，别混**：v 用两轮平均，ω 用两轮之差除以轮距 —— 轮距写错，"
      "直行不受影响，转弯全歪（下一页实测）。", {})],
], size=11.0, gap=8)

body(s, M, yb + 0.24, 6.20, [
    [("为什么中值法：直接用 p.theta 算位移，在转弯时会把整步当成朝旧方向走，"
      "一圈下来路径会明显内缩。中值法只多算一个中点角，误差小一个量级。", {})],
], size=11.2)

quote(s, M, 5.86, CW, 0.62,
      [("积分器是里程计的心脏：它只用了两个数（v, ω）和两个参数（轮距、步长）。",
        {"size": 12.0})])
closing(s, "模型简单，参数就必须准 —— 下一节就是这个结论的数字版。", prs, total=TOTAL)

# ------------------------------------------------------------------ 10 步骤6 指标
s = page(prs)
y0 = title(s, "08 · 步骤 6", "三个指标，一个仿函数：谁好谁坏排序说话",
           "RMS 看整体贴合，闭合看终点，航向看转弯有没有跟上。")
yb = code(s, M, y0 + 0.02, 6.30, """struct Result {
  std::string name;
  double rms = 0.0;      // 与真值的均方根偏差（只看位置）
  double closure = 0.0;  // 闭合误差 = 终点到起点距离
  Pose end; double yaw_err_deg = 0.0; double length = 0.0;
};

// 仿函数：按 RMS 排序
struct ByRms {
  bool operator()(const Result& a, const Result& b) const {
    return a.rms < b.rms;
  }
};
std::vector<Result> ranked = results;
std::sort(ranked.begin(), ranked.end(), ByRms{});""", size=9.0, line_pt=11.8, highlight={11, 15})

body(s, M, yb + 0.24, 6.30, [
    [("RMS 的分母是 600 个采样点，不是路径长度 —— 口径写进注释，别人复算才对得上。", {})],
], size=11.2)

text(s, 7.15, y0 + 0.02, 5.2, 0.24, "三个指标各自回答什么", size=11.0, color=P["orange"], bold=True)
body(s, 7.15, y0 + 0.34, 5.2, [
    [("**RMS**：整条轨迹贴不贴真值 —— 噪声大不大。", {})],
    [("**闭合误差**：走一圈回到起点差多少 —— 累计漂移有多大。", {})],
    [("**航向误差**：终点朝向差多少度 —— 转弯时有没有滞后。", {})],
], size=11.0, gap=8)

quote(s, M, 5.86, CW, 0.62,
      [("指标选错，结论就会反：只看 RMS 会选 ema:0.15，只看航向会选 raw —— 下一节就看这个分歧。",
        {"size": 11.8})])
closing(s, "先把指标口径写清楚，再让排序说话。", prs, total=TOTAL)

# ------------------------------------------------------------------ 11 实测表
s = page(prs)
y0 = title(s, "09 · 实测", "五组配置，一张表，一列都别跳过",
           "同一份数据、同一个积分器，只换滤波器。")
ob(s, M, y0 + 0.04, CW, [
    "配置       RMS(m) 闭合(m)   终点x   终点y 航向误差 路程(m)",
    "raw           0.187     0.401    -0.400    -0.031       -2.8°     9.56",
    "ema:0.15      0.120     0.351    -0.351     0.008      -20.4°     9.61",
    "ema:0.35      0.149     0.385    -0.384    -0.024       -8.6°     9.57",
    "ma:5          0.149     0.384    -0.383    -0.026       -8.8°     9.58",
    "ma:9          0.123     0.366    -0.365    -0.019      -14.8°     9.59",
], size=10.2, label="实测输出（tools/p2_lab/out/OBSERVED.txt）")

body(s, M, y0 + 2.10, 6.0, [
    [("五行的路程都是 9.56~9.61 m —— 滤波不改变走多远，只改变「以为自己在哪」。", {"bold": True})],
    [("真值终点 (−0.010, 0.000, 357.0°)：绕一圈理论上应回到 (0,0,360°)，"
      "真值表停在 29.95 s，所以差 3°。", {"color": P["sub"]})],
], size=11.4, gap=8)
body(s, 6.85, y0 + 2.10, 5.5, [
    [("读数顺序：先看闭合（0.35~0.40），再看 RMS（0.12~0.19），最后看航向（−2.8°~−20.4°）。", {"bold": True})],
    [("三列给出的「最佳」不是同一组 —— 这就是下一页要解释的事。", {"color": P["sub"]})],
], size=11.4, gap=8)

quote(s, M, 5.86, CW, 0.60,
      [("表格是这一讲的产物：它不是「跑通了」的证据，是「能解释每个数」的入口。",
        {"size": 12.0})])
closing(s, "一行配置一行结果，谁的账都能对。", prs, total=TOTAL)

# ------------------------------------------------------------------ 12 观察1
s = page(prs)
y0 = title(s, "10 · 观察 1", "滤波降 RMS 36%，闭合误差只降 12%",
           "因为 RMS 是抖动，闭合误差是随机游走的和 —— 两者不是一回事。")
for i, (big, unit, lab, col) in enumerate([
        ("0.187 → 0.120", "", "RMS：ema:0.15 比 raw 低 36%", P["green"]),
        ("0.401 → 0.351", "", "闭合：同样一组只低 12%", P["orange"])]):
    kpi(s, M + i * 6.1, y0 + 0.16, 5.6, big, unit, lab, color=col, big_size=30)

body(s, M, y0 + 1.50, 6.0, [
    [("抖动是零均值噪声，一平均就掉；", {"bold": True})],
    [("漂移是每步的偏差按同一方向累加，越走越大 —— 平滑它不会让它消失，只会让它更慢一点。",
      {"color": P["sub"]})],
], size=11.6, gap=8)
body(s, 6.85, y0 + 1.50, 5.5, [
    [("所以「滤波」不是万能的：", {"bold": True})],
    [("它治的是「这一帧抖得厉害」，不是「走了 30 秒偏了 40 cm」。后者要靠标定、"
      "外部观测（激光/二维码/轮式里程计融合）来治。", {"color": P["sub"]})],
], size=11.6, gap=8)

quote(s, M, y0 + 3.10, CW, 0.72,
      [("一个数字能解释两种现象时，指标就选错了：RMS 和闭合误差在这里必须分开看。",
        {"size": 12.0})])
closing(s, "先分清「抖动」和「漂移」，再决定用不用滤波器。", prs, total=TOTAL)

# ------------------------------------------------------------------ 13 观察2
s = page(prs)
y0 = title(s, "11 · 观察 2", "平滑越强，转弯越滞后：ema:0.15 航向差 20.4°",
           "alpha 越小越平滑，但轮速变化被拖住 —— 转弯时航向少转一截。")
ob(s, M, y0 + 0.04, 6.20, [
    "配置       RMS(m)   航向误差",
    "raw           0.187      -2.8°",
    "ema:0.15      0.120     -20.4°",
    "ema:0.35      0.149      -8.6°",
    "ma:5          0.149      -8.8°",
    "ma:9          0.123     -14.8°",
], size=10.0, label="RMS 与航向误差：一个降一个升")

body(s, M, y0 + 2.30, 6.20, [
    [("原因：转弯只有 1.5 s，EMA 的等效时间常数约 1/alpha × dt。alpha=0.15 时约 0.33 s，"
      "转 90° 的过程中速度一直被「旧值」拉着。", {})],
], size=11.2)

text(s, 7.05, y0 + 0.04, 5.3, 0.24, "怎么选", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.36, 5.3, [
    [("**看下游要什么**：要位置平滑就用 ema:0.15；要航向准就用 ema:0.35 或干脆不滤。", {})],
    [("**看有没有别的传感器**：有陀螺仪时，转向不该只信轮速差 —— 滤波器补不了这个。", {})],
    [("**没有免费的平滑**：alpha 是「噪声 vs 滞后」的旋钮，调它就是在这两者之间选一个点。", {})],
], size=11.0, gap=8)

quote(s, M, y0 + 3.30, CW, 0.68,
      [("参数不是「调到最好」：ema:0.15 的 RMS 最好，代价是航向差 20° —— 你得说清你要哪个。",
        {"size": 12.0})])
closing(s, "滤波器参数是取舍，不是最优化。", prs, total=TOTAL)

# ------------------------------------------------------------------ 14 观察3
s = page(prs)
y0 = title(s, "12 · 观察 3", "轮距差 2 cm，闭合误差从 0.401 变成 0.992 m",
           "同一份数据、同一个积分器，只把 kWheelBase 从 0.30 改成 0.32。")
ob(s, M, y0 + 0.04, 6.30, [
    "L=0.30  raw   RMS 0.187  闭合 0.401  航向  -2.8°",
    "L=0.32  raw   RMS 0.400  闭合 0.992  航向 -25.0°",
    "L=0.32  ema:0.15  RMS 0.451  闭合 0.974  航向 -41.5°",
], size=10.2, label="轮距装错 2 cm（+6.7%）的后果")

body(s, M, y0 + 1.30, 6.30, [
    [("ω = (v_r − v_l) / L：轮距偏大 6.7%，转同样的轮速差只转出 93.7% 的角度，"
      "四个 90° 弯累计少转约 23°。", {})],
], size=11.2)

text(s, 7.05, y0 + 0.04, 5.3, 0.24, "最扎心的一点", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.36, 5.3, [
    [("**滤波救不了**：L=0.32 时所有配置的闭合误差都在 0.97~0.99 m，"
      "ema:0.15 甚至更差（0.974 / 航向 −41.5°）。", {})],
    [("**标定是乘法，滤波是减法**：标定错 6% 会乘进每一步；噪声只是加一个零均值项。", {})],
    [("**所以顺序是：先标定，再滤波，最后才谈融合。**", {"bold": True})],
], size=11.0, gap=8)

quote(s, M, y0 + 2.30, CW, 0.68,
      [("实测口径：轮距 0.30 m 是数据生成时的真值；改成 0.32 模拟「拿尺子量错」——"
        "真机上这个数往往要靠原地转 10 圈标出来。", {"size": 11.6})])
closing(s, "先量准，再平滑。", prs, total=TOTAL)

# ------------------------------------------------------------------ 15 打滑段
s = page(prs)
y0 = title(s, "13 · 打滑", "把 20~21 s 那段扣掉：闭合误差 0.401 → 0.252",
           "打滑是系统偏差，滤波器治不了；只能识别出来单独处理。")
ob(s, M, y0 + 0.04, 6.30, [
    "raw       闭合 0.401 m   RMS 0.187 m",
    "raw  扣掉 闭合 0.252 m   RMS 0.156 m",
    "ema  扣掉 闭合 0.199 m   RMS 0.076 m",
], size=10.2, label="--mask 20 21 的实测（把该段轮速保持为前值）")

body(s, M, y0 + 1.30, 6.30, [
    [("0.401 − 0.252 = 0.149 m 就是那一秒打滑贡献的；剩下 0.252 m 是 600 步噪声随机游走的结果。", {})],
], size=11.2)

text(s, 7.05, y0 + 0.04, 5.3, 0.24, "真机上怎么发现打滑", size=11.0, color=P["orange"], bold=True)
body(s, 7.05, y0 + 0.36, 5.3, [
    [("**比轮速和 IMU**：轮子说转了 0.2 m，陀螺/加速度计说没动 —— 打滑。", {})],
    [("**比左右轮**：一侧突然掉 12%，另一侧正常，且持续 > 0.2 s。", {})],
    [("**比里程计和激光**：扫到的墙没动，里程计却说走了 0.5 m。", {})],
], size=11.0, gap=8)

quote(s, M, y0 + 2.30, CW, 0.66,
      [("所以「融合」的价值不是把噪声磨平，而是给系统一个外部参照 —— 这一讲先让你看见偏差，"
        "P4 之后再谈怎么补。", {"size": 11.8})])
closing(s, "打滑不是噪声，是故障：它需要被检测，而不是被平均。", prs, total=TOTAL)

# ------------------------------------------------------------------ 16 收尾
s = page(prs)
y0 = title(s, "14 · 收尾", "这一讲练到的四件事",
           "类、运算符、RAII、多态 —— 全部落在一个能跑的工具里。")
body(s, M, y0 + 0.14, 5.9, [
    [("**运算符让类型成立**：Pose 有了 + * <<，积分代码才敢写成一行。", {})],
    [("**RAII 让资源不漏**：五个 CsvWriter 在循环里创建，没有一个 close()。", {})],
    [("**多态让比较公平**：同一份数据、同一个积分器，只换滤波器。", {})],
    [("**数字要能解释**：0.401 里多少是噪声、多少是打滑、多少是标定 —— 三笔账要分得开。", {})],
], size=11.8, gap=10)
body(s, 6.85, y0 + 0.14, 5.5, [
    [("**下一步**：", {"bold": True})],
    [("P3 换到「离散格子上的搜索」：priority_queue、哈希表、环形缓冲；"
      "P4 会把这里的 odom_core 和 P1 的 scan_core 一起装成库，再包成 ROS2 节点。", {})],
], size=11.8, gap=8)
quote(s, M, y0 + 2.86, CW, 0.70,
      [("交作业前自查：把轮距改 2 cm 重跑一次，你的表会变成什么样？能提前算出来，就说明真懂了。",
        {"size": 12.0})])
out_block(s, M, 5.52, CW, 0.78, [
    '$ cd tools/p2_lab && cmake -S . -B build && cmake --build build',
    '$ ./build/odom_tool --log data/wheel_speeds.csv --truth data/truth.csv --out out --mask 20 21',
], size=8.6, label='跑一遍（tools/p2_lab）', accent=P["green"])
closing(s, "P2 结束：你已经能给一份里程计日志「算账」。", prs, total=TOTAL)


NOTES = ['P2 的主角是「数据怎么流过一个类」。三个数字先立住：raw 闭合 0.401 m、ema:0.15 的 RMS 最低 0.120、轮距装错 2 cm 之后闭合变成 0.992。', '六个步骤，每个零件一个文件。积分、滤波、写文件三件事各是一个类，main 只负责串起来。整份日志 30 秒、走 9.6 米，真值回到起点，所以「差多少」是个有意义的数。', '输入两列轮速，20 Hz、600 行；真值单独一份只用来打分。注意 20.00–20.95 那一段：右轮被砍掉 12%，这是埋进去的打滑，后面所有讨论都从它来。', '四个零件：Pose、Filter、CsvReader/CsvWriter、integrate。重点讲为什么要抽象基类：main 里那张表是按字符串列表循环跑出来的，加一种滤波器不用改 main。', 'Pose 有了 + * << 才配叫一个类型，积分里就能写成 p = p + d。两个提醒：角度不能直接加，另给 wrap_angle；operator+ 是小角度近似，真做位姿图要上 SE(2)。', 'RAII 把「关闭文件」绑在对象生命周期上。拷贝被 delete，析构即落盘。对比裸 FILE*：忘记 fclose 不报错，等描述符耗尽才崩，而且崩的位置离出错点很远。', '一个抽象基类、两个实现，调用方只认 Filter*。三个细节：虚析构必须写、has_ 标记避免第一帧被 0 拉低、override 让签名写错立刻报错。', '工厂返回 unique_ptr，左右轮各要一个实例。这里有个很容易犯的错：如果共用一个滤波器，左轮 push 完右轮再 push，两边读到对方的历史，ω 恒等于 0，车永远不转弯——不崩不报错，只是结果不对。', '差速模型两行：v 取平均，ω 除以轮距。中值法先用旧朝向走半步，再用新朝向走半步。dt 用相邻时间差，不要写死 0.05。', '三个指标各回答一个问题：RMS 看整体贴合，闭合看终点，航向看转弯有没有跟上。仿函数 ByRms 让排序说话。指标口径要写进注释，别人复算才对得上。', '五组配置一张表，一列都别跳过。先看闭合 0.35–0.40，再看 RMS 0.12–0.19，最后看航向 −2.8 到 −20.4。三列给出的最佳不是同一组，这就是下一页要解释的事。', '滤波降 RMS 36%，闭合只降 12%。因为 RMS 是抖动，闭合是随机游走的和。滤波治的是「这一帧抖得厉害」，不是「走了 30 秒偏了 40 cm」。', '平滑越强，转弯越滞后。ema:0.15 的 RMS 最好，但航向差 20.4°。alpha 是噪声和滞后之间的旋钮，调它是在两者之间选一个点，不是找最优。', '轮距差 2 cm，闭合从 0.401 变成 0.992。ω 除以 L，L 偏大 6.7%，四个 90° 弯累计少转约 23°。最扎心的是滤波救不了：所有配置都在 0.97–0.99。所以顺序是先标定、再滤波、最后才谈融合。', '把 20–21 s 扣掉，闭合从 0.401 降到 0.252。差出来的 0.149 就是那一秒打滑贡献的。打滑不是噪声，是故障，需要被检测而不是被平均。', '四件事：运算符让类型成立、RAII 让资源不漏、多态让比较公平、数字要能解释。0.401 里多少是噪声、多少是打滑、多少是标定，三笔账要分得开。']
for _slide, _note in zip(prs.slides, NOTES):
    _slide.notes_slide.notes_text_frame.text = _note

prs.save(OUT)
print("saved:", OUT, len(prs.slides._sldIdLst))
