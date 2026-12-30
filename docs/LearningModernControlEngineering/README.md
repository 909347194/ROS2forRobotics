# LearningModernControlEngineering

面向**路径规划 / 运动控制岗位**的控制理论学习课件：8 讲，每讲 10 页，共 80 页。  
设计原则：**不设封面和目录，把篇幅留给知识讲解**；每讲从问题与模型讲起，配真实仿真曲线，最后用 8 道面试速答收束。

## 课程结构

| 讲 | 文件 | 核心内容 | 仿真图 |
|---|---|---|---|
| 01 | `01-控制基础与建模.pptx` | 闭环与建模、二阶响应、稳定性/Lyapunov、可控可观、离散化、延迟与相位裕度、稳态误差 | 二阶阶跃+相图、纯延迟闭环 |
| 02 | `02-PID工程与调参.pptx` | 位置-速度串级、P/I/D 与离散实现、调参流程、积分饱和、微分噪声、饱和与检查清单 | P/PI/PID+饱和、微分噪声 |
| 03 | `03-运动学与路径跟踪误差模型.pptx` | SE(2)、差速/自行车模型、曲率、Frenet 误差、线性化、极点配置、模型边界 | 正弦路径运动学跟踪 |
| 04 | `04-PurePursuit与Stanley.pptx` | PP 圆弧推导、前视距离、Nav2 Regulated PP、Stanley 符号与增益、内切/噪声、选型与调参 | PP 与 Stanley 同路径对比 |
| 05 | `05-LQR与MPC.pptx` | LQR/Riccati、DARE 与代码、Q/R 整定、MPC 滚动时域、QP 约束、实时性与选型 | LQR 权重与带约束 MPC |
| 06 | `06-状态估计与传感器融合.pptx` | 贝叶斯滤波、KF 五方程、Q/R、测量延迟、EKF、多传感器融合、LQG 与控制耦合 | KF 降噪、Q 整定、延迟影响 |
| 07 | `07-轨迹生成与速度规划.pptx` | 规划分层、五次多项式、Frenet 解耦、曲率限速、梯形/S 曲线、在线重规划、评价指标 | 梯形 vs jerk-limited S 曲线 |
| 08 | `08-工程落地与面试复盘.pptx` | 控制链与频率、延迟稳定性、饱和/切换/安全、故障案例、测试指标、ROS2 节点、标定、面试速答与 14 天实践 | PD 车道保持延迟发散 |

## 符号约定（跨讲统一）

为避免 M03/M04/M08 公式符号冲突，全课程统一采用：

- 横向误差 `e_y`：车辆在参考路径**左侧为正**；Stanley 的前轴误差 `e_f` 同号约定。
- 航向误差 `e_ψ = θ − ψ_ref`：车辆航向相对参考航向**左偏（逆时针）为正**。
- 前轮转角 `δ`：**左转为正**；路径曲率 `κ` 左弯为正。

由此 M03 误差动力学为 `ė_y ≈ v e_ψ`、`ė_ψ = v tanδ/L − v κ_ref`；M04 Stanley 为  
`δ = −e_ψ − arctan(k e_f/(v+ε))`。若按原论文写成 `ψ_e = ψ_ref − θ`，则公式等价变为  
`δ = ψ_e − arctan(k e_f/(v+ε))`，但同一页内不能混用两套约定。

Pure Pursuit 中，前视点按弧长 `L_d^arc` 选取，而曲率公式 `κ = 2 sinα / l_d` 里的 `l_d` 是后轴到前视点的**实际弦长**（不是弧长）。

## 每讲怎么用

1. **第一遍**：按页顺序看正文与公式，先理解问题与模型，再看仿真图。
2. **第二遍**：只看每页底部结论条与最后一页“面试速答”，尝试口头回答。
3. **第三遍**：打开 `tools/mce_lab/` 对应仿真脚本改参数重跑，观察指标变化（比背结论有效）。

每页备注（演讲者备注）含 2–4 句讲解提示，可在 PowerPoint 演讲者视图查看。

## 仿真与实测数据

所有曲线由 Python 真实仿真生成，不用示意图替代。脚本位于 `tools/mce_lab/`：

- `sim_m01.py` … `sim_m08.py`：各讲仿真；图输出到 `tools/mce_lab/fig/`，指标输出到 `out_m0X.txt`。
- `OBSERVED.txt`：全部实测指标汇总。
- `sim_common.py`：与课件一致的暖白纸感 Matplotlib 风格。

| 图 | 参数口径 | 关键实测 |
|---|---|---|
| `m01_step_phase.png` | 二阶系统 ωn=1；ζ=0.2/0.5/0.707/1.0 | 超调 52.7%/16.3%/4.3%/0%，ts 19.60/8.08/5.97/5.84 s |
| `m01_delay.png` | 一阶 T=0.5 s + P Kp=2.2 + 纯延迟 | τ=0/0.1/0.3/0.5 s 超调 0/3.5/65/112%，最大 2.12 |
| `m02_pid_step.png` | J=0.35,b=0.2,d=0.5；Kp=3.2 | P 超调 47%/ss 0.855；PI 60.6%/0.984；PID 0%/1.67 s/0.998 |
| `m02_noise.png` | 测量噪声 σ=0.006 | 无滤波 u_std=5.913；40 ms 滤波 u_std=0.612 |
| `m03_track.png` | A=1.3, λ=2π/22, v=2.5；初偏 0.75 m | 增益×0.3/1/2.5 RMS=0.190/0.081/0.045 m |
| `m04_pp_stanley.png` | A=1.6, λ=2π/24, L=2.6, v=3 | PP Ld=1.5 最大/RMS=0.019/0.010 m，Ld=3.0 为 0.098/0.072 m；Stanley k=2/6 RMS=0.004/0.001 m |
| `m05_lqr_mpc.png` | v=6, dt=0.05, 初始 e_y=1 m | 软/硬 LQR 调节 3.95/1.10 s；MPC 峰值 δ=0.120 rad、2.10 s |
| `m06_kalman.png` | 位置测量 σ=0.8 m, 10 Hz | 原始 RMSE 0.714→KF 0.384 m；延迟 500 ms→RMSE 1.228 m |
| `m07_speed_plan.png` | D=6 m, vmax=1.2, amax=1.0, jmax=4.0 | 梯形 T=6.20 s（a 阶跃）；S 曲线 T=6.44 s（jerk≤4） |
| `m08_delay.png` | 车道保持 v=5, L=2.6, Kp=1.5, Kd=0.6 | 0/100 ms 稳定；350 ms 最大误差 2.56 m 持续振荡 |

## 重新生成

依赖：Python 3（`python-pptx`、`numpy`、`scipy`、`matplotlib`、`Pillow`）；渲染检查可选 LibreOffice + `pdftoppm`。

```bash
# 1) 跑仿真（可单独重跑某讲）
python3 tools/mce_lab/sim_m01.py
# 2) 生成 PPTX（每讲 10 页，输出到 docs/LearningModernControlEngineering/）
python3 tools/build_mce_a.py   # M01、M02
python3 tools/build_mce_b.py   # M03、M04
python3 tools/build_mce_c.py   # M05、M06
python3 tools/build_mce_d.py   # M07、M08
# 3) 版面重叠审计
python3 tools/audit.py docs/LearningModernControlEngineering/*.pptx
```

版式辅助在 `tools/mce_deck.py`（基于 `tools/decklib_paper.py` 的暖白纸感皮肤：底色 `#FAF8F4`、墨绿 `#2F5D50`、陶土橙 `#C4611F`）。

## 参考资料与审查依据

课件在编写与第二轮审查中对照了以下公开资料（公式、工程变体与实测数据均据此校准）：

- Pure Pursuit 实现与推导：[PythonRobotics pure_pursuit.py](https://github.com/AtsushiSakai/PythonRobotics/blob/master/PathTracking/pure_pursuit/pure_pursuit.py)、[UW CSE478 Lec13 PID & Pure Pursuit](https://courses.cs.washington.edu/courses/cse478/20wi/site/resources/lec13_pid_pure_pursuit.pdf)。
- Stanley 原始论文（含 `k_soft`、横摆阻尼、转向阻尼与弯道偏置）：[Hoffmann et al., 2007](https://ai.stanford.edu/~gabeh/papers/hoffmann_stanley_control07.pdf)。
- Nav2 Regulated Pure Pursuit：[官方文档（Jazzy）](http://docs.ros.org/en/jazzy/p/nav2_regulated_pure_pursuit_controller/)、[配置指南](https://docs.nav2.org/lyrical/configuration_and_development/configuration_guide/controller_plugins/configuring_regulated_pp/)、[RPP 论文](https://arxiv.org/pdf/2305.20026.pdf)。
- 路径跟踪实测对比：[F1TENTH Path Tracking](https://github.com/AkramBNajjar/F1Tenth-Path-Tracking)、[Salvador et al., ITSC 2016（Inria 实车对比）](https://www-sop.inria.fr/members/Philippe.Martinet/publis/2016/ITSC16salvador.pdf)。
- MPC 递归可行性与终端条件：[Recursive Feasibility 教程（arXiv:2109.11986）](https://arxiv.org/html/2109.11986v1)、[Stanford AA203 Lecture 12](https://stanfordasl.github.io/aa203/sp2526/pdfs/lecture/lecture_12.pdf)。
- PID 抗饱和与实现：[Soltesz et al., Anti-windup 综述](https://portal.research.lu.se/files/265356999/soltesz26.pdf)、[Lund PID 实现笔记](https://lucris.lub.lu.se/ws/files/177637056/sundstrom24a.pdf)。
- 延迟/异步量测滤波：[Kalman 延迟量测相关论文](https://arxiv.org/html/2508.21260v1)、[滤波与状态估计综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC7218848/)。
- 七段 S 曲线与时间最优剖分：[Biagiotti & Melchiorri, 2008, §3.4](https://github.com/Alexbeast-CN/Trajectory-with-Double-S-Velocity-Profile/blob/main/Trajectory%20planning%20for%20Automatic%20Machines%20and%20Robots%20(2008)-3.4.md)。

第二轮审查主要修正：① 统一 M03/M04/M08 的 `e_ψ` 符号约定；② PP 曲率改用实际弦长 `l_d` 并更新实测；③ 补充 Stanley 原版工程增强项与 RPP 的前向投影碰撞检测/原地旋转；④ 抗饱和改为反算形式并补 `derivative kick`；⑤ MPC 稳定性改为“终端集控制不变 + 终端代价（DARE 解）”；⑥ KF 补 Joseph 形式与延迟缓存/重放；⑦ S 曲线补七段时间编号与 `tc<0` 的降级处理。

## 说明

- 原需求附带的 DeepSeek 分享链接因平台访问限制无法读取；本课件按路径规划岗位的控制理论主线（基础 → PID → 误差模型 → 几何跟踪 → LQR/MPC → 状态估计 → 轨迹规划 → 工程面试）独立组织。如能导出该分享的大纲，可再按大纲增补或裁剪。
