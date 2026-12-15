# Guide to Installing NVIDIA Isaac Sim and ROS 2

This guide will walk you through setting up NVIDIA's Isaac Sim and then connecting it to ROS2.

## Part 1: Installing NVIDIA Isaac Sim

Steps for Installing Nvidia Isaac Sim.

### Step 1: Check Your Computer

First, make sure your computer is up to the task. You'll need a good computer, especially a strong NVIDIA graphics card (GPU).

*   **Operating System:** Ubuntu 22.04 is best for using ROS 2.
*   **Graphics Card:** An NVIDIA RTX card is required (e.g., GeForce RTX 3070 or better).
*   **Drivers:** Make sure your NVIDIA drivers are up to date. You can get the latest from the [NVIDIA Drivers website](https://www.nvidia.com/Download/index.aspx).

### Step 2: Get the Nvidia Isaac Sim

[Download Nvidia Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/installation/download.html)

### Step 3: Install Isaac Sim

1.  For Workspace Installation
    ```bash
    mkdir ~/isaacsim
    cd ~/Downloads
    unzip "isaac-sim-standalone@4.5.0-rc.36+release.19112.f59b3005.gl.linux-x86_64.release.zip" -d ~/isaacsim
    cd ~/isaacsim
    ./post_install.sh
    ./isaac-sim.selector.sh
    ```
    
2.  [For AWS Deployment](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/installation/install_advanced_cloud_setup_aws.html).

## Part 2: Connecting Isaac Sim to ROS 2

Steps for installing ROS2 and connecting it with Nvidia Isaac Sim

### Step 1: Install ROS 2

If you don't already have it, you'll need to install ROS 2. For Ubuntu 22.04, the recommended version is "Humble".

*   **Follow the official guide:** The best way to install it is by following the step-by-step instructions on the [official ROS 2 Humble installation page](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html).

### Step 2: "Source" Your ROS 2 Installation
1.  Open a new terminal window.
2.  Type the following command and press Enter. This command needs to be run every time you open a new terminal to work with ROS 2.

    ```bash
    source /opt/ros/humble/setup.bash
    ```

*   **Optional** To avoid typing this every time, you can add this command to the end of your `~/.bashrc` file. This will run it automatically whenever you open a new terminal.

### Step 3: Enable the ROS 2 Bridge in Isaac Sim

The "ROS 2 Bridge" is an extension inside Isaac Sim that lets it talk to ROS 2.

1.  Launch **Isaac Sim**.
2.  In the top menu, go to **Window -> Extensions**.
3.  A new window will pop up. Search for **"ROS 2 Bridge"**.
4.  Click the toggle switch to enable it. You can also check "Autoload" to have it turn on automatically every time you start Isaac Sim.

### Step 4: Test the Connection

Now, let's make sure everything is working together. 

1.  **In Isaac Sim:** You can add a simple ROS 2 publisher to your scene. For example, add a "ROS2 Publish Clock" node. This will make Isaac Sim broadcast the simulation time.
2.  **In a Terminal:** Make sure you have sourced your ROS 2 setup (from Part 2, Step 2). Then, type the following command:

    ```bash
    ros2 topic list
    ```
    You should see a topic called `/clock` in the list. This means Isaac Sim is successfully publishing information to ROS 2! You can even see the time ticking with `ros2 topic echo /clock`.

## Detailed Setup Documentation
1. [Detailed guide for installing Nvidia Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/installation/index.html)
2. [Detailed guide for installing ROS2 with Nvidia Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/installation/install_ros.html)
3. [Detailed guide for testing Nvidia Isaac Sim with ROS2](https://docs.isaacsim.omniverse.nvidia.com/4.5.0/ros2_tutorials/tutorial_ros2_clock.html)
4. [Guide for setting up Hardware-in-loop configuration](https://github.com/NVIDIA-AI-IOT/isaac_demo)