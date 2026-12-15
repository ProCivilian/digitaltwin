# UGV Rover Depth Camera Simulation and Testing in NVIDIA Isaac Sim

This guide details the process for setting up, configuring, and testing the Depth Camera of the Waveshare UGV Rover's digital twin within the NVIDIA Isaac Sim environment. It covers loading the robot model, attaching and parameterizing a depth camera, and validating its functionality.

## 1. Prerequisites

Before proceeding, ensure the following components are correctly installed and configured:

*   **NVIDIA Isaac Sim:** Version 4.5 or later.
*   **ROS 2:** ROS 2 Humble is the recommended distribution.

For a detailed walkthrough of the installation process, refer to the [Setup Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide).

## 2. Step-by-Step Guide

### Step 1: Create the Oak-D Lite Model in Isaac Sim

The first step is to prepare the simulation scene and import the UGV Rover Oak D Lite Model Mesh.

1.  Launch NVIDIA Isaac Sim.
2.  Create a basic test environment to provide visual context for the Oak D Lite.
    *   Navigate to **Create -> Environments -> Flat Grid**.
3.  Clone the [ugv_ws](https://github.com/waveshareteam/ugv_ws) repository from waveshare.
4.  Import the Oak D Lite mesh from this repository into Isaac Sim. Go to **File -> Import** and select **ugv_ws/src/ugv_main/ugv_description/meshes/ugv_rover/3d_camera_link.stl**.
5.  Rename the imported Xform **_d_camera_link** to **Oak_D_Lite**. Set its scale to (1,1,1), rotate units resolve to 0 and Orientation to (0,0,180) and translate to (0,0,1)

### Step 2: Add Cameras and Imu to Oak D Lite

1. Select the Oak-D-Lite prim in the stage and then go to **Create -> Camera**. Name this **Left_Camera**. Make sure the camera is added under Oak-D-Lite prim.
2.  Set the following parameters for the camera, calculated/taken from Oak D Lite docs mentioned under References section.

| Parameter | Value | Unit |
| :--- | :--- | :--- |
| **Translation** | (0,0.0375,-0.005) | m |
| **Orientation** | (-90,90,0) | Degrees |
| **Focal Length** | 1.5 | mm |
| **Focus Distance** | 0.065 | m |
| **fStop** | 0 | m |
| **Projection** | perspective | - |
| **Stereo Role** | left | - |
| **Horizontal Aperture** | 2.71 | mm |
| **Vertical Aperture** | 2.03 | mm |

3.   Right click on the left camera, select duplicate, this will duplicate the camera, rename the duplicated camera to **Right_Camera**
4.  Modify its translation to (0,-0.0375,-0.005) and set its **stereo role** as **right**.
5.  Select Oak_D_Lite prim and Go to **Create -> Camera**. Rename it to **RGB_Camera** and make sure it is under Oak-D-Lite prim.
6.  Set the following parameters for the camera, calculated/taken from Oak D Lite docs mentioned under References section.

| Parameter | Value | Unit |
| :--- | :--- | :--- |
| **Translation** | (0,0,-0.005) | m |
| **Orientation** | (-90,90,0) | Degrees |
| **Focal Length** | 3.37 | mm |
| **Focus Distance** | 0.08 | m |
| **fStop** | 0 | m |
| **Projection** | perspective | - |
| **Stereo Role** | mono | - |
| **Horizontal Aperture** | 6.64 | mm |
| **Vertical Aperture** | 4.98 | mm |

7. Select Oak_D_Lite prim and Go to **Create -> Sensors -> Imu Sensor**. Set the following parameters for the Imu, calculated/taken from Oak D Lite docs mentioned under References section.

| Parameter | Value | Unit |
| :--- | :--- | :--- |
| **Translation** | (0,-0.03435,0.0045) | m |
| **Orientation** | (0,90,0) | Degrees |

### Step 3: Configuring Action Graph for ROS2 Integration

We need to add a action graph for Depth Sensor and configure it to send out sensor data to ROS2 so that it can be received by other processing nodes outside of Isaac sim. We also need to add a Action Graph to publish transform and clock from Isaac sim to ROS2.

1.  Go to **Tools -> Robotics -> ROS2 Omni Graphs -> TF Publisher**. Set Parent Prim to World and set Target Prim to Left_Camera. Click Okay. This will add a TF publisher Action Graph.
2.  Right click on the ROS_TF Action Graph and Click Open. Select the ROS2 Publish Transform Tree and in the propery window, add more target prims which include Right_Camera, RGB Camera, and Imu Sensor.
3.  Go to **Tools -> Robotics -> ROS2 Omni Graphs -> Clock**. This will add a Clock Action Graph.
4.  Go to **Tools -> Robotics -> ROS2 Omni Graphs -> Camera**. Select Left_Camera as the camera prim, set frame id to Left_Camera and check the RGB and Depth topics and Click Okay. Rename the Action Graph to Stereo Cameras.
5.  Right click the created Action Graph and select Open. Select the ROS2 Camera helper nodes one by one and change their topic names to **oak_d_lite/left_camera/rgb** and **oak_d_lite/left_camera/depth**.
6.  Right click on the two ROS2 Camera Helpers and Duplicate them. Right click on the ROS2 Render Product and click duplicate.
6.  Select the duplicated Render product and set its camera prim to Right_Camera. Make sure the height and width of both render products is set to 480 and 640 respectively.
7. Connect the outputs of the right camera render product to the respective duplicated ROS2 Camera Helpers for the right camera.
8.  Give the right camera render product 2 path to the ROS2 Camera Info helper right camera render product path. 
9.  Change the topic and frame ID for the Right camera ROS2 Camera Helpers to **oak_d_lite/right_camera/rgb**, **oak_d_lite/right_camera/depth** and **Right_Camera** respectively.
10. Create a Isaac Read IMU Node and and ROS2 Publish Imu node in the action graph. Connect Angular velocity, linear acceleration and orientation from Isaac Read Imu node to ROS2 Publish Imu. Connect Exec Out from Isaac Read Imu to Exec In ROS2 Publish Imu. Give playback tick to Isaac Read Imu Exec In and Isaac Read simulation time to ROS2 Publish Imu timestamp.
11. Select Isaac Read Imu node and set IMU prim to the imu sensor. Select ROS2 Publish Imu and set frameid to **Imu_Sensor** and topic to **/oak_d_lite/imu**

### Step 4: Exporting Oak-D-Lite to a USD Asset

1.  Make sure that Oak-D-Lite prim is not attached to any other prim like it is not under World or Environment Prims and delete all the other prims except Oak-D-Lite.
2.  Right click on Oak-D-Lite and make it default prim.
3.  Go to **File -> Save Flattened As** and save it. This will save the Oak-D-Lite as a standalone USD asset which can be used in any other Nvidia Isaac scenes.

### Step 5: Importing Oak-D-Lite to UGV Rover

1.  Open the UGV Rover USD file in Nvidia Isaac Sim.
2.  Drag and Drop the Oak-D-Lite USD asset file into the Stage and make sure that the Oak-D-Lite is attached under **World/ugv_rover/base_footprint/base_link/canera_link_3d/Oak_D_Lite**.
3.  Remove the ROS CLOCK and ROS TF Action Graphs from Oak-D-Lite as they are already attached to UGV Rover. Open the ROS TF Action graph, select the ROS2 TF publisher node and add **Left_Camera, Right_Camera, RGB_Camera and Imu_Sensor** to the target prims.
4.  Save this UGV Rover with Oak-D-Lite depth sensor flattened to a new USD File.

## 3. Depth Estimation using Nvidia Isaac ROS ESS

Nvidia Isaac provides us with the ground truth depth information from the simulation but we want to calculate depth from an algorithm so that the resultant depth is close to real world environment and not ideal like ground truth data from simulation. We will use the Nvidia Isaac ROS ESS to calculate disparity, point cloud and depth.

### Step 1: Setting up development Environment

1.  Set up the development environment following instructions [here](https://nvidia-isaac-ros.github.io/getting_started/dev_env_setup.html)
2.  Set up Isaac ROS ESS and run the example with ROS Bags to valdiate the development environment following instructions [here](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_dnn_stereo_depth/isaac_ros_ess/index.html)
3.  If while running a second terminal with the Nvidia docker container, you get an error related to a file docker_staic.sh or something like that then you need to run a command **sudo chmod 666 <path_to_that_docker_file>. This will fix the issue and you will be able to run a second terminal and connect to the Nvidia docker container
4.  Set up sample scene for ESS into Isaac following instructions from [here](https://nvidia-isaac-ros.github.io/getting_started/isaac_sim/index.html)
5.  Run Nvidia Isaac ROS ESS with Nvidia Isaac folowing instructions [here](https://nvidia-isaac-ros.github.io/concepts/stereo_depth/ess/tutorial_isaac_sim.html). Change the fixed frame in rviz to chassis_imu and you should be able to visualize the colored point cloud with the left, right camera images in Rviz2.

### Step 2: Run Nvidia Isaac ROS ESS with UGV Rover

1.  Load the UGV Rover USD file in Nvidia Isaac and place some objects in front of the UGV Rover.
2.  Create a copy of the isaac_ros_ess_isaac_sim launch file present in the share folder of the isaac_ros_ess package and modify it to include the topic names coming from the left and right stereo cameras from the Isaac Sim UGV Rover. An example launch file is provided with topic names already modified []().
3.  Run the Isaac Sim of the UGV Rover, open a terminal, run the Nvidia docker in it and launch the isaac_ros_ess with the following command `ros2 launch isaac_ros_ess isaac_ros_ess_isaac_sim_ugv.launch.py \
   engine_file_path:=${ISAAC_ROS_WS:?}/isaac_ros_assets/models/dnn_stereo_disparity/dnn_stereo_disparity_v4.1.0_onnx/ess.engine \
   threshold:=0.4`

## 4. Live Demonstration and Video

This section provides a video of the final test for running the pre-configured demonstration scene.

[Demo Ground Truth Visualiztion]()
[Demo ESS Pipeline Visualiztion]()

## 5. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [UGV-Rover-Model-and-Sensor-Parameters](https://github.com/tyseek/ugv_sim/wiki/UGV-Rover-Model-and-Sensor-Parameters)
5.  [Oak-D-Lite Wiki](https://www.waveshare.com/wiki/OAK-D-Lite)
6.  [Isaac ROS ESS Environment Setup](https://nvidia-isaac-ros.github.io/getting_started/dev_env_setup.html)
7.  [Isaac ROS ESS Setup Guide](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_dnn_stereo_depth/isaac_ros_ess/index.html)
8.  [Isaac ROS ESS with Isaac Sim](https://nvidia-isaac-ros.github.io/concepts/stereo_depth/ess/tutorial_isaac_sim.html)
9.  [Isaac Sim Sample Scene Setup](https://nvidia-isaac-ros.github.io/getting_started/isaac_sim/index.html)
10. [Oak-D-Lite Hardware Developer Documentation](https://github.com/luxonis/depthai-hardware/tree/master/DM1095_OAK-D-LITE-DEV_DepthAI_USB3C)
11. [Oak-D-Lite Hardware Documentation](https://github.com/luxonis/depthai-hardware/tree/master/DM9095_OAK-D-LITE_DepthAI_USB3C)