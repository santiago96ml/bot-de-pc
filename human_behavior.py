import time
import random
import math
import pyautogui
import numpy as np
from scipy.interpolate import splprep, splev

# Fail-safe to prevent mouse takeover panic
pyautogui.FAILSAFE = True

def random_sleep(min_seconds=1.0, max_seconds=3.0):
    """
    Sleeps for a random amount of time between min and max seconds.
    Adds a small gaussian noise for realism.
    """
    base_time = random.uniform(min_seconds, max_seconds)
    # Add noise
    noise = random.gauss(0, 0.1)
    sleep_time = max(0.1, base_time + noise)
    time.sleep(sleep_time)

def human_scroll(driver):
    """
    Scrolls the page down in a human-like manner (variable speed, pauses).
    """
    total_height = driver.execute_script("return document.body.scrollHeight")
    viewport_height = driver.execute_script("return window.innerHeight")
    current_position = 0

    while current_position < total_height:
        # Scroll step size (variable)
        scroll_step = random.randint(300, 800)
        current_position += scroll_step
        
        # Scroll logic
        driver.execute_script(f"window.scrollTo(0, {current_position});")
        
        # Random pause between scrolls
        time.sleep(random.uniform(0.5, 1.5))
        
        # Occasionally scroll back up a tiny bit (reading behavior)
        if random.random() < 0.2:
            scroll_back = random.randint(50, 150)
            driver.execute_script(f"window.scrollBy(0, -{scroll_back});")
            time.sleep(random.uniform(0.3, 0.7))
            current_position -= scroll_back # Update logic pos, though browser is real truth

        # Check if we hit bottom
        new_height = driver.execute_script("return document.body.scrollHeight")
        if current_position >= new_height:
            break

def bezier_curve(start, end, control_points):
    """
    Generates a Bezier curve path.
    """
    points = np.array([start] + control_points + [end])
    tck, u = splprep(points.T, u=None, s=0.0, per=0) 
    u_new = np.linspace(u.min(), u.max(), 100)
    x_new, y_new = splev(u_new, tck, der=0)
    return list(zip(x_new, y_new))

def simulate_mouse_move_rel(x_offset, y_offset, duration=0.5):
    """
    Simulates a human-like mouse movement relative to current position.
    """
    start_x, start_y = pyautogui.position()
    end_x = start_x + x_offset
    end_y = start_y + y_offset
    
    # Generate random control points for the curve
    control_points = []
    num_controls = random.randint(2, 4)
    for _ in range(num_controls):
        cx = random.randint(min(start_x, end_x), max(start_x, end_x))
        cy = random.randint(min(start_y, end_y), max(start_y, end_y))
        # Add noise
        cx += random.randint(-100, 100)
        cy += random.randint(-100, 100)
        control_points.append((cx, cy))
        
    path = bezier_curve((start_x, start_y), (end_x, end_y), control_points)
    
    # Move along the path
    # Calculate intervals based on duration
    interval = duration / len(path)
    
    for point in path:
        pyautogui.moveTo(point[0], point[1])
        # Very short sleep to allow OS to process
        # time.sleep(interval) # Often too slow if Python sleep overhead
        pass 
        
    # Ensure final position is exact
    pyautogui.moveTo(end_x, end_y)

def move_mouse_to_center_of_screen():
    """
    Moves mouse to center to verify control.
    """
    screen_width, screen_height = pyautogui.size()
    center_x, center_y = screen_width / 2, screen_height / 2
    
    simulate_mouse_move_to(center_x, center_y)

def simulate_mouse_move_to(x, y, duration=1.0):
    """
    Simulates human movement to absolute coordinates.
    """
    start_x, start_y = pyautogui.position()
    
    # Generate random control points
    control_points = []
    num_controls = random.randint(2, 5)
    
    min_x, max_x = min(start_x, x), max(start_x, x)
    min_y, max_y = min(start_y, y), max(start_y, y)
    
    # Safety if start and end are same or close
    if abs(x - start_x) < 20 and abs(y - start_y) < 20:
        pyautogui.moveTo(x, y)
        return

    for _ in range(num_controls):
        # Create control points with deviation
        cx = random.randint(int(min_x), int(max_x))
        cy = random.randint(int(min_y), int(max_y))
        
        # Add meaningful deviation (human arc)
        deviation = random.randint(-200, 200)
        control_points.append((cx + deviation, cy + deviation))

    path = bezier_curve((start_x, start_y), (x, y), control_points)
    
    # Move
    # We can use PyAutoGUI's tweening, but we want the path
    # Just iterate through points
    for px, py in path:
        pyautogui.moveTo(px, py)
        # Random speed variation
        time.sleep(random.uniform(0.001, 0.01))
    
    pyautogui.moveTo(x, y)
