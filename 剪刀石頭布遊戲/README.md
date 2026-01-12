# 🎮 剪刀石頭布遊戲

使用 MediaPipe 和 OpenCV 實現的手勢識別剪刀石頭布遊戲。

## 📁 文件說明

### 主要文件：
- **`rock_paper_scissors_web.py`** - Web 版本（推薦）
  - 通過瀏覽器訪問
  - 精美的用戶界面
  - 實時視頻流
  - 自動計分系統

- **`rock_paper_scissors.py`** - 命令行版本
  - 在終端中運行
  - 無需瀏覽器
  - 適合 headless 環境

- **`test_gestures.py`** - 手勢測試工具
  - 用於調試和測試手勢識別
  - 實時顯示手指狀態和參數

### 模板文件：
- **`templates/game.html`** - Web 版本的前端頁面

## 🎯 手勢說明

- 👊 **石頭**：握拳（所有手指彎曲）
- ✌️ **剪刀**：伸出食指和中指（其他手指彎曲）
- ✋ **布**：五指全伸

## 🚀 使用方法

### Web 版本（推薦）：

1. 啟動服務器：
```bash
python rock_paper_scissors_web.py
```

2. 在瀏覽器中訪問：
```
http://localhost:5000
```
或
```
http://你的IP地址:5000
```

3. 點擊"開始遊戲"，等待倒數，然後出拳！

### 命令行版本：

```bash
python rock_paper_scissors.py
```

按照提示操作即可。

### 測試工具：

```bash
python test_gestures.py
```

用於測試和調試手勢識別參數。

## 📦 依賴安裝

```bash
pip install opencv-python mediapipe flask flask-socketio "numpy<2" "protobuf<5,>=4.25.3"
```

## ⚙️ 系統要求

- Python 3.8+
- 攝像頭
- Linux / macOS / Windows

## 🎮 遊戲規則

- 石頭剋剪刀
- 剪刀剋布
- 布剋石頭
- 相同則平手

## 🔧 故障排除

### 無法連接 Web 版本：
```bash
# 檢查服務器是否運行
ps aux | grep rock_paper_scissors_web.py

# 檢查端口
netstat -tuln | grep 5000

# 開放防火墻端口（如需要）
sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
```

### NumPy 版本衝突：
```bash
pip install "numpy<2"
```

### Protobuf 版本衝突：
```bash
pip install "protobuf<5,>=4.25.3"
```

## 📝 技術細節

- **手勢識別**：MediaPipe Hands
- **視頻處理**：OpenCV
- **Web 框架**：Flask + Flask-SocketIO
- **實時通訊**：WebSocket

## 🎨 特點

✅ 實時手勢識別  
✅ 精美的 Web 界面  
✅ 自動計分  
✅ 投票機制防止誤判  
✅ 支持多平台  
✅ 無需額外硬件  

## 📄 許可證

此項目僅供學習和個人使用。

## 👨‍💻 作者

William

---

**祝你玩得開心！** 🎉

