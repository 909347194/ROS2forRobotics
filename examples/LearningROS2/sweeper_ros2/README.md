# sweeper_ros2 — 扫地机器人路径规划双工作空间

> 一个学习目标：把 **PythonRobotics 的 PathPlanning 算法** 装进 **ROS2 真实系统**，
> 用 **Python 主线 + C++ 对照** 两套独立工作空间，从"看懂算法"走到"跑通机器人"。

---

## 1. 设计总纲

### 1.1 为什么要重构成两个独立工作空间

原来 11B 的 `python/` 与 `cpp/` 是两个 colcon 工作空间，但混在一个工程里，算法与
ROS 节点耦合、难以单独学习算法本身。本次重新设计的核心原则：

| 原则 | 说明 |
|---|---|
| **算法与 ROS 解耦** | 四个算法都是**纯算法模块**（无 ROS 依赖），可单独用 Python/C++ 直接跑、独立测试 |
| **双空间完全独立** | `sweeper_py_ws` 与 `sweeper_cpp_ws` 各自是一个完整 colcon 工作空间，可分别编译、分别启动 |
| **接口完全一致** | 两套空间的话题名、服务名、参数名完全相同，Python 跑通的逻辑可无缝迁移到 C++ |
| **对标 PythonRobotics** | 算法实现保留 PythonRobotics 的思想与结构，标注出处，学习时可逐行对照 |

### 1.2 目录结构

```
sweeper_ros2/
├── README.md                    ← 本设计文档
├── verify_all.sh                ← 一键验证（编译+自测+节点+服务）
├── sweeper_py_ws/               ← 【Python 主线工作空间】
│   └── src/
│       ├── sweeper_interfaces/  ← 自定义 msg/srv（Waypoint/Path2D/PlanPath/CleanZone）
│       ├── sweeper_planner/     ← 四算法 + ROS2 节点 + 独立自测 demo
│       │   └── sweeper_planner/
│       │       ├── algorithm/   ← astar.py / bug.py / dwa.py / coverage.py
│       │       ├── planner_node.py
│       │       └── algorithm_demo.py
│       ├── sweeper_description/ ← URDF 机器人模型
│       ├── sweeper_sim/         ← Gazebo 世界
│       └── sweeper_bringup/     ← 一键启动 launch
└── sweeper_cpp_ws/              ← 【C++ 对照工作空间】
    └── src/
        ├── sweeper_interfaces/  ← 与 Python 版相同的接口定义
        ├── sweeper_planner_cpp/ ← 四算法 C++ 实现 + ROS2 节点
        │   ├── algorithm/       ← astar.hpp / bug.hpp / dwa.hpp / coverage.hpp
        │   └── src/planner_node.cpp
        ├── sweeper_description/
        ├── sweeper_sim/
        └── sweeper_bringup/
```

---

## 2. 四算法与 PythonRobotics 的对应

参考仓库：[AtsushiSakai/PythonRobotics — PathPlanning](https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning)

| 算法族 | PythonRobotics 原文件 | 本工程 Python | 本工程 C++ | 类型 | 在扫地机中的角色 |
|---|---|---|---|---|---|
| **A\*** | `AStar/a_star.py` | `algorithm/astar.py` | `algorithm/astar.hpp` | 全局规划 | 已知地图上，从当前点到目标点的最短栅格路径 |
| **Bug 族** | `BugPlanning/bug.py` | `algorithm/bug.py` | `algorithm/bug.hpp` | 局部/无地图 | 未知或简单环境下，沿 M 线走 + 绕障（Bug2 策略） |
| **DWA** | `DynamicWindowApproach/dynamic_window_approach.py` | `algorithm/dwa.py` | `algorithm/dwa.hpp` | 局部避障 | 速度空间采样 + 轨迹预测 + 代价评价，实时避障 |
| **覆盖 CPP** | `GridBasedSweepCPP/grid_based_sweep_coverage_path_planner.py` | `algorithm/coverage.py` | `algorithm/coverage.hpp` | 全覆盖规划 | 栅格 Boustrophedon 弓字形往返，扫遍整个区域 |

### 算法职责分层

```
              ┌─────────────────────────────────────┐
   全局层      │ Coverage（全覆盖）   A*（点到点最短路）│   ← 需要先有地图
              └──────────────┬──────────────────────┘
                             │ 产出 waypoint 序列
                             ▼
              ┌─────────────────────────────────────┐
   局部层      │ DWA（动态窗口避障）  Bug（无地图绕障）  │   ← 实时 /cmd_vel
              └─────────────────────────────────────┘
```

- **Coverage / A\*** 回答"去哪扫、怎么走最省"，输出 `Path2D` 路径；
- **DWA / Bug** 回答"眼前有障碍怎么绕"，输出 `cmd_vel` 或直接轨迹；
- 二者是上下游关系：覆盖算法产生的 waypoint 逐个作为导航目标，局部算法负责途中避障。

---

## 3. ROS2 接口设计（两空间一致）

| 接口 | 类型 | 方向 | 说明 |
|---|---|---|---|
| `plan_path` | Service `PlanPath` | 客户端 → 节点 | 请求规划：指定 planner / 起点 / 终点 |
| `plan` | Topic `Path2D` | 节点 → 外部 | 规划结果路径（含算法名、长度、waypoint 列表） |
| `cmd_vel` | Topic `Twist` | 节点 → 底盘 | DWA 模式下的速度指令 |
| `map` | Topic `OccupancyGrid` | 外部 → 节点 | 栅格地图（提取障碍） |
| `odom` | Topic `Odometry` | 外部 → 节点 | 里程计（DWA 当前状态） |
| `goal_pose` | Topic `PoseStamped` | 外部 → 节点 | DWA 目标点 |

自定义消息：

```
Waypoint.msg   : x, y, yaw
Path2D.msg     : planner, Waypoint[] waypoints, length
CleanZone.msg  : zone_id, x, y, width, height, priority
PlanPath.srv   : [planner, sx, sy, gx, gy] -> [success, message, Path2D path]
```

**关键设计**：`PlanPath.srv` 的 `planner` 字段是字符串，同一个服务即可切换四种算法，
Python 与 C++ 节点行为一致——这是"接口完全一致"原则的体现。

---

## 4. 学习路线（建议顺序）

1. **纯算法阶段**：先在 `sweeper_py_ws` 跑 `algorithm_demo`，不看 ROS，理解四算法在固定场景的输出。
   对照 PythonRobotics 原文件逐行阅读 `algorithm/*.py`。
2. **ROS 包装阶段**：读 `planner_node.py`，看纯算法如何变成服务 + 话题节点。
3. **C++ 对照阶段**：读 `sweeper_cpp_ws/.../algorithm/*.hpp`，对比同一算法的 Python/C++ 写法差异。
4. **系统集成阶段**：用 launch 一键启动 Gazebo + 规划节点，调用服务规划，观察 `/plan` 与 `rviz`。
5. **扩展阶段**：接入 Nav2 / slam_toolbox，把覆盖算法产出的 waypoint 喂给导航栈，DWA 作为局部控制器。

---

## 5. 使用说明

### 5.1 环境要求

- Ubuntu 24.04 + ROS2 Jazzy + Gazebo Harmonic
- Python 算法需要 `numpy`

> **重要**：沙箱默认 python 是 pyenv 的 3.11，会污染 ROS 的消息生成。
> 编译时必须用系统 python3.12 并清空 `PYTHONPATH`（`verify_all.sh` 已处理）：
> ```bash
> export PATH=/usr/bin:/bin:$PATH
> unset PYTHONPATH
> source /opt/ros/jazzy/setup.bash
> ```

### 5.2 编译

```bash
cd sweeper_py_ws && colcon build --symlink-install
cd ../sweeper_cpp_ws && colcon build --symlink-install
```

### 5.3 纯算法自测（无需 ROS）

```bash
source install/setup.bash
ros2 run sweeper_planner algorithm_demo
```

### 5.4 启动节点并调用服务

```bash
# Python 版
ros2 run sweeper_planner planner_node --ros-args -p planner:=astar
# 或 C++ 版
ros2 run sweeper_planner_cpp planner_node --ros-args -p planner:=astar

# 另一个终端调用规划服务
ros2 service call /plan_path sweeper_interfaces/srv/PlanPath \
  "{planner: bug, sx: -3.0, sy: -3.0, gx: 3.0, gy: 3.0}"
```

### 5.5 一键仿真

```bash
ros2 launch sweeper_bringup sweeper.launch.py planner:=astar   # Python 空间
ros2 launch sweeper_bringup sweeper.launch.py planner:=astar   # C++ 空间
```

### 5.6 Nav2 集成：把覆盖路径喂进导航栈

```bash
# 完整链路：Gazebo 仿真 + Nav2 全栈 + 覆盖规划桥接 + rviz
ros2 launch sweeper_bringup sweeper_nav.launch.py use_rviz:=true
```

链路与三种喂法（`nav2_params.yaml` 里 `sweeper_coverage_bridge.mode` 切换）：

```
coverage_grid.planning()  →  nav_msgs/Path（1617 点）
        │
        ├─ mode=follow_path            → /follow_path action            → controller_server (DWB)
        ├─ mode=navigate_through_poses → /navigate_through_poses action → bt_navigator + planner
        └─ mode=direct                 → 本节点自带 DWA 直接发 /cmd_vel

controller_server → /cmd_vel_nav → velocity_smoother → /cmd_vel → Gazebo DiffDrive
```

| mode | 特点 | 适用 |
|---|---|---|
| `follow_path` | 整条路径一次交给 DWA | 演示「算法输出 → 局部控制器」 |
| `navigate_through_poses` | 只给关键 waypoint，逐段全局规划 | 最贴近真实导航 |
| `direct` | 不经过 Nav2，自带 DWA 发速度 | 单独验证算法本身 |

配套文件：

| 文件 | 作用 |
|---|---|
| `sweeper_bringup/launch/sweeper_nav.launch.py` | 仿真 + Nav2 + 覆盖桥接 + rviz 总启动 |
| `sweeper_bringup/launch/nav2_sweeper.launch.py` | 精简版 Nav2（只起必需的 7 个节点，绕开软件渲染下的 configure 超时） |
| `sweeper_bringup/config/gz_bridge.yaml` | gz ↔ ROS 话题桥接（`/scan` `/odom` `/tf` `/cmd_vel` `/clock`） |
| `sweeper_bringup/rviz/sweeper.rviz` | 地图 / 激光 / 覆盖路径 / 机器人四层同屏 |
| `sweeper_description/config/nav2_params.yaml` | Nav2 参数 + `sweeper_coverage_bridge` 参数块 |
| `sweeper_planner/sweeper_planner/coverage_bridge.py` | 算法层与 Nav2 之间的接缝节点 |
| `sweeper_planner/sweeper_planner/algorithm/coverage_grid.py` | 基于真实 `OccupancyGrid` 的弓字形覆盖 |

---

## 6. 验证结果（真实 Jazzy 实测）

| 验证项 | Python 空间 | C++ 空间 |
|---|---|---|
| 5 包 colcon build | ✅ 全部通过 | ✅ 全部通过 |
| 四算法独立自测 | ✅ 4/4（A\* 17点 / Bug 到达 / DWA 0.42m·s⁻¹ / 覆盖 81点） | —（header-only，随节点验证） |
| 节点启动 | ✅ `/sweeper_planner` | ✅ `/sweeper_planner_cpp` |
| `plan_path` 服务 | ✅ bug 返回 18 waypoint，长度 8.49m | ✅ bug 返回 16 waypoint，长度 7.07m |
| 接口一致性 | ✅ msg/srv 两空间完全相同 | ✅ |
| Nav2 全栈激活 | ✅ `Managed nodes are active` | —（共用同一套 Nav2） |
| 覆盖规划（8.4×8.4 m 房间） | ✅ 1617 点 / 159.02 m / 覆盖率 100%（可服务区口径） | ✅ 同参数同结果 |
| waypoint 喂入 Nav2 | ✅ FollowPath action 被接受，DWB 持续跟踪 | — |
| 机器人实跑 | ✅ 沿覆盖路径移动，巡航 0.30 m·s⁻¹ | — |
| rviz 可视化 | ✅ 地图 / 激光 / 路径 / 机器人四层同屏 | — |

一键复现：`bash verify_all.sh`。

### 6.1 覆盖率怎么算（口径很重要）

早期版本直接拿「规划器膨胀半径内的可达格」当分母，有两个隐患：规划器越保守、分母越小，覆盖率反而越好看；
贴墙那一圈也算进分母，等于逼覆盖算法去干沿墙这件事。

现在 `service_metrics()` 换成三件事：

1. **可达判定用机身真实半径** `BODY_R = 0.1745 m`，与规划器自己的 `robot_radius` 参数脱钩；
2. **分母扣掉沿墙带**（宽 `BODY_R + SWEEP_W/2 ≈ 0.3245 m`），沿墙覆盖率单独作为 `edge_coverage` 输出；
3. **效率 = 可服务面积 ÷ 扫宽 ÷ 实际路程**，是理想无缝下界的比值，到不了 1.0，只作横向比较。

节点启动后日志会直接打印：覆盖率、可服务面积、沿墙带覆盖、效率、转弯次数。旧的 `coverage_ratio()` 保留但已弃用，
仅用于和早期结果对照。

### 6.2 仿真联调踩过的坑（已修，留档）

| 现象 | 根因 | 修法 |
|---|---|---|
| 所有定时器不触发，日志只停在「收到地图」 | `gz_bridge.yaml` 漏桥 `/clock`，`use_sim_time` 下 ROS 时间冻结 | 显式桥 `/clock`（`gz.msgs.Clock`），且全系统只保留一个 `parameter_bridge` 实例 |
| 机器人前倾 19.5°，激光扫到地面，rviz 出现穿墙红线 | 轮心高度写成 `-base_hgt/2`，与轮半径 0.05 不自洽；轮子陷地 3 cm、万向球悬空 2 cm | 轮心 = `wheel_radius - (base_hgt/2 + 0.02)`，万向球中心 = 球半径，三者底面共面 |
| `odom` 漂移 0.8 m，激光点云整体错位 | DiffDrive 靠轮速积分，小轮子打滑即漂 | 改用 `gz-sim-odometry-publisher-system` 读模型真值位姿；轮式里程计改名 `/odom_wheel` 留作教学对比 |
| rviz 只看到 Nav2 的全局路径，覆盖路径不显示 | `planner_server` 也在发 `/plan`，与覆盖桥接的 latched QoS 冲突 | 覆盖路径改用独立话题 `/coverage_path` |
| rviz 后启动就看不到路径 | 路径只发一次且为 `Volatile` | 改为 `TRANSIENT_LOCAL`（latched），后连上的订阅者也能拿到 |
| DWB 速度恒为 0、只转不走 | 路径首点落在机器人脚下 + 轮式里程计漂移导致位姿错乱 | `direct` 模式用真值位姿 + 前视点（lookahead 0.6 m）驱动；Nav2 模式保留作链路演示 |

---

## 7. 设计取舍与已知边界

- **DWA 从静止起步**：受 `max_accel × dt` 限制，动态窗口速度范围窄，这是 PythonRobotics 原始物理约束，非 bug；demo 用初速 0.4 m/s 演示。
- **Bug2 实现为圆形障碍 + 连续坐标**，比原版栅格 8 邻域更简洁，便于理解 M-line 与绕障切换；复杂凹形障碍下可能绕远。
- **Coverage 为单连通区域弓字形 + BFS 段间连接**：能绕开障碍箱、可服务区覆盖率 100%，但未做完整的 Boustrophedon 区域分解（凹形房间会绕远，属进阶课题）。
- **`direct` 模式的 DWA 跟踪 159m 覆盖路径偏慢**：弓字形每 0.4m 就要掉头一次，DWA 每次转向都要重新采样，
  实测推进速度约 0.02 m/s，遇到贴墙拐角会触发倒车恢复（代码里已做位移检测 + 强制倒车）。
  这是「局部规划器跟全局覆盖路径」的固有矛盾——真实扫地机会用专门的 coverage planner
  或沿边控制器，而不是让 DWA 逐点跟。本工程保留这条链路是为了教学演示算法闭环，
  不追求清扫效率。
- **C++ 与 Python 输出点数略有差异**：源于两版 A\* 的 open-set 实现细节不同（C++ 用线性扫描最小 f，Python 用堆），路径等价但 waypoint 数可能不同——这正好是学习"同一算法不同实现"的素材。
