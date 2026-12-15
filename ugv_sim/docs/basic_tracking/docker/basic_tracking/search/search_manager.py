"""
Search management module for UGV Rover Tracking System
Handles 360-degree search functionality and rotation tracking
"""

import numpy as np
from typing import Optional
from config.tracking_config import TrackingConfig


class SearchManager:
    """Manages 360-degree search functionality"""
    
    def __init__(self):
        """Initialize the search manager"""
        self.search_state = "idle"  # "idle", "searching", "found", "stop"
        self.search_rotation_angle = 0.0
        self.search_angular_velocity = TrackingConfig.SEARCH_ANGULAR_VELOCITY
        self.search_complete_angle = TrackingConfig.SEARCH_COMPLETE_ANGLE
        self.search_start_time = None
        self.last_search_time = None
        self.search_completed_once = False
        
        # IMU-based rotation tracking
        self.imu_received = False
        self.last_imu_time = None
        self.current_yaw = 0.0
        self.search_start_yaw = 0.0
        self.imu_angular_velocity_z = 0.0
        
        # Improved rotation tracking
        self.rotation_direction = 1  # 1 for clockwise, -1 for counter-clockwise
        self.total_rotation_angle = 0.0
        self.last_yaw = 0.0
        self.yaw_wrap_count = 0
    
    def start_search(self, current_time) -> None:
        """
        Start 360-degree search for objects
        
        Args:
            current_time: current time for search tracking
        """
        self.search_state = "searching"
        self.search_rotation_angle = 0.0
        
        # Reset rotation tracking variables
        self.total_rotation_angle = 0.0
        self.last_yaw = 0.0
        self.yaw_wrap_count = 0
        
        # Set rotation direction based on angular velocity sign
        self.rotation_direction = 1 if self.search_angular_velocity > 0 else -1
        
        # Record starting yaw angle for IMU-based rotation tracking
        if self.imu_received:
            self.search_start_yaw = self.current_yaw
            print(f'Starting search at yaw: {self.search_start_yaw:.3f} rad')
        else:
            print('IMU not received yet, using time-based rotation tracking')
        
        self.search_start_time = current_time
        self.last_search_time = current_time
        print('Starting 360-degree search for objects...')
    
    def stop_search(self) -> None:
        """Stop the search and return to idle state"""
        self.search_state = "found"
        self.search_rotation_angle = 0.0
        self.search_start_time = None
        self.last_search_time = None
        self.search_start_yaw = 0.0
        self.total_rotation_angle = 0.0
        self.last_yaw = 0.0
        self.yaw_wrap_count = 0
        self.search_completed_once = True
        print('Search stopped - object found.')
    
    def complete_search(self) -> None:
        """Complete the search when no object is found after 360 degrees"""
        self.search_state = "stop"
        self.search_rotation_angle = 0.0
        self.search_start_time = None
        self.last_search_time = None
        self.search_start_yaw = 0.0
        self.total_rotation_angle = 0.0
        self.last_yaw = 0.0
        self.yaw_wrap_count = 0
        self.search_completed_once = True
        print('Search complete - no objects found after 360-degree rotation. Robot will stay idle.')
    
    def update_imu_data(self, quaternion, angular_velocity_z: float, current_time) -> None:
        """
        Update IMU data for accurate rotation tracking
        
        Args:
            quaternion: IMU quaternion orientation
            angular_velocity_z: angular velocity around z-axis
            current_time: current time
        """
        # Extract angular velocity around z-axis (yaw rate)
        self.imu_angular_velocity_z = angular_velocity_z
        
        # Convert quaternion to euler angles for more accurate yaw
        yaw_from_quaternion = self.quaternion_to_yaw(quaternion)
        
        # Update yaw angle using quaternion (more accurate than integration)
        self.current_yaw = yaw_from_quaternion
        
        # Calculate rotation delta for search tracking
        if self.search_state == "searching" and self.last_yaw != 0.0:
            self.update_rotation_tracking()
        
        self.last_yaw = self.current_yaw
        self.last_imu_time = current_time
        self.imu_received = True
        
        # Update search rotation angle if in search mode
        if self.search_state == "searching":
            self.update_search_rotation_from_imu()
    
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
    
    def update_rotation_tracking(self) -> None:
        """Update rotation tracking with proper angle wrapping"""
        # Calculate yaw difference
        yaw_diff = self.current_yaw - self.last_yaw
        
        # Handle angle wrapping
        if yaw_diff > np.pi:
            yaw_diff -= 2 * np.pi
        elif yaw_diff < -np.pi:
            yaw_diff += 2 * np.pi
        
        # Update total rotation angle
        self.total_rotation_angle += abs(yaw_diff)
    
    def update_search_rotation_from_imu(self) -> None:
        """Update search rotation angle using IMU data with improved tracking"""
        if not self.imu_received:
            return
        
        # Use total rotation angle for more accurate tracking
        self.search_rotation_angle = self.total_rotation_angle
        
        # Log progress every 90 degrees (quarter turn)
        progress_degrees = (self.search_rotation_angle / self.search_complete_angle) * 360
        if int(progress_degrees) % 90 == 0 and int(progress_degrees) > 0:
            print(f'IMU Search progress: {progress_degrees:.1f} degrees ({self.search_rotation_angle:.2f} rad)')
        
        # Check if search is complete (360 degrees) with some tolerance
        # Allow for slight overshoot (up to 10% more than 360 degrees)
        completion_threshold = self.search_complete_angle * 1.1  # 396 degrees (360 + 10%)
        
        if self.search_rotation_angle >= self.search_complete_angle:
            print(f'Search rotation complete: {self.search_rotation_angle:.2f} rad >= {self.search_complete_angle:.2f} rad')
            self.complete_search()
        elif self.search_rotation_angle >= completion_threshold:
            print(f'Search rotation exceeded threshold: {self.search_rotation_angle:.2f} rad >= {completion_threshold:.2f} rad')
            self.complete_search()
    
    def continue_search_time_based(self, current_time) -> None:
        """
        Continue search using time-based tracking (fallback when IMU not available)
        
        Args:
            current_time: current time
        """
        # Calculate time elapsed since last update
        if self.last_search_time is not None:
            dt = (current_time - self.last_search_time).nanoseconds / 1e9  # Convert to seconds
            self.search_rotation_angle += self.search_angular_velocity * dt
            
            # Log progress every 90 degrees (quarter turn)
            progress_degrees = (self.search_rotation_angle / self.search_complete_angle) * 360
            if int(progress_degrees) % 90 == 0 and int(progress_degrees) > 0:
                print(f'Time-based search progress: {progress_degrees:.1f} degrees ({self.search_rotation_angle:.2f} rad)')
            
            # Check if search is complete (360 degrees)
            if self.search_rotation_angle >= self.search_complete_angle:
                self.complete_search()
                return
        
        self.last_search_time = current_time
    
    def reset_search_completion(self) -> None:
        """Reset the search completion flag to allow another search"""
        self.search_completed_once = False
        print('Search completion flag reset - robot can perform another 360-degree search.')
    
    def set_search_parameters(self, angular_velocity: Optional[float] = None) -> None:
        """
        Update search parameters dynamically
        
        Args:
            angular_velocity: angular velocity for search rotation
        """
        if angular_velocity is not None:
            self.search_angular_velocity = angular_velocity
        print(f'Updated search parameters: angular_velocity={self.search_angular_velocity}rad/s')
    def set_search_state(self, state: str) -> None:
        """set search state"""
        self.search_state = state
    
    def get_search_state(self) -> str:
        """
        Get the current search state
        
        Returns:
            Current search state: "idle", "stop", "searching", or "found"
        """
        return self.search_state
    
    def is_search_completed(self) -> bool:
        """
        Check if search has been completed once
        
        Returns:
            True if search has been completed, False otherwise
        """
        return self.search_completed_once
    
    def get_imu_status(self) -> dict:
        """
        Get current IMU status and rotation information
        
        Returns:
            Dictionary with IMU status information
        """
        status = {
            'imu_received': self.imu_received,
            'current_yaw': self.current_yaw,
            'angular_velocity_z': self.imu_angular_velocity_z,
            'search_start_yaw': self.search_start_yaw,
            'search_rotation_angle': self.search_rotation_angle,
            'total_rotation_angle': self.total_rotation_angle,
            'rotation_direction': self.rotation_direction,
            'yaw_wrap_count': self.yaw_wrap_count
        }
        return status
    
    def get_rotation_status(self) -> dict:
        """
        Get detailed rotation status for debugging
        
        Returns:
            Dictionary with rotation status information
        """
        status = {
            'search_state': self.search_state,
            'search_rotation_angle': self.search_rotation_angle,
            'total_rotation_angle': self.total_rotation_angle,
            'current_yaw': self.current_yaw,
            'search_start_yaw': self.search_start_yaw,
            'rotation_direction': self.rotation_direction,
            'angular_velocity_z': self.imu_angular_velocity_z,
            'search_completed_once': self.search_completed_once
        }
        return status 