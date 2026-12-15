
```mermaid
---
config:
  layout: fixed
---
flowchart TD
 subgraph User_Interface_Layer["User Interface Layer"]
        UI["UI"]
  end
 subgraph Task_Motion_Intelligence["Task & Motion Intelligence"]
        Orchestrator["Orchestrator"]
        MotionPlanner["MotionPlanner"]
  end
 subgraph Perception_Pipeline["Perception Pipeline"]
        Sensor_Data_Preprocessing["Sensor_Data_Preprocessing"]
        Object_Detection_and_Tracking["Object_Detection_and_Tracking"]
        Localization_and_Scene_Understanding["Localization_and_Scene_Understanding"]
  end
 subgraph Navigation["Navigation"]
        Nav2Planner["Nav2Planner"]
        Nav2Controller["Nav2Controller"]
        Nav2Costmap["Nav2Costmap"]
  end
 subgraph Platform_Control_Abstraction["Platform Control Abstraction"]
        UGV_Driver["UGV_Driver"]
  end
 subgraph Base["UGV Base Manipulation"]
        MoveItServo["WheelsServo"]
  end
 subgraph PAN["UGV PAN Tilt Manipulation"]
        PanTiltServo["PanTiltServo"]
  end
 subgraph HAL["Hardware Abstraction Layer (HAL)"]
        ESP32["ESP32"]
        Base
        PAN
  end
 subgraph Digital_Twin["Digital Twin"]
        ROS_Bridge["ROS_Bridge"]
        SimulatedRobot["SimulatedRobot"]
        SimSensors["SimSensors"]
        SimActuators["SimActuators"]
  end
 subgraph Physical_Sensors["Physical Sensors"]
        PT_Cam["PT_Cam"]
        OAK_D["OAK_D"]
        Lidar["Lidar"]
  end
    UI --> Orchestrator
    UI -- Prompt --> Perception_Pipeline
    Orchestrator --> MotionPlanner
    MotionPlanner --> Navigation
    Navigation --> Platform_Control_Abstraction & Digital_Twin
    Platform_Control_Abstraction --> HAL
    PAN --> Perception_Pipeline
    Physical_Sensors --> Perception_Pipeline
    Perception_Pipeline --> Task_Motion_Intelligence
    Digital_Twin --> Perception_Pipeline & Platform_Control_Abstraction & Task_Motion_Intelligence
```