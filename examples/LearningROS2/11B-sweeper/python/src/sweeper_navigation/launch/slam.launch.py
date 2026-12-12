"""SLAM 建图模式（首次建图时用）。"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    nav_pkg = get_package_share_directory('sweeper_navigation')
    params = os.path.join(nav_pkg, 'params', 'nav2_params.yaml')
    return LaunchDescription([
        Node(package='slam_toolbox', executable='async_slam_toolbox_node',
             name='slam_toolbox', output='screen',
             parameters=[params, {'use_sim_time': True}]),
    ])
