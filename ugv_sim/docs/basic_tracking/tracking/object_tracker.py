"""
Object tracking module using ByteTrack for UGV Rover Tracking System
Handles detection smoothing and object ID assignment
"""

import numpy as np
from typing import List, Dict, Optional, Any
from yolox.tracker.byte_tracker import BYTETracker
from config.tracking_config import TrackingConfig


class TrackerArgs:
    """Arguments class for ByteTracker initialization"""
    def __init__(self):
        self.track_thresh = TrackingConfig.TRACK_THRESH
        self.track_buffer = TrackingConfig.TRACK_BUFFER
        self.match_thresh = TrackingConfig.MATCH_THRESH
        self.frame_rate = TrackingConfig.FRAME_RATE
        self.mot20 = TrackingConfig.MOT20


class ObjectTracker:
    """Handles object tracking using ByteTrack algorithm"""
    
    def __init__(self):
        """Initialize the object tracker"""
        self.tracker = BYTETracker(TrackerArgs(), frame_rate=TrackingConfig.FRAME_RATE)
        self.tracked_objects: Dict[int, Dict[str, Any]] = {}
        self.current_track_id: Optional[int] = None
        self.track_lost_frames: int = 0
        self.max_track_lost_frames: int = TrackingConfig.MAX_TRACK_LOST_FRAMES
    
    def convert_detections_to_bytetrack_format(self, detections_msg, camera_info_received: bool) -> Optional[np.ndarray]:
        """
        Convert ROS Detection2DArray to ByteTrack format
        
        Args:
            detections_msg: ROS Detection2DArray message
            camera_info_received: Whether camera info has been received
            
        Returns:
            numpy array of detections in ByteTrack format or None
        """
        if not camera_info_received:
            return None
            
        detections = []
        for det in detections_msg.detections:
            bbox = det.bbox
            # Use default score of 1.0 for all detections
            score = 1.0
            
            # Convert center-based bbox to corner-based format
            cx = bbox.center.position.x
            cy = bbox.center.position.y
            width = bbox.size_x
            height = bbox.size_y
            
            x1 = cx - width/2
            y1 = cy - height/2
            x2 = cx + width/2
            y2 = cy + height/2
            
            # ByteTrack expects [x1, y1, x2, y2, score] format
            detections.append([x1, y1, x2, y2, score])
        
        if detections:
            return np.array(detections)
        return None
    
    def update_tracker(self, detections: np.ndarray, img_height: int, img_width: int) -> None:
        """
        Update ByteTracker with new detections
        
        Args:
            detections: numpy array of detections in ByteTrack format
            img_height: image height
            img_width: image width
        """
        try:
            # Prepare image info for tracker
            img_info = [img_height, img_width]  # [height, width]
            img_size = [img_height, img_width]  # [height, width]
            
            # Update tracker
            online_targets = self.tracker.update(detections, img_info, img_size)
            
            # Process tracked objects
            self.process_tracked_objects(online_targets)
            
        except Exception as e:
            print(f'Error updating tracker: {str(e)}')
    
    def process_tracked_objects(self, online_targets) -> None:
        """
        Process tracked objects from ByteTracker
        
        Args:
            online_targets: tracked objects from ByteTracker
        """
        if not online_targets:
            return
            
        # Get the most confident tracked object
        best_track = None
        best_score = 0
        
        for track in online_targets:
            if track.score > best_score:
                best_score = track.score
                best_track = track
        
        if best_track:
            # Convert track to bbox format
            tlwh = best_track.tlwh  # [top, left, width, height]
            x1 = tlwh[0]
            y1 = tlwh[1]
            x2 = tlwh[0] + tlwh[2]
            y2 = tlwh[1] + tlwh[3]
            
            # Store tracked object info
            self.tracked_objects[best_track.track_id] = {
                'bbox': [x1, y1, x2, y2],
                'score': best_track.score,
                'track_id': best_track.track_id
            }
            
            self.current_track_id = best_track.track_id
            print(f'Tracking object {best_track.track_id} with score {best_track.score:.3f}')
    
    def handle_no_detections(self) -> bool:
        """
        Handle case when no detections are available
        
        Returns:
            True if tracking should continue, False if search should start
        """
        # If we were tracking an object, try to maintain it for a few frames
        if self.current_track_id is not None:
            self.track_lost_frames += 1
            
            if self.track_lost_frames > self.max_track_lost_frames:
                # Reset tracking state
                self.current_track_id = None
                self.track_lost_frames = 0
                return 0  # Start search
            else:
                # Still trying to track the lost object
                return 1  # Continue tracking
        else:
            # No object was being tracked
            return 2  # Start search
    
    def reset_tracking_state(self) -> None:
        """Reset tracking state when object is found"""
        self.track_lost_frames = 0
    
    def get_current_tracked_object(self) -> Optional[Dict[str, Any]]:
        """
        Get the currently tracked object
        
        Returns:
            Dictionary with tracked object info or None
        """
        if self.current_track_id and self.current_track_id in self.tracked_objects:
            return self.tracked_objects[self.current_track_id]
        return None
    
    def get_tracked_objects(self) -> Dict[int, Dict[str, Any]]:
        """
        Get all tracked objects
        
        Returns:
            Dictionary of all tracked objects
        """
        return self.tracked_objects.copy() 