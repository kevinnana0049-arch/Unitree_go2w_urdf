cmake_minimum_required(VERSION 3.8)
project(go2w_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 查找 ament_cmake 基础包
find_package(ament_cmake REQUIRED)

# 安装 文件夹 到 share 目录
# 这样你才能在 launch 文件里使用 get_package_share_directory('go2w_description')
install(
  DIRECTORY
    urdf
    dae
    config
    launch
  DESTINATION share/${PROJECT_NAME}
)

# 自动处理 package.xml 里的依赖
ament_package()