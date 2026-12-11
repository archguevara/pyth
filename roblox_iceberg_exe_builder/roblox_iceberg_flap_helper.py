"""
Roblox Flappy-style iceberg helper
- F6: start/stop automation
- F7: quit
- F8: show a one-time screenshot preview (optional)

Install:
    py -m pip install opencv-python mss numpy pyautogui keyboard pillow

Run Roblox in windowed/borderless mode at roughly the same scale as the reference image.
Run this script. Click Roblox once so it has focus, then press F6.
"""

import base64
import io
import time

import cv2
import keyboard
import mss
import numpy as np
import pyautogui
from PIL import Image

# The player crop is taken from the screenshot you supplied.
PLAYER_TEMPLATE_B64 = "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"

# If the game is not full-screen, set this to (left, top, width, height).
# Example: GAME_REGION = (100, 50, 900, 700)
GAME_REGION = None

# Tuning values
CLICK_COOLDOWN = 0.20       # minimum seconds between flap clicks
TARGET_MARGIN = 24          # vertical tolerance around the safe target
LOOK_AHEAD = 105            # pixels ahead of the character to inspect
MIN_GAP_HEIGHT = 75         # ignore tiny detected safe spaces
MATCH_THRESHOLD = 0.48      # lower if character is not being detected
DEBUG_PRINT_EVERY = 1.0

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True   # move mouse to top-left corner to abort

template_bytes = base64.b64decode(PLAYER_TEMPLATE_B64)
template_img = Image.open(io.BytesIO(template_bytes)).convert("RGB")
template = cv2.cvtColor(np.array(template_img), cv2.COLOR_RGB2BGR)

running = False
last_click = 0.0
last_log = 0.0
last_match_center = None

def grab_screen(sct):
    mon = sct.monitors[1]
    if GAME_REGION:
        left, top, width, height = GAME_REGION
        shot = sct.grab({"left": left, "top": top, "width": width, "height": height})
        return cv2.cvtColor(np.array(shot), cv2.COLOR_BGRA2BGR), (left, top)
    shot = sct.grab(mon)
    return cv2.cvtColor(np.array(shot), cv2.COLOR_BGRA2BGR), (mon["left"], mon["top"])

def locate_player(frame):
    # Try a few scales because Roblox may render at a different resolution.
    best = None
    for scale in (0.75, 0.85, 0.95, 1.0, 1.10, 1.20, 1.30):
        w = max(12, int(template.shape[1] * scale))
        h = max(12, int(template.shape[0] * scale))
        if h >= frame.shape[0] or w >= frame.shape[1]:
            continue
        resized = cv2.resize(template, (w, h), interpolation=cv2.INTER_AREA)
        result = cv2.matchTemplate(frame, resized, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(result)
        if best is None or score > best[0]:
            best = (score, loc, w, h)
    if best is None or best[0] < MATCH_THRESHOLD:
        return None
    score, (x, y), w, h = best
    return (x + w // 2, y + h // 2, score)

def safe_vertical_gap(frame, x):
    """Estimate the largest clear vertical interval at a scan line ahead."""
    x = int(np.clip(x, 0, frame.shape[1] - 1))
    hsv = cv2.cvtColor(frame[:, x:x+1], cv2.COLOR_BGR2HSV)[:, 0, :]

    # Icebergs are generally bright, pale cyan/white versus the saturated blue sky.
    # This is a heuristic; clouds and UI can also be classified as obstacles.
    hue, sat, val = hsv[:, 0], hsv[:, 1], hsv[:, 2]
    icy = (val > 175) & (sat < 205) & ((hue > 70) & (hue < 115) | (sat < 65))

    # Exclude the top/bottom HUD areas where possible.
    y0 = int(frame.shape[0] * 0.12)
    y1 = int(frame.shape[0] * 0.84)
    clear = ~icy
    clear[:y0] = False
    clear[y1:] = False

    runs = []
    start = None
    for y, is_clear in enumerate(clear):
        if is_clear and start is None:
            start = y
        elif not is_clear and start is not None:
            if y - start >= MIN_GAP_HEIGHT:
                runs.append((start, y - 1))
            start = None
    if start is not None and len(clear) - start >= MIN_GAP_HEIGHT:
        runs.append((start, len(clear) - 1))

    if not runs:
        return None

    # Prefer the largest clear interval; this avoids aiming at tiny gaps.
    a, b = max(runs, key=lambda r: r[1] - r[0])
    return (a + b) // 2

def main():
    global running, last_click, last_log
    print("Ready. Focus Roblox, then press F6 to start/stop. F7 quits.")
    print("Safety: move mouse to the top-left corner to trigger PyAutoGUI failsafe.")

    with mss.mss() as sct:
        while True:
            if keyboard.is_pressed("F7"):
                print("Exiting.")
                break

            if keyboard.is_pressed("F6"):
                running = not running
                print("Automation:", "ON" if running else "OFF")
                time.sleep(0.35)  # debounce hotkey

            if not running:
                time.sleep(0.03)
                continue

            frame, origin = grab_screen(sct)
            player = locate_player(frame)
            if player is None:
                if time.time() - last_log > DEBUG_PRINT_EVERY:
                    print("Can't locate character. Check game scale/region or lower MATCH_THRESHOLD.")
                    last_log = time.time()
                time.sleep(0.04)
                continue

            px, py, score = player
            target_y = safe_vertical_gap(frame, px + LOOK_AHEAD)

            if target_y is not None:
                # A flap is a single click impulse. Click only when the character
                # is below the middle of the currently estimated safe gap.
                if py > target_y + TARGET_MARGIN and time.time() - last_click >= CLICK_COOLDOWN:
                    screen_x = origin[0] + px
                    screen_y = origin[1] + py
                    pyautogui.click(screen_x, screen_y)
                    last_click = time.time()

            if time.time() - last_log > DEBUG_PRINT_EVERY:
                print(f"player_y={py}, target_y={target_y}, match={score:.2f}")
                last_log = time.time()

            time.sleep(0.025)

if __name__ == "__main__":
    main()
