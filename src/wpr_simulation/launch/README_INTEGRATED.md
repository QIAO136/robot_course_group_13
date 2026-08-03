# Integrated Navigation + Grasping Launch File

## Overview

This document describes the integrated launch file `navigation_grasping_integrated.launch` that combines **navigation** and **grasping** functionality in a single simulation environment.

## What This Launch File Does

This launch file starts a complete home service robot simulation with:

1. **Gazebo Simulation Environment**
   - Multi-room home environment (`robocup_home.world`)
   - Living room furniture (bed, sofa, tea table, bookshelf)
   - Kitchen area with table and graspable objects (red/green bottles)
   - Dining area with 4 tables and 4 chairs
   - Storage cabinets

2. **Robot Platform**
   - WPB Home robot with 5-DOF manipulator arm (`wpb_home_mani.model`)
   - RPLidar A2 laser scanner (360°, 0.24-6.0m range)
   - Kinect v2 depth camera (for 3D object detection)
   - IMU sensor

3. **Full Navigation Stack**
   - Map Server (loads pre-built map)
   - AMCL localization (adaptive Monte Carlo localization)
   - move_base with WpbhLocalPlanner (custom local planner for omnidirectional base)
   - Waypoint Manager and Navigation Server (waterplus_map_tools)

4. **Full Grasping Stack**
   - Manipulator joint controllers (6 controllers for 5 active joints)
   - Grasp action server
   - 3D object detection using point cloud (PCL)
   - Grasp action client

5. **Visualization**
   - RViz with map_tool configuration

## Prerequisites

### 1. Catkin Workspace Setup

Ensure you have the following repositories in your catkin workspace:

```bash
cd ~/catkin_ws/src
git clone https://github.com/6-robot/wpr_simulation.git
git clone https://github.com/6-robot/wpb_home.git
git clone https://github.com/6-robot/waterplus_map_tools.git
cd ..
```

### 2. Install Dependencies

```bash
# Install wpr_simulation dependencies
cd src/wpr_simulation/scripts
chmod +x install_for_noetic.sh
./install_for_noetic.sh

# Install wpb_home dependencies
cd ../../wpb_home/wpb_home_bringup/scripts
chmod +x install_for_noetic.sh
./install_for_noetic.sh

# Install waterplus_map_tools dependencies
cd ../../waterplus_map_tools/scripts
chmod +x install_for_noetic.sh
./install_for_noetic.sh
```

### 3. Build the Workspace

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

### 4. Prepare the Map

**IMPORTANT**: You need a map file for navigation. You have two options:

#### Option A: Use the existing map (if available)

The map file is located at:
```
src/wpr_simulation/maps/map.yaml
src/wpr_simulation/maps/map.pgm
```

#### Option B: Build your own map using SLAM

```bash
# Terminal 1: Start Gazebo with gmapping
roslaunch wpr_simulation wpb_gmapping.launch

# In Gazebo: Use keyboard teleop to drive the robot around
rosrun teleop_twist_keyboard teleop_key.py

# After exploring the entire environment, save the map
rosrun map_server map_saver -f ~/catkin_ws/src/wpr_simulation/maps/map

# Copy the generated files to the correct location
cp map.yaml ~/catkin_ws/src/wpr_simulation/maps/map.yaml
cp map.pgm ~/catkin_ws/src/wpr_simulation/maps/map.pgm
```

## Usage

### Start the Integrated Simulation

```bash
source ~/catkin_ws/devel/setup.bash
roslaunch wpr_simulation navigation_grasping_integrated.launch
```

This will start:
- Gazebo with the full home environment
- Robot with manipulator arm
- Navigation stack (AMCL + move_base)
- Grasping functionality (grab_server + 3D detection)
- RViz for visualization

### Test Navigation

1. In RViz, use the 2D Nav Goal tool to send navigation goals
2. The robot will plan a path and navigate to the goal using the WpbhLocalPlanner

### Test Waypoint Navigation

```bash
# In a new terminal
rostopic pub /waterplus/navi_waypoint std_msgs/String "data: 'kitchen'"
```

### Test Grasping

1. Navigate the robot to the kitchen table (where the bottles are located)
2. Start the grasp client:

```bash
# In a new terminal
rosrun wpb_home_python grab_node.py
```

Or use the action interface:

```bash
# Send a grasp command
rostopic pub /wpb_home/behavior std_msgs/String "data: 'start grab'"
```

### Monitor Topics

```bash
# Check navigation status
rostopic echo /move_base/status

# Check grasp results
rostopic echo /wpb_home/grab_result

# Check 3D object detection
rostopic echo /wpb_home/objects_3d

# Check waypoint navigation
rostopic echo /waterplus/navi_result
```

## Architecture

### TF Tree Structure

```
map (AMCL)
└── odom (Gazebo plugin: libwpr_plugin.so)
    └── base_footprint
        └── base_link
            ├── body_link
            │   ├── base_top_link
            │   ├── body_back_link
            │   └── head_link
            │       ├── laser
            │       └── kinect2_dock
            │           └── kinect2_head_frame
            │               ├── kinect2_ir_optical_frame
            │               ├── kinect2_camera_frame
            │               └── kinect2_rgb_optical_frame
            └── mani_lift (prismatic joint)
                └── mani_elbow
                    └── mani_forearm (revolute joint)
                        ├── mani_left_finger
                        │   └── mani_left_finger_tip
                        └── mani_right_finger
                            └── mani_right_finger_tip
```

### Key Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/cmd_vel` | `geometry_msgs/Twist` | Base velocity command |
| `/scan` | `sensor_msgs/LaserScan` | Laser scan data (360 points) |
| `/kinect2/sd/points` | `sensor_msgs/PointCloud2` | Kinect depth point cloud |
| `/odom` | `nav_msgs/Odometry` | Odometry from Gazebo |
| `/move_base/goal` | `move_base_msgs/MoveBaseActionGoal` | Navigation goal |
| `/wpb_home/behavior` | `std_msgs/String` | Behavior command (e.g., "start grab") |
| `/wpb_home/grab_result` | `std_msgs/String` | Grasp result feedback |
| `/waterplus/navi_waypoint` | `std_msgs/String` | Waypoint navigation command |
| `/waterplus/navi_result` | `std_msgs/String` | Waypoint navigation result |

### Key Services

| Service | Type | Description |
|---------|------|-------------|
| `/controller_manager/list_controllers` | `controller_manager_msgs/ListControllers` | List joint controllers |
| `/wpb_home/grab` | `wpb_home_behaviors/Grab` | Grasp service |

## Customization

### Modifying the World Layout

Edit the spawn_model nodes in the launch file to change object positions:

```xml
<!-- Example: Move the kitchen table -->
<node name="kitchen_table" pkg="gazebo_ros" type="spawn_model" 
      args="-file $(find wpr_simulation)/models/table.model 
            -x <new_x> -y <new_y> -z 0 -Y 1.57 -urdf -model kitchen_table" />
```

### Adding New Graspable Objects

```xml
<!-- Spawn a new object at position (x, y, z) -->
<node name="my_object" pkg="gazebo_ros" type="spawn_model" 
      args="-file $(find wpr_simulation)/models/<model>.model 
            -x <x> -y <y> -z <z> -Y <rotation> -urdf -model my_object" />
```

### Changing Navigation Parameters

Edit the navigation parameters in the launch file or modify the YAML files:

- Costmap parameters: `wpb_home_tutorials/nav_lidar/costmap_common_params.yaml`
- Global costmap: `wpb_home_tutorials/nav_lidar/global_costmap_params.yaml`
- Local costmap: `wpb_home_tutorials/nav_lidar/local_costmap_params.yaml`
- Local planner: `wpb_home_tutorials/nav_lidar/local_planner_params.yaml`

## Troubleshooting

### Map Not Found

**Error**: `Map_server could not open file`

**Solution**: Ensure the map file exists at `src/wpr_simulation/maps/map.yaml` and the image path in the YAML is correct.

### TF Tree Errors

**Error**: `Lookup would require extrapolation into the future`

**Solution**: Ensure all nodes are using `use_sim_time:=true`. Check that there's only one `robot_state_publisher` running.

### Controllers Not Starting

**Error**: `Controller spawner failed`

**Solution**: Check that the controller configuration file exists at `src/wpr_simulation/config/wpb_home_control.yaml`.

### No Point Cloud Data

**Error**: No data on `/kinect2/sd/points`

**Solution**: Ensure the Kinect sensor is properly configured in the Gazebo model. Check Gazebo plugin loading.

### Grasp Fails

**Error**: Grasp action returns failure

**Solution**: 
1. Ensure the robot is close enough to the table (within 0.5m)
2. Check that the object is detected by `wpb_home_objects_3d`
3. Verify joint controllers are running: `rosservice call /controller_manager/list_controllers`

## Comparison with Other Launch Files

| Launch File | Navigation | Grasping | World | Robot | Use Case |
|-------------|:----------:|:--------:|-------|-------|----------|
| `wpb_scene_1.launch` | ✓ | ✓ | robocup_home | wpb_home_mani | **Official integrated (this is based on it)** |
| `wpb_navigation.launch` | ✓ | ✗ | robocup_home | wpb_home (no arm) | Navigation only |
| `wpb_table.launch` | ✗ | ✓ | simple | wpb_home_mani | Grasping only |
| `navigation_grasping_integrated.launch` | ✓ | ✓ | robocup_home | wpb_home_mani | **Custom integrated with improvements** |

## Key Improvements in This Integrated Launch File

1. **Better organization**: Clear section comments for each functional block
2. **Consistent robot description**: Uses `wpb_home_bringup/urdf/wpb_home_mani.urdf` for RViz TF
3. **Proper controller namespace**: Controllers loaded in `/wpb_home` namespace
4. **Single robot_state_publisher**: Avoids TF conflicts
5. **Comprehensive documentation**: This README with troubleshooting guide

## References

- [wpr_simulation GitHub](https://github.com/6-robot/wpr_simulation)
- [wpb_home GitHub](https://github.com/6-robot/wpb_home)
- [waterplus_map_tools GitHub](https://github.com/6-robot/waterplus_map_tools)
- Original launch file: `wpb_scene_1.launch`

## Author

Created by integrating and improving upon the official `wpb_scene_1.launch` from wpr_simulation.