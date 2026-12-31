"""track_pts.py SRC F0 F1 X,Y OUT.json : LK-track one point (median of a 9x9 grid of corners around it) frame by frame."""
import sys, json, numpy as np, cv2
src, f0, f1, xy, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
x, y = map(float, xy.split(","))
def g(f): return cv2.cvtColor(cv2.imread(f"{src}/{f:04d}.jpg"), cv2.COLOR_BGR2GRAY)
res = {f0: [x, y]}; a = g(f0)
step = 1 if f1 >= f0 else -1
for f in range(f0 + step, f1 + step, step):
    b = g(f)
    gx, gy = np.meshgrid(np.linspace(-60, 60, 9), np.linspace(-40, 40, 7))
    p = np.stack([x + gx.ravel(), y + gy.ravel()], 1).astype(np.float32)[:, None]
    q, st, err = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(41, 41), maxLevel=3)
    ok = st[:, 0] == 1
    d = np.median((q - p)[ok, 0], axis=0); x, y = x + d[0], y + d[1]
    res[f] = [round(float(x), 1), round(float(y), 1)]; a = b
json.dump(res, open(out, "w")); print(res)
