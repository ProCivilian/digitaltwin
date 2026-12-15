"""
Main UGV Rover Tracking Node
Integrates all modules for object detection, tracking, and robot control
"""

import rclpy
from rclpy.node import Node
from vision_msgs.msg import Detection2DArray
from sensor_msgs.msg import PointCloud2, Image, CameraInfo, Imu
from std_msgs.msg import String
from rosgraph_msgs.msg import Clock
from geometry_msgs.msg import Twist
import numpy as np
from typing import Optional, Tuple

# Import our custom modules
from config.tracking_config import TrackingConfig, TopicConfig
from utils.coordinate_transformer import CoordinateTransformer
from tracking.object_tracker import ObjectTracker
from control.robot_controller import RobotController
from search.search_manager import SearchManager
from visualization.debug_visualizer import DebugVisualizer


class UGVRoverTrackingNode(Node):
    """
    Main UGV Rover Tracking Node
    
    This node integrates object detection, tracking, and robot control to enable
    autonomous object tracking using a UGV rover. It uses ByteTrack for smooth
    object tracking and implements 360-degree search functionality.
    """
    
    def __init__(self):
        """Initialize the UGV Rover Tracking Node"""
        super().__init__('ugv_rover_tracking_node')
        
        # Initialize all modules
        self.coordinate_transformer = CoordinateTransformer()
        self.object_tracker = ObjectTracker()
        self.robot_controller = RobotController()
        self.search_manager = SearchManager()
        self.debug_visualizer = DebugVisualizer()
        
        # Data storage
        self.last_detection = None
        self.depth_msg = None
        self.image_msg = None
        self.clock_received = False
        self.simulation_time = None
        
        # Input query tracking
        self.current_query = ""
        self.last_query = ""
        
        # Setup ROS subscriptions
        self._setup_subscriptions()
        
        # Setup ROS publishers
        self._setup_publishers()
        
        self.get_logger().info("UGV Rover Tracking Node initialized successfully")
    
    def _setup_subscriptions(self):
        """Setup all ROS subscriptions"""
        # Detection subscription
        self.subscription_det = self.create_subscription(
            Detection2DArray, TopicConfig.DETECTIONS_TOPIC, 
            self._detection_callback, 10)
        
        # Sensor subscriptions
        self.subscription_depth = self.create_subscription(
            Image, TopicConfig.DEPTH_TOPIC, 
            self._depth_callback, 10)
        
        self.subscription_image = self.create_subscription(
            Image, TopicConfig.IMAGE_TOPIC, 
            self._image_callback, 10)
        
        # Camera info subscription
        self.subscription_camera_info = self.create_subscription(
            CameraInfo, TopicConfig.CAMERA_INFO_TOPIC, 
            self._camera_info_callback, 10)
        
        # IMU subscription for rotation tracking
        self.subscription_imu = self.create_subscription(
            Imu, TopicConfig.IMU_TOPIC, 
            self._imu_callback, 10)
        
        # Clock subscription for simulation time
        self.subscription_clock = self.create_subscription(
            Clock, TopicConfig.CLOCK_TOPIC, 
            self._clock_callback, 10)
        
        # Input query subscription
        self.subscription_input_query = self.create_subscription(
            String, TopicConfig.INPUT_QUERY_TOPIC, 
            self._input_query_callback, 10)
    
    def _setup_publishers(self):
        """Setup all ROS publishers"""
        # Robot control publisher
        self.cmd_vel_publisher = self.create_publisher(
            Twist, TopicConfig.CMD_VEL_TOPIC, 10)
        
        # Debug image publisher
        self.debug_image_publisher = self.create_publisher(
            Image, TopicConfig.DEBUG_IMAGE_TOPIC, 10)
    
    def _detection_callback(self, msg: Detection2DArray):
        """
        Callback for object detections from NanoOwl
        
        Args:
            msg: Detection2DArray message containing detected objects
        """
    
        if self.search_manager.is_search_completed():
            if self.search_manager.get_search_state() == "found" or self.search_manager.get_search_state() == "stop":
                self.get_logger().info('Search completed')
                cmd_vel = self.robot_controller.stop_robot()
                self.cmd_vel_publisher.publish(cmd_vel)
                self.search_manager.set_search_state("idle")
        
        # Check if we have detections
        if len(msg.detections) == 0:
            self.get_logger().info('No detections received.')
            
            # Handle no detections
            should_continue_tracking = self.object_tracker.handle_no_detections()
            print(self.search_manager.get_search_state())
            if should_continue_tracking == 0:
                self.get_logger().info('Continuing search')
                self._start_search()
            elif should_continue_tracking == 2:
                self.get_logger().info('Starting search')
                # Start search if not already searching and not completed once
                if (self.search_manager.get_search_state() == "idle" and 
                        not self.search_manager.is_search_completed()):
                    self._start_search()

        else:
            # Object detected - stop search and start tracking
            if self.search_manager.get_search_state() == "searching":
                self.search_manager.stop_search()
                self.get_logger().info('Object found during search - starting tracking.')
            
            # Reset tracking state
            self.object_tracker.reset_tracking_state()
            
            # Convert detections to ByteTrack format
            detections = self.object_tracker.convert_detections_to_bytetrack_format(
                msg, self.coordinate_transformer.camera_info_received)
            
            # Update tracker
            if detections is not None:
                self.object_tracker.update_tracker(
                    detections, 
                    self.coordinate_transformer.height, 
                    self.coordinate_transformer.width)
            
            # Store last detection for fallback
            self.last_detection = msg.detections[0]
            
            # Process tracking if ready
            self._process_tracking()
    
    def _depth_callback(self, msg: Image):
        """
        Callback for depth image
        
        Args:
            msg: Depth image message
        """
        self.depth_msg = msg
    
    def _image_callback(self, msg: Image):
        """
        Callback for RGB image
        
        Args:
            msg: RGB image message
        """
        self.image_msg = msg
    
    def _camera_info_callback(self, msg: CameraInfo):
        """
        Callback for camera info to extract intrinsics
        
        Args:
            msg: CameraInfo message
        """
        if not self.coordinate_transformer.camera_info_received:
            # Extract camera matrix parameters
            fx = msg.k[0]  # focal length x
            fy = msg.k[4]  # focal length y
            cx = msg.k[2]  # principal point x
            cy = msg.k[5]  # principal point y
            width = msg.width
            height = msg.height
            
            # Set camera intrinsics
            self.coordinate_transformer.set_camera_intrinsics(fx, fy, cx, cy, width, height)
            
            self.get_logger().info(f'Camera intrinsics received: fx={fx:.2f}, fy={fy:.2f}, '
                                  f'cx={cx:.2f}, cy={cy:.2f}, '
                                  f'resolution={width}x{height}')
    
    def _imu_callback(self, msg: Imu):
        """
        Callback for IMU data for accurate rotation tracking
        
        Args:
            msg: IMU message
        """
        # Use simulation time if available, otherwise use system time
        if self.clock_received:
            current_time = self.simulation_time
        else:
            current_time = self.get_clock().now()
        
        # Update search manager with IMU data
        self.search_manager.update_imu_data(
            msg.orientation, 
            msg.angular_velocity.z, 
            current_time)
    
    def _clock_callback(self, msg: Clock):
        """
        Callback for clock data for simulation time
        
        Args:
            msg: Clock message
        """
        self.simulation_time = msg.clock
        self.clock_received = True
    
    def _input_query_callback(self, msg: String):
        """
        Callback for input query changes
        
        Args:
            msg: String message containing the new query
        """
        self.current_query = msg.data
        
        # Check if the query has changed
        if self.current_query != self.last_query:
            self.get_logger().info(f'New input query received: "{self.current_query}"')
            self.get_logger().info('Resetting search_completed_once flag to allow new search')
            
            # Update last query
            self.last_query = self.current_query
            
            # Start search if currently idle
            if self.search_manager.get_search_state() == "idle":
                self.get_logger().info('Starting search due to new query')
                self._start_search()
    
    def _start_search(self):
        """Start 360-degree search for objects"""
        current_time = self.get_clock().now()
        self.search_manager.start_search(current_time)
        
        # Send rotation command
        cmd_vel = self.robot_controller.start_search_rotation(
            self.search_manager.search_angular_velocity)
        self.cmd_vel_publisher.publish(cmd_vel)
    
    def _process_tracking(self):
        """
        Process object tracking and generate control commands
        """
        # Check if we have all required data
        if not self.depth_msg or not self.coordinate_transformer.camera_info_received:
            if not self.coordinate_transformer.camera_info_received:
                self.get_logger().warn('Waiting for camera_info to be received...')
            return
        
        # Don't process tracking if we're in search mode
        if self.search_manager.get_search_state() == "searching":
            self.depth_msg = None
            return
        
        # Get tracked object or use last detection
        tracked_object = self.object_tracker.get_current_tracked_object()
        
        if tracked_object:
            # Use tracked object
            bbox = tracked_object['bbox']  # [x1, y1, x2, y2]
            self.get_logger().info(f'Using tracked object {tracked_object["track_id"]}')
        elif self.last_detection:
            # Fallback to last detection
            bbox = self.last_detection.bbox
            cx1 = int(bbox.center.position.x)
            cy1 = int(bbox.center.position.y)
            w = int(bbox.size_x // 2)
            h = int(bbox.size_y // 2)
            bbox = [cx1 - w, cy1 - h, cx1 + w, cy1 + h]
            self.get_logger().info('Using last detection (no tracking)')
        else:
            return  # No object to track
        
        # Convert bbox to 3D world coordinates
        corners_3d = self.coordinate_transformer.bbox_to_world_coordinates(
            bbox, self.depth_msg)
        
        if corners_3d:
            self.get_logger().info(f"3D position: {corners_3d}")
            
            # Generate control commands
            cmd_vel = self.robot_controller.track_object(corners_3d[0])
            self.cmd_vel_publisher.publish(cmd_vel)
            
            # Publish debug visualization
            self._publish_debug_visualization(bbox, tracked_object)
        
        # Reset depth for next iteration
        self.depth_msg = None
    
    def _publish_debug_visualization(self, bbox, tracked_object):
        """
        Publish debug visualization
        
        Args:
            bbox: Current bounding box
            tracked_object: Currently tracked object info
        """
        if self.last_detection and tracked_object:
            # Draw both detection and tracked boxes
            self.debug_visualizer.draw_and_publish_boxes(
                self.image_msg,
                self.last_detection.bbox,
                tracked_object['bbox'],
                self.debug_image_publisher
            )
    
    def _continue_search_if_needed(self):
        """Continue search rotation if in search mode"""
        if self.search_manager.get_search_state() == "searching":
            # If IMU is available, use IMU-based tracking (handled in imu_callback)
            if self.search_manager.imu_received:
                # Just continue rotating, rotation tracking is handled by IMU
                cmd_vel = self.robot_controller.continue_search_rotation(
                    self.search_manager.search_angular_velocity)
                self.cmd_vel_publisher.publish(cmd_vel)
            else:
                # Fallback to time-based tracking
                current_time = self.get_clock().now()
                self.search_manager.continue_search_time_based(current_time)
                
                cmd_vel = self.robot_controller.continue_search_rotation(
                    self.search_manager.search_angular_velocity)
                self.cmd_vel_publisher.publish(cmd_vel)


def main(args=None):
    """Main function to run the UGV Rover Tracking Node"""
    rclpy.init(args=args)
    
    try:
        node = UGVRoverTrackingNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error in main: {e}")
    finally:
        if 'node' in locals():
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main() 
