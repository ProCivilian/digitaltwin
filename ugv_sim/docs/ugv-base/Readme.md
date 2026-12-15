# Updating mesh and URDF, Importing into Isaac Sim and Adding Cylinderical Colliders

We need to modify the base link mesh of the ugv rover beacuse by default the base link mesh has the centre wheels integrated and has no joints leading to these wheels not rotating, wheels hitting the ground and leading to UGV Rover bumby movement and not being able to move in a straight line. 

## 1. Modifying the base_link mesh

1.  Download [blender](https://www.blender.org/download/)
2.  Open blender, select all the default meshes present and remove them
3.  Go to **File -> Import** and select the **ugv_ws/src/ugv_main/ugv_description/meshes/ugv_rover/base_link.stl**
4.  Select the imported mesh, go to edit mode by pressing **Tab**
5.  Switch to Face Select mode (3 key or use the top-left bar).
6.  Use Box Select (B key) or Lasso Select (Ctrl + Left Click) to select wheel faces.
7.  If needed, hover over one face of the wheel and press L (Select Linked) to auto-select the whole wheel.
8.  Hold Shift and repeat for the second wheel.
9.  With faces selected, press P → Separate by Selection.
10. Now you’ll have the wheels as a separate object — hide or delete them.
11. Go to File → Export → STL
12. Make sure only the cleaned object is selected before exporting.
13. Create a new project in blender and reimport the updated mesh file to validate if the wheels have been removed.
14. The updated base_link mesh is provided [here](./base_link.stl)

## 2. Modifying the URDF File

1.  Create two copies of wheel meshes. Select any one of the wheel meshes in **ugv_ws/src/ugv_main/ugv_description/meshes/ugv_rover** and name them **right_center_wheel_link.stl** and **left_center_wheel_link.stl**.
2.  Modify the URDF File to include the two centre wheel links and joints. The modified URDF file is provided [URDF](./ugv_rover_updated.urdf)

## 3. Converting URDF to USD

1. Replace any blank spaces or special characters in names of joints/links in the URDF file and corresponding names of mesh files to underscore as this is not supported by Nvidia Isaac
2.  Launch Nvidia Isaac and enable the isaacsim.asset.importer.urdf extension.
3.  Navigate to File → Import and select the UGV's URDF file. During import, several settings are crucial for a mobile robot
    *   **Model:** Select *Create in Stage* and Check *Set as Default Prim* and *Clear Stage on import* as it would be helpful in the future for ROS2 Integration and Reinforcement learning workflows.
    *   **Mobility:** Mark the robot's base link as *moveable*, not static.
    *   **Density**: Default density should be kept to 0 as we already have the mass defined in the URDF.
    *   **Ignore Mimic**: Check *ignore mimic* as we don't have anything identical
    *   **Joint & Drives:** Configure the joint drive types to match the real robot's control scheme. Set *Joint Configuration* to *Natural Frequency* as Waveshare do not provide stiffness and damping values for these joints so Nvidia Isaac will calculate them automatically based on mass/inertia values in URDF. Set *Driver type* to *Force* as it is closer to real world physics. The wheel joints should be set to *velocity drive*, as they are controlled by speed commands. The pan-tilt servo joints should be set to *position drive* for angle-based control. If the calculated values for stiffness and damping do not represent the real world robot movements then we would need to manually add them through trial and error.
    *   **Colliders:** Check *Convex Hull* as Collider Type as Convex Decomposition is computationally expensive. Allow Self Collision.
    *   **Importing and Visual Inspection**: Click import. From the top right of the scene, change Stage Lights to Grey Studio for visual inspection.
    *   **Physical Inspection**: Go to Tools → Physics → Physics Inspector. Select the robot default prim in the Stage Window and then click update icon in the Physics Inspector. The settings in the physics inspector can be messed around with to see the robot joint physics. Joint limits can also be set here.
    *   **Articulation Root**: This should be present with the base footprint. In the stage tab, add a filter to see which joint has the articulation root, if it is not with the base footprint then delete it and add it to the base footprint by right clicking on **base footprint → add → Physics → Articulation Root**.
4.  **Scene Setup:** After importing, ensure the scene contains a ground plane for the robot to drive on and a Physics Scene to enable physical simulation. Verify the imported robot's scale matches its real-world specifications. Finally, save the resulting scene as a USD file for easy reuse

## 4. Adding Cylinderical Wheel Colliders

The current wheel meshes are low poly meshes and collider Convex Hull is applied to them. This leads to the UGV Rover having a bumpy ride leading to UGV Rover not being able to move in a straight line correctly as these jerks cause it to deviate from the straight path. We need to remove the convex hull collider generated from the wheel mesh and replace it with a cyliderical collider which is round and better represents a wheel's collider physics.

1.  In the stage section, **colliders -> right_up_wheel_link**, Deactivate the mesh collider here.
2.  In the stage section, **visuals -> right_up_wheel_link** and activate the view for this mesh by clicking the eye icon.
3. Translate this **visuals -> right_up_wheel_link** to (0,0,1) or any coordinate of your choice so that it can be viewed correctly in the scene seperate from the UGV Rover
4.  In the stage section, **visuals -> right_up_wheel_link**. Click on **right_up_wheel_link** and **Create -> Shape -> Cylinder**.
5.  Translate this **colliders -> right_up_wheel_link** to (0,0,1) or any coordinate of your choice so that it can be viewed correctly in the scene seperate from the UGV Rover. This coordinate should be the same as the **visuals -> right_up_wheel_link** coordinate so that they align.
6.  Go to the eye icon in the view port and **Show by Type -> Physics -> Colliders -> Selected**. The collider will appear in the view port now.  
7.  Apply Orientation (-90, 0, 0) and Scale (0.08, 0.08, 0.0425) to the created cylinder.
8.  Duplicate this collider 5 times and move it to the remaining 5 wheels.
9.  Deavtivate the wheel mesh in the remaining 5 wheels.
10. Translate the **colliders -> right_up_wheel_link** and **visuals -> right_up_wheel_link** to their original position and turn of the display for **visuals -> right_up_wheel_link**.
11.  Now when you select any of the colliders for a wheel link, it should be a cyliderical collider.
12. The updated USD file with cylinderical wheel colliders is provided [here](./ugv_rover_base_updated.usd)

## 5. Testing the Updated UGV Rover movement

1.  Follow the [Differential Drive Integration](../differential-drive-integration/readme.md) tutorial to integrate a differential drive and test the UGV Rover movement.

## 6. References

1.  [Detailed-Specs-and-Limitations-of-UGV-Rover](https://github.com/tyseek/ugv_sim/wiki/Detailed-Specs-and-Limitations-of-UGV-Rover)
2.  [UGV-Full-Digital-Twin-Creation-Steps](https://github.com/tyseek/ugv_sim/wiki/UGV-Full-Digital-Twin-Creation-Steps)
3.  [Setup-Guide](https://github.com/tyseek/ugv_sim/wiki/Setup-Guide)
4.  [UGV-Rover-Model-and-Sensor-Parameters](https://github.com/tyseek/ugv_sim/wiki/UGV-Rover-Model-and-Sensor-Parameters)