#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"
pkill -f "web-panel/server.py" 2>/dev/null || true
nohup python3 "$DIR/web-panel/server.py" >/dev/null 2>&1 &
tmux kill-session -t gemini_session 2>/dev/null || true
tmux new-session -d -s gemini_session "gemini"
sleep 1
xdg-open "http://127.0.0" >/dev/null 2>&1 &
echo "تم تشغيل لوحة التحكم المتكاملة في المتصفح: http://127.0.0.1:8765"
