"""floor_track.py (ship 03 v4): a translation track for a prop that sits on the FLOOR beside a moving object (cone 3 beside
Simon's shoe). LK flow on floor features in a box near the object, median shift per frame, over rendered plates (zoom baked
in, no props) in plates/NNNN.jpg -> p3_track.json [[1, 0, tx, ty], ...] relative to frame NREF. Edit N_P3 / NREF / NEND / box."""
import cv2, numpy as np, json
N_P3, NREF, NEND = 470, 492, 522
box = (0, 1180, 270, 1520)          # x0, y0, x1, y1 floor region (no shoe, no hands) around the anchor
def g(n): return cv2.cvtColor(cv2.imread(f"plates/{n:04d}.jpg"), cv2.COLOR_BGR2GRAY)
pos = {NREF: np.zeros(2)}
for direction in (1, -1):
    n = NREF; acc = np.zeros(2); bx = np.array(box, float)
    while (direction == 1 and n < NEND) or (direction == -1 and n > 488):
        a, b = g(n), g(n + direction)
        m = np.zeros_like(a); x0, y0, x1, y1 = [int(v) for v in bx]; m[max(0, y0):y1, max(0, x0):x1] = 255
        p = cv2.goodFeaturesToTrack(a, 200, 0.01, 8, mask=m)
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=3)
        d = np.median((q - p)[st[:, 0] == 1][:, 0], axis=0)
        acc = acc + d; n += direction; pos[n] = acc.copy(); bx += [d[0], d[1], d[0], d[1]]
track = []
for n in range(N_P3, NEND + 1):
    k = min(max(n, 488), NEND); tx, ty = pos[k]
    track.append([1, 0, round(float(tx), 2), round(float(ty), 2)])
json.dump(track, open("p3_track.json", "w"))
for n in (488, 490, 492, 498, 506, 514, 522): print(n, np.round(pos[n], 1))
