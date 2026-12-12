"""发布机器人 URDF / TF：robot_state_publisher 读 xacro。"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg = get_package_share_directory('sweeper_description')
    xacro_file = os.path.join(pkg, 'urdf', 'sweeper.xacro')
    robot_desc = xacro.process_file(xacro_file).toxml()
    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             output='screen', parameters=[{'robot_description': robot_desc,
                                            'use_sim_time': True}]),
    ])
