# Guide to Creating the UGV Rover Digital Twin in Nvidia Isaac

This guide will walk you through full steps for creating a UGV Rover Digital Twin in Nvdia Isaac with ROS2 via ROS2 bridge

## Part 1: Installing NVIDIA Isaac Sim and ROS2 with ROS2 Bridge

1.  Check out the [Guide to Installing NVIDIA Isaac Sim and ROS 2](./Setup-Guide.md) for instructions.
2.  More Information on [ROS2 with Nvidia Isaac Sim](./ROS2-with-Nvidia-Isaac-Sim.md)

## Part 2: Simulate the UGV in Isaac Sim

Simulating the Waveshare UGV Rover accurately in NVIDIA Isaac Sim involves a structured process of importing the robot's model, configuring its physical properties and control systems, and integrating it with the Robot Operating System (ROS).

### Importing UGV Rover URDF in ROS2 Isaac to USD

The foundational step is to convert the robot's ROS-native URDF (Unified Robot Description Format) file into Isaac Sim's native USD (Universal Scene Description) format.

1.  Clone the [UGV Rover Repository](https://github.com/waveshareteam/ugv_ws)
2.  The URDF file for UGV Rover is located in ugv_ws/src/ugv_main/ugv_description/urdf/ugv_rover.urdf
3. Replace any blank spaces or special characters in names of joints/links in the URDF file and corresponding names of mesh files to underscore as this is not supported by Nvidia Isaac
4.  Launch Nvidia Isaac and enable the isaacsim.asset.importer.urdf extension.
5.  Navigate to File → Import and select the UGV's URDF file. During import, several settings are crucial for a mobile robot <sup name="a2">[2](#f2)</sup> <sup name="a3">[3](#f3)</sup>:
    *   **Model:** Select *Create in Stage* and Check *Set as Default Prim* and *Clear Stage on import* as it would be helpful in the future for ROS2 Integration and Reinforcement learning workflows.
    *   **Mobility:** Mark the robot's base link as *moveable*, not static.
    *   **Density**: Default density should be kept to 0 as we already have the mass defined in the URDF.
    *   **Ignore Mimic**: Check *ignore mimic* as we don't have anything identical
    *   **Joint & Drives:** Configure the joint drive types to match the real robot's control scheme. Set *Joint Configuration* to *Natural Frequency* as Waveshare do not provide stiffness and damping values for these joints so Nvidia Isaac will calculate them automatically based on mass/inertia values in URDF. Set *Driver type* to *Force* as it is closer to real world physics. The wheel joints should be set to *velocity drive*, as they are controlled by speed commands. The pan-tilt servo joints should be set to *position drive* for angle-based control. If the calculated values for stiffness and damping do not represent the real world robot movements then we would need to manually add them through trial and error.
    *   **Colliders:** Check *Convex Hull* as Collider Type as Convex Decomposition is computationally expensive. Allow Self Collision.
    *   **Importing and Visual Inspection**: Click import. From the top right of the scene, change Stage Lights to Grey Studio for visual inspection.
    *   **Physical Inspection**: Go to Tools → Physics → Physics Inspector. Select the robot default prim in the Stage Window and then click update icon in the Physics Inspector. The settings in the physics inspector can be messed around with to see the robot joint physics. Joint limits can also be set here.
    *   **Articulation Root**: This should be present with the base link. In the stage tab, add a filter to see which joint has the articulation root, if it is not with the base link then delete it and add it to the base link by right clicking on base link → add → Physics → Articulation Root.
6.  **Scene Setup:** After importing, ensure the scene contains a ground plane for the robot to drive on and a Physics Scene to enable physical simulation. Verify the imported robot's scale matches its real-world specifications <sup name="a1">[1](#f1)</sup>. Finally, save the resulting scene as a USD file for easy reuse

### Simulating Mobility and Differential Drive

To control the UGV's movement, the linear and angular velocity commands from ROS must be translated into individual wheel speeds.
1.  **Isaac Sim Controllers:** Isaac Sim provides a Differential Controller utility that performs this conversion <sup name="a4">[4](#f4)</sup>. This controller is configured with the robot's specific wheel radius and wheel separation distance <sup name="a6">[6](#f6)</sup>.
2.  **ROS Integration via Action Graph:** The most effective way to link ROS commands to the simulation is through an Action Graph:
    *   Create a ROS2 Subscribe Twist node to listen to the /cmd_vel topic. <sup name="a6">[6](#f6)</sup>
    *  Feed the output of this node into the Differential Controller node.
    *  Connect the output of the Differential Controller (which provides target wheel velocities) to an Articulation Controller node.
    *  Target the Articulation Controller to the specific wheel joints of the UGV model (e.g., left_wheel_joint, right_wheel_joint) <sup name="a5">[5](#f5)</sup>.

This setup creates a direct pipeline from a ROS Twist message to the simulated robot's wheel motion. Fine-tuning of wheel friction and joint damping may be required to match real-world driving behavior and prevent issues like skidding.

### Simulating the Pan-Tilt Unit

The pan-tilt joints were set to "Position Drive", therefore it can be controlled by sending target angle commands.
1.  **Choose a Control Method.** We can control the joints either with a Python script using Isaac Sim's dynamic control API or through ROS integration. The ROS method is recommended for ROS-centric workflows.
2.  **Use the ROS Bridge.** In an Action Graph, we can add a ROS2 Subscribe JointState node to listen for desired joint angles from a ROS topic (e.g., /pan_tilt_controller/command). <sup name="a6">[6](#f6)</sup>
3.  **Apply Joint Positions.** Connect the output of the subscriber node to the pan and tilt joints via an Articulation Controller set to apply position commands.
4.  **Enforce Limits.** In the joint properties, set the upper and lower angle limits to match the real hardware's mechanical stops <sup name="a6">[6](#f6)</sup> (e.g., ±180° pan, ±90° tilt) to prevent unrealistic movement.

## Part 3: Sensor Configuration Guidelines

Replicating the UGV's sensor is critical for testing perception-based algorithms. The Waveshare UGV is equipped with an RGB camera, a depth camera, and a 2D LIDAR [1].

### RGB Camera (160° FOV)

1.  **Field of View (FOV):** Isaac Sim cameras do not have a direct FOV slider. Instead, the FOV is controlled by adjusting the focalLength and horizontalAperture properties. To achieve the 160° ultra-wide-angle view <sup name="a6">[6](#f6)</sup>, a very short focal length is required. This can be set via the Nvidia IsaacSim UI or a Python script.
2.  **Resolution:** The camera's resolution is set in its associated Render Product. This should be configured to match the real sensor <sup name="a6">[6](#f6)</sup> or a desired performance target. The frames per second (FPS) <sup name="a6">[6](#f6)</sup> can also be set <sup name="a7">[7](#f7)</sup>.
3.  **Placement:** The camera prim must be parented to the tilt link of the pan-tilt mechanism in the USD stage. This ensures its viewpoint moves correctly as the pan-tilt unit is commanded. The camera's local -Z axis should face forward, representing the viewing direction.
4. **Publish Camera Data on ROS2 Topic:** Action Graph can be utilized to publish data to ROS2 topic. Published topic then can be viewed in Rviz. <sup name="a8">[8](#f8)</sup><sup name="a10">[10](#f10)</sup>

### Depth Camera (OAK-D Lite)

The OAK-D Lite provides depth via stereo vision. This can be accurately simulated in Isaac Sim using the following steps:

1. **Placement:** The physical OAK-D Lite is mounted on the robot’s chassis, typically forward-facing at a fixed height and tilt. In simulation, the OAK-D Lite camera rig should be parented to the correct chassis link and oriented to match the real-world installation (e.g., center-front of the base link, with the -Z axis pointing forward).
2.  **Simulation Method:** Use the built-in SingleViewDepthSensor, which emulates a stereo camera by processing a single rendered image and internally correlating it with a virtual second camera. This method realistically models stereo-based depth estimation and includes configurable parameters such as baseline and noise <sup name="a9">[9](#f9)</sup>.
3. **Baseline:** Set the baseline parameter of the SingleViewDepthSensor to separation between the left and right stereo lenses of the actual OAK-D Lite. <sup name="a6">[6](#f6)</sup>
4. **Stereo Camera Configuration:** Create a camera rig under a parent prim (e.g., /OAK_D_Lite) containing:
    *   /OAK_D_Lite/left and /OAK_D_Lite/right stereo cameras for depth values
        *   Set Resolution <sup name="a6">[6](#f6)</sup>
        *   Set focal length <sup name="a6">[6](#f6)</sup>
        *   Translate camera as baseline parameter.
    * /OAK_D_Lite/rgb center color camera
        * Set Resolution <sup name="a6">[6](#f6)</sup>
        * Set focal length <sup name="a6">[6](#f6)</sup>
5.  **Depth Sensor Attachment:** Attach the SingleViewDepthSensor to the left camera.This allows depth maps and point clouds to be generated in sync with the stereo pair.
6. **Range:** Clamp the minimum and maximum detection range of the sensor to reflect the real OAK-D Lite’s operational limits. <sup name="a6">[6](#f6)</sup>
7.  **Optional IMU**: If the physical unit includes an IMU which it probably will do as newer versions have it but older kickstarter versions of UGV do not, it can be simulated by adding an IMU sensor prim under /OAK_D_Lite and setting the update rate. <sup name="a6">[6](#f6)</sup>
8.  **ROS 2 Integration:** To align with DepthAI’s real-world topic structure, use the ROS2 Bridge to remap camera outputs accordingly.
9.  **Export for Reuse:** After configuring the OAK-D Lite camera rig, export it as a USD asset for reuse across simulation projects.
10. **Publish Camera Data on ROS2 Topic:** Action Graph can be utilized to publish data to ROS2 topic. Published topic then can be viewed in Rviz. <sup name="a8">[8](#f8)</sup><sup name="a10">[10](#f10)</sup>

### 2D LIDAR (360° Scan)

The UGV's 2D LIDAR can be simulated using the PhysX Lidar Sensor

1.  **Configuration:** Key parameters must be set to match the real device <sup name="a11">[11](#f11)</sup>:

    *   **horizontal_fov:** 360 degrees. <sup name="a6">[6](#f6)</sup>
    *   **vertical_fov:** 0 degrees (for a single planar scan). <sup name="a6">[6](#f6)</sup>
    *   **horizontal_resolution:** The angular step <sup name="a6">[6](#f6)</sup>
    *   **rotationRate:** The scan frequency <sup name="a6">[6](#f6)</sup>
    * **min_range and max_range:** The sensor's operating distance limits <sup name="a6">[6](#f6)</sup>
2.  **Placement:** The LIDAR prim should be attached to the robot's chassis at the correct height, with its scanning plane parallel to the ground.
3.  **Visualization:** Enable drawLines or drawPoints in the sensor's properties to visualize the laser scan in the simulator for debugging.
4. **Publish Data on ROS2 Topic:** Action Graph can be utilized to publish data to ROS2 topic. Published topic then can be viewed in Rviz. <sup name="a11">[11](#f11)</sup><sup name="a12">[12](#f12)</sup>

### Sensor Realism Considerations

By default, Isaac Sim sensors are idealistic. To close the sim-to-real gap, consider adding noise and imperfections. For cameras, lens distortion can be added via post-processing shaders. For depth and LIDAR sensors, noise models can be scripted to add random variations to range measurements, simulating real-world uncertainty <sup name="a13">[13](#f13)</sup>.

## Part 4: Limitations of Isaac Sim for UGV Simulation

While powerful, Isaac Sim has limitations that must be understood when developing and validating robotic systems <sup name="a14">[14](#f14)</sup>.

### Sensor Fidelity and Realism

**Idealized Data:** Out-of-the-box sensors provide clean, ground-truth data. Camera images lack noise and exposure artifacts, and the PhysX LIDAR returns exact hit distances, even for transparent surfaces like glass, which a real LIDAR would not detect. While noise can be added manually, complex effects like material-dependent reflectivity, motion blur, and stereo matching failures are not fully modeled by default.

### Physics and Dynamics Limitations

1.  **Wheel-Terrain Interaction:** The PhysX engine uses a simplified Coulomb friction model. It does not natively simulate complex phenomena like tire deformation, soil mechanics, or precise wheel slip. This can lead to a discrepancy between the simulated robot's handling (especially skid-steering) and its real-world counterpart. Significant manual tuning of friction, mass, and drive parameters is often required to approximate realistic behavior .
2. **Joint and Collision Dynamics:** Position-controlled joints can behave too perfectly, snapping to positions without the bandwidth limitations of real servos. Furthermore, while PhysX handles rigid body collisions, high-speed impacts or complex interactions with small obstacles can lead to instability or unrealistic physical behavior unless the simulation time-step is very small.

### ROS Integration Challenges

1.  **Complexity of Control Setup:** Unlike Gazebo's plug-and-play ros_control plugins, setting up robot control in Isaac Sim requires manually building an Action Graph or writing a Python script. This offers more power and flexibility but comes with a steeper learning curve and is more prone to misconfiguration.
2.  **Supported ROS Interfaces:** The ROS2 Bridge supports most common message types. However, if the UGV uses custom or less common messages (e.g., for battery status from an ESP32), a custom bridge extension must be written to support them.
3.  **Performance:** The high-fidelity rendering and physics of Isaac Sim are computationally expensive. Running complex scenes with multiple high-resolution sensors can cause the simulation to run slower than real-time. This necessitates the use of simulated time (/clock) but can complicate the testing of time-sensitive control loops.

## References
<b name="f1">1</b> [UGV Rover Jetson Orin ROS2 - Waveshare Wiki.](https://www.waveshare.com/wiki/UGV_Rover_Jetson_Orin_ROS2) [↩](#a1)

<b name="f2">2</b> [Tutorial: Import URDF — Isaac Sim Documentation.](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/robot_setup/ext_isaacsim_asset_importer_urdf.html) [↩](#a2)

<b name="f3">3</b> [Import Your Robots From URDF to USD - Isaac Sim Tutorial.](https://www.youtube.com/watch?v=AMfEtZ4hyLY) [↩](#a3)

<b name="f4">4</b> [Wheeled Robots [omni.isaac.wheeled_robots] — isaac_sim 4.2.0-rc.17 documentation.](https://docs.omniverse.nvidia.com/py/isaacsim/source/extensions/omni.isaac.wheeled_robots/docs/index.html) [↩](#a4)

<b name="f5">5</b> [Isaac Sim integration with ROS 2.](https://blog.marvik.ai/2024/12/17/isaac-sim-integration-with-ros-2/) [↩](#a5)

<b name="f6">6</b> [UGV Rover Model and Sensor Parameters.](./UGV-Rover-Model-and-Sensor-Parameters.md)

<b name="f7">7</b> [Camera Sensors — Isaac Sim Documentation. ](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/sensors/isaacsim_sensors_camera.html)[↩](#a7)

<b name="f8">8</b> [ROS2 Cameras](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros2_tutorials/tutorial_ros2_camera.html)

<b name="f9">9</b> [Depth Sensors — Isaac Sim Documentation.](https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_camera_depth.html) [↩](#a9)

<b name="f10">10</b> [Publishing Camera Data ROS2](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros2_tutorials/tutorial_ros2_camera_publishing.html)

<b name="f11">11</b> [PhysX SDK Lidar — Isaac Sim Documentation.](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/sensors/isaacsim_sensors_physx_lidar.html) [↩](#a11)

<b name="f12">12</b> [RTX Lidar Sensors](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros2_tutorials/tutorial_ros2_rtx_lidar.html) [↩](#a12)

<b name="f13">13</b> [Physics-Based Sensors — Isaac Sim Documentation](https://docs.isaacsim.omniverse.nvidia.com/latest/sensors/isaacsim_sensors_physics.html) [↩](#a13)

<b name="f14">14</b> [Robotics simulation – A comparison of two state-of-the-art solutions.](https://www.asim-gi.org/fileadmin/user_upload_asim/ASIM_Publikationen_OA/AM180/a2033.arep.20_OA.pdf) [↩](#a14)

