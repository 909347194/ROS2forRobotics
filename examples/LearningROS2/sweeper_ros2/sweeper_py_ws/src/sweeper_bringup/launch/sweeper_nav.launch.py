"""
sweeper_nav.launch.py —— 完整导航系统一键启动

拉起的进程链：
  1. gz sim            : 加载 room.sdf（含房间/障碍/地面），spawn 机器人
  2. robot_state_publisher : 发布 base_footprint->base_link 等 TF
  3. static_transform_publisher : map->odom 恒等变换（替代 AMCL，起点已知）
  4. nav2 map_server   : 发布静态地图 /map
  5. Nav2 全家桶        : planner/controller/bt_navigator/waypoint_follower ...
  6. coverage_bridge   : 覆盖算法 -> waypoint -> Nav2
  7. rviz2             : 可视化地图/激光/路径/覆盖轨迹

用法：
  ros2 launch sweeper_bringup sweeper_nav.launch.py
  ros2 launch sweeper_bringup sweeper_nav.launch.py use_rviz:=false
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess,
                             IncludeLaunchDescription)
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_rviz = LaunchConfiguration('use_rviz')
    use_gui = LaunchConfiguration('use_gui')
    spawn_arg = LaunchConfiguration('spawn')

    # 机器人初始位置（gz 世界坐标 == map 坐标）。spawn 与 map->odom 必须一致。
    SPAWN_X, SPAWN_Y = '-3.0', '-3.0'

    pkg_desc = get_package_share_directory('sweeper_description')
    pkg_sim = get_package_share_directory('sweeper_sim')

    xacro_file = os.path.join(pkg_desc, 'urdf', 'sweeper_nav.xacro')
    world_file = os.path.join(pkg_sim, 'worlds', 'room.sdf')
    map_file = os.path.join(pkg_sim, 'config', 'map.yaml')
    params_file = os.path.join(pkg_desc, 'config', 'nav2_params.yaml')

    # robot_state_publisher 需要的是展开后的 URDF 文本，
    # 不能直接把 "xacro <file>" 命令串塞给它（会解析失败）。
    robot_description = {
        'robot_description': Command(['xacro ', xacro_file])
    }

    # ---------------- Gazebo ----------------
    # 注意：gpu_lidar 必须有渲染进程才能输出 /scan，
    # 所以默认起 GUI（gz sim 不带 -s）。
    # headless 模式（use_gui:=false）下机器人能跑，但没有激光，
    # Nav2 的 costmap 会因为等不到 /scan 而卡在 activate 阶段。
    gz_server = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '3', '-r', '--render-engine', 'ogre2', world_file],
        output='screen',
        name='gz_server',
        condition=IfCondition(use_gui),
    )

    gz_gui = ExecuteProcess(
        cmd=['gz', 'sim', '-v', '3', '-g', '--render-engine', 'ogre2', world_file],
        output='screen',
        name='gz_gui',
        condition=UnlessCondition(use_gui),
    )

    # ---------------- 机器人 spawn ----------------
    # ros_gz_sim create 没有 -urdf 选项，必须用 -param robot_description
    # 从 ROS 参数读 XML，所以要把 robot_description 作为参数传进这个节点。
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_sweeper',
        arguments=[
            '-name', 'sweeper',
            '-topic', '/world/sweeper_room/spawn_urdf',
            '-param', 'robot_description',
            '-x', SPAWN_X, '-y', SPAWN_Y, '-z', '0.08',
            '-R', '0', '-P', '0', '-Y', '0',
        ],
        parameters=[robot_description],
        output='screen',
        condition=IfCondition(spawn_arg),
    )

    # ---------------- TF ----------------
    robot_state_pub = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[robot_description, {'use_sim_time': True}],
        output='screen',
    )

    joint_state_pub = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    # map -> odom：机器人 spawn 在 gz 世界 (-3,-3)，而 DiffDrive 的 odom
    # 以 spawn 点为原点（odom 里机器人是 (0,0)），map 坐标系又与 gz 世界重合
    # （origin -4.2，-4.2 + 8.4m 正好覆盖 ±4m 房间）。
    # 所以必须把 map->odom 平移到 spawn 点，否则 TF 会谎报机器人在 map 原点，
    # 覆盖路径起点与真实位置差 3m，DWB 转到位后报 "Failed to make progress"。
    # 用 launch 参数 spawn_x/spawn_y，和 create 的 -x/-y 保持一致。
    map_to_odom = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        # 真值里程计已在世界坐标系下，map 与 odom 原点重合，故为恒等变换。
        arguments=['--x', '0', '--y', '0', '--z', '0',
                   '--roll', '0', '--pitch', '0', '--yaw', '0',
                   '--frame-id', 'map', '--child-frame-id', 'odom'],
        output='screen',
    )

    # odom -> base_footprint：由 /odom 位姿广播。
    # TF 现在由 Gazebo 的 OdometryPublisher 直接产出（gz.msgs.Pose_V ->
    # tf2_msgs/TFMessage，见 gz_bridge.yaml），位姿是仿真真值，无打滑漂移。
    # 之前的 odom_tf 节点（订阅 /odom 自己广播 TF）已停用，否则会有两个源
    # 同时发 odom->base_footprint，TF 树互相打架、rviz 里机器人抖动。

    # ---------------- Nav2 ----------------
    # 用本工程自己的精简版 launch（只起必需的 7 个节点），
    # 而不是 nav2_bringup 的 navigation_launch.py —— 原因见 nav2_sweeper.launch.py 注释。
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('sweeper_bringup'),
                                  'launch', 'nav2_sweeper.launch.py'])),
        launch_arguments={
            'map': map_file,
            'params_file': params_file,
            'autostart': 'true',
            'use_sim_time': 'true',
        }.items(),
    )

    # ---------------- Gazebo <-> ROS2 话题桥接 ----------------
    # DiffDrive 的 /cmd_vel /odom /tf 与 gpu_lidar 的 /scan 都在 gz-transport 上，
    # 必须桥接一层 ROS2 侧才看得见。
    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        arguments=[
            '--ros-args',
            '-p', 'config_file:=' + os.path.join(
                get_package_share_directory('sweeper_bringup'),
                'config', 'gz_bridge.yaml'),
        ],
        output='screen',
    )

    # ---------------- 覆盖算法 -> Nav2 桥接 ----------------
    coverage_bridge = Node(
        package='sweeper_planner',
        executable='coverage_bridge',
        name='sweeper_coverage_bridge',
        parameters=[params_file, {'use_sim_time': True}],
        output='screen',
    )

    # ---------------- rviz ----------------
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', PathJoinSubstitution([
            FindPackageShare('sweeper_bringup'), 'rviz', 'sweeper.rviz'])],
        parameters=[{'use_sim_time': True}],
        output='screen',
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        DeclareLaunchArgument('use_rviz', default_value='true',
                              description='是否启动 rviz2'),
        DeclareLaunchArgument('use_gui', default_value='true',
                              description='true=带 Gazebo GUI 启动(默认，gpu_lidar 需要渲染); '
                                          'false=headless(无 /scan)'),
        DeclareLaunchArgument('spawn', default_value='true',
                              description='是否 spawn 机器人'),

        gz_server, gz_gui, spawn_robot, gz_bridge,
        robot_state_pub, joint_state_pub, map_to_odom,
        nav2_bringup,
        coverage_bridge,
        rviz,
    ])
