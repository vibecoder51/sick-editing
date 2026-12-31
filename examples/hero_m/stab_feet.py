"""stab_feet.py F0 F1 STEP ANCHOR OUT: feet crops in FLOOR coordinates (crop window moves with the floor using the
per-step translations of track_lam.json), so a planted foot stays still and a swinging foot moves."""
import sys, json, cv2, numpy as np
S = "/path/to/work"
A = {int(k): np.array(v) for k, v in json.load(open(f"{S}/heroM/work/track_lam.json")).items()}
f0, f1, st, anc, out = [int(x) for x in sys.argv[1:5]] + [sys.argv[5]]
cx0 = int(sys.argv[6]) if len(sys.argv) > 6 else 540
# per-step translation only
T = {min(A): np.zeros(2)}
for f in range(min(A) + 1, max(A) + 1):
    M = np.linalg.inv(A[f - 1]) @ A[f]; T[f] = T[f - 1] + M[:2, 2]      # f -> f-1 offset accumulated (f px -> f150 px)
tiles = []
for f in range(f0, f1 + 1, st):
    im = cv2.imread(f"{S}/v2/N2/lam/full/{f:04d}.jpg")
    d = T[f] - T[anc]                                                # frame f px = anchor px - d
    x0 = int(round(cx0 - 450 - d[0])); y0 = int(round(1250 - d[1]))
    can = np.zeros((560, 900, 3), np.uint8)
    xs0, ys0 = max(0, x0), max(0, y0); xs1, ys1 = min(1080, x0 + 900), min(1920, y0 + 560)
    if xs1 > xs0 and ys1 > ys0: can[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] = im[ys0:ys1, xs0:xs1]
    for gx in range(0, 900, 100): cv2.line(can, (gx, 0), (gx, 559), (0, 200, 255), 1)
    cv2.putText(can, str(f), (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 255, 255), 5)
    tiles.append(cv2.resize(can, (450, 280)))
cols = 6
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))
