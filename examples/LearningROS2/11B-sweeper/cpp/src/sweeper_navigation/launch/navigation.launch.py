"""启动 Nav2 导航栈（Python 版）：(SLAM 建图 或 AMCL 定位) + 规划 + 控制 + BT。"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, GroupAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    nav_pkg = get_package_share_directory('sweeper_navigation')
    params = os.path.join(nav_pkg, 'params', 'nav2_params.yaml')
    bt_xml = os.path.join(nav_pkg, 'behavior_trees', 'nav_bt.xml')
    nav2_bringup = get_package_share_directory('nav2_bringup')

    use_sim_time = LaunchConfiguration('use_sim_time')
    declare_sim = DeclareLaunchArgument('use_sim_time', default_value='True')

    # Nav2 核心栈：controller / planner / costmap / BT / waypoint
    nav2_stack = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup, 'launch', 'navigation_launch.py')),
        launch_arguments={'params_file': params, 'use_sim_time': use_sim_time,
                          'bt_xml_file': bt_xml}.items(),
    )
    # 本地化：AMCL（已有地图时用）
    amcl = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup, 'launch', 'localization_launch.py')),
        launch_arguments={'params_file': params, 'use_sim_time': use_sim_time}.items(),
    )
    # 自定义 Python 节点
    custom = GroupAction([
        Node(package='sweeper_navigation', executable='cleaning_controller',
             output='screen', parameters=[{'use_sim_time': use_sim_time}]),
        Node(package='sweeper_navigation', executable='robot_status_node',
             output='screen', parameters=[{'use_sim_time': use_sim_time}]),
        Node(package='sweeper_navigation', executable='dwa_monitor',
             output='screen', parameters=[{'use_sim_time': use_sim_time}]),
    ])
    return LaunchDescription([declare_sim, nav2_stack, amcl, custom])
