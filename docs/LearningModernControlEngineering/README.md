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
| `m04_pp_stanley.png` | A=1.6, λ=2π/24, L=2.6, v=3 | PP Ld=1.5/3.0 RMS=0.010/0.072 m；Stanley k=2/6 RMS=0.004/0.001 m |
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

## 说明

- 原需求附带的 DeepSeek 分享链接因平台访问限制无法读取；本课件按路径规划岗位的控制理论主线（基础 → PID → 误差模型 → 几何跟踪 → LQR/MPC → 状态估计 → 轨迹规划 → 工程面试）独立组织。如能导出该分享的大纲，可再按大纲增补或裁剪。
