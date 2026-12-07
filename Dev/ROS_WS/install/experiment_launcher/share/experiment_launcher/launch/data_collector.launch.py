from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess, TimerAction, EmitEvent, DeclareLaunchArgument
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.actions import OpaqueFunction

from ament_index_python.packages import get_package_share_directory
import os
import datetime

# Launch command:
# ros2 launch experiment_launcher data_collector.launch.py bag_name:=abdullah experiment_duration:=50.0

def generate_launch_description():

    experiment_duration = LaunchConfiguration('experiment_duration')
    bag_name = LaunchConfiguration('bag_name')

    config = os.path.join(
        get_package_share_directory('emg_force_py_pkg'),
        'config',
        'angle_trajectory_params.yaml'
    )

    # Function to create timestamped bag name
    def launch_setup(context, *args, **kwargs):
        bag_name_value = LaunchConfiguration('bag_name').perform(context)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        full_bag_name = f"{bag_name_value}_{timestamp}"

        return [
            ExecuteProcess(
            cmd=[
                'ros2', 'bag', 'record',
                '-o', PathJoinSubstitution(['bags', full_bag_name]),
                '/emg_data',
                '/force_angle_data'
            ],
            output='screen'
            )
        ]

    return LaunchDescription([

        DeclareLaunchArgument(
            'experiment_duration',
            default_value='30',
            description='Duration in seconds for the experiment'
        ),

        DeclareLaunchArgument(
            'bag',
            default_value='ExperimentRecording',
            description='Base name for the rosbag'
        ),

        Node(

            package='emg_force_py_pkg',
            executable='emg_publisher',
            output='screen'
        ),

        # Node(
        #     package='emg_force_py_pkg',
        #     executable='gui_emg_plotter',
        #     output='screen'
        # ),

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
        ),

        # Launch bag recorder with timestamped name
        OpaqueFunction(function=launch_setup),

        TimerAction(
            period=experiment_duration,
            actions=[
                EmitEvent(event=Shutdown(reason='Experiment duration reached'))
            ]
        )
    ])