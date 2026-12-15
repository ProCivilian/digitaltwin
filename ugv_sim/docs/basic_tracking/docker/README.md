# UGV Rover Tracking System - Docker Setup

A containerized autonomous object tracking system using a UGV rover. This system integrates object detection from NanoOwl, smooth tracking using ByteTrack, and intelligent robot control with 360-degree search functionality.

## Overview

This project provides a complete Docker containerization of the UGV Rover Tracking System, built on ROS2 Humble with NVIDIA GPU support for real-time object detection and tracking.

## System Requirements
### Software Prerequisites
- Ubuntu 22.04+ or compatible Linux distribution
- Docker Engine 20.10+
- NVIDIA Container Runtime (nvidia-docker2)
- NVIDIA GPU drivers (compatible with CUDA)
- X11 server (for GUI applications)
- CUDA 12.6+

## Installation

### 1. Install Docker
```bash
# Update package index
sudo apt-get update

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Install NVIDIA Container Runtime
```bash
# Add NVIDIA GPG key and repository
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

# Install nvidia-docker2
sudo apt-get update
sudo apt-get install -y nvidia-docker2

# Restart Docker daemon
sudo systemctl restart docker
```

### 3. Verify NVIDIA Docker Setup
```bash
# Test NVIDIA container runtime
docker run --rm --gpus all nvidia/cuda:12.6-base nvidia-smi
```

## Building the Docker Image

### Build the Image
```bash
# Navigate to project directory
cd /path/to/basic_tracking/docker

# Build the Docker image
docker build -t civilianpro/basic_tracking_ugv_rover:x86 .
```

## Running the Docker Container

### Environment Setup
```bash
# Set environment variables
export ROS_DOMAIN_ID=0  # Set your ROS domain ID
export NVIDIA_VISIBLE_DEVICES=all
export NVIDIA_DRIVER_CAPABILITIES=all

# Get user IDs
export HOST_USER_UID=$(id -u)
export HOST_USER_GID=$(id -g)
export USERNAME=admin  # Or your preferred username
```

### Basic Run Command
```bash
docker run -it --rm \
  --privileged \
  --network=host \
  --ipc=host \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v $HOME/.Xauthority:/home/admin/.Xauthority:rw \
  -e DISPLAY \
  -e NVIDIA_VISIBLE_DEVICES=all \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -e ROS_DOMAIN_ID \
  -e USERNAME=admin \
  -e HOST_USER_UID=$(id -u) \
  -e HOST_USER_GID=$(id -g) \
  -v /etc/localtime:/etc/localtime:ro \
  --runtime nvidia \
  civilianpro/basic_tracking_ugv_rover:x86
```

### Parameter Explanation

| Parameter | Purpose |
|-----------|---------|
| `--privileged` | Provides access to hardware devices (cameras, IMU, etc.) |
| `--network=host` | Uses host networking for ROS2 topic communication |
| `--ipc=host` | Enables shared memory for efficient data transfer |
| `-v /tmp/.X11-unix:/tmp/.X11-unix` | Mounts X11 socket for GUI applications |
| `-v $HOME/.Xauthority:/home/admin/.Xauthority:rw` | X11 authentication for GUI |
| `-e DISPLAY` | Sets display environment for GUI applications |
| `-e NVIDIA_VISIBLE_DEVICES=all` | Makes all NVIDIA GPUs available |
| `-e NVIDIA_DRIVER_CAPABILITIES=all` | Enables all NVIDIA capabilities |
| `-e ROS_DOMAIN_ID` | Sets ROS2 domain ID for topic isolation |
| `-e USERNAME=admin` | Sets container username |
| `-e HOST_USER_UID` | Maps host user ID to container |
| `-e HOST_USER_GID` | Maps host group ID to container |
| `-v /etc/localtime:/etc/localtime:ro` | Syncs container time with host |
| `--runtime nvidia` | Enables NVIDIA GPU runtime |

### Development Mode (with Code Mounting)
```bash
# Mount your code for development
docker run -it --rm \
  --privileged \
  --network=host \
  --ipc=host \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v $HOME/.Xauthority:/home/admin/.Xauthority:rw \
  -v $(pwd)/basic_tracking:/workspace/basic_tracking \
  -e DISPLAY \
  -e NVIDIA_VISIBLE_DEVICES=all \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -e ROS_DOMAIN_ID \
  -e USERNAME=admin \
  -e HOST_USER_UID=$(id -u) \
  -e HOST_USER_GID=$(id -g) \
  -v /etc/localtime:/etc/localtime:ro \
  --runtime nvidia \
  civilianpro/basic_tracking_ugv_rover:x86
```

### Running with Custom Command
```bash
# Run with bash shell instead of default application
docker run -it --rm \
  --privileged \
  --network=host \
  --ipc=host \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v $HOME/.Xauthority:/home/admin/.Xauthority:rw \
  -e DISPLAY \
  -e NVIDIA_VISIBLE_DEVICES=all \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -e ROS_DOMAIN_ID \
  -e USERNAME=admin \
  -e HOST_USER_UID=$(id -u) \
  -e HOST_USER_GID=$(id -g) \
  -v /etc/localtime:/etc/localtime:ro \
  --runtime nvidia \
  civilianpro/basic_tracking_ugv_rover:x86 \
  bash
```

## Application Usage

### Default Startup
By default, the container runs the main tracking application:
```bash
python3 ugv_tracking_node.py
```

### Manual Startup Options
```bash
# Inside the container, you can run:

# With dependency checking
python3 launch_tracking.py

# Direct execution
python3 ugv_tracking_node.py

# Interactive mode
bash
```

### ROS2 Topic Verification
```bash
# Inside the container, verify ROS2 topics:
ros2 topic list
ros2 topic echo /output_detections
ros2 topic echo /cmd_vel
```

## Configuration

### Application Configuration
Modify parameters in `/workspace/basic_tracking/config/tracking_config.py`:
```python
class TrackingConfig:
    TARGET_DISTANCE = 2.0      # Target distance from object (meters)
    LINEAR_SPEED = 1.3         # Maximum linear speed (m/s)
    ANGULAR_SPEED = 15.0       # Maximum angular speed (rad/s)
    SEARCH_ANGULAR_VELOCITY = 5.0  # Search rotation speed (rad/s)
```

### Required ROS2 Topics
Ensure these topics are available on your ROS2 network:
- `/output_detections` - Object detections from NanoOwl
- `/depth` - Depth image from stereo camera
- `/input_image` - RGB image
- `/oak_d_lite/rgb_camera/camera_info` - Camera intrinsics
- `/Imu` - IMU data for rotation tracking
- `/input_query` - Object search queries

## Troubleshooting

### Common Issues

#### 1. Docker Build Fails
```bash
# Check Docker daemon is running
sudo systemctl status docker

# Clean Docker build cache
docker system prune -a

# Rebuild with no cache
docker build --no-cache -t civilianpro/basic_tracking_ugv_rover:x86 .
```

#### 2. NVIDIA Runtime Issues
```bash
# Check NVIDIA runtime installation
docker info | grep nvidia

# Test NVIDIA access
docker run --rm --gpus all nvidia/cuda:11.0-base nvidia-smi

# Restart Docker daemon
sudo systemctl restart docker
```

#### 3. X11 Display Issues
```bash
# Allow X11 connections
xhost +local:docker

# Check display variable
echo $DISPLAY

# Test X11 forwarding
docker run --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix ubuntu:20.04 apt update && apt install -y x11-apps && xclock
```

#### 4. Permission Issues
```bash
# Fix X11 authorization permissions
sudo chown $USER:$USER $HOME/.Xauthority

# Ensure user is in docker group
groups $USER
```

#### 5. ROS2 Topic Communication Issues
```bash
# Check ROS_DOMAIN_ID consistency
echo $ROS_DOMAIN_ID

# Verify network access
docker run --rm --network=host ros:humble-desktop ros2 topic list

# Check host ROS2 installation
ros2 topic list
```

#### 6. Container User Issues
```bash
# If user creation fails, check host user ID conflicts
id -u
id -g

# Run as root temporarily for debugging
docker run ... -e USERNAME=root ...
```

### Performance Optimization

#### GPU Memory
```bash
# Limit GPU memory usage if needed
-e NVIDIA_VISIBLE_DEVICES=0  # Use only GPU 0
```

#### Network Performance
```bash
# Use host networking for better performance
--network=host
```

### Debugging Commands

#### Container Inspection
```bash
# Check running containers
docker ps

# Inspect container
docker inspect <container_id>

# View container logs
docker logs <container_id>
```

#### Resource Monitoring
```bash
# Monitor resource usage
docker stats

# Check GPU usage inside container
nvidia-smi
```
## References

- [Docker Documentation](https://docs.docker.com/)
- [NVIDIA Container Runtime](https://github.com/NVIDIA/nvidia-container-runtime)
- [ROS2 Documentation](https://docs.ros.org/en/humble/)
- [ByteTrack](https://github.com/FoundationVision/ByteTrack)
- [NVIDIA Isaac ROS](https://github.com/NVIDIA-ISAAC-ROS)
