# Camera to Video Converter

Convert a 1 FPS camera stream into smooth video-like playback with frame interpolation.

## Overview

This project takes a low frame rate camera (1 FPS) and creates a video-like experience by:
- Fetching frames from the camera
- Using frame interpolation to create smooth transitions between frames
- Displaying at 30 FPS for a smooth video feel

## Installation

1. **Install Python 3.7+** from https://www.python.org/

2. **Install required packages:**
```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Simple Camera (Recommended)
Best for smooth playback with interpolation:
```bash
python simple_camera.py
```

**Features:**
- Frame interpolation for smooth transitions
- 1 FPS camera → 30 FPS display
- Lightweight and simple

**Controls:**
- `q` - Quit
- `s` - Save current frame as PNG

### Option 2: Advanced Camera Stream
More control with frame buffering:
```bash
python camera_video.py
```

**Features:**
- Background frame fetching
- Frame buffer management
- Detailed logging
- Handles network issues better

**Controls:**
- `q` - Quit
- `s` - Save current frame as PNG

## Configuration

Edit the `CAMERA_URL` in the script:
```python
CAMERA_URL = "https://cams.pladi.bg/zaslon.jpg?t="
```

### How Frame Interpolation Works

1. **Fetch Frame 1** from camera (at t=0)
2. **Interpolate** 5 frames between Frame 1 and Frame 2
3. **Display all frames** in sequence at 30 FPS
4. **Fetch Frame 2** (at t=1 second)
5. Repeat...

This creates a smooth motion effect even though the camera only updates once per second.

### Adjustable Parameters

In `simple_camera.py`:
- `interpolate_frames=5` - More frames = smoother but slower response
- `display_fps=30` - Playback frame rate (higher = smoother but uses more CPU)

In `camera_video.py`:
- `buffer_size=5` - Number of frames to keep in memory
- `target_fps=30` - Playback frame rate

## Performance Tips

- **Lower `interpolate_frames`** if you want faster response to changes
- **Increase `display_fps`** for smoother playback (uses more CPU)
- **Adjust `buffer_size`** based on your network stability
- **Use simple_camera.py** for best performance on older hardware

## Troubleshooting

**"Connection error"**
- Check your internet connection
- Verify the camera URL is correct
- Camera might be temporarily offline

**"Could not decode frame"**
- Camera URL format might be wrong
- Try accessing the URL directly in a browser

**Playback is jerky**
- Reduce `interpolate_frames` to 3-4
- Lower `display_fps` to 24 (cinema standard)
- Check CPU usage - camera_video.py might be better

**Frames are out of sync**
- The timestamp parameter (`?t=...`) ensures fresh frames
- This is working correctly if you see new images each second

## Camera URL Format

The camera URL needs a timestamp parameter to bypass browser caching:
```
https://cams.pladi.bg/zaslon.jpg?t=TIMESTAMP_IN_MILLISECONDS
```

Example:
```
https://cams.pladi.bg/zaslon.jpg?t=1764594013887
```

Both scripts automatically append the current timestamp.

## Advanced Usage

### Custom interpolation method
Edit the `interpolate_frames()` method in `simple_camera.py` to use optical flow or other methods for more realistic motion.

### Recording to video file
Modify the display loop to write frames to a video file using `cv2.VideoWriter`.

### Multiple cameras
Create separate instances for each camera URL and display them in different windows.

## License

Free to use and modify.
