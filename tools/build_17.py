"""生成 17-CMake依赖导出与ament.pptx（D17，28 页，README 现行轻骨架）。

内容主线：一个库要过四道关 —— 编出来、装出去、导出配置、被别人 find_package 到。
所有命令与输出均在本机实跑（CMake 3.28.3 / g++ 13.3 / gtest 1.14），
唯一未跑的是 ROS2 部分（本环境无 ROS2 安装），那几页的 CMakeLists 取自 Jazzy 官方模板。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "17-CMake依赖导出与ament.pptx")
prs = new_deck()
LEC = "17"
AMBER = "C05621"


# ---------------- 本讲专用绘制 helper ----------------
def arrow(s, x, y, w=0.34, h=0.24, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def stage_box(s, x, y, w, h, num, title, sub, accent=None):
    accent = accent or C["blue"]
    rect(s, x, y, w, h, fill=C["card_bg"], line=C["line"], radius=True)
    rect(s, x, y, w, 0.055, fill=accent)
    text(s, x + 0.16, y + 0.16, 0.42, 0.30, num, size=13, color=accent, bold=True)
    text(s, x + 0.62, y + 0.16, w - 0.75, 0.30, title, size=12.5, color=C["ink"], bold=True)
    text(s, x + 0.16, y + 0.52, w - 0.30, 0.44, sub, size=9.6, color=C["gray"],
         line_spacing=1.2)


def tree_block(s, x, y, w, h, rows, size=9.8, label="目录树"):
    """目录树：rows = [(文本, 类型)]，类型 dir / file / note / hl"""
    rect(s, x, y, w, h, fill="F5F7FA", line=C["line"])
    text(s, x + 0.18, y + 0.09, w - 0.3, 0.22, label, size=9.0,
         color=C["gray_foot"], bold=True)
    items = []
    for t, kind in rows:
        col = {"dir": C["blue"], "file": C["ink"], "note": C["gray_foot"],
               "hl": AMBER}[kind]
        bold = kind in ("dir", "hl")
        items.append(([(t, {"font": MONO, "size": size, "color": col,
                            "bold": bold})], {}))
    paras(s, x + 0.18, y + 0.36, w - 0.30, h - 0.44, items, gap=1.5,
          line_spacing=1.16)


# ============ 01 封面 + 目录 ============
cover_contents(prs, LEC, "CMake 进阶：依赖、导出与 ament 对接",
               "05 讲已经会用 CMake 编自己的程序；这一讲只回答一句话：我写的库，怎么让别人 find_package 到",
               [("依赖怎么找进来", "find_package 两种模式 · pkg-config · FetchContent · 静态库与动态库"),
                ("把库导出给别人用", "install(TARGETS EXPORT) · Config.cmake · 版本兼容 · 命名空间"),
                ("链接属性怎么传播", "PRIVATE / PUBLIC / INTERFACE · 链接顺序 · 符号可见性"),
                ("与 ROS2 对接", "ament_cmake 是什么 · 两种依赖写法 · 消息接口 · colcon 工作空间"),
                ("质量工具", "gtest 与 ctest · clang-format / clang-tidy · GitHub Actions")],
               module="MODULE D · 工程能力")

# ============ 02 主线：四道关 ============
s = blank(prs); y = body_head(s, "全景", "一个库要过四道关，缺一环就断在最后一关", lecture=LEC)
stages = [("01", "编出来", "add_library(laser_lib …)\n得到 liblaser_lib.a", C["blue"]),
          ("02", "装出去", "install(TARGETS …)\n落到 prefix/lib 与 include", "0F766E"),
          ("03", "导出配置", "install(EXPORT …)\n生成 laser_libConfig.cmake", "6A5ACD"),
          ("04", "被别人找到", "find_package(laser_lib)\n链接 laser_lib::laser_lib", AMBER)]
for i, (n, t, d, col) in enumerate(stages):
    bx = 0.62 + i * 3.11
    stage_box(s, bx, 1.46, 2.80, 1.20, n, t, d, accent=col)
    if i < 3:
        arrow(s, bx + 2.83, 1.92, w=0.24)

rect(s, 0.62, 2.86, 12.08, 0.42, fill=C["callout_bg"], radius=True)
text(s, 0.86, 2.94, 11.6, 0.28,
     "前三关都在「库的作者」这边，第四关在「库的用户」那边 —— 而报错永远只出现在第四关。",
     size=11.8, color=C["blue"], bold=True)

text(s, 0.62, 3.48, 6.00, 0.28, "所以排查顺序是倒着来的", size=12.5, color=C["navy"], bold=True)
back = [("① 报错说找不到 Config 文件", "说明第 3 关没做，或者装了但没告诉 CMake 在哪（04 页）"),
        ("② 找到 Config 了，编不过头文件", "第 2 关漏了 install(DIRECTORY include/)（17 页）"),
        ("③ 头文件有了，链接报 undefined", "链接属性写成了 PRIVATE，或者符号被藏了（09/16 页）"),
        ("④ 都通了，换个机器又不行", "Config 里写死了绝对路径（13 页）")]
for i, (a, b) in enumerate(back):
    ry = 3.82 + i * 0.76
    rect(s, 0.62, ry, 6.00, 0.66, fill=C["white"], line=C["line"], radius=True)
    text(s, 0.80, ry + 0.09, 5.60, 0.26, a, size=10.8, color=C["ink"], bold=True)
    text(s, 0.80, ry + 0.36, 5.60, 0.26, b, size=9.6, color=C["gray"])

paras(s, 6.90, 3.48, 5.80, 2.00, [
    ("本讲和 05 讲的分工", {"color": C["navy"], "bold": True, "size": 12.5}),
    ("05 讲讲的是「一个工程内部，target 之间怎么连」：add_library、target_link_libraries、PUBLIC 把 include 目录传给下游。",
     {"color": C["gray"], "size": 10.8}),
    ("这一讲讲的是「跨工程」：你的库装到系统某个前缀里，别人的工程在完全不知道你源码目录的情况下，靠一份 Config.cmake 把 target 重新造出来。",
     {"color": C["gray"], "size": 10.8}),
    ("关键区别", {"color": C["ink"], "bold": True, "size": 11.5}),
    ("05 讲的 target 活在内存里；这一讲的 target 要能被「序列化」成文件，再在另一个 CMake 进程里「反序列化」。导出干的就是这件事。",
     {"color": C["gray"], "size": 10.8}),
], size=10.8, gap=6)
callout(s, 6.90, 5.58, 5.80, 1.02,
        [("记住这句就够：", {"color": C["blue"], "bold": True}),
         ("报错出现在第四关，原因一定在前三关。所以看到 Could not find 时，别急着改 find_package 那一行。", {})],
        tone="blue", size=10.8)

# ============ 03 Config 与 Module ============
s = blank(prs); y = body_head(s, "依赖", "find_package 有两种模式：找 Config，或找 Module", lecture=LEC)
table(s, 0.62, 1.32, 7.10, [1.35, 2.55, 3.20], [
    ["", "Config 模式", "Module 模式"],
    ["找什么文件", "<pkg>Config.cmake\n<pkg>-config.cmake", "Find<pkg>.cmake"],
    ["谁提供", "包自己 install 出来\n（本讲第 3 关的产物）", "CMake 自带，或项目里\nCMAKE_MODULE_PATH 放一份"],
    ["搜索位置", "CMAKE_PREFIX_PATH 下\nlib/cmake/<pkg>/", "CMAKE_MODULE_PATH，\n以及 CMake 安装目录的 Modules/"],
    ["典型例子", "Eigen3 · rclcpp · laser_lib", "FindThreads · FindGit\nFindPython3"],
], size=10.4, row_h=0.66)
callout(s, 0.62, 4.74, 7.10, 1.05,
        [("同一个包两种都有时：", {"color": C["blue"], "bold": True}),
         ("CMake 默认先找 Config，找不到再退回 Module。想让某个包强制走 Config，设 CMAKE_FIND_PACKAGE_PREFER_CONFIG=ON。", {})],
        tone="blue", size=11.0)
text(s, 0.62, 5.95, 7.10, 0.62,
     "FindThreads 这类 Module 是「探测式」的：它现场试编译一小段代码，看系统支不支持，然后手写变量出来。\n"
     "Config 是「声明式」的：包作者早就把答案写好了，CMake 只负责读。",
     size=10.4, color=C["gray"], line_spacing=1.3)

code = """# Config 模式：包作者提供
find_package(laser_lib 1.2 REQUIRED)
target_link_libraries(app PRIVATE
    laser_lib::laser_lib)

# Module 模式：CMake 自带 FindThreads
find_package(Threads REQUIRED)
target_link_libraries(app PRIVATE
    Threads::Threads)"""
code_block(s, 7.95, 1.32, 4.75, 1.98, code, size=9.2, highlight=[2, 3], theme="light")
paras(s, 7.95, 3.52, 4.75, 3.25, [
    ("认准命名空间那一层", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("laser_lib::laser_lib 里的双冒号不是装饰：它表示「这是一个 imported target」，由 Config 文件在磁盘上重建出来，带 include 路径、编译选项、依赖关系。",
     {"color": C["gray"], "size": 10.2}),
    ("只有 find_package 成功，这个名字才存在；写错一个字母，CMake 会直接告诉你 target 不存在，而不是留到链接期。",
     {"color": C["gray"], "size": 10.2}),
    ("老包没有命名空间", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("有些老包只提供 ${pkg}_INCLUDE_DIRS 和 ${pkg}_LIBRARIES 两个变量，那就只能手写 target_include_directories + target_link_libraries。这就是「新写法」要解决的问题。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 04 搜索路径与报错原文 ============
s = blank(prs); y = body_head(s, "依赖", "找不到包时，报错其实已经把答案写全了", lecture=LEC)
out_block(s, 0.62, 1.32, 6.55, 2.42, [
    "CMake Error at CMakeLists.txt:4 (find_package):",
    "  Could not find a package configuration file",
    "  provided by \"laser_lib\" (requested version 1.2)",
    "  with any of the following names:",
    "    laser_libConfig.cmake",
    "    laser_lib-config.cmake",
    "  Add the installation prefix of \"laser_lib\" to",
    "  CMAKE_PREFIX_PATH or set \"laser_lib_DIR\" to a",
    "  directory containing one of the above files.",
], size=9.4, label="本机实测：consumer 工程直接 cmake，未给路径", accent=AMBER)
paras(s, 0.62, 3.94, 6.55, 2.60, [
    ("这段报错其实把答案写全了", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("① 要的文件名", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("laser_libConfig.cmake 或 laser_lib-config.cmake，两种拼法 CMake 都认。", {"color": C["gray"], "size": 10.4}),
    ("② 要的版本", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("requested version 1.2 —— 你写 find_package(laser_lib 1.2)，它就会去校验版本（14 页）。", {"color": C["gray"], "size": 10.4}),
    ("③ 怎么告诉它", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("CMAKE_PREFIX_PATH 给前缀，或 <pkg>_DIR 直接给到那个目录。", {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=5)

text(s, 7.45, 1.32, 5.25, 0.30, "三条路，从推荐到应急", size=12.5, color=C["navy"], bold=True)
routes = [("① 配置期传前缀（推荐）", "-DCMAKE_PREFIX_PATH=/opt/laser", "前缀下必须有 lib/cmake/laser_lib/"),
          ("② 直接指到目录", "-Dlaser_lib_DIR=/opt/laser/lib/cmake/laser_lib", "调试别人的包时最快，但别写进 CMakeLists"),
          ("③ 装到系统前缀", "cmake --install build --prefix /usr/local", "装完就是默认搜索路径，不用再传参数"),
          ("④ 反例：别这么干", "set(CMAKE_PREFIX_PATH /home/me/laser)", "写死在 CMakeLists 里，换机器必挂")]
for i, (t, cmd, note) in enumerate(routes):
    ry = 1.76 + i * 1.32
    is_bad = t.startswith("④")
    rect(s, 7.45, ry, 5.25, 1.18, fill=C["white"], line=C["line"], radius=True)
    rect(s, 7.45, ry, 0.05, 1.18, fill=AMBER if is_bad else C["blue"])
    text(s, 7.62, ry + 0.10, 4.95, 0.26, t, size=10.8,
         color=AMBER if is_bad else C["blue"], bold=True)
    text(s, 7.62, ry + 0.40, 4.95, 0.26, cmd, size=9.0, color=C["ink"], font=MONO)
    text(s, 7.62, ry + 0.72, 4.95, 0.36, note, size=9.4, color=C["gray"], line_spacing=1.2)

# ============ 05 五种依赖来源 ============
s = blank(prs); y = body_head(s, "依赖", "依赖有五种进来方式，选错一种就是无穷的麻烦", lecture=LEC)
rows = [
    ["方式", "写法", "什么时候用", "代价"],
    ["find_package\n（Config）", "find_package(\n  Eigen3 3.4 REQUIRED)", "库已装好，\n有 Config 文件", "对方必须先\n正确 install"],
    ["pkg-config", "pkg_check_modules(\n  IMPORTED_TARGET ...)", "老库只给 .pc，\n没有 Config", "要设\nPKG_CONFIG_PATH"],
    ["FetchContent", "FetchContent_Declare\n  + MakeAvailable", "源码级依赖，\n锁版本、CI 可复现", "首次配置\n要下载"],
    ["add_subdirectory", "add_subdirectory(\n  third_party/xxx)", "同仓库的\n子模块", "污染选项、\n编得慢"],
    ["vcpkg / conan", "外部工具接管", "跨平台、多编译器\n统一二进制", "多一层工具，\n团队要统一"],
]
table(s, 0.62, 1.32, 8.05, [1.62, 2.45, 2.20, 1.78], rows, size=9.2, row_h=0.62)
paras(s, 0.62, 5.30, 8.05, 1.50, [
    ("选型口诀", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("系统里已有的 → find_package；老掉牙的 → pkg-config；需要改源码或锁死版本的 → FetchContent；自己仓库里的 → add_subdirectory。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=5)

rect(s, 8.95, 1.32, 3.75, 4.35, fill=C["card_bg"], radius=True)
rect(s, 8.95, 1.32, 3.75, 0.055, fill=AMBER)
paras(s, 9.15, 1.56, 3.35, 3.95, [
    ("为什么 FetchContent 在 CI 里很香", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("CI 机器是干净的，没有你的 /usr/local/lib/cmake。每次跑都要先 apt install 一堆开发包，版本还不受控。",
     {"color": C["gray"], "size": 10.0}),
    ("FetchContent 把依赖写进 CMakeLists：clone 哪个 tag、编哪些 target，全在代码里，换台机器结果一样。",
     {"color": C["gray"], "size": 10.0}),
    ("但它不是万能的", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("① 每个依赖都要重新编一遍，首次配置慢；② 依赖自己的 CMake 选项会漏进你的工程，得手动关；③ 依赖的依赖也要你自己管。",
     {"color": C["gray"], "size": 10.0}),
    ("折中做法", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("开发机用 find_package 装好的；CI 用 FetchContent 拉同一版本。两条路指向同一个 tag。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=6)

# ============ 06 pkg-config ============
s = blank(prs); y = body_head(s, "依赖", "pkg-config：比 CMake 更老的依赖协议，但还活着", lecture=LEC)
code = """prefix=/opt/laser
libdir=${prefix}/lib
includedir=${prefix}/include

Name: laser_lib
Description: 激光扫描统计小库
Version: 1.2.0
Cflags: -I${includedir}
Libs: -L${libdir} -llaser_lib"""
code_block(s, 0.62, 1.32, 5.55, 2.55, code, size=9.6, highlight=[1, 7, 8], theme="light")
text(s, 0.62, 3.98, 5.55, 0.26, "laser_lib.pc —— 一个纯文本文件，放在 lib/pkgconfig/ 下",
     size=10.0, color=C["gray"], line_spacing=1.2)
out_block(s, 0.62, 4.42, 5.55, 1.62, [
    "$ pkg-config --modversion laser_lib",
    "1.2.0",
    "$ pkg-config --cflags --libs laser_lib",
    "-I/opt/laser/include -L/opt/laser/lib -llaser_lib",
], size=9.4, label="本机实测（PKG_CONFIG_PATH 指到 prefix/lib/pkgconfig）")

code2 = """find_package(PkgConfig REQUIRED)
pkg_check_modules(LASER REQUIRED
    IMPORTED_TARGET laser_lib)

add_executable(app src/main.cpp)
target_link_libraries(app PRIVATE
    PkgConfig::LASER)"""
code_block(s, 6.55, 1.32, 6.15, 2.05, code2, size=9.6, highlight=[2, 3, 7], theme="light")
paras(s, 6.55, 3.60, 6.15, 2.90, [
    ("IMPORTED_TARGET 是关键词", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("加上它，pkg_check_modules 会替你造一个 PkgConfig::LASER 的 imported target，include 和链接库都在里面 —— 于是新老两种写法能混用。",
     {"color": C["gray"], "size": 10.4}),
    ("不加它，你只拿到 LASER_INCLUDE_DIRS 和 LASER_LIBRARIES 两个变量，还得自己手写 target_include_directories。",
     {"color": C["gray"], "size": 10.4}),
    ("什么时候还会碰到它", {"color": C["ink"], "bold": True, "size": 11.0}),
    ("libusb、OpenCV 的某些发行版、SDL2、以及一批没跟上 CMake 生态的硬件 SDK。ROS2 里少，但接传感器驱动时常见。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=6)

# ============ 07 FetchContent ============
s = blank(prs); y = body_head(s, "依赖", "FetchContent：把依赖写进 CMakeLists，连版本一起", lecture=LEC)
code = """include(FetchContent)
FetchContent_Declare(googletest
    GIT_REPOSITORY https://github.com/google/googletest.git
    GIT_TAG        v1.14.0        # 锁 tag，不跟 main
    GIT_SHALLOW    TRUE)

set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)   # 别让它污染 install
FetchContent_MakeAvailable(googletest)

enable_testing()
add_executable(test_laser test_laser.cpp)
target_link_libraries(test_laser PRIVATE
    GTest::gtest_main laser_lib::laser_lib)
include(GoogleTest)
gtest_discover_tests(test_laser)"""
code_block(s, 0.62, 1.32, 7.15, 3.42, code, size=9.4, highlight=[5, 7], theme="light")
out_block(s, 7.95, 1.32, 4.75, 1.62, [
    "1/2 Test #1 Laser.SkipsInvalid ... Passed",
    "2/2 Test #2 Laser.EmptyScan ...  Passed",
    "",
    "100% tests passed, 0 tests failed",
], size=9.2, label="本机实测：ctest --output-on-failure")
paras(s, 7.95, 3.14, 4.75, 3.40, [
    ("三行要点", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("① 一定锁 GIT_TAG", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("写 main 等于把构建结果交给上游的心情。写 v1.14.0，半年后还能编出一样的东西。", {"color": C["gray"], "size": 10.2}),
    ("② 关掉依赖自己的 install", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("否则 cmake --install 会把 googletest 也装进你的前缀，下游 find_package 时会撞见两个版本。", {"color": C["gray"], "size": 10.2}),
    ("③ 依赖只在配置期下载一次", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("缓存在 build/_deps/ 下；删了 build 就要重新拉。国内网络差时配 git 镜像或换 SOURCE_DIR。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 08 静态库与动态库 ============
s = blank(prs); y = body_head(s, "库", "静态 .a 与动态 .so：差的不只是体积", lecture=LEC)
out_block(s, 0.62, 1.32, 6.05, 1.28, [
    "$ ldd build/app          # 静态链接",
    "  libstdc++.so.6 => /lib/...",
    "  libc.so.6 => /lib/...",
    "  （没有 laser_lib）",
], size=9.4, label="静态：代码已经长进可执行文件")
out_block(s, 0.62, 2.74, 6.05, 1.28, [
    "$ ldd build_so/app       # 动态链接",
    "  liblaser_lib.so => /tmp/d17/laser_lib/...",
    "  libstdc++.so.6 => /lib/...",
    "  libc.so.6 => /lib/...",
], size=9.4, label="动态：运行时才去找 .so", accent=C["blue"])
callout(s, 0.62, 4.16, 6.05, 1.05,
        [("一句话区别：", {"color": C["blue"], "bold": True}),
         ("静态库在链接期被「剪贴」进可执行文件；动态库在运行期被「加载」。所以静态的可执行拷到哪都能跑，动态的必须把 .so 一起带上。", {})],
        tone="blue", size=10.6)
out_block(s, 0.62, 5.40, 6.05, 1.20, [
    "$ cmake -S . -B build -DBUILD_SHARED_LIBS=ON",
    "$ ls build/liblaser_lib.*",
    "build/liblaser_lib.so",
], size=9.2, label="想自己切一次：一个开关就够")

rows = [["", "静态 .a", "动态 .so"],
        ["部署", "单文件，拷过去就行", "要带上 .so，或设 LD_LIBRARY_PATH"],
        ["升级库", "必须重编所有使用者", "换掉 .so 即生效（ABI 不变时）"],
        ["内存", "每个进程各一份", "多个进程共享一份"],
        ["符号冲突", "看不见，容易重名", "默认全导出，容易撞名"],
        ["启动速度", "快", "要动态链接，略慢"]]
table(s, 6.95, 1.32, 5.75, [1.30, 2.10, 2.35], rows, size=9.6, row_h=0.62)
paras(s, 6.95, 5.35, 5.75, 1.50, [
    ("默认是静态还是动态？", {"color": C["navy"], "bold": True, "size": 11.5}),
    ("看 BUILD_SHARED_LIBS：不设就是静态（add_library 不给类型时）。想全工程切动态，cmake -DBUILD_SHARED_LIBS=ON；想只切一个，add_library(laser_lib SHARED …)。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=5)

# ============ 09 PIC 与符号可见性 ============
s = blank(prs); y = body_head(s, "库", "共享库的两条硬约束：位置无关，符号要管", lecture=LEC)
code = """# 1) 共享库必须是位置无关代码
add_library(laser_lib SHARED src/laser.cpp)
set_target_properties(laser_lib PROPERTIES
    POSITION_INDEPENDENT_CODE ON)      # CMake 对 SHARED 自动开

# 2) 默认所有符号都导出，改成「只导出我标的」
set_target_properties(laser_lib PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN ON)"""
code_block(s, 0.62, 1.32, 6.55, 2.42, code, size=9.4, highlight=[4, 8, 9], theme="light")
code2 = """// 头文件里：只给这两个函数开口子
#if defined(_WIN32)
#  define LASER_API __declspec(dllexport)
#else
#  define LASER_API __attribute__((visibility("default")))
#endif

LASER_API ScanStats analyze(const std::vector<double>&);"""
code_block(s, 0.62, 3.90, 6.55, 1.62, code2, size=9.4, highlight=[6], theme="light")

out_block(s, 7.45, 1.32, 5.25, 1.06, [
    "$ nm -DC --defined-only liblaser_lib.so | grep -c ' T '",
    "1        # 默认：analyze 被导出",
], size=9.2, label="默认可见性")
out_block(s, 7.45, 2.56, 5.25, 1.42, [
    "$ nm -DC ...（加了 -fvisibility=hidden 后）",
    "0        # 一个都没了",
    "ld: undefined reference to",
    "  `laser_lib::analyze(...)'",
], size=9.2, label="全藏起来 → 下游直接链不上", accent=AMBER)
paras(s, 7.45, 4.10, 5.25, 2.20, [
    ("为什么要藏", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("一个 .so 里几十个内部函数全导出，下游链接时可能撞上同名符号，报的错还指不到你这里。藏起来只留 API，链接器就没有猜的余地。",
     {"color": C["gray"], "size": 10.2}),
    ("什么时候要管", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("做 SDK、给别人发的 .so、一个工程里同时链两个版本的同一个库 —— 这时候必须管。自己项目内部用的库，可以先不管。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)
callout(s, 0.62, 5.72, 6.55, 1.02,
        [("顺序别搞反：", {"color": C["blue"], "bold": True}),
         ("先设 CXX_VISIBILITY_PRESET hidden（把默认关掉），再给 API 加 LASER_API（逐个打开）。反过来做，等于什么都没藏。", {})],
        tone="blue", size=10.4)

# ============ 10 链接顺序 ============
s = blank(prs); y = body_head(s, "库", "链接顺序：静态库是单遍扫描，顺序反了就报错", lecture=LEC)
out_block(s, 0.62, 1.32, 6.05, 2.15, [
    "$ g++ m.cpp -L. -lapi -lcore   # 对",
    "42",
    "",
    "$ g++ m.cpp -L. -lcore -lapi   # 反了",
    "ld: ./libapi.a(a.o): in function `api()':",
    "    a.cpp:(.text+0x9): undefined reference",
    "    to `core()'",
], size=9.4, label="本机实测：libapi 依赖 libcore")
paras(s, 0.62, 3.66, 6.05, 2.90, [
    ("为什么会这样", {"color": C["navy"], "bold": True, "size": 12.0}),
    ("链接器从左往右扫一遍命令行。扫到 -lcore 时，手上还没有任何「未解析符号」，于是 libcore.a 里什么都没被取出来；再扫到 -lapi，它引入了一个 core()，但 core 已经过去了。",
     {"color": C["gray"], "size": 10.4}),
    ("三条实用推论", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("① 被依赖的放右边：-lapi -lcore；② 实在排不清就写两遍 -lcore；③ 用 CMake 的 target_link_libraries 就别操心——它会按依赖图自动排序，必要时重复。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=6)

text(s, 7.15, 1.32, 5.55, 0.30, "动态库为什么不受影响", size=12.5, color=C["navy"], bold=True)
paras(s, 7.15, 1.72, 5.55, 2.30, [
    ("动态库把「谁依赖谁」记在自己身上：libapi.so 的 ELF 头里有一条 NEEDED 记录写着 libcore.so。链接器读到这条记录，自己会去找，不看命令行顺序。",
     {"color": C["gray"], "size": 10.6}),
    ("这也是 --as-needed 的来历：既然依赖信息在库自己身上，命令行里多余的 -lxxx 就可以被丢掉。Ubuntu 默认开它，所以动态链接时多写一个 -l 通常不出错；换成静态库就原形毕露。",
     {"color": C["gray"], "size": 10.6}),
], size=10.6, gap=6)
out_block(s, 7.15, 4.20, 5.55, 1.05, [
    "$ readelf -d libapi.so | grep NEEDED",
    " (NEEDED)  Shared library: [libcore.so]",
], size=9.2, label="动态库把依赖写进了 ELF")
callout(s, 7.15, 5.42, 5.55, 1.12,
        [("记住这一条就够：", {"color": C["blue"], "bold": True}),
         ("手写 g++ 命令链多个静态库，被依赖的永远放最后；用 CMake 就别手写。", {})],
        tone="blue", size=10.8)

# ============ 11 导出三步 ============
s = blank(prs); y = body_head(s, "导出", "让库能被 find_package：三件事，一件都不能少", lecture=LEC)
code = """include(GNUInstallDirs)          # 拿到 CMAKE_INSTALL_LIBDIR 等变量

# ① 装 target，并登记进一个「导出集合」
install(TARGETS laser_lib
        EXPORT  laser_libTargets
        ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
        LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR})

# ② 装头文件（漏了这步，下游编不过）
install(DIRECTORY include/
        DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})

# ③ 把导出集合写成一个 .cmake 文件，装到约定位置
install(EXPORT laser_libTargets
        FILE      laser_libTargets.cmake
        NAMESPACE laser_lib::
        DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laser_lib)"""
code_block(s, 0.62, 1.32, 7.30, 3.62, code, size=9.4, highlight=[5, 11, 15], theme="light")
code2 = """include(CMakePackageConfigHelpers)

configure_package_config_file(
    cmake/laser_libConfig.cmake.in
    ${CMAKE_CURRENT_BINARY_DIR}/laser_libConfig.cmake
    INSTALL_DESTINATION lib/cmake/laser_lib)

write_basic_package_version_file(
    ${CMAKE_CURRENT_BINARY_DIR}/laser_libConfigVersion.cmake
    VERSION ${PROJECT_VERSION}
    COMPATIBILITY SameMajorVersion)"""
code_block(s, 0.62, 5.10, 7.30, 1.82, code2, size=9.2, highlight=[3, 8], theme="light")

paras(s, 8.20, 1.32, 4.50, 5.60, [
    ("三步各管什么", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("① 决定「库文件装到哪」，并给这个 target 打上导出标记。没有 EXPORT，后面两步都无从谈起。",
     {"color": C["gray"], "size": 10.4}),
    ("② 决定「头文件装到哪」。这一条最容易忘，因为你自己编的时候不需要它 —— 你的 include 目录在源码树里。",
     {"color": C["gray"], "size": 10.4}),
    ("③ 生成 Config 文件，里面是「重建 target」的 CMake 代码。NAMESPACE 就是那个双冒号前缀。",
     {"color": C["gray"], "size": 10.4}),
    ("下面那段是配套的", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("install(EXPORT) 只生成 Targets.cmake；Config.cmake 要用 configure_package_config_file 从模板展开，版本文件要用 write_basic_package_version_file 生成。四个文件齐了，find_package 才算完整。",
     {"color": C["gray"], "size": 10.4}),
    ("模板只有三行", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("@PACKAGE_INIT@ + include(Targets.cmake) + check_required_components。真正的活都在 Targets.cmake 里。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=7)

# ============ 12 install 布局 ============
s = blank(prs); y = body_head(s, "导出", "装完之后，磁盘上到底多了什么", lecture=LEC)
tree_block(s, 0.62, 1.32, 6.05, 2.82, [
    ("prefix/", "dir"),
    ("├── include/", "dir"),
    ("│   └── laser_lib/", "dir"),
    ("│       └── laser.h", "file"),
    ("├── lib/", "dir"),
    ("│   ├── liblaser_lib.a", "file"),
    ("│   └── cmake/laser_lib/", "hl"),
    ("│       ├── laser_libConfig.cmake", "hl"),
    ("│       ├── laser_libConfigVersion.cmake", "hl"),
    ("│       ├── laser_libTargets.cmake", "hl"),
    ("└── laser_libTargets-release.cmake", "file"),
], size=9.6, label="本机实测：cmake --install build --prefix /tmp/d17/prefix")
text(s, 0.62, 4.22, 6.05, 0.28,
     "注意没有 bin/ —— 这次只装了库，没装可执行文件。", size=10.0, color=C["gray_foot"])
paras(s, 0.62, 4.62, 6.05, 1.85, [
    ("为什么必须放在 lib/cmake/<pkg>/", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("find_package 在搜索每个前缀时，只会去看固定的几个位置：<prefix>/lib/cmake/<pkg>/、<prefix>/share/<pkg>/cmake/ 等。放错地方，文件明明在磁盘上，它还是说找不到。",
     {"color": C["gray"], "size": 10.2}),
    ("这个路径不是习惯，是 CMake 的搜索规则写死的。", {"color": C["ink"], "bold": True, "size": 10.2}),
], size=10.2, gap=5)

text(s, 7.05, 1.32, 5.65, 0.30, "四个文件各是什么", size=12.5, color=C["navy"], bold=True)
files = [("laser_libConfig.cmake", "入口。find_package 找到它就算成功，它再 include 下面那个。"),
         ("laser_libConfigVersion.cmake", "版本校验。你请求 2.0、它写着 1.2.0，就在这里被拒。"),
         ("laser_libTargets.cmake", "正文。把 laser_lib::laser_lib 重建出来，带上 include 路径与依赖。"),
         ("…Targets-release.cmake", "每种构建类型一个，写着 .a/.so 的真实路径。")]
for i, (t, d) in enumerate(files):
    ry = 1.76 + i * 1.02
    rect(s, 7.05, ry, 5.65, 0.90, fill=C["white"], line=C["line"], radius=True)
    text(s, 7.22, ry + 0.09, 5.30, 0.26, t, size=9.6, color=C["blue"], bold=True, font=MONO)
    text(s, 7.22, ry + 0.40, 5.30, 0.42, d, size=9.6, color=C["gray"], line_spacing=1.2)
callout(s, 7.05, 5.96, 5.65, 0.95,
        [("一句话：", {"color": C["blue"], "bold": True}),
         ("Config 是门牌，Targets 是房间，Version 是门卫。三个都在，别人才能进来。", {})],
        tone="blue", size=10.8)

# ============ 13 Config / Targets 内容解读 ============
s = blank(prs); y = body_head(s, "导出", "生成的 Config 长什么样，为什么不能写死路径", lecture=LEC)
code = """# laser_libConfig.cmake（由模板展开，别手改）
get_filename_component(PACKAGE_PREFIX_DIR
    "${CMAKE_CURRENT_LIST_DIR}/../../../" ABSOLUTE)

include("${CMAKE_CURRENT_LIST_DIR}/laser_libTargets.cmake")
check_required_components(laser_lib)"""
code_block(s, 0.62, 1.32, 6.30, 1.16, code, size=9.2, highlight=[2, 3], theme="light")
code2 = """# laser_libTargets.cmake（节选）
add_library(laser_lib::laser_lib STATIC IMPORTED)
set_target_properties(laser_lib::laser_lib PROPERTIES
  INTERFACE_INCLUDE_DIRECTORIES
    "${_IMPORT_PREFIX}/include")"""
code_block(s, 0.62, 2.62, 6.30, 1.10, code2, size=9.2, highlight=[2, 4], theme="light")
code3 = """# cmake/laser_libConfig.cmake.in（模板全文就这三行）
@PACKAGE_INIT@
include("${CMAKE_CURRENT_LIST_DIR}/laser_libTargets.cmake")
check_required_components(laser_lib)"""
code_block(s, 0.62, 3.86, 6.30, 1.05, code3, size=9.2, highlight=[1], theme="light")
callout(s, 0.62, 5.06, 6.30, 0.95,
        [("路径是这样算出来的：", {"color": C["blue"], "bold": True}),
         ("Config 文件自己在 lib/cmake/laser_lib/ 下，往上退三级就是前缀。所以整个前缀可以被 --prefix 搬到任何地方，文件里的路径自动跟着变。", {})],
        tone="blue", size=10.4)
text(s, 0.62, 6.14, 6.30, 0.62,
     "反过来说：如果你手写 Config 时写了 /home/me/laser/include，那这个包就只能装在 /home/me 上 —— 换台机器必挂。",
     size=10.2, color=AMBER, line_spacing=1.25)

paras(s, 7.30, 1.32, 5.40, 5.50, [
    ("为什么 Config 里几乎没内容", {"color": C["navy"], "bold": True, "size": 12.2}),
    ("因为真正的工作在 Targets.cmake 里。CMake 把你 05 讲写的那些 target_include_directories、target_link_libraries、target_compile_features，全部「序列化」成了 IMPORTED target 的属性。",
     {"color": C["gray"], "size": 10.4}),
    ("INTERFACE_INCLUDE_DIRECTORIES 这一行，就是你当初写的：", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("target_include_directories(laser_lib PUBLIC\n  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>\n  $<INSTALL_INTERFACE:include>)",
     {"font": MONO, "size": 8.8, "color": C["blue"]}),
    ("生成器表达式在这里分了岔：编自己的时候用源码树路径（BUILD_INTERFACE），装出去的时候写 include（INSTALL_INTERFACE）。没有这一对，导出的路径要么指回你的家目录，要么根本没有。",
     {"color": C["gray"], "size": 10.4}),
    ("这就是本讲的核心机制", {"color": C["ink"], "bold": True, "size": 11.2}),
    ("CMake 的 target 不只是「编什么」，它是一份可导出的依赖契约。你写 PUBLIC 的每一样东西，都会变成下游能看到的属性。",
     {"color": C["gray"], "size": 10.4}),
], size=10.4, gap=7)

# ============ 14 版本兼容 ============
s = blank(prs); y = body_head(s, "导出", "版本号：ConfigVersion 决定「谁能用我」", lecture=LEC)
out_block(s, 0.62, 1.32, 6.30, 1.62, [
    "CMake Error at CMakeLists.txt:4 (find_package):",
    "  Could not find a configuration file for package",
    "  \"laser_lib\" that is compatible with requested",
    "  version \"2.0\".",
    "    .../laser_libConfig.cmake, version: 1.2.0",
], size=9.2, label="本机实测：find_package(laser_lib 2.0 REQUIRED)", accent=AMBER)
text(s, 0.62, 3.10, 6.30, 0.28, "注意它说的是 compatible，不是 found —— 文件找到了，是门卫不让进。",
     size=10.2, color=C["gray"], line_spacing=1.2)

rows = [["COMPATIBILITY", "1.2.0 能满足的请求"],
        ["AnyNewerVersion", "≥ 1.2.0 的任何请求（1.0、1.2、1.9 都行）"],
        ["SameMajorVersion", "只要 1.x（推荐：语义化版本的主版本号）"],
        ["SameMinorVersion", "只要 1.2.x"],
        ["ExactVersion", "只认 1.2.0 一模一样"]]
table(s, 0.62, 3.64, 6.30, [1.90, 4.40], rows, size=9.8, row_h=0.52)
callout(s, 0.62, 6.32, 6.30, 0.55,
        [("默认选 SameMajorVersion。", {"color": C["blue"], "bold": True}),
         ("主版本变了就是不兼容，这是全世界的共识。", {})],
        tone="blue", size=10.4)

code = """# 库作者写一次
write_basic_package_version_file(
    ${CMAKE_CURRENT_BINARY_DIR}/laser_libConfigVersion.cmake
    VERSION ${PROJECT_VERSION}   # project() 里那个
    COMPATIBILITY SameMajorVersion)

# 用户这边三种写法
find_package(laser_lib REQUIRED)
find_package(laser_lib 1.2 REQUIRED)
find_package(laser_lib 1.2.0 EXACT REQUIRED)"""
code_block(s, 7.25, 1.32, 5.45, 2.16, code, size=8.8, highlight=[4], theme="light")
paras(s, 7.25, 3.72, 5.45, 3.00, [
    ("为什么值得花五分钟加这个", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("没有版本文件，find_package(laser_lib 2.0) 会「成功」—— 然后你在编译期撞上一堆改过签名的函数，报错指向你的代码，而不是版本。",
     {"color": C["gray"], "size": 10.2}),
    ("有了它，失败发生在配置期，一句话说清：你要 2.0，我只有 1.2.0。",
     {"color": C["gray"], "size": 10.2}),
    ("project() 里的 VERSION 是唯一的真源", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("别在两处各写一遍版本号。project(laser_lib VERSION 1.2.0) 之后，所有地方都用 ${PROJECT_VERSION}。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 15 consumer 成功 ============
s = blank(prs); y = body_head(s, "导出", "换个工程，两行就把它用起来", lecture=LEC)
code = """cmake_minimum_required(VERSION 3.28)
project(consumer LANGUAGES CXX)

find_package(laser_lib 1.2 REQUIRED)      # ← 全靠这一行

add_executable(consumer src/main.cpp)
target_link_libraries(consumer
    PRIVATE laser_lib::laser_lib)         # ← 双冒号"""
code_block(s, 0.62, 1.32, 6.05, 1.92, code, size=9.6, highlight=[4, 7], theme="light")
code2 = """#include <laser_lib/laser.h>
#include <iostream>

int main() {
    auto st = laser_lib::analyze({0.0, 1.2, 0.5, 2.4});
    std::cout << "nearest=" << st.nearest
              << " mean=" << st.mean << "\\n";
}"""
code_block(s, 0.62, 3.40, 6.05, 1.62, code2, size=9.6, highlight=[1], theme="light")
text(s, 0.62, 5.20, 6.05, 0.60,
     "这个工程里没有任何一行指向 laser_lib 的源码目录 —— 它只知道一个名字，和一份装在别处的 Config 文件。",
     size=10.4, color=C["gray"], line_spacing=1.3)

out_block(s, 6.95, 1.32, 5.75, 1.55, [
    "$ cmake -S . -B build",
    "CMake Error: Could not find a package",
    "  configuration file provided by \"laser_lib\"",
], size=9.2, label="第一次：不给前缀（04 页那段报错）", accent=AMBER)
out_block(s, 6.95, 3.02, 5.75, 1.62, [
    "$ cmake -S . -B build \\",
    "    -DCMAKE_PREFIX_PATH=/tmp/d17/prefix",
    "-- Configuring done",
    "-- Generating done",
], size=9.2, label="第二次：给出前缀", accent="1B7A3D")
out_block(s, 6.95, 4.78, 5.75, 1.05, [
    "$ cmake --build build && ./build/consumer",
    "nearest=0.5 mean=1.36667",
], size=9.2, label="编出来跑一下", accent="1B7A3D")
callout(s, 6.95, 6.02, 5.75, 0.85,
        [("到这里，四道关全通了。", {"color": C["blue"], "bold": True}),
         ("接下来讲的都是「为什么它有时通不过」。", {})],
        tone="blue", size=10.6)

# ============ 16 PRIVATE / PUBLIC / INTERFACE ============
s = blank(prs); y = body_head(s, "传播", "PUBLIC 还是 PRIVATE：一条规则，一个真实报错", lecture=LEC)
out_block(s, 0.62, 1.32, 6.05, 1.60, [
    "laser2.h:2:10: fatal error:",
    "  filter_core.h: No such file or directory",
    "  #include \"filter_core.h\"",
    "        ^~~~~~~~~~~~~~",
], size=9.4, label="本机实测：laser2 PRIVATE 链 filter_core", accent=AMBER)
paras(s, 0.62, 3.06, 6.05, 1.42, [
    ("现场：laser2 的公开头文件里 #include 了 filter_core.h，但 laser2 对 filter_core 的链接写成了 PRIVATE。于是下游只拿到 laser2 的 include 目录，拿不到 filter_core 的 —— 编译第一行就断。",
     {"color": C["gray"], "size": 10.4}),
    ("改成 PUBLIC，同一份代码立刻编过。没有别的改动。", {"color": C["ink"], "bold": True, "size": 10.4}),
], size=10.4, gap=6)
callout(s, 0.62, 4.58, 6.05, 1.22,
        [("一条规则：", {"color": C["blue"], "bold": True}),
         ("凡是出现在你「公开头文件」里的东西 —— 类型、函数签名、宏 —— 对应的依赖就必须是 PUBLIC。只在自己 .cpp 里用的，写 PRIVATE。", {})],
        tone="blue", size=10.8)
callout(s, 0.62, 5.94, 6.05, 0.95,
        [("十秒自查：", {"color": AMBER, "bold": True}),
         ("打开你的公开头文件，把里面 #include 的每个第三方头，回 CMakeLists 里确认一遍链接关键字是不是 PUBLIC。", {})],
        tone="amber", size=10.4)

rows = [["关键字", "自己用", "传给下游", "典型场景"],
        ["PRIVATE", "✓", "—", "只在 .cpp 里用的实现细节"],
        ["PUBLIC", "✓", "✓", "公开头文件里出现的类型"],
        ["INTERFACE", "—", "✓", "纯头文件库、编译选项"]]
table(s, 7.15, 1.32, 5.55, [1.35, 1.00, 1.10, 2.10], rows, size=9.8, row_h=0.60)
paras(s, 7.15, 3.70, 5.55, 3.05, [
    ("为什么 CMake 要分这么细", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("因为 install(EXPORT) 要把这些属性原样写进 Targets.cmake。写 PRIVATE 的依赖不会被写进去，下游就真的看不见 —— 这不是 CMake 小气，是它认为那是你的私事。",
     {"color": C["gray"], "size": 10.2}),
    ("INTERFACE 什么时候用", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("header-only 库：自己没有 .cpp，但要求使用者开 c++17、加某个宏。用 target_compile_features(x INTERFACE cxx_std_17) 表达。",
     {"color": C["gray"], "size": 10.2}),
    ("写错了不会立刻报", {"color": AMBER, "bold": True, "size": 10.8}),
    ("PRIVATE 写多了，问题只在下游暴露；下游可能不是你，是三个月后的同事。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 17 四个坑（带真实报错） ============
s = blank(prs); y = body_head(s, "导出", "四个坑，四个真实报错", lecture=LEC)
traps = [
    ("① 导出的 target 依赖了没导出的 target",
     "CMake Error: install(EXPORT \"laser_libTargets\" ...) includes target \"laser_lib\"\n"
     "which requires target \"filter_core\" that is not in any export set.",
     "把 filter_core 一起 install(TARGETS ... EXPORT ...)，或改成 PRIVATE 静态链进 laser_lib。"),
    ("② 只装了库，忘了装头文件",
     "CMake Error: Imported target \"laser_lib::laser_lib\" includes non-existent path\n"
     "\"/tmp/d17/nohdr_prefix/include\"",
     "补 install(DIRECTORY include/ DESTINATION include)。报错发生在配置期，比编译期好查。"),
    ("③ Config 里写死绝对路径",
     "手写 Config 时写了 /home/me/laser/include —— 文件找到了，路径是别人的家目录。",
     "用 configure_package_config_file，让前缀从 Config 文件自身位置算出来（13 页）。"),
    ("④ 装了，但没告诉 CMake 去哪找",
     "colcon build 之后忘了 source install/setup.bash；或手工装到 /opt 却没给 CMAKE_PREFIX_PATH。",
     "文件在磁盘上，CMake 就是找不到。先确认 CMAKE_PREFIX_PATH，再怀疑包本身。"),
]
for i, (t, err, fix) in enumerate(traps):
    ry = 1.30 + i * 1.42
    rect(s, 0.62, ry, 12.08, 1.32, fill=C["white"], line=C["line"], radius=True)
    rect(s, 0.62, ry, 0.055, 1.32, fill=AMBER)
    text(s, 0.84, ry + 0.09, 11.6, 0.26, t, size=11.6, color=C["ink"], bold=True)
    mono = i < 2
    text(s, 0.84, ry + 0.40, 11.6, 0.48, err, size=8.6 if mono else 9.6,
         color=AMBER if mono else C["gray"], font=MONO if mono else FONT,
         line_spacing=1.26)
    text(s, 0.84, ry + 1.00, 11.6, 0.26, "怎么修：" + fix, size=9.6, color=C["gray"])

# ============ 18 ament_cmake 是什么 ============
s = blank(prs); y = body_head(s, "ROS2", "ament_cmake 没有发明构建系统，它只是给 CMake 加了一层约定", lecture=LEC)
layers = [("colcon", "遍历 src/ 下所有包，按 package.xml 的依赖排出顺序，\n对每个包各跑一次 cmake + make，装到各自的 install/<pkg>/", "6A5ACD"),
          ("ament_cmake", "一组 CMake 宏：ament_package()、ament_target_dependencies()、\nrosidl_generate_interfaces()、ament_export_*()", C["blue"]),
          ("CMake", "还是那个 CMake：add_library / add_executable / install / find_package", "0F766E")]
for i, (name, desc, col) in enumerate(layers):
    ly = 1.42 + i * 1.28
    rect(s, 0.62, ly, 6.10, 1.12, fill=C["card_bg"], line=C["line"], radius=True)
    rect(s, 0.62, ly, 0.06, 1.12, fill=col)
    text(s, 0.84, ly + 0.14, 5.70, 0.30, name, size=13.5, color=col, bold=True)
    text(s, 0.84, ly + 0.48, 5.70, 0.54, desc, size=9.4, color=C["gray"], line_spacing=1.24)
for i in range(2):
    text(s, 3.55, 1.42 + i * 1.28 + 1.12, 0.30, 0.16, "▼", size=9, color=C["gray_foot"],
         align=PP_ALIGN.CENTER)
callout(s, 0.62, 5.32, 6.10, 1.32,
        [("一句话：", {"color": C["blue"], "bold": True}),
         ("把 ament 的宏全部删掉，剩下的仍然是一个能编能装的 CMake 工程。反过来不成立 —— 所以 05 讲到 17 讲学的东西，一行都没浪费。", {})],
        tone="blue", size=10.8)

text(s, 7.05, 1.42, 5.65, 0.30, "它额外给你的三样东西", size=12.5, color=C["navy"], bold=True)
extras = [("① 包的身份", "package.xml 声明包名、版本、依赖。colcon 靠它排序，ros2 pkg 靠它查信息。"),
          ("② 环境接线", "ament_package() 在 install/<pkg>/ 下生成 setup.sh / local_setup.sh，source 一次就把前缀、库路径、插件路径全配好。"),
          ("③ 生态约定", "消息生成、插件描述、component 注册、测试注册，都靠一套固定宏，不用每个包自己发明。")]
for i, (t, d) in enumerate(extras):
    ry = 1.86 + i * 1.28
    rect(s, 7.05, ry, 5.65, 1.14, fill=C["white"], line=C["line"], radius=True)
    text(s, 7.22, ry + 0.10, 5.30, 0.28, t, size=11.0, color=C["blue"], bold=True)
    text(s, 7.22, ry + 0.44, 5.30, 0.62, d, size=9.6, color=C["gray"], line_spacing=1.24)
paras(s, 7.05, 5.72, 5.65, 0.95, [
    ("所以学 ament 的正确姿势：先会 CMake，再看它多做了什么。反过来（背宏）只会越背越糊涂。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=4)

# ============ 19 ament CMakeLists 逐段拆 ============
s = blank(prs); y = body_head(s, "ROS2", "一个 ament 包的 CMakeLists，逐行读", lecture=LEC)
code = """cmake_minimum_required(VERSION 3.8)
project(laser_node)

find_package(ament_cmake REQUIRED)      # 引入所有 ament_* 宏
find_package(rclcpp REQUIRED)
find_package(laser_lib REQUIRED)        # 就是上一节导出的那个

add_executable(talker src/talker.cpp)
target_link_libraries(talker PUBLIC
    rclcpp::rclcpp
    laser_lib::laser_lib)

install(TARGETS talker
        DESTINATION lib/${PROJECT_NAME})  # ros2 run 只认这里

ament_package()                          # 必须最后一行"""
code_block(s, 0.62, 1.32, 6.60, 3.55, code, size=9.4, highlight=[4, 11, 14], theme="light")
callout(s, 0.62, 5.05, 6.60, 1.55,
        [("和普通 CMake 工程的唯一区别：", {"color": C["blue"], "bold": True}),
         ("开头多一个 find_package(ament_cmake)，结尾多一个 ament_package()。中间全是标准 CMake —— 包括 find_package(laser_lib)，跟你自己写的 consumer 一模一样。", {})],
        tone="blue", size=10.6)

notes = [("第 1 行：3.8 不是笔误", "ament 的下限比你的工程低。写 3.28 会让还在用旧发行版的同事编不过；Jazzy 官方模板就是 3.8。"),
         ("第 4 行：这行是开关", "它把 ament_cmake 的模块目录塞进 CMAKE_MODULE_PATH，于是 ament_package() 这些宏才存在。"),
         ("第 14 行：装到 lib/<pkg>/", "ros2 run <pkg> <exe> 就是去 install/<pkg>/lib/<pkg>/ 下找可执行文件。装到 bin/ 会找不到。"),
         ("第 16 行：必须最后", "它读 package.xml，生成环境脚本和资源索引。放在中间，后面 install 的东西不会被登记。")]
for i, (t, d) in enumerate(notes):
    ry = 1.32 + i * 1.36
    rect(s, 7.45, ry, 5.25, 1.22, fill=C["white"], line=C["line"], radius=True)
    rect(s, 7.45, ry, 0.05, 1.22, fill=C["blue"])
    text(s, 7.62, ry + 0.10, 4.95, 0.28, t, size=10.6, color=C["blue"], bold=True)
    text(s, 7.62, ry + 0.42, 4.95, 0.70, d, size=9.4, color=C["gray"], line_spacing=1.22)

# ============ 20 两种依赖写法 ============
s = blank(prs); y = body_head(s, "ROS2", "依赖两种写法：旧宏与新 target，都要认得", lecture=LEC)
code = """# 旧写法（Humble 之前的标准，存量代码里到处都是）
ament_target_dependencies(talker
    rclcpp
    std_msgs)"""
code_block(s, 0.62, 1.32, 5.90, 1.12, code, size=9.6, highlight=[2], theme="light")
code2 = """# 新写法（Jazzy 推荐：用导出的 target）
target_link_libraries(talker PUBLIC
    rclcpp::rclcpp
    std_msgs::std_msgs)"""
code_block(s, 6.80, 1.32, 5.90, 1.12, code2, size=9.6, highlight=[3], theme="light")

rows = [["", "ament_target_dependencies", "target_link_libraries"],
        ["本质", "宏，把 ${pkg}_INCLUDE_DIRS\n和 ${pkg}_LIBRARIES 拼给你", "标准 CMake，链 imported target"],
        ["传播编译定义", "只对直接写的 target 生效", "PUBLIC 会继续传给下游"],
        ["导出时", "传的是库名/路径，\n不是 target，属性会丢", "完整记录，下游拿到全部属性"],
        ["报错可读性", "target 不存在时报得很绕", "直接说 target 名字不存在"],
        ["现状", "仍能编过，不作为标准", "新代码一律用它"]]
table(s, 0.62, 2.66, 7.55, [1.55, 2.90, 3.10], rows, size=9.4, row_h=0.58)
paras(s, 0.62, 6.28, 7.55, 0.60, [
    ("迁移很便宜：把 ament_target_dependencies(t a b) 换成 target_link_libraries(t PUBLIC a::a b::b)，编译一遍就知道漏了什么。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=4)

rect(s, 8.45, 2.72, 4.25, 4.15, fill=C["card_bg"], radius=True)
rect(s, 8.45, 2.72, 4.25, 0.055, fill=AMBER)
paras(s, 8.65, 2.96, 3.85, 3.75, [
    ("混用会怎样", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("同一个 target 两种都写，不会报错，但 include 目录会出现两份、编译定义可能重复。功能上通常没事，出问题时很难看出是哪一层带来的。",
     {"color": C["gray"], "size": 10.0}),
    ("读别人代码时的判断法", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("看到 ament_target_dependencies，就知道这是老包（或者作者从老教程抄的）；看到 a::a 双冒号，说明它至少按 Jazzy 的规范整理过。",
     {"color": C["gray"], "size": 10.0}),
    ("你的新包", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("只写新写法。旧写法只需要「读得懂」，不需要「写得出」。",
     {"color": C["gray"], "size": 10.0}),
], size=10.0, gap=6)

# ============ 21 消息接口 ============
s = blank(prs); y = body_head(s, "ROS2", "自定义消息：生成的是什么，节点要链什么", lecture=LEC)
text(s, 0.62, 1.28, 12.08, 0.28,
     "消息包（interface package）干的事，本质和你前面做的一样：生成一个库，导出它，让别人 find_package。只是生成器换成 rosidl。",
     size=10.8, color=C["gray"], line_spacing=1.2)
chain = [("ScanSummary.msg\n（消息定义）", "float64 nearest\nuint32 valid", "6A5ACD"),
         ("rosidl_generate\n_interfaces", "生成 C++ 结构体 +\ntypesupport 库", C["blue"]),
         ("install/<pkg>/", "头文件 + .so\n+ Config.cmake", "0F766E"),
         ("你的节点", "find_package\n+ 链接", AMBER)]
for i, (t, d, col) in enumerate(chain):
    bx = 0.62 + i * 3.11
    rect(s, bx, 1.66, 2.80, 1.32, fill=C["card_bg"], line=C["line"], radius=True)
    rect(s, bx, 1.66, 2.80, 0.055, fill=col)
    text(s, bx + 0.16, 1.80, 2.50, 0.46, t, size=10.2, color=col, bold=True, line_spacing=1.15)
    text(s, bx + 0.16, 2.28, 2.50, 0.62, d, size=8.6, color=C["gray"], line_spacing=1.22)
    if i < 3:
        arrow(s, bx + 2.83, 2.20, w=0.24)

code = """# 消息包的 CMakeLists
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
    "msg/ScanSummary.msg"
    DEPENDENCIES std_msgs)
ament_export_dependencies(rosidl_default_runtime)
ament_package()"""
code_block(s, 0.62, 3.16, 6.05, 1.72, code, size=9.2, highlight=[2, 3], theme="light")
code2 = """# 使用方的 CMakeLists（Jazzy 写法）
find_package(laser_msgs REQUIRED)
rosidl_get_typesupport_target(cpp_ts
    laser_msgs "rosidl_typesupport_cpp")

target_link_libraries(talker PUBLIC
    rclcpp::rclcpp
    ${cpp_ts})"""
code_block(s, 6.80, 3.16, 5.90, 1.72, code2, size=9.2, highlight=[2, 3, 7], theme="light")
callout(s, 0.62, 4.98, 12.08, 1.05,
        [("为什么消息链接要单独一步：", {"color": C["blue"], "bold": True}),
         ("一个消息包会生成多套 typesupport（C++、Python、 introspection）。rosidl_get_typesupport_target 是明确告诉 CMake「我要 C++ 那套」，比旧写法的 ament_target_dependencies 更精确，也避免链错。", {})],
        tone="blue", size=10.6)
text(s, 0.62, 6.18, 12.08, 0.60,
     "把这一页和 11 页对照着看：消息包 = 用代码生成器替代手写 .cpp 的库；它同样要 install、要导出、要被 find_package。四道关一道都没少。",
     size=10.4, color=C["gray"], line_spacing=1.25)

# ============ 22 colcon 工作空间 ============
s = blank(prs); y = body_head(s, "ROS2", "colcon 工作空间：四个目录，各管一件事", lecture=LEC)
tree_block(s, 0.62, 1.32, 5.95, 3.05, [
    ("ws/", "dir"),
    ("├── src/          ← 只有这个进 git", "dir"),
    ("│   ├── laser_lib/", "file"),
    ("│   └── laser_node/", "file"),
    ("├── build/        ← 中间文件，可随时删", "dir"),
    ("├── install/      ← 每个包一个前缀", "dir"),
    ("│   └── laser_node/", "file"),
    ("│       ├── lib/laser_node/talker", "file"),
    ("│       └── share/laser_node/", "file"),
    ("└── log/          ← 每次 build 一份日志", "dir"),
], size=9.4, label="colcon 的固定布局（不是你的选择）")
paras(s, 0.62, 4.56, 5.95, 2.10, [
    ("source install/setup.bash 到底做了什么", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("把 install/ 下每个包的前缀，依次加进 CMAKE_PREFIX_PATH、AMENT_PREFIX_PATH、LD_LIBRARY_PATH、PYTHONPATH。",
     {"color": C["gray"], "size": 10.2}),
    ("所以它就是 04 页那个 -DCMAKE_PREFIX_PATH 的批量化版本。想明白这一点，就不会再问「为什么我 cmake 找不到 rclcpp」。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=5)

rows = [["命令", "干什么"],
        ["colcon build", "编所有包，按依赖排序"],
        ["colcon build --packages-select laser_node", "只编一个（改了它，别全编）"],
        ["--cmake-args -DCMAKE_BUILD_TYPE=Release", "给每个包传 CMake 参数"],
        ["--symlink-install", "Python 包与资源用软链，改完不用重编"],
        ["colcon test && colcon test-result", "跑所有包的测试并汇总"]]
table(s, 6.85, 1.32, 5.85, [3.35, 2.50], rows, size=9.2, row_h=0.52)
callout(s, 6.85, 4.60, 5.85, 1.22,
        [("本机验证：", {"color": C["blue"], "bold": True}),
         ("按同样的布局手工 cmake --install 到 install/laser_lib/，再把 CMAKE_PREFIX_PATH 指过去，consumer 一次就 find_package 成功。colcon 做的就是这个动作 × N 个包。", {})],
        tone="blue", size=10.2)
text(s, 6.85, 5.90, 5.85, 0.75,
     "注：本环境未装 ROS2，所以 colcon 本身没跑；布局与 source 的语义按 Jazzy 文档，install 前缀的效果已用纯 CMake 复现验证。",
     size=9.2, color=C["gray_foot"], line_spacing=1.2)

# ============ 23 gtest / ctest ============
s = blank(prs); y = body_head(s, "质量", "测试接进构建：一条命令跑完所有用例", lecture=LEC)
code = """# CMakeLists 里三行（FetchContent 那段见 07 页）
enable_testing()
add_executable(test_laser test_laser.cpp)
target_link_libraries(test_laser
    PRIVATE GTest::gtest_main laser_lib::laser_lib)

include(GoogleTest)
gtest_discover_tests(test_laser)   # 自动发现 TEST()"""
code_block(s, 0.62, 1.32, 6.05, 2.05, code, size=9.4, highlight=[5, 6], theme="light")
code2 = """#include <gtest/gtest.h>
#include "laser_lib/laser.h"

TEST(Laser, SkipsInvalidPoints) {
    auto st = laser_lib::analyze({0.0, 1.2, 0.5, 2.4});
    EXPECT_EQ(st.valid, 3u);
    EXPECT_DOUBLE_EQ(st.nearest, 0.5);
}"""
code_block(s, 0.62, 3.52, 6.05, 1.62, code2, size=9.4, highlight=[4, 5], theme="light")
text(s, 0.62, 5.28, 6.05, 0.85,
     "gtest_discover_tests 会在构建后跑一次 --gtest_list_tests，把每个 TEST 注册成独立的 ctest 用例 —— 所以失败时能直接看出是哪一条。",
     size=10.2, color=C["gray"], line_spacing=1.3)

out_block(s, 6.95, 1.32, 5.75, 2.10, [
    "$ cd build && ctest --output-on-failure",
    "    Start 1: Laser.SkipsInvalidPoints",
    "1/2 Test #1 ... Passed    0.00 sec",
    "    Start 2: Laser.EmptyScanIsSafe",
    "2/2 Test #2 ... Passed    0.00 sec",
    "",
    "100% tests passed, 0 tests failed out of 2",
], size=9.2, label="本机实测：2 个用例全通过", accent="1B7A3D")
paras(s, 6.95, 3.62, 5.75, 3.10, [
    ("为什么测试要进 CMake 而不是单独脚本", {"color": C["navy"], "bold": True, "size": 11.6}),
    ("因为测试也要「被 find_package」：它要链你的库、要拿到 include 路径。用 CMake 就自动继承这些属性，不用手写一堆 -I 和 -L。",
     {"color": C["gray"], "size": 10.2}),
    ("ctest 是接口，不是框架", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("它只负责「按名字跑一堆可执行文件、看退出码」。底下用 gtest、catch2、还是自己写的 assert，它都不管。所以 CI 里只写一行 ctest。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 24 clang-format / clang-tidy ============
s = blank(prs); y = body_head(s, "质量", "格式与静态检查：让机器管风格，人管逻辑", lecture=LEC)
code = """// 格式化前（手写，能编过但没法读）
#include   <vector>
namespace laser_lib{
struct ScanStats{double nearest=0.0;std::size_t valid=0;};
ScanStats analyze(const std::vector<double>&r){...}"""
code_block(s, 0.62, 1.32, 6.05, 1.42, code, size=9.0, theme="light")
code2 = """// 格式化后（.clang-format: Google + 4 空格 + 88 列）
#include <vector>
namespace laser_lib {
struct ScanStats {
    double nearest = 0.0;
    std::size_t valid = 0;
};
ScanStats analyze(const std::vector<double>& r) { ... }"""
code_block(s, 0.62, 2.90, 6.05, 1.85, code2, size=9.0, theme="light")
code3 = """# .clang-format
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 88
PointerAlignment: Left"""
code_block(s, 0.62, 4.94, 6.05, 1.20, code3, size=9.4, highlight=[1], theme="light")
callout(s, 0.62, 6.28, 6.05, 0.60,
        [("clang-format -i src/*.cpp", {"font": MONO, "color": C["blue"], "bold": True}),
         ("  —— 就这一条命令，风格争论到此结束。", {})],
        tone="blue", size=10.2)

out_block(s, 6.95, 1.32, 5.75, 1.95, [
    "$ clang-tidy -p build src/demo.cpp",
    "  demo.cpp:10:10: warning: annotate this",
    "  function with 'override' [modernize-...]",
    "  demo.cpp:15:21: warning: an assignment",
    "  within an 'if' condition is bug-prone",
    "  [bugprone-assignment-in-if-condition]",
], size=8.8, label="本机实测：clang-tidy 18", accent=AMBER)
paras(s, 6.95, 3.46, 5.75, 3.20, [
    ("-p build 是关键", {"color": C["navy"], "bold": True, "size": 11.6}),
    ("它读 build/compile_commands.json，拿到和你编译时一模一样的 include 路径与宏定义。没有这个文件，clang-tidy 会报一堆「找不到头文件」的假错。",
     {"color": C["gray"], "size": 10.2}),
    ("开启方式：cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON", {"font": MONO, "size": 9.0, "color": C["blue"]}),
    ("分工要说清", {"color": C["ink"], "bold": True, "size": 10.8}),
    ("clang-format 只管排版，一个字都不改语义；clang-tidy 才看语义（漏 override、if 里赋值、按值传大对象）。两个都进 CI，但只有 tidy 会让构建失败。",
     {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=6)

# ============ 25 CI ============
s = blank(prs); y = body_head(s, "质量", "把这四件事串进 CI：别人 clone 下来就能编", lecture=LEC)
code = """name: build
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - name: 装依赖
        run: |
          sudo apt-get update
          sudo apt-get install -y cmake g++ clang-format
      - name: 格式检查（不通过就失败）
        run: clang-format --dry-run --Werror src/*.cpp
      - name: 配置与构建
        run: cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
      - name: 编译
        run: cmake --build build -j
      - name: 测试
        run: ctest --test-dir build --output-on-failure"""
code_block(s, 0.62, 1.32, 7.25, 4.62, code, size=9.0, highlight=[14, 17], theme="light")
paras(s, 8.15, 1.32, 4.55, 5.60, [
    ("五步，每步都能单独重跑", {"color": C["navy"], "bold": True, "size": 11.8}),
    ("① checkout ② 装依赖 ③ 格式检查 ④ 配置 + 构建 ⑤ 测试。", {"color": C["gray"], "size": 10.2}),
    ("--dry-run --Werror 是格式检查的开关", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("不加它，clang-format 会老老实实改文件然后退出 0；加上它才「只检查、有差异就返回非零」。", {"color": C["gray"], "size": 10.2}),
    ("CI 的价值不在跑测试", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("在于它是一台干净的机器。你在本机能编过，可能只是因为 /usr/local 里躺着三个月前装的某个库 —— CI 会立刻把这件事揭出来。这也是 07 页讲 FetchContent 的原因。",
     {"color": C["gray"], "size": 10.2}),
    ("最小可用版本", {"color": C["ink"], "bold": True, "size": 10.6}),
    ("只留 ④⑤ 两步也胜过没有。先有再全。", {"color": C["gray"], "size": 10.2}),
], size=10.2, gap=7)

# ============ 26 常见错误清单 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture=LEC)
pitfalls_list(s, y, [
    ("install 了库，忘了 install 头文件",
     "下游报 Imported target includes non-existent path，配置期就断；自己编的时候完全正常，所以最容易漏。"),
    ("导出集合里有没导出的依赖",
     "install(EXPORT) 直接报 requires target … that is not in any export set；把依赖一起导出，或改成 PRIVATE。"),
    ("公开头文件里的依赖写成 PRIVATE",
     "下游 fatal error: xxx.h: No such file；规则只有一条：公开头里出现的，链接必须 PUBLIC。"),
    ("Config 里写死绝对路径",
     "换机器、换 CI、换安装前缀全挂；用 configure_package_config_file，让路径从文件位置算出来。"),
    ("装了但没 source / 没给前缀",
     "文件就在磁盘上，CMake 还是说找不到；先确认 CMAKE_PREFIX_PATH，再怀疑包本身。"),
])

# ============ 27 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：把自己的库做成能装、能导出、能被找到", lecture=LEC)
tasks_list(s, y, [
    ("把 05 讲的激光库做成可安装包",
     "给 laser_lib 补上 install(TARGETS … EXPORT …)、install(DIRECTORY include/ …)、install(EXPORT …) 与 Config / ConfigVersion 两个文件；装到 /tmp/prefix。然后新建一个完全独立的工程 /tmp/consumer，只写 find_package(laser_lib 1.2 REQUIRED) 与 target_link_libraries，编过并跑出结果。再故意把 find_package 的版本改成 2.0，读一遍报错，说清它是「没找到」还是「版本不合」。"),
    ("按 ament 规范重排一份 CMakeLists",
     "把同一个库的 CMakeLists 改写成 ament 风格：开头 find_package(ament_cmake)、结尾 ament_package()，install 目标到 lib/${PROJECT_NAME}；再写一份 package.xml（build_depend / exec_depend 各写全）。对照 19 页逐行核对，标出哪几行是「CMake 本来就有的」、哪几行是「ament 额外要求的」。"),
], note="提示：任务 1 做完，你就拥有了 18 讲要用的前置条件 —— 自己的库能被 find_package，才能接进 rclcpp 节点。")

# ============ 28 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：rclcpp 基础", lecture=LEC)
rect(s, 0.62, 1.60, 12.08, 2.20, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.92, 11.3, 0.45, "18 · rclcpp 基础：一个类 + 一堆 create_xxx", size=24,
     color=C["navy"], bold=True)
text(s, 1.00, 2.52, 11.3, 1.10,
     "功能包结构 · Node 继承写法 · 发布者与订阅者 · QoS 三策略 · 定时器\n"
     "参数声明与回调 · 日志宏 · launch 启动与参数注入",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.05, 12.08, 1.62,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("19 页那个 CMakeLists 里有一行 find_package(laser_lib REQUIRED) —— 到 18 讲，它会被换成\n"
          "find_package(laser_msgs REQUIRED)，节点里订阅到的激光数据直接喂给你写好的 analyze()。\n"
          "那一步之所以能成立，全靠这一讲把「库怎么被找到」讲清楚了。", {})],
        tone="blue", size=12.5)
text(s, 0.62, 6.15, 12.08, 0.5, "17 · CMake 进阶 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
