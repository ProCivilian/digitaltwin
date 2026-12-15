# UGV Rover Pan-tilt Controller Simulation and Testing in NVIDIA Isaac Sim

This guide provides a comprehensive walkthrough for setting up, configuring, and testing the ROS 2-based differential controller for the UGV Rover's digital twin in NVIDIA Isaac Sim. This document focuses on controlling the UGV Rover wheels using a `Differential Controller` driven by a ROS 2 topic.

This guide assumes you have already completed the initial setup of the UGV Rover.

## 1. Prerequisites

Ensure your environment is set up with the following components.

*   **NVIDIA Isaac Sim:** Version 4.0 or later.
*   **ROS 2:** ROS 2 Humble is the recommended distribution.
*   **UGV Rover Setup:** The UGV Rover model must be loaded in a scene and ROS 2 

## 2. Step-by-Step Guide

This process involves creating a new Action Graph to subscribe to ROS 2 twist message and using a ROS2 node to publish these messages based on keyboard input.

### Step 1: Differential Controller Action Graph Setup

The core of the controller is an Action Graph that subscribes to a `eometry_msgs/msg/Twist` topic and uses a `Differential Controller` node to drive the robot's wheel joints in the simulation.

1.  Open the Action Graph editor by navigating to **Window -> Graph Editor -> Action Graph**.
2.  Create a new Differential Controller Action Graph by navigating to **Tools -> Robotics -> Omni Graph Nodes > Differential Controller**
3.  Add ugv_rover as robot prim. Set Wheel radius to 0.04m and Wheel Distance to 0.17452m. Set **right_up_wheel_link_joint** as right wheel joint and **left_up_wheel_link_joint** as left wheel joint
4. Select the Graph, Right click and open it.
5. Copy and Paste the Articulation Controller as we now need to add another for down wheels.
6. Add a ROS Context, ROS2 Subscriber Twist and other required nodes and connect them appropraitely as shown in the following picture.

![alt text](DifferentialControllerActionGraph.png)


### Step 2: ROS 2 Keyboard Control Node

To send commands to the controller graph, we will use the **teleop_twist_keyboard** package. 

1.  Launch the ros2 node using `ros2 run teleop_twist_keyboard teleop_twist_keyboard`
2.  You can use the 'i', 'j', 'l', 'k', ',' keys to move the robot. 
3.  Launch the Simulation, and use the keys to move the robot and test.
4.  Instead of using the ros2 teleop twist keyboard node, you can directly publish a ros2 twist message with target linear and angular velocity with `ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 1.3, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 4.0}}"`
   
## 4. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [Differential Controller Omni Graph](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/omnigraph/omnigraph_tutorial.html)
5.  [Differential-Controllers](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/robot_simulation/mobile_robot_controllers.html)