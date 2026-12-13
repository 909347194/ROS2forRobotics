# LearningROS2 — ROS2 概念主线（Python）

面向**零基础**起步的 ROS2 课程。主线是「先建直觉 → 再算关系 → 最后落到 ROS2 工程」，
用 **Python** 把概念跑通；同样的东西用 C++ 重写，见 [`../LearningCPP/`](../LearningCPP/)。

示例平台覆盖 **扫地机器人 / 地面差速小车 / 低空四旋翼** 三类。

**技术基线**：Ubuntu 24.04 LTS · ROS2 Jazzy · Python 3.12

---

## 课程大纲

11 讲 + 3 个实战分册，共 13 份课件、329 页。

| 讲次 | 主题 | 核心内容 | 页数 | 课件 |
|---|---|---|---|---|
| 01 | Linux / Ubuntu 入门 | 为什么先学 Linux、发行版、Ubuntu 与 ROS2 版本对应、终端与 Shell、文件系统树、路径与文件操作、用户与权限、apt 包管理、环境变量与 `.bashrc` | 18 | [PPT](01-Linux与Ubuntu入门.pptx) |
| 02 | ROS2 概览与环境搭建 | ROS/ROS2 是什么、为什么用 ROS2（对比 ROS1、DDS）、版本与安装、发行版选择、第一个示例 | 20 | [PPT](02-ROS2概览与环境搭建.pptx) |
| 03 | ROS2 核心概念 | 节点 Node、包 Package、工作空间 Workspace、colcon 构建、执行模型、通信方式总览 | 26 | [PPT](03-ROS2核心概念.pptx) |
| 04 | 话题通信 Topic | 发布/订阅模型、消息类型、命令行调试、Publisher/Subscriber 编程、多节点通信 | 26 | [PPT](04-话题通信Topic.pptx) |
| 05 | 服务 Service 与参数 Parameter | 请求/响应模型、Service 编程、参数读写、同步通信的适用场景 | 26 | [PPT](05-服务与参数.pptx) |
| 06 | 动作 Action 与 QoS | 长任务通信、反馈与取消、DDS 与 QoS 策略、三种通信对比 | 24 | [PPT](06-动作与QoS.pptx) |
| 07 | ROS2 开发工具链 | rviz2、rqt、TF2 坐标变换、ros2 bag 录制回放、launch 启动、日志调试 | 26 | [PPT](07-ROS2工具链.pptx) |
| **08** | **机器人学基础：运动学** | 位姿与坐标系、自由度、正解与逆解；差速底盘正逆解与 ICR；四旋翼姿态与推力；落回 URDF / tf2 / 控制器 | 23 | [PPT](08-机器人学基础-运动学.pptx) |
| 09 | 机器人建模与仿真 | URDF/Xacro 建模、Gazebo Harmonic 仿真（`ros_gz_sim` / `ros_gz_bridge`）、传感器仿真、模型与 ROS2 集成 | 28 | [PPT](09-机器人建模与仿真.pptx) |
| 10 | ROS2 编程进阶 | Python/C++ 客户端库差异、生命周期节点、组件 Component、多线程执行器、最佳实践 | 28 | [PPT](10-ROS2编程进阶.pptx) |
| **11A** | 实战：系统集成全景 | 从零搭一个多节点系统、launch 组织、参数与配置分层、调试与部署 | 22 | [PPT](11A-系统集成全景.pptx) |
| **11B** | 实战：扫地机器人 DWA | 差速底盘上的 DWA 局部规划；**Python 主线 + C++ 对照两套可运行工程**，从环境/目录/节点/launch 到编译运行；新增**概念呼应**专题回扣第 03–10 讲、**参考资料分析**（6 个真实开源项目 + 全覆盖路径规划横评）、**真机实测配图**（Gazebo 实景截图 + /scan 激光数据 + 真实运动轨迹），已在真实 Jazzy 上验证 | 59 | [PPT](11B-扫地机器人DWA.pptx) · [工程](../examples/LearningROS2/11B-sweeper/) |
| **11C** | 实战：低空无人机 RRT | 四旋翼上的 RRT 全局规划，构型空间、采样与碰撞检测 | 26 | [PPT](11C-低空无人机RRT.pptx) |

> **扫地机器人重构工程** [`../examples/LearningROS2/sweeper_ros2/`](../examples/LearningROS2/sweeper_ros2/)：
> 对标 [PythonRobotics/PathPlanning](https://github.com/AtsushiSakai/PythonRobotics/tree/master/PathPlanning)，
> 把 **A\* / Bug 族 / DWA / 覆盖 CPP** 四算法拆成**纯算法层**，装入两个独立 colcon 工作空间
> （`sweeper_py_ws` Python 主线 + `sweeper_cpp_ws` C++ 对照），接口完全一致、真机 Jazzy 双编译双验证通过。
> 详见工程内 `README.md`（含设计总纲、算法对照表、学习路线、一键验证脚本）。

> 第 08 讲插在「开发工具链」与「建模与仿真」之间：先讲清机器人自身的位姿关系，
> 再用 URDF 把它描述出来，顺序上更顺。
>
> 第 11 讲拆成 A/B/C 三册，对应「系统怎么搭起来 / 地面怎么走 / 空中怎么飞」三条线。

---

## 第 08 讲课件说明

- **23 页**，学术蓝单板，全篇矢量图形与排版公式，不含习题。
- 结构：`封面 / 目录 → PART 01 先建立直觉（零公式）→ PART 02 位姿怎么算 → PART 03 差速底盘 → PART 04 四旋翼 → PART 05 落到 ROS2`。
- 前六页不出现任何公式，先把**位姿、坐标系、自由度、正解与逆解**四个词讲明白。
- 每个公式都配对应图形，符号（L 轮距、r 轮半径、f 旋翼推力、l 臂长）在图上都有标注。
- 全部图形与公式均为 **PowerPoint 原生形状**，可直接选中修改，换机器打开不会掉图。

---

## 第 11B 讲课件说明（详细版）

- **59 页**，同一册内 **Python 主线在前、C++ 对照在后**；页数不限，按「详细到能照着做」展开。
- 前半 Python：环境安装（apt / rosdep / source）→ 五个功能包目录 → 每个节点逐行代码 →
  三个 launch → colcon 编译 → 一键启动 → 实测数据流 → 调试与调参。
- 后半 C++：为什么必须有 C++（pluginlib 插件只认 C++）→ 一一对应的三个节点 →
  自定义 DWB critic → pluginlib 注册 → C++ 编译运行。
- **概念呼应专题（5 页，C++ 之后、DWA 原理之前）**：把实战落地映射回前面各讲，加深印象——
  概念地图（03–10 讲）、通信方式呼应（话题/服务/参数/动作/QoS ↔ 04/05/06 讲）、
  工具链呼应（CLI/rqt/rviz/bag/TF/launch ↔ 07 讲）、运动学与建模呼应（08/09 讲）、
  编程进阶呼应（10 讲 + LearningCPP 18/19/20）。每页配讲者备注，逐条提示「回扣第 X 讲」。
- **参考资料分析（2 页，收尾最后）**：检索并分析 6 个真实开源项目——fishros/ros2bookcode（与本讲同构的 ROS2 巡检）、
  li-haojia/Clean-robot-turtlebot3、OOMWOO、bluuueheart/SweepRobot、nobleo/full_coverage_path_planner、
  ethz-asl/polygon_coverage_planning；一页项目一览、一页全覆盖路径规划四路线横评（栅格 S 型 / Boustrophedon /
  回溯螺旋 BSA / GTSP），补上本讲未展开的「全覆盖清扫」层。GitHub 链接写在讲者备注里。
- **真机实测配图（3 页，参考资料之后）**：全部来自真实 Gazebo Harmonic 8.15 仿真，不是示意图——
  ① 房间场景与差速机器人特写实景截图；② `/scan` 话题真实一帧（360 测距点）的极坐标图与笛卡尔点云图；
  ③ 从 Gazebo 位姿话题采集 600 帧的真实运动轨迹。每页底部说明都回扣前讲（04 通信 / 07 工具链 / 09 建模），
  呼应「先看图、再看数、最后读代码」的调试口诀。原始图片与数据见工程 `verify/media/`。
- DWA 原理与收尾最后。
- **两套可运行工程**：[`../examples/LearningROS2/11B-sweeper/`](../examples/LearningROS2/11B-sweeper/)，
  `python/` 与 `cpp/` 各是一个 colcon 工作区，环境/目录/参数/launch 完全相同，只有节点实现语言不同。
- **真机验证**：两套工程均在 Ubuntu 24.04 + ROS2 Jazzy 上 `colcon build` 通过；自定义 msg/srv
  生成、三个节点启动、异步服务链路、Gazebo 8.15.0 headless 加载世界均实测通过。
  验证记录见工程内 `verify/`。
- 实测发现并已回写课件/代码的三个坑：ament_python 缺 `setup.cfg` 导致 `ros2 run`
  找不到节点；Jazzy 的 `TrajectoryCritic` 需覆盖 `onInit()`（`node_` 是 WeakPtr、
  `Trajectory2D.poses` 直接 `.x/.y`）；SIGTERM 后不能重复 `rclpy.shutdown()`。

## 与 C++ 主线的衔接

本课是**概念课**（不出题），目标是把 ROS2 的名词和机制跑通；
[`LearningCPP`](../LearningCPP/) 是**技能课**（每讲带动手任务），目标是把同样的东西用 C++ 写出来。

两套课的学习顺序与知识点对应关系，见 [`../LearningCPP/README.md`](../LearningCPP/README.md) 第五节。
