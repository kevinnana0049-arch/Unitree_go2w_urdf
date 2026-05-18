import os
import xacro

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    TimerAction,
    AppendEnvironmentVariable,
    DeclareLaunchArgument,
    RegisterEventHandler,
    ExecuteProcess,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.event_handlers import OnProcessExit

from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('go2w_description')

    # ====================== 1. Gazebo model path ======================
    gazebo_model_path = os.path.join(pkg_share, '..')
    set_gazebo_model_path = AppendEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=gazebo_model_path
    )

    # ====================== 2. Parse xacro ======================
    urdf_model_path = os.path.join(
        pkg_share,
        'urdf',
        'go2w_description.urdf.xacro'
    )

    robot_description_config = xacro.process_file(urdf_model_path).toxml()

    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation clock'
    )
    use_sim_time = LaunchConfiguration('use_sim_time')

    # ====================== 3. robot_state_publisher ======================
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_config,
            'use_sim_time': use_sim_time,
        }]
    )

    # ====================== 4. Start Gazebo, do NOT pause ======================
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ),
        launch_arguments={
            'verbose': 'true',
            'use_sim_time': 'true',
            'pause': 'false',
        }.items()
    )

    # ====================== 5. Spawn robot ======================
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'go2w_robot',
            '-z', '0.02',
        ],
        output='screen',
    )

    delayed_spawn = TimerAction(
        period=3.0,
        actions=[spawn_entity]
    )

    # ====================== 6. Spawn all controllers as one group ======================
    # 关键修改：
    # 1. 一次性启动 joint_state_broadcaster、leg_controller、wheel_controller
    # 2. 使用 --activate-as-group
    # 3. 把 switch timeout 拉长到 60 秒
    load_all_controllers = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'joint_state_broadcaster',
            'leg_controller',
            'wheel_controller',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '60',
            '--switch-timeout', '60',
            '--service-call-timeout', '60',
            '--activate-as-group',
        ],
        output='screen',
    )

    # 机器人生成完成后，稍等 Gazebo 插件完成 controller_manager 初始化，再启动控制器
    load_controllers_after_spawn = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_entity,
            on_exit=[
                TimerAction(
                    period=3.0,
                    actions=[load_all_controllers]
                )
            ]
        )
    )

    # ====================== 7. Send initial commands ======================
    send_stand_command = ExecuteProcess(
        cmd=[
            'ros2',
            'topic',
            'pub',
            '--once',
            '/leg_controller/commands',
            'std_msgs/msg/Float64MultiArray',
            '{data: [0.0, 0.8, -1.5, 0.0, 0.8, 1.5, 0.0, 0.8, -1.5, 0.0, 0.8, 1.5]}',
        ],
        output='screen',
    )

    send_zero_wheel_command = ExecuteProcess(
        cmd=[
            'ros2',
            'topic',
            'pub',
            '--once',
            '/wheel_controller/commands',
            'std_msgs/msg/Float64MultiArray',
            '{data: [0.0, 0.0, 0.0, 0.0]}',
        ],
        output='screen',
    )

    send_commands_after_controllers_loaded = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=load_all_controllers,
            on_exit=[
                TimerAction(
                    period=1.0,
                    actions=[
                        send_stand_command,
                        send_zero_wheel_command,
                    ]
                )
            ]
        )
    )

    return LaunchDescription([
        set_gazebo_model_path,
        use_sim_time_arg,

        gazebo,
        robot_state_publisher_node,
        delayed_spawn,

        load_controllers_after_spawn,
        send_commands_after_controllers_loaded,
    ])
