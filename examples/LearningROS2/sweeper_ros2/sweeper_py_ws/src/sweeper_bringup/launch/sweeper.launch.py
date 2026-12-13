"""一键启动：Gazebo 仿真 + 规划节点（Python 工作空间主线）"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
import os


def generate_launch_description():
    planner = LaunchConfiguration('planner')
    declare_planner = DeclareLaunchArgument(
        'planner', default_value='astar',
        description='astar | bug | coverage | dwa')

    pkg_sim = FindPackageShare('sweeper_sim').find('sweeper_sim')
    world = PathJoinSubstitution([pkg_sim, 'worlds', 'room.sdf'])

    gz_sim = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world],
        output='screen')

    planner_node = Node(
        package='sweeper_planner',
        executable='planner_node',
        name='sweeper_planner',
        parameters=[{'planner': planner, 'robot_radius': 0.2,
                     'grid_resolution': 0.25}],
        output='screen')

    return LaunchDescription([declare_planner, gz_sim, planner_node])
