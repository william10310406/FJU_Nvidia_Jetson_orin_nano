#!/usr/bin/env python3
"""
AI 虛擬助手對話系統
使用 C270 攝像頭和麥克風與真正的 AI 對話
支持 OpenAI ChatGPT 或開源 AI
"""

import cv2
import time
import os
import asyncio
import edge_tts
import warnings
warnings.filterwarnings('ignore', category=FutureWarning)
from flask import Flask, render_template, Response, send_file
from flask_socketio import SocketIO, emit
from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ai_assistant_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# AI 配置
AI_MODE = os.getenv('AI_MODE', 'gemini')  # 'gemini', 'openai', 或 'ollama'
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')  # 從環境變量讀取
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')  # Google Gemini API Key（免費）

# 對話歷史
conversation_history = []

# 攝像頭
camera = None

# TTS 語音目錄
TTS_DIR = Path("static/tts")
TTS_DIR.mkdir(parents=True, exist_ok=True)

def get_camera():
    """獲取攝像頭實例"""
    global camera
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(0)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera

def generate_frames():
    """生成視頻流"""
    cap = get_camera()
    
    while True:
        success, frame = cap.read()
        if not success:
            break
        
        # 鏡像翻轉
        frame = cv2.flip(frame, 1)
        
        # 添加狀態提示
        status_text = f"AI Mode: {AI_MODE.upper()}"
        cv2.putText(frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # 編碼為 JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

async def generate_speech(text, output_file):
    """使用 Edge TTS 生成真人級語音"""
    # 使用台灣女聲（非常自然）
    voice = "zh-TW-HsiaoChenNeural"  # 曉臻（女）- 自然溫柔
    # 其他選項：
    # "zh-TW-YunJheNeural"  # 雲哲（男）
    # "zh-TW-HsiaoYuNeural"  # 曉雨（女）- 活潑
    
    # 語速和音調調整（讓聲音更自然）
    communicate = edge_tts.Communicate(
        text, 
        voice,
        rate='+0%',      # 正常語速
        volume='+0%',    # 正常音量
        pitch='+0Hz'     # 正常音調
    )
    await communicate.save(str(output_file))

def text_to_speech(text):
    """將文字轉換為語音文件"""
    try:
        # 生成唯一文件名
        timestamp = int(time.time() * 1000)
        filename = f"speech_{timestamp}.mp3"
        filepath = TTS_DIR / filename
        
        # 生成語音（同步調用異步函數）
        asyncio.run(generate_speech(text, filepath))
        
        return filename
    except Exception as e:
        print(f"TTS 錯誤：{e}")
        return None

def chat_with_gemini(user_message):
    """使用 Google Gemini API（完全免費！）"""
    try:
        from google import genai
        from google.genai import types
        
        if not GEMINI_API_KEY:
            return "❌ 錯誤：未設置 GEMINI_API_KEY 環境變量。\n\n獲取免費 API Key：https://aistudio.google.com/apikey"
        
        # 創建客戶端
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        # 構建對話消息
        messages = []
        
        # 添加系統提示（作為第一條用戶消息）
        messages.append({
            "role": "user",
            "parts": [{"text": "你是一個友善、幽默的 AI 虛擬助手，名叫小艾。你會用繁體中文回答，回答要簡潔但有趣。請記住這個設定。"}]
        })
        messages.append({
            "role": "model",
            "parts": [{"text": "好的！我是小艾，你友善又幽默的 AI 助手。我會用繁體中文簡潔有趣地回答你的問題！"}]
        })
        
        # 添加歷史對話
        for msg in conversation_history[-8:]:
            role = "user" if msg["role"] == "user" else "model"
            messages.append({
                "role": role,
                "parts": [{"text": msg['content']}]
            })
        
        # 添加當前消息
        messages.append({
            "role": "user",
            "parts": [{"text": user_message}]
        })
        
        # 調用 Gemini（使用最新穩定版免費模型）
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages
        )
        
        ai_response = response.text
        
        # 記錄到歷史
        conversation_history.append({"role": "user", "content": user_message})
        conversation_history.append({"role": "assistant", "content": ai_response})
        
        return ai_response
        
    except ImportError:
        return "❌ 錯誤：請安裝 google-genai 套件：pip install google-genai"
    except Exception as e:
        error_msg = str(e)
        print(f"Gemini API 詳細錯誤：{error_msg}")
        return f"❌ Gemini API 錯誤：{error_msg}\n\n請確認 API Key 是否正確，或訪問 https://aistudio.google.com/apikey 重新生成"

def chat_with_openai(user_message):
    """使用 OpenAI ChatGPT API"""
    try:
        from openai import OpenAI
        
        if not OPENAI_API_KEY:
            return "❌ 錯誤：未設置 OPENAI_API_KEY 環境變量。請設置後重啟服務。"
        
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        # 構建對話
        messages = [
            {"role": "system", "content": "你是一個友善、幽默的 AI 虛擬助手，名叫小艾。你會用繁體中文回答，回答要簡潔但有趣。"}
        ]
        
        # 添加歷史對話（保留最近 10 條）
        for msg in conversation_history[-10:]:
            messages.append(msg)
        
        # 添加當前消息
        messages.append({"role": "user", "content": user_message})
        
        # 調用 API
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=150,
            temperature=0.8
        )
        
        ai_response = response.choices[0].message.content
        
        # 記錄到歷史
        conversation_history.append({"role": "user", "content": user_message})
        conversation_history.append({"role": "assistant", "content": ai_response})
        
        return ai_response
        
    except ImportError:
        return "❌ 錯誤：請安裝 openai 套件：pip install openai"
    except Exception as e:
        return f"❌ OpenAI API 錯誤：{str(e)}"

def chat_with_ollama(user_message):
    """使用 Ollama 本地 AI"""
    try:
        import requests
        
        # Ollama API 端點
        url = "http://localhost:11434/api/generate"
        
        # 構建提示詞
        system_prompt = "你是一個友善、幽默的 AI 虛擬助手，名叫小艾。"
        
        # 添加歷史對話
        context = ""
        for msg in conversation_history[-6:]:
            role = "用戶" if msg["role"] == "user" else "小艾"
            context += f"{role}: {msg['content']}\n"
        
        full_prompt = f"{system_prompt}\n\n{context}用戶: {user_message}\n小艾:"
        
        # 調用 Ollama
        payload = {
            "model": "llama2-chinese",  # 或 "llama2", "mistral" 等
            "prompt": full_prompt,
            "stream": False
        }
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            ai_response = response.json()["response"]
            
            # 記錄到歷史
            conversation_history.append({"role": "user", "content": user_message})
            conversation_history.append({"role": "assistant", "content": ai_response})
            
            return ai_response
        else:
            return f"❌ Ollama 錯誤：HTTP {response.status_code}"
            
    except Exception as e:
        return f"❌ Ollama 連接失敗：{str(e)}\n請確保 Ollama 已啟動：ollama serve"

def generate_ai_response(user_message):
    """生成 AI 回應（自動選擇模式）"""
    if AI_MODE == 'gemini':
        return chat_with_gemini(user_message)
    elif AI_MODE == 'openai':
        return chat_with_openai(user_message)
    elif AI_MODE == 'ollama':
        return chat_with_ollama(user_message)
    else:
        return "❌ 錯誤：未知的 AI_MODE"

@app.route('/')
def index():
    """主頁面"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """視頻流"""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@socketio.on('user_message')
def handle_user_message(data):
    """處理用戶消息"""
    user_text = data.get('text', '')
    print(f"用戶說: {user_text}")
    
    # 發送 "思考中" 狀態
    socketio.emit('ai_thinking', {'status': 'thinking'})
    
    # AI 回應
    response = generate_ai_response(user_text)
    
    print(f"AI 回應: {response}")
    
    # 生成語音文件
    print("🎤 開始生成語音...")
    audio_file = text_to_speech(response)
    
    if audio_file:
        print(f"✅ 語音已生成: {audio_file}")
    else:
        print("❌ 語音生成失敗")
    
    # 發送回應給前端
    emit_data = {
        'text': response,
        'audio': audio_file,  # 包含語音文件名
        'timestamp': time.time()
    }
    print(f"📤 發送數據給前端: audio={audio_file}")
    socketio.emit('ai_response', emit_data)

@socketio.on('clear_history')
def handle_clear_history():
    """清除對話歷史"""
    global conversation_history
    conversation_history = []
    emit('history_cleared', {'status': 'ok'})
    print("對話歷史已清除")

@socketio.on('connect')
def handle_connect():
    """客戶端連接"""
    print('客戶端已連接')
    
    # 根據 AI 模式發送不同的歡迎消息
    if AI_MODE == 'gemini':
        if GEMINI_API_KEY:
            welcome = '你好！我是由 Google Gemini 驅動的 AI 虛擬助手小艾。Gemini 完全免費使用！你可以對我說任何話，我會用真正的 AI 智能回應你！'
        else:
            welcome = '⚠️ 請設置 GEMINI_API_KEY 環境變量。\n\n獲取免費 API Key：https://makersuite.google.com/app/apikey\n設置方法：export GEMINI_API_KEY="your-api-key-here"'
    elif AI_MODE == 'openai':
        if OPENAI_API_KEY:
            welcome = '你好！我是由 ChatGPT 驅動的 AI 虛擬助手小艾。你可以對我說任何話，我會用真正的 AI 智能回應你！'
        else:
            welcome = '⚠️ 請設置 OPENAI_API_KEY 環境變量以使用 ChatGPT。\n\n方法：export OPENAI_API_KEY="your-api-key-here"'
    elif AI_MODE == 'ollama':
        welcome = '你好！我是本地 AI 助手小艾，使用 Ollama 運行。請確保 Ollama 已啟動！'
    else:
        welcome = '系統初始化中...'
    
    # 為歡迎消息生成語音
    print("🎤 為歡迎消息生成語音...")
    audio_file = text_to_speech(welcome) if GEMINI_API_KEY or OPENAI_API_KEY else None
    
    if audio_file:
        print(f"✅ 歡迎語音已生成: {audio_file}")
    else:
        print("❌ 歡迎語音生成失敗或未配置 API Key")
    
    emit_data = {
        'text': welcome,
        'audio': audio_file,
        'timestamp': time.time()
    }
    print(f"📤 發送歡迎數據: audio={audio_file}")
    emit('ai_response', emit_data)

@socketio.on('disconnect')
def handle_disconnect():
    """客戶端斷開"""
    print('客戶端已斷開')

if __name__ == '__main__':
    print("=" * 60)
    print("🤖 AI 虛擬助手對話系統")
    print("=" * 60)
    print(f"AI 模式: {AI_MODE.upper()}")
    
    if AI_MODE == 'gemini':
        if GEMINI_API_KEY:
            print("✅ Google Gemini API Key 已設置（完全免費！）")
        else:
            print("⚠️  未設置 Gemini API Key")
            print("   獲取免費 API Key：https://makersuite.google.com/app/apikey")
            print("   設置方法：export GEMINI_API_KEY='your-key-here'")
    elif AI_MODE == 'openai':
        if OPENAI_API_KEY:
            print("✅ OpenAI API Key 已設置")
        else:
            print("⚠️  未設置 OpenAI API Key")
            print("   設置方法：export OPENAI_API_KEY='your-key-here'")
    elif AI_MODE == 'ollama':
        print("使用本地 Ollama AI")
        print("請確保 Ollama 已啟動：ollama serve")
    
    port = int(os.getenv('PORT', 9000))
    print(f"\n訪問地址: http://0.0.0.0:{port}")
    print("\n功能：")
    print("  - 📹 實時視頻（C270 攝像頭）")
    print("  - 🎤 語音識別（瀏覽器端）")
    print("  - 🤖 真正的 AI 對話")
    print("  - 🔊 語音播放（瀏覽器喇叭）")
    print("\n按 Ctrl+C 停止服務器")
    print("=" * 60)
    
    socketio.run(app, host='0.0.0.0', port=port, debug=False, allow_unsafe_werkzeug=True)
