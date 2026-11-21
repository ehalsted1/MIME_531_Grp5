from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        ExecuteProcess(cmd=["ign", "gazebo", "-r", "scene.sdf"], output="screen"),
        Node(
            package="ros_gz_bridge", executable="parameter_bridge",
            arguments=[
                "/camera@sensor_msgs/msg/Image[ignition.msgs.Image",
                "/camera_info@sensor_msgs/msg/CameraInfo[ignition.msgs.CameraInfo",
            ],
        ),
        ExecuteProcess(cmd=["python3", "vision.py"], output="screen"),
    ])
