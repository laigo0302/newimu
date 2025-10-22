import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import xacro


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    can_port = LaunchConfiguration('can_port')
    slam_params_file = LaunchConfiguration('slam_params_file')
    lidar_frame = LaunchConfiguration('lidar_frame')
    lidar_yaw = LaunchConfiguration('lidar_yaw')
    publish_lidar_tf = LaunchConfiguration('publish_lidar_tf')
    start_base = LaunchConfiguration('start_base')
    start_lidar = LaunchConfiguration('start_lidar')

    declare_use_sim_time = DeclareLaunchArgument('use_sim_time', default_value='false')
    declare_can_port = DeclareLaunchArgument('can_port', default_value='can2')
    declare_slam_params = DeclareLaunchArgument(
        'slam_params_file', default_value=os.path.join(
            get_package_share_directory('ros2_mapping'), 'config', 'mapper_params_online_async.yaml'))
    declare_lidar_frame = DeclareLaunchArgument('lidar_frame', default_value='lidar_link')
    declare_lidar_yaw = DeclareLaunchArgument('lidar_yaw', default_value='0.12')
    declare_publish_lidar_tf = DeclareLaunchArgument('publish_lidar_tf', default_value='true')
    declare_start_base = DeclareLaunchArgument('start_base', default_value='true')
    declare_start_lidar = DeclareLaunchArgument('start_lidar', default_value='true')

    # Robot description (XACRO -> URDF): niryo + scout + base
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

    # LSN10P params
    lslidar_params = os.path.join(
        get_package_share_directory('lslidar_driver'),
        'params', 'lidar_uart_ros2', 'lsn10p.yaml'
    )

    lslidar_driver = Node(
        package='lslidar_driver', executable='lslidar_driver_node', output='screen',
        parameters=[lslidar_params],
        condition=IfCondition(start_lidar)
    )

    scout_base = Node(
        package='scout_base', executable='scout_base_node', output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'port_name': can_port,
            'odom_frame': 'odom',
            'base_frame': 'base_link',
            'odom_topic_name': 'odom'
        }],
        condition=IfCondition(start_base)
    )

    slam = Node(
        package='slam_toolbox', executable='async_slam_toolbox_node', name='slam_toolbox', output='screen',
        parameters=[slam_params_file, {'use_sim_time': use_sim_time}]
    )

    static_tf = Node(
        package='tf2_ros', executable='static_transform_publisher', output='screen',
        arguments=['0.2', '0', '0.25', '0', '0', lidar_yaw, 'base_link', lidar_frame],
        condition=IfCondition(publish_lidar_tf)
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_can_port,
        declare_slam_params,
        declare_lidar_frame,
        declare_lidar_yaw,
        declare_publish_lidar_tf,
        declare_start_base,
        declare_start_lidar,
        joint_state_publisher,
        robot_state_publisher,
        scout_base,
        lslidar_driver,
        static_tf,
        slam,
    ])



