#!/bin/zsh
# 启动本地网页 demo：3D 验证页。用法：./start.sh [端口，默认 8080]
PORT=${1:-8080}
cd ${0:A:h}/app
URL="http://localhost:$PORT/demo.html"
echo "已启动：$URL   （Ctrl+C 停止）"
(sleep 1; open "$URL") &
exec python3 -m http.server $PORT --bind 127.0.0.1
