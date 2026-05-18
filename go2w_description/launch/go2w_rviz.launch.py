import os
import xacro

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('go2w_description')

    # 修改为新的 xacro 文件
    urdf_model_path = os.path.join(
        pkg_share,
        'urdf',
        'go2w_description.urdf.xacro'
    )

    # 展开 xacro，生成完整 URDF 字符串
    robot_description = xacro.process_file(urdf_model_path).toxml()

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation clock if true'
    )
    use_sim_time = LaunchConfiguration('use_sim_time')

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': robot_description,
                'use_sim_time': use_sim_time,
                'publish_frequency': 50.0,
            }
        ]
    )

    # 只在单独 RViz 查看模型时使用。
    # 如果 Gazebo 已经启动，就不要再启动这个节点。
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
        parameters=[
            {
                'robot_description': robot_description,
                'rate': 30,

                # 让 RViz 打开时接近 Gazebo 站立姿态。
                # joint_state_publisher 支持 zeros.<joint_name> 形式设置初始值；
                # 如果某个关节未设置，默认从 0 开始；若 0 不在关节范围内，则用关节范围中点。
                'zeros.FL_hip_joint': 0.0,
                'zeros.FL_thigh_joint': 0.8,
                'zeros.FL_calf_joint': -1.5,

                'zeros.FR_hip_joint': 0.0,
                'zeros.FR_thigh_joint': 0.8,
                'zeros.FR_calf_joint': 1.5,

                'zeros.RL_hip_joint': 0.0,
                'zeros.RL_thigh_joint': 0.8,
                'zeros.RL_calf_joint': -1.5,

                'zeros.RR_hip_joint': 0.0,
                'zeros.RR_thigh_joint': 0.8,
                'zeros.RR_calf_joint': 1.5,

                'zeros.FL_foot_joint': 0.0,
                'zeros.FR_foot_joint': 0.0,
                'zeros.RL_foot_joint': 0.0,
                'zeros.RR_foot_joint': 0.0,
            }
        ]
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        # 如果你有 rviz 配置文件，可以启用下面这一行
        # arguments=['-d', os.path.join(pkg_share, 'rviz', 'config.rviz')]
    )

    return LaunchDescription([
        use_sim_time_arg,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node,
    ])
