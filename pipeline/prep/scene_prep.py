"""代码建模（L3）的贴图准备：按模型写的场景描述（scene_spec.json）拆出 背景 / 每片花瓣，程序量出瓶身椭圆。
用法：scene_prep.py <out_dir> <spec.json> <assets_dir>"""
import sys, json, cv2, numpy as np
from pathlib import Path

out, spec_p, assets = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = json.loads(spec_p.read_text())
img = cv2.imread(str(out / "no_text.jpg")).astype(np.float32)
bottle = cv2.imread(str(out / "bottle_mask.png"), cv2.IMREAD_GRAYSCALE)
H, W = bottle.shape

# ---- 程序量：瓶身椭圆（只用瓶肩以下的轮廓，避开瓶盖）
body = bottle.copy(); body[:960] = 0
c = max(cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
(ex, ey), (ea, eb), ang = cv2.fitEllipse(c)
# fitEllipse 的第一轴旋转 ang 度；换成水平/竖直半径（这里 ang≈90°，第一轴是竖直方向）
rx, ry = (eb / 2, ea / 2) if 45 < ang < 135 else (ea / 2, eb / 2)

def fill(im, mask, scale):
    """低分辨率 inpaint 再放大，只替换遮罩内（背景虚化，低分辨率够用）。"""
    sw, sh = W // scale, H // scale
    small = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA)
    ms = (cv2.resize(mask, (sw, sh), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8) * 255
    f = cv2.inpaint(small.clip(0, 255).astype(np.uint8), cv2.dilate(ms, np.ones((3, 3), np.uint8)), 7, cv2.INPAINT_TELEA)
    f = cv2.GaussianBlur(f, (7, 7), 0)
    up = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = (cv2.GaussianBlur(mask, (31, 31), 0).astype(np.float32) / 255)[..., None]
    return im * (1 - a) + up * a

# ---- 花瓣区域：模型给的粗多边形 + 一圈虚化余量
HALO = 45
regions = []
for p in spec["petals"]:
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(p["poly"], np.int32)], 255)
    regions.append((m, cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * HALO + 1, 2 * HALO + 1)))))
petal_any = np.zeros((H, W), np.uint8)
for _, r in regions: petal_any |= r

# ---- 背景（墙 + 台面）：挖掉瓶子和所有花瓣，补上
hole = cv2.dilate(bottle, np.ones((15, 15), np.uint8)) | petal_any
B = fill(img, hole, 8)
B += np.random.default_rng(1).normal(0, 1.8, B.shape).astype(np.float32) * (cv2.GaussianBlur(hole, (31, 31), 0).astype(np.float32) / 255)[..., None]

# ---- 花瓣抠图：花瓣比背景亮 -> alpha = (亮度 - 背景亮度) / (花瓣亮度 - 背景亮度)，再反解出花瓣本色
lum = lambda x: x @ np.array([0.114, 0.587, 0.299], np.float32)
L, Lb = lum(img), lum(B)
alpha = np.zeros((H, W), np.float32)
for poly, reg in regions:
    Lf = np.percentile(L[poly > 0], 97)
    a = np.clip((L - Lb - 5) / np.maximum(Lf - Lb - 5, 8), 0, 1)   # 减 5：压掉背景补图误差带来的薄雾
    alpha = np.maximum(alpha, np.where(reg > 0, a, 0) * (cv2.GaussianBlur(reg, (31, 31), 0) / 255))
alpha = cv2.GaussianBlur(alpha, (0, 0), 1.5)
alpha *= 1 - cv2.GaussianBlur(cv2.dilate(bottle, np.ones((9, 9), np.uint8)), (0, 0), 3) / 255   # 花瓣不吃进瓶身
F = np.clip((img - (1 - alpha[..., None]) * B) / np.maximum(alpha, 0.05)[..., None], 0, 255)
F = np.where(alpha[..., None] > 0.02, F, img)

# ---- 扩图（同 layers.py：复制边缘 + 重度模糊）
P = 0.25
px, py = int(W * P), int(H * P)
PW, PH = W + 2 * px, H + 2 * py
ring = np.full((PH, PW), 255, np.uint8); ring[py:py + H, px:px + W] = 0
dist = cv2.distanceTransform(ring, cv2.DIST_L2, 5)
def outpaint(im, blur=90, ramp=60):
    big = cv2.copyMakeBorder(im, py, py, px, px, cv2.BORDER_REPLICATE).astype(np.float32)
    small = cv2.resize(big, (PW // 8, PH // 8), interpolation=cv2.INTER_AREA)
    up = cv2.resize(cv2.GaussianBlur(small, (0, 0), blur / 8), (PW, PH), interpolation=cv2.INTER_CUBIC)
    a = np.clip(dist / ramp, 0, 1)
    if im.ndim == 3: a = a[..., None]
    return big * (1 - a) + up * a

Bp = outpaint(B) + np.random.default_rng(2).normal(0, 1.8, (PH, PW, 3)) * np.clip(dist / 60, 0, 1)[..., None]
Fp = outpaint(F)
Ap = outpaint(alpha * 255, blur=40) * np.exp(-dist / 90)   # 贴边的花瓣向画外延伸一点再淡出，免得被框硬切
# 花瓣编号图：每个像素属于哪片花瓣（1..N，0=无），前端每片只投自己的像素，避免相邻两片互相串
soft = np.stack([cv2.GaussianBlur(r, (61, 61), 0).astype(np.float32) for _, r in regions])
pid = np.where(soft.max(0) > 0, soft.argmax(0) + 1, 0).astype(np.uint8)
pid = cv2.copyMakeBorder(pid, py, py, px, px, cv2.BORDER_REPLICATE)
cv2.imwrite(str(assets / "petal_id.png"), pid * 40)
cv2.imwrite(str(assets / "bg_scene.jpg"), Bp.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
cv2.imwrite(str(assets / "petals.webp"), np.dstack([Fp, Ap]).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
filled = cv2.copyMakeBorder(hole, py, py, px, px, cv2.BORDER_CONSTANT, value=0) | ring
cv2.imwrite(str(assets / "filled_scene.png"), cv2.resize(filled, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA))

spec["measured"] = {
    "by": "程序量出（OpenCV）",
    "bodyCenter": [round(ex, 1), round(ey, 1)],
    "bodyRadiusPx": [round(rx, 1), round(ry, 1)],
    "petalBoxes": [[int(v) for v in cv2.boundingRect(r)] for _, r in regions],
}
(assets / "scene.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
sm = lambda x: cv2.resize(x, (W // 3, H // 3))
a3 = cv2.cvtColor((alpha * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
cv2.imwrite(str(out / "debug_scene.jpg"), np.hstack([sm(B.clip(0, 255).astype(np.uint8)), sm(a3), sm((F * alpha[..., None] + 40 * (1 - alpha[..., None])).astype(np.uint8))]))
print(json.dumps(spec["measured"]))
