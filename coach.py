import cv2
import os
import urllib.request
import time

# 1. Automatic AI Model Downloader
xml_name = 'haarcascade_frontalface_default.xml'
xml_url = 'https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml'
if not os.path.exists(xml_name):
    urllib.request.urlretrieve(xml_url, xml_name)

face_cascade = cv2.CascadeClassifier(xml_name)
cap = cv2.VideoCapture(0)

# --- GAME STATES (State Machine Logic) ---
STATE_MENU = 0
STATE_PLAYING = 1
STATE_GAMEOVER = 2

current_state = STATE_MENU
score = 0
round_duration = 30
start_time = 0

print("AI Boxing Coach is Ready! Check your camera window.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    
    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape
    center_x, center_y = width // 2, height // 2
    
    # Capture keyboard input
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'): # Press 'q' anytime to quit
        break
        
    # === STATE 1: MAIN MENU ===
    if current_state == STATE_MENU:
        cv2.putText(frame, 'AI BOXING COACH', (center_x - 190, center_y - 50), cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 3)
        cv2.putText(frame, 'Press SPACEBAR to Start', (center_x - 170, center_y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if key == ord(' '): # Spacebar pressed
            score = 0
            start_time = time.time()
            current_state = STATE_PLAYING

    # === STATE 2: PLAYING THE GAME ===
    elif current_state == STATE_PLAYING:
        elapsed_time = int(time.time() - start_time)
        time_left = round_duration - elapsed_time

        if time_left <= 0:
            current_state = STATE_GAMEOVER
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
        
        cv2.rectangle(frame, (center_x - 120, center_y - 150), (center_x + 120, center_y + 100), (0, 0, 255), 2)
        is_in_danger = False

        for (x, y, w, h) in faces:
            head_center_x = x + w // 2
            if (center_x - 120 < head_center_x < center_x + 120):
                is_in_danger = True
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 3)
                cv2.putText(frame, 'SLIP!!', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
                cv2.putText(frame, 'SAFE', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        if is_in_danger:
            score -= 1
        else:
            score += 2

        cv2.putText(frame, f'Time: {time_left}s', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, f'Score: {score}', (width - 250, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    # === STATE 3: GAME OVER ===
    elif current_state == STATE_GAMEOVER:
        cv2.putText(frame, 'TIME UP!', (center_x - 120, center_y - 80), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 255), 4)
        cv2.putText(frame, f'Final Score: {score}', (center_x - 130, center_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
        cv2.putText(frame, 'Press SPACEBAR to Play Again', (center_x - 190, center_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame, 'Press Q to Quit', (center_x - 100, center_y + 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
        
        if key == ord(' '): # Spacebar pressed
            score = 0
            start_time = time.time()
            current_state = STATE_PLAYING

    cv2.imshow('AI Boxing Coach', frame)

cap.release()
cv2.destroyAllWindows()