import mss
import numpy as np
import keyboard
import time               
import sys

# --- DETECTION PARAMETERS ---
BASE_X = 160
Y_TOP = 285
Y_BOTTOM = 320
HEIGHT = (Y_BOTTOM - Y_TOP) + 1
BASE_WIDTH = 25
MIN_PIXEL_COUNT = 8

running = True

def stop_bot():
    global running
    print("\n[!] Exit requested.")
    running = False
        
# Global hotkeys (instant response, zero loop overhead)
keyboard.add_hotkey('q', stop_bot)
keyboard.add_hotkey('esc', stop_bot)

print("Starting in 5 seconds... Switch to Chrome Dino.")
print("Press 'q' or 'Esc' anytime to exit.")
time.sleep(5)
print("Running at maximum FPS!")

start_time = time.time()

try:
    with mss.mss() as sct:
        while running:
            elapsed = time.time() - start_time
            dynamic_width = int(BASE_WIDTH + min(elapsed * 0.35, 40))

            monitor = {
                "left": BASE_X,
                "top": Y_TOP,
                "width": dynamic_width,
                "height": HEIGHT
            }

            # 1. Grab raw screen buffer directly without extra copies
            raw = sct.grab(monitor)
            
            # 2. View as uint8 without copying memory (shape: H x W x 4)
            img = np.frombuffer(raw.raw, dtype=np.uint8).reshape((HEIGHT, dynamic_width, 4))

            # 3. Work with a single channel (Green channel: index 1)
            # Chrome Dino is monochrome/grayscale, so Green channel represents luminance accurately
            green_channel = img[:, :, 1]
            bg_green = green_channel[0, 0]

            # 4. Fast difference calculation using uint8 clipping
            # Obstacles are darker or lighter by > 28 intensity units
            if bg_green > 128:
                # Daytime: obstacles are darker than background
                obstacle_mask = (bg_green - green_channel) > 28
            else:
                # Night mode: obstacles are lighter than background
                obstacle_mask = (green_channel - bg_green) > 28

            # 5. Immediate jump trigger
            if np.count_nonzero(obstacle_mask) >= MIN_PIXEL_COUNT:
                keyboard.send('space')  # Sends press + release in one native kernel event
                
                # Dynamic cooldown: jump arc duration shrinks as game accelerates
                cooldown = max(0.16, 0.25 - (elapsed * 0.001))
                time.sleep(cooldown)

except KeyboardInterrupt:
    print("\n[!] Stopped via Ctrl+C.")

finally:
    keyboard.unhook_all()
    print("Clean exit complete.")
    sys.exit(0)