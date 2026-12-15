# [Isaac ROS Benchmark](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_benchmark)

## Overview

Isaac ROS Benchmark is a toolkit for evaluating the performance of NVIDIA-accelerated Isaac ROS packages. It provides configurations and scripts to benchmark ROS 2 graphs, enabling developers to measure throughput, latency, and utilization for real-time robotics applications. The benchmarking process is transparent and reproducible, with methods, configurations, and input data clearly specified so that results can be independently verified.

* **Supported Platforms:**
    * NVIDIA Jetson (AGX Orin, Orin NX, Orin Nano Super 8GB)
    * x86_64 systems with NVIDIA GPUs
    * ROS 2 Humble is required.
* **Development Environment:**
    * Recommended to use Isaac ROS Dev Docker images for streamlined setup and compatibility.
* **Datasets:**
    * Standardized datasets are used for benchmarking but are not downloaded by default. Instructions are provided to fetch these datasets as needed.

## Key Features

* **Performance Measurement:**
    - Evaluate latency, throughput (frames per second), and resource utilization.
* **Reproducibility:**
    - Benchmarking methods and configurations are documented for independent verification.
* **Extensibility:**
    - Designed to benchmark a variety of Isaac ROS nodes and graphs.


## Benchmark Results

Below are example benchmark results for select nodes and graphs, measured on different hardware platforms:


| Node/Graph | Input Size | x86_64 w/ RTX 4090 | AGX Orin | Orin NX | Orin Nano Super 8GB |
| :-- | :-- | :-- | :-- | :-- | :-- |
| RT-DETR Object Detection | 720p | 5.5 ms, 450 fps | 29 ms, 56.5 fps | 40 ms, 33.3 fps | 37 ms, 37.3 fps |
| Stereo Disparity | 1080p | 1.6 ms, 943 fps | 11 ms, 118 fps | 14 ms, 78.1 fps | 13 ms, 83.3 fps |

## Package Details

The Isaac ROS Benchmark repository includes:

* **isaac_ros_benchmark:**
Main package for benchmarking Isaac ROS graphs. Includes quickstart guides and troubleshooting resources.
* **isaac_ros_moveit_benchmark:**
Focused on benchmarking motion planning with MoveIt.

## Getting Started

1. **Clone the Repository:**

```bash
git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_benchmark.git
```

2. **Set Up Docker Environment:**
Follow the documentation to use the recommended Docker images for development and benchmarking.
3. **Download Benchmark Datasets:**
Refer to the repository instructions to fetch the required datasets.
4. **Run Benchmarks:**
Use provided scripts and configurations to execute benchmarks for your target nodes or graphs.

## References

1. [Isaac ROS Benchmark Documentation](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_benchmark/index.html)
2. [Isaac ROS Benchmark GitHub Repository](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_benchmark)
3. [Isaac Sim Benchmark](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/reference_material/benchmarks.html)
