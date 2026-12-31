"""feet_sheet.py F0 F1 STEP OUT: crops around LaMelo's feet (pose heel mean), labelled, with mp L(red)/R(blue) heel dots."""
import sys, json, cv2, numpy as np
S = "/path/to/work"; P = json.load(open(f"{S}/heroM/work/pose/pose.json"))
f0, f1, st, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 8
tiles = []; cx_prev = None
for f in range(f0, f1 + 1, st):
    im = cv2.imread(f"{S}/v2/N2/lam/full/{f:04d}.jpg")
    L = P.get(str(f), P.get(str(f - 1)))["lm"]
    cx = np.median([L[i][0] for i in (27, 28, 29, 30, 31, 32)]); cy = 1560
    x0 = int(np.clip(cx - 300, 0, 1080 - 600)); crop = im[cy - 330:cy + 330, x0:x0 + 600].copy()
    for i, c in ((29, (0, 0, 255)), (30, (255, 0, 0))):
        cv2.circle(crop, (int(L[i][0] - x0), int(L[i][1] - (cy - 330))), 9, c, -1)
    cv2.putText(crop, str(f), (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 255, 255), 4)
    tiles.append(cv2.resize(crop, (300, 330)))
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows))
