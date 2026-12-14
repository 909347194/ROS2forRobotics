#!/usr/bin/env bash
# 一次跑完 12 个实验,输出写进 OBSERVED.txt
# 环境:g++ 11.4 (Ubuntu 22.04),x86_64,2 vCPU
set -u
cd "$(dirname "$0")"
OUT=OBSERVED.txt
: > "$OUT"

say() { echo -e "\n########## $* ##########" | tee -a "$OUT"; }
build() { g++ "$@" 2>>build.log; }
run() { timeout 120 "$@" 2>&1 | tee -a "$OUT"; }

: > build.log

say "01 move 语义"
build -std=c++20 -O2 01_move_semantics.cpp -o /tmp/l01 && run /tmp/l01

say "02 万能引用与 forward"
build -std=c++20 -O2 02_forwarding.cpp -o /tmp/l02 && run /tmp/l02

say "03 切片与虚析构"
build -std=c++20 -O2 03_slicing_virtual.cpp -o /tmp/l03 && run /tmp/l03

say "04 初始化/析构顺序(含 -Wreorder 警告)"
echo "--- g++ -Wreorder 的告警原文:" | tee -a "$OUT"
cat > /tmp/reorder.cpp <<'CPP'
#include <string>
struct N { std::string n; N(std::string s):n(s){} };
struct Order {
    N a{"a"}, b{"b"}, c{"c"};
    Order() : c("c"), b("b"), a("a") {}
};
int main(){ Order o; }
CPP
g++ -std=c++20 -Wreorder -c /tmp/reorder.cpp -o /tmp/reorder.o 2>&1 | sed 's/^/  /' | tee -a "$OUT"
build -std=c++20 -O2 04_raii_order.cpp -o /tmp/l04 && run /tmp/l04

say "05 悬垂:逐例 ASan(1 返回局部引用 / 2 use-after-free / 3 lambda / 4 string_view)"
export ASAN_OPTIONS=detect_stack_use_after_return=1
build -std=c++20 -O1 -g -fsanitize=address 05_dangling.cpp -o /tmp/l05 && {
  for k in 1 2 3 4; do
    echo "--- case $k" | tee -a "$OUT"
    run /tmp/l05 $k
  done
}
say "05 悬垂:关掉 ASan 再跑同一份代码"
unset ASAN_OPTIONS
build -std=c++20 -O2 05_dangling.cpp -o /tmp/l05n && run /tmp/l05n

say "06 未定义行为 -O0"
build -std=c++20 -O0 06_ub_demo.cpp -o /tmp/l06o0 && run /tmp/l06o0
say "06 未定义行为 -O2"
build -std=c++20 -O2 06_ub_demo.cpp -o /tmp/l06o2 && run /tmp/l06o2

say "07 严格别名 -O2"
build -std=c++20 -O2 07_strict_alias.cpp -o /tmp/l07 && run /tmp/l07
say "07 严格别名 -O2 -fno-strict-aliasing"
build -std=c++20 -O2 -fno-strict-aliasing 07_strict_alias.cpp -o /tmp/l07n && run /tmp/l07n

say "08 智能指针四个坑"
build -std=c++20 -O2 08_smart_ptr_trap.cpp -o /tmp/l08 && run /tmp/l08

say "09 内存序(10 万轮,取一次)"
build -std=c++20 -O2 -pthread 09_atomic_order.cpp -o /tmp/l09 && run /tmp/l09

say "10 异常安全与 noexcept"
build -std=c++20 -O2 10_exception_safety.cpp -o /tmp/l10 && run /tmp/l10

say "11 模板推导"
build -std=c++20 -O2 11_template_deduction.cpp -o /tmp/l11 && run /tmp/l11

say "12 数字类型的坑"
build -std=c++20 -O2 12_number_trap.cpp -o /tmp/l12 && run /tmp/l12

say "13 数据竞争:plain(带 TSan)"
build -std=c++20 -O1 -g -fsanitize=thread -pthread 13_race_tsan.cpp -o /tmp/l13t && run /tmp/l13t plain
say "13 数据竞争:不带 TSan,-O2 三版对照"
unset ASAN_OPTIONS
build -std=c++20 -O2 -pthread 13_race_tsan.cpp -o /tmp/l13 && {
  run /tmp/l13 plain
  run /tmp/l13 volatile
  run /tmp/l13 atomic
}
echo "--- plain 版循环被折叠的证据(objdump bump_plain):" | tee -a "$OUT"
objdump -d --no-show-raw-insn /tmp/l13 | awk '/<_ZL10bump_plainv>:/,/ret/' | head -12 | sed 's/^/  /' | tee -a "$OUT"

say "编译告警汇总(build.log)"
cat build.log | tee -a "$OUT"
echo -e "\n===== 全部完成,见 $OUT =====" | tee -a "$OUT"