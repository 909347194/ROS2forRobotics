"""总入口：一条命令拉起 Gazebo + 机器人 + 导航栈 + 自定义节点。"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            TimerAction, LogInfo)
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    sim = get_package_share_directory('sweeper_sim')
    nav = get_package_share_directory('sweeper_navigation')
    world_arg = DeclareLaunchArgument('world', default_value='room.sdf')
    use_sim = DeclareLaunchArgument('use_sim_time', default_value='True')

    sim_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(sim, 'launch', 'sim.launch.py')))
    nav_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav, 'launch', 'navigation.launch.py')),
        launch_arguments={'use_sim_time': 'True'}.items())

    return LaunchDescription([
        world_arg, use_sim,
        LogInfo(msg='[sweeper] starting Gazebo simulation ...'),
        sim_launch,
        # 延迟 8 秒起导航，等 Gazebo spawn 完成、AMCL 能收到 /scan
        TimerAction(period=8.0, actions=[
            LogInfo(msg='[sweeper] starting Nav2 stack ...'),
            nav_launch,
        ]),
    ])
