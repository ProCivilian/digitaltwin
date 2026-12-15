# Use a base image with ROS 2 Humble and Isaac ROS development environment
FROM isaac_ros_dev-x86_64 

# Set up the ROS 2 workspace
WORKDIR /workspaces/isaac_ros-ws

# Clone the required repositories
RUN git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_common.git src/isaac_ros_common && \
    git clone https://github.com/NVIDIA-AI-IOT/ROS2-NanoOWL.git src/ROS2-NanoOWL && \
    git clone https://github.com/NVIDIA-AI-IOT/nanoowl.git src/nanoowl && \
    git clone https://github.com/NVIDIA-AI-IOT/torch2trt.git src/torch2trt && \
    git clone --branch humble https://github.com/ros2/demos.git src/demos

# Install dependencies
RUN apt-get update && apt-get install -y \
    python3-libnvinfer-dev 

# Install python dependencies
RUN pip install --upgrade pip && \
    pip install \
    transformers \
    matplotlib \
    numpy


# Install torchvision (assuming PyTorch 1.13, change branch if needed)
RUN cd src && \
    git clone --branch v0.22.1 https://github.com/pytorch/vision.git && \
    cd vision && \
    TORCH_CUDA_ARCH_LIST="7.5 8.6" FORCE_CUDA=1 pip install --no-cache-dir . && \
    cd ../..

# Install torch2trt and NanoOWL
RUN cd src/torch2trt && pip install . && \
    cd ../../src/nanoowl && pip install .

# Build the image_tools package
RUN cd /workspaces/isaac_ros-ws && \
    . /opt/ros/humble/setup.sh && \
    colcon build --symlink-install --packages-select image_tools

# Build ros2_nanoowl
RUN . install/setup.sh && \
    colcon build --symlink-install --packages-select ros2_nanoowl

# Set up the entrypoint
COPY ./entrypoint.sh /ros_entrypoint.sh
RUN chmod +x /ros_entrypoint.sh
ENTRYPOINT ["/ros_entrypoint.sh"]
CMD ["bash", "-c", "ros2 launch ros2_nanoowl nano_owl_example.launch.py thresholds:=0.1 image_encoder_engine:='/workspaces/isaac_ros-ws/src/ROS2-NanoOWL/data/owl_image_encoder_patch32.engine'"]
