cmake_minimum_required(VERSION 3.16)
project(p1_scan_stats LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_compile_options(-Wall -Wextra -O2 -g)

# 统计逻辑单独成一个库：P4 会把它换个地方再装一次，这里先只给本工程用
add_library(scan_core STATIC
  src/laser_scan.cpp)
target_include_directories(scan_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

add_executable(scan_stats src/main.cpp)
target_link_libraries(scan_stats PRIVATE scan_core)
