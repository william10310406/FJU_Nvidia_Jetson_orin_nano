#!/usr/bin/env python3
"""
剪刀石頭布遊戲 - Web版本
使用Flask + WebSocket實現實時視頻流和遊戲
"""

import cv2
import mediapipe as mp
import math
import time
import random
from collections import deque, Counter
from flask import Flask, render_template, Response
from flask_socketio import SocketIO, emit
import base64
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rock_paper_scissors_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# ======================
# 遊戲狀態
# ======================
game_state = {
    'status': 'waiting',  # waiting, countdown, detecting, result
    'countdown': 0,
    'player_choice': None,
    'computer_choice': None,
    'result': None,
    'player_score': 0,
    'computer_score': 0,
    'round': 0
}

# ======================
# MediaPipe 設定
# ======================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# ======================
# 參數設定
# ======================
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [2, 6, 10, 14, 18]
FINGER_MARGIN = 0.005
INFER_INTERVAL = 0.15
VOTE_WINDOW = 3
VOTE_THRESHOLD = 2

# 投票歷史
history = deque(maxlen=VOTE_WINDOW)
last_emit = None

# ======================
# 手勢辨識函數
# ======================
def thumb_extended(hand):
    """檢測拇指是否伸直"""
    thumb_tip = hand.landmark[4]
    wrist = hand.landmark[0]
    index_tip = hand.landmark[8]
    
    dist_thumb_wrist = math.hypot(thumb_tip.x - wrist.x, thumb_tip.y - wrist.y)
    dist_thumb_index = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
    
    distance_extended = dist_thumb_index > 0.21
    thumb_wrist_extended = dist_thumb_wrist > 0.20
    
    return thumb_wrist_extended and distance_extended

def detect_hand_gesture(hand):
    """檢測手勢並返回對應的數字"""
    is_thumb_extended = thumb_extended(hand)
    is_index_extended = hand.landmark[FINGER_TIPS[1]].y < hand.landmark[FINGER_PIPS[1]].y - FINGER_MARGIN
    is_middle_extended = hand.landmark[FINGER_TIPS[2]].y < hand.landmark[FINGER_PIPS[2]].y - FINGER_MARGIN
    is_ring_extended = hand.landmark[FINGER_TIPS[3]].y < hand.landmark[FINGER_PIPS[3]].y - FINGER_MARGIN
    is_pinky_extended = hand.landmark[FINGER_TIPS[4]].y < hand.landmark[FINGER_PIPS[4]].y - FINGER_MARGIN
    
    # 判斷剪刀石頭布手勢
    if not is_thumb_extended and not is_index_extended and not is_middle_extended and not is_ring_extended and not is_pinky_extended:
        return 0  # 石頭 (握拳)
    if is_index_extended and is_middle_extended and not is_ring_extended and not is_pinky_extended and not is_thumb_extended:
        return 2  # 剪刀 (食指+中指伸直，其他彎曲)
    if is_thumb_extended and is_index_extended and is_middle_extended and is_ring_extended and is_pinky_extended:
        return 5  # 布 (五指全伸)
    
    return None

def get_gesture_name(value):
    """獲取手勢名稱"""
    if value == 0:
        return "石頭"
    elif value == 2:
        return "剪刀"
    elif value == 5:
        return "布"
    return "未識別"

def judge_winner(player, computer):
    """判斷勝負"""
    if player == computer:
        return "平手"
    if (player == 0 and computer == 2) or \
       (player == 2 and computer == 5) or \
       (player == 5 and computer == 0):
        return "玩家勝利"
    return "電腦勝利"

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
    return camera

def generate_frames():
    """生成視頻幀"""
    global last_emit, history
    last_infer_time = 0
    
    cap = get_camera()
    
    while True:
        success, frame = cap.read()
        if not success:
            break
        
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)
        
        current_time = time.time()
        detected_gesture = None
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 繪製手部地標
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                # 檢測手勢（在檢測模式下）
                if game_state['status'] == 'detecting':
                    if current_time - last_infer_time >= INFER_INTERVAL:
                        last_infer_time = current_time
                        number = detect_hand_gesture(hand_landmarks)
                        
                        if number is not None:
                            history.append(number)
                            
                            if len(history) == VOTE_WINDOW:
                                counter = Counter(history)
                                most_common = counter.most_common(1)[0]
                                if most_common[1] >= VOTE_THRESHOLD:
                                    value = most_common[0]
                                    if value != last_emit:
                                        last_emit = value
                                        detected_gesture = value
                                        # 更新玩家選擇
                                        game_state['player_choice'] = value
                                        socketio.emit('player_choice', {'choice': value, 'name': get_gesture_name(value)})
        
        # 在畫面上顯示遊戲狀態
        if game_state['status'] == 'countdown':
            text = f"倒數: {game_state['countdown']}"
            cv2.putText(frame, text, (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
        elif game_state['status'] == 'detecting':
            cv2.putText(frame, "出拳！", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 3)
            if game_state['player_choice'] is not None:
                choice_text = get_gesture_name(game_state['player_choice'])
                cv2.putText(frame, f"你: {choice_text}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        # 編碼幀為JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    """主頁面"""
    return render_template('game.html')

@app.route('/video_feed')
def video_feed():
    """視頻流"""
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@socketio.on('start_game')
def handle_start_game():
    """開始遊戲"""
    global last_emit, history
    
    game_state['status'] = 'countdown'
    game_state['countdown'] = 3
    game_state['player_choice'] = None
    game_state['computer_choice'] = None
    game_state['result'] = None
    history.clear()
    last_emit = None
    
    emit('game_status', game_state)
    
    # 倒數計時
    def countdown():
        for i in range(3, 0, -1):
            game_state['countdown'] = i
            socketio.emit('game_status', game_state)
            time.sleep(1)
        
        # 進入檢測模式
        game_state['status'] = 'detecting'
        game_state['countdown'] = 0
        socketio.emit('game_status', game_state)
        
        # 等待3秒檢測
        time.sleep(3)
        
        # 顯示結果
        if game_state['player_choice'] is None:
            game_state['status'] = 'result'
            game_state['result'] = '未檢測到手勢'
            socketio.emit('game_status', game_state)
        else:
            # 電腦出拳
            game_state['computer_choice'] = random.choice([0, 2, 5])
            result = judge_winner(game_state['player_choice'], game_state['computer_choice'])
            game_state['result'] = result
            game_state['status'] = 'result'
            game_state['round'] += 1
            
            if result == "玩家勝利":
                game_state['player_score'] += 1
            elif result == "電腦勝利":
                game_state['computer_score'] += 1
            
            socketio.emit('game_status', game_state)
    
    threading.Thread(target=countdown, daemon=True).start()

@socketio.on('connect')
def handle_connect():
    """客戶端連接"""
    emit('game_status', game_state)
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    """客戶端斷開"""
    print('Client disconnected')

if __name__ == '__main__':
    print("=" * 60)
    print("🎮 剪刀石頭布遊戲 - Web版")
    print("=" * 60)
    print("訪問地址: http://0.0.0.0:5000")
    print("按 Ctrl+C 停止服務器")
    print("=" * 60)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)

