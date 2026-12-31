"""cutout.py: cut a GPT ink-style prop image off its flat white/cream background -> transparent RGBA PNG.

The ink props have a thick, CLOSED black outline, so a flood fill from the image border over every "not ink" pixel
(light background AND any baked-in grey floor shadow) finds the background without touching the white sneaker inside.
The outline's anti-aliased rim is kept as black ink with partial alpha (no cream halo). The baked shadow is dropped:
the prop template draws its own single soft ellipse shadow.

    python3 -I cutout.py IN.webp OUT.png [--ink 70] [--crop]      (--crop: trim to the object + 12 px)
"""
import sys
import numpy as np, cv2

def cutout(src, ink=70, crop=True):
    im = cv2.imread(src, cv2.IMREAD_COLOR)
    lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.int32)
    passable = (lum > ink).astype(np.uint8)            # everything that is not black ink
    H, W = lum.shape
    ff = np.zeros((H + 2, W + 2), np.uint8)
    reg = passable.copy()
    for (x, y) in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (0, H // 2), (W - 1, H // 2), (W // 2, H - 1)]:
        if reg[y, x] == 1:
            cv2.floodFill(reg, ff, (x, y), 2)
    bg = (reg == 2)
    alpha = np.where(bg, 0, 255).astype(np.float32)
    # rim: background pixels touching the object = the outline's soft edge on light paper -> black ink, alpha = darkness
    obj = (~bg).astype(np.uint8)
    rim = (cv2.dilate(obj, np.ones((5, 5), np.uint8)) > 0) & bg
    paper = np.median(lum[bg & ~rim]) if (bg & ~rim).any() else 250
    dark = np.clip((paper - lum) / max(1, paper - 20), 0, 1)
    alpha[rim] = 255 * dark[rim]
    out = np.dstack([im, alpha.astype(np.uint8)])
    out[rim, :3] = (20, 18, 22)
    if crop:
        ys, xs = np.where(alpha > 8)
        y0, y1, x0, x1 = max(0, ys.min() - 12), min(H, ys.max() + 13), max(0, xs.min() - 12), min(W, xs.max() + 13)
        out = out[y0:y1, x0:x1]
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    ink = int(a[a.index("--ink") + 1]) if "--ink" in a else 70
    o = cutout(a[0], ink, "--crop" in a)
    cv2.imwrite(a[1], o)
    print(a[1], o.shape)
