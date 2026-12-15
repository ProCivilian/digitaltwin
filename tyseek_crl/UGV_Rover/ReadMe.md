# UGV Rover - Unmanned Ground Vehicle System

## Overview

The UGV Rover is a 6-wheel, 4-wheel-drive mobile robot platform designed for autonomous applications, featuring a comprehensive sensor suite and dual-controller architecture. This repository contains the complete digital twin implementation for NVIDIA Isaac Sim with ROS2 integration.

## Sensors and Hardware

### Primary Sensors

#### 1. IMU (Inertial Measurement Unit)
- **Description**: BMI270 6-axis IMU providing linear acceleration and angular velocity data
- **Frame ID**: `base_imu_link`

#### 2. LiDAR (2D Laser Scanner)
- **Model**: D500 LiDAR Kit
- **Specifications**:
  - Horizontal FOV: 360°
  - Horizontal Resolution: 0.72°
  - Max Range: 12m
  - Min Range: 0.3m
  - Rotation Rate: 10 Hz
- **Frame ID**: `base_lidar_link`

#### 3. Pan-Tilt Camera System
- **Model**: Waveshare IMX335-5MP-USB-Camera-B
- **Camera Specifications**:
  - Sensor: Sony IMX335 CMOS
  - Resolution: 2592×1944 (5MP)
- **Pan-Tilt Mechanism**:
  - Pan Range: Controlled via joint `pt_joint1`
  - Tilt Range: Controlled via joint `pt_joint2`
  - Control Topics: `/pt_controller/joints`
- **Frame ID**: `pt_camera_link`

#### 4. Depth Camera (OAK-D Lite)
- **Features**:
  - Stereo depth perception
  - RGB imaging
  - Built-in IMU
- **Frame IDs**: `Left_Camera`, `Right_Camera`, `RGB_Camera`, `Imu_Sensor`

## ROS2 Data Output Topics

### Sensor Data Topics

#### IMU Data
```bash
# IMU data (linear acceleration, angular velocity)
/Imu                    # sensor_msgs/Imu
```

#### LiDAR Data
```bash
# 2D laser scan data
/sim/scan                            # sensor_msgs/LaserScan
/sim/points                          # sensor_msgs/PointCloud2
```

#### Pan Tilt Camera Data
```bash
# Pan-tilt camera (IMX335-5MP)
/PT_camera/camera_info           # sensor_msgs/CameraInfo
/PT_camera/rgb                   # sensor_msgs/Image (5MP RGB stream)
```

#### Depth camera data (OAK-D Lite)
```bash
/oak_d_lite/rgb_camera/camera_info       # sensor_msgs/CameraInfo
/oak_d_lite/rgb_camera/rgb               # sensor_msgs/Image
/oak_d_lite/rgb_camera/depth             # sensor_msgs/Image
/oak_d_lite/rgb_camera/depth_pcl         # sensor_msgs/PointCloud2
/oak_d_lite/left_camera/camera_info      # sensor_msgs/CameraInfo
/oak_d_lite/left_camera/depth            # sensor_msgs/Image
/oak_d_lite/left_camera/rgb              # sensor_msgs/Image
/oak_d_lite/right_camera/camera_info     # sensor_msgs/CameraInfo
/oak_d_lite/right_camera/depth           # sensor_msgs/Image
/oak_d_lite/right_camera/rgb             # sensor_msgs/Image
```
#### Transform
```bash
# UGV Rover Transform
/tf                            # tf2_msgs/TFMessage
```

#### Odometry
```bash
# odometry with pose
/odom                            # nav_msgs/Odometry
```

### Control Topics

#### Motion Control
```bash
# Velocity commands for differential drive
/cmd_vel                         # geometry_msgs/Twist

# Pan-tilt controller
/pt_controller/joints            # sensor_msgs/JointState
```

## NVIDIA Isaac Sim Integration

### Loading UGV Rover in Isaac Sim

#### 1. Start Isaac Sim and Load USD File

1.  Start Isaac Sim (make sure Isaac Sim is installed)
2.  Open Isaac Sim application
3.  File -> Open -> Select UGV_Rover_Digital_Twin.usd

#### 2. Configure ROS2 Bridge in Isaac Sim

1.  In Isaac Sim: Window -> Extensions -> ROS2 Bridge
2.  Enable ROS2 Bridge extension
3.  Click Play button to start the simulation

#### 3. Launch RViz2 for Visualization
```bash
# In a new terminal, launch RViz2
export ROS_USE_SIM_TIME=true
rviz2
```

### Setting Up Sensor Visualization in RViz2

#### Step-by-Step RViz Configuration

1. **Configure Fixed Frame**
   *    Set Global Options -> Fixed Frame to "base_link"

2. **Add LiDAR Visualization**
   *    Add -> LaserScan
   *    Topic: /sim/scan
   *    Add -> PointCloud
   *    Topic: /sim/points

4. **Add Pan-Tilt Camera Stream**
   *    Add -> Image
   *    Topic: /PT_camera/rgb

5. **Add OAK-D Lite Camera Streams**
   *    RGB Camera
   *    Add -> Image
   *    Topic: /oak_d_lite/rgb_camera/rgb
   
   *   Left Stereo Camera
   *   Add -> Image  
   *   Topic: /oak_d_lite/left_camera/rgb
   
   *   Right Stereo Camera
   *   Add -> Image
   *   Topic: /oak_d_lite/right_camera/rgb  
   
   *   Depth Image
   *   Add -> Image
   *   Topic: /oak_d_lite/left_camera/depth

6. **Add Point Cloud Visualization**
   *   Add -> PointCloud2
   *   Topic: /oak_d_lite/rgb_camera/depth_pcl

8. **Add Transform Tree**
   *   Add -> TF
   *   Display Name: "Transform Tree"
   *   Show Names: true
   *   Show Axes: true
   *   Show Arrows: true


