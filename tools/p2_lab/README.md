# P2 · 里程计轨迹记录器（16 页）

读完 B11（STL 容器与算法 / 仿函数）之后的第二个项目：**把 600 行轮速积分成一条轨迹，再用两种滤波器压一遍，看闭合误差怎么变**。

| 文件 | 作用 |
|---|---|
| `gen_odom.py` | 生成 `data/wheel_speeds.csv`（600 采样 · 30 s，σ=0.015 噪声 + 20~21 s 右轮打滑 12%）与 `data/truth.csv`（真值轨迹） |
| `include/pose.hpp` `src/pose.cpp` | `Pose` 结构 + `operator+` / `operator*` / `operator<<`，`wrap_angle` |
| `include/filter.hpp` `src/filter.cpp` | `Filter` 抽象基类、`LowPass`、`MovingAverage`、`make_filter` 工厂（返回 `unique_ptr`） |
| `include/csv.hpp` `src/csv.cpp` | RAII 的 `CsvReader` / `CsvWriter`，拷贝被 delete，析构即落盘 |
| `include/odom.hpp` `src/odom.cpp` | 轮速积分（中值法）、打滑段屏蔽 |
| `src/main.cpp` | 多配置对比表 + 仿函数排序 + 写回轨迹 CSV |
| `CMakeLists.txt` | `odom_core` 库 + `odom_tool` 可执行文件 |

## 怎么跑

```bash
cd tools/p2_lab
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j4
./build/odom_tool --log data/wheel_speeds.csv --truth data/truth.csv --out out --mask 20 21
./build/odom_tool --out out --wheelbase 0.32      # 轮距装错 2 cm 会怎样
```

## 实测输出（本机 g++ 13.3 · -O2）

```
配置       RMS(m) 闭合(m)   终点x   终点y 航向误差 路程(m)
raw           0.187     0.401    -0.400    -0.031       -2.8°     9.56
ema:0.15      0.120     0.351    -0.351     0.008      -20.4°     9.61
ema:0.35      0.149     0.385    -0.384    -0.024       -8.6°     9.57
ma:5          0.149     0.384    -0.383    -0.026       -8.8°     9.58
ma:9          0.123     0.366    -0.365    -0.019      -14.8°     9.59

扣掉 [20.0, 21.0) s 后（raw）: 闭合 0.252 m   RMS 0.156 m
轮距 0.32（装错 2 cm）:       闭合 0.992 m   RMS 0.400 m
```

完整输出见 `out/OBSERVED.txt`，五条轨迹见 `out/traj_*.csv`。

## 三个结论（都有数字支撑）

1. **滤波降 RMS，不降闭合**：RMS 从 0.187 降到 0.120（-36%），闭合误差只从 0.401 到 0.351。
   闭合误差是随机游走的**和**，不是抖动。
2. **平滑越强，转弯越滞后**：`ema:0.15` 的 RMS 最低，但终点航向差 -20.4°（真值 357°）——
   转弯时轮速被拖住，航向少转了一截。
3. **标定比滤波重要**：轮距只差 2 cm（+6.7%），闭合误差 0.401 → 0.992 m，所有滤波器都救不回来。
