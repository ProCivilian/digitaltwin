### Building the docker

1.  First you need to build the base image
2.  Set the Developer Environment following [here](https://nvidia-isaac-ros.github.io/getting_started/dev_env_setup.html)
3.  Build the base image by following [this](https://nvidia-isaac-ros.github.io/repositories_and_packages/isaac_ros_dnn_stereo_depth/isaac_ros_ess/index.html) only till you run the container using run_dev script 
4.  Open a terminal in the docker file directory
5.  Run command `docker build -t ess_ros_x86 .`

### Running the docker

1.  Run docker via command `docker run -it --rm --privileged --network=host  --ipc=host -v /tmp/.X11-unix:/tmp/.X11-unix -v $HOME/.Xauthority:/home/admin/.Xauthority:rw -e DISPLAY -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all -e ROS_DOMAIN_ID -e USER -e HOST_USER_UID=`id -u` -e HOST_USER_GID=`id -g` -v /home/$USER/ess_model:/workspaces/isaac_ros-ws/isaac_ros_assets/models/dnn_stereo_disparity -v /etc/localtime:/etc/localtime:ro --gpus all ess_ros_x86`
2.  Run docker with bash command `docker run -it --rm --privileged --network=host  --ipc=host -v /tmp/.X11-unix:/tmp/.X11-unix -v $HOME/.Xauthority:/home/admin/.Xauthority:rw -e DISPLAY -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all -e ROS_DOMAIN_ID -e USER -e HOST_USER_UID=`id -u` -e HOST_USER_GID=`id -g` -v /home/$USER/ess_model:/workspaces/isaac_ros-ws/isaac_ros_assets/models/dnn_stereo_disparity -v /etc/localtime:/etc/localtime:ro --gpus all ess_ros_x86 /bin/bash`