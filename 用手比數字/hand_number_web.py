#!/usr/bin/env python3
"""
手勢數字識別 - Web版本
識別 0-9 和點讚手勢
"""

import cv2
import mediapipe as mp
import math
import time
from collections import deque, Counter
from flask import Flask, render_template, Response
from flask_socketio import SocketIO, emit
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hand_number_detection_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# ======================
# MediaPipe 設定
# ======================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

# ======================
# 參數設定
# ======================
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [3, 6, 10, 14, 18]
FINGER_MARGIN = 0.025
INFER_INTERVAL = 0.15
VOTE_WINDOW = 3
VOTE_THRESHOLD = 2

# 投票歷史
history = deque(maxlen=VOTE_WINDOW)
last_emit = None
last_infer_time = 0

# 當前識別結果
current_detection = {
    'number': None,
    'confidence': 0,
    'history': []
}

# ======================
# 手勢辨識函數
# ======================
def thumb_extended(hand):
    """檢測拇指是否伸直"""
    thumb_tip = hand.landmark[4]
    index_tip = hand.landmark[8]
    wrist = hand.landmark[0]
    
    dist_thumb_index = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
    dist_thumb_wrist = math.hypot(thumb_tip.x - wrist.x, thumb_tip.y - wrist.y)
    
    distance_extended = dist_thumb_index > 0.26
    thumb_wrist_extended = dist_thumb_wrist > 0.23
    
    return thumb_wrist_extended and distance_extended

def detect_number(hand):
    """檢測手勢數字 0-9 和點讚"""
    thumb_ext = thumb_extended(hand)
    index_ext = hand.landmark[8].y < hand.landmark[6].y - FINGER_MARGIN
    middle_ext = hand.landmark[12].y < hand.landmark[10].y - FINGER_MARGIN
    ring_ext = hand.landmark[16].y < hand.landmark[14].y - FINGER_MARGIN
    pinky_ext = hand.landmark[20].y < hand.landmark[18].y - FINGER_MARGIN
    
    # 拇指彎曲的情況：0-4
    if not thumb_ext:
        if not index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return 0
        elif index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return 1
        elif index_ext and middle_ext and not ring_ext and not pinky_ext:
            return 2
        elif index_ext and middle_ext and ring_ext and not pinky_ext:
            return 3
        elif index_ext and middle_ext and ring_ext and pinky_ext:
            return 4
    
    # 拇指伸直的情況：5-9 + 讚
    else:
        if not index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return "👍"
        elif not index_ext and not middle_ext and not ring_ext and pinky_ext:
            return 6
        elif index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return 7
        elif index_ext and middle_ext and not ring_ext and not pinky_ext:
            return 8
        elif index_ext and middle_ext and ring_ext and not pinky_ext:
            return 9
        elif index_ext and middle_ext and ring_ext and pinky_ext:
            return 5
    
    return None

def get_number_emoji(value):
    """獲取數字的 emoji 表示"""
    emoji_map = {
        0: "0️⃣",
        1: "1️⃣",
        2: "2️⃣",
        3: "3️⃣",
        4: "4️⃣",
        5: "5️⃣",
        6: "6️⃣",
        7: "7️⃣",
        8: "8️⃣",
        9: "9️⃣",
        "👍": "👍"
    }
    return emoji_map.get(value, "❓")

# ======================
# 視頻處理
# ======================
camera = None
camera_lock = threading.Lock()

def get_camera():
    """獲取攝像頭實例"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(0)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera

def generate_frames():
    """生成視頻幀"""
    global last_emit, history, last_infer_time
    
    cap = get_camera()
    
    while True:
        success, frame = cap.read()
        if not success:
            break
        
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        current_time = time.time()
        
        # 處理手勢識別
        if current_time - last_infer_time >= INFER_INTERVAL:
            last_infer_time = current_time
            results = hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # 繪製手部地標
                    mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=3),
                        mp_draw.DrawingSpec(color=(255, 0, 0), thickness=2)
                    )
                    
                    # 檢測數字
                    number = detect_number(hand_landmarks)
                    
                    if number is not None:
                        # 智能清空：手勢變化時清空歷史
                        if len(history) > 0 and number != history[-1]:
                            history.clear()
                        
                        history.append(number)
                        
                        # 更新當前檢測結果
                        current_detection['number'] = number
                        current_detection['history'] = list(history)
                        
                        # 投票確認
                        if len(history) == VOTE_WINDOW:
                            value, count = Counter(history).most_common(1)[0]
                            current_detection['confidence'] = int((count / VOTE_WINDOW) * 100)
                            
                            if count >= VOTE_THRESHOLD and value != last_emit:
                                last_emit = value
                                # 通知前端
                                socketio.emit('number_detected', {
                                    'number': str(value),
                                    'emoji': get_number_emoji(value),
                                    'confidence': current_detection['confidence']
                                })
                                history.clear()
                    
                    # 在畫面上顯示當前檢測
                    if number is not None:
                        emoji = get_number_emoji(number)
                        cv2.putText(frame, emoji, (50, 80), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
            else:
                history.clear()
                current_detection['number'] = None
        
        # 編碼幀為JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    """主頁面"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """視頻流"""
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@socketio.on('connect')
def handle_connect():
    """客戶端連接"""
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    """客戶端斷開"""
    print('Client disconnected')

if __name__ == '__main__':
    print("=" * 60)
    print("🔢 手勢數字識別 - Web版")
    print("=" * 60)
    print("訪問地址: http://0.0.0.0:8000")
    print("按 Ctrl+C 停止服務器")
    print("=" * 60)
    
    socketio.run(app, host='0.0.0.0', port=8000, debug=False, allow_unsafe_werkzeug=True)

