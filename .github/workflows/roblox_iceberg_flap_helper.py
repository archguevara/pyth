"""Roblox iceberg mini-game helper — phone-screen detection version.

F6: start/pause automation
F7: quit
F8: save a diagnostic screenshot (roblox_helper_preview.png)

Direct-run dependencies: py -m pip install opencv-python mss numpy pyautogui keyboard pillow

Keep the mini-game phone visible on the primary monitor. This is experimental;
stay at the PC and use F6 to pause. PyAutoGUI failsafe: move mouse to top-left.
"""
import base64, io, time
from pathlib import Path
import cv2, keyboard, mss, numpy as np, pyautogui
from PIL import Image

# Inner phone display bounds as fractions of the primary monitor.
PHONE_REGION = (0.349, 0.101, 0.539, 0.846)
PLAYER_TEMPLATE_B64 = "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"
MATCH_THRESHOLD = 0.55
SCALES = (0.75, 0.85, 0.95, 1.0, 1.10, 1.20, 1.30)
CLICK_COOLDOWN = 0.24
TARGET_MARGIN = 26
LOOK_AHEAD = 65
MIN_GAP_HEIGHT = 55
DEBUG_PRINT_EVERY = 1.0
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True

raw = base64.b64decode(PLAYER_TEMPLATE_B64)
template = cv2.cvtColor(np.array(Image.open(io.BytesIO(raw)).convert("RGB")), cv2.COLOR_RGB2GRAY)
running = False
last_click = 0.0
last_log = 0.0

def get_phone_frame(sct):
    mon = sct.monitors[1]
    l, t, r, b = PHONE_REGION
    x1, y1 = mon["left"] + int(mon["width"]*l), mon["top"] + int(mon["height"]*t)
    x2, y2 = mon["left"] + int(mon["width"]*r), mon["top"] + int(mon["height"]*b)
    shot = sct.grab({"left":x1, "top":y1, "width":x2-x1, "height":y2-y1})
    return cv2.cvtColor(np.array(shot), cv2.COLOR_BGRA2BGR), (x1, y1)

def locate_player(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    best = None
    for scale in SCALES:
        w, h = max(12,int(template.shape[1]*scale)), max(12,int(template.shape[0]*scale))
        if w >= gray.shape[1] or h >= gray.shape[0]:
            continue
        resized = cv2.resize(template, (w,h), interpolation=cv2.INTER_AREA)
        result = cv2.matchTemplate(gray, resized, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(result)
        if best is None or score > best[0]: best = (score,loc,w,h)
    if best is None or best[0] < MATCH_THRESHOLD: return None
    score,(x,y),w,h = best
    return x+w//2, y+h//2, score

def safe_vertical_gap(frame, x):
    x = int(np.clip(x, 0, frame.shape[1]-1))
    hsv = cv2.cvtColor(frame[:,x:x+1], cv2.COLOR_BGR2HSV)[:,0,:]
    hue,sat,val = hsv[:,0],hsv[:,1],hsv[:,2]
    icy = (val > 165) & ((((hue >= 75)&(hue <= 112))&(sat > 45)) | (sat < 55))
    y0,y1 = int(frame.shape[0]*0.13), int(frame.shape[0]*0.82)
    clear = ~icy
    clear[:y0] = False; clear[y1:] = False
    runs=[]; start=None
    for y,ok in enumerate(clear):
        if ok and start is None: start=y
        elif not ok and start is not None:
            if y-start >= MIN_GAP_HEIGHT: runs.append((start,y-1))
            start=None
    if start is not None and len(clear)-start >= MIN_GAP_HEIGHT: runs.append((start,len(clear)-1))
    if not runs: return None
    a,b = max(runs,key=lambda q:(q[1]-q[0])-0.25*abs((q[0]+q[1])//2-frame.shape[0]//2))
    return (a+b)//2

def save_preview(frame, player=None, target_y=None):
    out=frame.copy()
    if player:
        x,y,score=player
        cv2.rectangle(out,(x-55,y-55),(x+55,y+55),(0,255,0),2)
        cv2.putText(out,f"match {score:.2f}",(max(4,x-50),max(20,y-60)),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,0),1)
    if target_y is not None: cv2.line(out,(0,target_y),(out.shape[1]-1,target_y),(0,0,255),2)
    path=Path.cwd()/"roblox_helper_preview.png"
    cv2.imwrite(str(path),out)
    print(f"Saved preview: {path}")

def main():
    global running,last_click,last_log
    print("Ready: F6 start/pause | F7 quit | F8 save preview")
    print("Detection is restricted to the phone mini-game area.")
    with mss.mss() as sct:
        while True:
            if keyboard.is_pressed("F7"):
                print("Exiting."); break
            if keyboard.is_pressed("F8"):
                frame,_=get_phone_frame(sct)
                player=locate_player(frame)
                target=safe_vertical_gap(frame,(player[0]+LOOK_AHEAD) if player else frame.shape[1]//2)
                save_preview(frame,player,target); time.sleep(0.45)
            if keyboard.is_pressed("F6"):
                running=not running
                print("Automation:","ON" if running else "OFF")
                time.sleep(0.4)
            if not running:
                time.sleep(0.03); continue
            frame,origin=get_phone_frame(sct)
            player=locate_player(frame)
            if player is None:
                if time.time()-last_log > DEBUG_PRINT_EVERY:
                    print("Player not detected inside phone area. Press F8 to save a preview.")
                    last_log=time.time()
                time.sleep(0.05); continue
            px,py,score=player
            target_y=safe_vertical_gap(frame,px+LOOK_AHEAD)
            if target_y is not None and py > target_y+TARGET_MARGIN and time.time()-last_click >= CLICK_COOLDOWN:
                pyautogui.click(origin[0]+px,origin[1]+py)
                last_click=time.time()
            if time.time()-last_log > DEBUG_PRINT_EVERY:
                print(f"player_y={py}, target_y={target_y}, match={score:.2f}")
                last_log=time.time()
            time.sleep(0.03)

if __name__ == "__main__": main()
