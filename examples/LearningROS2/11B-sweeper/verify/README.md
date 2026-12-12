# 11B 真机实测记录（ROS2 Jazzy / Ubuntu 24.04）

两套工程（python/ 与 cpp/）均已在真实 ROS2 Jazzy 上 `colcon build --symlink-install` 通过：
5 个包全部 Finished。

## 实测结果

| 验证项 | 结果 |
|---|---|
| Python 版 5 包编译 | ✅ 全部通过 |
| C++ 版 5 包编译 | ✅ 全部通过 |
| 自定义 msg/srv 生成 | ✅ `ros2 interface show` 正常显示字段 |
| 三个 Python 节点启动 | ✅ 干净启动（cleaning_controller 打出 zones/low battery） |
| 服务异步调用链路 | ✅ 调度器 call_async → 服务端收到 zone → 回 accepted → 调度器拿到结果 |
| 数据流话题 | ✅ /battery /clean_zone /odom /robot_status 全部建立 |
| Gazebo 世界加载 | ✅ gz sim 8.15.0 headless 加载 room.sdf，所有 entity/create/physics 服务就绪 |

## 实测发现的三个真实坑（已回写课件与代码）

1. **setup.cfg 不能少**：ament_python 包若缺 setup.cfg，console_scripts 装到 `bin/`，
   `ros2 run` 只找 `lib/<包名>/`，报 "No executable found"。补：
   ```
   [develop] script_dir=$base/lib/<包名>
   [install] install_scripts=$base/lib/<包名>
   ```
2. **TrajectoryCritic 的 Jazzy API**：`initialize()` 非虚，派生类应覆盖 `onInit()`；
   基类成员 `node_` 是 `LifecycleNode::WeakPtr`（要 `.lock()`）；参数前缀是
   `dwb_plugin_name_ + '.' + name_`；`Trajectory2D.poses` 是 `Pose2D` 数组，直接 `.x/.y`。
3. **SIGTERM 退出**：timeout/Ctrl-C 触发 ExternalShutdownException，捕获后直接 return，
   不能再调 `rclpy.shutdown()`，否则 "rcl_shutdown already called"。

## Gazebo 实测说明

gz sim 以 `-s`（headless server）模式运行，无图形界面也能加载世界并启动物理引擎。
完整导航（Nav2 + AMCL + DWB）需 spawn 机器人并注入 /scan /odom，日志较长，
本目录保存世界加载与服务就绪的关键输出。

## 图形界面实测与课件配图（media/）

在 Xvfb 虚拟显示（:99，1600x1000）下以 ogre2 软件渲染启动 `gz sim` 图形界面，
加载 `media/sweeper_demo.sdf`（含房间、三只障碍箱、弓字形清扫轨迹、带 gpu_lidar 的差速机器人），
并用 `WorldControl(pause:false)` 服务启动仿真、`cmd_vel` 驱动机器人运动。本目录 `media/` 内：

| 文件 | 内容 | 来源 |
|---|---|---|
| `sweeper_demo.sdf` | 演示世界（房间+障碍+清扫轨迹+差速机器人） | 本讲 sweeper.xacro / room.sdf 扩写 |
| `sim_overview.png` | 房间全景实景截图 | Gazebo GUI 截图（裁剪纯 3D 视口） |
| `sim_robot_zoom.png` | 机器人特写截图 | 同上，滚轮放大 |
| `scan_sample.txt` | `/scan` 真实一帧（360 测距点） | `gz topic -t /scan -e -n 1` |
| `scan_polar.png` | 激光极坐标可视化 | 由 scan_sample.txt 绘制 |
| `scan_cartesian.png` | 激光笛卡尔点云 + 房间障碍 | 由 scan_sample.txt 绘制 |
| `pose_samples.txt` | 600 帧真实位姿 | `gz topic -t /world/sweeper_demo/pose/info` |
| `odom_trajectory.png` | 真实运动轨迹（含一次转向） | 由 pose_samples.txt 绘制 |

这些图已作为「真机实测」3 页插入 11B 课件（P56–P58）。
注：`gpu_lidar`（而非普通 `lidar`）才能在 Gazebo Harmonic 8.15 中产生 /scan；
软件渲染下仿真实时性较低，机器人位移较短，但数据均为真实仿真产出。
