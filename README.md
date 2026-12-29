# Compass the Drone
## A Fully Autonomous Indoor Multirotor UAV
<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/compass_demo_spedup.gif"/>

Compass is a fully autonomous quadcopter built to navigate around obstacles in GPS-denied environments. Given a goal position, Compass can simultaneously map its environment, localize itself within said environment, and plan a path to the goal while avoiding all obstacles, all in real time. I've personally always been fascinated with ground robots doing 2D SLAM but I've never seen a drone do it.

## Design Architecture
Despite having the ability to move in 3 dimensions, due to the limitations of 2D LiDAR SLAM, Compass only operates in an environment where obstacles such as walls and furniture are vertically consistent such that all possible horizontal planes are the same. SLAM is also used to help stabilize the drone by sending the flight controller its horizontal position and yaw orientation.

### Software
```text
ros_ws/                                           # ROS workspace
├── src/                                          # src → compass-the-drone
│   ├── drone_bridge/
│   │   └── drone_bridge/
│   │       ├── pose_publisher.py                 # translates/sends SLAM position estimates
│   │       └── velocity_bridge.py                # translates/sends Nav2 velocity commands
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

### Hardware
<img src="https://github.com/Builder685/compass-the-drone/blob/main/assets/hardware_diagram.png" />
Compass uses an optical flow sensor and a downward-facing ToF sensor for basic positioning. Since optical flow can only indirectly estimate horizontal position by integrating velocity, it tends to accumulate errors and drift. Therefore, SLAM is needed to directly calculate horizontal position and mitigate this drifting tendency. Combined, the optical flow sensor, ToF sensor, and SLAM successfully keeps the UAV in position but as time goes on, the SLAM map degrades due to small but continuous vibrations and changes in pitch/roll.

## Notes
1. Setting the EKF/Estimator Origin in QGroundControl or Mission Planner is required for stable flight. Additionally, certain flight modes such as Return to Launch (RTL) cannot function without the EKF/Estimator Origin.
2. Manually setting the EKF/Estimator Origin through a ground station is a must. I found that setting the EKF/Estimator Origin through MAVROS still leaves the drone unstable.
3. With its current configuration, [Foxglove](https://foxglove.dev/download) is used to view the SLAM map, the costmap, the planned path, and to set goal points.


## Acknowledgements
I used [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox) combined with [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry) for mapping and localization, [Nav2](https://github.com/ros-navigation/navigation2) for obstacle avoidance and path planning, as well as the [SLAMTEC LiDAR driver](https://github.com/Slamtec/sllidar_ros2).
