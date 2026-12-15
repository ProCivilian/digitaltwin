#!/bin/bash


echo "Creating non-root container '${USERNAME}' for host user uid=${HOST_USER_UID}:gid=${HOST_USER_GID}"

if [ ! $(getent group ${HOST_USER_GID}) ]; then
  groupadd --gid ${HOST_USER_GID} ${USERNAME} &>/dev/null
else
  CONFLICTING_GROUP_NAME=`getent group ${HOST_USER_GID} | cut -d: -f1`
  groupmod -o --gid ${HOST_USER_GID} -n ${USERNAME} ${CONFLICTING_GROUP_NAME}
fi

if [ ! $(getent passwd ${HOST_USER_UID}) ]; then
  useradd --no-log-init --uid ${HOST_USER_UID} --gid ${HOST_USER_GID} -m ${USERNAME} &>/dev/null
else
  CONFLICTING_USER_NAME=`getent passwd ${HOST_USER_UID} | cut -d: -f1`
  usermod -l ${USERNAME} -u ${HOST_USER_UID} -m -d /home/${USERNAME} ${CONFLICTING_USER_NAME} &>/dev/null
  mkdir -p /home/${USERNAME}
  # Wipe files that may create issues for users with large uid numbers.
  rm -f /var/log/lastlog /var/log/faillog
fi

# Update 'admin' user
chown ${USERNAME}:${USERNAME} /home/${USERNAME}
echo ${USERNAME} ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/${USERNAME}
chmod 0440 /etc/sudoers.d/${USERNAME}
adduser ${USERNAME} video >/dev/null
adduser ${USERNAME} plugdev >/dev/null
adduser ${USERNAME} sudo  >/dev/null

# If jtop present, give the user access
if [ -S /run/jtop.sock ]; then
  JETSON_STATS_GID="$(stat -c %g /run/jtop.sock)"
  addgroup --gid ${JETSON_STATS_GID} jtop >/dev/null
  adduser ${USERNAME} jtop >/dev/null
fi

# Run all entrypoint additions
shopt -s nullglob
for addition in /usr/local/bin/scripts/entrypoint_additions/*.sh; do
  if [[ "${addition}" =~ ".user." ]]; then
    echo "Running entryrypoint extension: ${addition} as user ${USERNAME}"
    gosu ${USERNAME} ${addition}
  else
    echo "Sourcing entryrypoint extension: ${addition}"
    source ${addition}
  fi
done

# Restart udev daemon
service udev restart

set -e

# Setup ROS 2 environment
source /opt/ros/humble/setup.bash
if [ -f /workspaces/isaac_ros-ws/install/setup.bash ]; then
    source /workspaces/isaac_ros-ws/install/setup.bash
fi

# Define the path for the engine file and the data directory
ENGINE_DIR="/workspaces/isaac_ros-ws/src/ROS2-NanoOWL/data"
ENGINE_FILE_PATH="${ENGINE_DIR}/owl_image_encoder_patch32.engine"

# Check if the TensorRT engine file exists. If not, build it.
if [ ! -f "$ENGINE_FILE_PATH" ]; then
    echo "----------------------------------------------------------------"
    echo "TensorRT engine not found at ${ENGINE_FILE_PATH}."
    echo "Building engine for your specific GPU. This may take a while..."
    echo "----------------------------------------------------------------"

    # Create the data directory if it doesn't exist
    mkdir -p ${ENGINE_DIR}

    # Navigate to the nanoowl directory to run the build script
    cd /workspaces/isaac_ros-ws/src/nanoowl

    # Build the engine and place it in a temporary location first
    python3 -m nanoowl.build_image_encoder_engine /tmp/owl_image_encoder_patch32.engine

    # Move the engine to the persistent directory
    mv /tmp/owl_image_encoder_patch32.engine ${ENGINE_FILE_PATH}

    echo "----------------------------------------------------------------"
    echo "Engine build complete."
    echo "----------------------------------------------------------------"
else
    echo "Found existing TensorRT engine. Skipping build."
fi


# Execute the command specified by the user (e.g., "bash", "ros2 launch ...")
#exec "$@"
exec gosu ${USERNAME} "$@"