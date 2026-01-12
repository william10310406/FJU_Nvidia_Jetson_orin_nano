# FJU Nvidia Jetson Orin Nano 項目

使用 MediaPipe 和 OpenCV 在 Nvidia Jetson Orin Nano 上實現的手勢識別項目集合。

## 📦 項目列表

### 1. 🎮 [剪刀石頭布遊戲](./剪刀石頭布遊戲/)

基於手勢識別的剪刀石頭布遊戲，支持與電腦對戰。

**特點：**
- Web 版本（瀏覽器訪問）
- 命令行版本
- 實時手勢識別（石頭、剪刀、布）
- 自動計分系統
- 精美的用戶界面

**快速啟動：**
```bash
cd 剪刀石頭布遊戲
./start_game.sh
```

### 2. 🔢 [用手比數字](./用手比數字/)

手勢數字識別系統，可識別 0-9 和點讚手勢。

**特點：**
- Web 版本（實時顯示）
- 命令行版本
- 支持 0-9 數字識別
- 支持點讚手勢
- 識別歷史記錄

**快速啟動：**
```bash
cd 用手比數字
./start.sh
```

## 🚀 快速開始

### 系統要求

- Python 3.8+
- 攝像頭
- Nvidia Jetson Orin Nano（或其他 Linux 系統）

### 安裝依賴

每個項目都有自己的 `requirements.txt` 文件：

```bash
# 剪刀石頭布遊戲
cd 剪刀石頭布遊戲
pip install -r requirements.txt

# 用手比數字
cd ../用手比數字
pip install -r requirements.txt
```

或者統一安裝：

```bash
pip install opencv-python mediapipe flask flask-socketio "numpy<2" "protobuf<5,>=4.25.3"
```

## 🎯 技術棧

- **手勢識別**: MediaPipe Hands
- **視頻處理**: OpenCV
- **Web 框架**: Flask + Flask-SocketIO
- **實時通訊**: WebSocket
- **前端**: HTML5 + CSS3 + JavaScript

## 📖 使用說明

### Web 版本（推薦）

1. 啟動服務器
2. 在瀏覽器中訪問對應端口
3. 允許攝像頭權限
4. 開始使用手勢控制

### 命令行版本

1. 運行 Python 腳本
2. 對著攝像頭比手勢
3. 按 `q` 退出，`d` 切換調試模式

## 🔧 故障排除

### NumPy 版本衝突
```bash
pip install "numpy<2"
```

### Protobuf 版本衝突
```bash
pip install "protobuf<5,>=4.25.3"
```

### 攝像頭無法打開
```bash
# 檢查攝像頭設備
ls /dev/video*

# 測試攝像頭
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

### 防火墻設置
```bash
# 開放端口（需要 root 權限）
sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT  # 剪刀石頭布
sudo iptables -I INPUT -p tcp --dport 8000 -j ACCEPT  # 用手比數字
```

## 📝 項目結構

```
FJU_Nvidia_Jetson_orin_nano/
├── README.md                  # 主說明文檔
├── .gitignore                 # Git 忽略文件
├── 剪刀石頭布遊戲/
│   ├── README.md
│   ├── requirements.txt
│   ├── start_game.sh
│   ├── rock_paper_scissors.py
│   ├── rock_paper_scissors_web.py
│   ├── test_gestures.py
│   └── templates/
│       └── game.html
└── 用手比數字/
    ├── README.md
    ├── requirements.txt
    ├── start.sh
    ├── hand_number_detect.py
    ├── hand_number_web.py
    └── templates/
        └── index.html
```

## 🎨 功能特點

### 剪刀石頭布遊戲
- ✅ 三種手勢識別（石頭、剪刀、布）
- ✅ 與電腦對戰
- ✅ 倒數計時
- ✅ 自動計分
- ✅ 精美動畫

### 用手比數字
- ✅ 識別 0-9 數字
- ✅ 識別點讚手勢
- ✅ 實時顯示
- ✅ 識別歷史
- ✅ 置信度顯示

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

## 📄 許可證

此項目僅供學習和個人使用。

## 👨‍💻 作者

William

## 🔗 相關鏈接

- [MediaPipe](https://mediapipe.dev/)
- [OpenCV](https://opencv.org/)
- [Flask](https://flask.palletsprojects.com/)
- [Nvidia Jetson](https://www.nvidia.com/zh-tw/autonomous-machines/embedded-systems/)

---

**在 Nvidia Jetson Orin Nano 上運行效果最佳！** 🚀

