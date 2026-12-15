# Integrating all sensors and actuators into a single UGV Rover USD file

## 1. Integrating the Sensors and Actuators    

1.  Open the [UGV Rover Base](../ugv-base/ugv_rover_base_updated.usd) USD File into Isaac Sim.
2.  Drag and Drop the [UGV Rover with Differential Drive](../differential-drive-integration/ugv_rover_differential_controller.usd) USD into the stage.
3.  Duplicate the Differential Controller graph and move it under the original UGV Rover prim.
4.  Delete the pasted UGV Rover with Differential Drive. Rename the duplicated graph accordingly.
5.  Drag and Drop the [Oak D Lite](../depth-camera-integration/oak-d-lite.usd) USD into the stage under the **ugv_rover -> base_footprint -> base_link -> 3d_camera_link** prim.
6.  Remove the ROS2 Clock and ROS2 TF graphs from the Oak D Lite Action Graphs as they will be common for all now and will be added under the **ugv_rover -> graphs** section.
7.  Drag and Drop the [UGV Rover with Lidar](../lidar-integration/ugv_rover_lidar.usd) USD into the stage.
8.  Duplicate the Lidar and its graph and move it under the original UGV Rover prim to the **base_lidar_link** as in the pasted USD asset.
9.  Delete the pasted UGV Rover with Lidar. Rename the duplicated graph and lidar accordingly.
10.  Drag and Drop the [UGV Rover with pan tilt articulation](../pan-tilt-articulation-controller/ugv_rover_with_pt_camera_integrated_ros_action_graph_pt_controller.usd) USD into the stage.
11.  Duplicate the pan tilt Action Graph and move it under the original UGV Rover prim.
12.  Delete the pasted UGV Rover with pan tilt actuation. Rename the duplicated graph accordingly.
13.  Drag and Drop the [UGV Rover with pan tilt Camera](../pan-tilt-camera-integration/ugv_rover_with_pt_camera_integrated_ros_action_graph.usd) USD into the stage.
14.  Duplicate the pan tilt Camera and its Action Graph and move it under the original UGV Rover prim.
15.  Delete the pasted UGV Rover with pan tilt camera. Rename the duplicated pan tilt camera and graph accordingly.

## 2. Adding IMU and Odometry Publisher to the UGV Rover

1.  Select **ugv_rover -> base_footprint -> base_link -> base_imu_link**. Go to **Create -> Sensors -> Imu**.
2.  Make sure there is a ROS Clock in Graphs.
3.  In the ROS_TF Action Graph, add Imu publisher and Odometry publisher as shown 
4.  Raw publish transform tree node should have parentframeid as **odom** and childframeid as **base_footprint**
5.  First Publish transform tree should have parent prim as **base_footprint** and target prims should be **Left Camera, Right Camera, RGB Camera, Oak D Lite Imu, base lidar link and base imu link**.
6.  Second Publish transform tree should have parent prim as **base_footprint** and target prim as **base_link**.
7.  Third Publish transform tree should have parent prim as **base_footprint** and target prims as all the wheel links and **pt_link1, pt_link2**
8. Fourth Publish transform tree should have **PT_Camera** as target prim and parent prim as **pt_link2**
![alt text](./OdometryImuAG.png)

## 3. Integration testing with all sensors

1.  Create a test environment like cone and cube around the ugv rover.
2. Start the simulation and visualize all the topics in rviz and monitor topics in rqt.
3. A sample USD file with environment already set is provided [here](./UGV_Rover_Digital_Twinw_with_environment.usd)

