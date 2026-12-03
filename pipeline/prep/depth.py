"""Depth Anything V2 Small（ONNX，本机 CPU）-> 相对深度图（8 位灰度，越亮越近）。"""
import sys, cv2, numpy as np, onnxruntime as ort

model, src, dst = sys.argv[1:4]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
H, W = img.shape[:2]
h = 14 * round(518 * H / W / 14); w = 518
x = cv2.resize(img, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
x = x.transpose(2, 0, 1)[None].astype(np.float32)
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
d = sess.run(None, {sess.get_inputs()[0].name: x})[0][0]
d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
lo, hi = np.percentile(d, 0.5), np.percentile(d, 99.5)
d = np.clip((d - lo) / (hi - lo), 0, 1)
cv2.imwrite(dst, (d * 255).astype(np.uint8))
print("in", x.shape, "range", float(lo), float(hi))
