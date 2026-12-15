# UGV Rover Tracking System

An autonomous prompt-base object tracking using a UGV rover. This system integrates object detection from NanoOwl, smooth tracking using ByteTrack, and intelligent robot control with 360-degree search functionality.

## Features

- **Object Detection**: Integrates with NanoOwl for real-time object detection
- **Smooth Tracking**: Uses ByteTrack algorithm for robust object tracking with ID assignment
- **3D Localization**: Converts 2D detections to 3D world coordinates using depth information
- **Autonomous Navigation**: Implements intelligent robot control for object following
- **360-Degree Search**: Automatic search functionality when objects are lost or queries change
- **IMU Integration**: Accurate rotation tracking using IMU data
- **Debug Visualization**: Real-time visualization of tracking

## System Architecture

The system is organized into several specialized modules:

```
basic_tracking/
├── config/
│   ├── __init__.py
│   └── tracking_config.py          # Configuration parameters
├── utils/
│   ├── __init__.py
│   └── coordinate_transformer.py   # 3D coordinate transformations
├── tracking/
│   ├── __init__.py
│   └── object_tracker.py           # ByteTrack integration
├── control/
│   ├── __init__.py
│   └── robot_controller.py         # Robot movement control
├── search/
│   ├── __init__.py
│   └── search_manager.py           # 360-degree search logic
├── visualization/
│   ├── __init__.py
│   └── debug_visualizer.py         # Debug visualization
├── ugv_tracking_node.py            # Main ROS2 node
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Modules Overview

### 1. Configuration (`config/`)
- **`tracking_config.py`**: Centralized configuration for all system parameters
  - ByteTrack parameters (tracking thresholds, buffer sizes)
  - Robot control parameters (speeds, tolerances)
  - Search parameters (angular velocity, completion angles)
  - Safety limits and topic names

### 2. Coordinate Transformation (`utils/`)
- **`coordinate_transformer.py`**: Handles 3D coordinate calculations
  - Depth image processing and normalization
  - Camera intrinsic parameter management
  - Bounding box to 3D world coordinate conversion
  - Quaternion to Euler angle conversion for IMU data

### 3. Object Tracking (`tracking/`)
- **`object_tracker.py`**: ByteTrack integration and object management
  - Detection format conversion for ByteTrack
  - Track ID assignment
  - Lost object handling and recovery

### 4. Robot Control (`control/`)
- **`robot_controller.py`**: Robot movement and navigation
  - Proportional control for distance and angular tracking
  - Safety checks and limits
  - Search rotation commands
  - Parameter tuning interface

### 5. Search Management (`search/`)
- **`search_manager.py`**: 360-degree search functionality
  - IMU-based rotation tracking
  - Search state management
  - Progress monitoring and completion detection

### 6. Debug Visualization (`visualization/`)
- **`debug_visualizer.py`**: Real-time visualization
  - Detection and tracking box overlay


## ROS2 Topics

### Input Topics
- `/output_detections` (vision_msgs/Detection2DArray): Object detections from NanoOwl
- `/depth` (sensor_msgs/Image): Depth image from stereo camera
- `/input_image` (sensor_msgs/Image): RGB image (for reference)
- `/oak_d_lite/rgb_camera/camera_info` (sensor_msgs/CameraInfo): Camera intrinsics
- `/Imu` (sensor_msgs/Imu): IMU data for rotation tracking
- `/clock` (rosgraph_msgs/Clock): Simulation time (optional)
- `/input_query` (std_msgs/String): Object search queries

### Output Topics
- `/cmd_vel` (geometry_msgs/Twist): Robot movement commands
- `/debug/image` (sensor_msgs/Image): Debug visualization

## Installation and Setup

### Prerequisites
- ROS2 (tested with Humble)
- Python 3.8+
- Isaac Sim (for simulation environment)


### ByteTrack Installation
The system uses ByteTrack for object tracking. Follow the [ByteTrack repository](https://github.com/FoundationVision/ByteTrack) for installation instructions.

### Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Running the System with dependencies check
```bash
# Run the main tracking node
python3 launch_tracking.py
```
### Running the System without dependencies check
```bash
# Run the main tracking node
python3 ugv_tracking_node.py
```

### Configuration
All parameters can be modified in `config/tracking_config.py`:

```python
# Example parameter modifications
class TrackingConfig:
    TARGET_DISTANCE = 2.0  # Target distance from object (meters)
    LINEAR_SPEED = 1.3     # Maximum linear speed (m/s)
    ANGULAR_SPEED = 15.0   # Maximum angular speed (rad/s)
    SEARCH_ANGULAR_VELOCITY = 5.0  # Search rotation speed (rad/s)
```
### Demo
[Basic Tracking Demo](https://drive.google.com/file/d/1HqFaEz4TPbh4ulDMGsWVMFoKa-LXbNOz/view?usp=drive_link)

## System Behavior

### 1. Initialization
- Node starts in "idle" state
- Waits for camera intrinsics and sensor data
- Prepares ByteTrack for object tracking

### 2. Object Detection
- Receives detections from NanoOwl
- Converts to ByteTrack format
- Updates tracking with new detections
- Maintains object IDs across frames

### 3. Object Tracking
- Converts 2D bounding boxes to 3D coordinates
- Generates proportional control commands
- Maintains target distance and angular alignment
- Provides smooth, stable tracking

### 4. Search Mode
- Activates when no objects detected for 10 frames
- Performs 360-degree rotation using IMU data
- Monitors search progress and completion
- Returns to tracking when object found

### 5. Query Changes
- Detects new input queries
- Automatically starts search for new objects

## Key Features

### Robust Tracking
- **ByteTrack Integration**: Smooth object tracking with ID persistence
- **Fallback Handling**: Uses last detection when tracking fails
- **Confidence Selection**: Chooses highest confidence tracked object

### Intelligent Search
- **IMU-Based Tracking**: Accurate rotation measurement using quaternions
- **Progress Monitoring**: Real-time search progress tracking
- **Completion Detection**: Automatic search termination at 360 degrees

### Safety and Reliability
- **Distance Limits**: Prevents tracking objects too close or far
- **Angular Limits**: Maintains reasonable tracking angles
- **Velocity Limits**: Prevents excessive robot speeds
- **Error Handling**: Graceful handling of sensor failures

### Debug and Monitoring
- **Real-time Visualization**: Live debug images with tracking information
- **Comprehensive Logging**: Detailed status and error messages
- **State Monitoring**: Clear indication of current system state
- **Parameter Tuning**: Easy access to all control parameters

## Troubleshooting

### Common Issues

1. **No Camera Intrinsics**: Ensure camera_info topic is publishing
2. **No Detections**: Check NanoOwl is running and detecting objects
3. **Poor Tracking**: Adjust ByteTrack parameters in config
4. **Robot Not Moving**: Verify cmd_vel topic is subscribed by robot
5. **Search Not Working**: Check IMU data is available
6. **Numpy Error**: Use numpy version 1.23.5
7. **Conda Issue with ROS2**: Run this command `conda install -c conda-forge "libgcc-ng>=13" "libstdcxx-ng>=13"`
8. **Bytetrack issues**: Remove onnx, onnxruntime and onnx-simplifier version number from requirments.txt file

### Debug Commands
```bash
# Check topic status
ros2 topic list
ros2 topic echo /output_detections
ros2 topic echo /cmd_vel

# Monitor node logs
ros2 node info /ugv_rover_tracking_node
```

## References

- [ByteTrack](https://github.com/FoundationVision/ByteTrack) for object tracking algorithm
- [NanoOwl](https://github.com/NVIDIA-AI-IOT/ROS2-NanoOWL) for object detection
- Isaac Sim for simulation environment
- ROS2 community for robotics framework 