"""seg_lock.py: short-segment court locks for the LaMelo replay (each frame near its reference -> ECC is reliable).
Imports scripts/edits/court_lock.py read-only. Segments overlap by 6 frames; junction = the overlap middle.
Writes work/seglock.json {"segs": [[f0, f1, ref], ...], "H": {seg_i: {f: 3x3 frame f -> ref}}}."""
import sys, json, numpy as np
sys.path.insert(0, "/path/to/sick-editing/scripts/edits")
import court_lock as cl
S = "/path/to/work"; W = f"{S}/heroM/work"
SEGS = [(186, 240, 212), (234, 292, 262), (286, 346, 316), (340, 400, 370), (394, 454, 424), (448, 508, 478), (502, 586, 540)]
out = {"segs": SEGS, "H": {}, "rho": {}}
for i, (f0, f1, ref) in enumerate(SEGS):
    boxes = [(0, 0, 1080, 560)] + ([(760, 1000, 1080, 1920)] if f0 < 300 else [])
    res = cl.track(f"{S}/v2/N2/lam/full/%04d.jpg", f0, f1, ref, horizon=560, boxes=boxes, masks=[f"{W}/lmask:150"], scale=0.5,
                   log=lambda *a: None)
    out["H"][str(i)] = {str(k): v.tolist() for k, v in res["H"].items()}
    rh = [s[1] for s in res["stats"].values() if s[1] is not None]
    out["rho"][str(i)] = [round(min(rh), 3), round(float(np.median(rh)), 3)]
    print(i, f0, f1, ref, "rho min/med", out["rho"][str(i)], flush=True)
json.dump(out, open(f"{W}/seglock.json", "w"))
