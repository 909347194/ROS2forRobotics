# P4 · 可复用激光库 + ROS2 包（14 页）

读完 D17（CMake 依赖导出与 ament）之后的第四个项目：**把 P1 的统计逻辑做成库，先给普通 CMake 工程用，再包成 ROS2 功能包跑起来**。

| 目录 | 作用 |
|---|---|
| `laserlib/` | 库工程：`include/laserlib/stats.hpp` + `src/stats.cpp`，`install(EXPORT)` 导出 `laserlib::laserlib` |
| `consumer/` | 另一个 CMake 工程：`find_package(laserlib 1.0 REQUIRED)` 就能用，不碰 P1 源码 |
| `ws/src/laser_stats_ros/` | `ament_cmake` 功能包：`msg/LaserStats.msg` + 节点（订阅 `scan`、发布 `scan_stats`）+ gtest |
| `fake_scan_pub.py` | 假雷达：把 P1 的 CSV 按 10 Hz 发成 `sensor_msgs/LaserScan` |
| `prefix/` | `cmake --install` 的安装前缀（库、头文件、`laserlibConfig.cmake` 都在这） |

## 怎么跑

```bash
cd tools/p4_lab

# 1) 库：构建 + 安装到 prefix
cmake -S laserlib -B laserlib/build -DCMAKE_INSTALL_PREFIX=$PWD/prefix
cmake --build laserlib/build -j4 && cmake --install laserlib/build

# 2) 消费者工程：只靠 find_package
cmake -S consumer -B consumer/build -DCMAKE_PREFIX_PATH=$PWD/prefix
cmake --build consumer/build -j4
./consumer/build/scan_report ../p1_lab/data/scan_room.csv 3

# 3) ROS2 功能包：colcon 构建（要 source ROS2）
source /opt/ros/jazzy/setup.bash
export CMAKE_PREFIX_PATH=$PWD/prefix:$CMAKE_PREFIX_PATH
cd ws && colcon build --packages-select laser_stats_ros
colcon test --packages-select laser_stats_ros && colcon test-result --verbose

# 4) 跑起来：节点 + 假雷达 + 看消息
source install/setup.bash
ros2 run laser_stats_ros laser_stats_node &
python3 ../fake_scan_pub.py ../p1_lab/data/scan_room.csv --rate 10 --seconds 6 &
ros2 topic echo /scan_stats --once
```

> 本机 `python3` 被 pyenv 的 3.11 抢在前面，而 ROS2 Jazzy 的 `rosidl_adapter` 要 3.12 的 `empy`，
> 所以 colcon 要加 `--cmake-args -DPython3_EXECUTABLE=/usr/bin/python3`。

## 实测输出

```
### 安装树
lib/liblaserlib.a
lib/cmake/laserlib/laserlibConfig.cmake / laserlibTargets.cmake
include/laserlib/stats.hpp

### consumer（find_package 到的是装好的库）
帧 3: 束数 360  有效 345  掉线 4  超量程 11
  最近障碍 0.984 m @ -63°   平均 3.225 m
  直方图(8 格, 1 m/格): 4 37 150 76 32 29 17 0

### colcon build / test
Summary: 1 package finished [10.0s]
Summary: 4 tests, 0 errors, 0 failures, 0 skipped

### 节点日志
[INFO] [laser_stats]: 第 1 帧: 有效 344/360  最近 1.134 m @ -52°  平均 3.174 m
[INFO] [laser_stats]: 第 11 帧: 有效 345/360  最近 0.809 m @ -91°  平均 3.283 m

### ros2 topic echo /scan_stats --once
header: {stamp: {sec: 1797259423, nanosec: 781467802}, frame_id: laser}
total: 360
valid: 345
dropped_zero: 1
dropped_far: 14
min_range: 0.809
min_angle_deg: -93.0
mean_range: 3.293
```

完整输出见 `out/OBSERVED.txt`。节点算出的数（有效 344/360、最近 1.134 m @ -52°、平均 3.174 m）
与 P1 命令行工具对同一帧的输出**完全一致** —— 库只写了一遍，两个壳子共用。

## 三个真会踩的点

1. **导出要三件套**：`install(TARGETS ... EXPORT)` + `install(EXPORT ... NAMESPACE)` + `Config.cmake`，
   少一样 `find_package` 就只找到变量、找不到 target。
2. **消息类型只在同一个包内生成**：`rosidl_generate_interfaces` 之后要 `rosidl_get_typesupport_target`
   再把 target 链接进来，否则节点里 `#include "laser_stats_ros/msg/laser_stats.hpp"` 编不过。
3. **`project()` 必须同时开 C 和 CXX**：只写 `LANGUAGES CXX` 时，rosidl 生成 IDL 的 C 代码会因为
   `CMAKE_C_COMPILE_OBJECT` 缺失而在 generate 阶段失败（本机实测）。
