#!/usr/bin/env bash
# f23_lab/run_all.sh —— 一条命令复现本讲全部数字
#
# 用法: ./run_all.sh            (结果同时写入 OBSERVED.txt)
# 口径: 云主机 2 vCPU(Xeon 8457C),g++ 11.4 -O2,每次绑核,取多轮中的最小值。
#       2 核共享机器上绝对毫秒有 ±20% 抖动,所以页内只引用「倍率」与「量级」。
set -e
cd "$(dirname "$0")"
CXX=${CXX:-g++}
OUT=${OUT:-OBSERVED.txt}

{
echo "=== 机器 ==="
${CXX} --version | head -1
nproc | sed 's/^/vCPU: /'
grep -m1 "model name" /proc/cpuinfo | cut -d: -f2 | sed 's/^/CPU: /'
lscpu | grep -E "L1d|L2|L3" | sed 's/^ */  /'
echo

echo "=== 1 流水线:朴素 → 去拷贝 → 换容器 → 预分配 ==="
${CXX} -std=c++17 -O2 pipeline.cpp -o /tmp/f23_pipeline
taskset -c 0 /tmp/f23_pipeline 200000
echo

echo "=== 2 AoS / SoA(2000 万点,320 MB,超过 L3) ==="
${CXX} -std=c++17 -O2 layout.cpp -o /tmp/f23_layout
taskset -c 0 /tmp/f23_layout
echo

echo "=== 3 每点 new vs 对象池 vs 预留(20 万点) ==="
${CXX} -std=c++17 -O2 alloc.cpp -o /tmp/f23_alloc
taskset -c 0 /tmp/f23_alloc
echo

echo "=== 4 顺序数组 vs 随机链 vs 预取 vs 批处理(1200 万节点) ==="
${CXX} -std=c++17 -O2 chase.cpp -o /tmp/f23_chase
taskset -c 0 /tmp/f23_chase
echo

echo "=== 5 同一份源码,五个编译选项 ==="
for f in O0:-O0 O1:-O1 O2:-O2 O3:-O3 NAT:-O2\ -march=native; do
  n=${f%%:*}; fl=${f#*:}
  ${CXX} -std=c++17 $fl opt.cpp -o /tmp/f23_opt_$n
done
for n in O0 O1 O2 O3 NAT; do
  echo "-- $n"
  for m in sum branch branchless heavy dead; do
    taskset -c 0 /tmp/f23_opt_$n $m | sed 's/^/   /'
  done
done
echo "-- 向量化报告(GCC 11:-O2 不向量化,-O3 才开)"
${CXX} -std=c++17 -O3 -fopt-info-vec-optimized=/tmp/f23_vecrep.txt opt.cpp -o /tmp/f23_x 2>/dev/null
grep "opt.cpp" /tmp/f23_vecrep.txt | sed 's/^/   /'
echo

echo "=== 6 两个 vCPU 的真实并行度 ==="
${CXX} -std=c++17 -O2 -pthread threads.cpp -o /tmp/f23_threads
taskset -c 0,1 /tmp/f23_threads
grep -h "" /sys/fs/cgroup/cpu.max 2>/dev/null | sed 's/^/cgroup cpu.max: /'
echo

echo "=== 7 1 ms 定时的抖动(普通内核,非 PREEMPT_RT) ==="
${CXX} -std=c++17 -O2 -pthread jitter.cpp -o /tmp/f23_jitter
taskset -c 0 /tmp/f23_jitter
} 2>&1 | tee "$OUT"
