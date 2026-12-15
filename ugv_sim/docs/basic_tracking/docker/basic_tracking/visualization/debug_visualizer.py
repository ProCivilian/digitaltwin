"""
Debug visualization module for UGV Rover Tracking System
Handles image processing and visualization for debugging
"""

import cv2
from cv_bridge import CvBridge
from sensor_msgs.msg import Image
from typing import List, Tuple


class DebugVisualizer:
    """Handles debug visualization and image processing"""
    
    def __init__(self):
        """Initialize the debug visualizer"""
        self.bridge = CvBridge()
    
    def draw_and_publish_boxes(self, depth_msg, bbox_red, bbox_blue, 
                              image_pub, frame_id: str = "camera") -> None:
        """
        Draws two bounding boxes on the image and publishes it as a ROS Image.
        
        Args:
            depth_msg: ROS depth image message
            bbox_red: Detection2D bbox to draw in RED
            bbox_blue: [x1, y1, x2, y2] bounding box to draw in BLUE
            image_pub: ROS2 publisher for sensor_msgs/Image
            frame_id: Optional frame_id to set in the Image header
        """
        # Extract depth image for visualization
        frame = self.extract_depth_from_ros_image(depth_msg)
        img_copy = frame.copy()
        
        # Convert depth image to BGR for colored visualization
        if len(img_copy.shape) == 2:
            # Convert grayscale to BGR
            img_copy = cv2.cvtColor(img_copy, cv2.COLOR_GRAY2BGR)
        
        # Draw red box (detection)
        cx1 = int(bbox_red.center.position.x)
        cy1 = int(bbox_red.center.position.y)
        w = int(bbox_red.size_x // 2)
        h = int(bbox_red.size_y // 2)
        bbox_red_coords = [cx1 - w, cy1 - h, cx1 + w, cy1 + h]
        x1, y1, x2, y2 = map(int, bbox_red_coords)
        cv2.rectangle(img_copy, (x1, y1), (x2, y2), (0, 0, 255), 2)  # Red color (BGR)
        
        # Add label for detection
        cv2.putText(img_copy, "Detection", (x1, y1 - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
        
        # Draw blue box (tracked)
        x1, y1, x2, y2 = map(int, bbox_blue)
        cv2.rectangle(img_copy, (x1, y1), (x2, y2), (255, 0, 0), 2)  # Blue color (BGR)
        
        # Add label for tracking
        cv2.putText(img_copy, "Tracked", (x1, y1 - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        # Convert and publish
        img_msg = self.bridge.cv2_to_imgmsg(img_copy, encoding="bgr8")
        img_msg.header.frame_id = frame_id
        
        image_pub.publish(img_msg)
    
    def extract_depth_from_ros_image(self, depth_msg) -> cv2.Mat:
        """
        Convert ROS2 depth image to OpenCV format for visualization
        
        Args:
            depth_msg: ROS depth image message
            
        Returns:
            OpenCV image for visualization
        """
        # Convert to OpenCV format - common depth encodings:
        if depth_msg.encoding == "16UC1":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
            # Normalize for visualization (0-255)
            depth_image = cv2.normalize(depth_image, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        
        elif depth_msg.encoding == "32FC1":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="32FC1")
            # Normalize for visualization (0-255)
            depth_image = cv2.normalize(depth_image, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        
        elif depth_msg.encoding == "mono16":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, "mono16")
            # Normalize for visualization (0-255)
            depth_image = cv2.normalize(depth_image, None, 0, 255, cv2.NORM_MINMAX, cv2.CV_8U)
        
        else:
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
        
        return depth_image
    
    def draw_search_status(self, image: cv2.Mat, search_state: str, 
                          rotation_angle: float, progress_degrees: float) -> cv2.Mat:
        """
        Draw search status information on the image
        
        Args:
            image: OpenCV image to draw on
            search_state: Current search state
            rotation_angle: Current rotation angle in radians
            progress_degrees: Search progress in degrees
            
        Returns:
            Image with search status drawn on it
        """
        # Create a copy of the image
        img_copy = image.copy()
        
        # Draw search status text
        status_text = f"Search: {search_state}"
        cv2.putText(img_copy, status_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw rotation information
        rotation_text = f"Rotation: {rotation_angle:.2f} rad ({progress_degrees:.1f}°)"
        cv2.putText(img_copy, rotation_text, (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw progress bar
        progress_width = int((progress_degrees / 360.0) * 200)
        cv2.rectangle(img_copy, (10, 80), (210, 90), (100, 100, 100), -1)  # Background
        cv2.rectangle(img_copy, (10, 80), (10 + progress_width, 90), (0, 255, 0), -1)  # Progress
        
        return img_copy
    
    def draw_tracking_info(self, image: cv2.Mat, track_id: int, 
                          distance: float, angular_error: float) -> cv2.Mat:
        """
        Draw tracking information on the image
        
        Args:
            image: OpenCV image to draw on
            track_id: Current track ID
            distance: Distance to tracked object
            angular_error: Angular error in tracking
            
        Returns:
            Image with tracking information drawn on it
        """
        # Create a copy of the image
        img_copy = image.copy()
        
        # Draw tracking status
        tracking_text = f"Tracking ID: {track_id}"
        cv2.putText(img_copy, tracking_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        
        # Draw distance information
        distance_text = f"Distance: {distance:.2f}m"
        cv2.putText(img_copy, distance_text, (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        # Draw angular error
        angular_text = f"Angular Error: {angular_error:.3f}rad"
        cv2.putText(img_copy, angular_text, (10, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        return img_copy
    
    def create_debug_image(self, depth_msg, search_state: str = "idle", 
                          track_id: int = None, distance: float = None, 
                          angular_error: float = None) -> Image:
        """
        Create a comprehensive debug image with all information
        
        Args:
            depth_msg: ROS depth image message
            search_state: Current search state
            track_id: Current track ID (if tracking)
            distance: Distance to tracked object (if tracking)
            angular_error: Angular error in tracking (if tracking)
            
        Returns:
            ROS Image message with debug information
        """
        # Extract depth image
        depth_image = self.extract_depth_from_ros_image(depth_msg)
        
        # Convert to BGR if grayscale
        if len(depth_image.shape) == 2:
            depth_image = cv2.cvtColor(depth_image, cv2.COLOR_GRAY2BGR)
        
        # Add appropriate information based on state
        if search_state == "searching":
            # Add search information
            depth_image = self.draw_search_status(depth_image, search_state, 0.0, 0.0)
        elif search_state == "found" and track_id is not None:
            # Add tracking information
            depth_image = self.draw_tracking_info(depth_image, track_id, distance or 0.0, angular_error or 0.0)
        else:
            # Add idle state information
            cv2.putText(depth_image, "Idle - Waiting for object", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Convert to ROS message
        img_msg = self.bridge.cv2_to_imgmsg(depth_image, encoding="bgr8")
        img_msg.header.frame_id = "camera"
        
        return img_msg 