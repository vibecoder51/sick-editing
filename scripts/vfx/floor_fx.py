"""floor_fx.py: props that live ON THE COURT, made from measured footage (court lock + SAM 2 masks).

The court lock (scripts/edits/court_lock.py) gives H[t]: frame-t px -> reference-frame px for the floor plane. Anything flat
on the floor (crime tape laid across the court, a chalk outline, a painted mark) is drawn ONCE in reference coordinates and
warped into every frame with inv(H[t]), so it stays glued to the boards while the real camera pans. Players stand ON it:
their SAM 2 masks cut the floor layer, so tape and chalk go under feet and bodies. Upright props (numbered evidence cones)
are planted at a floor point and scaled by the local floor scale (the homography's Jacobian there).

    from floor_fx import FloorLayer, tape_decal, chalk_outline, plant
    L = FloorLayer((1080, 1920))                                  # reference-frame canvas
    L.add(tape_decal(TAPE_PNG, p0, p1, width=96))                 # tape lying on the court from p0 to p1 (ref px)
    L.add(chalk_outline(mask_ref, grow=14, width=11, reveal=0.6)) # chalk around a real silhouette, 60 % drawn
    fr = L.over(fr, H[t], under=player_mask_t)                    # fr float32 RGB, under = soft mask(s) of the players
    fr = plant(fr, CONE_PNG, H[t], floor_pt_ref, height_ref=120)  # cone standing on the court at a measured foot plant

Chronophotography (ghost freezes aligned in court space): ghost(fr, src_frame_rgb, mask, H_src, H_dst, alpha)
warps a masked player from his own frame into the current view through the floor plane (exact for the feet, a small
parallax error for the head when the camera moved a lot).
"""
import math
import numpy as np, cv2
from PIL import Image


def _inv(H): return np.linalg.inv(H)


def warp_rgba(rgba, M, size):
    """rgba float32 (h, w, 4) 0..1 in ref coords -> frame coords with M (ref -> frame), premultiplied."""
    pm = rgba.copy(); pm[..., :3] *= pm[..., 3:4]
    out = cv2.warpPerspective(pm, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = out[..., 3:4]
    out[..., :3] = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0)
    return out


class FloorLayer:
    """A canvas in reference-frame px holding flat floor decals (premultiplied 'over' stacking)."""
    def __init__(self, size):
        self.size = size; self.rgba = np.zeros((size[1], size[0], 4), np.float32)

    def add(self, dec):
        a = dec[..., 3:4]
        self.rgba[..., :3] = dec[..., :3] * a + self.rgba[..., :3] * (1 - a)
        self.rgba[..., 3:4] = a + self.rgba[..., 3:4] * (1 - a)
        return self

    def over(self, fr, H, under=None, opacity=1.0, out_size=None):
        """composite onto frame fr (float RGB 0..255). H: frame -> ref. under: player alpha mask(s) at frame res."""
        h, w = fr.shape[:2]
        lay = warp_rgba(self.rgba, _inv(H), (w, h))
        a = lay[..., 3:4] * opacity
        if under is not None:
            a = a * (1 - np.clip(under, 0, 1)[..., None])
        return lay[..., :3] * 255 * a + fr * (1 - a)


def _band(p0, p1, width, size):
    """polygon of a straight band from p0 to p1 (ref px)."""
    p0, p1 = np.float32(p0), np.float32(p1); d = p1 - p0; L = float(np.hypot(*d)); u = d / L; n = np.float32([u[1], -u[0]])
    # n points to the LEFT of the travel direction (image y down): the texture's top edge goes there, so text reads p0 -> p1
    return np.float32([p0 + n * width / 2, p1 + n * width / 2, p1 - n * width / 2, p0 - n * width / 2]), L


TAPE_CUT = {"tape_crime_scene.png": (1553, 2796)}   # one seamless unit "ANKLE CRIME SCENE · DO NOT CROSS ·" (cut in a text gap,
                                                   # hazard-stripe phase matched; measured 2026-12-13)


def tape_tile(png):
    """the kit tape has torn ends: return one seamless repeat unit (PIL RGBA) for tiling along a floor band."""
    im = Image.open(png).convert("RGBA"); a, b = TAPE_CUT.get(png.split("/")[-1], (0, im.width))
    return im.crop((a, 0, b, im.height))


def tape_decal(tape_png, p0, p1, width, size=(1080, 1920), reveal=1.0, wobble=0.0):
    """crime tape lying flat on the court from p0 to p1 (ref px), texture tiled along its length. reveal 0..1 unrolls it
    from p0 (the tape is pulled across the floor)."""
    tex = tape_tile(tape_png) if isinstance(tape_png, str) else tape_png
    th = int(width); tw = int(tex.width * th / tex.height); tex = np.asarray(tex.resize((tw, th), Image.LANCZOS), np.float32) / 255
    quad, L = _band(p0, p1, width, size)
    n = max(1, int(math.ceil(L / tw))); strip = np.concatenate([tex] * n, axis=1)[:, :int(L)]
    if reveal < 1: strip = strip.copy(); strip[:, int(L * max(0.0, reveal)):, 3] = 0
    src = np.float32([[0, 0], [strip.shape[1], 0], [strip.shape[1], th], [0, th]])
    M = cv2.getPerspectiveTransform(src, quad)
    return warp_rgba(strip, M, size)


def outline_points(mask, grow=14, smooth=9, eps=1.5):
    """outer contour of a soft mask (0..1), grown by `grow` px and smoothed -> (N, 2) float points (closed)."""
    m = (mask > 0.4).astype(np.uint8)
    if grow > 0: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), smooth) > 0.5).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    c = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(np.float32)
    return c


def chalk_outline(mask, size=(1080, 1920), grow=14, width=11, reveal=1.0, seed=5, start=0.0, colour=(246, 245, 238), grain=0.38):
    """hand-drawn chalk line around a REAL silhouette (mask in ref coords). reveal 0..1 draws it along the perimeter from
    `start` (fraction), with a little jitter and dry chalk breakup. Returns a ref-coords RGBA decal."""
    pts = outline_points(mask, grow)
    seg = np.hypot(*np.diff(np.vstack([pts, pts[:1]]), axis=0).T); tot = seg.sum(); cum = np.concatenate([[0], np.cumsum(seg)])
    rng = np.random.default_rng(seed)
    jit = cv2.GaussianBlur(rng.normal(0, 2.2, (len(pts) + 1, 2)).astype(np.float32), (1, 0), 3)[:len(pts)]
    pj = pts + jit
    canvas = np.zeros((size[1], size[0]), np.float32)
    k0 = start * tot; k1 = k0 + reveal * tot
    for i in range(len(pts)):
        a0, a1 = cum[i], cum[i + 1]
        # wrap-around reveal window [k0, k1]
        def inside(x): return (k0 <= x <= k1) or (k1 > tot and x <= k1 - tot)
        if inside(a0) or inside(a1):
            p, q = pj[i], pj[(i + 1) % len(pts)]
            cv2.line(canvas, tuple(np.round(p * 4).astype(int)), tuple(np.round(q * 4).astype(int)), 1.0,
                     int(width), cv2.LINE_AA, shift=2)
    if not canvas.any(): return np.zeros((size[1], size[0], 4), np.float32)
    noise = rng.random((size[1] // 2 + 1, size[0] // 2 + 1)).astype(np.float32)
    noise = cv2.resize(noise, size, interpolation=cv2.INTER_NEAREST)[:size[1], :size[0]]
    a = np.clip(cv2.GaussianBlur(canvas, (0, 0), 0.8) * ((1 - grain) + grain * (noise > 0.18)), 0, 1) * 0.97
    out = np.zeros((size[1], size[0], 4), np.float32); out[..., :3] = np.float32(colour) / 255; out[..., 3] = a
    return out


def floor_scale(H, pt):
    """px in the frame per px in the ref at ref point pt (sqrt |det J| of ref -> frame)."""
    M = _inv(H); x, y = pt; w = M[2, 0] * x + M[2, 1] * y + M[2, 2]
    J = np.array([[M[0, 0] - M[2, 0] * (M[0, 0] * x + M[0, 1] * y + M[0, 2]) / w, M[0, 1] - M[2, 1] * (M[0, 0] * x + M[0, 1] * y + M[0, 2]) / w],
                  [M[1, 0] - M[2, 0] * (M[1, 0] * x + M[1, 1] * y + M[1, 2]) / w, M[1, 1] - M[2, 1] * (M[1, 0] * x + M[1, 1] * y + M[1, 2]) / w]]) / w
    return float(math.sqrt(abs(np.linalg.det(J))))


def ref_to_frame(H, pts):
    p = np.asarray(pts, np.float64).reshape(-1, 1, 2)
    return cv2.perspectiveTransform(p, _inv(H)).reshape(-1, 2)


def plant(fr, png, H, pt_ref, height_ref=120, drop=0.0, shadow=True, alpha=1.0, under=None):
    """an upright prop (cone PNG, its bottom-centre = the contact point) standing on the court at pt_ref.
    drop: 0..1 extra lift above the floor (for a drop-in). under: player mask at frame res (the prop goes behind)."""
    im = Image.open(png).convert("RGBA") if isinstance(png, str) else png
    s = floor_scale(H, pt_ref); hpx = max(4, int(height_ref * s)); wpx = max(4, int(im.width * hpx / im.height))
    im = np.asarray(im.resize((wpx, hpx), Image.LANCZOS), np.float32) / 255
    (x, y), = ref_to_frame(H, [pt_ref]); y -= drop * hpx * 1.2
    h, w = fr.shape[:2]
    if shadow and drop < 0.95:                              # contact shadow on the floor, flattened ellipse
        sh = np.zeros((h, w), np.float32); (sx, sy), = ref_to_frame(H, [pt_ref])
        cv2.ellipse(sh, (int(sx), int(sy)), (max(2, int(wpx * 0.55)), max(2, int(wpx * 0.18))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        sh = cv2.GaussianBlur(sh, (0, 0), max(1.0, wpx * 0.08)) * 0.45 * (1 - drop) * alpha
        if under is not None: sh *= 1 - under
        fr = fr * (1 - sh[..., None])
    x0, y0 = int(round(x - wpx / 2)), int(round(y - hpx))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + wpx), min(h, y0 + hpx)
    if xa >= xb or ya >= yb: return fr
    piece = im[ya - y0:yb - y0, xa - x0:xb - x0]; a = piece[..., 3:4] * alpha
    if under is not None: a = a * (1 - under[ya:yb, xa:xb, None])
    fr[ya:yb, xa:xb] = piece[..., :3] * 255 * a + fr[ya:yb, xa:xb] * (1 - a)
    return fr


def ghost(fr, src_rgb, mask, H_src, H_dst, alpha=0.55, tint=None, edge=None):
    """chronophotography: lay the masked player from his own frame (src_rgb + mask, H_src) into the current view (H_dst)
    through the floor plane. tint=(r,g,b) washes the ghost toward a colour; edge=(r,g,b) adds a thin outline."""
    h, w = fr.shape[:2]
    M = _inv(H_dst) @ H_src                                  # src frame -> ref -> current frame
    rgb = cv2.warpPerspective(src_rgb.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(mask.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR)
    if tint is not None: rgb = rgb * 0.55 + np.float32(tint) * 0.45
    a = np.clip(m, 0, 1)[..., None] * alpha
    out = rgb * a + fr * (1 - a)
    if edge is not None:
        e = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(e, (0, 0), 1.0)[..., None] * min(1.0, alpha * 1.6)
        out = np.float32(edge) * e + out * (1 - e)
    return out
