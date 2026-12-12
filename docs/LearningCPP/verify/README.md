# 第 18 / 19 讲代码实测记录

本目录保存「在真实 ROS2 上编译运行第 18、19 讲示例代码」的证据与复现材料。

## 环境

| 项 | 值 |
|---|---|
| 系统 | Ubuntu 24.04.3 LTS（Noble） |
| ROS2 | Jazzy Jalisco（`/opt/ros/jazzy`，由 apt 安装 ros-jazzy-ros-base 及相关包） |
| 编译器 | g++ 13（Ubuntu 24.04 自带） |
| 构建 | colcon + ament_cmake |

安装要点：沙箱内 HTTPS 访问 `packages.ros.org` 有证书问题，欧拉源走 `http://` 即可；
`ros2` CLI 与系统 python 的 entry point 有冲突，编译/运行需把 `/usr/bin` 放在 PATH 前。

## 内容

- `jazzy-实测输出.txt`：四个场景的真实运行日志 —— ① talker/listener（5 Hz，参数注入生效）；
  ② service 求和（2+3=5）；③ Action 十步 feedback + result；④ lifecycle 四状态切换。
  另附 `ros2 interface show` 输出。
- `src/verify_pkg/`：可在真实 Jazzy 上 `colcon build` 的功能包，包含 talker、listener、
  add_server、add_client、fib_server、fib_client、life_node 七个可执行文件。

## 实测发现（已回写课件）

1. **`LifecyclePublisher::publish()` 不接受 `std::shared_ptr`**。普通 `Publisher` 可以收
   `shared_ptr`（省一次拷贝），但 Jazzy 的 `LifecyclePublisher` 只收值 / const 引用；
   写 `pub_->publish(std::move(msg))`（msg 为 shared_ptr）会编译失败。第 19 讲 P20 的代码
   已据此改为 `String msg; pub_->publish(msg);`，并加了一条实测提示。
2. `ros2 lifecycle get` 输出的状态带标准编号：`unconfigured[1]`、`inactive[2]`、`active[3]`、
   `finalized[4]`；状态切换序列已回写第 19 讲 P21。
3. 参数经命令行 `--ros-args -p rate_hz:=5.0` 注入后，talker 频率真实变为 5.0 Hz，
   listener 真实收到消息（`I heard: 'hello 13'`）。日志已回写第 18 讲 P11。

## 复现

```bash
source /opt/ros/jazzy/setup.bash
cd docs/LearningCPP/verify
colcon build --symlink-install
source install/setup.bash
# 例如跑服务
ros2 run verify_pkg add_server   # 终端 1
ros2 run verify_pkg add_client   # 终端 2，输出 sum: 5
```
