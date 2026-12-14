cmake_minimum_required(VERSION 3.16)
project(scan_report LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_options(-Wall -Wextra -O2)

# 一行 find_package：头文件路径、库路径、编译选项全从 laserlibConfig.cmake 里来
find_package(laserlib 1.0 REQUIRED)

add_executable(scan_report src/report_main.cpp)
target_link_libraries(scan_report PRIVATE laserlib::laserlib)
