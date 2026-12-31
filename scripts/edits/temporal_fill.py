"""Erase STATIC burned-in text from a MOVING-camera clip by borrowing the real background from neighbour frames.
Each neighbour is aligned to the target with an ORB+RANSAC homography (features outside the text, inside --roi rows),
then the masked pixels take the per-pixel MEDIAN of all aligned neighbours where that spot was not under text.
Leftover holes (never revealed) fall back to cv2 TELEA. Works where LaMa smears (fences, grids, nets).
Usage: temporal_fill.py in_fmt out_fmt mask.png t0 t1 s0 s1 --text-until T [--roi Y0,Y1] [--grow 25] [--min 2]
                        [--pick median|nearest] [--win N] [--lama]
  in_fmt/out_fmt: printf patterns (e.g. ug/%04d.jpg); targets t0..t1; neighbour pool s0..s1.
  --text-until T: LAST frame that still has the text (neighbours after it are used whole). Forgetting it = text leaks back.
  --roi: rows used for alignment features (keep players out, e.g. 0,760). --grow: mask dilation (cover the soft shadow; 25).
  --pick median (default choice for shipping, 2026-12-11): soft but stable; nearest = sharp but parallax chunks when the
  nearest clean neighbour is far away. --lama: holes never revealed go to LaMa instead of TELEA.
Proven 2026-12-11 (N8 ship pass): erased Coach's "Clean ✅ WORLDWIDE" over a chain-link fence where LaMa smeared grey blocks.
Limits: fills background only — text over a MOVING PERSON (his shirt/face) cannot be recovered this way."""
import sys, os, argparse, cv2, numpy as np
ap = argparse.ArgumentParser(); [ap.add_argument(a) for a in ("inf", "outf", "mask")]
for a in ("t0", "t1", "s0", "s1"): ap.add_argument(a, type=int)
ap.add_argument("--roi", default=None); ap.add_argument("--min", type=int, default=3); ap.add_argument("--text-until", type=int, default=None); ap.add_argument("--win", type=int, default=999); ap.add_argument("--grow", type=int, default=9); ap.add_argument("--pick", default="median", choices=["nearest", "median"]); ap.add_argument("--lama", action="store_true")
a = ap.parse_args()
M = (cv2.imread(a.mask, 0) > 127).astype(np.uint8); H, W = M.shape
Md = cv2.dilate(M, np.ones((a.grow, a.grow), np.uint8))
roi = np.zeros((H, W), np.uint8)
if a.roi: y0, y1 = map(int, a.roi.split(",")); roi[y0:y1] = 255
else: roi[:] = 255
roi[cv2.dilate(M, np.ones((41, 41), np.uint8)) > 0] = 0
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
img, ft = {}, {}
def load(f):
    if f not in img:
        im = cv2.imread(a.inf % f); img[f] = im
        ft[f] = orb.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), roi)
    return img[f]
tu = a.text_until if a.text_until is not None else a.t1
os.makedirs(os.path.dirname(a.outf) or ".", exist_ok=True)
ys, xs = np.nonzero(Md); bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
for t in range(a.t0, a.t1 + 1):
    tgt = load(t); kt, dt = ft[t]; stack = []; valid = []; dist = []
    for s in range(max(a.s0, t - a.win), min(a.s1, t + a.win) + 1):
        if s == t: continue
        src = load(s); ks, ds = ft[s]
        if ds is None or dt is None: continue
        ms = bf.match(ds, dt)
        if len(ms) < 40: continue
        ps = np.float32([ks[m.queryIdx].pt for m in ms]); pt = np.float32([kt[m.trainIdx].pt for m in ms])
        Hm, inl = cv2.findHomography(ps, pt, cv2.RANSAC, 2.5)
        if Hm is None or inl.sum() < 30: continue
        wv = cv2.warpPerspective(src, Hm, (W, H), flags=cv2.INTER_LINEAR)
        ok = np.ones((H, W), np.uint8)
        if s <= tu: ok = 1 - Md
        okw = cv2.warpPerspective(ok, Hm, (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
        okw = cv2.erode(okw, np.ones((5, 5), np.uint8))   # drop warped border/edge pixels
        stack.append(wv[by0:by1, bx0:bx1]); valid.append(okw[by0:by1, bx0:bx1]); dist.append(abs(s - t))
    st = np.stack(stack).astype(np.float32); vd = np.stack(valid).astype(bool)
    st[~vd] = np.nan; cnt = vd.sum(0)
    if a.pick == "median": med = np.nanmedian(st, axis=0)
    else:   # nearest-in-time valid neighbour per pixel: sharp (no parallax blur), seams only between frames
        order = np.argsort(dist); med = np.full(st.shape[1:], np.nan, np.float32)
        for k in order[::-1]: med = np.where(vd[k][..., None], st[k], med)
    out = tgt.copy(); reg = out[by0:by1, bx0:bx1].astype(np.float32)
    good = (cnt >= a.min) & (Md[by0:by1, bx0:bx1] > 0)
    reg[good] = med[good]; out[by0:by1, bx0:bx1] = np.clip(reg, 0, 255).astype(np.uint8)
    hole = ((Md[by0:by1, bx0:bx1] > 0) & ~good).astype(np.uint8)
    if hole.any():
        hm = np.zeros((H, W), np.uint8); hm[by0:by1, bx0:bx1] = hole * 255
        if a.lama:
            global LAMA
            if "LAMA" not in globals():
                sys.path.insert(0, "/path/to/sick-editing/scripts/edits"); from lama_erase import Lama; LAMA = Lama()
            out = LAMA(out, cv2.dilate(hm, np.ones((5, 5), np.uint8)), 96)
        else: out = cv2.inpaint(out, hm, 5, cv2.INPAINT_TELEA)
    # feather the seam
    fm = cv2.GaussianBlur(Md.astype(np.float32), (0, 0), 2.0)[..., None]
    out = (out * fm + tgt * (1 - fm)).astype(np.uint8)
    cv2.imwrite(a.outf % t, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(t, "neighbours", len(stack), "holes", int(hole.sum()), flush=True)
