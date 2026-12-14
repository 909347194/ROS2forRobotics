# -*- coding: utf-8 -*-
"""audit_code.py —— 把课件里的每个代码块抽出来,用真编译器过一遍。

用法:
    python3 audit_code.py                  # 全部
    python3 audit_code.py 04 08 14         # 只查这几讲
    python3 audit_code.py 04 --show        # 连通过的一起打印

分类(不是「编不过就是错」):
    OK       补上通用头文件后直接编过
    OK(f)    需要包一层函数体才编过 —— 片段
    ROS      引用了 rclcpp/tf2 等,本机无 ROS2,记为未验证
    NUZ      输出/目录树/伪代码,不是源码
    CTX      只有「未声明的名字」这类缺上下文错误 —— 片段,不算错
    SYN      **语法错误** —— 这才是页面上要修的东西(少分号、括号不配对…)
    SEM      **语义错误** —— 类型不匹配、重载不存在等,也是要修的
"""
import glob
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs", "LearningCPP")
MONO = {"Consolas", "Menlo", "Courier New", "Monaco"}
CXX = ["g++", "-std=c++20", "-fsyntax-only", "-w"]

PRELUDE = """#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
#include <cassert>
#include <chrono>
#include <cmath>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <deque>
#include <functional>
#include <future>
#include <iomanip>
#include <iostream>
#include <list>
#include <map>
#include <memory>
#include <mutex>
#include <numeric>
#include <optional>
#include <queue>
#include <random>
#include <set>
#include <sstream>
#include <stack>
#include <stdexcept>
#include <string>
#include <string_view>
#include <thread>
#include <tuple>
#include <type_traits>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <variant>
#include <vector>
using namespace std;
"""

ROS_HINT = re.compile(r"rclcpp|tf2|nav_msgs|geometry_msgs|sensor_msgs|"
                      r"pluginlib|ament_|rclcpp_components|lifecycle|"
                      r"create_publisher|create_subscription|create_service|"
                      r"create_client|on_configure|on_activate")
NUZ_HINT = re.compile(r"^(\.\.|\||\+--|└|├|─|\$ |# )|^\s*\d+\s+(fatal|error)|"
                      r"^\s*\$ |cmake |ros2 |colcon ")
CTX_RE = re.compile(r"undeclared identifier|unknown type name|"
                    r"no member named|no matching (function|constructor)|"
                    r"not declared|no viable|does not name a type|"
                    r"too few arguments to function|excess elements|"
                    r"no template named|implicit instantiation of undefined|"
                    r"call to (non-static )?member function|private within this context|"
                    r"no type named|incomplete type|member access into incomplete")
SYN_RE = re.compile(r"expected ';' after|expected expression|expected '\}'|"
                    r"extraneous closing|expected unqualified-id|"
                    r"function definition is not allowed here|"
                    r"expected ':'|expected '\)'|expected '\{'|"
                    r"extraneous '")
SEM_RE = re.compile(r"no match for|invalid conversion|cannot convert|ambiguous|"
                    r"must be lvalue|discards qualifiers|redefinition|"
                    r"invalid operands|assigning to|"
                    r"lvalue required|dereferencing|"
                    r"no known conversion")


def is_code(shape):
    if not shape.has_text_frame:
        return False
    for para in shape.text_frame.paragraphs:
        for r in para.runs:
            if (r.font.name or "") in MONO:
                return True
    return False


def strip_lineno(text):
    out = []
    for ln in text.split("\n"):
        m = re.match(r"^\s{0,2}(\d{1,2}) (.*)$", ln)
        out.append(m.group(2) if m else ln)
    return "\n".join(out)


def extract(pptx):
    prs = Presentation(pptx)
    blocks = []
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if is_code(sh):
                src = strip_lineno(sh.text_frame.text).rstrip().strip("\n")
                if src.strip():
                    blocks.append((i, src))
    return blocks


def _try(code):
    with tempfile.NamedTemporaryFile("w", suffix=".cpp", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        r = subprocess.run(CXX + [path], capture_output=True, text=True, timeout=120)
        return r.returncode == 0, r.stderr
    finally:
        os.unlink(path)


def classify(src):
    if ROS_HINT.search(src):
        return "ROS", ""
    if NUZ_HINT.search(src):
        return "NUZ", ""
    body = PRELUDE + "\n" + src
    variants = [
        ("OK", body),
        ("OK(f)", body + "\nint __main_unused() { return 0; }"),
        ("OK(f)", PRELUDE + "\nvoid __frag(){\n" + src + "\n}\nint main(){__frag();}"),
    ]
    # 用「最宽容的那一档」的报错来定性：包了函数体还报语法错，才真是语法错。
    last_err = ""
    first_err = ""
    for tag, code in variants:
        ok, err = _try(code)
        if ok:
            return tag, ""
        e = next((l for l in err.split("\n") if "error" in l), err[:120])
        if not first_err:
            first_err = e
        last_err = e
    first_err = last_err
    if SYN_RE.search(first_err):
        return "SYN", first_err
    if SEM_RE.search(first_err):
        return "SEM", first_err
    return "CTX", first_err


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show = "--show" in sys.argv
    files = sorted(glob.glob(os.path.join(DOCS, "*.pptx")))
    if args:
        files = [f for f in files if os.path.basename(f)[:2] in args]

    jobs = []
    for f in files:
        for no, src in extract(f):
            jobs.append((os.path.basename(f), no, src))

    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(lambda j: classify(j[2]), jobs))

    stats = {}
    problems = []
    cur = None
    for (name, no, src), (st, err) in zip(jobs, results):
        stats[st] = stats.get(st, 0) + 1
        if name != cur:
            print("\n=== %s" % name)
            cur = name
        if st in ("SYN", "SEM"):
            problems.append((name, no, src, st, err))
            print("  p%-3d %s  %s" % (no, st, err[:150]))
        elif show:
            print("  p%-3d %s" % (no, st))

    print("\n--- 共 %d 块:" % len(jobs), ", ".join("%s=%d" % kv for kv in sorted(stats.items())))
    print("--- 需要修的 %d 处" % len(problems))
    for name, no, src, st, err in problems:
        print("\n[%s p%d] %s\n%s\n  >>> %s" % (name, no, st, src[:800], err[:200]))


if __name__ == "__main__":
    main()