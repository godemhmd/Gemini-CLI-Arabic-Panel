#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"
pgrep -x ollama >/dev/null || (nohup ollama serve >/dev/null 2>&1 & sleep 2)
pkill -f "web-panel/unified-proxy.py" 2>/dev/null || true
pkill -f "web-panel/server.py" 2>/dev/null || true
nohup python3 "$DIR/web-panel/unified-proxy.py" >/dev/null 2>&1 &
nohup python3 "$DIR/web-panel/server.py" >/dev/null 2>&1 &
tmux kill-session -t gemini_session 2>/dev/null || true
tmux new-session -d -s gemini_session 'GOOGLE_GEMINI_BASE_URL="http://localhost:8766" GEMINI_API_KEY="local-bridge-active" gemini'
sleep 1
xdg-open "http://localhost:8765/index.html" >/dev/null 2>&1 &
echo "تم تشغيل المنصة الموحدة في المتصفح: http://localhost:8765"
