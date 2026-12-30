# LearningModernControlEngineering

面向**路径规划 / 运动控制岗位**、**0 基础**学习者的控制理论课件（v2 重设计版）：8 讲，共 88 页。

**教学设计**：每讲不设封面/目录，一页只讲一件事；每个新概念按“生活例子 → 直觉 → 公式 → 工程/面试”的顺序展开，先回答“是什么、为什么”，再给公式；每页底部有“一句话记住”，每讲最后一页为 6 题面试速答，页面备注含 2–4 句讲解提示。

**视觉风格**：白底工程笔记（深蓝 `#14213D`、蓝 `#1D4ED8`、青 `#0F766E`、珊瑚 `#D9482B`、琥珀 `#B45309`），标题 29pt、正文 19–22pt，所有示意图由 `tools/mce_lab/figs_v2.py` 重新绘制。

## 课程结构（共 88 页）

| 讲 | 文件 | 页数 | 从哪讲起（0 基础入口） | 核心内容 |
|---|---|---|---|---|
| 01 | `01-控制基础与建模.pptx` | 10 | 调水温 / 骑车的“测—比—改” | 闭环五件套、建模、一阶、二阶 ζ、稳定性与极点、离散 dt、延迟、稳态误差 |
| 02 | `02-PID工程与调参.pptx` | 12 | 调水温引出 P / I / D | PID 三个角色、合起来公式、离散代码、五步调参、P/PI/PID 对比、积分饱和与 anti-windup、串级 |
| 03 | `03-运动学与路径跟踪误差模型.pptx` | 11 | 倒车/自行车怎么动 | SE(2)、差速车、自行车模型、曲率、Frenet 误差、误差动力学、状态空间、PD 极点配置、模型边界 |
| 04 | `04-PurePursuit与Stanley.pptx` | 11 | “盯着前方一个点打方向” | PP 几何、Ld 取舍、RPP 增强、Stanley 两个误差、失效模式、选型与调参 |
| 05 | `05-LQR与MPC.pptx` | 11 | PID 不够时怎么办 | LQR 代价与 DARE、Q/R 归一化、MPC 滚动时域、QP 约束、可行性与终端稳定、实时预算 |
| 06 | `06-状态估计与传感器融合.pptx` | 11 | 传感器都会“骗人” | 概率速成、高斯相乘、一维 Kalman 手算、五方程与 Joseph、Q/R 调参、延迟回放、EKF、多传感器 |
| 07 | `07-轨迹生成与速度规划.pptx` | 11 | “走哪”与“何时到哪” | 三次/五次多项式、Frenet 分解、曲率/制动/jerk 限速、梯形、七段 S 曲线、在线重规划、五指标 |
| 08 | `08-工程落地与面试复盘.pptx` | 11 | 延迟从感知一路累加到执行器 | 频率与时间戳、延迟预算、饱和/切换/安全、参数标定、故障案例、测试金字塔、ROS2 节点、14 天计划 |

## 符号约定（跨讲统一）

- 横向误差 `e_y`：车辆在参考路径**左侧为正**；Stanley 的前轴误差 `e_f` 同号约定。
- 航向误差 `e_ψ = θ − ψ_ref`：车辆航向相对参考航向**左偏（逆时针）为正**。
- 前轮转角 `δ`：**左转为正**；路径曲率 `κ` 左弯为正。
- M03 误差动力学：`ė_y ≈ v e_ψ`、`ė_ψ = v tanδ/L − v κ_ref`。
- M04 Stanley：`δ = −e_ψ − arctan(k e_f/(v+ε))`；Pure Pursuit：`α = atan2(Δy, Δx) − θ`，`κ = 2 sinα / l_d`（`l_d` 为实际弦长），`δ = arctan(κL)`。
- M02 抗饱和采用反算形式：`I ← I + Ki·e·dt + (dt/Tt)(u_sat − u_raw)`，`Tt ≈ Ti`。
- M05 MPC 稳定性：终端代价 `P_f`（DARE 解）+ 终端控制不变集 `X_f`。
- M06 Kalman 更新采用 Joseph 形式：`P = (I − KH)P⁻(I − KH)ᵀ + KRKᵀ`。
- M07 S 曲线含 7/6/5/4 段退化；M08 本课程积分项含 `Ki`，无扰切换 `I₀ = u_prev`。

## 每讲怎么用

1. **第一遍**：按页顺序看“例子/直觉 → 图 → 公式”，不要跳页。
2. **第二遍**：只看每页底部“一句话记住”与最后一页面试速答，尝试口头回答。
3. **第三遍**：打开 `tools/mce_lab/` 的 v2 绘图/仿真脚本改参数重跑，观察曲线和指标变化。

## 配图与实测数据

示意图由 `tools/mce_lab/figs_v2.py` 统一绘制（白底 v2 配色，输出到 `tools/mce_lab/fig/v2_*.png`）；数值来自 `tools/mce_lab/sim_m01.py` … `sim_m08.py` 的仿真，汇总在 `tools/mce_lab/OBSERVED.txt`。

| 图 | 参数口径 | 关键数据 |
|---|---|---|
| `v2_01_zeta.png` | 二阶 ωn=1；ζ=0.2/0.5/0.707/1.0 | 超调 52.7%/16.3%/4.3%/0% |
| `v2_01_delay.png` | 一阶 T=0.5 s + P + 纯延迟 | τ=0/0.1/0.3/0.5 s 超调 0/3.5/65/112% |
| `v2_02_step.png` | 同受控对象、同组增益 | P 超调 47%/稳态 0.855；PI 60.6%；PID≈0%/1.67 s/稳态 0.998 |
| `v2_02_aw.png` | 执行器限幅下长时间误差 | 无抗饱和 22.6%/5.03 s；有抗饱和 3.7%/3.60 s |
| `v2_03_frenet.png` / `v2_04_pp.png` / `v2_04_stanley.png` | 正弦路径、L=2.6、v=2.5–3 | PP Ld=1.5 最大/RMS 0.019/0.010 m，Ld=3.0 为 0.098/0.072 m；Stanley k=2/6 RMS 0.004/0.001 m；F1TENTH 实车 Stanley CTE 0.64 cm、PP 1.98 cm |
| `v2_05_mpc.png` | 滚动时域示意；LQR 对比 v=6, dt=0.05 | 软 Q 收敛 3.95 s；硬 Q 1.10 s |
| `v2_06_gauss.png` / `v2_06_delay.png` | 预测 N(8,2²) + 量测 N(11,1²)；位置噪声 σ=0.8 m, 10 Hz | 融合 N(10.4,0.9²)；原始 RMSE 0.714→KF 0.384 m；Q=0.005/0.05/0.5→0.377/0.384/0.498 m；延迟 0/100/200/300/500 ms→0.384/0.508/0.672/0.849/1.228 m |
| `v2_07_quintic.png` / `v2_07_scurve.png` | D=6 m, vmax=1.2, amax=1.0, jmax=4.0 | 梯形 T=6.20 s；七段 S 曲线 T=6.44 s（比梯形慢 0.24 s），jerk≤4 |
| `v2_08_latency.png` / `v2_08_delay.png` | 车道保持 v=5, L=2.6, Kp=1.5, Kd=0.6 | 延迟 0/100/200/300/350 ms → 最大误差 0.03/0.04/0.52/1.36/2.56 m |

## 重新生成

依赖：Python 3（`python-pptx`、`numpy`、`scipy`、`matplotlib`、`Pillow`）；渲染检查可选 LibreOffice + `pdftoppm`。

```bash
# 1) 重绘全部 v2 示意图
python3 tools/mce_lab/figs_v2.py
# 2) 生成 PPTX（共 8 讲 88 页，输出到 docs/LearningModernControlEngineering/）
python3 tools/build_mce_v2_a.py   # M01（10 页）、M02（12 页）
python3 tools/build_mce_v2_b.py   # M03（11 页）、M04（11 页）
python3 tools/build_mce_v2_c.py   # M05（11 页）、M06（11 页）
python3 tools/build_mce_v2_d.py   # M07（11 页）、M08（11 页）
# 3) 版面重叠审计
python3 tools/audit.py docs/LearningModernControlEngineering/*.pptx
```

版式库在 `tools/mce_deck_v2.py`（v2 白底工程笔记皮肤，标题/正文/结论框/公式/表格/代码/步骤/配图/备注辅助函数）。旧版 `tools/mce_deck.py`、`build_mce_a..d.py`、`sim_common.py` 保留作历史对照。

## 参考资料

- Pure Pursuit：[PythonRobotics pure_pursuit.py](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathTracking/pure_pursuit/pure_pursuit.py)、[UW CSE478 Lec13 PID & Pure Pursuit](https://courses.cs.washington.edu/courses/cse478/20wi/site/resources/lec13_pid_pure_pursuit.pdf)。
- Stanley 原始论文（含 `k_soft`、横摆阻尼、转向阻尼与弯道偏置）：[Hoffmann et al., 2007](https://ai.stanford.edu/~gabeh/papers/hoffmann_stanley_control07.pdf)。
- Nav2 Regulated Pure Pursuit：[官方文档（Jazzy）](http://docs.ros.org/en/jazzy/p/nav2_regulated_pure_pursuit_controller/)、[配置指南](https://docs.nav2.org/lyrical/configuration_and_development/configuration_guide/controller_plugins/configuring_regulated_pp/)、[RPP 论文](https://arxiv.org/pdf/2305.20026.pdf)。
- 路径跟踪实测对比：[F1TENTH Path Tracking](https://github.com/AkramBNajjar/F1Tenth-Path-Tracking)、[Salvador et al., ITSC 2016](https://www-sop.inria.fr/members/Philippe.Martinet/publis/2016/ITSC16salvador.pdf)。
- MPC 递归可行性与终端条件：[Recursive Feasibility 教程（arXiv:2109.11986）](https://arxiv.org/html/2109.11986v1)、[Stanford AA203 Lecture 12](https://stanfordasl.github.io/aa203/sp2526/pdfs/lecture/lecture_12.pdf)。
- PID 抗饱和与实现：[Soltesz et al., Anti-windup 综述](https://portal.research.lu.se/files/265356999/soltesz26.pdf)、[Lund PID 实现笔记](https://lucris.lub.lu.se/ws/files/177637056/sundstrom24a.pdf)。
- 延迟/异步量测滤波：[Kalman 延迟量测相关论文](https://arxiv.org/html/2508.21260v1)、[滤波与状态估计综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC7218848/)。
- 七段 S 曲线与时间最优剖分：[Biagiotti & Melchiorri, 2008, §3.4](https://github.com/Alexbeast-CN/Trajectory-with-Double-S-Velocity-Profile/blob/main/Trajectory%20planning%20for%20Automatic%20Machines%20and%20Robots%20(2008)-3.4.md)。
