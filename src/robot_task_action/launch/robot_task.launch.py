from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    """Launch action server and client with configurable parameters."""

    # Declare launch arguments — these can be overridden from CLI
    target_count_arg = DeclareLaunchArgument(
        'target_count',
        default_value='5',
        description='The number the robot will count to'
    )

    countdown_speed_arg = DeclareLaunchArgument(
        'countdown_speed',
        default_value='1.0',
        description='Seconds between each count (lower = faster)'
    )

    action_server_node = Node(
        package='robot_task_action',
        executable='action_server',
        name='robot_task_server',
        output='screen',
        emulate_tty=True,
        parameters=[{
            'countdown_speed': LaunchConfiguration('countdown_speed')
        }]
    )

    action_client_node = Node(
        package='robot_task_action',
        executable='action_client',
        name='robot_task_client',
        output='screen',
        emulate_tty=True,
        parameters=[{
            'target_count': LaunchConfiguration('target_count')
        }]
    )

    return LaunchDescription([
        target_count_arg,
        countdown_speed_arg,
        action_server_node,
        action_client_node,
    ])
