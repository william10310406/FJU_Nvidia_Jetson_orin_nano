# 🤖 AI 虛擬助手對話系統

使用 C270 攝像頭與真正的 AI 進行語音對話！

## ✨ 功能特點

- 📹 **實時視頻**：顯示 C270 攝像頭畫面
- 🎤 **語音識別**：瀏覽器自動將你的聲音轉成文字
- 🤖 **真正的 AI**：使用 ChatGPT 或本地 AI 回應
- 🔊 **語音播放**：AI 的回應會從你的電腦/手機喇叭播放
- 💬 **對話記錄**：保存完整對話歷史

## 🚀 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 選擇 AI 模式

#### 選項 A：使用 OpenAI ChatGPT（推薦）

**步驟 1：獲取 API Key**

1. 訪問 [OpenAI Platform](https://platform.openai.com/)
2. 註冊/登入帳號
3. 前往 [API Keys](https://platform.openai.com/api-keys)
4. 點擊「Create new secret key」
5. 複製你的 API Key（以 `sk-` 開頭）

**步驟 2：設置 API Key**

```bash
# Linux/Mac
export OPENAI_API_KEY="sk-your-api-key-here"

# Windows (PowerShell)
$env:OPENAI_API_KEY="sk-your-api-key-here"

# 或者永久設置（Linux/Mac）
echo 'export OPENAI_API_KEY="sk-your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

**費用說明**：
- GPT-3.5-turbo：每 1000 tokens 約 $0.002（非常便宜）
- 一般對話每次約 0.1-0.5 分台幣
- 新用戶通常有免費額度

#### 選項 B：使用本地 AI（完全免費）

**步驟 1：安裝 Ollama**

```bash
# Linux/Mac
curl -fsSL https://ollama.com/install.sh | sh

# 或訪問 https://ollama.com/download
```

**步驟 2：下載中文模型**

```bash
# 下載中文 Llama 模型（約 4GB）
ollama pull llama2-chinese

# 或使用其他模型
ollama pull mistral
ollama pull llama2
```

**步驟 3：啟動 Ollama**

```bash
ollama serve
```

**步驟 4：設置模式**

```bash
export AI_MODE="ollama"
```

### 3. 啟動服務器

```bash
python app.py
```

### 4. 打開瀏覽器

訪問：`http://localhost:9000`

或從其他設備訪問：`http://你的IP:9000`

## 🎯 使用方法

### 語音對話

1. 點擊「🎤 開始語音輸入」按鈕
2. 允許瀏覽器使用麥克風（首次需要授權）
3. 對著 C270 攝像頭說話
4. AI 會自動回應，並從喇叭播放

### 文字對話

1. 在下方輸入框輸入文字
2. 按 Enter 或點擊「📤 發送」
3. AI 會回應並語音播放

### 功能按鈕

- **🎤 開始語音輸入**：開始/停止語音識別
- **🗑️ 清除對話**：清空對話歷史
- **🔊 自動語音**：開啟/關閉 AI 語音播放

## 🔧 配置選項

### 環境變量

| 變量 | 說明 | 默認值 |
|------|------|--------|
| `AI_MODE` | AI 模式（openai 或 ollama） | openai |
| `OPENAI_API_KEY` | OpenAI API Key | 無 |

### 修改 AI 行為

編輯 `app.py` 中的系統提示詞：

```python
# 第 55 行附近
{"role": "system", "content": "你是一個友善、幽默的 AI 虛擬助手..."}
```

可以改成：
- "你是一個專業的英語老師"
- "你是一個幽默的說故事專家"
- "你是一個耐心的程式設計導師"
- 任何你想要的角色！

## 🎨 自定義

### 修改 AI 名字

在 `app.py` 第 55 行修改：

```python
"你是一個友善、幽默的 AI 虛擬助手，名叫小艾"
# 改成你想要的名字，例如：
"你是一個友善、幽默的 AI 虛擬助手，名叫 Jarvis"
```

### 修改語音速度

在 `templates/index.html` 第 256 行修改：

```javascript
utterance.rate = 1.0;  // 1.0 是正常速度，可改成 0.5-2.0
```

### 修改界面顏色

在 `templates/index.html` 的 `<style>` 部分修改顏色。

## 🔍 故障排除

### 問題 1：語音識別不工作

**解決**：
- 確保使用 **Chrome** 或 **Edge** 瀏覽器
- 允許瀏覽器使用麥克風權限
- 檢查麥克風是否正常工作

### 問題 2：OpenAI API 錯誤

**解決**：
- 確認 API Key 正確設置
- 檢查 OpenAI 帳號是否有餘額
- 查看錯誤訊息了解具體問題

### 問題 3：Ollama 連接失敗

**解決**：
- 確認 Ollama 服務已啟動：`ollama serve`
- 確認已下載模型：`ollama list`
- 檢查端口 11434 是否可用

### 問題 4：語音播放沒有聲音

**解決**：
- 檢查電腦/手機音量
- 點擊「🔊 自動語音」確認已開啟
- 確認瀏覽器允許播放音頻

### 問題 5：攝像頭無法顯示

**解決**：
- 確認 C270 已連接
- 檢查是否被其他程序占用
- 重新插拔 USB

## 💡 使用場景

### 場景 1：語言學習

設置 AI 為英語老師：
```python
"You are a patient English teacher. Help me practice English conversation."
```

### 場景 2：兒童教育

設置 AI 為故事大王：
```python
"你是一個專門給小朋友講故事的AI，用簡單有趣的方式回答問題。"
```

### 場景 3：編程助手

設置 AI 為程式導師：
```python
"你是一個經驗豐富的程式設計導師，用淺顯易懂的方式解釋技術問題。"
```

### 場景 4：陪伴聊天

設置 AI 為朋友：
```python
"你是一個溫暖、善解人意的朋友，總是願意傾聽和提供建議。"
```

## 📊 技術細節

### 架構

```
用戶 → 瀏覽器（語音識別）→ Flask Server → AI API → 回應 → 瀏覽器（語音播放）
        ↓
    C270 攝像頭（視頻流）
```

### 技術棧

- **後端**：Flask + Flask-SocketIO
- **AI**：OpenAI GPT-3.5 / Ollama
- **視頻**：OpenCV + MJPEG 流
- **前端語音識別**：Web Speech API (SpeechRecognition)
- **前端語音播放**：Web Speech API (SpeechSynthesis)
- **實時通訊**：WebSocket

### API 調用流程

1. 瀏覽器使用 Web Speech API 識別語音
2. 通過 WebSocket 發送文字到服務器
3. 服務器調用 OpenAI/Ollama API
4. AI 生成回應
5. 服務器通過 WebSocket 發送回應
6. 瀏覽器使用 TTS 播放語音

## 🚀 進階功能

### 添加圖像識別

可以讓 AI 看到攝像頭畫面並描述：

```python
# 使用 GPT-4 Vision API
# 發送視頻幀給 AI 分析
```

### 多語言支持

修改語音識別語言：

```javascript
recognition.lang = 'en-US';  // 英語
recognition.lang = 'ja-JP';  // 日語
recognition.lang = 'ko-KR';  // 韓語
```

### 保存對話記錄

添加數據庫存儲：

```python
# 使用 SQLite 或 MongoDB 保存對話
```

## 📝 許可證

此項目僅供學習和個人使用。

## 👨‍💻 作者

William

---

**享受與 AI 對話的樂趣！** 🎉

