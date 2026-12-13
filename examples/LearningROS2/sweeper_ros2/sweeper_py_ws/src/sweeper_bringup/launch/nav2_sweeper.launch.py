"""
nav2_sweeper.launch.py —— 本工程专用的 Nav2 启动文件

为什么不用 nav2_bringup 的 navigation_launch.py：
  它把 lifecycle 节点列表硬编码了 10 个节点（smoother_server / route_server /
  collision_monitor / docking_server 等），本工程（扫地机器人 + 静态地图 +
  覆盖算法喂点）根本用不到，而且在软件渲染下并发 10 个节点会让
  smoother_server 的 configure 响应超时，导致整个 bringup 中止。

这里只启动真正需要的 5 个：
  map_server        发布静态地图 /map
  planner_server   全局规划（NavFn）
  controller_server DWB 局部控制（就是本讲主角 DWA 的工程实现）
  bt_navigator     行为树导航
  waypoint_follower 逐点执行器 —— 覆盖算法的 waypoint 最终落到这里
  lifecycle_manager 统一生命周期管理
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    map_file = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    autostart = LaunchConfiguration('autostart')

    remappings = [('/tf', 'tf'), ('/tf_static', 'tf_static')]
    # controller_server 输出 cmd_vel_nav，避免和 smoother 的最终输出撞名。
    nav2_remap = remappings + [('cmd_vel', 'cmd_vel_nav')]
    # velocity_smoother 是控制链的中间环节：
    #   订阅 cmd_vel_nav（controller 的输出）
    #   发布 cmd_vel_smoothed —— 重映射成 cmd_vel 后交给 ros_gz_bridge 送进 Gazebo。
    # 少了这两条重映射，cmd_vel_nav / cmd_vel_smoothed 都会变成 0 订阅者的孤岛，
    # 表现就是 /cmd_vel 没速度、机器人不动。
    smoother_remap = remappings + [
        ('cmd_vel', 'cmd_vel_nav'),
        ('cmd_vel_smoothed', 'cmd_vel'),
    ]

    lifecycle_nodes = [
        'controller_server',
        'planner_server',
        'behavior_server',
        'bt_navigator',
        'waypoint_follower',
        'velocity_smoother',
        'map_server',
    ]

    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[params_file, {'yaml_filename': map_file,
                                  'use_sim_time': use_sim_time}],
    )

    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=remappings,
    )

    controller_server = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=nav2_remap,
    )

    behavior_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=remappings,
    )

    velocity_smoother = Node(
        package='nav2_velocity_smoother',
        executable='velocity_smoother',
        name='velocity_smoother',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=smoother_remap,
    )

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=remappings,
    )

    waypoint_follower = Node(
        package='nav2_waypoint_follower',
        executable='waypoint_follower',
        name='waypoint_follower',
        output='screen',
        parameters=[params_file, {'use_sim_time': use_sim_time}],
        remappings=remappings,
    )

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{'autostart': autostart},
                    {'node_names': lifecycle_nodes}],
    )

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=''),
        DeclareLaunchArgument('params_file', default_value=''),
        DeclareLaunchArgument('autostart', default_value='true'),
        DeclareLaunchArgument('use_sim_time', default_value='true'),

        map_server,
        planner_server,
        controller_server,
        behavior_server,
        velocity_smoother,
        bt_navigator,
        waypoint_follower,
        lifecycle_manager,
    ])
