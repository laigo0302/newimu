import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import xacro


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    can_port = LaunchConfiguration('can_port')
    map_yaml = LaunchConfiguration('map_yaml')
    nav2_params = LaunchConfiguration('nav2_params')
    lidar_frame = LaunchConfiguration('lidar_frame')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='false')
    declare_can_port = DeclareLaunchArgument(
        'can_port', default_value='can2')
    declare_map_yaml = DeclareLaunchArgument(
        'map_yaml', default_value='/home/sdurobot/armrobot/src/maps/armrobot.yaml')
    declare_nav2_params = DeclareLaunchArgument(
        'nav2_params', default_value=os.path.join(
            get_package_share_directory('ros2_mapping'), 'config', 'nav2_params_humble.yaml'))
    declare_lidar_frame = DeclareLaunchArgument(
        'lidar_frame', default_value='lidar_link')

    # LSN10P 驱动参数文件（安装到工作区时可通过 share 目录获取）
    lslidar_params = os.path.join(
        get_package_share_directory('lslidar_driver'),
        'params', 'lidar_uart_ros2', 'lsn10p.yaml'
    )

    # Robot description (XACRO -> URDF) and robot_state_publisher
    niryo_desc_share = get_package_share_directory('niryo_one_description')
    xacro_path = os.path.join(niryo_desc_share, 'urdf', 'niryo_scout_full.urdf.xacro')
    robot_description_content = xacro.process_file(xacro_path, mappings={'prefix': ''}).toxml()

    robot_state_publisher = Node(
        package='robot_state_publisher', executable='robot_state_publisher', output='screen',
        parameters=[{'use_sim_time': use_sim_time}, {'robot_description': robot_description_content}]
    )

    joint_state_publisher = Node(
        package='joint_state_publisher', executable='joint_state_publisher', output='screen',
        parameters=[{'use_sim_time': use_sim_time}]
    )

    lslidar_driver = Node(
        package='lslidar_driver', executable='lslidar_driver_node', output='screen',
        parameters=[lslidar_params]
    )

    scout_base = Node(
        package='scout_base', executable='scout_base_node', output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'port_name': can_port,
            'odom_frame': 'odom',
            'base_frame': 'base_link',
            'odom_topic_name': 'odom'
        }]
    )

    map_server = Node(
        package='nav2_map_server', executable='map_server', output='screen',
        parameters=[{'use_sim_time': use_sim_time}, {'yaml_filename': map_yaml}]
    )

    lifecycle_mgr = Node(
        package='nav2_lifecycle_manager', executable='lifecycle_manager',
        name='lifecycle_manager_navigation', output='screen',
        parameters=[{'use_sim_time': use_sim_time},
                    {'autostart': True},
                    {'node_names': ['map_server', 'amcl', 'controller_server', 'planner_server',
                                    'behavior_server', 'bt_navigator']}] 
    )

    amcl = Node(
        package='nav2_amcl', executable='amcl', name='amcl', output='screen',
        parameters=[nav2_params]
    )

    controller_server = Node(
        package='nav2_controller', executable='controller_server', output='screen',
        parameters=[nav2_params]
    )

    planner_server = Node(
        package='nav2_planner', executable='planner_server', output='screen',
        parameters=[nav2_params]
    )

    behavior_server = Node(
        package='nav2_behaviors', executable='behavior_server', output='screen',
        parameters=[nav2_params]
    )

    bt_navigator = Node(
        package='nav2_bt_navigator', executable='bt_navigator', output='screen',
        parameters=[nav2_params]
    )

    # 静态TF：根据你的安装位置修改数值
    static_tf = Node(
        package='tf2_ros', executable='static_transform_publisher', output='screen',
        arguments=['0.2', '0', '0.25', '0', '0', '0', 'base_link', lidar_frame]
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_can_port,
        declare_map_yaml,
        declare_nav2_params,
        declare_lidar_frame,
        joint_state_publisher,
        robot_state_publisher,
        scout_base,
        lslidar_driver,
        static_tf,
        map_server,
        amcl,
        controller_server,
        planner_server,
        behavior_server,
        bt_navigator,
        lifecycle_mgr,
    ])



