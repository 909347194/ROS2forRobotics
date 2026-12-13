"""一键启动：Gazebo 仿真 + C++ 规划节点"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    planner = LaunchConfiguration('planner')
    declare_planner = DeclareLaunchArgument(
        'planner', default_value='astar',
        description='astar | bug | coverage')
    pkg_sim = FindPackageShare('sweeper_sim').find('sweeper_sim')
    world = PathJoinSubstitution([pkg_sim, 'worlds', 'room.sdf'])
    return LaunchDescription([
        declare_planner,
        ExecuteProcess(cmd=['gz', 'sim', '-r', world], output='screen'),
        Node(package='sweeper_planner_cpp', executable='planner_node',
             name='sweeper_planner_cpp',
             parameters=[{'planner': planner, 'robot_radius': 0.2,
                          'grid_resolution': 0.25}], output='screen'),
    ])
