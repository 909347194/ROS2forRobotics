cmake_minimum_required(VERSION 3.16)
project(p2_odom_tool LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
add_compile_options(-Wall -Wextra -O2 -g)

add_library(odom_core STATIC
  src/pose.cpp
  src/filter.cpp
  src/csv.cpp
  src/odom.cpp)
target_include_directories(odom_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

add_executable(odom_tool src/main.cpp)
target_link_libraries(odom_tool PRIVATE odom_core)
