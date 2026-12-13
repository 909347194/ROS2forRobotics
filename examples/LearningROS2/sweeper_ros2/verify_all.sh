#!/usr/bin/env bash
# 一键验证两个工作空间：编译 + 算法自测 + 节点启动 + 服务调用
set -e
HERE=$(cd "$(dirname "$0")" && pwd)

# 关键：用系统 python3.12（ROS Jazzy 官方），清掉 pyenv 污染的 PYTHONPATH
clean_env() {
  export PATH=/usr/bin:/bin:$PATH
  unset PYTHONPATH
  source /opt/ros/jazzy/setup.bash
}

echo "========== 1) 编译 Python 工作空间 =========="
cd "$HERE/sweeper_py_ws"
clean_env && colcon build --symlink-install

echo "========== 2) 编译 C++ 工作空间 =========="
cd "$HERE/sweeper_cpp_ws"
clean_env && colcon build --symlink-install

echo "========== 3) Python 四算法自测（无 ROS 依赖）=========="
cd "$HERE/sweeper_py_ws"
clean_env && source install/setup.bash && ros2 run sweeper_planner algorithm_demo

echo "========== 4) 节点与服务链路 =========="
clean_env && source install/setup.bash
timeout 10 ros2 run sweeper_planner planner_node --ros-args -p planner:=astar > /tmp/py_planner.log 2>&1 &
sleep 3
timeout 6 ros2 service call /plan_path sweeper_interfaces/srv/PlanPath \
  "{planner: bug, sx: -3.0, sy: -3.0, gx: 3.0, gy: 3.0}" | head -3
wait || true

echo "========== 全部验证完成 =========="
