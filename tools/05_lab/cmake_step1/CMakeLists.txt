# 第一步：不建库，直接把两个 .cpp 编进 app
cmake_minimum_required(VERSION 3.16)
project(laser_demo CXX)

add_executable(app src/laser.cpp app/main.cpp)
target_include_directories(app PRIVATE include)
