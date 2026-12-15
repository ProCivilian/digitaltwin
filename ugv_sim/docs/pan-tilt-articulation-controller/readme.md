# UGV Rover Pan-tilt Controller Simulation and Testing in NVIDIA Isaac Sim

This guide provides a comprehensive walkthrough for setting up, configuring, and testing the ROS 2-based pan-tilt controller for the UGV Rover's digital twin in NVIDIA Isaac Sim. This document focuses on controlling the pan-tilt mechanism using an `Articulation Controller` driven by a ROS 2 topic.

This guide assumes you have already completed the initial setup of the UGV Rover, including adding and configuring the pan-tilt camera, as detailed in the **[UGV Rover Pan-tilt Camera Simulation and Testing Guide](https://github.com/tyseek/ugv_sim/tree/sensor_integration/pan-tilt-camera-integration)**.

## 1. Prerequisites

Ensure your environment is set up with the following components.

*   **NVIDIA Isaac Sim:** Version 4.0 or later.
*   **ROS 2:** ROS 2 Humble is the recommended distribution.
*   **Completed Camera Setup:** The UGV Rover model must be loaded in a scene with the pan-tilt camera and ROS 2 publisher graphs (Clock, TF, Camera) already configured.
*   **pynput Library:** The Python keyboard control node requires this library. Install it via pip:
    ```bash
    pip install pynput
    ```

## 2. Step-by-Step Guide

This process involves creating a new Action Graph to subscribe to ROS 2 joint commands and a Python script to publish these commands based on keyboard input.

### Step 1: Pan-Tilt Controller Action Graph Setup

The core of the controller is an Action Graph that subscribes to a `sensor_msgs/msg/JointState` topic and uses an `Articulation Controller` node to drive the robot's joints in the simulation.

1.  Open the Action Graph editor by navigating to **Window -> Graph Editor -> Action Graph**.
2.  Create a new Action Graph. Name it `PT_Controller_Graph`.

#### **Controller Graph**

This graph listens for `JointState` messages on a ROS 2 topic and applies the specified positions to the corresponding joints of the robot.

*   **Nodes Required:**
    *   `On Playback Tick`: Executes on every simulation step.
    *   `ROS2 Context`: Establishes the connection to the ROS 2 domain.
    *   `ROS2 Subscribe Joint State`: Subscribes to the specified ROS 2 topic to receive joint commands.
    *   `Articulation Controller`: Applies position, velocity, or effort commands to the robot's articulation joints.

*   **Connections:**
    1.  Connect the `Tick` output of `On Playback Tick` to the `Exec In` input of `ROS2 Subscribe Joint State`.
    2.  Connect the `Context` output of `ROS2 Context` to the `Context` input of `ROS2 Subscribe Joint State`.
    3.  Connect the `Exec Out` output of `ROS2 Subscribe Joint State` to the `Exec In` input of `Articulation Controller`.
    4.  Connect the `Joint Names` output of `ROS2 Subscribe Joint State` to the `Joint Names` input of `Articulation Controller`.
    5.  Connect the `Position Command` output of `ROS2 Subscribe Joint State` to the `Position Command` input of `Articulation Controller`.

*   **Configuration:**
    *   Select the `ROS2 Subscribe Joint State` node. In the **Property** panel, set the **`Topic Name`** to `/pt_controller/joints`.
    *   Select the `Articulation Controller` node. In the **Property** panel, add this path `/World/ugv_rover/base_footprint` in `roboPath`.

![The Action Graph for the Pan-Tilt Controller, showing the connection from ROS2 Subscribe Joint State to the Articulation Controller.](assets/pt_controller_graph.png)

### Step 2: ROS 2 Keyboard Control Node

To send commands to the controller graph, we will use a Python script `pt_controller.py` that runs a ROS 2 node. This node reads keyboard inputs and publishes `JointState` messages to the `/pt_controller/joints` topic.


### Step 3: End-to-End Testing and Validation

With the Action Graph created in Isaac Sim and the Python script ready, we can now perform an end-to-end test.

1.  In Isaac Sim, ensure scene is loaded with the UGV Rover and all required Action Graphs (Clock, TF, Camera, and the new `PT_Controller_Graph`).
2.  Set a viewport to the pan-tilt camera's perspective to easily observe the results.
3.  Press the **Play** button in the Isaac Sim toolbar to start the simulation.
4.  Open a new terminal and source ROS 2 Humble workspace:
    ```bash
    source /opt/ros/humble/setup.bash
    ```
5.  Navigate to the directory containing `pt_controller.py` and run the script:
    ```bash
    python3 pt_controller.py
    ```
6.  With the terminal window active, use the `w`/`s` keys to control the pan joint and the `a`/`d` keys to control the tilt joint.
7.  Observe the pan-tilt mechanism on the UGV Rover moving within the Isaac Sim viewport according to key presses. The camera view should update in real-time.
8.  (Optional) To inspect the data being sent, open another sourced terminal and run:
    ```bash
    ros2 topic echo /pt_controller/joints
    ```

## 3. Live Demonstration and Video

Visual demonstrations of the final, integrated system in action.

### Demo Video in Isaac Sim
This video showcases the direct control of the pan-tilt unit within the NVIDIA Isaac Sim environment and synchronized visualization in RViz2. The camera's viewport is shown, providing a first-person view from the robot as the pan-tilt mechanism is manipulated via the keyboard controller. As the pan-tilt unit is controlled in Isaac Sim, the robot's 3D model in RViz2 moves and the live camera feed from the simulator is rendered, confirming that all ROS 2 topics (`/tf`, `/pt_camera/rgb`, etc.) are being published and received correctly.

[Demo](https://drive.google.com/file/d/1F3680lABhNrtJc85P-AUiSMHveUeRC4p/view?usp=drive_link)

### Running the Test Scene
To run the test yourself using the pre-configured scene:

1.  Load the `ugv_rover_with_pt_camera_integrated_ros_action_graph_pt_controller.usd` file into Isaac Sim.
2.  Press the **Play** button on the main toolbar to start the simulation.
3.  Open a new terminal and source ROS 2 Humble workspace:
    ```bash
    source /opt/ros/humble/setup.bash
    ```
4.  Navigate to the directory containing `pt_controller.py` and run the script:
    ```bash
    python3 pt_controller.py
    ```
4.  You can now test the pan-tilt movement using the keyboard and visaulize the camera stream in isaac sim and rviz2.
   
## 4. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [UGV-Rover-Pan-tilt-Camera-Sensor-Parameters](https://www.waveshare.com/wiki/IMX335_5MP_USB_Camera_(B))
5.  [Camera-Action-Graph](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros_tutorials/tutorial_ros_camera.html)
6.  [Articulation-Controller-Graph](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/robot_simulation/articulation_controller.html)