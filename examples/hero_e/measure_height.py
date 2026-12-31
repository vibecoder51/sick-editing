"""measure_height.py: the biter's REAL height off the floor per source frame, for the elevator floor indicator.

Inputs: SAM 2 masks of defender #9 (work/sam_d9/m_####.png, ug f72-104) + the handheld camera motion (work/cam_ug.json, a
similarity per frame vs ref f72, estimated from background-only regions: sky/trees/backboard band + the far floor band).
Per frame: clean the mask (largest blob), feet = lowest mask point (mean of the lowest 1 % rows), head = topmost mask point
inside a +-70 px window around the torso's x (arms go wider), both mapped into the ref view to cancel the camera tilt/pan.
rise = feet height above the pre-takeoff baseline (ref px). Writes work/height.json {f: {...}} and prints a table.
"""
import json, sys, numpy as np, cv2
WK = "/path/to/work/heroE/work"
cam = {int(k): np.array(v) for k, v in json.load(open(f"{WK}/cam_ug.json")).items()}
tr = json.load(open(f"{WK}/sam_d9/track.json"))


def clean(m):
    b = (m > 127).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n <= 1: return b
    k = 1 + int(np.argmax(st[1:, 4])); return (lab == k).astype(np.uint8)


def to_ref(f, x, y):
    A = cam[f]                                # ref -> f
    p = np.linalg.inv(A) @ np.array([x, y, 1.0]); return float(p[0]), float(p[1])


res = {}
for f in tr["frames"]:
    m = clean(cv2.imread(f"{WK}/sam_d9/m_{f:04d}.png", 0))
    ys, xs = np.nonzero(m)
    if len(ys) < 500: continue
    y0, y1 = ys.min(), ys.max(); h = y1 - y0
    lowest = ys >= y1 - max(4, int(0.01 * h)); fx, fy = xs[lowest].mean(), ys[lowest].mean()
    band = (ys > y0 + 0.35 * h) & (ys < y0 + 0.60 * h); tx = float(np.median(xs[band])) if band.any() else float(xs.mean())
    win = np.abs(xs - tx) < 70; hy = ys[win].min(); hx = float(xs[win][ys[win] == hy].mean())
    cx, cy = xs.mean(), ys.mean()
    rf = to_ref(f, fx, fy); rh = to_ref(f, hx, hy); rc = to_ref(f, cx, cy)
    res[f] = dict(feet=[float(fx), float(fy)], head=[hx, float(hy)], torso_x=tx, cen=[float(cx), float(cy)],
                  feet_ref=rf, head_ref=rh, cen_ref=rc, area=int(len(ys)))
fs = sorted(res)
base = np.median([res[f]["feet_ref"][1] for f in fs if f <= 74])
base_c = np.median([res[f]["cen_ref"][1] for f in fs if f <= 74])
for f in fs:
    res[f]["rise"] = base - res[f]["feet_ref"][1]; res[f]["rise_c"] = base_c - res[f]["cen_ref"][1]
    r = res[f]
    print("%3d feet(%4.0f,%4.0f) head(%4.0f,%4.0f) rise_feet %6.1f rise_cen %6.1f area %d" %
          (f, r["feet"][0], r["feet"][1], r["head"][0], r["head"][1], r["rise"], r["rise_c"], r["area"]))
json.dump({str(k): v for k, v in res.items()}, open(f"{WK}/height.json", "w"), indent=0)
