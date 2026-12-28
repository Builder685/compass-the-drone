# Compass the Drone
## A Fully Autonomous Indoor Multirotor UAV
<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/compass_demo_spedup.gif"/>

Compass is a fully autonomous quadcopter built to navigate around obstacles in GPS-denied environments. Given a goal position, Compass can simultaneously map its environment, localize itself within said environment, and plan a path to the goal while avoiding all obstacles, all in real time. I've personally always been fascinated with ground robots doing 2D SLAM but I've never seen a drone do it.

## Design Architecture
Compass utilizes 2D Simultaneous Localization and Mapping (SLAM) to navigate its environment. Having the ability to move in 3 dimensions, it is limited to only acknowledging the horizontal plane, and therefore can only operate where obstacles such as walls and furniture are vertically consistent. SLAM is also used to help stabilize the drone by sending the flight controller its horizontal position and yaw orientation. With its current configuration, I suggest using [Foxglove](https://foxglove.dev/download) to view the SLAM map, the costmap, the planned path, and to set goal points.

### Software

i. A small file tree explaining the purpose of each directory and where certain files are. This ROS stack runs on the Raspberry Pi 5.

```text
ros_ws/                                           # ROS workspace
├── src/                                          # src → compass-the-drone
│   ├── drone_bridge/                             # sends SLAM position estimates and Nav2 velocity commands
│   │   └── drone_bridge/
│   │       ├── pose_publisher.py
│   │       └── velocity_bridge.py
│   ├── drone_bringup/                            # starts the LiDAR, odometry, SLAM, Foxglove, and MAVROS
│   │   ├── config/
│   │   │   └── mapper_params_online_async.yaml
│   │   └── launch/
│   │       └── bringup.launch.py
│   ├── drone_plan/                               # Nav2 path planning, obstacle avoidance, and velocity commands
│   │   ├── config/
│   │   │   └── nav2_params.yaml
│   │   └── launch/
│   │       └── planner.launch.py
│   ├── rf2o_laser_odometry/
│   ├── sllidar_ros2/
│   ├── .gitignore
│   ├── LICENSE
│   └── README.md
├── build/
├── install/
└── log/
```

ii. This is a diagram showcasing how LiDAR scans are used to help the flight controller stabilize by providing horizontal positioning along with yaw orientation. SLAM is not only for path planning and obstacle avoidance but also for pose estimation.

<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/pose_diagram_light.png"/>


iii. This is a diagram showcasing how a simple "click" on the map turns into commands controlling the drone. In this case, Foxglove is used to generate the target positions that go into `/goal_poses`. With the target position, the `planner_server` generates a path to the goal, the `controller_server` calculates the velocity commands that follow said path, the `collision_monitor` checks if the velocity commands are safe, and the `velocity_bridge` translates those commands to something the flight controller understands.

<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/planning_diagram_light.png"/>

### Hardware
A small diagram showcasing the more relevant parts of the drone. The Raspberry Pi 5 is mainly responsible for giving out commands for the flight controller to follow. On the other hand, the Pixhawk flight controller is mainly responsible for maintaining stability and controlling actuators.

<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/hardware_diagram.png" />
Compass uses an optical flow sensor and a downward-facing ToF sensor for basic positioning. Since optical flow can only indirectly estimate horizontal position by integrating velocity, it tends to accumulate errors and drift. Therefore, SLAM is needed to directly calculate horizontal position and mitigate this drifting tendency. Combined, the optical flow sensor, ToF sensor, and SLAM successfully keeps the UAV in position but as time goes on, the SLAM map degrades due to small but continuous vibrations and changes in pitch/roll.

## Notes
Manually setting the EKF/Estimator Origin in QGroundControl or Mission Planner is required for stable flight. Certain flight modes such as Return to Launch (RTL) cannot function without the EKF/Estimator Origin. Additionally, I have found that flight is much less stable without a set EKF/Estimator Origin. 

## Acknowledgements
I used [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) combined with [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry) for mapping and localization, [Nav2](https://github.com/ros-navigation/navigation2) for obstacle avoidance and path planning, as well as the [SLAMTEC LiDAR driver](https://github.com/Slamtec/sllidar_ros2).
