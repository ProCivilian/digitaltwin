# UGV Rover Deployment with Docker Compose

This contains a Docker Compose setup for deploying a UGV (Unmanned Ground Vehicle) rover system that uses computer vision and ROS2 for autonomous object following in Isaac Sim.

## System Overview

The system consists of three main microservices:

1. **ESS Depth Estimation** - Estimates depth using stereo vision cameras
2. **NanoOWL Object Detection** - Detects objects based on text queries using OWL-ViT
3. **Basic Tracking** - Controls rover movement based on detection and depth data

### Pipeline Flow

```
Isaac Sim (USD file) → Stereo Camera → ESS Depth Estimation
                                    ↓
Query Input (/input_query) → NanoOWL Detection → Object Detection
                                               ↓
                         Basic Tracking ← Detection + Depth → Rover Movement
```

## Prerequisites

### Hardware Requirements
- NVIDIA GPU with CUDA support 
- x86_64 system (or ARM64 for Jetson deployment)

### Software Requirements
- Docker Engine (>= 20.10)
- Docker Compose (>= 2.0)
- NVIDIA Container Toolkit
- Isaac Sim (for simulation)
- ROS2 (for topic publishing)
- CUDA 12.6+ or Jetpack 6.1 or 6.2


## Installation & Setup

### 1. Clone and Setup
```bash
# Navigate to your desired directory
cd /path/to/Deploy
```

### 2. Configure Environment
Edit the `rover.env` file to match system configuration:

```bash
# For x86_64 systems (default)
ARCH_TAG=x86

# For ARM64 systems (Jetson)
ARCH_TAG=arm64

# Adjust paths if needed
ESS_MODEL_PATH=/home/${USER}/ess_model
NANO_OWL_ENGINE_PATH=/home/${USER}/nano_owl_engine
TORCHVISION_PATH=/home/${USER}/torchvision
```

### 3. Set Execute Permissions
```bash
chmod +x scripts/*.sh  # If you have any startup scripts
```

## Usage

### Running All Services

To start all three microservices:

```bash
# Using environment file
docker compose --env-file rover.env --profile all up 

# Or set environment variables inline
ARCH_TAG=x86 docker compose --profile all up
```

### Running Individual Services

You can enable/disable specific services using Docker Compose profiles:

#### ESS Depth Estimation Only
```bash
docker compose --env-file rover.env --profile ess-depth up -d
```

#### NanoOWL Detection Only
```bash
docker compose --env-file rover.env --profile nanoowl-detection up -d
```

#### Basic Tracking Only
```bash
docker compose --env-file rover.env --profile basic-tracking up -d
```

#### Multiple Services
```bash
# ESS + NanoOWL (without tracking)
docker compose --env-file rover.env --profile ess-depth --profile nanoowl-detection up -d
```

### Operating the Rover

1. **Start Isaac Sim** with your USD file
2. **Launch the services** using one of the commands above
3. **Set the query** for object detection:
   ```bash
   ros2 topic pub /input_query std_msgs/String 'data: a cone'
   ```
4. **Monitor the system** - The rover should start following the detected object

### Stopping Services

```bash
# Stop all services
docker compose down

# Stop and remove volumes
docker compose down -v

# Force stop and remove everything
docker compose down -v --remove-orphans
```

## Architecture Support

### Switching Between Architectures

#### For x86_64 Systems
```bash
# Update rover.env
ARCH_TAG=x86

# Restart services
docker compose down
docker compose --env-file rover.env --profile all up -d
```

#### For ARM64 Systems (Jetson)
```bash
# Update rover.env  
ARCH_TAG=arm64

# Restart services
docker compose down
docker compose --env-file rover.env --profile all up -d
```

## Monitoring & Debugging

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f basic-tracking
docker compose logs -f ess-depth
docker compose logs -f nanoowl-detection
```

### Check Service Status
```bash
docker compose ps
```

### Interactive Access
```bash
# Access a running container
docker exec -it rover_basic_tracking bash
docker exec -it rover_ess_depth bash
docker exec -it rover_nanoowl_detection bash
```

## ROS2 Topics

### Key Topics Used
- `/input_query` (std_msgs/String) - Text query for object detection
- Camera topics from Isaac Sim (stereo camera feeds)
- Detection output topics
- Robot control topics

### Useful ROS2 Commands
```bash
# List all topics
ros2 topic list

# Monitor a topic
ros2 topic echo /input_query

# Check topic info
ros2 topic info /input_query

# Set ROS domain
export ROS_DOMAIN_ID=0
```

## Troubleshooting

### Common Issues

#### NVIDIA Runtime Not Found
```bash
# Install NVIDIA Container Toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

#### X11 Display Issues
```bash
# Allow X11 forwarding
xhost +local:docker

# Check DISPLAY variable
echo $DISPLAY
```

#### Permission Issues
```bash
# Check user IDs match
id -u  # Should match HOST_USER_UID
id -g  # Should match HOST_USER_GID
```

#### Model Directory Issues
```bash
# Ensure directories exist and have correct permissions
ls -la ~/ess_model
ls -la ~/nano_owl_engine
ls -la ~/torchvision

# Fix permissions if needed
sudo chown -R $USER:$USER ~/ess_model ~/nano_owl_engine ~/torchvision
```

### Service-Specific Debugging

#### ESS Depth Service
- Check if stereo camera topics are publishing
- Verify ESS model files are in the correct location
- Monitor depth estimation output topics

#### NanoOWL Detection Service
- Verify query topic is being published correctly
- Check if input image topics are available
- Monitor detection output for bounding boxes

#### Basic Tracking Service
- Ensure both detection and depth data are available
- Check robot control topic publishing
- Verify Isaac Sim is receiving movement commands

## Configuration Files

- `docker-compose.yml` - Main Docker Compose configuration
- `rover.env` - Environment variables and paths
- `README.md` - This documentation


