import rclpy
from rclpy.node import Node
from vision_msgs.msg import Detection2DArray
from sensor_msgs.msg import PointCloud2, Image, CameraInfo
import sensor_msgs_py.point_cloud2 as pc2
import numpy as np
from cv_bridge import CvBridge
import cv2
from geometry_msgs.msg import Twist
from yolox.tracker.byte_tracker import BYTETracker



# Tracking config (you can tweak these)
tracker_config = {
    "track_thresh": 0.5,
    "track_buffer": 30,
    "match_thresh": 0.8,
    "frame_rate": 30,
    "mot20": False
}
tracker = BYTETracker(tracker_config, frame_rate=30)


class DetectionProcessor(Node):
    def __init__(self):
        super().__init__('detection_processor')

        self.subscription_det = self.create_subscription(
            Detection2DArray, '/output_detections', self.detection_callback, 10)

        self.subscription_depth1 = self.create_subscription(
            Image , '/depth', self.depth1_callback, 10)

        # Subscribe to camera_info topic
        self.subscription_camera_info = self.create_subscription(
            CameraInfo, '/oak_d_lite/rgb_camera/camera_info', self.camera_info_callback, 10)

        # Create cmd_vel publisher for robot control
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.last_detection = None
        self.depth1 = None

        # Camera intrinsics (will be updated from camera_info topic)
        self.fx = None
        self.fy = None
        self.cx = None
        self.cy = None
        self.width = None
        self.height = None
        self.camera_info_received = False

        # Tracking parameters
        self.target_distance = 2  # meters
        self.distance_tolerance = 0.1  # meters
        self.angular_tolerance = 0.1  # radians
        self.linear_speed = 1.3  # m/s
        self.angular_speed = 15.0  # rad/s
        self.tracking_enabled = True

    def detection_callback(self, msg):

        if len(msg.detections) == 0:
            self.get_logger().info('No detections.')
            # Stop the robot when no object is detected
            self.stop_robot()
            return
        self.last_detection = msg.detections[0]
        self.process_if_ready()

    def camera_info_callback(self, msg):
        """Extract camera intrinsics from camera_info message"""
        if not self.camera_info_received:
            # Extract camera matrix parameters
            self.fx = msg.k[0]  # focal length x
            self.fy = msg.k[4]  # focal length y
            self.cx = msg.k[2]  # principal point x
            self.cy = msg.k[5]  # principal point y
            self.width = msg.width
            self.height = msg.height
            
            self.camera_info_received = True
            self.get_logger().info(f'Camera intrinsics received: fx={self.fx:.2f}, fy={self.fy:.2f}, '
                                  f'cx={self.cx:.2f}, cy={self.cy:.2f}, '
                                  f'resolution={self.width}x{self.height}')

    def depth1_callback(self, msg):
        self.depth1 = msg
        self.process_if_ready()
        
    def extract_depth_from_ros_image(self, depth_msg):
        """Convert ROS2 depth image to numpy array"""
        bridge = CvBridge()
        
        # Convert to OpenCV format - common depth encodings:
        if depth_msg.encoding == "16UC1":
            depth_image = bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
            # Convert to meters if needed (usually in mm for 16UC1)
            depth_image = depth_image.astype(np.float32) / 1000.0
        
        elif depth_msg.encoding == "32FC1":
            depth_image = bridge.imgmsg_to_cv2(depth_msg, desired_encoding="32FC1")
        
        elif depth_msg.encoding == "mono16":
            depth_image = bridge.imgmsg_to_cv2(depth_msg, "mono16")
            depth_image = depth_image.astype(np.float32) / 1000.0
        
        else:
            depth_image = bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
        
        return depth_image

    def get_depth_for_bbox(self, bbox, depth_image, rgb_resolution, depth_resolution):
        """
        Extract depth values for bounding box with resolution scaling
        
        Args:
            bbox: (x1, y1, x2, y2) in RGB image coordinates
            depth_image: numpy array from depth sensor
            rgb_resolution: (width, height) of RGB image
            depth_resolution: (width, height) of depth image
        """
        
        # Calculate scaling factors
        scale_x = depth_resolution[0] / rgb_resolution[0]
        scale_y = depth_resolution[1] / rgb_resolution[1]
        
        # Scale bounding box to depth image coordinates
        x1, y1, x2, y2 = bbox
        x1_depth = int(x1 * scale_x)
        y1_depth = int(y1 * scale_y)
        x2_depth = int(x2 * scale_x)
        y2_depth = int(y2 * scale_y)
        
        # Ensure coordinates are within depth image bounds
        x1_depth = max(0, min(x1_depth, depth_image.shape[1] - 1))
        y1_depth = max(0, min(y1_depth, depth_image.shape[0] - 1))
        x2_depth = max(0, min(x2_depth, depth_image.shape[1] - 1))
        y2_depth = max(0, min(y2_depth, depth_image.shape[0] - 1))
        
        return x1_depth, y1_depth, x2_depth, y2_depth

    def get_bbox_depth(self, bbox_depth_coords, depth_image, method="median"):
        """
        Extract depth value from bounding box region
        
        Methods:
            - "center": Use center point depth
            - "median": Use median of valid depths in ROI
            - "mean": Use mean of valid depths in ROI
            - "corners": Return depths at 4 corners
        """
        x1, y1, x2, y2 = bbox_depth_coords
        
        if method == "center":
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            return depth_image[center_y, center_x]
        
        elif method == "median":
            roi = depth_image[y1:y2, x1:x2]
            valid_depths = roi[roi > 0]  # Remove invalid (0) depths
            if len(valid_depths) > 0:
                return np.median(valid_depths)
            else:
                return 0.0
        
        elif method == "mean":
            roi = depth_image[y1:y2, x1:x2]
            valid_depths = roi[roi > 0]
            if len(valid_depths) > 0:
                return np.mean(valid_depths)
            else:
                return 0.0
        
        elif method == "corners":
            corners = [
                depth_image[y1, x1],  # top-left
                depth_image[y1, x2],  # top-right
                depth_image[y2, x2],  # bottom-right
                depth_image[y2, x1]   # bottom-left
            ]
            return corners

    def bbox_to_world_with_ros_depth(self, bbox):
        """
        Complete pipeline to convert bbox to world coordinates
        """
        # Check if camera intrinsics are available
        if not self.camera_info_received:
            self.get_logger().error('Camera intrinsics not yet received. Cannot process bbox.')
            return None
            
        depth_msg = self.depth1

        # Extract depth image
        depth_array = self.extract_depth_from_ros_image(depth_msg)
        
        # Get image resolutions
        rgb_resolution = (self.width, self.height)    ## rgb camera resolution
        depth_resolution = (depth_msg.width, depth_msg.height)
        
        # Scale bounding box to depth image coordinates
        bbox_depth = self.get_depth_for_bbox(bbox, depth_array, rgb_resolution, depth_resolution)
        
        # Get depth value (using median for robustness)
        depth_value = self.get_bbox_depth(bbox_depth, depth_array, method="center")

        if depth_value <= 0:
            return None  # Invalid depth
        
        # Convert bbox corners to world coordinates
        x1, y1, x2, y2 = bbox  # Original RGB coordinates
        cx1 = (x1+x2)//2
        cy1 = (y1+y2)//2
        
        # Scale camera intrinsics if needed
        fx_scaled = self.fx * (rgb_resolution[0] / depth_resolution[0])
        fy_scaled = self.fy * (rgb_resolution[1] / depth_resolution[1])
        cx_scaled = self.cx * (rgb_resolution[0] / depth_resolution[0])
        cy_scaled = self.cy * (rgb_resolution[1] / depth_resolution[1])
        
        # Convert corners to 3D
        corners_3d = []
        Y = (cx1 - self.cx) * depth_value / self.fx
        Z = (cy1 - self.cy) * depth_value / self.fy
        X = depth_value
        corners_3d.append((X, Y, Z))
        
        return corners_3d

    def track_object(self, object_3d_position):
        """
        Track object and maintain target distance using differential drive control
        
        Args:
            object_3d_position: (X, Y, Z) tuple where:
                X: distance from camera (depth)
                Y: horizontal offset (left/right)
                Z: vertical offset (up/down) - not used for ground robot
        """
        if not self.tracking_enabled or object_3d_position is None:
            # Stop the robot if no object or tracking disabled
            self.stop_robot()
            return

        X, Y, Z = object_3d_position[0]  # Extract from the list returned by bbox_to_world_with_ros_depth
        
        # Safety checks
        if X <= 0 or abs(X) > 10.0:  # Invalid or too far distance
            self.get_logger().warn(f'Invalid distance detected: {X}m')
            self.stop_robot()
            return
        
        if abs(Y) > 5.0:  # Object too far to the side
            self.get_logger().warn(f'Object too far to the side: {Y}m')
            self.stop_robot()
            return
        
        # Calculate current distance and angular error
        current_distance = X  # X is the depth/distance
        angular_error = Y / X  # Y/X gives us the angle (small angle approximation)
        
        # Create Twist message
        cmd_vel = Twist()
        
        # Distance control (linear velocity)
        distance_error = current_distance - self.target_distance
        if abs(distance_error) > self.distance_tolerance:
            # Move forward/backward based on distance
            if distance_error > 0:
                # Too far, move forward
                cmd_vel.linear.x = min(self.linear_speed, abs(distance_error) * 5.0)
            else:
                # Too close, move backward
                cmd_vel.linear.x = -min(self.linear_speed, abs(distance_error) * 5.0)
        else:
            cmd_vel.linear.x = 0.0
        
        # Angular control (angular velocity)
        if abs(angular_error) > self.angular_tolerance:
            # Turn to center the object
            if angular_error > 0:
                # Object is to the right, turn right
                cmd_vel.angular.z = min(self.angular_speed, abs(angular_error) * 15.0)
            else:
                # Object is to the left, turn left
                cmd_vel.angular.z = -min(self.angular_speed, abs(angular_error) * 15.0)
        else:
            cmd_vel.angular.z = 0.0
        
        # Publish the command
        self.cmd_vel_publisher.publish(cmd_vel)
        
        # Log tracking info
        self.get_logger().info(f'Distance: {current_distance:.2f}m (target: {self.target_distance}m), '
                              f'Angular error: {angular_error:.3f}rad, '
                              f'Linear vel: {cmd_vel.linear.x:.2f}, '
                              f'Angular vel: {cmd_vel.angular.z:.2f}')

    def stop_robot(self):
        """Stop the robot by publishing zero velocities"""
        cmd_vel = Twist()
        cmd_vel.linear.x = 0.0
        cmd_vel.linear.y = 0.0
        cmd_vel.linear.z = 0.0
        cmd_vel.angular.x = 0.0
        cmd_vel.angular.y = 0.0
        cmd_vel.angular.z = 0.0
        self.cmd_vel_publisher.publish(cmd_vel)

    def set_tracking_parameters(self, target_distance=None, linear_speed=None, angular_speed=None):
        """Update tracking parameters dynamically"""
        if target_distance is not None:
            self.target_distance = target_distance
        if linear_speed is not None:
            self.linear_speed = linear_speed
        if angular_speed is not None:
            self.angular_speed = angular_speed
        self.get_logger().info(f'Updated tracking parameters: distance={self.target_distance}m, '
                              f'linear_speed={self.linear_speed}m/s, angular_speed={self.angular_speed}rad/s')

    def toggle_tracking(self):
        """Toggle tracking on/off"""
        self.tracking_enabled = not self.tracking_enabled
        if not self.tracking_enabled:
            self.stop_robot()
        self.get_logger().info(f'Tracking {"enabled" if self.tracking_enabled else "disabled"}')

    def set_camera_intrinsics(self, fx, fy, cx, cy, width, height):
        """Manually set camera intrinsics (fallback if camera_info topic is not available)"""
        self.fx = fx
        self.fy = fy
        self.cx = cx
        self.cy = cy
        self.width = width
        self.height = height
        self.camera_info_received = True
        self.get_logger().info(f'Camera intrinsics set manually: fx={self.fx:.2f}, fy={self.fy:.2f}, '
                              f'cx={self.cx:.2f}, cy={self.cy:.2f}, '
                              f'resolution={self.width}x{self.height}')

    def process_if_ready(self):
        # Check if we have all required data including camera info
        if (self.last_detection and self.depth1 and self.camera_info_received):
            bbox = self.last_detection.bbox
            print(bbox)
            cx1 = int(bbox.center.position.x)
            cy1 = int(bbox.center.position.y)
            w = int(bbox.size_x // 2)
            h = int(bbox.size_y // 2)

            x_min = cx1 - w
            x_max = cx1 + w
            y_min = cy1 - h
            y_max = cy1 + h
            corners = self.bbox_to_world_with_ros_depth(np.array([x_min,y_min,x_max,y_max]))
            print(corners)

            # Track the object
            self.track_object(corners)

            # Reset
            self.last_detection = None
            self.depth1 = None
        elif not self.camera_info_received:
            self.get_logger().warn('Waiting for camera_info to be received...')


def main(args=None):
    rclpy.init(args=args)
    node = DetectionProcessor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

main()