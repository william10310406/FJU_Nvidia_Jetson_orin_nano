#!/usr/bin/env python3
"""
剪刀石頭布手勢測試工具
用於收集和分析三種手勢的參數數據
"""

import cv2
import mediapipe as mp
import math

# ======================
# 模式設定
# ======================
HEADLESS_MODE = True  # 無頭模式（無GUI）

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
# 手部地標索引
# ======================
FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [2, 6, 10, 14, 18]

# ======================
# 測試用的阈值
# ======================
FINGER_MARGIN = 0.015
THUMB_WRIST_THRESHOLD = 0.18
THUMB_INDEX_THRESHOLD = 0.22

def thumb_extended(hand):
    """檢測拇指是否伸直"""
    thumb_tip = hand.landmark[4]
    wrist = hand.landmark[0]
    index_tip = hand.landmark[8]
    
    dist_thumb_wrist = math.hypot(thumb_tip.x - wrist.x, thumb_tip.y - wrist.y)
    dist_thumb_index = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
    
    is_extended = (dist_thumb_wrist > THUMB_WRIST_THRESHOLD) and (dist_thumb_index > THUMB_INDEX_THRESHOLD)
    
    return is_extended, dist_thumb_wrist, dist_thumb_index

def analyze_hand(hand):
    """分析手部狀態並返回詳細信息"""
    # 拇指檢測
    is_thumb_ext, thumb_wrist_dist, thumb_index_dist = thumb_extended(hand)
    
    # 其他四指檢測
    is_index_ext = hand.landmark[FINGER_TIPS[1]].y < hand.landmark[FINGER_PIPS[1]].y - FINGER_MARGIN
    is_middle_ext = hand.landmark[FINGER_TIPS[2]].y < hand.landmark[FINGER_PIPS[2]].y - FINGER_MARGIN
    is_ring_ext = hand.landmark[FINGER_TIPS[3]].y < hand.landmark[FINGER_PIPS[3]].y - FINGER_MARGIN
    is_pinky_ext = hand.landmark[FINGER_TIPS[4]].y < hand.landmark[FINGER_PIPS[4]].y - FINGER_MARGIN
    
    # 判斷手勢
    gesture = None
    if not is_thumb_ext and not is_index_ext and not is_middle_ext and not is_ring_ext and not is_pinky_ext:
        gesture = "石頭 (0)"
    elif is_index_ext and is_middle_ext and not is_ring_ext and not is_pinky_ext and not is_thumb_ext:
        gesture = "剪刀 (2)"
    elif is_thumb_ext and is_index_ext and is_middle_ext and is_ring_ext and is_pinky_ext:
        gesture = "布 (5)"
    else:
        gesture = "未識別"
    
    return {
        'gesture': gesture,
        'thumb': is_thumb_ext,
        'index': is_index_ext,
        'middle': is_middle_ext,
        'ring': is_ring_ext,
        'pinky': is_pinky_ext,
        'thumb_wrist_dist': thumb_wrist_dist,
        'thumb_index_dist': thumb_index_dist
    }

def main():
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ 無法開啟攝像頭")
        return
    
    print("=" * 60)
    print("🎮 剪刀石頭布手勢測試工具")
    print("=" * 60)
    print("請依次比出以下手勢，觀察參數變化：")
    print("  0️⃣  石頭：握拳")
    print("  ✌️  剪刀：食指+中指伸直")
    print("  ✋ 布：五指全伸")
    print()
    if HEADLESS_MODE:
        print("按 Ctrl+C 退出")
    else:
        print("按 'q' 退出")
    print("=" * 60)
    print()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    # 繪製手部地標
                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    
                    # 分析手勢
                    info = analyze_hand(hand_landmarks)
                    
                    # 在終端輸出詳細信息
                    print(f"\r手勢: {info['gesture']:12} | "
                          f"拇:{info['thumb']} 食:{info['index']} 中:{info['middle']} 無:{info['ring']} 小:{info['pinky']} | "
                          f"拇腕距:{info['thumb_wrist_dist']:.3f} 拇食距:{info['thumb_index_dist']:.3f}",
                          end='', flush=True)
                    
                    # 在畫面上顯示（僅GUI模式）
                    if not HEADLESS_MODE:
                        y_offset = 30
                        cv2.putText(frame, f"Gesture: {info['gesture']}", (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        
                        y_offset += 30
                        finger_text = f"T:{int(info['thumb'])} I:{int(info['index'])} M:{int(info['middle'])} R:{int(info['ring'])} P:{int(info['pinky'])}"
                        cv2.putText(frame, finger_text, (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                        
                        y_offset += 30
                        cv2.putText(frame, f"Thumb-Wrist: {info['thumb_wrist_dist']:.3f}", (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                        
                        y_offset += 25
                        cv2.putText(frame, f"Thumb-Index: {info['thumb_index_dist']:.3f}", (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
            
            if not HEADLESS_MODE:
                cv2.imshow("Gesture Test", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                # HEADLESS模式：延遲避免CPU過載
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    
    except KeyboardInterrupt:
        print("\n\n⚠️ 使用者中斷")
    
    finally:
        cap.release()
        if not HEADLESS_MODE:
            cv2.destroyAllWindows()
        print("\n\n✅ 測試結束")

if __name__ == "__main__":
    main()

