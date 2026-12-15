ARG BASE_IMAGE=civilianpro/isaac_ros_base:x86
FROM ${BASE_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive
WORKDIR /workspace

# ---------- APT packages ----------
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-pip python3-dev build-essential git curl \
        # ROS message types used by your code
        ros-humble-cv-bridge ros-humble-vision-msgs \
        ros-humble-image-transport \
        # runtime libs for OpenCV / GUI forwarding
        libgl1-mesa-glx libglib2.0-0 \
        # build helpers for lap / cython, etc.
        liblapack-dev libblas-dev && \
    rm -rf /var/lib/apt/lists/*

# ---------- Python dependencies ----------
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# ---------- ByteTrack ----------
COPY Byte_Track/ /opt/ByteTrack 
    # install ByteTrack's own deps
RUN pip install --no-cache-dir -r /opt/ByteTrack/requirements.txt && \
    # extra wheels that sometimes fail when pulled via requirements.txt
    pip install --no-cache-dir cython lap && \
    # editable install
    pip install --no-cache-dir -e /opt/ByteTrack
RUN cd /opt/ByteTrack/ && python3 setup.py develop && pip install cython_bbox

# ---------- application ----------
COPY basic_tracking/ /workspace/basic_tracking
ENV PYTHONPATH=/workspace/basic_tracking:$PYTHONPATH
WORKDIR /workspace/basic_tracking

# ---------- Entrypoint ----------
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash", "-c", "python3 ugv_tracking_node.py"]
