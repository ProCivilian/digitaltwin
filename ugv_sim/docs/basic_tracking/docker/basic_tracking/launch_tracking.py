#!/usr/bin/env python3
"""
Launcher script for UGV Rover Tracking System
Provides easy startup with error handling and status monitoring
"""

import sys
import os
import signal
import time
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are available"""
    try:
        import rclpy
        import vision_msgs
        import sensor_msgs
        import std_msgs
        import rosgraph_msgs
        import geometry_msgs
        import numpy as np
        import cv2
        from cv_bridge import CvBridge
        print("✓ All ROS2 dependencies available")
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please install required packages: pip install -r requirements.txt")
        return False
    
    try:
        from yolox.tracker.byte_tracker import BYTETracker
        print("✓ ByteTrack available")
    except ImportError as e:
        print(f"✗ ByteTrack not available: {e}")
        print("Please install ByteTrack: https://github.com/FoundationVision/ByteTrack")
        return False
    
    return True

def check_modules():
    """Check if all custom modules are available"""
    modules = [
        "config.tracking_config",
        "utils.coordinate_transformer", 
        "tracking.object_tracker",
        "control.robot_controller",
        "search.search_manager",
        "visualization.debug_visualizer"
    ]
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module} available")
        except ImportError as e:
            print(f"✗ {module} not available: {e}")
            return False
    
    return True

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n🛑 Shutting down UGV Rover Tracking System...")
    sys.exit(0)

def main():
    """Main launcher function"""
    print("🚀 UGV Rover Tracking System Launcher")
    print("=" * 50)
    
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    # Check dependencies
    print("\n📋 Checking dependencies...")
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install missing packages.")
        sys.exit(1)
    
    # Check custom modules
    print("\n📋 Checking custom modules...")
    if not check_modules():
        print("\n❌ Module check failed. Please ensure all files are in place.")
        sys.exit(1)
    
    print("\n✅ All checks passed!")
    print("\n🎯 Starting UGV Rover Tracking System...")
    print("Press Ctrl+C to stop")
    print("-" * 50)
    
    # Import and run the main node
    try:
        from ugv_tracking_node import main as run_tracking
        run_tracking()
    except KeyboardInterrupt:
        print("\n🛑 System stopped by user")
    except Exception as e:
        print(f"\n❌ Error running tracking system: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 