"""启动 Gazebo 仿真世界（独立层，可单独调试）。"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    sim_pkg = get_package_share_directory('sweeper_sim')
    desc_pkg = get_package_share_directory('sweeper_description')
    world = os.path.join(sim_pkg, 'worlds', 'room.sdf')
    # 1) 启动 Gazebo（headless 用 -s；图形用 gz sim）
    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-r', '-v', '4', world],
        output='screen',
    )
    # 2) 发布机器人 TF（含 ros2_control 描述）
    robot_state = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(desc_pkg, 'launch', 'description.launch.py'))
    )
    # 3) spawn 机器人到 (0,0)
    spawn = Node(
        package='ros_gz_sim', executable='create',
        arguments=['-name', 'sweeper', '-x', '0.0', '-y', '0.0', '-z', '0.2',
                   '-topic', 'robot_description'],
        output='screen',
    )
    # 4) ROS <-> Gazebo 桥：clock（仿真时间）
    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )
    return LaunchDescription([gz_sim, robot_state, spawn, bridge])
