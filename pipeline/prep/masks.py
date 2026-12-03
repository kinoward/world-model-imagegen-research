"""程序处理：去文字（OpenCV inpaint）+ 瓶子抠图（GrabCut）。输出到 demo/out/。"""
import sys, cv2, numpy as np
from pathlib import Path

src = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
img = cv2.imread(str(src))
H, W = img.shape[:2]
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# ---- 1. 文字遮罩：文字是浅色细笔画，背景是虚化的大色块 -> 白色顶帽变换就能挑出来
tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (41, 41)))
# 双阈值：高阈值找“肯定是字”的笔画，再在附近 4px 内用低阈值把笔画边缘补全
region = np.zeros_like(gray); region[80:720, 170:840] = 1   # 文字所在区域，按这张参考图手工给定
seed = ((tophat > 22) & (region > 0)).astype(np.uint8) * 255
near = cv2.dilate(seed, np.ones((9, 9), np.uint8))
keep = (((tophat > 10) & (near > 0)) | (seed > 0)).astype(np.uint8) * 255
text = cv2.dilate(keep, np.ones((5, 5), np.uint8))
cv2.imwrite(str(out / "text_mask.png"), text)

def soft_fill(img, mask, scale=4, r=5):
    # 背景已虚化：在 1/scale 分辨率上补，再放大，补出来的区域本来就该是平滑的
    m = cv2.dilate(mask, np.ones((9, 9), np.uint8))
    small = cv2.resize(img, (W // scale, H // scale), interpolation=cv2.INTER_AREA)
    ms = (cv2.resize(m, (W // scale, H // scale), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255
    ms = cv2.dilate(ms, np.ones((3, 3), np.uint8))
    filled = cv2.inpaint(small, ms, r, cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(filled, (5, 5), 0)
    up = cv2.resize(filled, (W, H), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(m, (21, 21), 0).astype(np.float32)[..., None] / 255
    # 补一点颗粒，免得补过的地方比周围“太干净”
    noise = np.random.default_rng(0).normal(0, 1.6, img.shape).astype(np.float32)
    return np.clip(img * (1 - a) + (up + noise) * a, 0, 255).astype(np.uint8), m

clean, _ = soft_fill(img, text)
cv2.imwrite(str(out / "no_text.jpg"), clean, [cv2.IMWRITE_JPEG_QUALITY, 92])

# 文字层 = 原图像素 × 遮罩（羽化），导出带透明的 PNG，前端当 2D 图层叠加
alpha = cv2.GaussianBlur(cv2.dilate(keep, np.ones((3, 3), np.uint8)), (3, 3), 0)
cv2.imwrite(str(out / "text_layer.png"), np.dstack([img, alpha]))

# ---- 2. 瓶子遮罩：GrabCut，矩形框来自 VLM 的大致位置
rect = (190, 735, 640, 770)  # x, y, w, h
gc = np.zeros((H, W), np.uint8)
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(clean, gc, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
bottle = np.where((gc == 1) | (gc == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(bottle)
bottle = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
bottle = cv2.morphologyEx(bottle, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
# 填洞
cnts, _ = cv2.findContours(bottle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
bottle = np.zeros_like(bottle); cv2.drawContours(bottle, cnts, -1, 255, -1)
# GrabCut 会把瓶底下的亮台面也算进来；瓶身是圆的 -> 用瓶身两侧轮廓拟合椭圆，再并上瓶颈瓶盖
pts = max(cnts, key=cv2.contourArea)[:, 0, :]
side = pts[(pts[:, 1] > 960) & (pts[:, 1] < 1330)]
ell = cv2.fitEllipse(side)
shape = np.zeros_like(bottle); cv2.ellipse(shape, ell, 255, -1)
cap = bottle.copy(); cap[1000:] = 0
bottle = cv2.bitwise_and(cv2.bitwise_or(shape, cap), bottle)
cnts, _ = cv2.findContours(bottle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
print("ellipse", [round(v, 1) for v in (*ell[0], *ell[1], ell[2])])
cv2.imwrite(str(out / "bottle_mask.png"), bottle)

vis = img.copy(); vis[text > 0] = (255, 0, 255)
cv2.drawContours(vis, cnts, -1, (0, 255, 0), 3)
cv2.imwrite(str(out / "debug_masks.jpg"), cv2.resize(vis, (W // 2, H // 2)))
print("text px", int((text > 0).sum()), "bottle px", int((bottle > 0).sum()))
