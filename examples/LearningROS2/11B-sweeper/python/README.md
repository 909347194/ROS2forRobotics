# sweeper_ws（Python 主线）—— 扫地机器人 DWA 全栈工程

这是 LearningROS2 第 11B 讲的 **Python 主线工程**：同一套扫地机器人导航系统，
先用 Python 完整实现一遍；C++ 对照版见同目录 `../cpp/`。

## 环境基线

- Ubuntu 24.04 LTS · ROS2 Jazzy · Python 3.12
- Gazebo Harmonic（gz sim）· Nav2 · slam_toolbox · ros2_control

## 快速开始

```bash
# 1) 环境
source /opt/ros/jazzy/setup.bash
sudo rosdep init && rosdep update          # 首次
cd <本目录>
rosdep install --from-paths src --ignore-src -r -y

# 2) 编译（symlink：改 launch/yaml/xacro 免重新编译）
colcon build --symlink-install
source install/setup.bash

# 3) 一键启动全套（Gazebo + 机器人 + Nav2 + 自定义节点）
ros2 launch sweeper_bringup bringup.launch.py
```

新开终端都要 `source /opt/ros/jazzy/setup.bash` 和 `source install/setup.bash`。

## 项目目录

```
sweeper_ws/                      # colcon 工作空间
├── src/
│   ├── sweeper_msgs/            # 自定义消息与服务（ament_cmake + rosidl）
│   │   ├── msg/CleanZone.msg    #   清扫区域
│   │   ├── msg/RobotStatus.msg  #   机器人状态
│   │   └── srv/StartClean.srv   #   启动清扫服务
│   ├── sweeper_description/     # URDF / xacro / ros2_control 配置
│   │   ├── urdf/sweeper.xacro   #   差速底盘 + 激光雷达 + ros2_control
│   │   ├── config/ros2_control.yaml
│   │   └── launch/description.launch.py
│   ├── sweeper_sim/             # Gazebo 世界 + ROS↔Gazebo 桥
│   │   ├── worlds/room.sdf      #   8x8 房间 + 障碍箱
│   │   └── launch/sim.launch.py #   gz sim + spawn + bridge
│   ├── sweeper_navigation/      # Nav2 参数 + BT + Python 节点
│   │   ├── params/nav2_params.yaml   # AMCL/SLAM/DWB/costmap/BT 全参数
│   │   ├── behavior_trees/nav_bt.xml # 导航行为树
│   │   ├── sweeper_navigation/
│   │   │   ├── cleaning_controller.py # 调度器：服务+参数+QoS
│   │   │   ├── robot_status_node.py   # 状态聚合：odom→RobotStatus
│   │   │   └── dwa_monitor.py          # DWA 速度监视
│   │   └── launch/navigation.launch.py
│   └── sweeper_bringup/         # 总入口 launch
│       └── launch/bringup.launch.py
├── build/ install/ log/         # colcon 生成（不进 git）
```

## 分包原则

模型、仿真、导航、启动、消息各自独立，改一个包不影响其他包：
- **依赖方向**：bringup → navigation → description / msgs；sim 独立，只提供传感器数据。
- **消息包用 ament_cmake**：rosidl 生成 C++/Python 接口必须走 CMake。
- **节点包用 ament_python**：纯 Python 节点，setup.py 里用 entry_points 注册可执行文件。

## 三个 Python 节点

| 节点 | 作用 | 用到的 ROS2 知识点 |
|---|---|---|
| `cleaning_controller` | 周期派发清扫区域，调 StartClean 服务 | 参数、定时器、客户端异步调用、QoS |
| `robot_status_node` | 聚合 /odom 与电量成 RobotStatus | 订阅、自定义消息、四元数转 yaw、QoS |
| `dwa_monitor` | 统计 DWA 输出的 /cmd_vel | 订阅、速度抖动的量化判断 |

## DWA 在哪

DWA 本体是 Nav2 的 `dwb_core::DWBLocalPlanner`，由 `nav2_params.yaml` 的 `FollowPath`
段配置：速度采样（vx/vy/vtheta samples）、仿真时间、以及一组 critic（PathAlign/GoalDist/
BaseObstacle 等）对每条候选轨迹打分，cost 最小者胜出。参数详解见课件。

## 常用调试命令

```bash
ros2 node list                    # 节点是否都起来
ros2 topic list                   # /scan /odom /cmd_vel /robot_status 等
ros2 topic hz /cmd_vel            # DWA 是否在出速度
ros2 lifecycle nodes              # 生命周期节点状态
rqt_graph                         # 节点连线图
ros2 bag record -a                # 录制回放，对比调参前后
```
