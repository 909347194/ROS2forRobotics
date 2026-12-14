cmake_minimum_required(VERSION 3.16)
project(laser_stats_ros)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_options(-Wall -Wextra -O2)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(laserlib REQUIRED)          # 来自上一节装的激光库

# 1) 自定义消息：LaserStats.msg -> C++ 头文件 laser_stats_ros/msg/laser_stats.hpp
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/LaserStats.msg"
  DEPENDENCIES std_msgs
)

# 2) 节点：订阅 /scan，调 laserlib 算，发布 /scan_stats
add_executable(laser_stats_node src/laser_stats_node.cpp)
ament_target_dependencies(laser_stats_node rclcpp sensor_msgs std_msgs)
rosidl_get_typesupport_target(cpp_typesupport_target ${PROJECT_NAME} rosidl_typesupport_cpp)
target_link_libraries(laser_stats_node laserlib::laserlib ${cpp_typesupport_target})

install(TARGETS laser_stats_node DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_stats test/test_stats.cpp)
  target_link_libraries(test_stats laserlib::laserlib)
endif()

ament_package()
