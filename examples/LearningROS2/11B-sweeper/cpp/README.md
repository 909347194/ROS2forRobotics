# sweeper_ws（C++ 对照）—— 同一套系统的 C++ 实现

这是 LearningROS2 第 11B 讲的 **C++ 对照工程**：与 `../python/` 一一对应的同一套
扫地机器人导航系统。环境、目录、参数、launch、话题接口完全相同，只有节点实现语言
从 Python 换成 C++，并补上 C++ 才做得到的部分（pluginlib 插件）。

## 与 Python 版的一一对应

| Python 版 | C++ 版 | 说明 |
|---|---|---|
| `sweeper_navigation/cleaning_controller.py` | `src/cleaning_controller.cpp` | 参数/定时器/异步服务调用/QoS 的 C++ 写法 |
| `sweeper_navigation/robot_status_node.py` | `src/robot_status_node.cpp` | 订阅聚合，tf2::getYaw 代替手写四元数 |
| `sweeper_navigation/dwa_monitor.py` | `src/dwa_monitor.cpp` | Twist 订阅与统计 |
| （Python 无法做 pluginlib 插件） | `plugins/wall_hug_critic.cpp` | 自定义 DWB critic，**C++ 独有** |

> 为什么要有 C++ 版：Nav2 的插件机制（costmap layer、DWB critic、planner、recovery）
> 只认 C++ + pluginlib。想改 DWA 的评价函数、加一个业务 critic，必须用 C++ 写并
> `PLUGINLIB_EXPORT_CLASS` 注册。Python 能把节点和参数跑通，但插件这一层必须 C++。

## 快速开始（与 Python 版命令完全一致）

```bash
source /opt/ros/jazzy/setup.bash
cd <本目录>
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
ros2 launch sweeper_bringup bringup.launch.py
```

## 目录差异

```
cpp/src/sweeper_navigation/
├── CMakeLists.txt              # ament_cmake：add_executable + ament_target_dependencies
├── package.xml                 # <buildtool_depend>ament_cmake
├── src/
│   ├── cleaning_controller.cpp
│   ├── robot_status_node.cpp
│   └── dwa_monitor.cpp
├── include/sweeper_navigation/
│   └── wall_hug_critic.hpp     # critic 头文件
├── plugins/
│   └── wall_hug_critic.cpp     # PLUGINLIB_EXPORT_CLASS 注册
├── wall_hug_critic.xml         # pluginlib 描述文件
├── params/nav2_params.yaml     # 与 Python 版完全相同
├── behavior_trees/nav_bt.xml   # 与 Python 版完全相同
└── launch/*.py                 # 与 Python 版完全相同（launch 本身就是 Python）
```

## 关键 C++ 语法点

- **节点类继承 `rclcpp::Node`**，构造函数里 `create_*` 建接口，存成成员 `SharedPtr`。
- **参数**：`declare_parameter<T>` + `get_parameter().as_double()/as_string_array()`。
- **异步服务**：`client->async_send_request(req, callback)`，回调签名收 `SharedFuture`。
- **QoS**：`rclcpp::QoS(10).reliability(...).durability(...)`。
- **插件**：继承 `dwb_core::TrajectoryCritic`，实现 `scoreTrajectory()`（cost 越小越好），
  `PLUGINLIB_EXPORT_CLASS` 导出，`pluginlib_export_plugin_description_file` 让 Nav2 找到它。

## 启用自定义 critic

在 `nav2_params.yaml` 的 `FollowPath.critics` 列表加 `WallHug`，并写权重：
```yaml
      critics: ["RotateToGoal", "Oscillation", "BaseObstacle", "WallHug",
                "PathAlign", "PathDist", "GoalDist"]
      WallHug.plugin: "sweeper_navigation::WallHugCritic"
      WallHug.desired_wall_dist: 0.3
      WallHug.weight: 1.0
```
