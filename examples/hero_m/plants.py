"""plants.py: floor-relative foot speed per frame (court lock H + mediapipe heel/toe) -> find plants. Prints a table + plot."""
import json, numpy as np, cv2
from PIL import Image, ImageDraw
S = "/path/to/work"
P = json.load(open(f"{S}/heroM/work/pose/pose.json")); D = json.load(open(f"{S}/heroM/work/lock_lam.json"))
H = {int(k): np.array(v) for k, v in D["H"].items()}
def rel(f, g, p):   # point p in frame f -> frame g
    M = np.linalg.inv(H[g]) @ H[f]; q = M @ np.array([p[0], p[1], 1.0]); return q[:2] / q[2]
def foot(f, side):  # side 0 = mp LEFT (29 heel, 31 toe), 1 = RIGHT (30, 32)
    L = P[str(f)]["lm"]; a, b = (29, 31) if side == 0 else (30, 32); return np.array([(L[a][0] + L[b][0]) / 2, (L[a][1] + L[b][1]) / 2])
fs = [f for f in range(171, 600) if str(f) in P and str(f - 1) in P and f in H and f - 1 in H]
sp = {0: {}, 1: {}}
for f in fs:
    for s in (0, 1):
        q = rel(f - 1, f, foot(f - 1, s)); sp[s][f] = float(np.linalg.norm(foot(f, s) - q))
# smooth
for s in (0, 1):
    ks = sorted(sp[s]); v = np.array([sp[s][k] for k in ks]); v = np.convolve(v, np.ones(5) / 5, "same"); sp[s] = dict(zip(ks, v))
W, Hh = 1800, 500; im = Image.new("RGB", (W, Hh), "white"); d = ImageDraw.Draw(im)
def X(f): return (f - 170) / 430 * (W - 40) + 20
def Y(v): return Hh - 20 - min(v, 40) / 40 * (Hh - 40)
for f in range(170, 601, 10):
    d.line([(X(f), 0), (X(f), Hh)], fill=(220, 220, 220)); d.text((X(f) + 2, 2), str(f), fill="black")
for s, c in ((0, (220, 0, 0)), (1, (0, 0, 220))):
    pts = [(X(k), Y(v)) for k, v in sorted(sp[s].items())]; d.line(pts, fill=c, width=3)
d.line([(0, Y(3)), (W, Y(3))], fill=(0, 160, 0))
im.save(f"{S}/heroM/chk/plants.png")
for f in range(172, 600, 4): print(f, "L %5.1f  R %5.1f" % (sp[0].get(f, -1), sp[1].get(f, -1)), " Ly %.0f Ry %.0f" % (foot(f, 0)[1], foot(f, 1)[1]))
