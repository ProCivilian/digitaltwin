# UGV Rover Lidar Simulation and Testing in NVIDIA Isaac Sim

This guide details the process for setting up, configuring, and testing the Lidar of the Waveshare UGV Rover's digital twin within the NVIDIA Isaac Sim environment. It covers loading the robot model, attaching and parameterizing a lidar, and validating its functionality.

## 1. Prerequisites

Before proceeding, ensure the following components are correctly installed and configured:

*   **NVIDIA Isaac Sim:** Version 4.5 or later.
*   **ROS 2:** ROS 2 Humble is the recommended distribution.

For a detailed walkthrough of the installation process, refer to the [Setup Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide).

## 2. Step-by-Step Guide

### Step 1: Scene Setup and UGV Import

The first step is to prepare the simulation scene and import the UGV Rover model.

1.  Launch NVIDIA Isaac Sim.
2.  Create a basic test environment to provide visual context for the camera.
    *   Navigate to **Create -> Environments -> Simple Room**.
    *   Navigate to **Create -> Shape** and add primitive shapes (e.g., **Cube**, **Sphere**, **Cone**) to the scene. Position them where the robot can view them.
3.  Load the UGV Rover USD file `ugv-base/ugv_rover_base.usd` into the stage via the Content browser or **File -> Open**.

### Step 2: Adding and Placing the Lidar

To ensure the lidar moves correctly with the ugv rover, it must be attached as a child prim to the appropriate lidar link in the robot's USD hierarchy.

1.  In the **Stage** panel, expand the robot's prim hierarchy to locate the lidar mount point: `.../base_footprint/base_link/base_lidar_link`.
2.  Right-click on the **`base_lidar_link`** prim and select **Create -> Sensors -> PhysX Lidar -> Rotating**.
3.  The new `Lidar` prim must be aligned with its parent link's origin. Select the `Lidar` prim and ensure its local `Translate` values in the **Property** panel are set to `(0, 0, 0)`.
4. The lidar would be inside the UGV Rover mesh, it needs to be outside so that it can scan properly, Translate the z axis of the lidar enough so that it is directly on the top of the lidar link mesh of the UGV Rover. 

### Step 3: Configuring Lidar Parameters

For accurate sim-to-real performance, the lidar's properties must be configured to match the physical D500 Lidar on the UGV Rover. Select the `Lidar` prim and adjust the following in its **Property** panel.

| Parameter | Value | Unit | Rationale |
| :--- | :--- | :--- | :--- |
| **Horizontal FOV** | `360` | Degrees | Horizontal Feild of View |
| **Horizontal Resolution** | 0.72 | degrees | Horizontal Resolution of Lidar. |
| **Max Range** | 12 | meters | Maximum Range of Lidar |
| **Min Range** | 0.3 | meters | Minimum Range of Lidar |
| **Rotation Rate** | 10 | Hz | Lidar Rotation Rate |
| **Vertical FOV** | 0.01 | degrees | Very low to mimic real planar lidar  |
| **Vertical Resolution** | degrees | meters | Very low to mimic real planar lidar |
| **Draw Lines** | Enabled | - | Visualization in Isaac |
| **Draw Points** | Enabled | - | Visualization in Isaac |

### Step 4: Configuring Action Graph for ROS2 Integration

We need to add a action graph for lidar and configure it to send out point cloud and laser scan data to ROS2 so that it can be received by other processing nodes outside of Isaac sim. We also need to add a Action Graph to publish transform and clock from Isaac sim to ROS2.

1.  Go to **Tools -> Robotics -> ROS2 Omni Graphs -> TF Publisher**. Set Parent Prim to World and set Target Prim to base_lidar_link. Click Okay. This will add a TF publisher Action Graph.
2.  Go to **Tools -> Robotics -> ROS2 Omni Graphs -> Clock**. This will add a Clock Action Graph.
3.  In the Stage tab, right click on the **Graph** Scope and **Create -> Visual Scripting -> Action Graph**. Name it something like **LidarAG**.
4. Right Click on **LidarAG** and click open. Drag and drop and connect the omni graph nodes in the following way
![alt text](LidarActionGraph.png)
5. Select the Isaac Read Lidar Beams Node and in property editor, set lidarPrim to be your Lidar.
6. Select ROS2 Publish Laser Scan node and set the frameid to base_lidar_link and topic name to /sim/scan
7. Select ROS2 Publish Laser Scan node and set the frameid to base_lidar_link and topic name to /sim/Points

### Step 5: Running and Visualizing in ROS2 Rviz2

1.  Click the play button to start the simulation
2.  Open a new terminal and run command `export ROS_USE_SIM_TIME=true` and launch rviz2 in it.
3.  In Global option, change fixed frame to World
4.  Click Add at the bottom, go to by topic tab and add pointcloud topic
5.  Click Add at the bottom, go to by topic tab and add laser scan topic

## 3. Live Demonstration and Video

This section provides a video of the final test for running the pre-configured demonstration scene.

[Demo](https://drive.google.com/file/d/1F7vAI1BZZD3EOBuldZBX-m_M7zL87RcV/view?usp=sharing)

## 4. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [UGV-Rover-Model-and-Sensor-Parameters](https://github.com/tyseek/ugv_sim/wiki/UGV-Rover-Model-and-Sensor-Parameters)
5.  [UGV-Rover-D500-Lidar-Sensor-Parameters](https://www.waveshare.com/wiki/D500_LiDAR_Kit)