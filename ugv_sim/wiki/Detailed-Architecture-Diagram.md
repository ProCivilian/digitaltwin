```mermaid
---
config:
  layout: dagre
---
flowchart TD
 subgraph Digital_Twin["Digital Twin"]
        ROS_Bridge["ROS 2 Bridge"]
        SimulatedRobot["Simulated UGV USD Model"]
        SimSensors["Simulated Sensors - Camera, LiDAR, IMU"]
        SimActuators["Simulated Actuators -Joints, Motors"]
  end
 subgraph Physical_Sensors["Physical Sensors"]
        PT_Cam["Pan-Tilt 5MP RGB Camera"]
        OAK_D["OAK-D Lite -RGB, Depth, IMU"]
        LidarPhys["Lidar Abstraction"]
  end
 subgraph HardwareAbstraction["Hardware/Simulation Sensor Data Abstraction Layer"]
        Camera["Camera Abstraction"]
        Lidar["Lidar Abstraction"]
        Stereo["Depth Abstraction"]
  end
 subgraph Sensor_Data_Preprocessing["Sensor_Data_Preprocessing"]
        ImageProc["isaac_ros_image_proc -Undistort, Resize"]
  end
 subgraph Object_Detection_and_Tracking["Object_Detection_and_Tracking"]
        Detector["isaac_ros_rt_detr -NanoOWL"]
        Filter["foused_object_extractor"]
        Tracker["Object Tracker - State Estimation"]
  end
 subgraph Localization_and_Scene_Understanding["3D Postion Extractor"]
        StereoProc["StereoProc"]
        LidarProc["LidarProc"]
        DepthFusion["Sensor_Fusion"]
  end
 subgraph Perception_Pipeline["Perception Pipeline"]
        Sensor_Data_Preprocessing
        Object_Detection_and_Tracking
        Localization_and_Scene_Understanding
  end
 subgraph Orchestrator["Orchestrator"]
        OrchestratorNode["Orchestrator"]
  end
 subgraph User_Interface_Layer["User_Interface_Layer"]
        UI["User Interface Node"]
  end
 subgraph Navigation["Navigation Planner/Controller"]
        Nav2Planner["UGV Motion Planner"]
        MotionPlanner["Pan-Tilt Motion Planner"]
  end
 subgraph HAL["UGV Rover Manipulation"]
        ESP32["ESP32 Sub-controller - Motor PID, IMU"]
        PanTiltServo["Pan-tilt Servo Controller"]
        UGV_Wheel_Servo["UGV Differential Drive Controller"]
  end
  subgraph Logger_Monitoring_Layer["Logging_Monitoring_Layer"]
        Logger["Logger"]
        Monitor["ResourceMonitor"]
        SimRealDeltaEvaluator["SimRealDeltaEvaluator "]
  end
  subgraph Sim2Real_Learning["Sim2Real Learning Layer"]
        DeltaIn["Sim2Real Delta"]
        RLAgent["Policy Adapter / RL Agent"]
  end
    SimulatedRobot -- Physics State --> SimActuators
    SimulatedRobot -- Scene Graph --> SimSensors
    SimSensors -- Publishes /sim/image_raw, /sim/scan, /sim/points --> ROS_Bridge
    ROS_Bridge -- Sim Camera Data --> Camera
    ROS_Bridge -- Sim Lidar Data --> Lidar
    ROS_Bridge -- Sim Depth Data --> Stereo
    PT_Cam -- Camera Data --> Camera
    OAK_D -- Depth Data --> Stereo
    LidarPhys -- Lidar Data --> Lidar
    Camera -- /pan_tilt_camera/rgb/image [] --> ImageProc
    ImageProc -- /pan_tilt_camera/rgb/image/processed [] --> Detector
    Detector -- /multiple_detected_objects [Detection2DArray] --> Filter
    Filter -- /single_detected_object [Detection2DArray] --> Tracker
    Tracker -- /tracked_object [Detection2D] --> StereoProc & LidarProc & OrchestratorNode
    Lidar -- /scan --> LidarProc
    Stereo -- /oak/depth/image_raw --> StereoProc
    Stereo -- /oak/camera_info --> StereoProc
    StereoProc -- /stereo_points [PointCloud2] --> DepthFusion
    LidarProc -- /lidar_points [PointCloud2] --> DepthFusion
    DepthFusion -- /tracked_object_pose [PoseStamped] --> OrchestratorNode
    UI -- /prompt [std_msgs/String] --> OrchestratorNode
    OrchestratorNode -- /target_description [vision_msgs/Detection2D] --> Detector
    OrchestratorNode -- /navigation_goal [geometry_msgs/PoseStamped] --> Nav2Planner
    OrchestratorNode -- /tracking_goal [tracked_object/Detection2D] --> MotionPlanner
    MotionPlanner -- /pan_tilt_goal [trajectory_msgs/JointTrajectory] --> PanTiltServo
    Nav2Planner -- /cmd_vel [Twist] --> UGV_Wheel_Servo
    UGV_Wheel_Servo -- Wheel Velocities --> ESP32
    ESP32 -- /odom [Odometry] --> Navigation
    ESP32 -- /tf [TFMessage] --> OrchestratorNode
    ROS_Bridge -- Subscribes to /cmd_vel, /pan_tilt_goal --> SimActuators
    ROS_Bridge -- Publishes /tf, /clock --> OrchestratorNode
    PanTiltServo -- Pan Tilt Current Angle --> OrchestratorNode & DepthFusion
    PanTiltServo --> ESP32
    SimRealDeltaEvaluator -- diff --> DeltaIn
    DeltaIn --> RLAgent
    RLAgent --> Nav2Planner
    RLAgent --> MotionPlanner
     ROS_Bridge:::simulation
     SimulatedRobot:::simulation
     SimSensors:::simulation
     SimActuators:::simulation
     PT_Cam:::physical
     OAK_D:::physical
     LidarPhys:::physical
     Camera:::abstraction
     Lidar:::abstraction
     Stereo:::abstraction
     ImageProc:::processing
     Detector:::processing
     Filter:::processing
     Tracker:::processing
     StereoProc:::processing
     LidarProc:::processing
     DepthFusion:::processing
     OrchestratorNode:::orchestrator_style
     UI:::interface
     Nav2Planner:::nav_control
     MotionPlanner:::nav_control
     ESP32:::physical
     PanTiltServo:::physical
     UGV_Wheel_Servo:::physical
     Logger:::log_monitoring 
     Monitor:::log_monitoring
     SimRealDeltaEvaluator:::log_monitoring
    classDef physical fill:#cde4ff,stroke:#6497b1,stroke-width:2px
    classDef simulation fill:#d5f0d5,stroke:#5c9e5c,stroke-width:2px
    classDef processing fill:#fff2cc,stroke:#d6b656,stroke-width:2px
    classDef abstraction fill:#e6e6e6,stroke:#808080,stroke-width:2px
    classDef interface fill:#f8cecc,stroke:#b85450,stroke-width:2px
    classDef orchestrator_style fill:#dae8fc,stroke:#6c8ebf,stroke-width:4px
    classDef nav_control fill:#e1d5e7,stroke:#9673a6,stroke-width:2px
    classDef log_monitoring fill:#dcd6f7,stroke:#a59aca,stroke-width:2px,color:#000000
    classDef simreal_learning fill:#e0f7fa,stroke:#26c6da,stroke-width:2px,color:#000
    classDef rl_agent fill:#f3e5f5,stroke:#ab47bc,stroke-width:2px,color:#000
    class DeltaIn simreal_learning
    class RLAgent rl_agent
    class Nav2Planner nav_control
    style Sensor_Data_Preprocessing fill:#fff9e6,stroke:#d6b656
    style Object_Detection_and_Tracking fill:#fff9e6,stroke:#d6b656
    style Localization_and_Scene_Understanding fill:#fff9e6,stroke:#d6b656
    style Navigation fill:#f6f2f8,stroke:#9673a6
    style Digital_Twin fill:#f2f8f2,stroke:#5c9e5c
    style Physical_Sensors fill:#f0f6ff,stroke:#6497b1
    style HardwareAbstraction fill:#f5f5f5,stroke:#808080
    style Perception_Pipeline fill:#fff9e6,stroke:#d6b656
    style Orchestrator fill:#f3f6fa,stroke:#6c8ebf
    style User_Interface_Layer fill:#fdeeee,stroke:#b85450
    style HAL fill:#f0f6ff,stroke:#6497b1
    style Logger_Monitoring_Layer fill:#e4defc,stroke:#a59aca

```