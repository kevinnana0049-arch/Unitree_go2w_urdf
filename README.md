# Go2W Robot Simulation (ROS 2 Humble)

This repository contains the description and simulation packages for the **go2w** robot. Follow the instructions below to build the workspace and launch the simulation in Gazebo or Rviz.

---

## 🛠️ Installation & Building

Ensure you have **ROS 2 Humble** installed on your system. To clean previous build artifacts and compile the workspace, run the following commands:

```bash
# Navigate to your ROS 2 workspace
cd ros2_ws

# Remove old build directories to avoid caching issues
rm -rf install log build

# Build the workspace using colcon
colcon build

# Source the workspace setup script
source install/setup.bash

🚀 Launching the Simulation
1. Physics Simulation (Gazebo)
To launch the robot model inside the Gazebo simulation environment, use:

```bash
ros2 launch go2w_description gazebo.launch.py

2. Visualization (Rviz)
To visualize the robot state, sensor data, and transformations in Rviz, use:

```bash
ros2 launch go2w_description go2w_rviz.display.py
