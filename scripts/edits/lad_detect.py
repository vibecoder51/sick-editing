import cv2, numpy as np, sys
def comps(m, k):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); return [tuple(int(v) for v in st[i]) for i in range(1, n)]
def detect(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv); H = bgr.shape[0]; out = []
    dark = (v < 60).astype(np.uint8); darkn = cv2.dilate(dark, np.ones((7, 7), np.uint8)).astype(bool)
    yel = (h >= 20) & (h <= 34) & (s > 140) & (v > 190) & darkn          # yellow text has a dark outline/shadow
    for x, y, w, hh, a in comps(yel, 15):
        if 120 < w < 420 and 35 < hh < 120 and y > 560: out.append(("Y", x, y, w, hh))
    wht = (v > 235) & (s < 35) & darkn
    for x, y, w, hh, a in comps(wht, 13):
        if y < 560: continue
        if 140 < w < 420 and 35 < hh < 110: out.append(("T", x, y, w, hh))      # text like "Pick UP"
        elif 22 < w < 90 and 40 < hh < 110: out.append(("N", x, y, w, hh))       # step number
    return out
if __name__ == "__main__":
    for f in map(int, sys.argv[1].split(",")):
        im = cv2.imread(f"/path/to/work/lad/src/{f:04d}.jpg"); d = detect(im)
        print(f, d)
        for t, x, y, w, hh in d: cv2.rectangle(im, (x, y), (x + w, y + hh), (0, 0, 255) if t == "N" else (0, 255, 0), 5)
        cv2.imwrite(f"/path/to/work/lad/test/d{f:04d}.jpg", cv2.resize(im, (360, 640)))
