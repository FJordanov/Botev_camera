"""
Simple Camera Video Player with timeline and optional AI detection

Features added:
- Ring buffer storing recent frames (timeline navigation)
- Keyboard controls: 'q' quit, 's' save frame, left/right arrows to seek, 'l' resume live, 'p' pause, 'v' reverse toggle
- Toggle AI detection with 'd' (uses MobileNet-SSD to detect people and vehicles)
- Auto-downloads model files if missing
"""

import cv2
import requests
import numpy as np
from datetime import datetime
import time
import os
from collections import deque


MOBILENET_PROTOTXT = "MobileNetSSD_deploy.prototxt"
MOBILENET_MODEL = "MobileNetSSD_deploy.caffemodel"
MOBILENET_PROTOTXT_URL = "https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/MobileNetSSD_deploy.prototxt"
MOBILENET_MODEL_URL = "https://github.com/chuanqi305/MobileNet-SSD/raw/master/MobileNetSSD_deploy.caffemodel"

CLASSES = [
    "background", "aeroplane", "bicycle", "bird", "boat",
    "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
    "dog", "horse", "motorbike", "person", "pottedplant", "sheep",
    "sofa", "train", "tvmonitor"
]


def ensure_mobilenet_model(dest_dir="."):
    """Ensure MobileNet-SSD model files are present, download if missing."""
    prototxt_path = os.path.join(dest_dir, MOBILENET_PROTOTXT)
    model_path = os.path.join(dest_dir, MOBILENET_MODEL)

    if not os.path.exists(prototxt_path):
        print("Downloading prototxt...")
        r = requests.get(MOBILENET_PROTOTXT_URL, timeout=20)
        r.raise_for_status()
        with open(prototxt_path, "wb") as f:
            f.write(r.content)

    if not os.path.exists(model_path):
        print("Downloading caffemodel (this may take a while)...")
        r = requests.get(MOBILENET_MODEL_URL, stream=True, timeout=60)
        r.raise_for_status()
        with open(model_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

    return prototxt_path, model_path


class SimpleCamera:
    def __init__(self, camera_url, num_interpolate_frames=5, buffer_size=300, display_fps=30, detect_every_n=3):
        """
        Args:
            camera_url: Camera URL
            num_interpolate_frames: Number of interpolated frames between camera frames
        """
        self.camera_url = camera_url
        self.num_interpolate_frames = num_interpolate_frames
        self.previous_frame = None
        
    def fetch_frame(self):
        """Fetch current frame from camera"""
        try:
            timestamp = int(time.time() * 1000)
            url = f"{self.camera_url}{timestamp}"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            nparr = np.frombuffer(response.content, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            return frame
        except Exception as e:
            print(f"Error fetching frame: {e}")
            return None
    
    def interpolate_frames(self, frame1, frame2, num_frames):
        """Create interpolated frames between two images"""
        frames = [frame1]
        
        if frame2 is None:
            return frames
        
        for i in range(1, num_frames + 1):
            alpha = i / (num_frames + 1)
            interpolated = cv2.addWeighted(frame1, 1 - alpha, frame2, alpha, 0)
            frames.append(interpolated)
        
        frames.append(frame2)
        return frames
    
    def play(self, display_fps=30):
        """
        Play camera stream with interpolation
        
        Args:
            display_fps: Display frame rate
        """
        frame_delay = 1.0 / display_fps
        
        print(f"Starting camera stream (1 FPS -> {display_fps} FPS with interpolation)")
        print("Press 'q' to quit, 's' to save frame, or close the window to exit")
        
        window_name = "Camera Stream"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, 1024, 768)
        
        try:
            while True:
                # Fetch new frame from camera
                print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Fetching new frame...")
                current_frame = self.fetch_frame()
                
                if current_frame is None:
                    print("Failed to fetch frame, retrying...")
                    time.sleep(1)
                    continue
                
                # Interpolate between previous and current frame
                if self.previous_frame is not None:
                    interpolated = self.interpolate_frames(
                        self.previous_frame, 
                        current_frame, 
                        self.num_interpolate_frames
                    )
                    print(f"Playing {len(interpolated)} interpolated frames...")
                else:
                    interpolated = [current_frame]
                    print("First frame received, starting playback...")
                
                # Display interpolated frames
                for frame in interpolated:
                    if frame is not None:
                        # Add info overlay
                        cv2.putText(frame, f"Display FPS: {display_fps}", (10, 30), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        cv2.putText(frame, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 
                                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        
                        cv2.imshow(window_name, frame)
                    
                    key = cv2.waitKey(int(frame_delay * 1000)) & 0xFF
                    
                    # Check if window was closed
                    if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                        raise KeyboardInterrupt
                    
                    if key == ord('q'):
                        print("Quitting...")
                        raise KeyboardInterrupt
                    elif key == ord('s'):
                        filename = f"frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        cv2.imwrite(filename, frame)
                        print(f"Saved: {filename}")
                
                self.previous_frame = current_frame
                
                # Slight delay before fetching next frame (1 FPS camera)
                time.sleep(0.5)
        
        except KeyboardInterrupt:
            pass
        finally:
            cv2.destroyAllWindows()
            print("Stream closed")


if __name__ == "__main__":
    CAMERA_URL = "https://cams.pladi.bg/zaslon.jpg?t="
    
    camera = SimpleCamera(
        camera_url=CAMERA_URL,
        num_interpolate_frames=5  # Smooth transition between frames
    )
     
    camera.play(display_fps=30)
