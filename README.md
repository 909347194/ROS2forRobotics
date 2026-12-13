# ROS2 for Robotics

机器人开发课程资料库。一个主题一个课程目录，课件（PPT）、示例代码与学习笔记都在各自目录下。

## 课程

| 课程 | 目录 | 语言 | 内容 |
|---|---|---|---|
| **LearningROS2** | [`docs/LearningROS2/`](docs/LearningROS2/) | Python | ROS2 概念主线：节点、通信、工具链、建模与四个实战（16 份课件 · 389 页）；可运行工程见 [`examples/`](examples/) |
| **LearningCPP** | [`docs/LearningCPP/`](docs/LearningCPP/) | C++ | 读懂并改写 ROS2 源码（24 讲 + 4 个实战项目） |
| LearningLinux | `docs/LearningLinux/` | — | 规划中 |
| LearningPython | `docs/LearningPython/` | — | 规划中 |

主线是 ROS2，其余课程作为支撑：**Linux 是环境，Python 是概念验证，C++ 是实现**。

## 约定

- **目录**：一门课一个 `docs/Learning<主题>/`，课内文件平铺，不再分子目录
- **命名**：课件 `讲次-主题.pptx`；该课的规划、大纲与制作规范放目录下的 `README.md`
- **版式**：暖白纸感 · 墨绿主线（`#FAF8F4` 底 / `#2F5D50` 主色 / `#C4611F` 强调），正文不低于 18 px；图形与公式一律用 PowerPoint 原生形状或 LaTeX
- **环境**：**Ubuntu 24.04 LTS + ROS2 Jazzy**（Python 3.12 / g++ 13 / CMake 3.28），各课 `README.md` 只写与本基线的差异；写代码时的四条注意事项见 [附录 C](docs/LearningCPP/README.md#附录-c--jazzy-基线要点)

## 目录

```
docs/
├── LearningROS2/     ROS2 概念主线（Python）
├── LearningCPP/      C++ 实现主线
├── LearningLinux/    规划中
└── LearningPython/   规划中
examples/
└── LearningROS2/
    └── 11B-sweeper/   扫地机器人 DWA 双版本工程（python/ + cpp/，真机验证）
```

## 许可

课程资料用于教学与学习，转载或商用请先联系作者。
