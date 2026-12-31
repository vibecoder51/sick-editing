"""track_rims.py: rim centre per source frame (template match, chained) for the BR rim shot (f336-404) and Coach's make
(ug f150-182). The jar under the net is pinned to these points, so it moves with the camera. -> work/rims.json"""
import cv2, numpy as np, json
SW = "/path/to/work/sonnet/N7/work"
def g(kind, f):
    p = f"{SW}/br/{f:04d}.jpg" if kind == "br" else f"{SW}/ugc2/c{f:04d}.jpg"
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
def track(kind, fref, c0, half, frames, search=90):
    out = {fref: c0}
    for seq in (range(fref - 1, min(frames) - 1, -1), range(fref + 1, max(frames) + 1)):
        c = c0; prev = fref
        for f in seq:
            a = g(kind, prev); x, y = int(c[0]), int(c[1])
            T = a[y - half[1]:y + half[1], x - half[0]:x + half[0]]
            b = g(kind, f)
            x0, y0 = max(0, x - half[0] - search), max(0, y - half[1] - search)
            R = b[y0:y + half[1] + search, x0:x + half[0] + search]
            r = cv2.matchTemplate(R, T, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
            c = (x0 + ml[0] + half[0], y0 + ml[1] + half[1]); out[f] = (float(c[0]), float(c[1]), round(float(mv), 3)); prev = f
    return {k: out[k] for k in sorted(out)}
br = track("br", 386, (390, 505), (95, 40), range(336, 413))
ug = track("ug", 180, (722, 508), (85, 35), range(150, 183))
json.dump({"br": br, "ug": ug}, open("/path/to/work/heroL/work/rims.json", "w"), indent=0)
for k in (336, 340, 344, 350, 360, 370, 380, 386, 392, 398, 404): print("br", k, br[k])
for k in (150, 156, 162, 168, 174, 178, 180, 182): print("ug", k, ug[k])
