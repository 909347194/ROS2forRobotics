"""生成 04-指针引用与内存分区.pptx（模块 A · 入门，26 页）。

规划依据：docs/LearningCPP/README.md · A04 指针、引用与内存分区。
核心资产：内存四区图（全课复用底图）、指针 vs 引用对比图。
两个代码演示均经真实编译（四区地址分段、ASan 定位 use-after-free）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *

prs = new_deck()

# ============ 01 封面 ============
cover(prs, "04", "指针、引用与内存分区",
      "把「引用到底是什么」讲透，让生命周期有张地图。",
      "一张内存四区图贯穿全讲——后面 RAII、智能指针、静态变量都挂在它上面。",
      [("四区", "代码/全局/栈/堆"),
       ("栈与堆", "谁分配，谁释放"),
       ("指针", "取地址与解引用"),
       ("引用", "本质是指针常量"),
       ("崩溃", "野指针/悬垂/越界")])

# ============ 02 目录 ============
contents(prs, "先认清内存布局和指针，再拆穿引用，最后看三个崩溃现场。",
         [("内存四区", "一张图贯穿全讲"),
          ("栈与堆", "分配者与生命周期"),
          ("指针", "取地址、解引用、new/delete"),
          ("引用", "本质、const 四种组合"),
          ("崩溃现场", "野指针、悬垂、越界 + ASan")])

# ============ 03 起点 ============
start_page(prs, "04",
           "上一讲你已经能",
           "用 if / switch 写分支，用 for / while 写循环，把函数拆成 .h / .cpp。",
           "也知道了 const 引用传参不拷贝——但「引用到底是什么」，还没回答。",
           "上一讲让程序会组织；这一讲让程序看清自己脚下的内存。",
           ["画出内存四区图，说清每区放什么、谁来分配",
            "讲清指针是独立盒子、引用是别名",
            "读懂 const 引用与 const 指针的四种组合",
            "识别野指针、悬垂指针、越界三类崩溃",
            "用 ASan 一秒定位 use-after-free"],
           "一句话定位：这一讲是后面所有「生命周期」问题的底图。")

# ============ 04 PART 01 章节页 ============
part_page(prs, "01", "内存四区",
          "代码区　·　全局区　·　栈区　·　堆区　·　各自的分配者与生命周期",
          "一张图，把变量安放到它该去的地方",
          lecture="A04 · 指针引用与内存分区")

# ============ 05 内存四区全图（核心资产，全幅图+结论）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 内存四区", "一张图看懂程序在内存里长什么样")
memory_map(s, 0.62, 1.85, 11.0, addr=True, h=4.45)
rect(s, 0.62, 6.42, 12.08, 0.66, fill=C["callout_bg"], radius=True)
text(s, 0.82, 6.52, 11.68, 0.46,
     "结论：变量放在哪个区，决定了它的生命周期和谁来释放——这张图后面 20 讲都会回来用。",
     size=12.75, color=C["blue"], bold=True, anchor=MSO_ANCHOR.MIDDLE)

# ============ 06 代码演示①：打印四区地址（真实数据）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 内存四区", "代码演示①：打印四区变量地址，看它们为什么分段")
text(s, 0.62, 1.85, 5.90, 0.23, "演示代码", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 3.55,
'''int g_global = 10;
static int g_static = 20;
const char* msg = "hello";
int main() {
  int local = 30;
  static int s_local = 40;
  int* heap = new int(50);
  // 打印各变量地址
}''', size=10.5)
text(s, 6.81, 1.85, 5.90, 0.23, "典型输出（本机实测）", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.10,
'''栈 local   0x7fff9fd7c29c
堆 heap    0x55ac0c6a02b0
全局 g     0x55abcf548010
静态 gs    0x55abcf548014
常量串     0x55abcf546004''', size=10.5)
callout(s, 6.81, 4.45, 5.90, 1.15,
        [("栈在高位（0x7fff…），", {"color": C["blue"], "bold": True}),
         ("全局与常量紧挨着（0x55…低位），堆在中间。地址分段是操作系统对内存分区的实证。", {})],
        tone="amber", size=12)
text(s, 0.62, 6.05, 12.08, 0.42,
     "静态局部变量 s_local 也在全局区——它和局部变量的差别不在「在哪」，而在「活多久」。",
     size=12, color=C["gray"])

# ============ 07 四区对照表 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 01 · 内存四区", "四区对照：存什么、谁分配、活多久")
table(s, 0.62, 1.85, 12.08, [1.9, 3.45, 2.6, 2.2, 1.93],
      [["分区", "存什么", "谁分配/释放", "生命周期", "增长方向"],
       ["代码区", "指令、字符串常量", "编译器，只读", "整个程序", "固定"],
       ["全局区", "全局/静态/常量", "系统装载", "程序开始→结束", "固定"],
       ["栈区", "局部变量、形参", "编译器自动", "进函数→出函数", "向下 ↓"],
       ["堆区", "new 出来的对象", "程序员手动", "new→delete", "向上 ↑"]],
      size=12.5, row_h=0.66)
callout(s, 0.62, 5.10, 5.90, 1.00,
        [("栈", {"color": C["blue"], "bold": True}),
         ("：快、自动、但小；函数返回就没了。", {})], tone="blue", size=12.5)
callout(s, 6.81, 5.10, 5.90, 1.00,
        [("堆", {"color": C["note_ink"], "bold": True}),
         ("：大、灵活、手动；忘了 delete 就泄漏。", {})], tone="amber", size=12.5)
text(s, 0.62, 6.35, 12.08, 0.36,
     "「栈快堆慢」本质是：栈移动栈指针即可分配，堆要找空闲块——这一差别在实时系统里会被放大。",
     size=11.5, color=C["gray"])

# ============ 08 PART 02 章节页 ============
part_page(prs, "02", "指针",
          "取地址 &　·　解引用 *　·　指针是独立盒子　·　nullptr　·　new/delete　·　数组退化",
          "指针是 C++ 直面内存的那把钥匙",
          lecture="A04 · 指针引用与内存分区")

# ============ 09 取地址与解引用 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 指针", "取地址 & 与解引用 *")
text(s, 0.62, 1.85, 5.90, 0.23, "两个相反的操作", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''int x = 42;
int* p = &x;      // 取地址：拿到 x 的门牌号
*p = 100;         // 解引用：按门牌号改到本体
std::cout << x;   // 输出 100''', size=11, highlight={2,3})
text(s, 6.81, 1.85, 5.90, 0.23, "一定要记住的两句话", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.98, 1, "& 取地址", "把变量的门牌号交给指针，p 里存的是地址不是值。")
bullet_card(s, 6.81, 3.29, 5.90, 0.98, 2, "* 解引用", "顺着地址找到本体；*p 就等价于 x 本身。")
callout(s, 0.62, 4.72, 12.08, 0.78,
        [("记忆法：", {"color": C["note_ink"], "bold": True}),
         ("声明时 int* p 的 * 表示「这是指针」；使用时 *p 的 * 表示「取它指的东西」——符号相同，语境不同。", {})],
        tone="amber", size=12.25)
text(s, 0.62, 5.70, 12.08, 0.60,
     "对比 Python：变量本身就是个贴了标签的对象引用，你拿不到「地址」；C++ 把这层直接暴露给你。",
     size=12, color=C["gray"])

# ============ 10 指针是独立盒子 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 指针", "指针变量本身，也是一块内存")
text(s, 0.62, 1.85, 5.90, 0.23, "看清楚两个盒子", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''int x = 42;
int* p = &x;
std::cout << sizeof(p);  // 8（x86-64）
std::cout << &p;         // p 自己的地址''', size=11, highlight={3})
callout(s, 0.62, 4.45, 5.90, 1.05,
        [("x 是「值的盒子」，p 是「地址的盒子」。", {"color": C["blue"], "bold": True}),
         ("p 自己占 8 字节，也有自己的地址——这是理解二级指针和引用的起点。", {})],
        tone="blue", size=12)
text(s, 6.81, 1.85, 5.90, 0.23, "指针盒子示意", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.35, 2.45, 0.80, fill=C["white"], line=C["blue"], radius=True)
text(s, 6.95, 2.48, 2.20, 0.26, "p  (8 字节)", size=12, color=C["blue"], bold=True)
text(s, 6.95, 2.76, 2.20, 0.24, "存: 0x1000", size=10.5, color=C["gray"])
text(s, 9.35, 2.55, 0.5, 0.3, "⟶", size=20, color=C["amber2"], bold=True)
rect(s, 9.85, 2.35, 2.86, 0.80, fill=C["white"], line=C["line"], radius=True)
text(s, 9.98, 2.48, 2.60, 0.26, "x  @0x1000", size=12, color=C["ink"], bold=True)
text(s, 9.98, 2.76, 2.60, 0.24, "存: 42", size=10.5, color=C["gray"])
rect(s, 6.81, 3.40, 5.90, 2.10, fill=C["card_bg"], radius=True)
text(s, 7.00, 3.55, 5.52, 1.85,
     "• 地址是门牌号，不是值本身\n"
     "• 指针的大小与它指向什么无关，只与机器字长有关\n"
     "• 32 位机器是 4 字节，64 位机器是 8 字节\n"
     "• 所以「指针占几个字节」有确定答案：8",
     size=11.5, color=C["ink"], line_spacing=1.4)
text(s, 0.62, 5.75, 12.08, 0.42,
     "这也正是坑清单里那句「把引用当指针别名、却不知道它占 8 字节」要提醒的事——引用底层同样有代价。",
     size=12, color=C["gray"])

# ============ 11 nullptr 与 new/delete ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 指针", "nullptr 与 new / delete")
text(s, 0.62, 1.85, 5.90, 0.23, "nullptr：现代的空指针", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.90,
'''int* p = nullptr;   // 推荐
// int* p = NULL;   // 老写法，是整数 0
// int* p = 0;      // 更老，易和整数混淆
if (p == nullptr) { /* 未指向任何对象 */ }''', size=10.5, highlight={1})
callout(s, 0.62, 4.25, 5.90, 0.90,
        [("nullptr 是", {}), ("类型安全", {"color": C["blue"], "bold": True}),
         ("的空指针常量，不会像 0 那样被误当成整数重载。", {})], tone="blue", size=12)
text(s, 6.81, 1.85, 5.90, 0.23, "new / delete：堆上造对象", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.90,
'''int* p = new int(42);  // 堆上分配
// ... 使用 p ...
delete p;              // 手动释放
p = nullptr;           // 释放后置空（好习惯）''', size=10.5, highlight={3})
callout(s, 6.81, 4.25, 5.90, 0.90,
        [("delete 只是", {}), ("归还内存", {"color": C["note_ink"], "bold": True}),
         ("，不会把 p 变成 nullptr——之后再用就是 use-after-free。", {})], tone="amber", size=12)
text(s, 0.62, 5.45, 12.08, 0.75,
     "配对规则：new 对 delete，new[] 对 delete[]；混用是未定义行为。更关键的是——现代 C++ 几乎不直接写它们，见下一页。",
     size=12, color=C["gray"])

# ============ 12 为什么不直接用 new/delete ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 指针", "为什么现代 C++ 不直接用 new / delete")
text(s, 0.62, 1.85, 5.90, 0.23, "裸 new/delete 的四宗罪", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''int* f() {
  int* p = new int(42);
  if (bad) return nullptr;  // 忘了 delete → 泄漏
  delete p;
  return p;                 // 返回的已是悬垂指针
}''', size=10.5, highlight={3,5})
text(s, 6.81, 1.85, 5.90, 0.23, "异常、提前返回都会跳过 delete", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "泄漏", "中间的 return 或异常让 delete 永远执行不到。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "悬垂", "delete 后指针还指着那块已归还的内存。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "二次释放", "两处都 delete 同一块，直接崩。")
callout(s, 0.62, 4.72, 5.90, 0.90,
        [("出路：", {"color": C["note_ink"], "bold": True}),
         ("RAII——让对象析构时自动释放。这是 B07 的核心，也是智能指针（B08）的地基。", {})],
        tone="amber", size=12)
text(s, 0.62, 5.85, 12.08, 0.45,
     "一句话：把「什么时候释放」从程序员的记忆，交给对象的作用域——这就是 RAII 的全部思想。",
     size=12, color=C["gray"])

# ============ 13 数组退化 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 02 · 指针", "数组退化：传进函数的那一下，5 个格子变成 1 个指针")

# 上半：把「退化」画成看得见的过程——5 个连续格子 → 1 个指针盒子
text(s, 0.62, 1.80, 12.08, 0.28,
     "同一份数据 a[5]，在 main 里和传进 f() 之后，编译器看到的东西完全不同：",
     size=12.5, color=C["ink"])

# —— 左侧：main 里，5 个连排格子 ——
text(s, 0.62, 2.18, 5.90, 0.26, "在 main 里：数组是 5 个连排的格子", size=12.5, color=C["blue"], bold=True)
gx, gy, gw, gh = 0.62, 2.55, 1.06, 0.72
for i, v in enumerate(["1", "2", "3", "4", "5"]):
    xx = gx + i * (gw + 0.08)
    rect(s, xx, gy, gw, gh, fill=C["card_bg"], line=C["blue"], line_w=1.25)
    text(s, xx, gy, gw, gh, v, size=17, color=C["navy"], bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.62, 3.38, 5.90, 0.30,
     "sizeof(a) = 5 × 4 = 20 字节  ——  个数写在类型里，数得出来",
     size=12, color=C["ink"], bold=True)

# —— 右侧：函数里，只剩 1 个指针 ——
text(s, 6.81, 2.18, 5.90, 0.26, "传进 f(int a[]) 后：只剩 1 个盒子，装着首格地址", size=12.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.55, 1.30, 0.72, fill=C["card_bg"], line=C["amber2"], line_w=1.25)
text(s, 6.81, 2.55, 1.30, 0.72, "a", size=17, color=C["note_ink"], bold=True,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.28, 2.55, 4.43, 0.72,
     "a 里装的是第 1 个格子的门牌号 &a[0]，不是这 5 个数本身。",
     size=11.5, color=C["ink"], line_spacing=1.3, anchor=MSO_ANCHOR.MIDDLE)
text(s, 6.81, 3.38, 5.90, 0.30,
     "sizeof(a) = 8 字节  ——  量的是盒子本身，20 不见了",
     size=12, color=C["note_ink"], bold=True)

text(s, 6.44, 2.62, 0.34, 0.5, "→", size=20, color=C["blue"], bold=True,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

callout(s, 0.62, 3.82, 12.08, 0.62,
        [("「退化」说的就是这一下：", {"color": C["note_ink"], "bold": True}),
         ("数组交给函数时，把「我一共 5 个」这个信息丢在了门外，只留下一个指向开头的指针。", {})],
        tone="amber", size=12.5)

# 下半：用 sizeof 实测数字说话 + 编译器为什么不拦越界
text(s, 0.62, 4.64, 5.90, 0.26, "亲眼看看 sizeof 怎么说", size=12.5, color=C["blue"], bold=True)
code_block(s, 0.62, 4.98, 5.90, 1.55,
'''int a[5] = {1,2,3,4,5};
printf("%zu", sizeof(a));   // 20
void f(int a[]) {           // 就是 int* a
  printf("%zu", sizeof(a)); // 8
}
f(a);''', size=10, highlight={4})

text(s, 6.81, 4.64, 5.90, 0.26, "丢个数会怎样：编译器不再替你数", size=12.5, color=C["blue"], bold=True)
code_block(s, 6.81, 4.98, 5.90, 1.55,
'''void f(int a[]) {
  a[4];    // 合法：确实是 5 个元素
  a[100];  // 越界，但编译器照样放行
}''', size=10, highlight={3})
text(s, 0.62, 6.62, 12.08, 0.62,
     "因为 f 只拿到门牌号、不知道边界在哪，越界这种错它查不出来——运行时踩了别人的内存才会炸。所以 C++ 更爱用 vector：把个数和数组绑在一起带走，见 A05。",
     size=12, color=C["gray"], line_spacing=1.35)

# ============ 14 PART 03 章节页 ============
part_page(prs, "03", "引用",
          "引用的本质（指针常量）　·　不能为空、不能改绑　·　const 四种组合",
          "拆穿「引用只是别名」这句话背后的真相",
          lecture="A04 · 指针引用与内存分区")

# ============ 15 引用本质 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 引用", "引用的本质：编译期的指针常量")
text(s, 0.62, 1.85, 5.90, 0.23, "从别名到实现", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''int x = 42;
int& r = x;      // r 是 x 的别名
r = 100;         // 改的是 x
// int& r2;       // 错误：引用必须初始化
// int& r3 = r;   // 不是改绑，还是引用 x''', size=10.5, highlight={2,4})
callout(s, 0.62, 4.72, 5.90, 1.05,
        [("底层真相：", {"color": C["note_ink"], "bold": True}),
         ("引用通常实现为「常量指针」T& const，所以不能为空、不能改绑——这是编译期约束。", {})],
        tone="amber", size=12)
text(s, 6.81, 1.85, 5.90, 0.23, "验证：引用占几个字节", size=13.5, color=C["blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 1.55,
'''struct S { int& r; };
std::cout << sizeof(S);  // 8''', size=11, highlight={2})
rect(s, 6.81, 3.95, 5.90, 1.82, fill=C["card_bg"], radius=True)
text(s, 7.00, 4.10, 5.52, 1.55,
     "• 引用在底层通常就是 8 字节的指针\n"
     "• 只是编译器不让为空、不让改绑\n"
     "• 「别名」是语义，「指针常量」是实现\n"
     "• 所以坑清单才说：别以为引用零成本",
     size=11.5, color=C["ink"], line_spacing=1.4)
text(s, 0.62, 6.05, 12.08, 0.42,
     "注意：标准并未规定引用必须占空间；「通常 8 字节」是主流编译器的实现，作为直觉完全够用。",
     size=11.5, color=C["gray"])

# ============ 16 指针与引用对比图（核心资产）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 引用", "指针 vs 引用：同一块内存，两种角色")
pointer_ref_compare(s, 0.62, 1.85, 12.08, h=3.95)
rect(s, 0.62, 5.95, 12.08, 0.65, fill=C["callout_bg"], radius=True)
text(s, 0.82, 6.05, 11.68, 0.45,
     "一句话区分：指针是「另一个盒子」存着地址，引用是「贴在 x 上的标签」——你通过前者绕路，通过后者直达。",
     size=12.5, color=C["blue"], bold=True, anchor=MSO_ANCHOR.MIDDLE)

# ============ 17 const 四种组合 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 03 · 引用", "const 四种组合：从右往左读")
text(s, 0.62, 1.85, 12.08, 0.30,
     "读法口诀：const 修饰它左边最近的；左边没有就修饰右边。", size=12.75, color=C["ink"])
table(s, 0.62, 2.25, 12.08, [3.35, 4.55, 4.18],
      [["写法", "读法", "能否改"],
       ["const int* p", "指向 const int 的指针（p 可改指向）", "不能改 *p，能改 p"],
       ["int* const p", "const 指针，指向 int（指向不可变）", "能改 *p，不能改 p"],
       ["const int* const p", "const 指针，指向 const int", "两个都不能改"],
       ["const int& r", "引用 const int（不可改本体）", "不能改 r"]],
      size=12.5, row_h=0.66)
callout(s, 0.62, 5.75, 12.08, 0.72,
        [("实用结论：", {"color": C["note_ink"], "bold": True}),
         ("函数参数里最常用 const T& ——既不拷贝，又不允许函数改你的对象。", {})],
        tone="amber", size=12.75)
text(s, 0.62, 6.60, 12.08, 0.30,
     "这正是 03 讲「const 引用是默认选择」背后的语法细节——现在你知道它为什么既安全又高效。",
     size=11.25, color=C["gray"])

# ============ 18 PART 04 章节页 ============
part_page(prs, "04", "三类崩溃现场",
          "野指针　·　悬垂指针　·　越界　·　用 ASan 一秒定位",
          "知道了内存分区，才看得懂崩溃是怎么发生的",
          lecture="A04 · 指针引用与内存分区")

# ============ 19 野指针 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 04 · 崩溃现场", "崩溃现场①：野指针")
text(s, 0.62, 1.85, 5.90, 0.23, "指向不确定地址的指针", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''int* p;          // 未初始化，值是随机地址
*p = 42;         // 写到哪里？谁知道
// 正确：int* p = nullptr;''', size=11, highlight={2})
text(s, 6.81, 1.85, 5.90, 0.23, "成因与对策", size=13.5, color=C["blue"], bold=True)
bullet_card(s, 6.81, 2.19, 5.90, 0.92, 1, "没初始化", "局部变量里的指针值是残留的垃圾。")
bullet_card(s, 6.81, 3.23, 5.90, 0.92, 2, "delete 后没置空", "指向已归还内存，成了「悬垂」的特例。")
bullet_card(s, 6.81, 4.27, 5.90, 0.92, 3, "越界写坏邻居", "把别的指针变量覆盖成乱地址。")
callout(s, 0.62, 4.55, 5.90, 0.95,
        [("铁律：", {"color": C["note_ink"], "bold": True}),
         ("指针定义即初始化；不确定就写 nullptr。", {})], tone="amber", size=12.25)
text(s, 0.62, 5.82, 12.08, 0.42,
     "野指针最阴险的地方是「有时能跑对」——它恰好指到合法内存，问题被掩盖到最糟糕的时刻爆发。",
     size=12, color=C["gray"])

# ============ 20 悬垂指针 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 04 · 崩溃现场", "崩溃现场②：悬垂指针（返回局部地址）")
text(s, 0.62, 1.85, 5.90, 0.23, "经典错误：返回局部变量的地址", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.35,
'''int* bad() {
  int x = 42;      // x 在栈上
  return &x;       // 函数返回后 x 已销毁
}
int* p = bad();
*p = 10;           // 写一个已经不存在的地方''', size=10.5, highlight={3,6})
text(s, 6.81, 1.85, 5.90, 0.23, "为什么会这样", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.19, 5.90, 2.35, fill=C["card_bg"], radius=True)
text(s, 7.00, 2.35, 5.52, 2.05,
     "• 局部变量活在栈帧里\n"
     "• 函数一返回，栈帧被回收\n"
     "• 那块内存随时可能被下一个函数覆盖\n"
     "• 编译器通常会警告 returning address of local variable",
     size=11.5, color=C["ink"], line_spacing=1.4)
callout(s, 0.62, 4.72, 12.08, 0.78,
        [("正解：", {"color": C["note_ink"], "bold": True}),
         ("要「逃出函数」的对象放堆上（new / 智能指针），或按值返回让编译器搬走。", {})],
        tone="amber", size=12.25)
text(s, 0.62, 5.70, 12.08, 0.60,
     "这条直接对应坑清单「返回局部变量的地址」——它和野指针的区别是：这里地址曾经合法，只是生命周期结束了。",
     size=12, color=C["gray"])

# ============ 21 越界 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "PART 04 · 崩溃现场", "崩溃现场③：越界")
text(s, 0.62, 1.85, 5.90, 0.23, "数组线下标访问", size=13.5, color=C["blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 2.10,
'''int a[5] = {1,2,3,4,5};
a[5] = 99;      // 越界！合法下标 0..4
// a[-1]、循环条件写 <= 都是常见越界''', size=11, highlight={2})
text(s, 6.81, 1.85, 5.90, 0.23, "为什么危险", size=13.5, color=C["blue"], bold=True)
rect(s, 6.81, 2.19, 5.90, 2.10, fill=C["card_bg"], radius=True)
text(s, 7.00, 2.35, 5.52, 1.85,
     "• C++ 不做边界检查，越界写会踩到相邻内存\n"
     "• 可能改坏别的变量，也可能直接段错误\n"
     "• 栈上的越界甚至能覆盖返回地址（安全问题）\n"
     "• 用 at()、vector::at() 才有检查",
     size=11.25, color=C["ink"], line_spacing=1.4)
callout(s, 0.62, 4.55, 12.08, 0.95,
        [("机器人场景：", {"color": C["note_ink"], "bold": True}),
         ("读一帧 360 点激光却按 361 点循环，是真实会发生的越界——用 size() 而不是写死数字。", {})],
        tone="amber", size=12.25)
text(s, 0.62, 5.75, 12.08, 0.45,
     "越界、野指针、悬垂三者常常连锁：一次越界写，就可能制造出一个野指针。",
     size=12, color=C["gray"])

# ============ 22 代码演示②：ASan（关键页）============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["navy"])
head(s, "PART 04 · 关键页", "别猜，用 ASan 一秒定位 use-after-free", keypage=True)
text(s, 0.62, 1.85, 5.90, 0.23, "故意写错的 4 行代码", size=13.5, color=C["pale_blue"], bold=True)
code_block(s, 0.62, 2.19, 5.90, 1.75,
'''int main() {
  int* p = new int(42);
  delete p;
  std::cout << *p;   // 用已释放内存
}''', size=11, highlight={4})
text(s, 0.62, 4.10, 5.90, 0.23, "编译命令", size=13.5, color=C["pale_blue"], bold=True)
code_block(s, 0.62, 4.42, 5.90, 0.92,
'''g++ -g -fsanitize=address uaf.cpp -o uaf''', size=10.5)
callout(s, 0.62, 5.50, 5.90, 1.10,
        [("调试哲学：", {"color": "FFC107", "bold": True}),
         ("让工具告诉你哪一行出错，别靠 printf 猜。gdb 看崩溃现场，ASan 直接点名。", {})],
        tone="blue", size=12)
text(s, 6.81, 1.85, 5.90, 0.23, "ASan 实测输出（本机运行）", size=13.5, color=C["pale_blue"], bold=True)
code_block(s, 6.81, 2.19, 5.90, 2.55,
'''ERROR: AddressSanitizer:
  heap-use-after-free
READ of size 4 at 0x502000000010
  #0 in main uaf.cpp:5
freed by thread T0 here:
  #1 in main uaf.cpp:4''', size=10)
rect(s, 6.81, 4.90, 5.90, 1.70, fill="123A6E", radius=True)
text(s, 6.99, 5.02, 5.54, 1.48,
     "ASan 一眼给出：错误类型（use-after-free）、读的位置（:5）、释放的位置（:4）。这就是「让工具说话」。",
     size=12, color=C["white"], line_spacing=1.3)

# ============ 23 常见错误清单 ============
pitfalls(prs, [
    ("返回局部变量的地址", "栈帧返回即销毁，地址悬垂；按值返回或放堆上。"),
    ("delete 后继续用", "delete 不会置空指针；释放后立刻 p = nullptr。"),
    ("把引用当成零成本", "引用底层通常是 8 字节指针，不能为空、不能改绑是编译期约束。"),
    ("指针未初始化", "局部指针值是随机地址；定义即写 nullptr。"),
    ("数组越界 / 退化后算长度", "用 size() 与 at()；别在退化的数组上 sizeof 求长度。"),
])

# ============ 24 动手任务 ============
tasks(prs, [
    ("打印四区地址 + 画内存图",
     "写一个程序，分别取局部变量、static 局部、全局变量、new 出来的变量、字符串常量的地址并打印；对照打印结果，把每个变量落到「内存四区图」的正确分区上。",
     "验收：能说清静态局部变量和全局变量的地址为什么挨在一起。"),
    ("用 ASan 抓一次 use-after-free",
     "故意写一段「new → delete → 再用」的代码，先用普通 g++ 编译运行看现象，再用 -fsanitize=address 编译，记录 ASan 报出的读位置和释放位置。",
     "验收：能指出报错中的行号分别对应哪两句代码。"),
], "任务 2 留着——B07 讲 RAII 时，你会看到同样的 bug 如何用一行 unique_ptr 从根本上消失。")

# ============ 25 小结 ============
s = blank(prs); rect(s, 0, 0, W, H, fill=C["white"])
head(s, "本讲收尾", "本讲小结：一张图，两个盒子，三类崩溃")
bullet_card(s, 0.62, 1.88, 5.92, 1.45, 1, "一张图",
            "内存四区：代码/全局/栈/堆，各区放什么、谁分配、活多久——后面 20 讲的底图。")
bullet_card(s, 6.79, 1.88, 5.92, 1.45, 2, "两个盒子",
            "指针是独立盒子存地址；引用是别名贴纸，底层是指针常量、占 8 字节。")
bullet_card(s, 0.62, 3.48, 5.92, 1.45, 3, "四类组合",
            "const 与指针/引用的组合从右往左读；函数参数默认 const T&。")
bullet_card(s, 6.79, 3.48, 5.92, 1.45, 4, "三类崩溃",
            "野指针、悬垂、越界；用 gdb 看现场、ASan 直接点名。")
rect(s, 0.62, 5.20, 12.08, 0.90, fill=C["callout_bg"], radius=True)
text(s, 0.85, 5.34, 11.62, 0.62,
     "一句话：这一讲把「变量活在哪、活多久」讲清楚了。下一讲 A05 进入数组、vector 与 CMake 最小工程——把数据装进容器，把文件编成工程。",
     size=12.75, color=C["blue"], line_spacing=1.3)

# ============ 26 下一讲预告 ============
next_page(prs, 5, "数组、字符串、vector 与 CMake",
          ["容器：std::array、std::string、std::vector 的 size/capacity 与扩容。",
           "PART 02 引入 CMake 最小工程：四个命令 + out-of-source 构建。",
           "从这一讲起，所有练习都用 CMake 组织，不再裸写 g++。"],
          ["vector", "reserve", "CMake", "target"],
          module="模块 A 入门")

out = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP", "04-指针引用与内存分区.pptx")
out = os.path.abspath(out)
prs.save(out)
print("saved:", out, "slides:", len(prs.slides._sldIdLst))
