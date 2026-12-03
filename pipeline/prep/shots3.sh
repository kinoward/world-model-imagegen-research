#!/bin/zsh
# 截图：shots3.sh <demo目录> <输出目录> <查询串>...   每个查询串一张，如 "yaw=10" "pitch=-8&flag=1"
DEMO=$1; OUT=$2; shift 2
mkdir -p $OUT
cd $DEMO && (python3 -m http.server 8766 >/dev/null 2>&1 &) ; sleep 1
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for q in "$@"; do
  n=${q//[&=]/_}
  "$CH" --headless=new --disable-gpu-sandbox --use-angle=swiftshader --enable-unsafe-swiftshader \
    --hide-scrollbars --window-size=1300,1000 --virtual-time-budget=20000 \
    --screenshot=$OUT/$n.png "http://localhost:8766/index.html?$q" 2>/dev/null
done
pkill -f "http.server 8766" || true
ls $OUT
