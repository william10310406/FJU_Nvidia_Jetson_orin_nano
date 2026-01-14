# 🔑 獲取免費 Google Gemini API Key 教學

## 🎉 完全免費！無需信用卡！

Google Gemini 提供**完全免費**的 API，無需綁定信用卡，每分鐘可以調用 60 次，對個人使用來說綽綽有餘！

## 📝 步驟教學

### 步驟 1：訪問 Google AI Studio

打開瀏覽器，訪問以下任一網址：

- **主要網址**：https://makersuite.google.com/app/apikey
- **備用網址**：https://aistudio.google.com/app/apikey

### 步驟 2：登入 Google 帳號

使用你的 Google 帳號登入（Gmail 帳號）

- 如果沒有 Google 帳號，可以免費註冊一個

### 步驟 3：創建 API Key

1. 點擊頁面上的「**Get API Key**」或「**創建 API 金鑰**」按鈕
2. 選擇「**Create API key in new project**」（在新項目中創建 API 金鑰）
3. 等待幾秒鐘，系統會自動生成 API Key

### 步驟 4：複製 API Key

1. API Key 會顯示在頁面上
2. 點擊「**Copy**」按鈕複製
3. **重要**：妥善保管這個 Key，不要分享給他人！

### 步驟 5：使用 API Key

#### 方式 A：使用啟動腳本（推薦）

1. 運行啟動腳本：
   ```bash
   cd /home/william/william_project/AI虛擬助手對話
   ./start.sh
   ```

2. 選擇選項 1（Google Gemini）

3. 當提示輸入 API Key 時，貼上你複製的 Key

#### 方式 B：設置環境變量

```bash
# 方式 1：臨時設置（當前終端有效）
export GEMINI_API_KEY="你的API Key"

# 方式 2：永久設置（推薦）
echo 'export GEMINI_API_KEY="你的API Key"' >> ~/.bashrc
source ~/.bashrc
```

然後啟動應用：
```bash
python app.py
```

## ✅ 驗證設置

啟動應用後，看到以下訊息表示成功：

```
✅ Google Gemini API Key 已設置（完全免費！）
```

## 📊 免費額度

### Gemini Pro 免費額度：
- ✅ **每分鐘**：60 次請求
- ✅ **每天**：1,500 次請求
- ✅ **無需信用卡**
- ✅ **永久免費**（截至 2026 年 1 月）

對於個人對話使用，這個額度綽綽有餘！

## ❓ 常見問題

### Q1：API Key 會過期嗎？

**答**：不會。除非你手動刪除，否則會一直有效。

### Q2：需要付費嗎？

**答**：完全不需要！Gemini Pro 對個人用戶完全免費。

### Q3：可以多人使用同一個 Key 嗎？

**答**：可以，但會共享請求額度（每分鐘 60 次）。建議每人申請自己的 Key。

### Q4：忘記 API Key 怎麼辦？

**答**：回到 https://makersuite.google.com/app/apikey，可以查看或重新生成。

### Q5：API Key 被別人看到了怎麼辦？

**答**：
1. 立即到 https://makersuite.google.com/app/apikey
2. 刪除舊的 Key
3. 創建新的 Key

## 🆚 與其他 AI 的比較

| 特性 | Google Gemini | OpenAI ChatGPT | Ollama |
|------|--------------|----------------|---------|
| **價格** | 🟢 完全免費 | 🟡 需付費 | 🟢 免費 |
| **需要信用卡** | ❌ 不需要 | ✅ 需要 | ❌ 不需要 |
| **性能** | 🟢 很好 | 🟢 最好 | 🟡 中等 |
| **速度** | 🟢 快 | 🟢 快 | 🟡 較慢 |
| **中文支持** | 🟢 優秀 | 🟢 優秀 | 🟡 一般 |
| **安裝** | 🟢 簡單 | 🟢 簡單 | 🟡 需下載模型 |

## 🎯 推薦

**對於大多數用戶，我們推薦使用 Google Gemini：**
- ✅ 完全免費
- ✅ 無需信用卡
- ✅ 性能優秀
- ✅ 中文支持好
- ✅ 設置簡單

## 📱 手機也能申請

你也可以在手機瀏覽器上申請 API Key：

1. 打開手機瀏覽器
2. 訪問 https://makersuite.google.com/app/apikey
3. 登入 Google 帳號
4. 創建 API Key
5. 複製 Key 並在電腦上使用

## 🔒 安全提示

- ✅ 不要把 API Key 公開分享
- ✅ 不要上傳到 GitHub 等公開平台
- ✅ 定期檢查 API 使用情況
- ✅ 如果 Key 洩露，立即重新生成

## 📞 需要幫助？

如果遇到問題：

1. 確認網址正確：https://makersuite.google.com/app/apikey
2. 確認已登入 Google 帳號
3. 檢查網絡連接
4. 嘗試清除瀏覽器緩存
5. 換個瀏覽器試試（推薦 Chrome）

---

**開始你的免費 AI 對話之旅！** 🚀

