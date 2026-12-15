# UGV Rover Model and Sensor Parameters

## Robot Physical and Dynamic Properties

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Total Mass**             | 3.95                                  | kg         |
| **Center of Mass (CoM)**   | Automatically calculated by Isaac SDK | meters     |
| **Dimensions**             | 230.42 × 252.40 × 254.53             | mm (WxLxH) |

## Drivetrain and Mobility (Differential Drive)

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Wheel Diameter**         | 80                                    | mm         |
| **Wheelbase (Track Width)**| 178.21                                | mm         |
| **Wheel Mass**             | 0.207                                 | kg         |
| **Maximum Wheel RPM**      | 311                                   | RPM        |
| **Maximum Motor Torque**   | N/S                                   | N·m        |
| **Gear Ratio**             | N/S                                   | -          |

## Articulation (Pan-Tilt Unit)

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Joint Names**            | pt_base_link, pt_camera_link, pt_link1, pt_link2 | - |
| **Range of Motion (Pan)**  | 360                                  | degrees    |
| **Range of Motion (Tilt)** | 120                                  | degrees    |
| **Maximum Angular Velocity** | 270                                | degrees/s  |
| **Maximum Torque**         | 30                                    | kg·cm |

## Sensor Suite Specifications

### RGB Camera (Wide-Angle)

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Mount Point**            | pt_camera_link                       | -          |
| **Focal Length**           | N/S                                  | mm         |
| **Sensor Size**            | N/S                                  | -          |
| **Field of View (FOV)**    | 160                                  | degrees    |
| **Resolution**             | 5M                                   | pixels     |
| **Frame Rate (FPS)**       | N/S                                  | -          |
| **Distortion Model**       | N/S                                  | -          |

### Depth Camera (OAK-D Lite)

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Mount Point**            | 3d_camera_link                       | -          |
| **Stereo Baseline**        | 75                                    | mm         |
| **Field of View (FOV)**    | 81.3 (Color Cam), 85.6 (Monochrome)  | degrees    |
| **Resolution**             | 640 × 480                            | -          |
| **Operating Range**        | 0.8 ~ 9                               | meters     |
| **Depth Accuracy/Noise**   | <3m: 2%, 3-6m: 4%, 6-8m: 6%          | -          |

### IMU Specs

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Model**                  | BMI270                               | -          |
| **Accelerometer Update Rate** | 25Hz, 50Hz, 100Hz, 200Hz, 250Hz   | Hz         |
| **Gyroscope Update Rate**  | 25Hz, 50Hz, 100Hz, 200Hz, 250Hz      | Hz         |
| **Orientation**            | N/S
| **Dimensions**             | 91 × 28 × 17.55                      | mm (WxHxD) |
| **Weight**                 | 61                                   | grams      |

### 2D LIDAR (Lidar D500)

| Property                  | Value                                | Unit       |
|---------------------------|--------------------------------------|------------|
| **Mount Point**            | base_lidar_link                      | -          |
| **Scan Angle**             | 360                                  | degrees    |
| **Scan Rate**              | 6-13                                 | Hz         |
| **Angular Resolution**     | ≤0.72                                | degrees/step |
| **Number of Points per Scan** | 385-833                            | points     |
| **Detection Range**        | 0.03 ~ 12.00                         | meters     |

## Software and System

### ROS 2 Distribution

| Property                  | Value                                |
|---------------------------|--------------------------------------
| **ROS 2 Distribution**     | Humble                               |

### Key ROS Topic Names

| Topic Name                     | Description                          |
|---------------------------------|--------------------------------------|
| **Velocity Command Topic**      | `/cmd_vel`                           |
| **Joint State Topic (Pan-Tilt)**| `/pan_tilt_controller/command`      |
| **Sensor Data Topics**          | `/scan`, `/pan_tilt_camera/rgb/image`, `/oak/rgb/image_raw`, `/oak/depth/image_raw` |
