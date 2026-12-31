"""floormap.py: frame-to-frame FLOOR mapping for the LaMelo replay (lam/full 59.94 fps), F186..F586.
Short-segment court locks (seg_lock.py: each frame within ~30 f of its reference, ECC re-anchored) chained through
junction frames in the segment overlaps. M(k, t) maps frame-k px -> frame-t px (3x3); pt(k, t, (x, y))."""
import json, numpy as np
W = "/path/to/work/heroM/work"
_D = json.load(open(f"{W}/seglock.json"))
SEGS = [tuple(s) for s in _D["segs"]]
H = [{int(k): np.array(v, float) for k, v in _D["H"][str(i)].items()} for i in range(len(SEGS))]
JN = [(SEGS[i][1] + SEGS[i + 1][0]) // 2 for i in range(len(SEGS) - 1)]       # junction frames
def seg_of(f):
    for i in range(len(SEGS)):
        hi = JN[i] if i < len(JN) else SEGS[i][1]
        if f <= hi: return i
    return len(SEGS) - 1
def _m(i, k, t):
    M = np.linalg.inv(H[i][t]) @ H[i][k]; return M / M[2, 2]
def M(k, t):
    k, t = int(k), int(t); a, b = seg_of(k), seg_of(t)
    if a == b: return _m(a, k, t)
    out = np.eye(3); cur = k
    step = 1 if b > a else -1
    for i in range(a, b, step):
        j = JN[i] if step == 1 else JN[i - 1]
        out = _m(i, cur, j) @ out; cur = j
    out = _m(b, cur, t) @ out
    return out / out[2, 2]
def pt(k, t, p):
    q = M(k, t) @ np.array([p[0], p[1], 1.0]); return q[:2] / q[2]
