"""程序分层（L1）：按瓶子遮罩 + 深度阈值拆出 背景 / 瓶子 / 前景花瓣，被挡住的地方用程序补。
输出 demo/assets/ 下前端要用的图和 meta.json。"""
import sys, json, cv2, numpy as np
from pathlib import Path

out, assets = Path(sys.argv[1]), Path(sys.argv[2]); assets.mkdir(exist_ok=True)
FG_T = float(sys.argv[3]) if len(sys.argv) > 3 else 0.62   # 前景花瓣的深度阈值（0~1，越大越近）
img = cv2.imread(str(out / "no_text.jpg"))
depth = cv2.imread(str(out / "depth.png"), cv2.IMREAD_GRAYSCALE)
bottle = cv2.imread(str(out / "bottle_mask.png"), cv2.IMREAD_GRAYSCALE)
H, W = depth.shape
d = depth.astype(np.float32) / 255

def fill(im, mask, scale):
    """在低分辨率上 inpaint 再放大，只替换遮罩内（背景是虚化的，低分辨率够用）。"""
    sw, sh = W // scale, H // scale
    small = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA)
    ms = (cv2.resize(mask, (sw, sh), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255
    f = cv2.inpaint(small, cv2.dilate(ms, np.ones((3, 3), np.uint8)), 7, cv2.INPAINT_TELEA)
    f = cv2.GaussianBlur(f, (7, 7), 0)
    up = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = cv2.GaussianBlur(mask, (31, 31), 0).astype(np.float32) / 255
    if im.ndim == 3: a = a[..., None]
    return (im.astype(np.float32) * (1 - a) + up * a)

# 前景花瓣：比瓶子还近、且不在瓶子上的大块区域
fg = ((d > FG_T) & (bottle == 0)).astype(np.uint8) * 255
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
fg = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 4000]).astype(np.uint8) * 255

# 背景层：挖掉瓶子和前景，补上；记录“补出来的区域”
hole = cv2.dilate(cv2.bitwise_or(bottle, fg), np.ones((15, 15), np.uint8))
noise = np.random.default_rng(1).normal(0, 1.8, img.shape).astype(np.float32)
a3 = (cv2.GaussianBlur(hole, (31, 31), 0).astype(np.float32) / 255)[..., None]
bg = np.clip(fill(img, hole, 8) + noise * a3, 0, 255).astype(np.uint8)
# 背景深度：洞里的深度也要补（不然瓶子的深度会“印”在墙上）
bg_d = fill(depth, hole, 8)
bg_d = cv2.GaussianBlur(bg_d, (0, 0), 6)

def extend(dmap, mask):
    """层自己的深度：遮罩外用遮罩内的值向外延伸，避免边缘三角形被拉到背景深度上。"""
    inv = cv2.bitwise_not(cv2.dilate(mask, np.ones((3, 3), np.uint8)))
    small = cv2.resize(dmap, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    si = (cv2.resize(inv, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST) > 0).astype(np.uint8) * 255
    e = cv2.resize(cv2.inpaint(small, si, 9, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_LINEAR)
    return np.where(mask > 0, dmap, e)

# 深度模型在物体边缘是糊的（从近到远渐变），边缘一圈的深度不可信 -> 先腐蚀遮罩，用内部深度往外延伸
ER = np.ones((13, 13), np.uint8)
bot_d = cv2.GaussianBlur(extend(depth, cv2.erode(bottle, ER)), (0, 0), 3)
fg_d = cv2.GaussianBlur(extend(depth, cv2.erode(fg, ER)), (0, 0), 3)

# ---- 扩图（outpaint）：相机一转就会看到原图外面。背景是虚化的 -> 程序向外延伸 + 模糊 + 颗粒
P = 0.25
px, py = int(W * P), int(H * P)
PW, PH = W + 2 * px, H + 2 * py
def outpaint(im, blur=90, grain=0, ramp=60):
    big = cv2.copyMakeBorder(im, py, py, px, px, cv2.BORDER_REPLICATE).astype(np.float32)
    ring = np.full((PH, PW), 255, np.uint8); ring[py:py + H, px:px + W] = 0
    s8 = (PW // 8, PH // 8)
    small = cv2.resize(cv2.copyMakeBorder(im, py, py, px, px, cv2.BORDER_REPLICATE), s8, interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), blur / 8)
    up = cv2.resize(small, (PW, PH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    dist = cv2.distanceTransform(ring, cv2.DIST_L2, 5)
    a = np.clip(dist / ramp, 0, 1)
    if im.ndim == 3: a = a[..., None]
    o = big * (1 - a) + up * a
    if grain: o += np.random.default_rng(2).normal(0, grain, o.shape) * (a if im.ndim == 3 else 1)
    return np.clip(o, 0, 255), ring
def pad(im):  # 只加透明边，不补内容（瓶子、花瓣层）
    return cv2.copyMakeBorder(im, py, py, px, px, cv2.BORDER_CONSTANT, value=0)

img_full, ring = outpaint(img, grain=1.8)
bg, _ = outpaint(bg, grain=1.8)
bg_d, _ = outpaint(bg_d, blur=140, ramp=220)
# 扩出来的地方深度一律跟背景层走（花瓣已挖掉），免得把近处花瓣的深度复制出去
depth_p = np.where(ring > 0, bg_d, cv2.copyMakeBorder(depth.astype(np.float32), py, py, px, px, cv2.BORDER_REPLICATE))
bot_d = cv2.copyMakeBorder(bot_d, py, py, px, px, cv2.BORDER_REPLICATE)
fg_d = cv2.copyMakeBorder(fg_d, py, py, px, px, cv2.BORDER_REPLICATE)
hole = cv2.bitwise_or(pad(hole), ring)
img_o = img; img = pad(img); bottle = pad(bottle); fg = pad(fg)

def rgba(mask, feather):
    a = cv2.GaussianBlur(mask, (feather, feather), 0)
    return np.dstack([img, a])

webp = [cv2.IMWRITE_WEBP_QUALITY, 88]
cv2.imwrite(str(assets / "full.jpg"), img_full.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
cv2.imwrite(str(assets / "bg.jpg"), bg.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
cv2.imwrite(str(assets / "bottle.webp"), rgba(bottle, 5), webp)
cv2.imwrite(str(assets / "fg.webp"), rgba(fg, 9), webp)
# 深度打包成一张 RGB：R=全图深度(L0)，G=背景层深度，B=瓶子层深度；前景层深度单独一张
pack = np.dstack([bot_d, bg_d, depth_p]).clip(0, 255).astype(np.uint8)  # BGR 顺序
cv2.imwrite(str(assets / "depth.png"), pack)
cv2.imwrite(str(assets / "depth_fg.png"), fg_d.clip(0, 255).astype(np.uint8))
cv2.imwrite(str(assets / "filled.png"), cv2.resize(hole, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA))
src = cv2.imread(str(out / "text_layer.png"), cv2.IMREAD_UNCHANGED)
cv2.imwrite(str(assets / "text.webp"), src, [cv2.IMWRITE_WEBP_QUALITY, 90])
cv2.imwrite(str(assets / "original.jpg"), cv2.imread(str(out / "../perfume.jpg")), [cv2.IMWRITE_JPEG_QUALITY, 86])

bottle_o, fg_o = bottle[py:py + H, px:px + W], fg[py:py + H, px:px + W]
meta = {"w": W, "h": H, "pad": P,
        "bottleDepth": float(np.median(d[bottle_o > 0])),
        "bgDepth": float(np.percentile(d[(bottle_o == 0) & (fg_o == 0)], 30)),
        "fgDepth": float(np.median(d[fg_o > 0])) if fg_o.any() else None,
        "pivot": [float(v) for v in np.argwhere(bottle_o > 0).mean(0)[::-1]]}
(assets / "meta.json").write_text(json.dumps(meta))
sm = lambda x: cv2.resize(x, (PW // 3, PH // 3))
cv2.imwrite(str(out / "debug_layers.jpg"), np.hstack([sm(img_full.astype(np.uint8)), sm(bg.astype(np.uint8)), cv2.cvtColor(sm(depth_p.astype(np.uint8)), cv2.COLOR_GRAY2BGR)]))
print(json.dumps(meta))
