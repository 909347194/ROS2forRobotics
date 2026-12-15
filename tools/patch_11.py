# -*- coding: utf-8 -*-
"""给 11-STL容器与算法.pptx 补三页：算法返回值陷阱 / 集合算法三件套 / 内建函数对象。

对应 docs/LearningCPP/附录C-与AnkerLeng讲义对照分析.md 的 P1、P2 建议。
本讲原本没有生成器脚本，故用 tools/slide_inserter.py 克隆同讲现有页型插入，
保证字体（Noto Sans SC）、配色与几何与全讲一致。

实测来源：tools/supplement_lab/stl_probe.cpp（g++ 13.3 -std=c++17）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from slide_inserter import SlideInserter

PPTX = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                     "11-STL容器与算法.pptx")

# 页型母版：p17「左代码框 + 右侧三组卡片」
TPL = 16


def card(ins, idx, base, title, desc):
    """把右侧第 n 组卡片的标题与说明换成新内容（base=0/1/2）。

    p17 母版的 3 组卡片形状分布：底色块 5/8/11，标题 6/9/12，说明 7/10/13。
    """
    ins.set_text(idx, 6 + base * 3, title)
    ins.set_text(idx, 7 + base * 3, desc)


def build():
    ins = SlideInserter(PPTX)
    n0 = len(ins.prs.slides)

    # ---------- 修正 p14 标题：不再是「12 个」 ----------
    ins.set_text(13, 1, "标准算法按用途分四组：查、算、改、归")
    ins.set_multiline(13, 5, [
        "find · find_if · count_if · any_of",
        "binary_search · lower_bound · equal_range",
        "adjacent_find（找相邻重复）",
    ])
    ins.set_multiline(13, 8, [
        "transform · copy_if · remove_if",
        "replace · replace_if",
        "集合三件套见下一页",
    ])
    ins.set_multiline(13, 11, [
        "sort · min_element · max_element",
        "lower_bound · upper_bound",
        "accumulate · fill · for_each",
    ])
    ins.set_multiline(13, 14, [
        "merge · copy · swap",
        "set_intersection / union / difference",
        "每个算法的返回类型都不同，见下页",
    ])
    ins.set_text(13, 16, "算法接收迭代器区间，自定义行为通过谓词或可调用对象传入；返回值的含义各不相同——用错会静默出错。")

    # ================= 新页 A：算法返回值陷阱 =================
    a = TPL + 1
    ins.clone_from(TPL, a)
    ins.set_text(a, 0, "PART 02 · 返回值陷阱")
    ins.set_text(a, 1, "三个算法的返回值：用错不报错，只是结果不对")
    ins.set_multiline(a, 4, [
        "std::vector<int> v{1,2,3,4,5,6};",
        "",
        "// remove_if：返回新 end，元素没删",
        "auto it = std::remove_if(v.begin(), v.end(),",
        "    [](int x){ return x % 2 == 0; });",
        "// v.size() 仍是 6；要真删必须：",
        "v.erase(it, v.end());",
        "",
        "// replace：返回 void，只原地改",
        "std::replace(v.begin(), v.end(), 0, -1);",
    ])
    card(ins, a, 0, "remove_if", "返回新 end；不 erase 就没删")
    card(ins, a, 1, "replace", "返回 void，改不了长度")
    card(ins, a, 2, "binary_search", "只答在不在；答「在哪」用 lower_bound")
    ins.set_geom(a, 4, height=3.95)

    # ================= 新页 B：二分与集合算法 =================
    b = a + 1
    ins.clone_from(TPL, b)
    ins.set_text(b, 0, "PART 02 · 二分与集合")
    ins.set_text(b, 1, "二分的前提是「已排序」；集合算法要两个已排序区间")
    ins.set_multiline(b, 4, [
        "// 前提：区间已按同一规则升序",
        "std::vector<double> s{0.1,0.5,0.9,1.5,2.5};",
        "",
        "// 只答「在不在」",
        "bool in = std::binary_search(s.begin(),",
        "                          s.end(), 0.5);",
        "// in = true",
        "",
        "// 答「在哪」",
        "auto lb = std::lower_bound(s.begin(),",
        "                           s.end(), 1.0);",
        "// *lb = 1.5, 位置 = 3",
    ])
    card(ins, b, 0, "binary_search", "前提已排序，否则是未定义行为")
    card(ins, b, 1, "lower_bound", "第一个不小于值的位置，O(log n)")
    card(ins, b, 2, "set_intersection", "交集；另有 union / difference")
    ins.set_geom(b, 4, height=3.95)

    # ================= 新页 C：内建函数对象 =================
    c = b + 1
    ins.clone_from(TPL, c)
    ins.set_text(c, 0, "PART 03 · 内建函数对象")
    ins.set_text(c, 1, "内建函数对象：读存量 ROS2 代码要认得，新代码不必用")
    ins.set_multiline(c, 4, [
        "std::sort(v.begin(), v.end(),",
        "          std::greater<int>());  // 降序",
        "",
        "std::transform(p.begin(), p.end(), q.begin(),",
        "    q.begin(), std::plus<int>()); // p + q",
        "",
        "std::negate<int>()(5)         // -5",
        "std::not_fn(is_positive)(-5)  // true",
        "// not1 已弃用，C++17 起改用 not_fn",
    ])
    card(ins, c, 0, "greater / less", "关系仿函数：排序比较规则")
    card(ins, c, 1, "plus / negate", "算术仿函数：逐元素运算")
    card(ins, c, 2, "not_fn", "逻辑取反；not1 在 C++17 已弃用")
    ins.set_geom(c, 4, height=3.95)

    # 三页统一：从 p14 复制底部结论条（底色块 + 文字），删掉原来的第 4 组卡片
    for idx, txt in (
        (a, "本机实测（g++ 13.3）：remove_if 后 size 仍是 6、新 end 在位置 3；replace 返回 void，接它的写法直接编译不过。三者都不报错，只是结果与你以为的不一样。"),
        (b, "集合算法要两个已排序区间：set_intersection(a, b) 求交、set_union 求并、set_difference 求差。实测 A={1,3,5,7,9}、B={2,3,5,8} 得交集 {3,5}、并集 {1,2,3,5,7,8,9}、差集 {1,7,9}。"),
        (c, "本机实测：greater<int>() 降序得 5 4 3 1 1；plus<int>() 得 11 22 33；not_fn 取反为 true。C++20 起 lambda 已全面覆盖，新代码直接写 lambda。"),
    ):
        # 右侧三张卡片：加高到 1.18 并拉开间距，填满右栏
        for k in range(3):
            ins.set_geom(idx, 5 + k * 3, top=2.30 + k * 1.36, height=1.24)
            ins.set_geom(idx, 6 + k * 3, top=2.50 + k * 1.36)
            ins.set_geom(idx, 7 + k * 3, top=2.88 + k * 1.36)
        # 左侧代码框底色块同步加高
        ins.set_geom(idx, 3, height=3.95)
        # 从 p14 复制底部结论条两个形状（底色块 + 文字），上移到 6.28
        bg = ins.copy_shape(13, 15, idx)
        tx = ins.copy_shape(13, 16, idx)
        ins.set_text(idx, tx, txt)
        ins.set_geom(idx, bg, top=6.28, height=0.62)
        ins.set_geom(idx, tx, top=6.40, height=0.42)

    ins.save()
    print(f"11 讲：{n0} 页 → {len(ins.prs.slides)} 页")


if __name__ == "__main__":
    build()
