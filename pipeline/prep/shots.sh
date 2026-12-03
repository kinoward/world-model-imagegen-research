#!/bin/zsh
# 用无头 Chrome 按不同角度截图：shots.sh <demo目录> <输出目录> [flag]
set -e
DEMO=$1; OUT=$2; FLAG=${3:-0}
mkdir -p $OUT
cd $DEMO && (python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 1
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for a in 0 5 10 15 25; do
  "$CH" --headless=new --disable-gpu-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader \
    --hide-scrollbars --window-size=1300,1000 --virtual-time-budget=15000 \
    --screenshot=$OUT/yaw_${a}_f${FLAG}.png "http://localhost:8765/index.html?yaw=$a&flag=$FLAG" 2>/dev/null
done
pkill -f "http.server 8765" || true
ls $OUT
