cmake_minimum_required(VERSION 3.8)
project(sweeper_navigation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(sweeper_msgs REQUIRED)
find_package(pluginlib REQUIRED)
find_package(dwb_core REQUIRED)
find_package(dwb_msgs REQUIRED)
find_package(nav2_core REQUIRED)

# ---- 三个 C++ 节点，与 Python 版一一对应 ----
add_executable(cleaning_controller src/cleaning_controller.cpp)
ament_target_dependencies(cleaning_controller rclcpp std_msgs sweeper_msgs)

add_executable(robot_status_node src/robot_status_node.cpp)
ament_target_dependencies(robot_status_node rclcpp nav_msgs std_msgs sweeper_msgs)

add_executable(dwa_monitor src/dwa_monitor.cpp)
ament_target_dependencies(dwa_monitor rclcpp geometry_msgs)

# ---- 自定义 DWA critic 插件（C++ 独有，pluginlib 必须用 C++）----
add_library(wall_hug_critic plugins/wall_hug_critic.cpp)
ament_target_dependencies(wall_hug_critic rclcpp pluginlib dwb_core dwb_msgs nav2_core)
target_include_directories(wall_hug_critic PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
pluginlib_export_plugin_description_file(nav2_core wall_hug_critic.xml)

install(TARGETS cleaning_controller robot_status_node dwa_monitor
  DESTINATION lib/${PROJECT_NAME})
install(TARGETS wall_hug_critic
  ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include/)
install(DIRECTORY params/ DESTINATION share/${PROJECT_NAME}/params)
install(DIRECTORY behavior_trees/ DESTINATION share/${PROJECT_NAME}/behavior_trees)
install(DIRECTORY launch/ DESTINATION share/${PROJECT_NAME}/launch)
install(FILES wall_hug_critic.xml DESTINATION share/${PROJECT_NAME})

ament_export_include_directories(include)
ament_export_dependencies(rclcpp pluginlib dwb_core)
ament_package()
