#!/bin/zsh
# 用本机 Codex（ChatGPT 账号登录）的内置 image_gen 工具，把一张 3D 虚拟视角图修成清晰成品图。
# 用法：run.sh <视角图.png> <原图（去文字版）.jpg> <输出目录>
# 输出：<输出目录>/final.png（约 1024×1024）、last.txt（Codex 最后一句回复）
# 注意：ultra 推理每张约 11~12 分钟；必须带 < /dev/null，否则 Codex 会一直等标准输入。
set -e
RENDER=$1; REF=$2; OUT=$3
HERE=${0:A:h}
mkdir -p $OUT
codex exec -m gpt-6.2-astra -c model_reasoning_effort='"ultra"' \
  --skip-git-repo-check -s workspace-write -C $OUT \
  -i ${RENDER:A} -i ${REF:A} -o $OUT/last.txt \
  "$(cat $HERE/prompt.txt)" < /dev/null
