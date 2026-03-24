cmake_minimum_required(VERSION 3.8)
project(robot_action_interfaces)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Tell ROS2 to generate code from our action file
rosidl_generate_interfaces(${PROJECT_NAME}
  "action/RobotTask.action"
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
