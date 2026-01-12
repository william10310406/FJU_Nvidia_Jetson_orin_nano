import cv2
import mediapipe as mp
import time
import math
import random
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

# ======================
# Landmark index
# ======================
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [3, 6, 10, 14, 18]

# ======================
# Tunable parameters
# ======================
FINGER_MARGIN = 0.005      # 大幅降低閾值，讓無名指和小指更容易被識別為伸直
INFER_INTERVAL = 0.15
VOTE_WINDOW = 3
VOTE_THRESHOLD = 2

# ======================
# Game settings
# ======================
COUNTDOWN_TIME = 3  # 倒數秒數
GESTURE_MAP = {
    0: "石頭 ✊",
    2: "剪刀 ✌️",
    5: "布 🖐️"
}
WIN_CONDITIONS = {
    "石頭 ✊": "剪刀 ✌️",    # 石頭贏剪刀
    "剪刀 ✌️": "布 🖐️",      # 剪刀贏布
    "布 🖐️": "石頭 ✊"       # 布贏石頭
}

# Game stats
stats = {"win": 0, "lose": 0, "draw": 0}

# ======================
# Thumb detection
# ======================
def thumb_extended(hand):
    """檢測拇指是否伸直"""
    thumb_tip = hand.landmark[4]
    index_tip = hand.landmark[8]
    thumb_mcp = hand.landmark[2]
    index_mcp = hand.landmark[5]
    wrist = hand.landmark[0]
    
    # 計算拇指尖和食指尖之間的距離
    dist_thumb_index = math.hypot(
        thumb_tip.x - index_tip.x,
        thumb_tip.y - index_tip.y
    )
    
    # 計算基準距離
    dist_mcp_mcp = math.hypot(
        thumb_mcp.x - index_mcp.x,
        thumb_mcp.y - index_mcp.y
    )
    
    # 計算拇指尖到手腕的距離
    dist_thumb_wrist = math.hypot(
        thumb_tip.x - wrist.x,
        thumb_tip.y - wrist.y
    )
    
    # 判斷邏輯 - 根據實測數據調整（剪刀:0.159-0.198, 布:0.182-0.346, 有重疊區域）
    # 因為剪刀和布的拇腕距有重疊，需要提高閾值並同時檢查拇食距
    distance_extended = dist_thumb_index > 0.21  # 拇指到食指尖的距離
    thumb_wrist_extended = dist_thumb_wrist > 0.20  # 提高到 0.20，避免剪刀的 0.198 被誤判
    
    return thumb_wrist_extended and distance_extended

# ======================
# Gesture detection (只檢測 0, 2, 5)
# ======================
def detect_gesture(hand, debug=False):
    """檢測剪刀石頭布手勢"""
    thumb_ext = thumb_extended(hand)
    
    index_ext = hand.landmark[8].y < hand.landmark[6].y - FINGER_MARGIN
    middle_ext = hand.landmark[12].y < hand.landmark[10].y - FINGER_MARGIN
    ring_ext = hand.landmark[16].y < hand.landmark[14].y - FINGER_MARGIN
    pinky_ext = hand.landmark[20].y < hand.landmark[18].y - FINGER_MARGIN
    
    if debug:
        print(f"    [手指狀態] 拇:{thumb_ext} 食:{index_ext} 中:{middle_ext} 無:{ring_ext} 小:{pinky_ext}")
    
    # 石頭：拳頭（所有手指弯曲）
    if not thumb_ext and not index_ext and not middle_ext and not ring_ext and not pinky_ext:
        return 0
    
    # 剪刀：食指 + 中指（拇指弯曲）- 加強判斷
    if not thumb_ext and index_ext and middle_ext and not ring_ext and not pinky_ext:
        return 2
    
    # 布：五指全伸 - 加強判斷
    if thumb_ext and index_ext and middle_ext and ring_ext and pinky_ext:
        return 5
    
    return None

# ======================
# Judge winner
# ======================
def judge_game(player_gesture, computer_gesture):
    """判斷勝負"""
    if player_gesture == computer_gesture:
        return "平手"
    elif WIN_CONDITIONS[player_gesture] == computer_gesture:
        return "你贏了"
    else:
        return "你輸了"

# ======================
# Main game loop
# ======================
def play_round():
    """玩一輪遊戲"""
    print("\n" + "="*60)
    print("準備！請在倒數結束時出拳...")
    print("="*60)
    
    # 倒數
    for i in range(COUNTDOWN_TIME, 0, -1):
        print(f"\n⏰ {i}...")
        time.sleep(1)
    
    print("\n👊 出拳！")
    time.sleep(0.3)  # 給一點時間擺好姿勢
    
    # 收集玩家手勢
    history = deque(maxlen=VOTE_WINDOW)
    start_time = time.time()
    max_detect_time = 2.0  # 最多2秒檢測時間
    
    print("⏳ 檢測中...")
    
    while time.time() - start_time < max_detect_time:
        ret, frame = cap.read()
        if not ret:
            continue
        
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)
        
        if result.multi_hand_landmarks:
            hand = result.multi_hand_landmarks[0]
            gesture = detect_gesture(hand, debug=True)  # 開啟調試
            
            if gesture in [0, 2, 5]:
                history.append(gesture)
                
                # 快速判斷：收集到足夠數據就結束
                if len(history) == VOTE_WINDOW:
                    value, count = Counter(history).most_common(1)[0]
                    if count >= VOTE_THRESHOLD:
                        break
        
        time.sleep(INFER_INTERVAL)
    
    # 判斷玩家出拳
    if len(history) >= VOTE_THRESHOLD:
        player_num, count = Counter(history).most_common(1)[0]
        if count >= VOTE_THRESHOLD and player_num in GESTURE_MAP:
            player_gesture = GESTURE_MAP[player_num]
        else:
            print("❌ 無法識別你的手勢，請重試！")
            return None
    else:
        print("❌ 未檢測到有效手勢，請重試！")
        return None
    
    # 電腦隨機出拳
    computer_num = random.choice([0, 2, 5])
    computer_gesture = GESTURE_MAP[computer_num]
    
    # 顯示結果
    print("\n" + "="*60)
    print(f"👤 你出的是：{player_gesture}")
    print(f"🤖 電腦出的是：{computer_gesture}")
    print("-"*60)
    
    # 判斷勝負
    result = judge_game(player_gesture, computer_gesture)
    
    if result == "你贏了":
        print("🎉 " + result + "！")
        stats["win"] += 1
    elif result == "你輸了":
        print("😢 " + result + "！")
        stats["lose"] += 1
    else:
        print("🤝 " + result + "！")
        stats["draw"] += 1
    
    # 顯示戰績
    total = stats["win"] + stats["lose"] + stats["draw"]
    print(f"\n📊 當前戰績：勝 {stats['win']} | 負 {stats['lose']} | 平 {stats['draw']} | 總計 {total} 局")
    if total > 0:
        win_rate = stats['win'] / total * 100
        print(f"   勝率：{win_rate:.1f}%")
    print("="*60)
    
    return result

# ======================
# Main
# ======================
try:
    print("🎮 剪刀石頭布遊戲 🎮")
    print("="*60)
    print("手勢說明：")
    print("  ✊ 石頭 = 握拳（0）")
    print("  ✌️  剪刀 = 食指+中指（2）")
    print("  🖐️  布 = 五指全伸（5）")
    print("="*60)
    print("\n按 Ctrl+C 結束遊戲\n")
    
    while True:
        # 詢問是否繼續
        user_input = input("\n按 Enter 開始新一輪，或輸入 'q' 退出：")
        if user_input.lower() == 'q':
            break
        
        play_round()

except KeyboardInterrupt:
    print("\n\n遊戲結束！")

finally:
    # 顯示最終戰績
    print("\n" + "="*60)
    print("📊 最終戰績")
    print("="*60)
    total = stats["win"] + stats["lose"] + stats["draw"]
    if total > 0:
        print(f"勝：{stats['win']} 局")
        print(f"負：{stats['lose']} 局")
        print(f"平：{stats['draw']} 局")
        print(f"總計：{total} 局")
        win_rate = stats['win'] / total * 100
        print(f"勝率：{win_rate:.1f}%")
        
        if win_rate >= 60:
            print("\n🏆 太厲害了！你是剪刀石頭布高手！")
        elif win_rate >= 40:
            print("\n💪 不錯的表現！")
        else:
            print("\n😅 繼續加油！")
    else:
        print("未進行任何遊戲")
    print("="*60)
    
    cap.release()
    cv2.destroyAllWindows()

