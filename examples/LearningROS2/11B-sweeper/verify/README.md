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
