# P1 · 激光扫描统计器（14 页）

读完 A05（数组 / string / vector / CMake）之后的第一个完整程序：**把一段激光日志变成一张能看懂的统计表**。

| 文件 | 作用 |
|---|---|
| `gen_scan.py` | 生成 `data/scan_room.csv`：8×6 m 房间 + 门洞 + 箱子 + 柱子，12 帧 × 360 束，带噪声与掉线 |
| `include/laser_scan.hpp` | `ScanFrame` / `ScanLog` / `FrameStats` 三个结构 + 四个函数声明 |
| `src/laser_scan.cpp` | CSV 解析、有效值判定、单帧统计、直方图 |
| `src/main.cpp` | 命令行入口：表格 + 汇总 + 直方图 + 可选导出 |
| `CMakeLists.txt` | `scan_core` 静态库 + `scan_stats` 可执行文件（多文件工程的最小写法） |

## 怎么跑

```bash
cd tools/p1_lab
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
./build/scan_stats data/scan_room.csv --csv out/stats.csv
```

重出数据：`python3 gen_scan.py > data/scan_room.csv`（固定随机种子，结果可复现）。

## 实测输出（本机 g++ 13.3 · -O2）

```
规模: 12 帧 × 360 束   角度 -180°..179° 步进 1°   量程 0.12..8.00 m

frame   valid  drop0  dropFar  min_range    @angle  mean_range
0         344      5       11      1.134      -52°       3.174
...
11        345      1       14      0.809      -93°       3.293

汇总: 有效 4136 / 4320 (95.7%)   掉线 35   超量程 149
最近障碍: 0.809 m @ -91°   全段平均: 3.239 m
```

完整输出见 `out/OBSERVED.txt`，逐帧统计见 `out/stats.csv`。

## 三个容易被忽略的点

1. **无效值有两种**：`0.0` 是掉线/贴脸，`inf` 是超出量程（门洞方向）。分不开这两类，
   平均值就会被 0 拉低、被 inf 拉成 NaN。
2. **有效值判定要写成「同时满足」**：`std::isfinite(r) && r >= min && r <= max`。
   写成「不满足的取反」时，NaN 参与比较全为 false，取反后反而全票通过。
3. **角度不是字段，是下标算出来的**：`angle = angle_min + i * angle_increment`。
   这就是 `sensor_msgs::msg::LaserScan` 里为什么只存 `angle_min/increment` 而不存每个角度。
