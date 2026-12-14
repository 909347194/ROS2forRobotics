cmake_minimum_required(VERSION 3.16)
project(laserlib VERSION 1.0.0 LANGUAGES CXX)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_compile_options(-Wall -Wextra -O2)

add_library(laserlib STATIC src/stats.cpp)
add_library(laserlib::laserlib ALIAS laserlib)
target_include_directories(laserlib PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)

# 三件套：装库、装头文件、装导出表
install(TARGETS laserlib EXPORT laserlibTargets
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(EXPORT laserlibTargets
  FILE laserlibTargets.cmake
  NAMESPACE laserlib::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laserlib)

configure_package_config_file(cmake/laserlibConfig.cmake.in
  ${CMAKE_CURRENT_BINARY_DIR}/laserlibConfig.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laserlib)
write_basic_package_version_file(
  ${CMAKE_CURRENT_BINARY_DIR}/laserlibConfigVersion.cmake
  VERSION ${PROJECT_VERSION}
  COMPATIBILITY SameMajorVersion)

install(FILES
  ${CMAKE_CURRENT_BINARY_DIR}/laserlibConfig.cmake
  ${CMAKE_CURRENT_BINARY_DIR}/laserlibConfigVersion.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/laserlib)
