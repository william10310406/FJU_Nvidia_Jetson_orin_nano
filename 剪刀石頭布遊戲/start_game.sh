#!/bin/bash
# 剪刀石頭布遊戲啟動腳本

echo "============================================================"
echo "🎮 剪刀石頭布遊戲"
echo "============================================================"
echo ""

# 檢查 Python 是否安裝
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ 錯誤：未找到 Python，請先安裝 Python"
    exit 1
fi

# 選擇 Python 命令
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

echo "選擇遊戲模式："
echo "1. Web 版本（瀏覽器訪問，推薦）"
echo "2. 命令行版本"
echo "3. 手勢測試工具"
echo ""
read -p "請輸入選項 (1-3): " choice

case $choice in
    1)
        echo ""
        echo "正在啟動 Web 版本..."
        echo "啟動後請在瀏覽器中訪問："
        echo "  - http://localhost:5000"
        echo "  - http://$(hostname -I | awk '{print $1}'):5000"
        echo ""
        echo "按 Ctrl+C 停止服務器"
        echo ""
        $PYTHON_CMD rock_paper_scissors_web.py
        ;;
    2)
        echo ""
        echo "正在啟動命令行版本..."
        $PYTHON_CMD rock_paper_scissors.py
        ;;
    3)
        echo ""
        echo "正在啟動手勢測試工具..."
        $PYTHON_CMD test_gestures.py
        ;;
    *)
        echo "❌ 無效選項"
        exit 1
        ;;
esac

