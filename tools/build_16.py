"""生成 16-并发与多线程.pptx（D16，28 页，README 现行轻骨架）。

内容重点：并发的本质是「互不阻塞」，代价是「不确定性」。
所有代码与输出均经真实编译运行验证（g++ 13.3 / TSan，-std=c++17，jthread 页为 c++20）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from decklib import *
from decklib import _rgb

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "LearningCPP",
                   "16-并发与多线程.pptx")
prs = new_deck()
LEC = "16"


# ---------------- 本讲专用绘制 helper ----------------
def arrow(s, x, y, w=0.34, h=0.26, color=None):
    shp = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y),
                             Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = _rgb(color or C["pale_blue"])
    shp.line.fill.background(); shp.shadow.inherit = False
    return shp


def timeline_rows(s, x, y, w, rows, tick_h=0.30):
    """三条不同频率的时间线。rows: [(标签, 频率, tick 数, 色)]"""
    lx = 2.05                       # 标签列宽
    ax0 = x + lx
    axw = w - lx - 0.15
    for i, (label, rate, n, col) in enumerate(rows):
        ry = y + i * 1.12
        text(s, x, ry + 0.10, lx - 0.18, 0.30, label, size=12.5, color=C["ink"], bold=True)
        text(s, x, ry + 0.42, lx - 0.18, 0.26, rate, size=9.5, color=C["gray_foot"])
        rect(s, ax0, ry + 0.28, axw, 0.03, fill="DCE3EE")
        for k in range(n):
            tx = ax0 + 0.06 + k * (axw - 0.12) / max(n - 1, 1)
            rect(s, tx - 0.025, ry + 0.16, 0.05, tick_h, fill=col)
    # 时间轴刻度
    ty = y + len(rows) * 1.12 - 0.10
    text(s, ax0, ty, axw, 0.24, "时间 →", size=9.5, color=C["gray_foot"], align=PP_ALIGN.RIGHT)


def flow_box(s, x, y, w, h, title, sub, color=None, fill=None):
    rect(s, x, y, w, h, fill=fill or C["card_bg"], radius=True)
    rect(s, x, y, w, 0.06, fill=color or C["blue"])
    text(s, x + 0.10, y + 0.18, w - 0.20, 0.30, title, size=12, color=C["ink"],
         bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.10, y + 0.52, w - 0.20, 0.26, sub, size=9.2, color=C["gray"],
         align=PP_ALIGN.CENTER)


# ============ 01 封面 + 目录（合一）============
cover_contents(prs, LEC, "并发与多线程",
    "「并发的本质不是跑得快，是互不阻塞；代价是不确定」",
    [("线程与锁", "std::thread · jthread 与 stop_token · lock_guard / unique_lock / scoped_lock"),
     ("数据竞争与原子量", "++ 为什么丢更新 · atomic 的边界 · 内存序 relaxed / seq_cst"),
     ("线程协作", "条件变量三个坑 · 有界队列 · 采集→队列→控制 三线程流水线"),
     ("异步与线程池", "future / promise / async · 线程池最小实现"),
     ("死锁、性能与 ROS2", "四种死锁形态 · 伪共享 · executor 与 callback group")],
    module="MODULE D · 现代与工程")

# ============ 02 为什么机器人必须并发 ============
s = blank(prs); y = body_head(s, "总纲", "三条时间线，一个线程跑不完", lecture=LEC)
timeline_rows(s, 0.62, 1.30, 12.08, [
    ("控制循环", "1 kHz · 1 ms 一次", 40, C["blue"]),
    ("传感器读取", "100 Hz · 10 ms 一帧", 12, "0F766E"),
    ("导航 / 服务 / 日志", "事件驱动 · 随时可能", 5, "C05621"),
])
callout(s, 0.62, 5.10, 5.90, 1.28,
        [("同步写法会怎样：", {"color": "C05621", "bold": True}),
         ("控制循环里同步读一次传感器（等 10 ms），1 kHz 立刻掉到 100 Hz 以下；\n"
          "再来一个导航请求，整个底盘就停在那里等。", {})],
        tone="amber", size=11.5)
callout(s, 6.75, 5.10, 5.95, 1.28,
        [("并发的三件事：", {"color": C["blue"], "bold": True}),
         ("① 拆开互不阻塞（线程 / 异步）② 让它们安全地交换数据（锁 / 队列）\n"
          "③ 出问题时能查（TSan / 锁序 / 所有权）。", {})],
        tone="blue", size=11.5)

# ============ 03 std::thread 基础 ============
s = blank(prs); y = body_head(s, "线程", "std::thread：启动就运行，join 才同步", lecture=LEC)
code = """#include <thread>
#include <string>

void worker(int id, std::string name) {   // 参数按值拷贝进线程
    std::cout << name << " #" << id << " 运行在另一个线程\\n";
}

int main() {
    std::thread t(worker, 1, "sensor");   // 构造完就开始跑
    std::cout << "main 不等它\\n";
    t.join();                             // 等 t 结束，再往下走

    std::thread u([]{ /* lambda 也行 */ });
    u.detach();                           // 撒手不管（慎用）
}"""
code_block(s, 0.62, 1.32, 6.55, 3.65, code, size=9.9, highlight=[8, 10], theme="light")
text(s, 7.40, 1.36, 5.30, 0.30, "三件必须知道的事", size=13, color=C["blue"], bold=True)
paras(s, 7.40, 1.76, 5.30, 3.35, [
    ("构造即启动，没有 start()", {"color": C["ink"], "bold": True}),
    ("线程函数一开始跑，构造函数就返回了；两条执行流从此并行。", {"color": C["gray"]}),
    ("join 只能调用一次", {"color": C["ink"], "bold": True}),
    ("第二次 join 抛 std::system_error；用 joinable() 先判断。", {"color": C["gray"]}),
    ("detach 之后你再也等不到它", {"color": C["ink"], "bold": True}),
    ("主线程退出时它可能还在跑，访问已销毁的对象——这类崩溃极难查。", {"color": C["gray"]}),
], size=11, gap=7)
callout(s, 0.62, 5.25, 12.08, 1.45,
        [("参数是按值拷贝的：", {"color": C["blue"], "bold": True}),
         ("std::thread t(worker, 1, \"sensor\") 里，1 和字符串被复制进线程自己的存储；要传引用必须写 std::ref(x)。\n"
          "这条规则挡住了一整类悬垂：线程活多久你不知道，引用随时可能失效。", {})],
        tone="blue", size=11.5)

# ============ 04 忘了 join 就 terminate（实测）============
s = blank(prs); y = body_head(s, "线程", "thread 析构时还 joinable，就是 terminate", lecture=LEC)
code = """void worker() { std::cout << "worker 在跑\\n"; }

int main() {
    std::thread t(worker);       // 忘了 t.join()
    std::cout << "main 结束\\n";
}   // t 析构时仍 joinable"""
code_block(s, 0.62, 1.32, 5.75, 2.05, code, size=9.9, highlight=[6], theme="light")
out_block(s, 6.55, 1.32, 6.15, 1.30, [
    "terminate called without an active exception",
    "退出码 134（SIGABRT）",
], size=9.6, accent="C05621", label="运行结果（本机实测）")
text(s, 6.55, 2.82, 6.15, 0.30, "为什么标准要这么狠", size=13, color=C["blue"], bold=True)
paras(s, 6.55, 3.22, 6.15, 1.55, [
    ("两条路都危险：", {"color": C["ink"], "bold": True}),
    ("继续跑 → 主线程结束时线程还在访问全局对象，行为未定义；\n"
     "默默 detach → 同上。所以标准选了最响的一种：直接终止。", {"color": C["gray"]}),
], size=11, gap=6)
text(s, 0.62, 3.60, 5.75, 0.30, "三条出路", size=13, color=C["blue"], bold=True)
exits = [("join", "等它跑完再走", "1B7A3D"), ("detach", "彻底切断关系", "C05621"),
         ("jthread", "析构自动 join（下一页）", "1E4FA8")]
for i, (t, d, col) in enumerate(exits):
    cy = 4.02 + i * 0.72
    rect(s, 0.62, cy, 5.75, 0.62, fill=C["card_bg"], radius=True)
    rect(s, 0.62, cy, 0.06, 0.62, fill=col)
    text(s, 0.86, cy + 0.16, 1.35, 0.30, t, size=12, color=col, bold=True, font=MONO)
    text(s, 2.28, cy + 0.16, 3.90, 0.30, d, size=11.2, color=C["ink"])
callout(s, 0.62, 6.28, 12.08, 0.62,
        [("记住这个退出码 134：", {"color": "C05621", "bold": True}),
         ("它和你 15 讲里「析构函数抛异常」是同一个结果——都是 std::terminate。", {})],
        tone="amber", size=11.5)

# ============ 05 jthread 与 stop_token ============
s = blank(prs); y = body_head(s, "线程", "jthread：析构自动 join，还能优雅叫停", lecture=LEC)
code = """std::jthread t([](std::stop_token st) {   // 参数由库自动传入
    int n = 0;
    while (!st.stop_requested()) {        // 协作式退出
        std::this_thread::sleep_for(10ms);
        ++n;
    }
    std::cout << "收到停止请求，跑了 " << n << " 轮\\n";
});
std::this_thread::sleep_for(55ms);
t.request_stop();                         // 只是"请求"
// 作用域结束：析构自动 join，不会 terminate"""
code_block(s, 0.62, 1.32, 6.35, 3.05, code, size=9.8, highlight=[3, 9], theme="light")
out_block(s, 7.15, 1.32, 5.55, 1.05, [
    "线程收到停止请求，跑了 6 轮",
], size=10.2)
text(s, 7.15, 2.52, 5.55, 0.30, "两个改进，一个提醒", size=13, color=C["blue"], bold=True)
paras(s, 7.15, 2.92, 5.55, 2.55, [
    ("析构即 join", {"color": C["ink"], "bold": True}),
    ("忘记 join 不再 terminate，代价是析构可能阻塞到线程结束。", {"color": C["gray"]}),
    ("stop_token 是协作式的", {"color": C["ink"], "bold": True}),
    ("它只是置一个标志，线程得自己检查。没有「强杀线程」这回事——强杀时锁和资源都处于未知状态。", {"color": C["gray"]}),
], size=11, gap=7)
callout(s, 0.62, 4.65, 6.35, 1.95,
        [("轮数为什么是 6 不是 5：", {"color": C["blue"], "bold": True}),
         ("request_stop() 发出后，线程最多再睡 10 ms 才发现标志。所以计数取决于调度时机，\n"
          "同一份代码多跑几次可能得到 5 或 6。\n\n"
          "这不是 bug，是并发的常态：凡是依赖时间的输出，都别当成确定值去断言。", {})],
        tone="blue", size=11.2)
std_note(s, "本页代码需 -std=c++20（jthread / stop_token）")

# ============ 06 mutex 与三种锁 ============
s = blank(prs); y = body_head(s, "互斥", "mutex 只是门闩，三种锁决定你怎么关门", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [2.05, 3.30, 3.20, 3.53], [
    ["锁", "特点", "什么时候用", "代价 / 注意"],
    ["lock_guard", "构造加锁、析构解锁，不能手动解", "绝大多数场景，临界区短", "不能提前解锁、不能条件等待"],
    ["unique_lock", "可 lock / unlock / 转移所有权", "要配条件变量、要中途解锁", "多一个 bool，略慢"],
    ["scoped_lock", "一次锁多把，内部防死锁（C++17）", "同时需要两把以上", "锁的个数是编译期固定的"],
], size=11, row_h=0.68)
code = """std::mutex m;
int shared = 0;

{   // 绝大多数时候这样就够
    std::lock_guard<std::mutex> lk(m);
    ++shared;
}   // 离开作用域自动解锁，异常也安全

// 需要两把锁时：交给 scoped_lock，别自己排顺序
std::scoped_lock lk(mA, mB);"""
code_block(s, 0.62, 4.55, 6.35, 1.95, code, size=9.8, highlight=[11], theme="light")
paras(s, 7.15, 4.55, 5.55, 2.00, [
    ("优先级：lock_guard > scoped_lock > unique_lock", {"color": C["ink"], "bold": True}),
    ("能表达「只锁一段」就别用 unique_lock——它的灵活性来自额外的状态，也带来「忘了解锁」的可能。", {"color": C["gray"]}),
    ("临界区越小越好", {"color": C["ink"], "bold": True}),
    ("锁里只放共享数据的读写，别放 sleep、IO、回调、日志。", {"color": C["gray"]}),
], size=10.8, gap=6)

# ============ 07 数据竞争：TSan 实测 ============
s = blank(prs); y = body_head(s, "数据竞争", "两个线程 += 同一个变量，结果少了一半", lecture=LEC)
code = """long counter = 0;                  // 普通 long，不是原子
void add() {
    for (int i = 0; i < 1000000; ++i) ++counter;
}
int main() {
    std::thread a(add), b(add);
    a.join(); b.join();
    std::cout << counter << "（期望 2000000）\\n";
}"""
code_block(s, 0.62, 1.32, 6.05, 2.55, code, size=9.9, highlight=[2], theme="light")
out_block(s, 6.90, 1.32, 5.80, 1.32, [
    "$ g++ -O0 -pthread lost.cpp && ./lost",
    "counter = 1011156（期望 2000000）",
    "counter = 1025064（期望 2000000）",
], size=9.4, accent="C05621", label="实测：每次都少一半")
out_block(s, 6.90, 2.78, 5.80, 1.12, [
    "$ g++ -O2 -pthread lost.cpp && ./lost",
    "counter = 2000000（期望 2000000）",
], size=9.4, label="换成 -O2：居然「对了」")
callout(s, 0.62, 4.75, 6.05, 1.85,
        [("-O2 反而对了，更危险：", {"color": "C05621", "bold": True}),
         ("编译器把 100 万次 ++ 合并成一次加法（它不知道别的线程在看这个变量），\n"
          "于是「碰巧」正确。换编译器、换优化级别、换 CPU，又会错。\n\n"
          "结论：数据竞争的结果不能靠跑一次来判断对错，只能靠工具。", {})],
        tone="amber", size=11.2)
paras(s, 6.90, 4.05, 5.80, 2.55, [
    ("TSan 一眼看穿", {"color": C["ink"], "bold": True}),
    ("g++ -fsanitize=thread 会直接报 data race，并给出两个线程各自的调用栈。", {"color": C["gray"]}),
    ("判据不是「有没有错」，是「有没有共享写」", {"color": C["ink"], "bold": True}),
    ("两个线程同时访问同一块内存、至少一个在写、且没有同步 → 就是竞争。哪怕这次结果对。", {"color": C["gray"]}),
], size=10.8, gap=6)

# ============ 08 为什么 ++ 会丢更新（图）============
s = blank(prs); y = body_head(s, "数据竞争", "++counter 不是一步，是「读 → 改 → 写」三步", lecture=LEC)
text(s, 0.62, 1.30, 12.08, 0.30,
     "counter++ 在机器层面是三条指令：把值读进寄存器、寄存器加一、写回内存。中间任何时刻都可能被切走。",
     size=12, color=C["gray"])
table(s, 0.62, 1.78, 8.15, [1.05, 3.10, 3.10, 0.90], [
    ["时刻", "线程 A", "线程 B", "内存值"],
    ["t1", "读 counter → 寄存器 5", "—", "5"],
    ["t2", "—", "读 counter → 寄存器 5", "5"],
    ["t3", "寄存器 +1 → 6", "—", "5"],
    ["t4", "—", "寄存器 +1 → 6", "5"],
    ["t5", "写回 6", "—", "6"],
    ["t6", "—", "写回 6", "6"],
], size=11, row_h=0.55)
rect(s, 9.05, 1.78, 3.65, 3.57, fill=C["card_bg"], radius=True)
rect(s, 9.05, 1.78, 3.65, 0.06, fill="C05621")
paras(s, 9.25, 2.02, 3.25, 3.15, [
    ("两次自增，只加了 1", {"color": "C05621", "bold": True}),
    ("B 读到的是 A 写回之前的旧值，A 的结果被覆盖。", {"color": C["gray"]}),
    ("这就是「丢更新」", {"color": C["ink"], "bold": True}),
    ("窗口越窄越难复现；压力一大必然出现。", {"color": C["gray"]}),
    ("三条修法", {"color": C["ink"], "bold": True}),
    ("① 加锁 ② 用 ++counter（fetch_add）③ 每个线程各记各的，最后汇总。", {"color": C["gray"]}),
], size=10.4, gap=8)
callout(s, 0.62, 6.35, 8.15, 0.55,
        [("注意：这个错误和「锁没加对」是两回事——这里根本没有锁。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11.5)

# ============ 09 atomic 的边界（实测）============
s = blank(prs); y = body_head(s, "原子量", "atomic 保证单次读写，不保证「读-改-写」整体", lecture=LEC)
code = """std::atomic<int> counter{0};

// ✗ 仍然是三步：load → +1 → store，中间可被插入
void add() {
    for (int i = 0; i < 1000000; ++i)
        counter = counter + 1;
}

// ✓ 一条不可分割的指令
void add2() {
    for (int i = 0; i < 1000000; ++i) ++counter;
}"""
code_block(s, 0.62, 1.32, 6.15, 2.05, code, size=9.9, highlight=[4, 7], theme="light")
out_block(s, 7.00, 1.32, 5.70, 1.32, [
    "counter = counter + 1  →  1257968",
    "                        →  1304339",
    "                        →  1273121",
], size=9.4, accent="C05621", label="实测：atomic 也丢了三分之一")
out_block(s, 7.00, 2.78, 5.70, 1.12, [
    "++counter（fetch_add）  →  2000000",
], size=9.4, label="实测：这才是原子的")
text(s, 0.62, 3.58, 6.15, 0.30, "哪些操作是「一次原子」", size=13, color=C["blue"], bold=True)
paras(s, 0.62, 3.98, 6.15, 2.35, [
    ("✓ 一次原子：load / store / fetch_add / exchange / compare_exchange", {"color": "1B7A3D", "bold": True}),
    ("✗ 不是原子：a = b + c、a++ 之外的读改写组合、两个变量的联动更新", {"color": "C05621", "bold": True}),
    ("需要「检查后动作」时，用 compare_exchange 写循环，或者干脆加锁——后者更好读。", {"color": C["gray"]}),
], size=10.8, gap=7)
callout(s, 7.00, 4.05, 5.70, 2.30,
        [("一句话判断：", {"color": C["blue"], "bold": True}),
         ("你的语句里出现了两次 counter 吗？出现了就不是原子操作，atomic 帮不了你。\n\n"
          "atomic 解决的是「单个变量的读写不撕裂」，不是「业务逻辑的互斥」。", {})],
        tone="blue", size=11.2)

# ============ 10 内存序 ============
s = blank(prs); y = body_head(s, "原子量", "内存序：只讲 relaxed 和 seq_cst 两种", lecture=LEC)
table(s, 0.62, 1.32, 7.55, [1.85, 2.85, 2.85], [
    ["内存序", "保证什么", "什么时候用"],
    ["seq_cst（默认）", "所有线程看到的原子操作顺序一致，像一条全局时间线", "默认就用它，除非你测出瓶颈"],
    ["relaxed", "只保证这一条指令原子，不管与其他变量的先后", "纯计数器（统计次数、序号）"],
    ["acquire / release", "配对使用：release 之前写的，acquire 之后能看到", "「发布数据 + 等它就绪」"],
], size=10.8, row_h=0.72)
code = """std::atomic<int> cnt{0};
cnt.fetch_add(1, std::memory_order_relaxed);   // 只要计数对，不管顺序

// 用 relaxed 保护数据是错的：
data = 42;                       // ① 普通写
ready.store(true, relaxed);      // ② 别的线程可能先看到 ②
// 另一个线程 if (ready.load(relaxed)) use(data);   // data 还没写好"""
code_block(s, 0.62, 4.36, 7.55, 1.62, code, size=9.6, highlight=[5, 6], theme="light")
paras(s, 8.55, 1.32, 4.15, 4.95, [
    ("为什么默认 seq_cst", {"color": C["ink"], "bold": True}),
    ("它最慢，但也最难写错。x86 上 load/store 本来就有较强顺序，性能差距常常测不出来。", {"color": C["gray"]}),
    ("relaxed 的适用面很窄", {"color": C["ink"], "bold": True}),
    ("只适合「我不关心它和别人的先后」的计数。一旦它被用来「通知别人数据好了」，就必须 release/acquire。", {"color": C["gray"]}),
    ("读 ROS2 源码时", {"color": C["ink"], "bold": True}),
    ("看到 memory_order_relaxed 基本都是统计量；看到 acquire/release，说明在传数据，要顺着找配对的那一半。", {"color": C["gray"]}),
], size=10.8, gap=8)
callout(s, 0.62, 6.25, 7.55, 0.55,
        [("规矩：拿不准就写默认（seq_cst），别为了「显得懂」加 relaxed。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11)

# ============ 11 条件变量 ============
s = blank(prs); y = body_head(s, "线程协作", "条件变量：等一个「条件成立」，而不是轮询", lecture=LEC)
code = """std::mutex m;
std::condition_variable cv;
std::deque<Sample> q;

// 消费者
std::unique_lock<std::mutex> lk(m);
cv.wait(lk, [&]{ return !q.empty() || stop; });   // 带谓词！
if (q.empty()) return;                            // stop 且空 → 退出
Sample s = std::move(q.front());
q.pop_front();
lk.unlock();                                      // 先解锁
cv.notify_one();                                  // 再通知（别在锁里通知）

// 生产者
{ std::lock_guard<std::mutex> lk(m); q.push_back(s); }
cv.notify_one();"""
code_block(s, 0.62, 1.32, 6.55, 2.58, code, size=9.6, highlight=[7, 13, 16], theme="light")
text(s, 7.40, 1.36, 5.30, 0.30, "wait 到底做了什么", size=13, color=C["blue"], bold=True)
paras(s, 7.40, 1.76, 5.30, 3.55, [
    ("① 原子地「解锁 + 睡下」", {"color": C["ink"], "bold": True}),
    ("这两步必须一起完成，否则通知会落在解锁和睡下之间——这就是「丢失唤醒」。", {"color": C["gray"]}),
    ("② 被唤醒后重新加锁，再检查谓词", {"color": C["ink"], "bold": True}),
    ("条件不成立就继续睡。所以谓词是必须的，不是可选的写法。", {"color": C["gray"]}),
    ("③ 谓词版本等价于 while 循环", {"color": C["ink"], "bold": True}),
    ("cv.wait(lk, pred) 就是 while (!pred()) cv.wait(lk); 的简写。", {"color": C["gray"]}),
], size=10.8, gap=7)
callout(s, 0.62, 4.15, 6.55, 1.05,
        [("为什么叫「条件变量」而不是「信号量」：", {"color": C["blue"], "bold": True}),
         ("它不记数，只负责「条件可能变了，醒来看一眼」。\n真正的条件由你自己写在谓词里。", {})],
        tone="blue", size=10.8)

# ============ 12 条件变量三个坑 ============
s = blank(prs); y = body_head(s, "线程协作", "条件变量的三个坑，全部来自「忘了谓词」", lecture=LEC)
rows = [
    ("丢失唤醒", "先 notify，后 wait",
     "通知发出时没人在等，事件就丢了，消费者永远睡下去。",
     "先改状态（入队）再 notify；状态本身是真相，通知只是提醒。"),
    ("虚假唤醒", "用 if 而不是 while",
     "操作系统可能无缘无故唤醒你；if 只检查一次，条件其实没成立就往下走了。",
     "一律用带谓词的 wait，它内部是 while。"),
    ("惊群 / 空转", "notify_all 叫醒所有人，或干脆 while 轮询",
     "多个消费者被同时叫醒，只有一个能拿到数据，其余白醒；轮询则把 CPU 烧满。",
     "一个数据只叫一个：notify_one；没有共享队列时再考虑 notify_all。"),
]
for i, (name, wrong, why, right) in enumerate(rows):
    ry = 1.30 + i * 1.48
    rect(s, 0.62, ry, 12.08, 1.34, fill=C["card_bg"], radius=True)
    rect(s, 0.62, ry, 0.07, 1.34, fill="C05621")
    text(s, 0.90, ry + 0.14, 2.35, 0.30, name, size=13, color="C05621", bold=True)
    text(s, 0.90, ry + 0.50, 2.35, 0.55, wrong, size=9.8, color=C["gray"], line_spacing=1.2)
    text(s, 3.40, ry + 0.14, 4.35, 0.30, "现象", size=10, color=C["gray_foot"], bold=True)
    text(s, 3.40, ry + 0.44, 4.35, 0.95, why, size=10.2, color=C["ink"], line_spacing=1.25)
    text(s, 7.95, ry + 0.14, 4.55, 0.30, "正确做法", size=10, color=C["gray_foot"], bold=True)
    text(s, 7.95, ry + 0.44, 4.55, 0.95, right, size=10.2, color="1B7A3D", line_spacing=1.25)
callout(s, 0.62, 5.85, 12.08, 0.62,
        [("三个坑的共同点：把「通知」当成了「状态」。通知会丢，状态不会。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11.5)

# ============ 13 三线程架构图 ============
s = blank(prs); y = body_head(s, "实战", "三线程流水线：采集 → 有界队列 → 控制", lecture=LEC)
flow_box(s, 0.62, 1.45, 3.05, 1.05, "采集线程", "每 2 ms 产一个样本", "0F766E")
flow_box(s, 4.05, 1.45, 4.05, 1.05, "有界队列（容量 8）", "满则阻塞生产者 · 空则阻塞消费者", "1E4FA8")
flow_box(s, 8.55, 1.45, 3.15, 1.05, "控制线程", "每 5 ms 取一个样本", "6A5ACD")
arrow(s, 3.72, 1.85, w=0.28)
arrow(s, 8.15, 1.85, w=0.28)
# 背压回箭头
rect(s, 4.05, 2.62, 4.05, 0.04, fill="C05621")
text(s, 3.57, 2.74, 5.00, 0.28, "队列满 → 生产者阻塞（背压，而不是丢数据或撑爆内存）",
     size=9.2, color="C05621", align=PP_ALIGN.CENTER)
paras(s, 0.62, 3.20, 5.85, 2.60, [
    ("为什么是「有界」队列", {"color": C["ink"], "bold": True}),
    ("无界队列在消费者变慢时会一直涨，最后吃光内存被杀。有界队列把压力立刻传回生产者。", {"color": C["gray"]}),
    ("为什么不用一把锁保护一切", {"color": C["ink"], "bold": True}),
    ("锁的粒度决定并行度：队列一把锁，两个线程就能真正同时干活。", {"color": C["gray"]}),
], size=10.8, gap=7)
paras(s, 6.85, 3.20, 5.85, 2.60, [
    ("线程数 = 独立的时间线数", {"color": C["ink"], "bold": True}),
    ("不是越多越好：每条线有自己的栈（默认 8 MB）和调度开销，还要处理它和其他线的同步。", {"color": C["gray"]}),
    ("停止也要设计", {"color": C["ink"], "bold": True}),
    ("退出时先置 stop 标志，再 notify_all 叫醒所有等待者，否则 join 永远等不到。", {"color": C["gray"]}),
], size=10.8, gap=7)
callout(s, 0.62, 5.95, 12.08, 0.62,
        [("这个结构就是 ROS2 里「订阅回调 → 中间件队列 → 执行器线程」的简化版。", {"color": C["blue"], "bold": True})],
        tone="blue", size=11.5)

# ============ 14 有界队列代码 ============
s = blank(prs); y = body_head(s, "实战", "有界阻塞队列：两个条件变量，一把锁", lecture=LEC)
code = """template <typename T>
class BoundedQueue {
public:
    bool push(T v) {                      // 满则阻塞生产者
        std::unique_lock<std::mutex> lk(m_);
        not_full_.wait(lk, [&]{ return q_.size() < cap_ || stop_; });
        if (stop_) return false;          // 唯一的逃生口
        q_.push_back(std::move(v));
        lk.unlock();                      // 先解锁
        not_empty_.notify_one();          // 再通知
        return true;
    }
    bool pop(T& out) {                    // 空则阻塞消费者
        std::unique_lock<std::mutex> lk(m_);
        not_empty_.wait(lk, [&]{ return !q_.empty() || stop_; });
        if (q_.empty()) return false;
        out = std::move(q_.front());
        q_.pop_front();
        lk.unlock();
        not_full_.notify_one();
        return true;
    }
};"""
code_block(s, 0.62, 1.32, 7.05, 3.70, code, size=10.2, highlight=[6, 8, 10], theme="light")
paras(s, 7.95, 1.32, 4.75, 3.35, [
    ("两个条件变量，各管一个方向", {"color": C["ink"], "bold": True}),
    ("not_empty_ 叫醒消费者，not_full_ 叫醒生产者。共用一个也能跑，但 notify_all 会把对面也吵醒。", {"color": C["gray"]}),
    ("谓词里必须带 stop_", {"color": C["ink"], "bold": True}),
    ("否则队列满时生产者永远等，join 卡死。stop 是唯一的逃生口。", {"color": C["gray"]}),
    ("先 unlock 再 notify", {"color": C["ink"], "bold": True}),
    ("在锁里 notify，被叫醒的线程会立刻又撞在锁上，白等一轮。", {"color": C["gray"]}),
], size=10.2, gap=7)
callout(s, 7.95, 4.85, 4.75, 1.95,
        [("没写出来的成员：", {"color": C["blue"], "bold": True}),
         ("std::deque<T> q_;  size_t cap_;  bool stop_ = false;\n"
          "mutable std::mutex m_;\n"
          "std::condition_variable not_empty_, not_full_;\n\n"
          "cap_ 由构造函数传入（容量 8）；peak_ 只是诊断用的最大深度。", {})],
        tone="blue", size=10.2)

# ============ 15 实测输出 ============
s = blank(prs); y = body_head(s, "实战", "跑一遍：100 个样本，队列顶到了上限", lecture=LEC)
out_block(s, 0.62, 1.32, 7.20, 1.35, [
    "$ ./pipeline        # 采集 2 ms/个，控制 5 ms/个，队列容量 8",
    "produced=100 consumed=100 peak=8 sum=49.5",
    "（连跑三次，输出完全一致）",
], size=9.8, label="运行结果（本机实测）")
text(s, 0.62, 2.85, 7.20, 0.30, "三个数各说明一件事", size=13, color=C["blue"], bold=True)
items = [
    ("produced = consumed = 100", "没有丢样本，也没有重复消费——队列的进出是配对的。"),
    ("peak = 8", "队列一直顶到容量上限：生产 2 ms 比消费 5 ms 快，背压全程生效。"),
    ("sum = 49.5", "0.00 + 0.01 + … + 0.99 = 49.5，与单线程顺序计算完全一致。"),
]
for i, (t, d) in enumerate(items):
    cy = 3.25 + i * 1.02
    rect(s, 0.62, cy, 7.20, 0.90, fill=C["card_bg"], radius=True)
    rect(s, 0.62, cy, 0.06, 0.90, fill=C["blue"])
    text(s, 0.86, cy + 0.10, 6.85, 0.30, t, size=11.5, color=C["ink"], bold=True, font=MONO)
    text(s, 0.86, cy + 0.44, 6.85, 0.36, d, size=10.2, color=C["gray"])
callout(s, 8.05, 1.32, 4.65, 3.00,
        [("为什么这次输出是确定的", {"color": C["blue"], "bold": True}),
         ("因为线程之间只通过队列交换数据，没有共享可变状态；\n"
          "结果与调度顺序无关——这叫「数据所有权清晰」。\n\n"
          "并发代码能写出确定结果，靠的是设计，不是运气。", {})],
        tone="blue", size=11)
callout(s, 8.05, 4.50, 4.65, 2.35,
        [("怎么验证它真的对", {"color": C["ink"], "bold": True}),
         ("① 结果和单线程版本对拍（sum 一致）\n"
          "② TSan 跑一遍，确认零报告\n"
          "③ 把容量改成 1 和 1000 各跑一次，看行为是否仍成立", {})],
        tone="amber", size=10.8)

# ============ 16 future / promise / async ============
s = blank(prs); y = body_head(s, "异步", "要返回值：future / promise / async", lecture=LEC)
code = """int heavy(int n) { sleep(50ms); return n * n; }

// 1 async：像调普通函数，结果是个 future
auto f1 = std::async(std::launch::async, heavy, 7);
std::cout << "主线程先干别的\\n";
std::cout << f1.get() << "\\n";          // get() 阻塞到就绪，且只能一次

// 2 promise / future：把结果从线程里递出来
std::promise<int> pr;
auto fu = pr.get_future();
std::thread t([&]{ sleep(20ms); pr.set_value(42); });
std::cout << fu.get() << "\\n";
t.join();

// 3 deferred：不调 get() 就根本不执行
auto f2 = std::async(std::launch::deferred, heavy, 3);"""
code_block(s, 0.62, 1.32, 6.55, 2.80, code, size=9.4, highlight=[4, 9, 15], theme="light")
out_block(s, 7.40, 1.32, 5.30, 1.70, [
    "主线程先干别的",
    "async 结果 = 49",
    "promise 结果 = 42",
    "deferred 未 get 前不执行",
    "deferred 结果 = 9",
], size=9.4)
text(s, 7.40, 3.20, 5.30, 0.30, "三者的分工", size=13, color=C["blue"], bold=True)
paras(s, 7.40, 3.60, 5.30, 1.90, [
    ("async：一行拿到「将来会有」的值", {"color": C["ink"], "bold": True}),
    ("不用自己建线程，也不用管它什么时候结束。", {"color": C["gray"]}),
    ("promise：线程之间的一次性信箱", {"color": C["ink"], "bold": True}),
    ("线程内部 set_value，外部 get() 取；适合「任务跑完通知我」。", {"color": C["gray"]}),
    ("get() 只能调一次", {"color": C["ink"], "bold": True}),
    ("第二次调抛 future_error；要多次读就先 get 出来存着。", {"color": C["gray"]}),
], size=10.4, gap=6)

callout(s, 0.62, 4.35, 6.55, 1.30,
        [("异常也能跨线程：", {"color": C["blue"], "bold": True}),
         ("任务里 throw 的异常会被 future 捕获，在 get() 时重新抛出。\n"
          "所以 get() 要放在 try 里——这也是 async 比「自己开线程 + 全局错误码」干净的地方。", {})],
        tone="blue", size=10.8)

# ============ 17 async 策略陷阱 ============
s = blank(prs); y = body_head(s, "异步", "async 的两种策略，和一个会咬人的析构", lecture=LEC)
table(s, 0.62, 1.32, 12.08, [2.20, 4.60, 5.28], [
    ["策略", "行为", "适合"],
    ["launch::async", "立刻开一个新线程跑", "要并行、要现在就动"],
    ["launch::deferred", "不跑，等到 get() / wait() 才在当前线程跑", "可能用不上、想省线程"],
    ["不写（默认）", "由实现决定，可能是上面任一种", "不要这么写——行为不可移植"],
], size=10.8, row_h=0.66)
code = """// 陷阱：future 析构会阻塞
{
    auto f = std::async(std::launch::async, slow_task);   // 开跑了
}   // f 析构 → 等 slow_task 结束才返回（async 策略的规矩）

// 想要"后台跑、不等待"：把 future 存起来，别让它提前析构
auto f = std::async(std::launch::async, slow_task);"""
code_block(s, 0.62, 4.05, 7.35, 1.32, code, size=9.6, highlight=[4], theme="light")
paras(s, 8.35, 4.05, 4.35, 1.85, [
    ("为什么 async 的 future 特殊", {"color": C["ink"], "bold": True}),
    ("它是唯一「析构时可能阻塞」的 future——因为标准要求它保证任务真的跑完。", {"color": C["gray"]}),
    ("deferred 的 future 析构不会跑任务", {"color": C["ink"], "bold": True}),
    ("任务被悄悄丢掉，也不报错。要结果就必须 get()。", {"color": C["gray"]}),
], size=10.4, gap=6)
callout(s, 0.62, 6.15, 12.08, 0.70,
        [("工程建议：", {"color": C["blue"], "bold": True}),
         ("显式写 launch::async，并且明确 future 的生命周期；不要依赖「默认策略」这种实现自由度。", {})],
        tone="blue", size=11.5)

# ============ 18 线程池 ============
s = blank(prs); y = body_head(s, "异步", "线程池：线程很贵，别为每个任务新建一个", lecture=LEC)
code = """class ThreadPool {
public:
    explicit ThreadPool(size_t n);        // 起 n 个 worker 跑 loop()
    ~ThreadPool() {                       // 停止：置标志 + 叫醒 + join
        { std::lock_guard<std::mutex> lk(m_); stop_ = true; }
        cv_.notify_all();
        for (auto& t : workers_) t.join();
    }
    void submit(std::function<void()> job) {
        { std::lock_guard<std::mutex> lk(m_); jobs_.push(std::move(job)); }
        cv_.notify_one();
    }
private:
    void loop() {
        for (;;) {
            std::function<void()> job;
            {
                std::unique_lock<std::mutex> lk(m_);
                cv_.wait(lk, [this]{ return stop_ || !jobs_.empty(); });
                if (stop_ && jobs_.empty()) return;
                job = std::move(jobs_.front()); jobs_.pop();
            }
            job();                        // 锁外执行！
        }
    }
};"""
code_block(s, 0.62, 1.32, 7.30, 4.10, code, size=10.2, highlight=[23], theme="light")
paras(s, 8.20, 1.32, 4.50, 2.70, [
    ("为什么要有池", {"color": C["ink"], "bold": True}),
    ("建一个线程要分配栈、走一次系统调用，量级在几十微秒；任务本身可能只有几微秒。", {"color": C["gray"]}),
    ("固定 N 个 worker 也限制了并发度", {"color": C["ink"], "bold": True}),
    ("不会因为任务突然变多而创建上千线程把机器拖垮。", {"color": C["gray"]}),
], size=10.4, gap=7)
out_block(s, 8.20, 4.10, 4.50, 1.20, [
    "20 个任务 × 10 ms，4 线程",
    "总耗时 52 ms（串行要 200 ms）",
], size=9.4, label="运行结果（本机实测）")
callout(s, 8.20, 5.42, 4.50, 1.30,
        [("一个致命坑：", {"color": "C05621", "bold": True}),
         ("任务里再提交任务并等它完成 → 4 个 worker 全在等，队列永远没人取，死锁。", {})],
        tone="amber", size=10.5)

# ============ 19 死锁四种形态 ============
s = blank(prs); y = body_head(s, "死锁", "四种死锁形态，最后一种最隐蔽", lecture=LEC)
forms = [
    ("① 交叉等待（AB-BA）", "线程 1 拿 A 再要 B，线程 2 拿 B 再要 A，各持一把互不相让。",
     "最经典，也最容易在「我给这个函数加把锁」时引入。"),
    ("② 自锁", "同一个线程对非递归 mutex 锁了两次，第二次永远等自己。",
     "常见于「加锁的函数调用了另一个也加锁的函数」。"),
    ("③ 忘记唤醒", "等待者睡下，但退出路径上忘了 notify，join 永远等不到。",
     "stop 标志改了却没 notify_all，是最常见的退出死锁。"),
    ("④ 锁内调用未知代码", "持锁时调用回调 / 虚函数 / 插件，对方内部又去拿同一把锁。",
     "隐蔽：代码不在你眼前，调用链一深就查不出来。"),
]
for i, (t, d, note) in enumerate(forms):
    cx = 0.62 + (i % 2) * 6.16
    cy = 1.32 + (i // 2) * 1.62
    rect(s, cx, cy, 5.92, 1.46, fill=C["card_bg"], radius=True)
    rect(s, cx, cy, 5.92, 0.06, fill="C05621")
    text(s, cx + 0.22, cy + 0.16, 5.50, 0.30, t, size=12.5, color="C05621", bold=True)
    text(s, cx + 0.22, cy + 0.50, 5.50, 0.46, d, size=10.2, color=C["ink"], line_spacing=1.2)
    text(s, cx + 0.22, cy + 1.00, 5.50, 0.36, note, size=9.4, color=C["gray"], line_spacing=1.15)
callout(s, 0.62, 4.68, 12.08, 1.42,
        [("死锁的四个必要条件（缺一不可）：", {"color": C["blue"], "bold": True}),
         ("互斥 · 持有并等待 · 不可剥夺 · 循环等待。前三个改不掉，能动手的只有第四个：打破循环等待。\n\n", {}),
         ("怎么发现：", {"color": "C05621", "bold": True}),
         ("程序不崩、不报错、CPU 接近 0、就是不往下走——这时 gdb attach 看 bt，所有线程都停在 lock 上。", {})],
        tone="blue", size=11.5)

# ============ 20 死锁预防 + TSan ============
s = blank(prs); y = body_head(s, "死锁", "打破循环等待：三条能落地的规矩", lecture=LEC)
code = """std::mutex mA, mB;

// ✗ 两个线程的加锁顺序相反
void t1() { std::lock_guard<std::mutex> a(mA), b(mB); }
void t2() { std::lock_guard<std::mutex> b(mB), a(mA); }

// ✓ 交给 scoped_lock：一次锁多把，内部按固定策略避免死锁
void t1() { std::scoped_lock lk(mA, mB); }
void t2() { std::scoped_lock lk(mB, mA); }"""
code_block(s, 0.62, 1.32, 6.35, 2.22, code, size=9.8, highlight=[5, 8], theme="light")
out_block(s, 7.15, 1.32, 5.55, 1.78, [
    "WARNING: ThreadSanitizer:",
    "  lock-order-inversion (potential deadlock)",
    "  Cycle in lock order graph:",
    "  M0 => M1 => M0",
    "  Mutex M1 acquired here while",
    "  holding mutex M0 in thread T1",
], size=9.0, accent="C05621", label="TSan 报告（本机实测，退出码 66）")
paras(s, 7.15, 3.26, 5.55, 1.10, [
    ("它说「潜在」，程序这次没卡", {"color": "C05621", "bold": True}),
    ("这份代码跑一次是正常结束的——但 TSan 记录了「谁在持有什么时又拿了什么」，"
     "构出锁序图，发现 M0→M1 与 M1→M0 成环，直接判死刑。", {"color": C["gray"]}),
], size=10.5, gap=5)
text(s, 0.62, 4.55, 12.08, 0.30, "三条规矩", size=13, color=C["blue"], bold=True)
rules = [("一次锁多把，用 scoped_lock", "别自己排顺序，标准库的实现比你稳"),
         ("非要手动：全局固定顺序", "按地址、按 ID、按层级，全项目写进文档"),
         ("锁内不做回调、不调外部代码", "你无法知道对方会去拿哪把锁")]
for i, (t, d) in enumerate(rules):
    cy = 4.95 + i * 0.72
    text(s, 0.62, cy + 0.06, 0.30, 0.26, f"{i+1}", size=11, color=C["blue"], bold=True)
    text(s, 0.95, cy + 0.04, 4.10, 0.30, t, size=11, color=C["ink"], bold=True)
    text(s, 5.15, cy + 0.06, 7.55, 0.28, d, size=10.2, color=C["gray"])

# ============ 21 锁的代价与伪共享 ============
s = blank(prs); y = body_head(s, "性能", "锁的代价，和看不见的伪共享", lecture=LEC)
out_block(s, 0.62, 1.32, 6.15, 1.55, [
    "相邻（同一缓存行）: 737.6 ms",
    "填充到两行        : 122.3 ms",
    "",
    "两个线程各加各的变量，却互相拖慢 6 倍",
], size=9.6, accent="C05621", label="实测：两个 atomic 各加 2000 万次")
paras(s, 0.62, 3.05, 6.15, 2.60, [
    ("缓存行是 64 字节，不是 8 字节", {"color": C["ink"], "bold": True}),
    ("两个 atomic<long> 挨着放，就落在同一行；一个线程写，另一个线程的缓存副本立刻失效，只能重新去内存拿。", {"color": C["gray"]}),
    ("这叫伪共享：逻辑上不共享，物理上共享", {"color": C["ink"], "bold": True}),
    ("它不改结果，只让程序慢几倍——所以永远查不出来，只能靠知道。", {"color": C["gray"]}),
], size=10.8, gap=7)
code = """struct Bad  { std::atomic<long> a, b; };  // 同一行
struct Good {
    std::atomic<long> a;
    alignas(64) char pad[64];             // 隔开
    std::atomic<long> b;
};"""
code_block(s, 7.15, 1.32, 5.55, 1.55, code, size=9.6, highlight=[4], theme="light")
callout(s, 7.15, 3.05, 5.55, 2.60,
        [("锁的开销从哪来", {"color": C["blue"], "bold": True}),
         ("① 无竞争时一次原子指令（约 20 ns）\n"
          "② 有竞争时要进内核睡眠、唤醒（微秒级）\n"
          "③ 竞争激烈时大量时间花在排队上\n\n"
          "所以：临界区要短，锁要少，能不用锁就不用锁。", {})],
        tone="blue", size=11)
callout(s, 0.62, 5.85, 12.08, 1.00,
        [("实践顺序：", {"color": C["blue"], "bold": True}),
         ("先让每个线程有自己的数据（无共享）→ 不得已再上 atomic（单变量）→ 再不得已才加锁（多变量、复合操作）。反过来做，性能一定难看。", {})],
        tone="blue", size=11.5)

# ============ 22 线程安全的三个层次 ============
s = blank(prs); y = body_head(s, "设计", "线程安全的三层，从上往下越来越贵", lecture=LEC)
levels = [
    ("① 无共享", "每个线程一份数据，靠消息/队列传递所有权",
     "最快，也最难写错。ROS2 的节点、进程隔离都是这个思路。", "1B7A3D"),
    ("② 不可变", "数据构造完就不再改，const 对象多线程随便读",
     "读多写少时的最优解；配置、标定参数、地图都属于这类。", "0F766E"),
    ("③ 同步", "mutex / atomic / 条件变量保护共享可变状态",
     "最灵活，也最容易出错；前面二十页讲的都是它。", "C05621"),
]
for i, (t, d, note, col) in enumerate(levels):
    cy = 1.32 + i * 1.62
    rect(s, 0.62, cy, 12.08, 1.46, fill=C["card_bg"], radius=True)
    rect(s, 0.62, cy, 0.07, 1.46, fill=col)
    text(s, 0.95, cy + 0.18, 2.60, 0.34, t, size=14, color=col, bold=True)
    text(s, 3.70, cy + 0.16, 8.75, 0.34, d, size=11.5, color=C["ink"])
    text(s, 3.70, cy + 0.62, 8.75, 0.62, note, size=10.2, color=C["gray"], line_spacing=1.25)
callout(s, 0.62, 6.20, 12.08, 0.75,
        [("判断标准很简单：", {"color": C["blue"], "bold": True}),
         ("你能说清「这块数据归谁」吗？说得清，就不需要锁；说不清，加多少锁都不安全。", {})],
        tone="blue", size=11.5)

# ============ 23 什么时候别用多线程 ============
s = blank(prs); y = body_head(s, "取舍", "四种不该上多线程的情况", lecture=LEC)
cases = [
    ("任务本身比建线程还短", "几十微秒的任务开一个线程，调度开销比干活还多；用线程池或干脆串行。"),
    ("数据耦合得死死的", "如果每个线程都要读写同一堆状态，你最终会得到「一把大锁 + 更慢的程序」。"),
    ("你只是想让界面别卡", "那是「别阻塞」，一个异步任务就够，不需要一套线程架构。"),
    ("还没测过单线程有多慢", "先 profile，再决定。很多「必须并发」的场景，单线程优化一下就够了。"),
]
for i, (t, d) in enumerate(cases):
    cy = 1.32 + i * 1.18
    rect(s, 0.62, cy, 12.08, 1.02, fill=C["card_bg"], radius=True)
    rect(s, 0.77, cy + 0.22, 0.34, 0.34, fill="C05621", radius=True)
    text(s, 0.77, cy + 0.25, 0.34, 0.28, "✕", size=12, color=C["white"], bold=True,
         align=PP_ALIGN.CENTER)
    text(s, 1.28, cy + 0.16, 11.15, 0.32, t, size=13, color=C["ink"], bold=True)
    text(s, 1.28, cy + 0.54, 11.15, 0.40, d, size=10.8, color=C["gray"])
callout(s, 0.62, 6.15, 12.08, 0.80,
        [("一句话：", {"color": C["blue"], "bold": True}),
         ("并发是为了「互不阻塞」，不是为了「跑得快」。目标搞错了，就会写出又慢又难查的代码。", {})],
        tone="blue", size=11.5)

# ============ 24 ROS2 executor 与回调组 ============
s = blank(prs); y = body_head(s, "ROS2 对照", "executor 与 callback group：同一套东西的封装", lecture=LEC)
table(s, 0.62, 1.32, 7.55, [2.35, 5.20], [
    ["ROS2 概念", "对应本讲的什么"],
    ["SingleThreadedExecutor", "一个线程，所有回调排队跑——没有并发，也就没有竞争"],
    ["MultiThreadedExecutor(n)", "n 个线程从就绪队列里取回调，等价于一个线程池"],
    ["MutuallyExclusive 组", "组内回调互斥，等于「给这组回调加了一把锁」"],
    ["Reentrant 组", "同一回调可以并发执行——必须自己保证线程安全"],
], size=10.2, row_h=0.64)
code = """auto cb_group = node->create_callback_group(
    rclcpp::CallbackGroupType::MutuallyExclusive);

rclcpp::SubscriptionOptions opt;
opt.callback_group = cb_group;          // 订阅挂到这个组
auto sub = node->create_subscription<Msg>("scan", 10, cb, opt);

rclcpp::executors::MultiThreadedExecutor exec(
    rclcpp::ExecutorOptions(), 4);      // 4 个线程
exec.add_node(node);
exec.spin();"""
code_block(s, 0.62, 4.62, 7.55, 1.95, code, size=9.4, highlight=[1, 5], theme="light")
paras(s, 8.45, 1.32, 4.25, 3.00, [
    ("默认是单线程", {"color": C["ink"], "bold": True}),
    ("rclcpp::spin(node) 就是一个单线程执行器：回调之间不会并发，所以默认写法里几乎没有数据竞争。", {"color": C["gray"]}),
    ("换成多线程，问题才出现", {"color": C["ink"], "bold": True}),
    ("两个回调可能同时改同一个成员变量——这时才需要 mutex，或者把它们放进同一个互斥组。", {"color": C["gray"]}),
], size=10.4, gap=7)
callout(s, 8.45, 4.45, 4.25, 2.05,
        [("20 讲会细讲", {"color": C["blue"], "bold": True}),
         ("执行器怎么取回调、互斥组怎么实现、实时性怎么保证。\n\n"
          "现在只要记住：本讲所有概念，在 ROS2 里都有对应的名字。", {})],
        tone="blue", size=10.8)

# ============ 25 并发调试清单 ============
s = blank(prs); y = body_head(s, "调试", "并发 bug 的排查顺序：从工具到设计", lecture=LEC)
steps = [
    ("1", "先跑 TSan，别看代码", "g++ -fsanitize=thread，一次运行就能列出所有 data race 与锁序反转，带双向调用栈。"),
    ("2", "卡住不动 → attach gdb 看 bt", "所有线程都停在 lock / wait 上就是死锁；对照锁序找出成环的那两把。"),
    ("3", "结果偶尔错 → 查共享可变状态", "把所有跨线程访问的变量列出来，逐个问「谁写它、什么时候写」。"),
    ("4", "还是查不出 → 缩小并发度", "把线程数降到 1 看是否复现；能复现说明是逻辑错，不是并发错。"),
]
for i, (n, t, d) in enumerate(steps):
    cy = 1.32 + i * 1.12
    rect(s, 0.62, cy, 12.08, 0.98, fill=C["card_bg"], radius=True)
    rect(s, 0.62, cy, 0.52, 0.98, fill=C["blue"])
    text(s, 0.62, cy + 0.28, 0.52, 0.34, n, size=15, color=C["white"], bold=True,
         align=PP_ALIGN.CENTER)
    text(s, 1.35, cy + 0.14, 11.10, 0.30, t, size=12.5, color=C["ink"], bold=True)
    text(s, 1.35, cy + 0.52, 11.10, 0.36, d, size=10.2, color=C["gray"])
callout(s, 0.62, 5.95, 12.08, 1.00,
        [("最后一条最重要：", {"color": C["blue"], "bold": True}),
         ("并发 bug 修不完，往往是设计问题——数据所有权没说清。这时该回去改结构（第 22 页那三层），而不是继续加锁。", {})],
        tone="blue", size=11.5)

# ============ 26 常见错误 ============
s = blank(prs); y = body_head(s, "收尾", "本讲收尾：五个最容易踩的坑", lecture=LEC)
pitfalls_list(s, y, [
    ("thread 析构时还 joinable", "直接 std::terminate，退出码 134；要么 join，要么 detach，要么换 jthread。"),
    ("以为 atomic 能保护复合操作", "counter = counter + 1 仍是 load+store 两步，实测丢三分之一；复合操作用 fetch_add 或加锁。"),
    ("加锁顺序不一致", "AB-BA 必死锁；一次锁多把用 scoped_lock，别自己排顺序。"),
    ("条件变量不用谓词", "if 而不是 while → 虚假唤醒；先 notify 后改状态 → 丢失唤醒，消费者永远睡。"),
    ("锁里做重活", "锁内 sleep / IO / 回调，等于把并发退化成串行，还额外背上死锁风险。"),
])

# ============ 27 动手任务 ============
s = blank(prs); y = body_head(s, "收尾", "动手任务：亲手造一次丢更新和一次死锁", lecture=LEC)
tasks_list(s, y, [
    ("把丢更新造出来，再修掉", "写两个线程各做 100 万次自增：先用普通 long（-O0 编译）看结果少多少，再换成 -O2 看它「变对」；然后分别用 atomic 的 ++ 与 counter = counter + 1 各跑一次，用 TSan 对四个版本各跑一遍，记录哪些版本会报 data race。"),
    ("造一次死锁，再用工具定位", "写两个线程按相反顺序锁两把 mutex，跑起来确认卡死（用 timeout 观察退出码 124）；再用 TSan 跑同一份代码，读 lock-order-inversion 报告，最后用 scoped_lock 修掉并复测。"),
], note="提示：任务 1 的四个版本结果不一样，正是并发 bug 的可怕之处——同一个错误，换个优化级别就「自愈」了。")

# ============ 28 下一讲 ============
s = blank(prs); y = body_head(s, "收尾", "下一讲：CMake 进阶", lecture=LEC)
rect(s, 0.62, 1.60, 12.08, 2.20, fill=C["callout_bg"], radius=True)
text(s, 1.00, 1.92, 11.3, 0.45, "17 · CMake 进阶：依赖、导出与 ament 对接", size=24,
     color=C["navy"], bold=True)
text(s, 1.00, 2.52, 11.3, 1.10,
     "find_package 的两种模式 · target 的 PUBLIC / PRIVATE / INTERFACE · 导出与安装\n"
     "ament_cmake 与 package.xml · 写一个能被别人 find_package 的库",
     size=13.5, color=C["ink"], line_spacing=1.35)
callout(s, 0.62, 4.05, 12.08, 1.60,
        [("本讲埋的伏笔：", {"color": C["blue"], "bold": True}),
         ("24 页那句「本讲所有概念在 ROS2 里都有对应名字」——到 18 讲会看到 rclcpp 把线程、队列、\n"
          "执行器全封装好了。但要把自己的代码接进去，前提是能被 CMake 找到、被别人 find_package：\n"
          "这就是 17 讲要解决的事。", {})],
        tone="blue", size=12.5)
text(s, 0.62, 6.15, 12.08, 0.5, "16 · 并发与多线程 · 完", size=13, color=C["gray"],
     align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
