
cmake_minimum_required(VERSION 3.16)
project(vehcfg_runner_cpp LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)

# Generated headers
include_directories(../../generated/cpp/include)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/../third_party)

add_executable(vehcfg_runner src/main.cpp ../../generated/cpp/src/vehicle_config.cpp)
