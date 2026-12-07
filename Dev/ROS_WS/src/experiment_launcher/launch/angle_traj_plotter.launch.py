from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('emg_force_py_pkg'),
        'config',
        'angle_trajectory_params.yaml'
    )
    return LaunchDescription([
        Node(
            package='emg_force_py_pkg',
            executable='force_publisher',
            output='screen'
        ),
        Node(
            package='emg_force_py_pkg',
            executable='gui_angle_tracking_plotter',
            name='gui_angle_tracking_plotter',
            output='screen',
            parameters=[config]
        )
    ])