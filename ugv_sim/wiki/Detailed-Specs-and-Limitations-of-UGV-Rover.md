## Waveshare UGV Rover for Real-Time Object Tracking

### 1. Overview and Application Context

The [Waveshare UGV Rover Jetson Orin ROS2 Kit](https://www.waveshare.com/product/robotics/mobile-robots/jetson-series-ai-robots/ugv-rover-pt-jetson-orin-ros2-kit.htm) is an open-source, 6-wheel, 4-wheel-drive mobile robot designed for a range of autonomous applications. Its rugged all-aluminum chassis, capable sensor suite, and dual-controller architecture make it a suitable platform for developing and testing AI-driven functionalities.

The primary application context for this report is determine the possible limitations of ugv rover for real-time, prompt-based object tracking. This involves using an onboard NVIDIA Jetson AGX Orin or Orin Nx to run an open-vocabulary object detection model. 
A typical operational pipeline for this task is as follows:
1.  **Image Acquisition:** The pan-tilt RGB camera captures the video stream.
2.  **Object Detection:** The stream is fed into a detection model node, which identifies the target object in the 2D image and publishes its bounding box.
3.  **3D Localization:** The system uses the corresponding data from the OAK-D Lite depth camera or 2D LiDAR to estimate the detected object's 3D position (X, Y, Z) in the real world.
4.  **Navigation & Control:** This positional data is used to generate velocity commands, directing the rover's drivetrain and pan-tilt unit to follow the target.

### 2. Detailed Device Specifications

The rover's components and capabilities are summarized below.

#### **Chassis & Drivetrain**

| Feature | Specification |
| :--- | :--- |
| **Chassis** | All-aluminum alloy frame (~2 mm thick), 6-wheel platform (4-wheel drive, 2 idlers) |
| **Dimensions (L×W×H)** | ~252.4 mm × 230.42 mm × 289 mm (254.53mm height as per URDF) |
| **Total Mass** | ~2.58 kg (kit weight without host controller) to 3.95 kg (fully configured per URDF) |
| **Drivetrain** | 4 × high-torque DC motors with closed-loop encoder control |
| **Wheels** | Diameter: 80 mm, Width: 42.5 mm, Wheel base: 178.21mm, Wheel mass: 0.207kg, Max Rotational Velocity: 311 rpm, soft anti-skid rubber tires |
| **Mobility** | Max Linear Speed: ~1.3 m/s; Turning Radius: 0 m (in-place rotation) |

#### **Compute & Software**

| Feature | Specification |
| :--- | :--- |
| **Host Controller** | NVIDIA Jetson AGX Orin (64GB) or Orin Nx (16GB) |
| **Sub-controller** | ESP32 for low-level motor PID, IMU, servo, and LED control via UART/I2C |
| **Operating System** | Ubuntu 22.04 LTS |
| **Middleware** | ROS 2 Humble Hawksbill |
| **Software Stack** | [Full open-source stack (Host & ESP32)](https://github.com/waveshareteam/ugv_ws), [JupyterLab tutorials, navigation demos](https://www.waveshare.com/wiki/UGV_Rover_Jetson_Orin_ROS2) |

#### **Sensors & Payloads**

| Component | Specification |
| :--- | :--- |
| **Pan-Tilt Unit** | 2-DOF with high-torque servos (ST3215, ~30 kg·cm@12V).<br>**Range:** 360° continuous pan, 120° tilt.<br>**Speed:** ~270°/s at Idling Speed: 0.222sec/60°（45RPM）@12V.<br>**URDF Joints Names**: pt_base_link, pt_camera_link, pt_link1, pt_link2 |
| **RGB Camera** | 5MP (~2592×1944), ultra-wide-angle (~160° FOV), mounted on pan-tilt unit. High-brightness LED for low-light.<br>**URDF Mount Point**: pt_camera_link|
| **Depth Camera** | **[Luxonis OAK-D Lite](https://shop.luxonis.com/products/oak-d-lite-1?variant=42583102456031)**: Passive stereo depth.<br>**Weight & Dimensions**:91 x 28 x 17.55 mm (WxHxD) weight 61g.<br>**Power**: 5W.<br>**Baseline:** ~75 mm.<br>**FOV**: 81.3° DFoV Color Cam 85.6° DFoV Monochrome Cam.<br>**Depth Resolution**: 640x480.<br>**Sensors:** Dual grayscale (800x600) + 13MP RGB.<br>**Depth Range:** 0.8m - 9m.<br>**IMU Specs**: BMI270, Accelerometer: 25Hz, 50Hz, 100Hz, 200Hz, 250Hz, Gyroscope: 25Hz, 50Hz, 100Hz, 200Hz, 250Hz.<br>**URDF Mount Point**: 3d_camera_link.<br>**Focal Length & Sensor Size**:Sensor 1, 3 - OV7251 1.3 mm FL and Size 1/7.5 ||| Sensor 2 - IMX214 3.37mm FL and Size 1/3.06.<br>**processing**:4 TOPS of processing power |
| **LiDAR** | **[Waveshare D500](https://www.waveshare.com/d500-lidar-kit.htm) (Hesai STL-19P base):** 360° scanning TOF.<br>**Weight & Dimensions**:54.00 × 46.29 × 35.00mm (LxWxH) weight 45g.<br>**Power**: 1.45W.<br>**Scan Angle**: 360°.<br>**Range:** 0.03m - 12m.<br>**Scan Rate:** ~6-13 Hz.<br>**Points/Scan:** ~385-833.<br>**Anglur Resolution**:≤0.72°.<br>**URDF Mount Point**: base_lidar_link |
| **Power** | 3S (~11.1V) Li-ion UPS battery pack (3 × 18650 cells) with hot-swap support. |

### 3. Limitations

Despite its capabilities, the system has several limitations as listed below.

1.  **Chassis and Drivetrain Speed:**
    *  The robot has a listed maximum speed of 1.3 m/s (approximately 4.7 km/h or 2.9 mph). This speed is roughly equivalent to a fast walking pace. It will be insufficient to track faster-moving objects like a person jogging, a bicycle, or a remote-controlled car. The motors, while providing good torque for varied terrain, are not built for high-speed pursuit.
2.  **Primary RGB Camera (5MP Wide-Angle):**
    *   The primary camera has a very wide 160° Field of View (FOV). This is great for general awareness but comes with two major drawbacks for object detection:
        *   **Image Distortion:** Ultra-wide lenses produce significant "fisheye" distortion, especially at the edges of the frame. This distortion can deform the appearance of objects, making it harder for models like NanoOWL to achieve accurate detections.
        *   **Low Effective Resolution for Distant Objects:** A 5MP resolution when spread across a 160° FOV, the number of pixels covering a specific object decreases rapidly with distance. An object that is easily detectable at 3 meters might become a small, unrecognizable blob at 5 meters, severely limiting the effective tracking range as detection model won't able to detect an object.
3.  **Depth Camera (OAK-D Lite):**
    * The OAK-D Lite has several limitations:
        *   **Limited Depth Range & Accuracy:** The ideal operating range is stated as 0.8 to 12 meters, with accuracy degrading significantly after 3 meters (from 2% to over 6% error). This restricts reliable 3D tracking and distance measurement to a relatively short range. While it can theoretically see up to 35m, the error becomes very large.
        *   **Lower Resolution for Depth:** The depth map resolution is only 640x480. This low resolution makes it difficult to get precise depth information for small or distant objects.
        *   **Monochrome Sensors for Depth:** The depth calculation is based on 85.6° DFOV monochrome cameras. This means depth perception is heavily reliant on ambient light and may struggle in low-light or textureless environments (like a plain white wall).
        *   **Minimum Distance:** Objects closer than **~0.8m** may be out of range for reliable depth calculation.
        *   **Sunlight Interference:** Strong, direct sunlight can saturate the sensors and interfere with depth calculation.
 
4.   **Object Detection Limits**
        *   **Resolution vs. Distance:** The ability to detect an object depends on how many pixels it occupies. Due to the wide-angle lens, objects beyond **~5m** become very small in the frame and may be missed by detection model.
        *   **Speed of Target:** Fast-moving objects introduce motion blur and can travel a significant distance between camera frames (at a typical 30 FPS). This can cause the tracking algorithm to lose its lock. Detection is most reliable for objects moving at moderate speeds (< few m/s).
        *   **Minimum Object Distance:** Extremely close objects (<0.5m) may not fit entirely within the camera's field of view, preventing a complete detection.
        *   **Processing Trade-offs:** There is a direct trade-off between image resolution and frame rate (FPS). Higher resolution improves detection of distant objects but reduces FPS, hurting the ability to track fast objects. Lower resolution increases FPS but may miss smaller or distant targets entirely.

5.   **Other Limitations**
        *   **Terrain:** The rover has no active suspension. Extremely rough or uneven terrain will jostle the platform, which can impact sensor calibration, blur images, and disrupt LiDAR scans. Slippery surfaces can cause wheel slippage, corrupting odometry data.
        *   **Weather:** The rover is not weatherproof (no IP rating). Rain, heavy dust, or mud can damage the exposed electronics and sensors.
        *   **Lighting:** As a primarily vision-based system, performance is heavily dependent on ambient lighting. The onboard LED helps but is only effective for short ranges. Glare from reflective surfaces can also saturate the camera.
        *   **2D LIDAR Limitation:** The 2D LIDAR, while excellent for 2D mapping and obstacle avoidance, only provides a single horizontal plane of data. It won't detect overhanging obstacles, potholes, or the 3D shape of the object.
        *   **Battery Life:** Continuous, high-performance operation of the Jetson AGX Orin, motors, and sensors will place a heavy demand on the batteries, limiting the duration of autonomous tracking missions.

### 4. Remedies and Recommendations

The following strategies can mitigate the identified limitations.

1.  **Improving Camera-Based Detection:**
       *  **Software Correction:** Implement a lens undistortion algorithm using a pre-calibrated camera matrix. This will correct the fisheye effect. The tradeoff is a loss of some pixels at the edges and added computational overhead.
       *  **Digital Pan/Tilt/Zoom (PZ):** Instead of feeding the entire 5MP, 160° frame to the detection model, use the wide view for initial object detection. Once a target is acquired, digitally crop the region of interest (ROI) from the full-resolution sensor image. This provides a "zoomed-in" view to the tracker and pan-tilt controller, effectively increasing the pixels-on-target and improving tracking stability.
       *  **Additional Camera:** For high-performance tracking at a distance, the most effective solution would be to add a third, narrow-FOV camera to the platform. A USB camera with a 40-60° FOV. Use the existing wide-angle camera to find objects and the new narrow-FOV camera to get high-detail views for precise tracking and classification.

2.  **Improving Depth Perception**
       *  **Active Illumination:** For low-light environments, mount an external infrared (IR) floodlight. This provides the texture needed for the passive stereo camera to function.
       *  **Sensor Upgrade:** For critical applications, replace the OAK-D Lite with a camera that has an integrated IR projector (like the OAK-D Pro) or an alternative technology like an Intel RealSense camera.
       *  **Sensor Fusion:**
            *  Use the **2D LIDAR** for robust, all-weather ground-level obstacle avoidance and to get a precise distance and bearing measurement for the tracked object's base (assuming it's on the ground).
            *  Use the **OAK-D Lite** for dense, short-range depth information. We can use its point cloud to help segment the tracked object from the background within its effective range (< 9m).
            *  Overlay the detection bounding boxes from detection model (running on the RGB image) onto the depth map from the **OAK-D Lite** or **2D LiDAR**. This allows to extract the 3D position of the object of interest.  

### 5. References
1. [Waveshare UGV Rover](https://www.waveshare.com/product/robotics/mobile-robots/jetson-series-ai-robots/ugv-rover-pt-jetson-orin-ros2-kit.htm)
2. [Waveshare UGV Rover Github](https://github.com/waveshareteam/ugv_ws)
3. [Waveshare UGV Rover Wiki](https://www.waveshare.com/wiki/UGV_Rover_Jetson_Orin_ROS2)