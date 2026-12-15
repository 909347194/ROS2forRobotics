# -*- coding: utf-8 -*-
"""给本轮新增的页面补演讲备注。

新增页由 tools/patch_09.py / patch_10.py / patch_11.py 插入，
插入时无法携带 notes（克隆页不复制备注），这里统一补齐。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pptx import Presentation

BASE = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP")

# (文件名, 页码(1基), 备注)
NOTES = [
    # ---------- 05 讲 ----------
    ("05-数组字符串vector与CMake.pptx", 8,
     "string 接口速查这一页，定位是「按用途查」，不是要求背。"
     "重点讲三组：① find 找不到返回 npos（18446744073709551615），跟 -1 比是错的；"
     "② substr 越界抛 std::out_of_range，不静默截断；"
     "③ compare 返回三态（-13 / 0 / +13），不是 bool。"
     "最后一列是实测行为与坑，可以让学生挑自己最常用的两行记住，其余当字典翻。"),

    # ---------- 09 讲 ----------
    ("09-继承多态与接口.pptx", 11,
     "这一页是本讲最容易讲错的地方。派生类里写了一个同名函数，基类那一组重载就全被挡住了——"
     "这叫隐藏，不叫重写。重写只发生在虚函数且签名一致时。"
     "现场可以问一句：d.g(1) 为什么编译不过？答案不是「参数类型不对」，而是名字查找在 Derived 里"
     "只找到了 Derived::g(double)，基类那组根本没进入查找范围。"
     "错误信息只提 Derived::g(double)，一个字都不提被隐藏的 Base::g(int)——这个细节要讲出来。"),
    ("09-继承多态与接口.pptx", 12,
     "using 的作用要讲准：它不是「继承同名成员」，而是把基类那组重载重新放进派生类的查找范围。"
     "所以 f.g(1) 回到 Base::g(int)，f.g(1.5) 走 Fixed::g(double)——派生类自己的版本仍然优先。"
     "静态成员是另一回事：同名静态成员完全是两份独立计数器，改 Derived 不影响 Base，"
     "而且必须类外定义 int D::counter = 100;。这一点 ROS2 源码里也常见。"),

    # ---------- 10 讲 ----------
    ("10-模板与泛型.pptx", 17,
     "先讲局限，再讲解法，顺序不要反。模板不是万能的：类型推导会冲突、非类型参数只能是编译期常量、"
     "报错一旦深了就没法读。这三条正是 concepts 存在的理由。"
     "现场把 max_of(3, 5.0) 的错误念一遍：no matching function for call to 'max_of(int, double)'，"
     "deduction/substitution failed——注意它没说「参数不匹配」，说的是「推导失败」，这就是要点。"),

    # ---------- 11 讲 ----------
    ("11-STL容器与算法.pptx", 14,
     "这一页是算法总览，四组：查、算、改、归。原来只列了 12 个高频算法，现在补到 22 个，"
     "覆盖了集合三件套和二分全家桶。提醒学生：这页是地图，不是要求背——"
     "真正的用法在后面几页和实战页。"),
    ("11-STL容器与算法.pptx", 18,
     "这一页讲的是「用错不报错」的坑。remove_if 返回新 end，元素一个没删，必须配 erase 才真删；"
     "replace 返回 void，接它的写法直接编译不过；binary_search 只答「在不在」，答「在哪」要用 lower_bound。"
     "三个都不产生运行时错误——程序照样跑，只是结果和你以为的不一样。"
     "现场演示 remove_if 之后 v.size() 还是 6，这个数字最能说明问题。"),
    ("11-STL容器与算法.pptx", 19,
     "二分的前提是「已排序」，这一条要反复强调：在未排序数组上跑 binary_search 是未定义行为，"
     "本机实测返回了 false，但这只是碰巧，不能依赖。"
     "集合算法要两个已排序区间，结果用 back_inserter 收集。"
     "机器人场景很实：两个传感器覆盖范围求交、栅格地图求差，直接对应 set_intersection 和 set_difference。"),
    ("11-STL容器与算法.pptx", 20,
     "内建函数对象是「读存量代码要认得」，不是「现在要写」。ROS2 和一些老库里还能看到 "
     "std::greater<int>()、std::plus<int>() 这类写法。"
     "重点提两个细节：C++17 起 not1 已弃用，改用 not_fn；C++20 之后 lambda 已经全面覆盖，"
     "新代码直接写 lambda 就行。别让学生去背这些仿函数的名字。"),
]


def main():
    by_file = {}
    for fname, page, note in NOTES:
        by_file.setdefault(fname, []).append((page, note))

    for fname, items in by_file.items():
        path = os.path.join(BASE, fname)
        prs = Presentation(path)
        for page, note in items:
            s = prs.slides[page - 1]
            s.notes_slide.notes_text_frame.text = note
        prs.save(path)
        print(f"{fname}: 补 {len(items)} 页备注")


if __name__ == "__main__":
    main()
