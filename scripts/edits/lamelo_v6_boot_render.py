"""N2 v2 — REFS MISSED IT. Real-speed ESPN broadcast of LaMelo's double step-back three (real arena + booth sound)
-> reaction (LaMelo laughing at courtside) -> slow-mo close-up replay: ramp into the gather, purple spotlight freeze
+ GATHER pill, the refs' union quote over his steps -> whip -> Coach's 3.3M ladder rung 3 with the SAME purple
spotlight freeze on his PICK UP / 0 step -> 1 -> 2 -> ball through the net (F262) -> two-camp question.
Built from v1 (night/N2/n2_render.py); motion per docs/11, v2 law per docs/12."""
import sys, json, math, subprocess, wave, os
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, "/path/to/work/scripts"); sys.path.insert(0, "/path/to/sick-editing/scripts/edits")
import vidkit as vk
sys.path.insert(0, "/path/to/sick-editing/scripts/vfx")
from doc_cards import boarding_pass
from eases import EASES

S = "/path/to/work"; L = f"{S}/lad"; V = f"{S}/v2/N2"
UGV = f"{S}/coach/anatomy/vids/VIDEO_ID.mp4"
DKV = f"{V}/dl_dunk/VIDEO_ID.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else f"{S}/deliverables/ship/01_travel_agency_lamelo.mp4"
PREVIEW = "--preview" in sys.argv
W, H, FPS, LF = 1080, 1920, 30, 60000 / 1001
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, PUR, WHT = (255, 214, 10), (150, 40, 230), (255, 255, 255)
F = 1 / FPS
def E(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def fr_(n): return n / FPS

# ---------------- timeline (all cut points on frames) ----------------
B = 0.3896                       # Coach's track: ~154 bpm, first beat 0.19 s
DK0 = 30                         # @dunk src frame 30 = 1.00 s: right after "...period," -> "but he can get hot..."
N1 = 158                         # P1 game speed: dk 30 -> 187 (shot, ball in at ~179, camera starts to pan)
N2 = N1 + 56                     # P2 reaction: dk 244 -> 299 (LaMelo laughing / pointing at courtside) — the boarding pass lives here
TR = fr_(N2)                     # whip into the replay
N3a = N2 + 14                    # ramp into the gather (lam 128 -> 180)
N3b = N3a + 30                   # gather freeze (lam 180), 1.0 s
N3c = N3b + 84                   # steps (lam 180 -> 540) ~0.35x -> ~0.7x, whip before the rise
Tc = fr_(N3c)                    # whip to Coach; music re-enters after its own break (src 5.84 s)
MUS0 = 5.84                      # music source position at Tc
N4a = N3c + 48                   # Coach dribble 161 -> 201, 100% -> 35% ramp
N4b = N4a + 45                   # PICK UP freeze (201) -> unfreeze right after the track's break (Tc+2.94..3.10)
N4c = N4b + 66                   # steps 201 -> 237 (~0.55x)
NFZ = int(round((Tc + 6.214) * FPS))   # make: ball through the net at F262 lands as the music returns from break 2
TOTAL_N = NFZ + 33               # end: the ball drops on through the net (1.1 s) + "No layovers."
FZ = fr_(NFZ); TOTAL = fr_(TOTAL_N); NF = TOTAL_N
WO, WI = 6 * F, 8 * F
LG = 180                         # LaMelo gather frame (lamelo_3, 59.94 fps)

def herm(x0, x1, y0, y1, m0, m1):
    h = x1 - x0
    def f(x):
        t = (x - x0) / h
        return ((2*t**3 - 3*t**2 + 1) * y0 + (t**3 - 2*t**2 + t) * h * m0 + (-2*t**3 + 3*t**2) * y1 + (t**3 - t**2) * h * m1)
    return f
def pchip(xk, yk, m0=None, m1=None):
    xk = np.asarray(xk, float); yk = np.asarray(yk, float); h = np.diff(xk); d = np.diff(yk) / h
    m = np.zeros_like(yk)
    for i in range(1, len(xk) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m[i] = 0 if d[i - 1] * d[i] <= 0 else (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = d[0] if m0 is None else m0; m[-1] = d[-1] if m1 is None else m1
    def f(x):
        i = int(np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)); t = (x - xk[i]) / h[i]
        return ((2 * t**3 - 3 * t**2 + 1) * yk[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i]
                + (-2 * t**3 + 3 * t**2) * yk[i + 1] + (t**3 - t**2) * h[i] * m[i + 1])
    return f

# segments: (kind, src, n0, n1, map(out_t) -> src index: dk frame / lam seconds / ug frame)
t3a, t3b, t3c = fr_(N2), fr_(N3a), fr_(N3b)
t4a, t4b, t4c, t4d = Tc, fr_(N4a), fr_(N4b), fr_(N4c)
SEGS = [
    ("play", "dk", 0, N1, lambda t: DK0 + t * FPS),
    ("play", "dk", N1, N2, lambda t: 244 + (t - fr_(N1)) * FPS),
    ("play", "lam", N2, N3a, herm(t3a, t3b, 128 / LF, LG / LF, 2.8, 1.2)),                 # ramp ~0.8x -> 35%
    ("freeze", "lam", N3a, N3b, LG / LF),
    ("play", "lam", N3b, N3c, pchip([t3c, t3c + 0.8, Tc], [LG / LF, 247 / LF, 540 / LF], m0=1.25, m1=2.8)),
    ("play", "ug", N3c, N4a, herm(t4a, t4b, 161, 201, 30, 10.5)),                         # 100% -> 35%
    ("freeze", "ug", N4a, N4b, 201),
    ("play", "ug", N4b, N4c, herm(t4c, t4d, 201, 237, 12, 20)),
    ("play", "ug", N4c, NFZ, herm(t4d, FZ, 237, 262, 20, 26)),
    ("play", "ug", NFZ, TOTAL_N, lambda t: 262 + 2.0 * (t - FZ) / (TOTAL - FZ)),
]
def src_pos(n):
    tt = n / FPS
    for i, s in enumerate(SEGS):
        if s[2] <= n < s[3] or i == len(SEGS) - 1:
            return i, s, (s[4] if s[0] == "freeze" else s[4](tt)), tt - s[2] / FPS

UGF = {n: int(round(src_pos(n)[2])) for n in range(NF) if src_pos(n)[1][1] == "ug"}
T = {k: {int(f): b for f, b in v.items()} for k, v in json.load(open(f"{L}/tracks.json")).items() if k.startswith("R2_")}
FIRST_T = {k: min(n for n, f in UGF.items() if f >= min(v)) / FPS for k, v in T.items()}

# ---------------- sources ----------------
DY, CY0, CY1, CS = 392, 286, 1405, 1.08   # @dunk content rows 286-1405 (its burned caption sits below 1415: cropped off),
CHH = CY1 - CY0                            # scaled 1.08 and placed at y 392 over a blurred pad of itself
JX = {30: 586, 36: 606, 42: 634, 48: 688, 54: 718, 60: 736, 66: 712, 72: 675, 78: 623, 84: 591, 90: 545, 96: 520, 102: 510, 108: 525}
RIM = {150: (175, 545), 160: (160, 545), 168: (150, 540), 172: (150, 540), 176: (110, 535), 178: (80, 530), 200: (80, 530)}
def interp(d, i):
    ks = sorted(d); i = min(max(i, ks[0]), ks[-1])
    for k0, k1 in zip(ks, ks[1:]):
        if k0 <= i <= k1:
            w = (i - k0) / (k1 - k0); v0, v1 = np.atleast_1d(d[k0]), np.atleast_1d(d[k1]); return v0 * (1 - w) + v1 * w
    return np.atleast_1d(d[ks[-1]])
def dk_cam(i):
    """(zoom, focus x, focus y) in content px. 1.45x on the ballhandler for the step-back, wide for the flight,
    1.6x on the rim for the swish. Moves are eased (softInOut)."""
    # SHIP: full-bleed (no blurred pad) -> the view is ~58% of the width at z=1; follow the shot / the reaction
    C = (float(interp({84: 560, 110: 440, 130: 400, 148: 400, 199: 400, 200: 330, 301: 330}, i)[0]), CHH / 2)
    jb = (float(interp(JX, i)[0]), 760.0); r = interp(RIM, i); rf = (float(r[0]) + 75, float(r[1]))
    if i >= 200: z, f = 1.0, C        # reaction shot: untouched
    elif i <= 84: z, f = 1.45, jb
    elif i <= 110: w = E("softInOut", (i - 84) / 26); z, f = 1.45 - 0.45 * w, (jb[0] + (C[0] - jb[0]) * w, jb[1] + (C[1] - jb[1]) * w)
    elif i <= 148: z, f = 1.0, C
    elif i <= 166: w = E("softInOut", (i - 148) / 18); z, f = 1.0 + 0.6 * w, (C[0] + (rf[0] - C[0]) * w, C[1] + (rf[1] - C[1]) * w)
    else: z, f = 1.6, rf
    return z, f
_feather = None
@lru_cache(maxsize=8)
def dk_frame(i):
    global _feather
    i = int(max(0, min(301, i)))
    c = cv2.imread(f"{V}/dk/src/{i:04d}.jpg")[CY0:CY1].astype(np.float32)
    # pad: the frame itself, cover-scaled, blurred, darkened
    s_ = H / c.shape[0]; bg = cv2.resize(c, (int(c.shape[1] * s_), H)); x1 = (bg.shape[1] - W) // 2; bg = bg[:, x1:x1 + W]
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 8, H // 8)), (0, 0), 3); bg = cv2.resize(bg, (W, H)) * 0.40
    z, (fx, fy) = dk_cam(i); sc = max(CS * z, H / CHH)          # SHIP: always cover the full 1080x1920 frame
    tx = min(0.0, max(W - sc * c.shape[1], W / 2 - sc * fx)); ty = min(0.0, max(H - sc * CHH, H / 2 - sc * fy))
    return cv2.warpAffine(c, np.float32([[sc, 0, tx], [0, sc, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    oy = DY + CHH * CS / 2
    M = np.float32([[sc, 0, W / 2 - sc * fx], [0, sc, oy - sc * fy]])
    if _feather is None:
        _feather = np.ones((CHH, W), np.float32)
        for k in range(16):
            a = (k + 1) / 17; _feather[k] *= a; _feather[-1 - k] *= a; _feather[:, k] *= a; _feather[:, -1 - k] *= a
    img = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_CUBIC)
    al = cv2.warpAffine(_feather, M, (W, H))
    win = np.zeros((H, W), np.float32); y0, y1 = DY, int(DY + CHH * CS)   # the picture window stays where it was
    win[y0:y1] = 1; win = cv2.GaussianBlur(win, (0, 0), 6)
    al = (al * win)[..., None]
    return img * al + bg * (1 - al)
@lru_cache(maxsize=48)
def lam_frame(i):
    i = int(max(0, min(887, i)))
    if i in (623, 624): i = 622
    return cv2.imread(f"{V}/lam/full/{i:04d}.jpg")
def lam_img(p, speed):
    idx = int(round(p * LF)); span = speed * LF / FPS
    k = int(np.clip(round(span * 0.3), 1, 6))
    if k == 1: return lam_frame(idx).astype(np.float32)
    return np.mean([lam_frame(idx - j).astype(np.float32) for j in range(k)], axis=0)
def ug_mix(x):
    a = int(x); fr = x - a; return ug_img(a) * (1 - fr) + ug_img(a + 1) * fr
@lru_cache(maxsize=16)
def ug_clean(f):
    f = int(max(0, min(264, f))); im = cv2.imread(f"{L}/src/c{f:04d}.jpg")
    hp, band = f"{V}/hdr/c2/c{f:04d}.png", (0, 640)            # flying-letter outro (F236-240): per-frame erase
    if not os.path.exists(hp): hp, band = f"{V}/hdr/c/c{f:04d}.png", (300, 620)
    if os.path.exists(hp):
        h = cv2.imread(hp); a = np.zeros((H, 1), np.float32); a[band[0]:band[1]] = 1; a = cv2.GaussianBlur(a, (0, 0), 8)[..., None]
        im = (h * a + im * (1 - a)).astype(np.uint8)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)   # his lime highlight box around the step number
        g = ((hsv[..., 0] >= 30) & (hsv[..., 0] <= 50) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)).astype(np.uint8); g[:300] = 0; g[640:] = 0
        if g.sum() > 30: im = cv2.inpaint(im, cv2.dilate(g, np.ones((9, 9), np.uint8)), 5, cv2.INPAINT_TELEA)
    return im
def ug_img(f): return ug_clean(int(round(f))).astype(np.float32)

# ---------------- spotlight masks ----------------
def soft(m): return cv2.GaussianBlur(np.clip((m - 0.3) / 0.4, 0, 1), (0, 0), 1.5).astype(np.float32)
def box(m):
    ys, xs = np.where(m > 0.5); return (xs.min(), ys.min(), xs.max(), ys.max())
ML = soft(cv2.resize(cv2.imread(f"{V}/sam/lam180/mask_00000.png", 0), (W, H)).astype(np.float32) / 255)
LBOX = box(ML); LC = ((LBOX[0] + LBOX[2]) / 2, (LBOX[1] + LBOX[3]) / 2)
MP = soft(cv2.resize(cv2.imread(f"{V}/sam/ug201/mask_00000.png", 0), (W, H)).astype(np.float32) / 255)
UBOX = box(MP); UC = ((UBOX[0] + UBOX[2]) / 2, (UBOX[1] + UBOX[3]) / 2)
P = json.load(open(f"{L}/pose/pose.json")); m = np.zeros((H, W), bool)
for i in range(len(P["262"])): m |= np.load(f"{L}/pose/mask_0262_{i}.npy")
MU = cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8)).astype(np.float32), (0, 0), 2)
fr262 = cv2.imread(f"{L}/src/0262.jpg"); hsv = cv2.cvtColor(fr262, cv2.COLOR_BGR2HSV)
ball = ((hsv[..., 0] <= 15) & (hsv[..., 1] > 120) & (hsv[..., 2] > 80)).astype(np.uint8); ball[900:] = 0
n_, lab, st, cen = cv2.connectedComponentsWithStats(cv2.morphologyEx(ball, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
kk = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n_ > 1 else None
BALL = (cen[kk][0], cen[kk][1]) if kk else (W / 2, 250)
yy, xx = np.mgrid[0:H, 0:W]
BALLM = np.clip(1.5 - np.hypot(xx - BALL[0], (yy - BALL[1] + 120) * 0.8) / 330, 0, 1).astype(np.float32)
c262 = cv2.imread(f"{L}/src/c0262.jpg"); h2 = cv2.cvtColor(c262, cv2.COLOR_BGR2HSV)
cred = ((h2[..., 2] > 215) & (h2[..., 1] < 50)).astype(np.uint8); cred[:650] = 0; cred[800:] = 0
CRED = cv2.GaussianBlur(cv2.dilate(cred, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1.5)
KEEP_U = np.clip(MU + BALLM + CRED, 0, 1)
def glow_of(mk): return cv2.GaussianBlur(cv2.dilate(mk, np.ones((25, 25), np.uint8)), (0, 0), 18)
GLOW_U, GLOW_L, GLOW_P = glow_of(MU), glow_of(ML), glow_of(MP)

def spotlight(img, keep, glow, col, local, z, center, pulse=0.0, bgimg=None):
    """bgimg: the world keeps creeping forward behind the frozen player (no dead frame)."""
    dim = E("glide", local / (8 * F)); rack = 0.7 + 8.3 * E("softInOut", local / 0.6)
    b0 = img if bgimg is None else bgimg
    gray = cv2.cvtColor(np.clip(b0, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    bg = (b0 * (1 - 0.72 * dim) + gray * 0.72 * dim) * (1 - 0.52 * dim); bg = cv2.GaussianBlur(bg, (0, 0), rack)
    g = np.clip(glow * (1.6 + pulse) * dim, 0, 1)[..., None]
    bg = bg * (1 - g) + np.array(col[::-1], np.float32) * g
    img = bg * (1 - keep[..., None]) + img * keep[..., None]
    M = cv2.getRotationMatrix2D(center, 0, z); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def punch(local, dur):   # one-frame snap to 1.10 + softLand tail, then a linear creep (never a dead frame)
    return 1.03 + 0.07 * (1 - E("softLand", local / (12 * F))) + 0.085 * local / dur

# ---------------- graphics ----------------
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def text_img(spans, size):
    """SHIP: plain type with a dark outline + soft shadow (readable on footage without a box) — same as N8 ship."""
    li = vk.line_img(spans, size); pad = 26
    o = Image.new("RGBA", (li.width + 2 * pad, li.height + 2 * pad), (0, 0, 0, 0)); o.alpha_composite(li, (pad, pad))
    a = np.asarray(o.split()[3]).astype(np.uint8)
    st = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    sh = cv2.GaussianBlur(cv2.dilate(a, np.ones((9, 9), np.uint8)), (0, 0), 9)
    base = np.zeros((o.height, o.width, 4), np.uint8); base[..., 3] = np.clip(sh * 0.75, 0, 255).astype(np.uint8)
    out = Image.fromarray(base, "RGBA")
    stroke = Image.new("RGBA", o.size, (0, 0, 0, 0)); stroke.putalpha(Image.fromarray((st * 0.85).astype(np.uint8)))
    out.alpha_composite(stroke); out.alpha_composite(o)
    if out.width > W - 40: r = (W - 40) / out.width; out = out.resize((W - 40, int(out.height * r)), Image.LANCZOS)
    return out
def card(lines, style="plain", bg="purple"): return vk.card_img({"lines": lines, "style": style, "bg": bg}, 1.0)
def paste(fr, im, cx, cy, a=1.0, sc=1.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def shadowed(im, blur=9, op=.55, off=(4, 8)):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * op)))
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), off); o.alpha_composite(im); return o
def pill(text1, text2, col, tcol1=(0, 0, 0)):
    def mk():
        f1 = ImageFont.truetype(FB, 62); w1 = f1.getbbox(text1)[2]
        f2 = ImageFont.truetype(FB, 52) if text2 else None; w2 = f2.getbbox(text2)[2] if text2 else 0
        w = max(w1, w2) + 70; h = 96 + (64 if text2 else 0)
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, 20 + w, 20 + h], 36, fill=col + (255,))
        d.text((20 + w / 2, 20 + 50), text1, font=f1, fill=tcol1 + (255,), anchor="mm")
        if text2: d.text((20 + w / 2, 20 + 118), text2, font=f2, fill=(255, 255, 255, 255), anchor="mm")
        return shadowed(im)
    return cached(("pill", text1, text2, col), mk)
def chip(num):
    def mk():
        im = Image.new("RGBA", (190, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([20, 20, 170, 190], 20, fill=(255, 255, 255, 255))
        d.text((95, 107), num, font=ImageFont.truetype(FB, 118), fill=(0, 0, 0, 255), anchor="mm")
        return shadowed(im)
    return cached(("chip", num), mk)
def lamelo_cutout():     # LaMelo at his gather (same frame as the replay freeze) for the end question
    def mk():
        img = cv2.imread(f"{V}/lam/full/{LG:04d}.jpg"); x0, y0, x1, y1 = LBOX; p = 60
        x0, y0, x1, y1 = max(0, x0 - p), max(0, y0 - p), min(W, x1 + p), min(H, y1 + p)
        rgb = img[y0:y1, x0:x1, ::-1].astype(np.float32); a = ML[y0:y1, x0:x1]
        g = np.clip(cv2.GaussianBlur(cv2.dilate(a, np.ones((17, 17), np.uint8)), (0, 0), 1.2), 0, 1)
        outa = a + g * (1 - a)
        outc = (rgb * a[..., None] + 255.0 * (g * (1 - a))[..., None]) / np.maximum(outa, 1e-3)[..., None]
        im = Image.fromarray(np.dstack([outc, outa * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        s = 470 / im.height; return shadowed(im.resize((int(im.width * s), 470), Image.LANCZOS), blur=10, op=.6, off=(6, 10))
    return cached("lamcut", mk)
def frosted(fr, y0, y1, alpha=175, feather=50):
    band = fr.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(30))
    band.alpha_composite(Image.new("RGBA", band.size, (8, 14, 32, alpha)))
    bm = Image.new("L", band.size, 255); bmd = ImageDraw.Draw(bm)
    for y in range(band.height):
        e = min(y, band.height - 1 - y); bmd.line([(0, y), (W, y)], fill=int(255 * min(1, e / feather)))
    fr.paste(band, (0, y0), bm)
def header(fr):   # hides his old 'NBA 3 4 5 steps' — frosted glass, never a solid bar
    top = fr.crop((0, 0, W, 700)).filter(ImageFilter.GaussianBlur(48)).filter(ImageFilter.GaussianBlur(30))
    dk = Image.new("RGBA", top.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
    for y in range(700):
        core = 1.0 if 200 <= y <= 600 else max(0.0, 1 - min(abs(y - 200), abs(y - 600)) / 120)
        dd.line([(0, y), (W, y)], fill=(8, 14, 32, int(165 + 75 * core)))
    top.alpha_composite(dk); msk = Image.new("L", top.size, 255); md = ImageDraw.Draw(msk)
    for y in range(600, 700): md.line([(0, y), (W, y)], fill=int(255 * (1 - (y - 600) / 100)))
    fr.paste(top, (0, 0), msk)
_tg = None
def top_shade(fr):
    global _tg
    if _tg is None:
        g = np.zeros((680, W, 4), np.uint8); g[..., 3] = ((1 - np.arange(680) / 680) ** 1.6 * 150).astype(np.uint8)[:, None]
        _tg = Image.fromarray(g, "RGBA")
    fr.alpha_composite(_tg, (0, 0))
def word(text, size, color): return cached(("w", text, size, color), lambda: card([[[[text, color]], size]]))
def rgb_split(im, px):
    if px < 1: return im
    a = np.asarray(im).copy(); o = np.zeros_like(a); d = int(round(px))
    o[:, d:, 0] = a[:, :-d, 0]; o[:, :-d, 2] = a[:, d:, 2]; o[..., 1] = a[..., 1]
    o[..., 3] = np.maximum.reduce([a[..., 3], np.roll(a[..., 3], d, 1), np.roll(a[..., 3], -d, 1)]); return Image.fromarray(o, "RGBA")
def rise(fr, key, lines, cx, cy, t0, tt, df=0):
    a = (tt - t0 - df * F) / (11 * F)
    if a < 0: return
    paste(fr, cached(key, lambda: card(lines)), cx, cy + 45 * (1 - E("softLand", a)), a=min(1, 0.3 + a * 2.5))
def slam(fr, key, lines, cx, cy, t0, tt, over=1.5):
    a = (tt - t0) / (11 * F)
    if a < 0: return
    paste(fr, cached(key, lambda: card(lines)), cx, cy, sc=over - (over - 1) * E("snapSettle", a))

def whip_fx(img, tt, Tw):
    d = tt - Tw
    if -WO <= d < 0:   p = E("accelExit", (d + WO) / WO); dx, L_ = -150 * p, 3 + 127 * p
    elif 0 <= d < WI:  q = E("whip", d / WI); dx, L_ = 150 * (1 - q), 130 * (1 - q)
    else: return img
    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    k = int(L_) | 1
    if k > 2: img = cv2.blur(img, (k, 1))
    return img

# text timing (out seconds) — EP01 Coach Travel Agency: one universe, deadpan, one joke per beat
T_REL = fr_(106 - DK0)           # LaMelo's release (dk F106): hook text leaves here
T_BP_IN = fr_(N1) - 0.30         # boarding pass slides in right after the swish (4.90), on the right — rim/ball stay clear (left)
BP = boarding_pass(frm="Gather", to="Step 4", traveler="#1", package="Extended stay", status="No whistle",
                   scale=0.85, corner="tr", t_in=T_BP_IN, t_route=T_BP_IN + 0.45, dur_route=0.9, t_out=TR - 0.43)
T_BFAST = fr_(N3b) + 0.25        # "Breakfast included." over his slow-mo steps (the extended stay)

# ---- v6 (option B): the comic-INK PARKING BOOT at the boarding pass's frames; it CLACKs shut on the booth's "travel." (5.42 s)
_K = "/path/to/sick-editing/assets/props_ink"
from PIL import ImageFilter as _IF
def _ld(f, w):
    im = Image.open(f"{_K}/{f}").convert("RGBA"); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
BW = 560
B_OPEN = _ld("boot_open.png", BW); B_CLOSED = _ld("boot_closed.png", int(BW * 996 / 1080))   # same scale as open: identical 810 px cell height
B_CLACK = _ld("sfx_clack.png", 300)
def _shadowed(im):
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (30, 30), im.split()[3].point(lambda v: int(v * 0.45)))
    sh = sh.filter(_IF.GaussianBlur(12)); sh.alpha_composite(im, (22, 18)); return sh
B_OPEN_S, B_CLOSED_S = _shadowed(B_OPEN), _shadowed(B_CLOSED)
TK_IN, TK_OUT = T_BP_IN, TR - 0.43                      # = the boarding pass's t_in / t_out
T_CLACK = 5.40                                           # end of the booth's "That's a travel." (4.84-5.42)
BCX, BCY = W - 40 - BW / 2, 330 + B_OPEN.height / 2
def ticket_draw(fr, tt):
    if not (TK_IN <= tt < TK_OUT + 13 * F): return
    a = tt - TK_IN; p = E("softLand", min(1.0, a / (10 * F)))
    x = BCX + (W - BCX + BW * 0.7) * (1 - p); y = BCY; rot = -2.0 - 6.0 * (1 - p); sc = 1.0
    if a > 10 * F and tt < T_CLACK:                       # hold alive: tiny bob while the booth talks
        h = a - 10 * F; y += 5 * math.sin(h * 2 * math.pi * 0.9)
    k = tt - T_CLACK
    if 0 <= k < 0.22:                                    # the CLACK: squash + jolt
        d = 1 - k / 0.22; sc = 1.0 + 0.10 * d; y += 14 * d; rot += 3.0 * math.sin(k * 60) * d
    if k > 0.22: y += 4 * math.sin((k - 0.22) * 2 * math.pi * 0.8); rot += 1.0 * math.sin((k - 0.22) * 2 * math.pi * 0.55)
    ex = (tt - TK_OUT) / (13 * F)
    if ex > 0: x += E("accelExit", min(1.0, ex)) * (BW * 1.4)
    im = B_CLOSED_S if tt >= T_CLACK else B_OPEN_S
    if abs(sc - 1) > 0.005: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    xl = x - BW / 2 - 22                                 # LEFT-aligned: the sneaker stays put when open -> closed swaps
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, (int(xl), int(y - im.height / 2)))
    if 0 <= k < 0.75 and ex <= 0:                        # comic CLACK! pops off the clamp, then leaves
        q = E("snapSettle", min(1.0, k / 0.18)); al = max(0.0, min(1.0, (0.75 - k) / 0.2))
        c = B_CLACK.resize((int(B_CLACK.width * (0.6 + 0.4 * q)), int(B_CLACK.height * (0.6 + 0.4 * q))), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
        if al < 1: c.putalpha(c.split()[3].point(lambda v: int(v * al)))
        fr.alpha_composite(c, (int(x - BW * 0.55 - c.width / 2 + 40), int(y + B_OPEN.height * 0.30 - c.height / 2)))
def cam_shake(tt):
    k = tt - T_CLACK
    if 0 <= k < 0.2: d = 1 - k / 0.2; return int(10 * math.sin(k * 95) * d), int(6 * math.cos(k * 80) * d)
    return 0, 0

def kinetic(fr, n, rows, size, t_exit=None, tt=0.0):
    """words land 2-4 f apart (jittered), first word from oversize (snapSettle), others softLand; exit accelExit up."""
    jit = [0, 3, 5, 9, 11, 14, 16]; k = 0
    out_k = E("accelExit", (tt - t_exit) / (13 * F)) if (t_exit is not None and tt >= t_exit) else 0.0
    for cy, row in rows:
        ims = [word(t, size, c) for t, c in row]; tot = sum(i.width for i in ims) - 40 * (len(ims) - 1); x = (W - tot) / 2
        for (t, c), im in zip(row, ims):
            cx = x + im.width / 2; x += im.width - 40; f0 = jit[k] - 6; k += 1; a = (n - f0) / 11
            if a < 0: continue
            y = cy - 420 * out_k
            if k == 1: paste(fr, im, cx, y, sc=1.9 - 0.9 * E("snapSettle", a))
            else: paste(fr, im, cx, y + 50 * (1 - E("softLand", a)), a=min(1, 0.3 + (n - f0) / 5))

def render(n):
    tt = n / FPS; si, s, p, local = src_pos(n); kind, who = s[0], s[1]
    dur = (s[3] - s[2]) / FPS
    if who == "dk":
        img = dk_frame(int(round(p)))
    elif who == "lam":
        if kind == "freeze":
            img = spotlight(lam_img(p, 0), ML, GLOW_L, PUR, local, punch(local, dur), LC, pulse=0.45 * math.sin(local * 7),
                            bgimg=lam_frame(LG + int(local * 14)).astype(np.float32))
        else:
            img = lam_img(p, abs(s[4](tt + 0.5 * F) - s[4](tt - 0.5 * F)) * FPS)
    else:
        if si == 9:     # the ball keeps dropping through the net, slow, with a small push (alive, no card)
            img = ug_mix(min(263.99, p)); z = 1.0 + 0.045 * local / dur
            img = cv2.warpAffine(img, cv2.getRotationMatrix2D((float(BALL[0]), float(BALL[1])), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        else:
            img = ug_img(int(round(p)))
        if kind == "freeze" and si == 6:
            img = spotlight(img, MP, GLOW_P, PUR, local, punch(local, dur), UC, pulse=0.45 * math.sin(local * 7),
                            bgimg=ug_mix(201 + local * 10))
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    if who == "dk":
        if si == 0 and tt < T_REL + 13 * F:
            kinetic(fr, n, [(150, [("I", "white"), ("opened", "white"), ("a", "white")]),
                            (285, [("travel", "yellow"), ("agency.", "white")])], 118, t_exit=T_REL, tt=tt)
    elif who == "lam":
        top_shade(fr)
        if kind == "freeze":
            a = local / (11 * F)   # GATHER pill: same purple pill as Coach's PICK UP (the rhyme), snapSettle, no wobble
            paste(fr, pill("GATHER", "", PUR, YEL), 300, 1150, sc=0.95 * (1.45 - 0.45 * E("snapSettle", a)), a=min(1, 0.3 + a * 2.75))
        elif si == 4 and local < 13 * F:
            q = E("accelExit", local / (13 * F)); paste(fr, pill("GATHER", "", PUR, YEL), 300 - 420 * q, 1150, sc=0.95)
        if tt >= T_BFAST:      # deadpan: calm white, no slam
            rise(fr, "bfast", [[[["Breakfast included.", "white"]], 104]], W / 2, 230, T_BFAST, tt)
    else:
        fi = int(round(p))
        for k, v in T.items():     # his labels, re-animated where he put them: snapSettle from oversize, no wobble
            if si == 9: continue
            ff = 201 if (si == 6 and k.endswith("PICK")) else fi
            if ff not in v: continue
            x, y, w, h = v[ff]; cx, cy = x + w / 2, y + h / 2
            if si == 6:
                z = punch(local, dur); cx, cy = UC[0] + (cx - UC[0]) * z, UC[1] + (cy - UC[1]) * z
            a = (tt - FIRST_T[k]) / (11 * F)
            sc = 1.45 - 0.45 * E("snapSettle", a); al = min(1, 0.3 + max(0, a) * 2.75)
            if k.endswith("DRIB"): paste(fr, pill("DRIBBLE", "", YEL), cx, cy, sc=sc * 0.95, a=al)
            elif k.endswith("PICK"): paste(fr, pill("GATHER", "0 step", PUR, YEL), cx, cy, sc=sc * 0.95, a=al)
            else:
                num = "1" if k.endswith("N1") else "2"; paste(fr, chip(num), cx, cy, sc=sc * 0.8, a=al)
                r_ = (tt - FIRST_T[k]) / 0.5
                if 0 <= r_ < 1:
                    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov); r = E("softLand", r_); fx, fy = cx - 30, cy + 70
                    for sc2 in (1.0, 0.6):
                        rx, ry = (70 + 160 * r) * sc2, (20 + 45 * r) * sc2
                        od.ellipse([fx - rx, fy - ry, fx + rx, fy + ry], outline=WHT + (int(255 * (1 - r_) ** 1.5),), width=int(9 - 5 * r))
                    fr.alpha_composite(ov)
        if fi <= 237 and si != 9:
            # SHIP fix (Kai): no box. Bold outlined type (as 02's "Send him upstairs."), two lines laid exactly over the
            # spot where his old "NBA / 3 4 5 steps" was erased, so the type itself covers any leftover.
            paste(fr, cached("route1", lambda: text_img([["Here's the", "white"]], 128)), W / 2, 392)
            paste(fr, cached("route2", lambda: text_img([["shorter", "yellow"], [" route.", "white"]], 128)), W / 2, 520)
        if si == 9:   # after the make: the punchline, small and calm, low (rim stays clear at the top)
            rise(fr, "nolay", [[[["No layovers.", "white"]], 110]], W / 2, 1420, FZ + 0.12, tt)
    ticket_draw(fr, tt)
    _dx, _dy = cam_shake(tt)
    if _dx or _dy: fr = Image.fromarray(np.roll(np.asarray(fr), (_dy, _dx), axis=(0, 1)))
    rgb = np.asarray(fr.convert("RGB")).astype(np.float32)
    out = rgb[..., ::-1].copy()
    for Tw in (TR, Tc):
        if -WO <= tt - Tw < WI: out = whip_fx(out, tt, Tw)
    return np.clip(out, 0, 255).astype(np.uint8)[..., ::-1]

SR = 44100
def rd(path):
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)
def rms_db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) / 32768 + 1e-9)
def audio(path):
    """Real sound only. ESPN broadcast (booth + arena) for the play, the reaction and the start of the replay;
    Coach's original track under the replay (-12 dB), full on the gather unfreeze; its own phrase breaks fall right
    before the whip, his unfreeze and the make (= silence before the hit). 8-beat splices, 50 ms crossfades."""
    us = f"{V}/coach_st.wav"
    if not os.path.exists(us): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", UGV, "-vn", "-ac", "2", "-ar", str(SR), us], check=True)
    mus = rd(us); esp = rd(f"{V}/dunk_st.wav")
    need = int(round(TOTAL * SR)); out = np.zeros((need, 2), np.float32)
    # ESPN: src 1.00 -> 9.17 ("...That has to be called.") at out 0
    e = esp[int(1.00 * SR): int(7.76 * SR)].copy(); fi_, fo_ = int(0.03 * SR), int(0.06 * SR)   # ends on '...has to be called.'
    e[:fi_] *= np.linspace(0, 1, fi_)[:, None]; e[-fo_:] *= np.linspace(1, 0, fo_)[:, None]
    # music bed: virtual position v = MUS0 + (t - Tc); wraps back 8 beats at 8.70 s
    t_m0 = 6.60; v0 = MUS0 - (Tc - t_m0); sp, jump, xf = 8.70, 8 * B, int(0.05 * SR)
    bed = mus[int(v0 * SR): int(sp * SR)].copy()
    while len(bed) < need - int(t_m0 * SR) + SR:
        b = mus[int((sp - jump) * SR) - xf: int(sp * SR)].copy(); fd = np.linspace(0, 1, xf)[:, None]
        bed[-xf:] = bed[-xf:] * (1 - fd) + b[:xf] * fd; bed = np.concatenate([bed, b[xf:]])
    bed = bed[: need - int(t_m0 * SR)]
    # loudness match: booth+arena to the music's level (speech part), soft limiter
    ge = 10 ** ((rms_db(mus[int(1 * SR): int(8 * SR)]) - 1.5 - rms_db(e)) / 20)
    e = 32768 * 0.97 * np.tanh(e * ge / (32768 * 0.97))
    te = np.arange(len(e)) / SR; gd = np.ones(len(e))      # silence before the hit: -10 dB for 0.3 s, crowd back on the swish
    d0, d1 = 4.60, fr_(177 - DK0); dk_ = 10 ** (-10 / 20)
    m_ = (te >= d0) & (te < d1); gd[m_] = 1 - (1 - dk_) * np.clip((te[m_] - d0) / 0.03, 0, 1)
    e = e * gd[:, None]
    out[: len(e)] += e
    tm = np.arange(len(bed)) / SR + t_m0
    g = np.full(len(bed), 1.0)
    tu = fr_(N3b); te_end = 6.76
    db = np.interp(tm, [t_m0, te_end, te_end + 0.25, tu - 0.32, tu - 0.30, tu - 0.001, tu, 99], [-12, -12, -7, -7, -15, -15, 0, 0])
    g = 10 ** (db / 20)
    fin = tm < t_m0 + 0.25; g[fin] *= (tm[fin] - t_m0) / 0.25
    out[int(t_m0 * SR): int(t_m0 * SR) + len(bed)] += bed * g[:, None]
    fo2 = int(0.03 * SR); out[-fo2:] *= np.linspace(1, 0, fo2)[:, None]
    def wr(pth, x):
        with wave.open(pth, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())
    wr(path, out)   # loudness: integrated -14 LUFS (series standard), soft ceiling
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    gl = 10 ** ((-14.0 - I) / 20); out = 32768 * 0.97 * np.tanh(out * gl / (32768 * 0.97)); wr(path, out); print("LUFS", I, "->", -14)

if __name__ == "__main__":
    print("total", round(TOTAL, 3), "frames", NF, "TR", round(TR, 3), "Tc", round(Tc, 3), "FZ", round(FZ, 3),
          "labels", {k: round(v, 2) for k, v in FIRST_T.items()}, "ball", [int(v) for v in BALL])
    if PREVIEW:
        os.makedirs(f"{S}/ship_work/01v6", exist_ok=True)
        for ts in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            cv2.imwrite(f"{S}/ship_work/01v6/pv_{ts:.2f}.jpg", render(int(round(ts * FPS)))[..., ::-1])
        sys.exit()
    LOWRES = "--low" in sys.argv
    wav = f"{S}/ship_work/01v6/out.wav"; audio(wav); vid = f"{S}/ship_work/01v6/out_v.mp4"
    vf = ["-vf", "scale=540:960"] if LOWRES else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *vf,
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for n in range(NF): enc.stdin.write(render(n).tobytes())
    enc.stdin.close(); enc.wait()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
    print("done", OUT)
