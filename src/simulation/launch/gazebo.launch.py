import os

# Clean Snap environment variables that cause symbol lookup errors in Qt/RViz
SNAP_VARS_TO_CLEAR = [
    'GTK_PATH',
    'GIO_MODULE_DIR',
    'GSETTINGS_SCHEMA_DIR',
    'GDK_PIXBUF_MODULEDIR',
    'GDK_PIXBUF_MODULE_FILE',
    'GTK_IM_MODULE_FILE',
    'LOCPATH',
]
for var in SNAP_VARS_TO_CLEAR:
    if var in os.environ:
        del os.environ[var]

if 'LD_LIBRARY_PATH' in os.environ:
    cleaned = [p for p in os.environ['LD_LIBRARY_PATH'].split(':') if p and not p.startswith('/snap/')]
    os.environ['LD_LIBRARY_PATH'] = ':'.join(cleaned)

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable, UnsetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # 1. Package directories
    pkg_simulation = get_package_share_directory('simulation')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_turtlebot3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    pkg_nav2_bringup = get_package_share_directory('nav2_bringup')
    pkg_slam_toolbox = get_package_share_directory('slam_toolbox')

    # 2. Launch configurations and arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    x_pose = LaunchConfiguration('x_pose', default='0.0')
    y_pose = LaunchConfiguration('y_pose', default='0.0')

    world_path = os.path.join(pkg_simulation, 'worlds', 'my_world.world')

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    declare_x_pose_cmd = DeclareLaunchArgument(
        'x_pose',
        default_value='0.0',
        description='Initial x position of the robot'
    )

    declare_y_pose_cmd = DeclareLaunchArgument(
        'y_pose',
        default_value='0.0',
        description='Initial y position of the robot'
    )

    # 3. Environment variables for TurtleBot3 & RViz
    set_tb3_model = SetEnvironmentVariable(
        name='TURTLEBOT3_MODEL',
        value='burger'
    )

    # Update Gazebo model path to include TurtleBot3 mesh models
    tb3_models_path = os.path.join(pkg_turtlebot3_gazebo, 'models')
    if 'GAZEBO_MODEL_PATH' in os.environ:
        gazebo_model_path = os.environ['GAZEBO_MODEL_PATH'] + ':' + tb3_models_path
    else:
        gazebo_model_path = tb3_models_path

    set_gazebo_model_path = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=gazebo_model_path
    )

    # 4. Gazebo server & client (loads your custom world)
    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_path}.items()
    )

    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        )
    )

    # 5. Robot State Publisher (publishes TF tree and robot geometry)
    robot_state_publisher_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_turtlebot3_gazebo, 'launch', 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    # 6. Spawn TurtleBot3 Burger in Gazebo
    spawn_turtlebot_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_turtlebot3_gazebo, 'launch', 'spawn_turtlebot3.launch.py')
        ),
        launch_arguments={
            'x_pose': x_pose,
            'y_pose': y_pose
        }.items()
    )

    # 7. Navigation & SLAM Configuration (TurtleBot3 Humble)
    pkg_tb3_nav2 = get_package_share_directory('turtlebot3_navigation2')
    map_yaml = os.path.join(pkg_tb3_nav2, 'map', 'map.yaml')
    tb3_params_file = os.path.join(pkg_tb3_nav2, 'param', 'humble', 'burger.yaml')
    rviz_config = os.path.join(pkg_tb3_nav2, 'rviz', 'tb3_navigation2.rviz')

    # 8. Nav2 Bringup with SLAM enabled
    nav2_bringup_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_nav2_bringup, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'slam': 'True',
            'map': map_yaml,
            'use_sim_time': use_sim_time,
            'params_file': tb3_params_file,
            'autostart': 'true',
            'use_composition': 'True',
        }.items()
    )

    # 9. RViz2 configured with TurtleBot3 Navigation View
    rviz_cmd = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    # Assemble all launch actions
    ld = LaunchDescription()

    # Declare arguments
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_x_pose_cmd)
    ld.add_action(declare_y_pose_cmd)

    # Clean Snap environment variables from child processes
    for snap_var in SNAP_VARS_TO_CLEAR:
        ld.add_action(UnsetEnvironmentVariable(name=snap_var))

    # Environment variables
    ld.add_action(set_tb3_model)
    ld.add_action(set_gazebo_model_path)

    # Simulation and Robot
    ld.add_action(gzserver_cmd)
    ld.add_action(gzclient_cmd)
    ld.add_action(robot_state_publisher_cmd)
    ld.add_action(spawn_turtlebot_cmd)

    # Navigation, SLAM & Visualization
    ld.add_action(nav2_bringup_cmd)
    ld.add_action(rviz_cmd)

    return ld
