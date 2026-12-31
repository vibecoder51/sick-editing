"""cam.py: chained broadcast-camera similarity transforms for the N5 hook (from work/hook_meas.json).
to_ref(i, ref) -> 3x3 matrix mapping a point in src frame i into src frame `ref` (same camera move, background-locked).
Strobe frames (arena photo flashes) are blended from neighbours and their transforms interpolated."""
import json, numpy as np
S = "/path/to/work"
_d = json.load(open(f"{S}/heroN5/work/hook_meas.json"))
_T = {}
for k, v in _d["T"].items():
    if v["M"] is not None: _T[int(k)] = np.vstack([np.array(v["M"]), [0, 0, 1]])
for bad in (173, 174, 203, 204, 238, 239, 240):            # strobe-polluted pairs: use the average of clean neighbours
    nb = [_T[j] for j in (bad - 3, bad - 2, bad + 2, bad + 3) if j in _T and j not in (173, 174, 203, 204, 238, 239, 240)]
    _T[bad] = sum(nb) / len(nb)
POSE = {int(k): v for k, v in _d["pose"].items()}
def step(i): return _T.get(i, np.eye(3))                   # maps frame i-1 -> frame i
def to_ref(i, ref):
    M = np.eye(3)
    if i < ref:
        for j in range(i + 1, ref + 1): M = step(j) @ M
    elif i > ref:
        for j in range(i, ref, -1): M = np.linalg.inv(step(j)) @ M
    return M
def mp(M, p):
    v = M @ np.array([p[0], p[1], 1.0]); return float(v[0] / v[2]), float(v[1] / v[2])
