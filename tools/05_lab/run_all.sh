#!/usr/bin/env bash
# 05 讲实验：一次编完、跑完，所有真实输出写入 OBSERVED.txt
# 环境：Ubuntu 22.04 / g++ 11.4 / cmake 3.22（-O2；另标注除外）
set -u
cd "$(dirname "$0")"
OUT=OBSERVED.txt
BIN=/tmp/05_lab_bin
rm -rf "$BIN" && mkdir -p "$BIN"
: > "$OUT"

say() { printf '\n########## %s ##########\n' "$*" | tee -a "$OUT"; }
run() { timeout 120 "$@" 2>&1 | tee -a "$OUT"; }

say "环境"
{ g++ --version | head -1; cmake --version | head -1; } | tee -a "$OUT"

say "01 array_demo（g++ -Wall -Wextra 真实告警 + 输出）"
g++ -std=c++17 -Wall -Wextra -O0 array_demo.cpp -o "$BIN/array_demo" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
run "$BIN/array_demo"

say "02 string_demo"
g++ -std=c++17 -Wall -Wextra -O0 string_demo.cpp -o "$BIN/string_demo" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
run "$BIN/string_demo"

say "03 vector_demo（-O2）"
g++ -std=c++17 -Wall -Wextra -O2 vector_demo.cpp -o "$BIN/vector_demo" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
run "$BIN/vector_demo"

say "04 grid_demo"
g++ -std=c++17 -Wall -Wextra -O0 grid_demo.cpp -o "$BIN/grid_demo" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
run "$BIN/grid_demo"

say "05 laser_demo（-O2）"
g++ -std=c++17 -Wall -Wextra -O2 laser_demo.cpp -o "$BIN/laser_demo" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
run "$BIN/laser_demo"

say "06 invalid（ASan 抓扩容后 heap-use-after-free）"
g++ -std=c++17 -fsanitize=address -g -O0 invalid.cpp -o "$BIN/invalid_asan" 2>&1 \
  | sed 's/^/  /' | tee -a "$OUT"
timeout 60 "$BIN/invalid_asan" > "$BIN/asan.log" 2>&1
head -14 "$BIN/asan.log" | tee -a "$OUT"

say "07 cmake_step1（第一步：add_executable 直编）"
cmake -S cmake_step1 -B "$BIN/build_step1" 2>&1 | tail -2 | tee -a "$OUT"
cmake --build "$BIN/build_step1" 2>&1 | tee -a "$OUT"
run "$BIN/build_step1/app"

say "08 cmake_demo（PUBLIC：编成库并链接）"
cmake -S cmake_demo -B "$BIN/build_demo" 2>&1 | tail -2 | tee -a "$OUT"
cmake --build "$BIN/build_demo" 2>&1 | tee -a "$OUT"
run "$BIN/build_demo/app"
ar t "$BIN/build_demo/liblaser.a" 2>&1 | tee -a "$OUT"
nm -C "$BIN/build_demo/liblaser.a" 2>/dev/null | grep -E " T nearest" | tee -a "$OUT"

say "09 cmake_private（PRIVATE：下游找不到 laser.h）"
cmake -S cmake_private -B "$BIN/build_private" > /dev/null 2>&1
cmake --build "$BIN/build_private" 2>&1 | head -12 | tee -a "$OUT"

echo -e "\nDONE -> $(pwd)/$OUT"