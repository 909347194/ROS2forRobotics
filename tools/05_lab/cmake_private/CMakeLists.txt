# 对照变体：把 include 路径写成 PRIVATE，下游 app 找不到 laser.h
# 编译实测报错：app/main.cpp:3:10: fatal error: laser.h: No such file or directory
cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)

# 1) 把 laser.cpp 编成静态库 target
add_library(laser src/laser.cpp)

# 2) 头文件目录：PUBLIC = 编译 laser 需要，链接 laser 的下游也需要
target_include_directories(laser PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)

# 3) 可执行 target，链接 laser
add_executable(app app/main.cpp)
target_link_libraries(app PRIVATE laser)
