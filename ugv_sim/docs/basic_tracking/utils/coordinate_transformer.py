"""
Coordinate transformation utilities for UGV Rover Tracking System
Handles depth processing and 3D coordinate calculations
"""

import numpy as np
from cv_bridge import CvBridge
from typing import Tuple, List, Optional


class CoordinateTransformer:
    """Handles coordinate transformations and depth processing"""
    
    def __init__(self):
        """Initialize the coordinate transformer"""
        self.bridge = CvBridge()
        self.fx = None
        self.fy = None
        self.cx = None
        self.cy = None
        self.width = None
        self.height = None
        self.camera_info_received = False
    
    def set_camera_intrinsics(self, fx: float, fy: float, cx: float, cy: float, 
                             width: int, height: int) -> None:
        """
        Set camera intrinsic parameters
        
        Args:
            fx: focal length x
            fy: focal length y
            cx: principal point x
            cy: principal point y
            width: image width
            height: image height
        """
        self.fx = fx
        self.fy = fy
        self.cx = cx
        self.cy = cy
        self.width = width
        self.height = height
        self.camera_info_received = True
    
    def extract_depth_from_ros_image(self, depth_msg) -> np.ndarray:
        """
        Convert ROS2 depth image to numpy array
        
        Args:
            depth_msg: ROS depth image message
            
        Returns:
            numpy array of depth values in meters
        """
        # Convert to OpenCV format - common depth encodings:
        if depth_msg.encoding == "16UC1":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
            # Convert to meters if needed (usually in mm for 16UC1)
            depth_image = depth_image.astype(np.float32) / 1000.0
        
        elif depth_msg.encoding == "32FC1":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="32FC1")
        
        elif depth_msg.encoding == "mono16":
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, "mono16")
            depth_image = depth_image.astype(np.float32) / 1000.0
        
        else:
            depth_image = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")
        
        return depth_image
    
    def get_depth_for_bbox(self, bbox: List[float], depth_image: np.ndarray, 
                          rgb_resolution: Tuple[int, int], 
                          depth_resolution: Tuple[int, int]) -> Tuple[int, int, int, int]:
        """
        Extract depth coordinates for bounding box with resolution scaling
        
        Args:
            bbox: (x1, y1, x2, y2) in RGB image coordinates
            depth_image: numpy array from depth sensor
            rgb_resolution: (width, height) of RGB image
            depth_resolution: (width, height) of depth image
            
        Returns:
            Tuple of (x1_depth, y1_depth, x2_depth, y2_depth) in depth image coordinates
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
    
    def get_bbox_depth(self, bbox_depth_coords: Tuple[int, int, int, int], 
                      depth_image: np.ndarray, method: str = "center") -> float:
        """
        Extract depth value from bounding box region
        
        Args:
            bbox_depth_coords: (x1, y1, x2, y2) in depth image coordinates
            depth_image: numpy array of depth values
            method: "center", "median", "mean", or "corners"
            
        Returns:
            Depth value in meters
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
            return np.mean(corners)
        
        else:
            raise ValueError(f"Unknown depth method: {method}")
    
    def bbox_to_world_coordinates(self, bbox: List[float], depth_msg) -> Optional[List[Tuple[float, float, float]]]:
        """
        Convert bounding box to 3D world coordinates
        
        Args:
            bbox: [x1, y1, x2, y2] in RGB image coordinates
            depth_msg: ROS depth image message
            
        Returns:
            List of 3D coordinates [(X, Y, Z)] or None if conversion fails
        """
        # Check if camera intrinsics are available
        if not self.camera_info_received:
            return None
        
        # Extract depth image
        depth_array = self.extract_depth_from_ros_image(depth_msg)
        
        # Get image resolutions
        rgb_resolution = (self.width, self.height)
        depth_resolution = (depth_msg.width, depth_msg.height)
        
        # Scale bounding box to depth image coordinates
        bbox_depth = self.get_depth_for_bbox(bbox, depth_array, rgb_resolution, depth_resolution)
        
        # Get depth value (using center method for robustness)
        depth_value = self.get_bbox_depth(bbox_depth, depth_array, method="center")
        
        if depth_value <= 0:
            return None  # Invalid depth
        
        # Convert bbox center to world coordinates
        x1, y1, x2, y2 = bbox  # Original RGB coordinates
        cx1 = (x1 + x2) // 2
        cy1 = (y1 + y2) // 2
        
        # Convert to 3D using camera intrinsics
        Y = (cx1 - self.cx) * depth_value / self.fx
        Z = (cy1 - self.cy) * depth_value / self.fy
        X = depth_value
        
        return [(X, Y, Z)]
    
    def quaternion_to_yaw(self, quaternion) -> float:
        """
        Convert quaternion to yaw angle (rotation around z-axis)
        
        Args:
            quaternion: ROS quaternion message
            
        Returns:
            Yaw angle in radians
        """
        # Extract quaternion components
        x = quaternion.x
        y = quaternion.y
        z = quaternion.z
        w = quaternion.w
        
        # Convert to yaw (rotation around z-axis)
        yaw = np.arctan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
        
        return yaw 