# OAK-D Lite - Stereo Depth Camera Digital Twin

## Overview

The OAK-D Lite is a compact stereo depth camera featuring RGB imaging, stereo depth perception, and built-in IMU capabilities. This repository contains the complete digital twin implementation for NVIDIA Isaac Sim with ROS2 integration, designed for robotics applications requiring advanced computer vision and depth sensing.

## Sensor Specifications

### Hardware Features

#### 1. RGB Camera
- **Sensor**: IMX214
- **Resolution**: 4208 × 3120
- **Field of View**: 81.3° DFOV
- **Shutter**: Rolling
- **Frame ID**: `RGB_Camera`

#### 2. Stereo Cameras (Left & Right)
- **Sensor**: OV7215 MonoChrome
- **Resolution**: 640 × 480
- **Field of View**: 85.6° DFOV
- **Shutter**: Global
- **Frame IDs**: `Left_Camera`, `Right_Camera`

#### 3. Depth Processing
- **Depth Range**: 0.35m to 35m (theoretical), 80cm to 12m (Ideal)
- **Depth Accuracy**: < 4m = 2% absolute depth error, 4m - 7m: below 4%, 7m - 10m below 6%
- **Baseline**: 75mm
- **Point Cloud Output**: Yes

#### 4. IMU (Inertial Measurement Unit)
- **Type**: 6-axis BMI270
- **Frame ID**: `Imu_Sensor`

## ROS2 Data Output Topics

### Camera Data Topics

#### RGB Camera
```bash
# RGB camera data
/oak_d_lite/rgb_camera/camera_info       # sensor_msgs/CameraInfo
/oak_d_lite/rgb_camera/rgb               # sensor_msgs/Image
/oak_d_lite/rgb_camera/depth             # sensor_msgs/Image
/oak_d_lite/rgb_camera/depth_pcl         # sensor_msgs/PointCloud2
```

#### Stereo Cameras
```bash
# Left stereo camera
/oak_d_lite/left_camera/camera_info      # sensor_msgs/CameraInfo
/oak_d_lite/left_camera/rgb              # sensor_msgs/Image
/oak_d_lite/left_camera/depth            # sensor_msgs/Image

# Right stereo camera  
/oak_d_lite/right_camera/camera_info     # sensor_msgs/CameraInfo
/oak_d_lite/right_camera/rgb             # sensor_msgs/Image
/oak_d_lite/right_camera/depth           # sensor_msgs/Image
```

#### IMU Data
```bash
# IMU sensor data
/oak_d_lite/imu                    # sensor_msgs/Imu
```

#### Transform Data
```bash
/tf                                      # tf2_msgs/TFMessage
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
   *    Set Global Options -> Fixed Frame to "TBD" TODO

2. **Add OAK-D Lite Camera Streams**
   *   RGB Camera
   *   Add -> Image
   *   Topic: /oak_d_lite/rgb_camera/rgb
   
   *   Left Stereo Camera
   *   Add -> Image  
   *   Topic: /oak_d_lite/left_camera/rgb
   
   *   Right Stereo Camera
   *   Add -> Image
   *   Topic: /oak_d_lite/right_camera/rgb  
   
   *   Depth Image
   *   Add -> Image
   *   Topic: /oak_d_lite/left_camera/depth

3. **Add Point Cloud Visualization**
   *   Add -> PointCloud2
   *   Topic: /oak_d_lite/rgb_camera/depth_pcl

4. **Add Transform Tree**
   *   Add -> TF
   *   Display Name: "Transform Tree"
   *   Show Names: true
   *   Show Axes: true
   *   Show Arrows: true

## Depth Estimation using Nvidia ROS ESS

NVIDIA Isaac Sim provides ground truth depth information directly from the simulation environment, which represents perfect, noise-free depth data. However, in real-world applications, we need depth estimation that more closely resembles actual sensor behavior. The NVIDIA Isaac ROS ESS (Embedded Stereo Sensing) pipeline calculates depth using stereo vision algorithms, which introduces realistic characteristics such as:

- **Computational limitations** similar to real embedded hardware
- **Stereo matching artifacts** and occlusion handling
- **Noise patterns** consistent with actual stereo cameras
- **Performance trade-offs** between accuracy and processing speed

This algorithmic approach provides depth data that is more representative of real-world OAK-D Lite sensor output, making it ideal for developing and testing perception algorithms that will eventually run on physical hardware.

### Prerequisites

Before proceeding, ensure the following components are correctly installed and configured:

- **Docker**: For Isaac ROS containerized environment

### Pull Docker and Run

1.   Pull the docker image from tyseek docker hub
docker pull <docker_image>
2.   Run docker image using the following command `docker run -it --rm --privileged --network=host  --ipc=host -v /tmp/.X11-unix:/tmp/.X11-unix -v $HOME/.Xauthority:/home/admin/.Xauthority:rw -e DISPLAY -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all -e ROS_DOMAIN_ID -e USER -e HOST_USER_UID=`id -u` -e HOST_USER_GID=`id -g` -v /home/$USER/ess_model:/workspaces/isaac_ros-ws/isaac_ros_assets/models/dnn_stereo_disparity -v /etc/localtime:/etc/localtime:ro --runtime nvidia <docker_image>`
3.   This will start the ESS node which is already configured to get the input images from Oak_d_lite camera topics and output the depth and point cloud on the following topics
        *   Disparity: /disparity
        *   Depth: /depth
4. These depth image topics can be visuzlied in Rviz2 

## References

1.  [Oak-D-Lite](https://www.waveshare.com/oak-d-lite.htm)
2.  [Oak-D-Lite Wiki](https://www.waveshare.com/wiki/OAK-D-Lite)

