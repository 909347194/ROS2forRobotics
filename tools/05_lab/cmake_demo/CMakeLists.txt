cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)

# 1) 把 laser.cpp 编成静态库 target
add_library(laser src/laser.cpp)

# 2) 头文件目录：PUBLIC = 编译 laser 需要，链接 laser 的下游也需要
target_include_directories(laser PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

# 3) 可执行 target，链接 laser
add_executable(app app/main.cpp)
target_link_libraries(app PRIVATE laser)
