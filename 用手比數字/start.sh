#!/bin/bash
# 手勢數字識別啟動腳本

echo "============================================================"
echo "🔢 手勢數字識別"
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

echo "選擇運行模式："
echo "1. Web 版本（瀏覽器訪問，推薦）"
echo "2. 命令行版本"
echo ""
read -p "請輸入選項 (1-2): " choice

case $choice in
    1)
        echo ""
        echo "正在啟動 Web 版本..."
        echo "啟動後請在瀏覽器中訪問："
        echo "  - http://localhost:8000"
        echo "  - http://$(hostname -I | awk '{print $1}'):8000"
        echo ""
        echo "按 Ctrl+C 停止服務器"
        echo ""
        $PYTHON_CMD hand_number_web.py
        ;;
    2)
        echo ""
        echo "正在啟動命令行版本..."
        echo "按 'q' 退出，'d' 切換調試模式"
        echo ""
        $PYTHON_CMD hand_number_detect.py
        ;;
    *)
        echo "❌ 無效選項"
        exit 1
        ;;
esac

