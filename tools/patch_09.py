# -*- coding: utf-8 -*-
"""给 09-继承多态与接口.pptx 补两页：同名成员的三种命运（隐藏 / 重写 / 重载）。

对应 docs/LearningCPP/附录C-与AnkerLeng讲义对照分析.md 的 P1 建议。
本讲原本没有生成器脚本，故用 tools/slide_inserter.py 克隆同讲现有页型插入，
保证字体（Noto Sans SC）、配色与几何与全讲一致。

实测来源：tools/supplement_lab/inherit_probe.cpp（g++ 13.3 -std=c++17）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from slide_inserter import SlideInserter

PPTX = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                     "09-继承多态与接口.pptx")

# 页型母版：p10「左代码 + 右要点 + 底部结论条」
TPL = 9


def build():
    ins = SlideInserter(PPTX)
    n0 = len(ins.prs.slides)

    # ================= 新页 1：三种命运 =================
    # 插在 p10（override/final 关键字）之后
    a = TPL + 1
    ins.clone_from(TPL, a)

    ins.set_text(a, 0, "PART 02 · 名字查找")
    ins.set_text(a, 1, "同名成员的三种命运：隐藏、重写、重载")
    ins.set_multiline(a, 3, [
        "struct Base {",
        "  void g(int)    { }   // 重载 1",
        "  void g(double) { }   // 重载 2",
        "  virtual void speak() const {}",
        "  static int counter;",
        "};",
        "struct Derived : Base {",
        "  void g(double) { }      // 隐藏上面两个",
        "  void speak() const override {}  // 重写",
        "  static int counter;     // 隐藏静态成员",
        "};",
    ])
    ins.set_text(a, 5, "三个名字各走各的路")
    ins.set_multiline(a, 6, [
        "✓ 隐藏：派生类有同名成员，基类",
        "   全部同名重载一并被挡住",
        "✓ 重写：覆盖基类虚函数且签名一致，",
        "   否则只是隐藏",
        "✓ 重载：同作用域同名不同参",
        "✓ 同名静态成员是隐藏，不是继承",
    ])
    ins.set_text(a, 8, "Derived d; d.g(1); 编译报错「cannot convert int to ...」，只提 Derived::g(double)——名字查找在编译期：在哪个类里找到，就用那个类的重载集合。")

    # ================= 新页 2：using 解法 + 静态成员 =================
    b = a + 1
    ins.clone_from(TPL, b)

    ins.set_text(b, 0, "PART 02 · 解除隐藏")
    ins.set_text(b, 1, "using 恢复可见性：同名静态成员是两个独立计数器")
    ins.set_multiline(b, 3, [
        "struct Fixed : Base {",
        "  using Base::g;      // 基类重载重新可见",
        "  void g(double) { }  // 派生版",
        "};",
        "",
        "Fixed f;",
        "f.g(1);      // Base::g(int)     ← using 恢复",
        "f.g(1.5);    // Fixed::g(double) ← 派生版优先",
        "",
        "struct D : Base { static int counter; };",
        "int D::counter = 100;  // 必须类外定义",
    ])
    ins.set_text(b, 5, "本机实测输出")
    ins.set_multiline(b, 6, [
        "✓ f.g(1)   → Base::g(int)",
        "✓ f.g(1.5) → Fixed::g(double)",
        "✓ Base::counter    = 0",
        "✓ Derived::counter = 100",
        "✓ 改 Derived 不影响 Base：两个计数器",
    ])
    ins.set_text(b, 8, "using 不是「继承同名成员」，而是把基类那组重载重新放进派生类的查找范围——派生类自己的版本仍然优先。同名静态成员则是两份独立计数器。")

    # 版面微调：代码框加高，底部结论条下移并允许两行
    for idx in (a, b):
        ins.set_geom(idx, 3, height=2.72)      # 代码框 2.36 -> 2.72
        ins.set_geom(idx, 4, height=2.72)      # 右侧卡片同步加高
        ins.set_geom(idx, 6, top=2.83, height=2.05)
        ins.set_geom(idx, 7, top=5.14, height=0.86)   # 结论条底色块下移
        ins.set_geom(idx, 8, top=5.32, height=0.56)   # 结论条文字跟随

    ins.save()
    print(f"09 讲：{n0} 页 → {len(ins.prs.slides)} 页")


if __name__ == "__main__":
    build()
