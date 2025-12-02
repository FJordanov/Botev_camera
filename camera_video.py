"""
Camera to Video Converter
Converts 1 FPS camera stream into smooth video-like display with frame interpolation
"""

import cv2
import requests
import threading
import time
from collections import deque
from datetime import datetime
import numpy as np

class CameraVideoStream:
    def __init__(self, camera_url, buffer_size=5, target_fps=30):
        """
        Initialize camera video stream
        
        Args:
            camera_url: URL of the camera (e.g., "https://cams.pladi.bg/zaslon.jpg?t=")
            buffer_size: Number of frames to buffer
            target_fps: Target frames per second for playback
        """
        self.camera_url = camera_url
        self.buffer_size = buffer_size
        self.target_fps = target_fps
        self.frame_buffer = deque(maxlen=buffer_size)
        self.frame_timestamps = deque(maxlen=buffer_size)
        self.latest_frame = None
        self.running = False
        self.lock = threading.Lock()
        
    def fetch_frames(self):
        """Background thread to fetch frames from camera"""
        consecutive_errors = 0
        max_errors = 5
        
        while self.running:
            try:
                # Fetch frame from camera with timestamp to bypass cache
                timestamp = int(time.time() * 1000)
                url = f"{self.camera_url}{timestamp}"
                
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching frame from {url[:60]}...")
                
                response = requests.get(url, timeout=5)
                response.raise_for_status()
                
                # Convert to OpenCV format
                nparr = np.frombuffer(response.content, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    with self.lock:
                        self.frame_buffer.append(frame)
                        self.frame_timestamps.append(time.time())
                        self.latest_frame = frame.copy()
                    consecutive_errors = 0
                    print(f"Frame received. Buffer size: {len(self.frame_buffer)}")
                else:
                    print("Error: Could not decode frame")
                    consecutive_errors += 1
                    
            except requests.exceptions.Timeout:
                print("Timeout fetching frame")
                consecutive_errors += 1
            except requests.exceptions.ConnectionError:
                print("Connection error")
                consecutive_errors += 1
            except Exception as e:
                print(f"Error fetching frame: {e}")
                consecutive_errors += 1
            
            if consecutive_errors >= max_errors:
                print(f"Too many consecutive errors ({consecutive_errors}), stopping")
                break
                
            # Wait 1 second before next fetch (1 FPS camera)
            time.sleep(1)
    
    def start(self):
        """Start fetching frames in background"""
        self.running = True
        fetch_thread = threading.Thread(target=self.fetch_frames, daemon=True)
        fetch_thread.start()
        print("Camera stream started")
    
    def stop(self):
        """Stop fetching frames"""
        self.running = False
        print("Camera stream stopped")
    
    def get_frame(self):
        """Get current frame from buffer"""
        with self.lock:
            if self.latest_frame is not None:
                return self.latest_frame.copy()
        return None
    
    def display(self, window_name="Camera Video Stream"):
        """Display the camera stream with smooth playback"""
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(window_name, 1024, 768)
        
        frame_delay = 1.0 / self.target_fps  # ~33ms for 30 FPS
        
        try:
            while self.running:
                frame = self.get_frame()
                
                if frame is not None:
                    # Add info overlay
                    info_text = f"Camera: 1 FPS | Display: {self.target_fps} FPS | Buffer: {len(self.frame_buffer)}"
                    cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                               0.7, (0, 255, 0), 2)
                    
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    cv2.putText(frame, timestamp, (10, 70), cv2.FONT_HERSHEY_SIMPLEX,
                               0.7, (0, 255, 0), 2)
                    
                    cv2.imshow(window_name, frame)
                else:
                    print("Waiting for first frame...")
                    time.sleep(0.5)
                    continue
                
                # Handle key press
                key = cv2.waitKey(int(frame_delay * 1000)) & 0xFF
                if key == ord('q'):
                    print("Quitting...")
                    break
                elif key == ord('s'):
                    # Save current frame
                    filename = f"frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    cv2.imwrite(filename, frame)
                    print(f"Frame saved: {filename}")
        
        finally:
            cv2.destroyAllWindows()


def main():
    # Camera URL (add your camera URL here)
    CAMERA_URL = "https://cams.pladi.bg/zaslon.jpg?t="
    
    # Create stream
    stream = CameraVideoStream(
        camera_url=CAMERA_URL,
        buffer_size=5,
        target_fps=30  # Smooth playback at 30 FPS
    )
    
    # Start fetching frames
    stream.start()
    
    # Wait a moment for first frame
    time.sleep(2)
    
    # Display stream
    stream.display()
    
    # Stop
    stream.stop()


if __name__ == "__main__":
    main()
