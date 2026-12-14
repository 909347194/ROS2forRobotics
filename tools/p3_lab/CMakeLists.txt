cmake_minimum_required(VERSION 3.16)
project(p3_astar LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
add_compile_options(-Wall -Wextra -O2 -g)

# 拆库：grid_core 是「地图 + 搜索」，astar 只是命令行外壳
add_library(grid_core STATIC
  src/grid.cpp
  src/astar.cpp)
target_include_directories(grid_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

add_executable(astar src/main.cpp)
target_link_libraries(astar PRIVATE grid_core)
