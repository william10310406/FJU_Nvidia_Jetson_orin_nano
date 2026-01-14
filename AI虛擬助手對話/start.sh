#!/bin/bash
# AI 虛擬助手對話系統啟動腳本

echo "============================================================"
echo "🤖 AI 虛擬助手對話系統"
echo "============================================================"
echo ""

# 檢查 Python
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ 錯誤：未找到 Python"
    exit 1
fi

PYTHON_CMD=$(command -v python3 || command -v python)

# 選擇 AI 模式
echo "請選擇 AI 模式："
echo "1. Google Gemini（完全免費！推薦）"
echo "2. OpenAI ChatGPT（需要 API Key，效果最好但要錢）"
echo "3. Ollama 本地 AI（免費，需要先安裝）"
echo ""
read -p "請輸入選項 (1-3): " choice

case $choice in
    1)
        echo ""
        echo "使用 Google Gemini 模式（完全免費！）"
        
        if [ -z "$GEMINI_API_KEY" ]; then
            echo ""
            echo "⚠️  未設置 GEMINI_API_KEY"
            echo ""
            echo "獲取免費 API Key：https://makersuite.google.com/app/apikey"
            echo "（或訪問：https://aistudio.google.com/app/apikey）"
            echo ""
            echo "請輸入你的 Gemini API Key："
            read -p "API Key: " api_key
            
            if [ -n "$api_key" ]; then
                export GEMINI_API_KEY="$api_key"
                echo "✅ API Key 已設置"
            else
                echo "❌ 未輸入 API Key，無法啟動"
                exit 1
            fi
        else
            echo "✅ 已檢測到 GEMINI_API_KEY"
        fi
        
        export AI_MODE="gemini"
        ;;
    2)
        echo ""
        echo "使用 OpenAI ChatGPT 模式"
        
        if [ -z "$OPENAI_API_KEY" ]; then
            echo ""
            echo "⚠️  未設置 OPENAI_API_KEY"
            echo "請輸入你的 OpenAI API Key（以 sk- 開頭）："
            read -p "API Key: " api_key
            
            if [ -n "$api_key" ]; then
                export OPENAI_API_KEY="$api_key"
                echo "✅ API Key 已設置"
            else
                echo "❌ 未輸入 API Key，無法啟動"
                exit 1
            fi
        else
            echo "✅ 已檢測到 OPENAI_API_KEY"
        fi
        
        export AI_MODE="openai"
        ;;
    3)
        echo ""
        echo "使用 Ollama 本地 AI 模式"
        echo "請確保 Ollama 已啟動（另開終端運行: ollama serve）"
        echo ""
        read -p "按 Enter 繼續..."
        
        export AI_MODE="ollama"
        ;;
    *)
        echo "❌ 無效選項"
        exit 1
        ;;
esac

echo ""
echo "正在啟動服務器..."
echo "啟動後請在瀏覽器中訪問："
echo "  - http://localhost:9000"
echo "  - http://$(hostname -I | awk '{print $1}'):9000"
echo ""
echo "按 Ctrl+C 停止服務器"
echo "============================================================"
echo ""

$PYTHON_CMD app.py

