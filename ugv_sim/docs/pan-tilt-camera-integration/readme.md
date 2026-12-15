# UGV Rover Pan-tilt Camera Simulation and Testing in NVIDIA Isaac Sim

This guide details the process for setting up, configuring, and testing the pan-tilt camera system of the Waveshare UGV Rover's digital twin within the NVIDIA Isaac Sim environment. It covers loading the robot model, attaching and parameterizing a realistic camera, integrating with ROS 2 using Action Graphs, and validating its functionality.

## 1. Prerequisites

Before proceeding, ensure the following components are correctly installed and configured:

*   **NVIDIA Isaac Sim:** Version 4.0 or later.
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

### Step 2: Adding and Placing the Camera

To ensure the camera moves correctly with the pan-tilt unit, it must be attached as a child prim to the appropriate camera link in the robot's USD hierarchy.

1.  In the **Stage** panel, expand the robot's prim hierarchy to locate the camera mount point: `.../pt_link2/pt_camera_link`.
2.  Right-click on the **`pt_camera_link`** prim and select **Create -> Camera**.
3.  The new `Camera` prim must be aligned with its parent link's origin. Select the `Camera` prim and ensure its local `Translate` values in the **Property** panel are set to `(0, 0, 0)`.

### Step 3: Configuring Camera Parameters

For accurate sim-to-real performance, the camera's properties must be configured to match the physical 5MP wide-angle camera on the UGV Rover. Select the `Camera` prim and adjust the following in its **Property** panel.

| Parameter | Value | Unit | Rationale |
| :--- | :--- | :--- | :--- |
| **Projection Type** | `perspective` | - | Standard camera projection. |
| **Focal Length** | 3.65 | mm | Matches the real lens specification. |
| **F-stop** | **0.0** | - | **Set to 0 to disable depth of field and avoid blur.** |
| **Horizontal Aperture** | 5.14 | mm | Physically calculated sensor width. |
| **Vertical Aperture** | 3.86 | mm | Physically calculated sensor height. |
| **Nominal Width** | 2592 | pixels | Horizontal resolution of the camera. |
| **Nominal Height** | 1944 | pixels | Vertical resolution of the camera. |
| **Optical Center X** | 1296 | pixels | Optical Center X-coordinate. |
| **Optical Center Y** | 972 | pixels | Optical Center Y-coordinate. |
| **Max FOV** | 175 | degrees | Diagonal field of view. |

#### **Aperture Size Calculation**
The Horizontal and Vertical Aperture values are critical for accurately simulating the camera's Field of View (FOV). These values are derived from the physical specifications of the IMX335 sensor:

1.  **Sensor Diagonal:** The sensor is a "1/2.8 inch" format.
    *   `Diagonal (d) = (1 / 2.8) * 25.4 mm ≈ 6.44 mm`
2.  **Aspect Ratio:** The camera's native resolution is 2592x1944.
    *   `Aspect Ratio (AR) = 2592 / 1944 = 1.333 (4:3)`
3.  **Sensor Dimensions:** Using the Pythagorean theorem (`w² + h² = d²`) and the aspect ratio (`w = AR * h`), the sensor width (w) and height (h) are calculated:
    *   `h = sqrt( d² / (AR² + 1) ) ≈ 3.86 mm` (**Vertical Aperture**)
    *   `w = AR * h ≈ 5.14 mm` (**Horizontal Aperture**)

#### **Troubleshooting: Blurry Images and Focus**
A common pitfall when configuring simulated cameras is a blurry output, which is typically caused by the Depth of Field (DoF) effect.

*   **The Cause:** The physical camera has an aperture of F2.0. Setting the `f-stop` parameter in Isaac Sim to `2.0` accurately models a shallow depth of field, where only objects at a specific `Focus Distance` appear sharp. Any deviation from this distance will result in blur.
*   **Recommended Solution:** For initial setup and testing, it is best to disable the DoF effect entirely. **Set the `f-stop` parameter to `0.0`**. This ensures the entire scene is rendered in perfect focus, allowing for clear validation of the camera's positioning and movement without being affected by focus settings.

### Step 4: Camera Testing and Validation

With the camera configured, the final step is to validate its behavior by controlling the robot's base and pan-tilt unit.

1.  **Set Viewport to Camera:** In a viewport window, click the camera selection icon and choose the newly created camera (`.../Camera`) to see its perspective.
2.  **Control the Pan-Tilt Unit:**
    *   In the Stage, select the `pt_link1_to_pt_link2` or `pt_base_link_to_pt_link1`.
    *   In the **Property** panel, find the **Drive** section under **Raw USD Properties -> Physics**.
    *   Modify the **Target Position** (in degrees) to command the pan-tilt mechanism and observe the change in the camera's viewport.
3.  **Control the Robot's Base:**
    *   In the Stage, multi-select the `right_up_wheel_link_joint`, `left_up_wheel_link_joint`, `right_down_wheel_link_joint` and `left_down_wheel_link_joint`.
    *   In the **Property** panel, find the **Drive** section.
    *   Set the **Target Velocity** for the wheel joints to simulate movement (e.g., a positive value for both wheels to drive forward).
4.  **Validate:** Drive the robot through the test scene and operate the pan-tilt unit to confirm that the camera's view is stable, sharp, and behaves as expected.

### Step 5: ROS 2 Integration via Action Graph

To publish the robot's state and sensor data to ROS 2, you will create a set of Action Graphs. This allows ROS 2-aware tools like RViz2 to visualize the robot and its camera feed.

1.  Open the Action Graph editor by navigating to **Window -> Visual Scripting -> Action Graph**.
2.  Create a new Action Graph by clicking the **"New Action Graph"** button.

#### **Clock Publisher Graph**

This graph publishes the simulation time to the `/clock` topic, which is crucial for synchronizing all ROS 2 nodes with the simulator.

*   **Nodes Required:**
    *   `On Playback Tick`
    *   `Isaac Read Simulation Time`
    *   `ROS2 Context`
    *   `ROS2 Publish Clock`
*   **Connections:**
    1.  Connect the `Tick` output of `On Playback Tick` to the `Exec In` input of `ROS2 Publish Clock`.
    2.  Connect the `Simulation Time` output of `Isaac Read Simulation Time` to the `Time Stamp` input of `ROS2 Publish Clock`.
    3.  Connect the `Context` output of `ROS2 Context` to the `Context` input of `ROS2 Publish Clock`.
*   **Configuration:**
    *   In the `ROS2 Publish Clock` node, you can set the `Topic Name` (defaults to `/clock`).
![alt text](assets/clock_graph.png)
#### **TF Publisher Graph**

This graph publishes the transform tree (TF) of the robot, defining the spatial relationship between all of its links.

*   **Nodes Required:**
    *   `On Playback Tick`
    *   `Isaac Read Simulation Time`
    *   `ROS2 Context`
    *   `ROS2 Publish Transform Tree`
*   **Connections:**
    1.  Connect the `Tick` output of `On Playback Tick` to the `Exec In` input of `ROS2 Publish Transform Tree`.
    2.  Connect the `Simulation Time` output of `Isaac Read Simulation Time` to the `Time Stamp` input of `ROS2 Publish Transform Tree`.
    3.  Connect the `Context` output of `ROS2 Context` to the `Context` input of `ROS2 Publish Transform Tree`.
*   **Configuration:**
    *   Select the `ROS2 Publish Transform Tree` node.
    *   In the **Property** panel, set the `Parent Prim` by dragging the root prim of your robot (e.g., `World`) from the Stage into the property field and `target Prim` is the `...\pt_camera_link\PT_Camera`.
![alt text](assets/tf_graph.png)
#### **Camera Publisher Graph**

This graph generates a render product from the simulated camera and publishes the image feed and camera calibration info to ROS 2 topics.

*   **Nodes Required:**
    *   `On Playback Tick`
    *   `Isaac Run One Simulation Frame`
    *   `Isaac Create Render Product`
    *   `ROS2 Context`
    *   `ROS2 Camera Helper`
*   **Connections:**
    1.  Connect the `Tick` output of `On Playback Tick` to the `Exec In` input of `Isaac Run One Simulation Frame`.
    2.  Connect the `Done` output of `Isaac Run One Simulation Frame` to the `Exec In` input of `Isaac Create Render Product`.
    3.  Connect the `Exec Out` output of `Isaac Create Render Product` to the `Exec In` input of `ROS2 Camera Helper`.
    4.  Connect the `Render Product Path` output of `Isaac Create Render Product` to the `Render Product Path` input of `ROS2 Camera Helper`.
    5.  Connect the `Context` output of `ROS2 Context` to the `Context` input of `ROS2 Camera Helper`.
*   **Configuration:**
    *   Select the `Isaac Create Render Product` node and set the `Camera Prim` by dragging the camera you created (e.g., `.../pt_camera_link/PT_Camera`) from the Stage to the property field.
    *   Select the `ROS2 Camera Helper` node and configure the following properties:
        *   `frame_id`: Set to the name of the camera link, (e.g., `PT_Camera`).
        *   `topicName` (under "RGB Camera"): Set the desired image topic name, (e.g., `PT_camera/rgb`).
        *   `cameraInfoTopicName` (under "RGB Camera"): Set the camera info topic name, (e.g., `PT_camera/camera_info`).
        *   `Reset Simulation Time on Stop` should be uncheck.
![alt text](assets/camera_graph.png)
### Step 6: Viewing ROS 2 Topics and RViz2 Validation

After starting the simulation with the Action Graphs in place, you can verify the data in ROS 2.

1.  Source your ROS 2 Humble workspace: `source /opt/ros/humble/setup.bash`.
2.  List all active topics to confirm the publishers are working:
    ```bash
    ros2 topic list
    ```
    You should see `/clock`, `/tf`, `PT_camera/rgb`, and `PT_camera/camera_info` in the list.
3.  Launch RViz2:
    ```bash
    rviz2
    ```
4.  **Configure RViz2:**
    *   In the **Global Options**, set the **Fixed Frame** to your robot's base frame (e.g., `world`).
    *   Click **Add** and add a **TF** display to visualize the robot's transform tree.
    *   Click **Add** again and add a **Camera** or **Image** display.
    *   Set the **Topic** of the Camera/Image display to the image topic you defined (e.g., `PT_camera/rgb`). You should now see the live camera feed from Isaac Sim within RViz2.

## 4. Live Demonstration and Video 

This section provides a video of the final test for running the pre-configured demonstration scene.

### Demo video in Isaac Sim
[Demo](https://drive.google.com/file/d/1lNwmzWpMhbn-RpEkZdGeUclAE0NDkUBp/view?usp=sharing)

### Demo video in Rviz2 using Ros2 Topics
[Demo](https://drive.google.com/file/d/13VwiSguMmhUPWLZfGuNHX5XjOKd6PQM-/view?usp=sharing)


### Running the Test Scene
To run the test yourself using the pre-configured scene:

1.  Load the `ugv_rover_with_pt_camera_with_simple_environment.usd`or `ugv_rover_with_pt_camera_integrated_ros_action_graph` file into Isaac Sim.
2.  Press the **Play** button on the main toolbar to start the simulation.
3.  You can now test the robot's movement and pan-tilt controls as described in *Step 4: Camera Testing and Validation* to see the camera in action.

## 5. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [UGV-Rover-Pan-tilt-Camera-Sensor-Parameters](https://www.waveshare.com/wiki/IMX335_5MP_USB_Camera_(B))
5.  [Camera-Action-Graph](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros_tutorials/tutorial_ros_camera.html)