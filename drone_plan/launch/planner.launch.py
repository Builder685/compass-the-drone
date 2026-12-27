import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction


def generate_launch_description():
    params = os.path.join(
        get_package_share_directory("drone_plan"), "config", "nav2_params.yaml"
    )

    # stock tree from nav2_bt_navigator package
    tree = os.path.join(
        get_package_share_directory("nav2_bt_navigator"),
        "behavior_trees",
        "navigate_w_replanning_time.xml",
    )

    return LaunchDescription([
        # global costmap and path plan
        Node(
            package='nav2_planner',
            executable='planner_server',
            output='screen',
            parameters=[params]
        ),

        # local costmap and velocity commands
        Node(
            package='nav2_controller',
            executable='controller_server',
            output='screen',
            parameters=[params]
        ),

        # sanity check vel_cmd -> safe_vel_cmd
        Node(
            package='nav2_collision_monitor',
            executable='collision_monitor',
            output='screen',
            parameters=[params]
        ),

        # safe_vel_cmd -> mavros
        Node(
            package='drone_bridge',
            executable='velocity_bridge',
            output='screen',
        ),

        # manages planner_server and controller_server
        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            output='screen',
            parameters=[
                params,
                {'default_nav_to_pose_bt_xml': tree}
            ]
        ),

        # turns on nodes from Nav2 package
        TimerAction(period=3.0, actions=[
            Node(
                package='nav2_lifecycle_manager',
                executable='lifecycle_manager',
                name='lifecycle_manager_planner',
                output='screen',
                parameters=[{'autostart': True},
                            {'node_names': ['planner_server', 'controller_server', 'collision_monitor', 'bt_navigator'],
                }],
            ),
        ])
    ])
