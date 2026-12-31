"""prop_layer.py: use a Props v2 sequence (render.js output: RGBA PNGs + meta.json) INSIDE a Python frame renderer,
instead of comp.py over a finished plate. The prop sits on output frames [n0, n0 + frames); its camera (shake / zoom /
flash) moves the whole picture under and with it, exactly as comp.py does.

    from prop_layer import PropSeq, stack
    CRIME = PropSeq("/tmp/pv2/crime", n0=117)          # prop frame 0 = output frame 117
    img = stack(img, n, [CRIME, CHALK])                 # img: HxWx3 float RGB (plate incl. glow/ellipse) -> same, with props + camera

Order in a renderer: plate (zoom, spotlight, ellipse) -> stack() -> whips -> on-screen words (words never shake).
"""
import json, os
import numpy as np, cv2
from comp import camera


class PropSeq:
    def __init__(self, d, n0):
        self.d, self.n0 = d, int(n0)
        m = json.load(open(os.path.join(d, "meta.json")))
        self.n, self.cam = m["frames"], m["cam"]

    def active(self, n): return 0 <= n - self.n0 < self.n

    def rgba(self, n):
        fg = cv2.imread(os.path.join(self.d, f"f{n - self.n0:04d}.png"), cv2.IMREAD_UNCHANGED)
        return cv2.cvtColor(fg, cv2.COLOR_BGRA2RGBA).astype(np.float32)

    def cam_at(self, n): return self.cam[n - self.n0]


def stack(img, n, seqs):
    """Composite every active prop (in list order) over img, then apply the camera of the active props."""
    img = img.astype(np.float32); cam = None
    for s in seqs:
        if not s.active(n): continue
        fg = s.rgba(n); a = fg[..., 3:4] / 255.0
        img = img * (1 - a) + fg[..., :3] * a
        c = s.cam_at(n)
        if cam is None or (abs(c[0]) + abs(c[1]) + abs(c[2]) + abs(c[3] - 1) + c[4]) > (abs(cam[0]) + abs(cam[1]) + abs(cam[2]) + abs(cam[3] - 1) + cam[4]):
            cam = c
    if cam is not None: img = np.clip(camera(img, cam), 0, 255)
    return img
