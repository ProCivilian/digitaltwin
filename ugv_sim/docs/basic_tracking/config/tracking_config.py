"""
Configuration file for UGV Rover Tracking System
Contains all parameters and settings for object tracking and robot control
"""

class TrackingConfig:
    """Configuration class for tracking parameters"""
    
    # ByteTracker parameters
    TRACK_THRESH = 0.1
    TRACK_BUFFER = 30
    MATCH_THRESH = 0.1
    FRAME_RATE = 5
    MOT20 = True
    
    # Robot control parameters
    TARGET_DISTANCE = 2.0  # meters
    DISTANCE_TOLERANCE = 0.1  # meters
    ANGULAR_TOLERANCE = 0.3  # radians
    LINEAR_SPEED = 1.3  # m/s
    ANGULAR_SPEED = 15.0  # rad/s
    
    # Search parameters
    SEARCH_ANGULAR_VELOCITY = 5.0  # rad/s for search rotation
    SEARCH_COMPLETE_ANGLE = 2 * 3.14159  # 360 degrees in radians
    MAX_TRACK_LOST_FRAMES = 10  # Keep tracking for 10 frames after detection loss
    
    # Depth processing parameters
    DEPTH_METHOD = "center"  # "center", "median", "mean", "corners"
    
    # Safety limits
    MAX_DISTANCE = 100.0  # meters
    MAX_SIDE_OFFSET = 10.0  # meters
    MIN_DISTANCE = 0.1  # meters

class TopicConfig:
    """Configuration class for ROS topics"""
    
    # Input topics
    DETECTIONS_TOPIC = '/output_detections'
    DEPTH_TOPIC = '/depth'
    IMAGE_TOPIC = '/input_image'
    CAMERA_INFO_TOPIC = '/oak_d_lite/rgb_camera/camera_info'
    IMU_TOPIC = '/Imu'
    CLOCK_TOPIC = '/clock'
    INPUT_QUERY_TOPIC = '/input_query'
    
    # Output topics
    CMD_VEL_TOPIC = '/cmd_vel'
    DEBUG_IMAGE_TOPIC = '/debug/image' 