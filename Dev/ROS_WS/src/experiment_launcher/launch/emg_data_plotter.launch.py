import launch
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess, TimerAction, EmitEvent, DeclareLaunchArgument, LogInfo, OpaqueFunction
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
import sys

from ament_index_python.packages import get_package_share_directory
import os
import datetime

# Corrected Launch command syntax:
# ros2 launch experiment_launcher data_collector.launch.py bag_name:=abdullah experiment_duration:=50.0

def generate_launch_description():

    experiment_duration = LaunchConfiguration('experiment_duration')
    config = os.path.join(
        get_package_share_directory('emg_force_py_pkg'),
        'config',
        'angle_trajectory_params.yaml'
    )

    # Function to create timestamped bag name dynamically evaluated at runtime
    def launch_setup(context, *args, **kwargs):
        # 1. FIXED: Correctly matching the declared launch argument name
        bag_name_value = LaunchConfiguration('bag_name').perform(context)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        full_bag_name = f"{bag_name_value}_{timestamp}"
        
        # Resolve target path cleanly relative to current execution context
        bag_output_path = PathJoinSubstitution(['bags', full_bag_name]).perform(context)

        return [
            LogInfo(msg=f"Recording Rosbag to target folder: {bag_output_path}"),
            ExecuteProcess(
                cmd=[
                    'ros2', 'bag', 'record',
                    '-o', bag_output_path,
                    '/emg_data',
                    '/force_angle_data'
                ],
                output='screen',
                # Ensure the background recording task stops immediately when launch signals an exit
                on_exit=[] 
            )
        ]

    return LaunchDescription([

        DeclareLaunchArgument(
            'experiment_duration',
            default_value='30.0', # Swapped to float string matching standard period representations
            description='Duration in seconds for the experiment'
        ),

        # 2. FIXED: Aligned parameter string with your OpaqueFunction internal target
        DeclareLaunchArgument(
            'bag_name', 
            default_value='ExperimentRecording',
            description='Base name for the rosbag directory structure'
        ),

        # EMG Sensor Node
        Node(
            package='emg_force_py_pkg',
            executable='emg_publisher',
            name='emg_publisher',  # Unique node name
            output='screen',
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

        # Node(
        #     package='emg_force_py_pkg',
        #     executable='gui_emg_plotter',  
        #     name='gui_mmg_16ch_plotter',
        #     output='screen'
        # ),

        # Evaluates the configuration space dynamically to map your timestamp safely
        OpaqueFunction(function=launch_setup),

        # Auto-terminator block
        TimerAction(
            period=LaunchConfiguration('experiment_duration'), # Simplified namespaces since imported
            actions=[
                LogInfo(msg="Experiment duration reached. Cleaning up and exiting launch safely..."),
                EmitEvent(event=Shutdown(reason='Experiment duration reached'))
            ]
        )
    ])