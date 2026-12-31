"""geo.py: where is Johnson (and Harden) in ref coords through the overhead f340-387 (A's lock + masks), read-only."""
import sys, json, numpy as np, cv2
sys.path[:0] = ["/path/to/sick-editing/scripts/edits"]
from court_lock import load
S = "/path/to/work"
LOCK, d = load(f"{S}/hero/work/over_H.json")
print("lock frames", min(LOCK), max(LOCK), {k: d[k] for k in d if k != "H"} if isinstance(d, dict) else "")
def jo(f):
    p = f"{S}/hero/sam/jo_over3/mask_{min(f,386)-346:05d}.png"
    return cv2.imread(p, 0)
def ha(f):
    p = f"{S}/hero/sam/ha_over3/mask_{min(f,386)-346:05d}.png"
    return cv2.imread(p, 0)
for f in [346, 350, 354, 358, 362, 366, 368, 372, 376, 380, 384, 386]:
    for nm, fn in (("JO", jo), ("HA", ha)):
        m = fn(f)
        if m is None: continue
        ys, xs = np.nonzero(m > 127)
        if len(xs) == 0: print(f, nm, "empty"); continue
        pts = np.float32([[xs.min(), ys.min()], [xs.max(), ys.max()]]).reshape(-1, 1, 2)
        r = cv2.perspectiveTransform(pts.astype(np.float64), LOCK[f]).reshape(-1, 2)
        print(f, nm, "frame bbox", xs.min(), ys.min(), xs.max(), ys.max(), "-> ref", np.round(r).astype(int).ravel().tolist())
# camera motion: where does the ref origin/centre go in each frame
for f in [340, 346, 354, 362, 368, 376, 387]:
    c = cv2.perspectiveTransform(np.float64([[[540, 960]]]), np.linalg.inv(LOCK[f])).ravel()
    print("frame", f, "ref centre (540,960) appears at", np.round(c, 1))
