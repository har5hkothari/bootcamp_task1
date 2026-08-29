# Autonomous TurtleBot3 Navigation in Custom Gazebo World (ROS 2 Humble)

This workspace contains a complete autonomous robotics simulation pipeline in ROS 2 Humble. It features a custom Gazebo world with obstacle enclosures, TurtleBot3 Burger simulation, real-time SLAM mapping using `slam_toolbox`, and autonomous path planning with obstacle avoidance using `Nav2`—all orchestrated from a **single unified launch file**.

---

## 📁 Workspace Architecture

```
task1_ws/
├── build/
├── install/
├── log/
├── README.md
└── src/
    └── simulation/
        ├── CMakeLists.txt
        ├── package.xml
        ├── launch/
        │   └── gazebo.launch.py       # Single unified launch file (Gazebo + TB3 + SLAM + Nav2 + RViz)
        └── worlds/
            └── my_world.world         # Custom SDF world with boundary walls and obstacles
```

---

## 🛠️ Prerequisites & Installation

### 1. Install ROS 2 Humble (Desktop Full)
Ensure you are running **Ubuntu 22.04 LTS** with **ROS 2 Humble**.

```bash
sudo apt update && sudo apt install -y locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
```

### 2. Install Gazebo & Gazebo ROS Packages
```bash
sudo apt update
sudo apt install -y \
  gazebo \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-gazebo-plugins \
  ros-humble-gazebo-ros
```

### 3. Install TurtleBot3 & Dependencies
Install the TurtleBot3 simulation packages, descriptions, and messages:
```bash
sudo apt install -y \
  ros-humble-turtlebot3 \
  ros-humble-turtlebot3-msgs \
  ros-humble-turtlebot3-gazebo \
  ros-humble-turtlebot3-navigation2 \
  ros-humble-turtlebot3-description \
  ros-humble-dynamixel-sdk
```

### 4. Install SLAM & Nav2 Packages
```bash
sudo apt install -y \
  ros-humble-slam-toolbox \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup
```

---

## ⚙️ Building the Workspace

1. Open a terminal and navigate to the workspace root:
   ```bash
   cd ~/task1_ws
   ```

2. Build the `simulation` package using `colcon`:
   ```bash
   colcon build --packages-select simulation
   ```

3. Source the workspace overlay:
   ```bash
   source /opt/ros/humble/setup.bash
   source install/setup.bash
   ```

---

## 🚀 Running the Simulation

A single launch command brings up the entire system (Gazebo world, TurtleBot3 Burger, SLAM Toolbox, Nav2, and RViz2):

```bash
# 1. Clean any leftover Gazebo background processes (if re-launching)
killall -9 gzserver gzclient rviz2 2>/dev/null || true

# 2. Unset Snap environment variables (prevents Snap GLIBC library conflicts)
unset GTK_PATH GIO_MODULE_DIR GSETTINGS_SCHEMA_DIR GDK_PIXBUF_MODULEDIR GDK_PIXBUF_MODULE_FILE GTK_IM_MODULE_FILE LOCPATH

# 3. Source environment and set robot model
source /opt/ros/humble/setup.bash
source install/setup.bash
export TURTLEBOT3_MODEL=burger

# 4. Launch everything
ros2 launch simulation gazebo.launch.py
```

### Custom Launch Arguments:
You can customize the robot's initial spawn coordinates directly from the CLI:
```bash
ros2 launch simulation gazebo.launch.py x_pose:=1.0 y_pose:=1.0
```

---

## 🎯 How to Navigate the Bot in RViz

1. Once the launch command runs, **Gazebo** and **RViz** will open automatically.
2. Wait **5–10 seconds** for Gazebo physics to start and for the Nav2 lifecycle manager to transition all navigation servers to `[active]`.
3. In **RViz**:
   * Observe the live laser scan points and dynamic SLAM occupancy grid map being generated.
   * Click the **`Nav2 Goal`** (or *2D Goal Pose*) tool located in the top menu bar.
   * **Click and drag** an arrow anywhere on the free space in the map to specify the target destination and final orientation.
4. **Watch the Robot Move**:
   * Nav2 will calculate a global path avoiding the custom walls and obstacles.
   * The TurtleBot3 Burger will autonomously navigate along the path in Gazebo.
   * SLAM Toolbox will continuously expand and update the map as the robot discovers new regions.

---

## 🔧 Technical Details of the Unified Launch File

The launch file [`src/simulation/launch/gazebo.launch.py`](src/simulation/launch/gazebo.launch.py) seamlessly coordinates the following components:

1. **Environment Isolation**: Cleans Snap-related environment variables and points `GAZEBO_MODEL_PATH` to TurtleBot3 mesh assets.
2. **Simulation Layer**: Starts `gzserver` and `gzclient` with `my_world.world`.
3. **Robot State & Spawner**: Runs `robot_state_publisher` and `spawn_entity.py` to spawn the TurtleBot3 Burger model.
4. **Live SLAM & Nav2 Stack**: Executes `nav2_bringup/bringup_launch.py` with `slam:=True`, `use_sim_time:=True`, and TurtleBot3 Humble parameters (`param/humble/burger.yaml`).
5. **Visualization**: Starts `rviz2` pre-loaded with `tb3_navigation2.rviz`.

---

## ❓ Troubleshooting & FAQs

### 1. RViz Fails with Symbol Lookup Error (`libpthread.so.0: undefined symbol`)
* **Cause**: Running inside VS Code / IDE installed via Ubuntu Snap pollutes the terminal with Snap's core20 libraries.
* **Fix**: Ensure you run `unset GTK_PATH GIO_MODULE_DIR GSETTINGS_SCHEMA_DIR GDK_PIXBUF_MODULEDIR GDK_PIXBUF_MODULE_FILE GTK_IM_MODULE_FILE LOCPATH` before launching. The launch file also contains built-in sanitization.

### 2. Gazebo says `Entity [burger] already exists`
* **Cause**: A previous Gazebo simulation was not completely terminated.
* **Fix**: Run `killall -9 gzserver gzclient rviz2 2>/dev/null || true` and relaunch.

### 3. Robot does not move when Goal is sent
* **Check**: Ensure `Navigation: active` (in green) is shown in RViz's bottom-left Navigation panel before sending goals. If it is still configuring, allow a few seconds for Gazebo's `/clock` to synchronize.
