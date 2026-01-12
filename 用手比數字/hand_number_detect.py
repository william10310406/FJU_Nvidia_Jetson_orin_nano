import cv2
import mediapipe as mp
import time
import math
from collections import deque, Counter

# ======================
# Camera config
# ======================
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

# ======================
# MediaPipe Hands
# ======================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
mp_draw = mp.solutions.drawing_utils

# ======================
# Landmark index
# ======================
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [3, 6, 10, 14, 18]

# ======================
# Tunable parameters (已調好)
# ======================
FINGER_MARGIN = 0.025      # 抗半彎抖動
INFER_INTERVAL = 0.15      # 推論頻率
VOTE_WINDOW = 3            # 投票窗口：3幀（降低以加快響應）
VOTE_THRESHOLD = 2         # 投票閾值：2票（降低以加快識別）
DEBUG_MODE = False         # 顯示調試信息（關閉以減少輸出）
HEADLESS_MODE = True       # 無GUI模式（適用於SSH或無顯示器環境）

# ======================
# Thumb angle detection (指尖距離法)
# ======================
def thumb_extended(hand):
    """
    檢測拇指是否伸直
    使用拇指尖和食指尖之間的距離：
    - 拇指伸直時（比5）：兩指距離大
    - 拇指彎曲時（比4）：兩指距離小
    """
    thumb_tip = hand.landmark[4]      # 拇指尖
    index_tip = hand.landmark[8]      # 食指尖
    thumb_mcp = hand.landmark[2]      # 拇指MCP關節
    index_mcp = hand.landmark[5]      # 食指MCP關節
    wrist = hand.landmark[0]          # 手腕
    
    # 計算拇指尖和食指尖之間的距離
    dist_thumb_index = math.hypot(
        thumb_tip.x - index_tip.x,
        thumb_tip.y - index_tip.y
    )
    
    # 計算基準距離：拇指MCP和食指MCP之間的距離
    dist_mcp_mcp = math.hypot(
        thumb_mcp.x - index_mcp.x,
        thumb_mcp.y - index_mcp.y
    )
    
    # 計算拇指尖到手腕的距離（輔助判斷）
    dist_thumb_wrist = math.hypot(
        thumb_tip.x - wrist.x,
        thumb_tip.y - wrist.y
    )
    
    # 方法1：指尖距離比值（輔助）
    if dist_mcp_mcp > 0:
        ratio = dist_thumb_index / dist_mcp_mcp
        ratio_extended = ratio > 1.95
    else:
        ratio_extended = False
        ratio = 0
    
    # 方法2：拇指尖和食指尖距離（輔助）
    # 實測數據：比4時0.198-0.203，比5時0.321-0.343
    distance_extended = dist_thumb_index > 0.26
    
    # 方法3：拇指尖到手腕距離（主要判斷）
    # 實測數據：比1時（拇指弯）0.138-0.172，比7時（拇指直）0.303-0.324
    # 這是最可靠的特徵！
    thumb_wrist_extended = dist_thumb_wrist > 0.23  # 閾值設為 0.23
    
    # 綜合判斷：拇指到手腕距離是主要條件
    result = thumb_wrist_extended and distance_extended
    
    # DEBUG: 印出詳細資訊
    if DEBUG_MODE:
        print(f"    [拇指DEBUG] "
              f"拇指尖<->食指尖: {dist_thumb_index:.3f}, "
              f"拇指MCP<->食指MCP: {dist_mcp_mcp:.3f}, "
              f"比值: {ratio:.3f}, "
              f"拇指->腕: {dist_thumb_wrist:.3f}, "
              f"比值OK: {ratio_extended}, 指尖距離OK: {distance_extended}, 腕距離OK(>0.23): {thumb_wrist_extended}, "
              f"結果: {result}")
    
    return result

# ======================
# Number detection (0–9)
# ======================
def detect_number(hand, debug_info=None):
    """
    檢測手勢數字 0-9
    0: 全部弯曲
    1: 食指
    2: 食指 + 中指
    3: 食指 + 中指 + 无名指
    4: 食指 + 中指 + 无名指 + 小指（拇指弯曲）
    5: 拇指 + 食指 + 中指 + 无名指 + 小指
    6: 拇指 + 小指
    7: 拇指 + 食指
    8: 拇指 + 食指 + 中指
    9: 拇指 + 食指 + 中指 + 无名指
    """
    # 檢測拇指
    thumb_ext = thumb_extended(hand)
    
    # 檢測各個手指
    index_ext = hand.landmark[8].y < hand.landmark[6].y - FINGER_MARGIN    # 食指
    middle_ext = hand.landmark[12].y < hand.landmark[10].y - FINGER_MARGIN  # 中指
    ring_ext = hand.landmark[16].y < hand.landmark[14].y - FINGER_MARGIN    # 無名指
    pinky_ext = hand.landmark[20].y < hand.landmark[18].y - FINGER_MARGIN   # 小指
    
    # 記錄調試信息
    if debug_info is not None:
        debug_info['thumb'] = thumb_ext
        debug_info['index'] = index_ext
        debug_info['middle'] = middle_ext
        debug_info['ring'] = ring_ext
        debug_info['pinky'] = pinky_ext
    
    # 拇指弯曲的情況：0-4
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
            return "👍"  # 讚：只有拇指伸直
        elif not index_ext and not middle_ext and not ring_ext and pinky_ext:
            return 6  # 拇指 + 小指
        elif index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return 7  # 拇指 + 食指
        elif index_ext and middle_ext and not ring_ext and not pinky_ext:
            return 8  # 拇指 + 食指 + 中指
        elif index_ext and middle_ext and ring_ext and not pinky_ext:
            return 9  # 拇指 + 食指 + 中指 + 無名指
        elif index_ext and middle_ext and ring_ext and pinky_ext:
            return 5  # 拇指 + 所有四指
    
    return None

# ======================
# Voting system
# ======================
history = deque(maxlen=VOTE_WINDOW)
last_emit = None
last_infer_time = 0

try:
    print("Hand number detection started (Ctrl+C to exit)")
    if HEADLESS_MODE:
        print("Running in HEADLESS mode (no GUI)")
    else:
        print("Press 'q' to quit, 'd' to toggle debug mode")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        now = time.time()
        if now - last_infer_time < INFER_INTERVAL:
            # GUI 模式下顯示畫面
            if not HEADLESS_MODE:
                cv2.imshow("Hand Number Detection", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('d'):
                    DEBUG_MODE = not DEBUG_MODE
                    print(f"Debug mode: {'ON' if DEBUG_MODE else 'OFF'}")
            continue
        last_infer_time = now

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        debug_info = {}
        
        if result.multi_hand_landmarks:
            hand = result.multi_hand_landmarks[0]
            
            # GUI 模式下繪製手部關鍵點
            if not HEADLESS_MODE:
                mp_draw.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    mp_draw.DrawingSpec(color=(255, 0, 0), thickness=2)
                )
            
            number = detect_number(hand, debug_info if DEBUG_MODE else None)
            
            # 智能清空：如果連續檢測到不同的數字，清空歷史重新開始
            if len(history) > 0 and number != history[-1] and number is not None:
                # 檢測到手勢變化，清空歷史
                history.clear()
            
            history.append(number)
            
            # 終端顯示當前檢測結果（DEBUG 模式）- 僅在手勢變化時顯示
            if DEBUG_MODE and HEADLESS_MODE:
                # 只在手勢變化或歷史記錄滿時顯示，避免重複輸出
                if len(history) == 0 or number != history[-1]:
                    thumb = debug_info.get('thumb', '?')
                    index = debug_info.get('index', '?')
                    middle = debug_info.get('middle', '?')
                    ring = debug_info.get('ring', '?')
                    pinky = debug_info.get('pinky', '?')
                    print(f"[檢測] 數字: {number} | 拇:{thumb} 食:{index} 中:{middle} 無:{ring} 小:{pinky}")

            if len(history) == VOTE_WINDOW:
                value, count = Counter(history).most_common(1)[0]

                if count >= VOTE_THRESHOLD and value != last_emit:
                    print(f"\n✓ 確認: {value}")
                    last_emit = value
                    history.clear()
        else:
            history.clear()

        # GUI 模式下顯示文字和畫面
        if not HEADLESS_MODE:
            display_text = "No hand detected"
            if result.multi_hand_landmarks:
                if DEBUG_MODE:
                    thumb = debug_info.get('thumb', '?')
                    index = debug_info.get('index', '?')
                    middle = debug_info.get('middle', '?')
                    ring = debug_info.get('ring', '?')
                    pinky = debug_info.get('pinky', '?')
                    display_text = f"數字: {number} | 拇:{thumb} 食:{index} 中:{middle} 無:{ring} 小:{pinky}"
                    display_text += f"\nHistory: {list(history)}"
                else:
                    display_text = f"Detected: {number}"
            
            y_offset = 30
            for line in display_text.split('\n'):
                cv2.putText(frame, line, (10, y_offset), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                y_offset += 25
            
            cv2.imshow("Hand Number Detection", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('d'):
                DEBUG_MODE = not DEBUG_MODE
                print(f"Debug mode: {'ON' if DEBUG_MODE else 'OFF'}")

except KeyboardInterrupt:
    print("\nExit")
finally:
    cap.release()
    cv2.destroyAllWindows()

