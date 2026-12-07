from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='emg_force_py_pkg',
            executable='emg_publisher',
            output='screen'
        ),
        Node(
            package='emg_force_py_pkg',
            executable='force_publisher',
            output='screen'
        ),
        Node(
            package='emg_force_py_pkg',
            executable='gui_force_plotter',
            output='screen'
        ),
        Node(
            package='emg_force_py_pkg',
            executable='gui_emg_plotter',
            output='screen'
        )
    ])