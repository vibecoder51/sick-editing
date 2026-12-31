"""sam_points.py: SAM 2 (tiny) IMAGE masks from point prompts on single frames (no video tracking; cheap on CPU).
    python3 -I sam_points.py FRAME.jpg OUT.png "x,y,1;x,y,1;x,y,0" [--box x0,y0,x1,y1] [--pick union|best|0|1|2]
Writes the chosen mask (0/255) and a preview OUT_prev.jpg (all 3 multimask outputs side by side)."""
import os, sys, argparse
os.environ.setdefault("OMP_WAIT_POLICY", "PASSIVE")
import numpy as np, cv2, torch
torch.set_num_threads(2)
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
CK = "/path/to/work/toolkit/dl_sam2_ckpt/sam2.1_hiera_tiny.pt"
ap = argparse.ArgumentParser(); ap.add_argument("frame"); ap.add_argument("out"); ap.add_argument("pts")
ap.add_argument("--box", default=None); ap.add_argument("--pick", default="best")
a = ap.parse_args()
pred = SAM2ImagePredictor(build_sam2("configs/sam2.1/sam2.1_hiera_t.yaml", CK, device="cpu"))
im = cv2.cvtColor(cv2.imread(a.frame), cv2.COLOR_BGR2RGB)
pred.set_image(im)
P = np.array([[float(v) for v in p.split(",")] for p in a.pts.split(";")])
box = np.array([float(v) for v in a.box.split(",")]) if a.box else None
with torch.inference_mode():
    ms, sc, _ = pred.predict(point_coords=P[:, :2], point_labels=P[:, 2].astype(int), box=box, multimask_output=True)
print("scores", np.round(sc, 3), "areas", [int(m.sum()) for m in ms])
if a.pick == "best": m = ms[int(np.argmax(sc))]
elif a.pick == "union": m = ms.max(0)
else: m = ms[int(a.pick)]
cv2.imwrite(a.out, (m > 0.5).astype(np.uint8) * 255)
ys, xs = np.nonzero(ms.max(0)); y0, y1, x0, x1 = max(0, ys.min() - 60), ys.max() + 60, max(0, xs.min() - 60), xs.max() + 60
tiles = []
for m2 in ms:
    t = im.copy(); t[m2 > 0.5] = (t[m2 > 0.5] * 0.4 + np.array([0, 255, 0]) * 0.6).astype(np.uint8)
    for x, y, l in P: cv2.circle(t, (int(x), int(y)), 6, (255, 0, 0) if l else (0, 0, 255), -1)
    tiles.append(t[y0:y1, x0:x1])
cv2.imwrite(a.out.replace(".png", "_prev.jpg"), cv2.cvtColor(np.hstack(tiles), cv2.COLOR_RGB2BGR))
