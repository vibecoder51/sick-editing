import cv2, numpy as np, json, sys
sys.path.insert(0, "/path/to/work/scripts")
from lad_detect import detect
S = "/path/to/work/lad"
RUNGS = [(0, 70), (71, 152), (153, 234), (235, 264)]
tracks = {}; det = {}
def merge(boxes):
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes); x1 = max(b[0] + b[2] for b in boxes); y1 = max(b[1] + b[3] for b in boxes)
    return [x0, y0, x1 - x0, y1 - y0]
for f in range(0, 265):
    im = cv2.imread(f"{S}/src/{f:04d}.jpg"); d = detect(im); det[f] = d
    r = next(i for i, (a, b) in enumerate(RUNGS) if a <= f <= b)
    ys = [x[1:] for x in d if x[0] == "Y"]; ts = [x[1:] for x in d if x[0] == "T"]; ns = [x[1:] for x in d if x[0] == "N"]
    if ys: tracks.setdefault(f"R{r}_DRIB", {})[f] = merge(ys)
    if ts and r < 3: tracks.setdefault(f"R{r}_PICK", {})[f] = merge(ts)
    if ts and r == 3: tracks.setdefault("END_COACH", {})[f] = merge(ts)
    # numbers: first appearing in the rung = "1", the next new one = "2"
    for n in ns:
        cx, cy = n[0] + n[2] / 2, n[1] + n[3] / 2; best = None
        for k in (f"R{r}_N1", f"R{r}_N2"):
            if k in tracks and (f - 1) in tracks[k]:
                b = tracks[k][f - 1]; dist = ((b[0] + b[2] / 2 - cx) ** 2 + (b[1] + b[3] / 2 - cy) ** 2) ** .5
                if dist < 140 and (best is None or dist < best[0]): best = (dist, k)
        if best: tracks[best[1]][f] = list(n)
        else:
            k = f"R{r}_N1" if f"R{r}_N1" not in tracks else f"R{r}_N2"
            if k == f"R{r}_N2" and k in tracks: continue
            tracks.setdefault(k, {})[f] = list(n)
    m = np.zeros(im.shape[:2], np.uint8)
    for t, x, y, w, h in d: m[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4] = 255
    if m.any(): im = cv2.inpaint(im, cv2.dilate(m, np.ones((15, 15), np.uint8)), 9, cv2.INPAINT_TELEA)
    cv2.imwrite(f"{S}/src/c{f:04d}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95])
json.dump({k: {str(f): b for f, b in v.items()} for k, v in tracks.items()}, open(f"{S}/tracks.json", "w"))
for k in sorted(tracks): fs = sorted(tracks[k]); print(k, fs[0], "-", fs[-1], "n", len(fs), tracks[k][fs[0]])
