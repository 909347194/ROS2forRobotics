# -*- coding: utf-8 -*-
"""给 10-模板与泛型.pptx 补一页：模板的三个局限，以及 concepts 为什么存在。

对应 docs/LearningCPP/附录C-与AnkerLeng讲义对照分析.md 的 P3 项。
本讲原本没有生成器脚本，故用 tools/slide_inserter.py 克隆同讲现有页型插入。

实测来源：tools/supplement_lab/template_probe.cpp、deduce_err.cpp（g++ 13.3）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from slide_inserter import SlideInserter

PPTX = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                     "10-模板与泛型.pptx")

# 页型母版：p16「左代码框 + 右侧三组卡片 + 底部结论条」
TPL = 15


def build():
    ins = SlideInserter(PPTX)
    n0 = len(ins.prs.slides)

    # 插在 p16（concepts）之后
    a = TPL + 1
    ins.clone_from(TPL, a)

    ins.set_text(a, 0, "PART 03 · 局限")
    ins.set_text(a, 1, "模板的三个局限：所以才有了 concepts")
    ins.set_multiline(a, 4, [
        "template <typename T>",
        "T max_of(T a, T b) { return a > b ? a : b; }",
        "",
        "max_of(3, 5);     // OK",
        "max_of(3, 5.0);   // 编译失败：",
        "// no matching function for call to",
        "//   'max_of(int, double)'",
        "//   deduction/substitution failed",
    ])

    # 右侧三张卡片：母版形状 5/6/7、8/9/10、11/12/13
    ins.set_text(a, 6, "局限 1 · 推导冲突")
    ins.set_text(a, 7, "两个实参类型不同，T 推不出唯一解")
    ins.set_text(a, 9, "局限 2 · 参数须编译期定")
    ins.set_text(a, 10, "非类型模板参数只能是编译期常量")
    ins.set_text(a, 12, "局限 3 · 报错难读")
    ins.set_text(a, 13, "几十层实例化展开，看不出哪出错")

    ins.set_text(a, 15, "concepts 把这三条变成可读的约束：写清「T 要满足什么」，编译器在模板入口处把关，而不是让你读推导失败。")

    # 版面：代码框加高，右侧卡片拉开，结论条下移
    ins.set_geom(a, 3, height=3.95)
    ins.set_geom(a, 4, height=3.95)
    for k in range(3):
        ins.set_geom(a, 5 + k * 3, top=2.25 + k * 1.28, height=1.18)
        ins.set_geom(a, 6 + k * 3, top=2.43 + k * 1.28)
        ins.set_geom(a, 7 + k * 3, top=2.80 + k * 1.28)
    # 结论条下移到 6.30，避免压住第三张卡片
    ins.set_geom(a, 14, top=6.30, height=0.60)
    ins.set_geom(a, 15, top=6.44, height=0.36)

    ins.save()
    print(f"10 讲：{n0} 页 → {len(ins.prs.slides)} 页")


if __name__ == "__main__":
    build()
