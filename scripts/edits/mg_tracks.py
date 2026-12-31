"""Build clean label tracks for the 1.38M source + erase the burned-in chips."""
import cv2, numpy as np, json, sys
SRC = "/path/to/work/mg/src"
def comps(mask, close=9):
    mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    return [tuple(int(v) for v in st[k]) for k in range(1, n)]
def cands(f, bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv); out = []
    yel = (h >= 22) & (h <= 34) & (s > 150) & (v > 200)
    for x, y, w, hh, a in comps(yel):
        if 65 < w < 135 and 95 < hh < 170 and y > 1100: out.append(("Y", x, y, w, hh))
    if 200 <= f <= 300:
        pur = (h >= 128) & (h <= 150) & (s > 150) & (v > 150)
        for x, y, w, hh, a in comps(pur, 13):
            if w > 220 and hh > 110 and y > 1100 and a > 0.5 * w * hh:
                inner = yel[y:y + hh, x:x + w]
                if inner.mean() > 0.03: out.append(("G", x, y, w, hh))
    if f >= 300:
        wht = ((v > 225) & (s < 50)); wht[:1200] = False
        for x, y, w, hh, a in comps(wht, 5):
            if 80 < w < 170 and 130 < hh < 210 and hh > 1.2 * w and a > 0.5 * w * hh:
                inner = v[y + hh // 5:y + 4 * hh // 5, x + w // 5:x + 4 * w // 5]
                if (inner < 100).mean() > 0.05: out.append(("W", x, y, w, hh))
    return out
tracks = {"Y1": {}, "Y2": {}, "G": {}, "W1": {}, "W2": {}}
win = {"Y1": (150, 214), "Y2": (168, 256), "G": (204, 300), "W1": (302, 386), "W2": (374, 412)}
prev = {}
for f in range(130, 436):
    bgr = cv2.imread(f"{SRC}/{f:04d}.jpg"); cs = cands(f, bgr)
    for name in ("Y1", "Y2", "G", "W1", "W2"):
        a, b = win[name]
        if not (a <= f <= b): continue
        typ = name[0]
        pool = [c for c in cs if c[0] == typ]
        if not pool: continue
        if name in prev:
            px, py = prev[name]; c = min(pool, key=lambda c: (c[1] + c[3] / 2 - px) ** 2 + (c[2] + c[4] / 2 - py) ** 2)
            if ((c[1] + c[3] / 2 - px) ** 2 + (c[2] + c[4] / 2 - py) ** 2) ** 0.5 > 260: continue
        else:
            # first frame of a track: Y1 = the right-most yellow at its start; Y2 = the left-most new yellow; W1 = left-most white at start; W2 = right-most white near f=378
            if name == "Y1": c = max(pool, key=lambda c: c[1])
            elif name == "Y2":
                c = min(pool, key=lambda c: c[1])
                if c[1] > 600: continue
            elif name == "W2":
                c = max(pool, key=lambda c: c[1])
                if c[1] < 700: continue
            else: c = min(pool, key=lambda c: c[1])
        tracks[name][f] = [c[1], c[2], c[3], c[4]]; prev[name] = (c[1] + c[3] / 2, c[2] + c[4] / 2)
    # erase all detected candidate chips
    m = np.zeros(bgr.shape[:2], np.uint8)
    for c in cs: m[c[2]:c[2] + c[4], c[1]:c[1] + c[3]] = 255
    if m.any():
        m = cv2.dilate(m, np.ones((19, 19), np.uint8)); bgr = cv2.inpaint(bgr, m, 9, cv2.INPAINT_TELEA)
    cv2.imwrite(f"{SRC}/c{f:04d}.jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
json.dump(tracks, open("/path/to/work/mg/tracks.json", "w"))
for k, v in tracks.items():
    fs = sorted(v); print(k, "frames", fs[0] if fs else None, "-", fs[-1] if fs else None, "n", len(fs), "first", v[fs[0]] if fs else None)
