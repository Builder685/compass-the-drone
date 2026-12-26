import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    params = os.path.join(
        get_package_share_directory("drone_plan"), "config", "nav2_params.yaml"
    )

    return LaunchDescription([
        # global costmap and path planner
        Node(
            package='nav2_planner',
            executable='planner_server',
            output='screen',
            parameters=[params]
        ),

        # turns on nodes from Nav2 package
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_planner',
            output='screen',
            parameters=[{'autostart': True},
                        {'node_names': ['planner_server']
            }],
        ),
    ])
