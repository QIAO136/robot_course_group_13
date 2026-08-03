# How to Run the Integrated Navigation + Grasping Simulation

## Quick Start

### Step 1: Source the Workspace
```bash
source /home/aa/catkin_ws/devel/setup.bash
```

### Step 2: Launch the Integrated Simulation
```bash
roslaunch wpr_simulation navigation_grasping_integrated.launch
```

This single command starts:
- Gazebo simulator with the home environment
- WPB Home robot with manipulator arm
- Navigation stack (AMCL + move_base)
- Grasping functionality (grab_server + 3D detection)
- RViz visualization

---

## Testing the System

### Test 1: Navigation (Move Base)

1. In the RViz window that appears:
   - Click the **"2D Nav Goal"** button in the toolbar (looks like a green arrow)
   - Click and drag on the map to set a navigation goal
   - The robot will plan a path and navigate to the goal

2. Alternative: Use waypoint navigation
   ```bash
   # In a new terminal
   rostopic pub /waterplus/navi_waypoint std_msgs/String "data: 'kitchen'"
   ```

### Test 2: Grasping

1. First, navigate the robot to the kitchen table where the bottles are located:
   - Kitchen table position: (-3.5, 3.7)
   - Red bottle: (-3.3, 3.55)
   - Green bottle: (-3.6, 3.55)

2. In a new terminal, start the grasp client:
   ```bash
   rosrun wpb_home_python grab_node.py
   ```

3. Or send a grasp command directly:
   ```bash
   rostopic pub /wpb_home/behavior std_msgs/String "data: 'start grab'"
   ```

### Test 3: Monitor System Status

```bash
# Check if all nodes are running
rosnode list

# Check navigation status
rostopic echo /move_base/status

# Check grasp results
rostopic echo /wpb_home/grab_result

# Check 3D object detection
rostopic echo /wpb_home/objects_3d

# Check waypoint navigation results
rostopic echo /waterplus/navi_result

# Verify controllers are running
rosservice call /controller_manager/list_controllers
```

### Test 4: Manual Robot Control

```bash
# Keyboard teleop (in a new terminal)
rosrun teleop_twist_keyboard teleop_key.py

# Or use joystick
rosrun joy joy_node
rosrun teleop_twist_joy teleop_node
```

---

## Common Issues and Solutions

### Issue 1: Map Not Found
**Error**: `Map_server could not open file`

**Solution**: The map file is already configured at `src/wpr_simulation/maps/map.yaml` and `map.pgm` exists (4000x4000 pixels). If you still get errors:
```bash
# Verify map files exist
ls -la src/wpr_simulation/maps/

# Should show:
# map.yaml
# map.pgm
```

### Issue 2: Gazebo Doesn't Start
**Solution**: Ensure Gazebo is installed:
```bash
sudo apt-get install gazebo11 gazebo11-ros
```

### Issue 3: Controllers Not Loading
**Error**: `Controller spawner failed`

**Solution**: Check controller config exists:
```bash
ls src/wpr_simulation/config/wpb_home_control.yaml
```

### Issue 4: No Point Cloud Data
**Error**: No data on `/kinect2/sd/points`

**Solution**: This is normal - the Kinect is simulated in Gazebo. Wait a few seconds after launch for the simulation to stabilize.

---

## Complete Workflow Example

Here's a complete test scenario:

```bash
# Terminal 1: Launch the simulation
source /home/aa/catkin_ws/devel/setup.bash
roslaunch wpr_simulation navigation_grasping_integrated.launch

# Wait for Gazebo and RViz to fully load (about 30 seconds)

# Terminal 2: Monitor robot state
rostopic echo /wpb_home/grab_result

# Terminal 3: Send navigation goal via waypoint
rostopic pub /waterplus/navi_waypoint std_msgs/String "data: 'kitchen'" -r 1

# Terminal 4: Start grasp client (after robot reaches kitchen)
rosrun wpb_home_python grab_node.py
```

---

## What You Should See

### In Gazebo:
- Multi-room home environment with furniture
- WPB Home robot with visible manipulator arm
- Red and green bottles on the kitchen table
- Robot starts at position (-6.0, -0.5)

### In RViz:
- Map display with robot position (blue arrow)
- Laser scan data (red points)
- Point cloud from Kinect (if enabled)
- Robot model with arm joints
- Navigation path planning visualization

---

## Stopping the Simulation

Press `Ctrl+C` in the terminal where you launched the simulation.

To also stop any remaining Gazebo processes:
```bash
killall gzserver
killall gzclient
```

---

## Next Steps

1. **Build your own map**: Use `wpb_gmapping.launch` to create a custom map
2. **Add more objects**: Edit the launch file to spawn additional graspable objects
3. **Modify waypoints**: Use RViz with wp_manager to create custom waypoints
4. **Write custom behaviors**: Create nodes that subscribe to navigation and grasp topics

See `README_INTEGRATED.md` for detailed architecture information and customization options.