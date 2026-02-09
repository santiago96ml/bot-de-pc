import cv2
import base64
import os
import time

def extract_frames(video_path, interval=2):
    """
    Extracts frames from a video file at a given interval (secons).
    Returns a list of base64 encoded strings of the frames.
    """
    if not os.path.exists(video_path):
        return []

    frames_base64 = []
    cam = cv2.VideoCapture(video_path)
    
    fps = cam.get(cv2.CAP_PROP_FPS)
    if fps == 0:
        fps = 30 # Default fallback
        
    frames_to_skip = int(fps * interval)
    
    current_frame = 0
    while True:
        ret, frame = cam.read()
        if not ret:
            break
            
        if current_frame % frames_to_skip == 0:
            # Resize to reduce size for LLM (e.g., max 512px width)
            height, width = frame.shape[:2]
            max_width = 512
            if width > max_width:
                scale = max_width / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
                
            # Encode
            _, buffer = cv2.imencode('.jpg', frame)
            jpg_as_text = base64.b64encode(buffer).decode('utf-8')
            frames_base64.append(jpg_as_text)
            
        current_frame += 1
        
    cam.release()
    return frames_base64
