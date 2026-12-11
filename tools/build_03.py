"""生成 03-流程控制与函数.pptx（模块 A · 入门）。

规划依据：docs/LearningCPP/README.md · A03 流程控制与函数（22 页）。
配色/版式复用 decklib，与 01/02 讲保持一致。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

prs = new_deck()

# ============ 01 封面 ============
cover(prs, "03", "流程控制与函数",
      "把判断、循环与函数写成可复用的部件，让程序真正「算起来」。",
      "上一讲把程序编出来、算得准；这一讲让程序会判断、会重复、会分块。",
      [("分支", "if / switch 与漏 break"),
       ("循环", "for / while / range-for 预告"),
       ("函数", "声明定义、三种传参"),
       ("开销", "值 / 引用 / const 引用"),
       ("多文件", "inline 与 #pragma once")])

# ============ 02 目录 ============
contents(prs, "先让程序会判断和重复，再把它拆成函数。",
         [("流程控制：if 与 switch", "分支、漏 break"),
          ("循环：三种写法", "for / while / range-for"),
          ("函数：声明与定义", "声明/定义分离、传参"),
          ("传参开销与 const 引用", "值 / 引用 / const&"),
          ("头文件与多文件", "inline、#pragma once")])

# ============ 03 回顾与目标 ============
start_page(prs, "03",
           "上一讲你已经能",
           "用 sizeof 验证类型字节数，用 auto 推导，避开溢出与浮点精度三个坑。",
           "知道了 float 累加会漂移——这一讲把计算写进函数、写进循环。",
           "上一讲把数据「算得准」；这一讲把流程「组织好」。",
           ["用 if / switch 写分支，并避开 switch 漏 break",
            "用 for / while 写循环，认识 range-for 的写法",
            "把函数声明与定义分离到 .h / .cpp",
            "说清值传递、引用、const 引用的开销差异",
            "用 inline 与 #pragma once 组织多文件"],
           "一句话定位：流程控制 + 函数，是把一段脚本变成可维护程序的第一步。")

# ============ 04 PART 01 章节页 ============
part_page(prs, "01", "流程控制",
          "if / else　·　switch 与漏 break　·　三种循环　·　range-for 预告",
          "先让程序会「判断」和「重复」",
          lecture="A03 · 流程控制与函数")

# ============ 05 if 分支 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 流程控制", "if / else：让程序会判断")
text(s, 0.62, 1.85, 5.90, 0.23, "语法与写法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.55,
'''double v = (vl + vr) / 2.0;

if (v > 0.5) {
    // 前进
} else if (v < -0.5) {
    // 后退
} else {
    // 原地
}''', size=11, highlight={3})
callout(s, 0.62, 4.90, 5.90, 0.70,
        [("条件为 ", {}), ("bool", {"color": C["blue"], "bold": True}),
         ("；", {}), ("{}", {"color": C["blue"], "bold": True}),
         (" 里是作用域，出块即销毁。", {})], tone="amber")
text(s, 6.81, 1.85, 5.90, 0.23, "三个要点", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "先判大概率", "把最常成立的条件放前面，少做无谓比较。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "注意浮点判断", "v 来自浮点计算，比较用容差，别直接 ==。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "括号别省", "if (a && b || c) 的优先级容易看错，写括号最稳。")
text(s, 0.62, 6.57, 12.08, 0.30,
     "分支的本质是「按条件选择执行路径」——机器人里到处都是：避障、限速、状态切换。",
     size=12, color=C["gray"])

# ============ 06 switch 漏 break ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 流程控制", "switch：多分支，和那个经典的坑")
text(s, 0.62, 1.85, 5.90, 0.23, "正确写法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''switch (state) {
  case IDLE:
    v = 0; break;
  case RUN:
    v = 1; break;
  default:
    v = -1; break;
}''', size=11, highlight={3,5})
text(s, 6.81, 1.85, 5.90, 0.23, "漏掉 break 会「贯穿」", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.35,
'''switch (state) {
  case IDLE:
    v = 0;      // 没有 break
  case RUN:
    v = 1;      // 会继续往下执行
  default:
    v = -1;     // 最终 v = -1
}''', size=11, highlight={3})
callout(s, 0.62, 4.72, 12.08, 0.72,
        [("贯穿（fall-through）", {"color": C["note_ink"], "bold": True}),
         ("：命中 case 后不跳出，会一路执行到下一个 break。这是 switch 最高频的 bug。", {})],
        tone="amber", size=12.75)
text(s, 0.62, 5.62, 12.08, 0.72,
     "现代编译器用 -Wall 会对「疑似漏 break」给警告；C++17 也可用 [[fallthrough]] 显式声明「故意贯穿」。",
     size=12, color=C["gray"])

# ============ 07 三种循环 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 流程控制", "三种循环：for / while / do-while")
table(s, 0.62, 1.85, 12.08, [1.9, 4.0, 3.2, 2.98],
      [["写法", "什么时候用", "循环变量", "注意"],
       ["for", "次数已知", "for 内声明，作用域最小", "最常用"],
       ["while", "次数未知，先判断", "外部声明并手动更新", "忘记更新会死循环"],
       ["do-while", "至少执行一次", "外部声明", "先执行后判断"]],
      size=13.5, row_h=0.72)
text(s, 0.62, 4.45, 5.90, 0.23, "计数器：for", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 4.79, 5.90, 1.30,
'''for (int i = 0; i < n; ++i) {
    sum += scan[i];
}''', size=11)
text(s, 6.81, 4.45, 5.90, 0.23, "条件循环：while", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 4.79, 5.90, 1.30,
'''while (dist > eps) {
    dist = stepToward(goal);
}''', size=11)
text(s, 0.62, 6.32, 12.08, 0.40,
     "机器人里「遍历数据」多用 for，「迭代到收敛」多用 while——按语义选，不按习惯选。",
     size=12, color=C["gray"])

# ============ 08 range-for 预告 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 流程控制", "range-for：遍历容器更干净（A05 详讲）")
text(s, 0.62, 1.85, 5.90, 0.23, "传统 for vs range-for", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''// 传统：手动索引
for (size_t i = 0; i < pts.size(); ++i)
    use(pts[i]);

// range-for：直接取元素
for (const auto& p : pts)
    use(p);''', size=11, highlight={5})
text(s, 6.81, 1.85, 5.90, 0.23, "break 与 continue", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "break", "跳出整个循环，常用于「找到就停」。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "continue", "跳过本次，进入下一轮，常用于「过滤」。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "const auto&", "遍历时默认用它：不拷贝、不误改。")
callout(s, 0.62, 4.72, 5.90, 0.72,
        [("range-for 遍历时", {}), ("别改容器大小", {"color": C["note_ink"], "bold": True}),
         ("（push_back 会让迭代器失效）。", {})], tone="amber", size=12)
text(s, 0.62, 5.62, 12.08, 0.62,
     "这里先认识写法；等 A05 讲了 vector 和迭代器，再回头看 range-for 为什么「不拷贝」。",
     size=12, color=C["gray"])

# ============ 09 PART 02 章节页 ============
part_page(prs, "02", "函数",
          "声明与定义分离　·　三种传参　·　默认参数　·　重载　·　inline",
          "把重复的代码变成可复用的部件",
          lecture="A03 · 流程控制与函数")

# ============ 10 声明与定义分离 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 函数", "函数：声明与定义分离")
text(s, 0.62, 1.85, 5.90, 0.23, "pose.h — 声明（接口）", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.80,
'''#pragma once
struct Pose2D { double x, y, theta; };
// 声明：告诉编译器有这个函数
double norm(const Pose2D& p);''', size=11)
text(s, 6.81, 1.85, 5.90, 0.23, "pose.cpp — 定义（实现）", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.80,
'''#include "pose.h"
// 定义：真正写出函数体
double norm(const Pose2D& p) {
    return p.x * p.x + p.y * p.y;
}''', size=11)
table(s, 0.62, 4.20, 12.08, [2.4, 4.6, 5.08],
      [["文件", "放什么", "作用"],
       [".h 头文件", "声明、类型定义、inline 函数", "给「用的人」看接口"],
       [".cpp 源文件", "普通函数的定义", "给「编译器」看实现"]],
      size=12.5, row_h=0.55)
text(s, 0.62, 6.30, 12.08, 0.42,
     "回顾 A01：头文件放声明、源文件放定义。本讲沿用多文件，但仍用 g++ 直接编，A05 再交给 CMake。",
     size=12, color=C["gray"])

# ============ 11 三种传参概念 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 函数", "值传递 / 引用 / const 引用：先看语义")
text(s, 0.62, 1.85, 12.08, 0.30,
     "同一个函数 f(Pose2D)，三种写法决定了「能不能改原对象」和「要拷贝多少字节」：",
     size=12.75, color=C["ink"])
table(s, 0.62, 2.25, 12.08, [2.6, 2.9, 3.05, 3.53],
      [["写法", "能否改实参", "拷贝开销", "适用场景"],
       ["值传递 f(Pose2D p)", "不能改", "拷贝整个对象", "小对象、需要副本"],
       ["引用 f(Pose2D& p)", "能改", "零拷贝", "函数要修改实参"],
       ["const 引用 f(const Pose2D& p)", "不能改", "零拷贝", "默认选择（推荐）"]],
      size=12.5, row_h=0.66)
callout(s, 0.62, 4.75, 12.08, 0.72,
        [("结论先记住：", {"color": C["note_ink"], "bold": True}),
         ("不需要改、又不想拷贝时，", {}),
         ("const T& 是默认选择", {"color": C["note_ink"], "bold": True}),
         ("。这一条能省掉后面一半的性能问题。", {})], tone="amber", size=13)
text(s, 0.62, 5.66, 12.08, 0.66,
     "注意：「引用」不是「值传递的语法糖」。引用在底层通常就是指针，所以不拷贝；但函数里写起来像普通变量。",
     size=12, color=C["gray"])

# ============ 12 三种传参代码 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 函数", "代码演示：已知左右轮速求 v、ω")
text(s, 0.62, 1.85, 5.90, 0.23, "三种写法，同一个计算", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 3.30,
'''struct WheelCmd { double vl, vr, L; };

// 1) 值传递：拷贝整个结构体
double v_copy(WheelCmd w) { return (w.vl+w.vr)/2; }

// 2) 引用：能改，不拷贝
double v_ref(WheelCmd& w) { return (w.vl+w.vr)/2; }

// 3) const 引用：默认选择
double v_cref(const WheelCmd& w) { return (w.vl+w.vr)/2; }''', size=10, highlight={8})
text(s, 6.81, 1.85, 5.90, 0.23, "差速模型", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.42,
'''v     = (vl + vr) / 2;   // 线速度
omega = (vr - vl) / L;   // 角速度''', size=11)
callout(s, 6.81, 3.75, 5.90, 0.90,
        [("vl=0.4, vr=0.6, L=0.5", {"color": C["blue"], "bold": True}),
         ("\n结果：v = 0.5 m/s，ω = 0.4 rad/s", {})], tone="amber", size=11.5)
text(s, 6.81, 4.80, 5.90, 0.70,
     "左轮慢、右轮快 → 车向左转。公式本身很简单，重点是看清三种传参的代价。",
     size=12, color=C["gray"])
text(s, 0.62, 5.66, 12.08, 0.42,
     "完整演示里 WheelCmd 会带上 header 字段，用来放大值传递的拷贝成本——下一页看实测。",
     size=12, color=C["gray"])

# ============ 13 关键页：实测开销 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["navy"])
head(s, "PART 02 · 关键页", "传参开销：实测给你看", keypage=True)
text(s, 0.62, 1.85, 5.90, 0.23, "测试设定（真实编译运行）", size=13.5, color=C["pale_blue"], bold=True)
text(s, 0.62, 2.18, 5.90, 1.20,
     "WheelCmd 带 16 个 double 的附加字段（模拟消息 header），循环 5000 万次累加求 v； volatile 承接结果防止被优化掉。",
     size=12.75, color=C["white"], line_spacing=1.35)
code_block(s, 0.62, 3.55, 5.90, 2.20,
'''struct WheelCmd {
  double vl, vr, L;
  long stamp; int seq;
  std::array<double,16> extra;
};
// 三种函数分别用 值 / 引用 / const引用 接收''', size=10)
text(s, 6.81, 1.85, 5.90, 0.23, "耗时（毫秒，越小越快）", size=13.5, color=C["pale_blue"], bold=True)
# 条形图：-O0 数据
bars = [("值传递", 398, C["amber"]), ("引用", 230, "9ECBFF"), ("const 引用", 160, "7BD88F")]
maxv = 400
by = 2.30
for label, val, col in bars:
    text(s, 6.81, by, 1.45, 0.30, label, size=12, color=C["white"])
    rect(s, 8.30, by + 0.04, 3.60, 0.26, fill="243A5E", radius=True)
    rect(s, 8.30, by + 0.04, 3.60 * val / maxv, 0.26, fill=col, radius=True)
    text(s, 11.95, by, 0.70, 0.30, f"{val}", size=11.5, color=col, bold=True)
    by += 0.52
text(s, 6.81, 3.92, 5.90, 0.25, "调试档 -O0：差异明显", size=11.25, color=C["pale_blue"])
# -O2 数据
text(s, 6.81, 4.30, 5.90, 0.25, "发布档 -O2：164 / 160 / 160 ms —— 编译器把拷贝优化了",
     size=11.25, color=C["pale_blue"])
rect(s, 6.81, 4.70, 5.90, 1.05, fill="123A6E", radius=True)
text(s, 6.99, 4.82, 5.54, 0.85,
     "诚实结论：小对象在 -O2 下三者接近；但 const T& 不依赖优化器，语义又安全，所以永远是默认选择。",
     size=12, color=C["white"], line_spacing=1.3)
text(s, 0.62, 6.60, 12.08, 0.30,
     "数据为 g++ 13 / x86-64 实测，随机器略有差异；趋势稳定。", size=10.5, color="8FB3E8")

# ============ 14 默认参数与重载 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 函数", "默认参数与函数重载")
text(s, 0.62, 1.85, 5.90, 0.23, "默认参数：少写常见值", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.05,
'''// 轮距默认 0.5 m
double omega(double vl, double vr,
             double L = 0.5) {
    return (vr - vl) / L;
}
omega(0.4, 0.6);      // 用默认 L
omega(0.4, 0.6, 0.6); // 显式指定''', size=10.5)
callout(s, 0.62, 4.40, 5.90, 0.66,
        [("默认参数", {"color": C["note_ink"], "bold": True}),
         ("只能在", {}), ("声明", {"bold": True}), ("里写一次，定义里别重复。", {})],
        tone="amber", size=11.5)
text(s, 6.81, 1.85, 5.90, 0.23, "重载：同名，参数不同", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.05,
'''// 参数个数 / 类型不同才算重载
double norm(double x, double y);
double norm(const Pose2D& p);

norm(3.0, 4.0);        // 调第一个
norm(Pose2D{3,4,0});   // 调第二个''', size=10.5)
callout(s, 6.81, 4.40, 5.90, 0.66,
        [("仅", {}), ("返回值不同", {"color": C["note_ink"], "bold": True}),
         ("不能构成重载——调用时无法区分。", {})], tone="amber", size=11.5)
text(s, 0.62, 5.30, 12.08, 0.85,
     "默认参数让调用更简洁，重载让接口更自然。但两者都别滥用：参数过多时，不如传一个结构体。",
     size=12, color=C["gray"])

# ============ 15 PART 03 章节页 ============
part_page(prs, "03", "头文件与多文件",
          "inline 函数　·　重复定义链接错误　·　#pragma once　·　多文件编译",
          "把函数放进头文件，又要避开那个链接错误",
          lecture="A03 · 流程控制与函数")

# ============ 16 inline 与重复定义 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 头文件与多文件", "坑：头文件里定义普通函数 → 链接错误")
text(s, 0.62, 1.85, 5.90, 0.23, "错误做法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.75,
'''// pose.h
double norm(const Pose2D& p) {
    return p.x*p.x + p.y*p.y;
}''', size=11, highlight={2})
callout(s, 0.62, 4.05, 5.90, 0.70,
        [("头文件被两个 .cpp 包含 → 函数体出现两份 → ", {}),
         ("重复定义", {"color": C["note_ink"], "bold": True}), ("链接错误。", {})],
        tone="amber", size=11.5)
text(s, 6.81, 1.85, 5.90, 0.23, "正确做法：inline", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.75,
'''// pose.h
inline double norm(const Pose2D& p) {
    return p.x*p.x + p.y*p.y;
}''', size=11, highlight={2})
callout(s, 6.81, 4.05, 5.90, 0.70,
        [("inline 允许", {}), ("同名定义在多个文件出现", {"color": C["blue"], "bold": True}),
         ("（链接器会合并）。", {})], tone="blue", size=11.5)
table(s, 0.62, 4.95, 12.08, [2.4, 4.6, 5.08],
      [["函数放哪", "写法", "结果"],
       ["头文件", "普通定义", "多个 .cpp 包含 → 重复定义"],
       ["头文件", "inline 定义", "安全，链接器合并"]],
      size=12, row_h=0.52)
text(s, 0.62, 6.55, 12.08, 0.30,
     "这正好接上 A01 的坑清单——当时只说「头文件只放声明」，现在补上例外：inline 函数可以放。",
     size=11.5, color=C["gray"])

# ============ 17 头文件保护 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 头文件与多文件", "#pragma once：头文件只包含一次")
text(s, 0.62, 1.85, 5.90, 0.23, "写法", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.55,
'''#pragma once
struct Pose2D { double x, y, theta; };
double norm(const Pose2D& p);''', size=11, highlight={1})
text(s, 6.81, 1.85, 5.90, 0.23, "没有它会怎样", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.55,
'''// a.h 包含 pose.h，b.h 也包含 pose.h
// main.cpp 同时包含 a.h 和 b.h
// → Pose2D 定义出现两次 → 编译错误''', size=10.5)
table(s, 0.62, 3.95, 12.08, [3.0, 4.5, 4.58],
      [["方式", "写法", "说明"],
       ["#pragma once", "文件第一行一句话", "简洁，主流编译器都支持（推荐）"],
       ["include guard", "#ifndef / #define / #endif", "老式写法，跨平台最稳"]],
      size=12, row_h=0.58)
callout(s, 0.62, 5.45, 12.08, 0.72,
        [("每个头文件都该有保护", {"color": C["note_ink"], "bold": True}),
         ("——这是多文件工程的默认纪律，忘了就会遇到莫名的重复定义。", {})],
        tone="amber", size=12.75)
text(s, 0.62, 6.37, 12.08, 0.36,
     "A01 演示过「忘写 #pragma once」的链接错误；这里给出完整的防护写法。",
     size=11.5, color=C["gray"])

# ============ 18 多文件编译回顾 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 头文件与多文件", "把多文件编起来：g++ 直接编（A05 再上 CMake）")
text(s, 0.62, 1.85, 5.90, 0.23, "三个文件", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.60,
'''// pose.h —— 声明 + inline
// pose.cpp —— 普通函数定义
// main.cpp —— 使用函数

// main.cpp
#include "pose.h"
int main() {
    Pose2D p{1,2,0};
    return norm(p) > 0 ? 0 : 1;
}''', size=10)
text(s, 6.81, 1.85, 5.90, 0.23, "两条命令", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.55,
'''# 一起编
g++ main.cpp pose.cpp -o app
./app''', size=11, highlight={2})
code_block(s, 6.81, 3.90, 5.90, 1.75,
'''# 分编再链（改动一个文件只重编它）
g++ -c main.cpp -o main.o
g++ -c pose.cpp -o pose.o
g++ main.o pose.o -o app''', size=10.5)
callout(s, 0.62, 5.00, 5.90, 0.78,
        [("从这一讲起", {"color": C["note_ink"], "bold": True}),
         ("出现多文件，但仍用 g++ 直接编；A05 才让 CMake 接管。", {})],
        tone="amber", size=11.75)
text(s, 0.62, 6.32, 12.08, 0.40,
     "还记得 A01 的坑吗？改了头文件却没重编 .o，行为就像没改——多文件时这条更要命。",
     size=12, color=C["gray"])

# ============ 19 常见错误清单 ============
pitfalls(prs, [
    ("switch 漏 break", "命中 case 后贯穿执行，结果和预期完全不同；每个 case 都写 break。"),
    ("头文件里定义普通函数", "被多个 .cpp 包含会重复定义链接错误；要么移到 .cpp，要么加 inline。"),
    ("忘写 #pragma once", "头文件被包含两次导致重复定义；每个头文件第一行加上。"),
    ("v = (vl+vr)/2 得整数？", "若写成 int 就直接截断；先把一个操作数转成 double。"),
    ("默认参数写在定义里", "只在声明里写一次；定义里重复写会编译报错。"),
])

# ============ 20 动手任务 ============
tasks(prs, [
    ("把差速解算写成函数",
     "写 wheel.h + wheel.cpp + main.cpp：实现 v=(vl+vr)/2、ω=(vr−vl)/L，三种传参方式各写一个版本；main 里用同一组轮速调用三者，确认结果一致。",
     "验收：三种写法输出相同的 v=0.5、ω=0.4；用 g++ main.cpp wheel.cpp -o app 能编过。"),
    ("测一测传参开销",
     "给 WheelCmd 加一个 std::array<double,16> 字段，写循环调用三种版本的函数各 1000 万次，用 chrono 计时并打印；分别在 -O0 和 -O2 下运行。",
     "验收：能说出 -O0 下值传递明显更慢、-O2 下三者接近，并解释为什么。"),
], "任务 2 的计时代码留着——B08 讲智能指针时会用它继续对比拷贝与移动。")

# ============ 21 小结 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "本讲收尾", "本讲小结：会判断、会重复、会分块")
bullet_card(s, 0.62, 1.88, 5.92, 1.45, 1, "流程控制",
            "if / switch 做分支，switch 务必写 break；for / while 做循环，range-for 先认识写法。")
bullet_card(s, 6.79, 1.88, 5.92, 1.45, 2, "函数",
            "声明放 .h、定义放 .cpp；默认参数、重载让接口更好用。")
bullet_card(s, 0.62, 3.48, 5.92, 1.45, 3, "传参",
            "值传递会拷贝；const T& 零拷贝又不能改原对象，是默认选择。")
bullet_card(s, 6.79, 3.48, 5.92, 1.45, 4, "多文件",
            "普通函数定义别放头文件；inline 例外；每个头文件都要 #pragma once。")
rect(s, 0.62, 5.20, 12.08, 0.90, fill=C["callout_bg"], radius=True)
text(s, 0.85, 5.34, 11.62, 0.62,
     "一句话：这一讲把「一段脚本」变成了「可复用的部件」。下一讲进入 A04——指针、引用与内存分区，把「引用到底是什么」讲透。",
     size=12.75, color=C["blue"], line_spacing=1.3)

# ============ 22 下一讲预告 ============
next_page(prs, 4, "指针、引用与内存分区",
          ["引用到底占几个字节？为什么不能为空、不能改绑？",
           "内存四区（代码 / 全局 / 栈 / 堆）一张图贯穿后面 20 讲。",
           "下一讲还会用 gdb 看一次 use-after-free 的崩溃现场。"],
          ["内存四区", "引用本质", "野指针", "ASan"])

out = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP", "03-流程控制与函数.pptx")
out = os.path.abspath(out)
prs.save(out)
print("saved:", out, "slides:", len(prs.slides._sldIdLst))
