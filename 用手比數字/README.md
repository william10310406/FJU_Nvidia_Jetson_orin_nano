# 🔢 手勢數字識別

使用 MediaPipe 和 OpenCV 實現的手勢數字識別系統，支持識別 0-9 和點讚手勢。

## 📁 文件說明

### 主要文件：
- **`hand_number_web.py`** - Web 版本（推薦）
  - 通過瀏覽器訪問
  - 精美的實時界面
  - 自動記錄識別歷史
  - WebSocket 實時通訊

- **`hand_number_detect.py`** - 命令行版本
  - 在終端中運行
  - 適合 headless 環境
  - 可切換調試模式

### 模板文件：
- **`templates/index.html`** - Web 版本的前端頁面

## 🎯 支援的手勢

### 數字 0-9：
- **0️⃣** 握拳（所有手指彎曲）
- **1️⃣** 食指伸直
- **2️⃣** 食指+中指伸直
- **3️⃣** 食指+中指+無名指伸直
- **4️⃣** 四指伸直（拇指彎曲）
- **5️⃣** 五指全伸
- **6️⃣** 拇指+小指伸直
- **7️⃣** 拇指+食指伸直
- **8️⃣** 拇指+食指+中指伸直
- **9️⃣** 拇指+食指+中指+無名指伸直

### 特殊手勢：
- **👍** 點讚：只有拇指伸直

## 🚀 使用方法

### Web 版本（推薦）：

1. 啟動服務器：
```bash
python hand_number_web.py
```

2. 在瀏覽器中訪問：
```
http://localhost:8000
```
或
```
http://你的IP地址:8000
```

3. 對著攝像頭比出手勢即可！

### 命令行版本：

```bash
python hand_number_detect.py
```

按鍵操作：
- `q` - 退出程序
- `d` - 切換調試模式
- `Ctrl+C` - 強制退出

## 📦 依賴安裝

```bash
pip install -r requirements.txt
```

或手動安裝：
```bash
pip install opencv-python mediapipe flask flask-socketio "numpy<2" "protobuf<5,>=4.25.3"
```

## ⚙️ 系統要求

- Python 3.8+
- 攝像頭
- Linux / macOS / Windows

## 🔧 技術特點

### 識別算法：
- ✅ **拇指檢測**：使用拇指尖到手腕距離 + 拇指尖到食指尖距離
- ✅ **其他四指**：使用指尖和 PIP 關節的 Y 座標差
- ✅ **投票機制**：3 幀投票，2 票通過，防止誤判
- ✅ **智能清空**：手勢變化時自動清空歷史

### Web 版特點：
- ✅ 實時視頻流
- ✅ WebSocket 雙向通訊
- ✅ 識別歷史記錄（最多 20 條）
- ✅ 置信度顯示
- ✅ 精美的動畫效果
- ✅ 響應式設計

## 🎨 界面預覽

Web 版本包含：
- 📹 實時視頻流（帶手部關鍵點標註）
- 🔢 當前識別結果（大字體顯示）
- 📊 置信度百分比
- 📋 識別歷史列表
- 📖 手勢說明卡片

## 🔧 故障排除

### 無法連接 Web 版本：
```bash
# 檢查服務器是否運行
ps aux | grep hand_number_web.py

# 檢查端口
netstat -tuln | grep 8000

# 開放防火墻端口（如需要）
sudo iptables -I INPUT -p tcp --dport 8000 -j ACCEPT
```

### NumPy 版本衝突：
```bash
pip install "numpy<2"
```

### Protobuf 版本衝突：
```bash
pip install "protobuf<5,>=4.25.3"
```

### 攝像頭無法打開：
```bash
# 檢查攝像頭設備
ls /dev/video*

# 測試攝像頭
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

## 📝 技術細節

- **手勢識別**：MediaPipe Hands（21 個關鍵點）
- **視頻處理**：OpenCV
- **Web 框架**：Flask + Flask-SocketIO
- **實時通訊**：WebSocket
- **前端**：原生 JavaScript + Socket.IO

## 🎯 使用場景

- 📚 **教育**：兒童數字學習
- ♿ **無障礙**：手勢輸入系統
- 🎮 **遊戲**：體感遊戲控制
- 📊 **演示**：互動展示系統
- 🤖 **機器人**：手勢控制接口

## 📄 許可證

此項目僅供學習和個人使用。

## 👨‍💻 作者

William

---

**祝你使用愉快！** 🎉

