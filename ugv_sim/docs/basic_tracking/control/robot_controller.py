"""
Robot control module for UGV Rover Tracking System
Handles robot movement and navigation commands
"""

import numpy as np
from typing import Tuple, Optional
from geometry_msgs.msg import Twist
from config.tracking_config import TrackingConfig


class RobotController:
    """Handles robot control and movement commands"""
    
    def __init__(self):
        """Initialize the robot controller"""
        self.target_distance = TrackingConfig.TARGET_DISTANCE
        self.distance_tolerance = TrackingConfig.DISTANCE_TOLERANCE
        self.angular_tolerance = TrackingConfig.ANGULAR_TOLERANCE
        self.linear_speed = TrackingConfig.LINEAR_SPEED
        self.angular_speed = TrackingConfig.ANGULAR_SPEED
        self.tracking_enabled = True
    
    def track_object(self, object_3d_position: Optional[Tuple[float, float, float]]) -> Twist:
        """
        Generate control commands to track an object
        
        Args:
            object_3d_position: (X, Y, Z) tuple where:
                X: distance from camera (depth)
                Y: horizontal offset (left/right)
                Z: vertical offset (up/down) - not used for ground robot
                
        Returns:
            Twist message with control commands
        """
        cmd_vel = Twist()
        
        if not self.tracking_enabled or object_3d_position is None:
            # Stop the robot if no object or tracking disabled
            return self.stop_robot()
        
        X, Y, Z = object_3d_position
        
        # Safety checks
        if X <= 0 or abs(X) > TrackingConfig.MAX_DISTANCE:
            print(f'Invalid distance detected: {X}m')
            return self.stop_robot()
        
        if abs(Y) > TrackingConfig.MAX_SIDE_OFFSET:
            print(f'Object too far to the side: {Y}m')
            return self.stop_robot()
        
        # Calculate current distance and angular error
        current_distance = X  # X is the depth/distance
        angular_error = Y / X  # Y/X gives us the angle (small angle approximation)
        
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
        
        print(f'Distance: {current_distance:.2f}m (target: {self.target_distance}m), '
              f'Angular error: {angular_error:.3f}rad, '
              f'Linear vel: {cmd_vel.linear.x:.2f}, '
              f'Angular vel: {cmd_vel.angular.z:.2f}')
        
        return cmd_vel
    
    def start_search_rotation(self, angular_velocity: float) -> Twist:
        """
        Start 360-degree search rotation
        
        Args:
            angular_velocity: angular velocity for rotation (rad/s)
            
        Returns:
            Twist message with rotation command
        """
        cmd_vel = Twist()
        cmd_vel.linear.x = 0.0
        cmd_vel.angular.z = angular_velocity
        return cmd_vel
    
    def continue_search_rotation(self, angular_velocity: float) -> Twist:
        """
        Continue search rotation
        
        Args:
            angular_velocity: angular velocity for rotation (rad/s)
            
        Returns:
            Twist message with rotation command
        """
        cmd_vel = Twist()
        cmd_vel.linear.x = 0.0
        cmd_vel.angular.z = angular_velocity
        return cmd_vel
    
    def stop_robot(self) -> Twist:
        """
        Stop the robot by setting all velocities to zero
        
        Returns:
            Twist message with zero velocities
        """
        cmd_vel = Twist()
        cmd_vel.linear.x = 0.0
        cmd_vel.linear.y = 0.0
        cmd_vel.linear.z = 0.0
        cmd_vel.angular.x = 0.0
        cmd_vel.angular.y = 0.0
        cmd_vel.angular.z = 0.0
        return cmd_vel
    
    def set_tracking_parameters(self, target_distance: Optional[float] = None, 
                               linear_speed: Optional[float] = None, 
                               angular_speed: Optional[float] = None) -> None:
        """
        Update tracking parameters dynamically
        
        Args:
            target_distance: target distance to maintain from object
            linear_speed: maximum linear speed
            angular_speed: maximum angular speed
        """
        if target_distance is not None:
            self.target_distance = target_distance
        if linear_speed is not None:
            self.linear_speed = linear_speed
        if angular_speed is not None:
            self.angular_speed = angular_speed
        
        print(f'Updated tracking parameters: distance={self.target_distance}m, '
              f'linear_speed={self.linear_speed}m/s, angular_speed={self.angular_speed}rad/s')
    
    def toggle_tracking(self) -> None:
        """Toggle tracking on/off"""
        self.tracking_enabled = not self.tracking_enabled
        print(f'Tracking {"enabled" if self.tracking_enabled else "disabled"}')
    
    def is_tracking_enabled(self) -> bool:
        """
        Check if tracking is enabled
        
        Returns:
            True if tracking is enabled, False otherwise
        """
        return self.tracking_enabled 