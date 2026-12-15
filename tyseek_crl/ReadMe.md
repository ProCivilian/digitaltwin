# Tyseek CRL — Open, Simulation-to-Real Community Robotics Labs for UGVs (and soon UAVs).

An open, simulation-to-real robotics platform where anyone can design and develop on digital twins, validate behaviors in rich scenarios, and then book time on real UGVs (and soon UAVs) to prove it on hardware. We remove the usual blockers—slow prototyping, fragmented workflows, and limited access to robots—so innovation is possible from anywhere.

Mission: Make advanced ground and aerial robotics accessible to civilians and researchers, while responsibly bridging civil and defense use cases through transparent, community-driven development.

-   [Run in Sim](./UGV_Rover/ReadMe.md)
-   [Book Remote Lab](https://calendly.com/civilian-info/30min)

## What is Tyseek CRL?

- Open digital twins → real robots: Build in high-fidelity simulation, iterate fast, then run the same ROS 2 graph on our lab hardware (UGVs today; UAVs next).

- Hardware-in-the-loop & scheduling: Validate against real sensors/actuators and book robots remotely through a simple calendar workflow.

- Scenario & multi-agent testing: Stress-test autonomy in complex, repeatable simulations before touching hardware.

- Global, community-driven labs: A distributed network of physical labs and contributors shaping the platform together.

## Features

### Oak D Lite with Depth Estimation

![Depth Estimation Oak D Lite](./media/RealDepthEstimationOakDLite.gif)

### UGV Rover Digital Twin

![UGV Rover Digital Twin](./media/DigitalTwin.gif)

### Object Detection

![Object Detection](./media/ObjectDetection.gif)

### Localization & Mapping

![Localization & Mapping](./media/VSLAM.gif)

### 3D Environment Reconstruction

![3D Environment Reconstruction](./media/3dEnvReconstruction.gif)

### Follow me in complex environments with Dynamic Collision Avoidance

![Follow Me](./media/CollisionAvoidancePathFollowing.gif)

## Quickstart UGV Rover Digital Twin in Simulation

1.  [Install Isaac Sim 4.5.0](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/installation/index.html)
2.  Open a terminal and launch Isaac Sim `cd isaacsim && ./isaac_sim.sh`
3.  [Download UGV Rover USD file UGV_Rover_Digital_Twin.usd](Link Placeholder)
4.  Go to File -> Open and select the UGV Rover USD File UGV_Rover_Digital_Twin.usd
5.  Run the Simulation by clicking on the play button
6.  Following ROS2 topics will become available 

        # IMU data (linear acceleration, angular velocity)
        /Imu                    # sensor_msgs/Imu
        # 2D laser scan data
        /sim/scan                            # sensor_msgs/LaserScan
        /sim/points                          # sensor_msgs/PointCloud2
        # Pan-tilt camera (IMX335-5MP)
        /PT_camera/camera_info           # sensor_msgs/CameraInfo
        /PT_camera/rgb                   # sensor_msgs/Image (5MP RGB stream)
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
        # UGV Rover Transform
        /tf                            # tf2_msgs/TFMessage
        # odometry with pose
        /odom                            # nav_msgs/Odometry
        # Velocity commands for differential drive
        /cmd_vel                         # geometry_msgs/Twist

        # Pan-tilt controller
        /pt_controller/joints            # sensor_msgs/JointState

## Remote Lab Access
- Starting Jan 2026
- [Book Remote Lab] (https://calendly.com/civilian-info/30min)

## Architecture diagram

![Architecture Diagram](./media/architecture_diagram.png "Architecture Diagram")

## License & open-core policy

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Roadmap & status

-   August-Septembe 2025 - Follow me in complex environments with Dynamic Collision Avoidance in Simulation
-   September-October 2025 - Follow me in complex environments with Dynamic Collision Avoidance on UGV Rover in reality
-   November-December 2025 - Person Voice Recognition with Command Following, more commands added like Follow Me, Go Home, Follow that
-   December-January 2025 - Acoustic localizaiton Ultrasonic
-   2026 - GPR Ground-penetrating radar 

## Who we are

We’re a hands-on group of roboticists, engineers, and educators building Tyseek CRL — the Community Robotics Lab. Our goal is to make advanced ground and aerial robotics accessible to civilians and researchers, while responsibly bridging civil and defense innovation through transparent, community-driven development.

What we’ve already shipped

- Digital twin in sim: Differential-drive UGV model with pan-tilt RGB camera, 360° LiDAR, and RGB-D depth; ROS 2 Bridge for Isaac-grade scenarios.

- Real hardware lab: UGV Rover with Jetson Orin + Depth Cam, safe remote access, logs, and E-stop.

- Perception & control: Nano Owl detection, ByteTrack multi-object tracking, depth+LiDAR fusion, and a ROS 2 follow-me node driving base motion and pan-tilt.

What we’re building next

- Multi-UGV orchestration and booking, usage quotas, and audit trails.

- Expanded model zoo (UGVs today, UAVs next) and scenario packs.

How we work

- Open-core: models, scenes, adapters, and ROS 2 nodes are open; select orchestration/ops modules remain proprietary for safety and sustainability.

- Community first: clear contribution guides, RFCs, and “good first issues” so newcomers can succeed.

Join us

- Try the sim, open a PR, book lab time, or help curate scenarios and datasets.

- Educators and labs: run workshops with our turnkey materials; we’ll support your cohort.

If you share our belief that robotics should be open, reproducible, and safe—welcome to CRL.

## Repository Layout

```
ugv_sim/
├── UGV_Rover/                 # Small GIFs & screenshots for README
├── UGV_Rover/                 # Complete UGV Rover digital twin
├── OAK_D_LITE/                # OAK-D Lite depth camera sensor
└── README.md                  
```
