"""HERO M: LaMelo "I opened a travel agency." with the hero formula (2026-12-13).

Base: v2/N2/n2v5_render.py (Kai's KEEP v5, the ink Coach Travel Agency ticket). Copied, never edited in place. Same story,
same booth audio, same Coach part, same lines; the hook is v6's "I opened a travel agency." (Kai's own line).
THE ONE IDEA: the step count IS the trip. Coach Travel Agency issues LaMelo's ticket when the booth calls it (NO WHISTLE slams
on "travel."), then the replay PROVES the itinerary: on every REAL foot plant after the gather a ghost of LaMelo is left on
the court (court-locked) with an inked map pin 1 . 2 (yellow, legal) . 3 . 4 (red, extra), a manga impact on the illegal 3rd
step, a freeze on step 4 where a dotted flight route joins the pins and the ink plane lands on 4 -> "Breakfast included."
Coach: "Here's the shorter route." -> his own GATHER . 1 . 2 become the same pins on one short hop -> swish -> his ticket is
re-issued "TO: Step 2" and stamped NONSTOP. Motif: pin + dotted route + plane (in-flight map, turned into court ink).
Step frames (lamelo_3, 59.94 fps, read frame by frame; the leg with the dark ankle band vs the sleeve leg):
  gather in the air ~F160-177 -> gather step (right, sleeve) F201 -> 1 (left, band) F266 -> 2 (right) F373 -> 3 (left) F449
  -> 4 (right) F504 -> two-foot jump ~F580. = the refs' union's "gathers with his right foot ... four steps after gathering".
Usage: python3 -I lamelo_m_render.py [--still t1,t2,...] [--out path] [--from_t a --to_t b] [--half] [--noaudio]"""
import sys, json, math, subprocess, wave, os, argparse
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, "/path/to/work/scripts", "/path/to/sick-editing/scripts/edits", "/path/to/sick-editing/scripts/vfx"]
import vidkit as vk
from eases import EASES
from composite import impact_bw
from ink_kit import ticks_layer, inked_text, alpha_mul
import floormap as fm
import ug_fix

S = "/path/to/work"; L = f"{S}/lad"; V = f"{S}/v2/N2"; HM = f"{S}/heroM"; WK = f"{HM}/work"
PR = f"{WK}/props"
UGV = f"{S}/coach/anatomy/vids/VIDEO_ID.mp4"
W, H, FPS, LF = 1080, 1920, 30, 60000 / 1001
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, PUR, WHT = (255, 214, 10), (150, 40, 230), (255, 255, 255)
F = 1 / FPS
def E(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def fr_(n): return n / FPS
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ---------------- timeline (all cut points on frames) ----------------
B = 0.3896                       # Coach's track: ~154 bpm
DK0 = 30                         # @dunk src frame 30 = 1.00 s
N1 = 158                         # P1 game speed: dk 30 -> 187
N2 = N1 + 56                     # P2 reaction: dk 244 -> 299 (LaMelo laughing at courtside): the ticket lives here
TR = fr_(N2)                     # whip into the replay (7.13)
N3a = N2 + 14                    # ramp into the gather (lam 128 -> 180)
N3b = N3a + 27                   # GATHER freeze (lam 180), 0.9 s (v5 1.0)
LG = 180                         # gather (ball in both hands, gather foot in the air)
PL = {1: 266, 2: 373, 3: 449, 4: 504}            # REAL foot plants after the gather (first contact)
T_UF = fr_(N3b)
T_P = {1: T_UF + 0.62, 2: T_UF + 1.24, 3: T_UF + 1.80}
HIT_N = 3                                         # manga impact on step 3: 3 held frames
N_HIT = int(round(T_P[3] * FPS)); T_P[3] = fr_(N_HIT)
T_AFTER = fr_(N_HIT + HIT_N)
NP4 = int(round((T_AFTER + 0.48) * FPS)); T_P[4] = fr_(NP4)
N3c = NP4 + 50                                    # step-4 freeze: pin 4, route, plane, "Breakfast included."
Tc = fr_(N3c)                                     # whip to Coach; music re-enters after its own break (src 5.84 s)
MUS0 = 5.84
N4a = N3c + 48
N4b = N4a + 45
N4c = N4b + 66
NFZ = int(round((Tc + 6.214) * FPS))              # ball through the net at F262 lands as the music returns
TOTAL_N = NFZ + 42                                # end: ball drops through the net + the ticket callback (NONSTOP)
FZ = fr_(NFZ); TOTAL = fr_(TOTAL_N); NF = TOTAL_N
WO, WI = 6 * F, 8 * F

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

t3a, t3b = fr_(N2), fr_(N3a)
t4a, t4b, t4c, t4d = Tc, fr_(N4a), fr_(N4b), fr_(N4c)
STEP_A = pchip([T_UF, T_P[1], T_P[2], T_P[3]], [LG / LF, PL[1] / LF, PL[2] / LF, PL[3] / LF], m0=1.25, m1=2.0)
STEP_B = pchip([T_AFTER, T_P[4]], [PL[3] / LF, PL[4] / LF], m0=2.0, m1=1.1)
SEGS = [
    ("play", "dk", 0, N1, lambda t: DK0 + t * FPS),
    ("play", "dk", N1, N2, lambda t: 244 + (t - fr_(N1)) * FPS),
    ("play", "lam", N2, N3a, herm(t3a, t3b, 128 / LF, LG / LF, 2.8, 1.2)),        # ramp ~0.8x -> 35%
    ("freeze", "lam", N3a, N3b, LG / LF),                                          # GATHER freeze (v5)
    ("play", "lam", N3b, N_HIT, STEP_A),                                           # gather -> 1 -> 2 -> 3
    ("impact", "lam", N_HIT, N_HIT + HIT_N, PL[3] / LF),                           # manga impact on the extra step 3
    ("play", "lam", N_HIT + HIT_N, NP4, STEP_B),                                   # 3 -> 4
    ("freeze", "lam", NP4, N3c, PL[4] / LF),                                       # step-4 freeze: the itinerary
    ("play", "ug", N3c, N4a, herm(t4a, t4b, 161, 201, 30, 10.5)),
    ("freeze", "ug", N4a, N4b, 201),
    ("play", "ug", N4b, N4c, herm(t4c, t4d, 201, 237, 12, 20)),
    ("play", "ug", N4c, NFZ, herm(t4d, FZ, 237, 262, 20, 26)),
    ("play", "ug", NFZ, TOTAL_N, lambda t: 262 + 2.0 * (t - FZ) / (TOTAL - FZ)),
]
SI_GFRZ, SI_STA, SI_HIT, SI_STB, SI_P4, SI_UFRZ, SI_END = 3, 4, 5, 6, 7, 9, 12
def src_pos(n):
    tt = n / FPS
    for i, s in enumerate(SEGS):
        if s[2] <= n < s[3] or i == len(SEGS) - 1:
            return i, s, (s[4] if s[0] in ("freeze", "impact") else s[4](tt)), tt - s[2] / FPS

UGF = {n: int(round(src_pos(n)[2])) for n in range(NF) if src_pos(n)[1][1] == "ug"}
T = {k: {int(f): b for f, b in v.items()} for k, v in json.load(open(f"{L}/tracks.json")).items() if k.startswith("R2_")}
FIRST_T = {k: min(n for n, f in UGF.items() if f >= min(v)) / FPS for k, v in T.items()}

# ---------------- (v5, verbatim) sources, masks, type, whips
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
    f = int(max(0, min(264, f))); f_req = f; f = ug_fix.HOLD.get(f, f); im = cv2.imread(f"{L}/src/c{f:04d}.jpg")
    hp, band = f"{V}/hdr/c2/c{f:04d}.png", (0, 640)            # flying-letter outro (F236-240): per-frame erase
    if not os.path.exists(hp): hp, band = f"{V}/hdr/c/c{f:04d}.png", (300, 620)
    if os.path.exists(hp):
        h = cv2.imread(hp); a = np.zeros((H, 1), np.float32); a[band[0]:band[1]] = 1; a = cv2.GaussianBlur(a, (0, 0), 8)[..., None]
        im = (h * a + im * (1 - a)).astype(np.uint8)
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)   # his lime highlight box around the step number
        g = ((hsv[..., 0] >= 30) & (hsv[..., 0] <= 50) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)).astype(np.uint8); g[:300] = 0; g[640:] = 0
        if g.sum() > 30: im = cv2.inpaint(im, cv2.dilate(g, np.ones((9, 9), np.uint8)), 5, cv2.INPAINT_TELEA)
    return ug_fix.fix(im, f, f_req)                            # HERO M: his exploding outro letters F236-F239 (v5 base bug)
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


# =====================================================================================================================
# HERO M layers
# =====================================================================================================================
def pil_load(p, w=None):
    im = Image.open(p).convert("RGBA")
    if w: im = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
    return im
def soft_shadow(im, off=(22, 18), blur=12, op=0.45):
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (30, 30), im.split()[3].point(lambda v: int(v * op)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, off); return sh
def shake_xy(age, amp=10, dur=0.26, fx=38, fy=31):
    if not (0 <= age < dur): return 0.0, 0.0
    d = 1 - age / dur; return amp * math.sin(age * fx) * d, amp * 0.7 * math.sin(age * fy) * d
def shift(img, dx, dy):
    if abs(dx) < 0.3 and abs(dy) < 0.3: return img
    return cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- (1) hook: v6 "I opened a / travel agency." (Kai's own line); leaves at the release
T_REL = fr_(106 - DK0)

# ---------------- (2) the ticket (Kai's KEEP v5 frames) + NO WHISTLE slams on the booth's "That's a travel." (ends 5.42)
TKW = 680
TK_BLANK = pil_load(f"{PR}/ticket_blank.png", TKW)
TK_STEP2 = pil_load(f"{PR}/ticket_step2.png", TKW)
_k = TKW / 1395
STAMP_NW = pil_load(f"{PR}/stamp_no_whistle.png", int(Image.open(f"{PR}/stamp_no_whistle.png").width * _k))
NW_XY = (int(701 * _k), int(210 * _k))                     # where the stamp was printed (ticket px at TKW)
TK_IN = fr_(N1) - 0.30; TK_OUT = TR - 0.43                 # v5 = the boarding pass's t_in / t_out
T_NW = 5.40                                                # the booth: "...that's a TRAVEL." (cause from the audio)
TK_CX, TK_CY = W - 40 - TKW / 2, 320 + TK_BLANK.height / 2
def ticket_img(base, stamp=None, stamp_k=0.0, stamp2=None, s2_k=0.0):
    im = base.copy()
    if stamp is not None and stamp_k > 0:
        sc = 1.0 + 0.55 * (1 - E("crashIn", stamp_k)); s = stamp.resize((int(stamp.width * sc), int(stamp.height * sc)), Image.LANCZOS)
        cx, cy = NW_XY[0] + stamp.width / 2, NW_XY[1] + stamp.height / 2
        im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
    if stamp2 is not None and s2_k > 0:
        sc = 1.0 + 0.6 * (1 - E("crashIn", s2_k)); s = stamp2.resize((int(stamp2.width * sc), int(stamp2.height * sc)), Image.LANCZOS)
        pad = Image.new("RGBA", (im.width + 200, im.height + 200), (0, 0, 0, 0)); pad.alpha_composite(im, (100, 100))
        pad.alpha_composite(s, (int(100 + im.width * 0.71 - s.width / 2), int(100 + im.height * 0.50 - s.height / 2))); im = pad
    return soft_shadow(im)
def ticket_draw(fr, tt):
    if not (TK_IN <= tt < TK_OUT + 13 * F): return (0, 0)
    a = tt - TK_IN; p = E("softLand", min(1.0, a / (12 * F)))
    x = TK_CX + (W - TK_CX + TKW * 0.7) * (1 - p); y = TK_CY; rot = -3.0 - 7.0 * (1 - p)
    if a > 12 * F:
        h = a - 12 * F; y += 6 * math.sin(h * 2 * math.pi * 0.8); rot += 1.2 * math.sin(h * 2 * math.pi * 0.55)
    k = tt - T_NW
    sk = clamp((tt - (T_NW - 3 * F)) / (3 * F))
    if 0 <= k < 0.22: d = 1 - k / 0.22; y += 12 * d; rot += 2.5 * math.sin(k * 60) * d       # the ticket jolts under the stamp
    ex = (tt - TK_OUT) / (13 * F)
    if ex > 0: x += E("accelExit", min(1.0, ex)) * (TKW * 1.4)
    im = ticket_img(TK_BLANK, STAMP_NW, sk).rotate(rot, resample=Image.BICUBIC, expand=True)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    return shake_xy(k, 7, 0.22) if ex <= 0 else (0, 0)

# ---------------- (3) the itinerary: ghosts on the real plants + inked map pins + the flight route + the plane
def sam_mask(f):
    m = cv2.resize(cv2.imread(f"{WK}/sam{f}/mask_00001.png", 0), (W, H)).astype(np.float32) / 255
    return m
def with_ball(f, m):
    """SAM keeps the ball half out: add the orange ball blob that touches the player's mask."""
    im = cv2.imread(f"{V}/lam/full/{f:04d}.jpg"); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    b = ((hsv[..., 0] <= 22) & (hsv[..., 1] > 90) & (hsv[..., 2] > 60)).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(b); near = cv2.dilate((m > 0.5).astype(np.uint8), np.ones((31, 31), np.uint8))
    for i in range(1, n_):
        if 2500 < st[i, 4] < 60000 and (near[lab == i] > 0).mean() > 0.2:
            m = np.maximum(m, cv2.GaussianBlur((lab == i).astype(np.float32), (0, 0), 1.2))
    return m
def ink_edge(m, px=7, seed=1):
    from ink_kit import wobble_mask
    b = (cv2.GaussianBlur(m, (0, 0), 1.5) > 0.5).astype(np.float32)
    b = (wobble_mask(b, 2.0, seed) > 0.5).astype(np.uint8)
    e = cv2.morphologyEx(b, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px, px))).astype(np.float32)
    return cv2.GaussianBlur(e, (0, 0), 0.8)
CREAM_BGR = np.array([214, 238, 252], np.float32)
class Ghost:
    """LaMelo's REAL frame at a plant, masked (SAM 2), washed cream, inked outline; lives on the court (floor homography)."""
    def __init__(s, k, edge_bgr, alpha=0.62):
        s.k = k; m = with_ball(k, sam_mask(k)); img = cv2.imread(f"{V}/lam/full/{k:04d}.jpg").astype(np.float32)
        g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
        tint = g * 0.52 + CREAM_BGR * 0.48
        e = ink_edge(m, 7, seed=k)
        s.rgb = tint * (1 - e[..., None]) + np.array(edge_bgr, np.float32) * e[..., None]
        s.a = np.clip(m * alpha + e, 0, 1)
        ys, xs = np.where(m > 0.5); top = ys.min(); s.head = (float(np.median(xs[ys < top + 40])), float(top))
        s.foot = (float(np.median(xs[ys > ys.max() - 30])), float(ys.max()))
        s.x0, s.y0, s.x1, s.y1 = max(0, xs.min() - 12), max(0, ys.min() - 12), min(W, xs.max() + 12), min(H, ys.max() + 12)
        s.crop_rgb = np.ascontiguousarray(s.rgb[s.y0:s.y1, s.x0:s.x1]); s.crop_a = np.ascontiguousarray(s.a[s.y0:s.y1, s.x0:s.x1])
    def warp(s, t_idx):
        M = fm.M(s.k, t_idx) @ np.array([[1, 0, s.x0], [0, 1, s.y0], [0, 0, 1]], float)
        rgb = cv2.warpPerspective(s.crop_rgb, M, (W, H), flags=cv2.INTER_LINEAR)
        a = cv2.warpPerspective(s.crop_a, M, (W, H), flags=cv2.INTER_LINEAR)
        return rgb, a
GHOSTS = {1: Ghost(PL[1], (24, 20, 22)), 2: Ghost(PL[2], (24, 20, 22)), 3: Ghost(PL[3], (36, 30, 225))}   # 3 = red ink: the extra step
M504 = with_ball(PL[4], sam_mask(PL[4])); _ys, _xs = np.where(M504 > 0.5)
HEAD4 = (float(np.median(_xs[_ys < _ys.min() + 40])), float(_ys.min()))
@lru_cache(maxsize=4)
def live_mask(idx):
    if idx == PL[4]: return M504
    p = f"{WK}/pose/m_{idx:04d}.png"
    if not os.path.exists(p): return None
    m = cv2.imread(p, 0).astype(np.float32) / 255
    return cv2.GaussianBlur(np.clip((m - 0.25) / 0.5, 0, 1), (0, 0), 1.2)
def ghost_alpha(i, tt):
    """born on the plant (hidden behind the live player at first), full by +0.12 s; leaves with the whip to Coach"""
    return clamp((tt - T_P[i]) / 0.12)
def composite_ghosts(img, idx, tt, live=None):
    """ghosts BEHIND the live LaMelo (his own mask on top)."""
    base = img; out = img.copy(); any_ = False
    for i in (1, 2, 3):
        g = GHOSTS[i]
        if idx < g.k or tt < T_P[i]: continue
        a0 = ghost_alpha(i, tt)
        if a0 <= 0: continue
        rgb, a = g.warp(idx); a = a[..., None] * a0
        out = out * (1 - a) + rgb * a; any_ = True
    if not any_: return img
    lv = live_mask(idx) if live is None else live
    if lv is not None: lv = lv[..., None]; out = out * (1 - lv) + base * lv
    return out
def birth_flash(img, idx, tt):
    """the moment a ghost is born: a cream ink outline pops off the live silhouette (0.16 s) - evidence of the plant"""
    for i in (1, 2, 3, 4):
        age = tt - T_P[i]
        if not (0 <= age < 0.16): continue
        lv = live_mask(idx)
        if lv is None: continue
        r = int(9 + 26 * E("softLand", age / 0.16))
        b = (lv > 0.5).astype(np.uint8)
        ring = cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) - cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r - 13, 2 * r - 13)))
        ring = cv2.GaussianBlur(ring.astype(np.float32), (0, 0), 1.2)[..., None] * (1 - age / 0.16) * 0.95
        col = CREAM_BGR if i < 3 else np.array([60, 60, 240], np.float32)
        img = img * (1 - ring) + col * ring
    return img

PIN_W = {1: 168, 2: 168, 3: 184, 4: 192}
PINS = {i: pil_load(f"{PR}/pin_{i}.png", PIN_W[i]) for i in (1, 2, 3, 4)}
PLANE = pil_load(f"{PR}/plane.png", 150)
def pin_anchor(i, idx):
    """screen point the pin's TIP stands on: just above the ghost's head (court-locked through the floor homography)"""
    if i == 4: hx, hy, k = HEAD4[0], HEAD4[1], PL[4]
    else: g = GHOSTS[i]; hx, hy, k = g.head[0], g.head[1], g.k
    x, y = fm.pt(k, idx, (hx, hy)); return x + PIN_DX[i], y - 28
PIN_DX = {1: 0, 2: 10, 3: 45, 4: -60}          # 3 and 4 stand ~150 px apart: spread their pins so both numbers read
def draw_pin(fr, i, x, y, age, a=1.0):
    """drop in from above (gravity), squash on landing, ink ticks; a small float after"""
    if age < 0: return
    im = PINS[i]; drop = 0.13
    if age < drop: u = age / drop; dy = -300 * (1 - u * u); sx = sy = 1.0
    else:
        dy = 0.0; v = age - drop
        sq = math.sin(clamp(v / 0.10) * math.pi) if v < 0.10 else 0.0
        sx, sy = 1 + 0.14 * sq, 1 - 0.16 * sq
        if v > 0.10: dy = -4 * math.sin((v - 0.10) * 3.2)
    if age >= drop and age < drop + 0.20:
        ph = (age - drop) / 0.20
        tk = ticks_layer((int(im.width * 2.1), int(im.width * 2.1)), n=9, r0=0.55, r1=0.95, width=16, seed=i, phase=E("softLand", ph / 0.5))
        tk = alpha_mul(tk, 1 - clamp((ph - 0.5) / 0.5) * 1.0)
        fr.alpha_composite(tk, (int(x - tk.width / 2), int(y - im.height * 0.55 - tk.height / 2)))
    w, h = max(1, int(im.width * sx)), max(1, int(im.height * sy))
    p = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im
    if a < 1: p = alpha_mul(p, a)
    fr.alpha_composite(p, (int(x - w / 2), int(y + dy - h)))

def bez(p0, p1, lift=110, n=40):
    c = ((p0[0] + p1[0]) / 2, min(p0[1], p1[1]) - lift)
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(c) + t ** 2 * np.array(p1)
def route_path(pts, lift=110):
    segs = [bez(a, b, lift) for a, b in zip(pts, pts[1:])]
    P = np.vstack([segs[0]] + [s[1:] for s in segs[1:]]) if segs else np.zeros((0, 2))
    if len(P) < 2: return P, np.zeros(len(P))
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); return P, L
def draw_route(fr, P, Lc, frac, dash=26, gap=20, width=11):
    """inked dotted flight route: cream dashes with a black ink edge, drawn on from the start (frac 0..1)"""
    if len(P) < 2 or frac <= 0: return
    tot = Lc[-1] * frac; lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    s = 0.0; segs = []
    while s < tot:
        e = min(s + dash, tot); i0, i1 = np.searchsorted(Lc, s), np.searchsorted(Lc, e)
        pts = [tuple(np.interp(v, Lc, P[:, j]) for j in (0, 1)) for v in np.linspace(s, e, max(2, i1 - i0 + 2))]
        segs.append(pts); s += dash + gap
    for pts in segs: d.line(pts, fill=(18, 14, 20, 255), width=width + 8, joint="curve")
    for pts in segs: d.line(pts, fill=(255, 244, 220, 255), width=width, joint="curve")
    sh = lay.split()[3].point(lambda v: int(v * 0.35)).filter(ImageFilter.GaussianBlur(5))
    shl = Image.new("RGBA", fr.size, (0, 0, 0, 0)); shl.paste(Image.new("RGBA", fr.size, (0, 0, 0, 255)), (6, 9), sh)
    fr.alpha_composite(shl); fr.alpha_composite(lay)
def draw_plane(fr, P, Lc, frac, scale=1.0, a=1.0):
    if len(P) < 2: return
    s = Lc[-1] * clamp(frac); x = np.interp(s, Lc, P[:, 0]); y = np.interp(s, Lc, P[:, 1])
    s2 = min(Lc[-1], s + 8); s1 = max(0, s - 8)
    dx = np.interp(s2, Lc, P[:, 0]) - np.interp(s1, Lc, P[:, 0]); dy = np.interp(s2, Lc, P[:, 1]) - np.interp(s1, Lc, P[:, 1])
    ang = -math.degrees(math.atan2(dy, dx)) if (abs(dx) + abs(dy)) > 1e-3 else 180
    im = PLANE if scale == 1 else PLANE.resize((int(PLANE.width * scale), int(PLANE.height * scale)), Image.LANCZOS)
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if a < 1: im = alpha_mul(im, a)
    fr.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

# step-4 freeze choreography (chained, one new thing at a time)
T_ROUTE = T_P[4] + 0.14; ROUTE_D = 0.36
T_PLANE = T_P[4] + 0.30; PLANE_D = 0.62
T_BFAST = T_P[4] + 0.92
IMPACT_C = None
def p4_zoom(local):        # the freeze: a one-frame snap to 1.06, settle, slow creep (never a dead frame)
    return 1.0 + 0.045 * (1 - E("softLand", local / (10 * F))) + 0.03 * local / (fr_(N3c - NP4))
Z4C = (330.0, 1500.0)
def zpt(p, z, c=Z4C): return (c[0] + (p[0] - c[0]) * z, c[1] + (p[1] - c[1]) * z)
def zoom_img(img, z, c=Z4C):
    if abs(z - 1) < 1e-4: return img
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- (4) Coach: his own GATHER . 1 . 2 become the same pins on ONE short hop; the swish -> NONSTOP ticket
UPIN = {1: pil_load(f"{PR}/pin_1.png", 140), 2: pil_load(f"{PR}/pin_2.png", 140)}
def _head_off(im):
    a = np.asarray(im.split()[3]) > 128; wid = a.sum(1); yh = int(np.argmax(wid[: int(len(wid) * 0.6)]))
    return im.height - yh                                       # tip-to-head-centre distance: tip y = label centre + this
UHEAD = {i: _head_off(UPIN[i]) for i in (1, 2)}
STAMP_NS = pil_load(f"{PR}/stamp_nonstop.png", 300)
T_TK2 = FZ + 0.10; T_NS = FZ + 0.52
TK2_CX, TK2_CY = W / 2 + 10, 1490

def pin_top(i, x, y, pins=PINS): return (x, y - pins[i].height * 0.80)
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

def lam_layers(img, idx, tt, kind, si, local):
    """ghosts + birth flashes on the lam picture (BGR float) -> PIL RGBA frame with pins / route / plane, zoom applied."""
    live = M504 if (kind == "freeze" and si == SI_P4) else None
    img = composite_ghosts(img, idx, tt, live)
    if kind != "freeze": img = birth_flash(img, idx, tt)
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    top_shade(fr)
    pts = {}
    for i in (1, 2, 3, 4):
        if tt < T_P[i] or idx < PL[i]: continue
        x, y = pin_anchor(i, idx); pts[i] = (x, y)
    if kind == "freeze" and si == SI_P4 and tt >= T_ROUTE:
        tops = []
        if 1 in pts: tops.append(pin_top(1, *pts[1]))
        for i in (2, 3, 4): tops.append(pin_top(i, *pts[i]))
        P, Lc = route_path(tops[:-1] + [(tops[-1][0], tops[-1][1] - 40)], lift=55)
        draw_route(fr, P, Lc, E("glide", (tt - T_ROUTE) / ROUTE_D))
    for i in sorted(pts):
        x, y = pts[i]
        if x < -120 or x > W + 120: continue
        draw_pin(fr, i, x, y, tt - T_P[i])
    if kind == "freeze" and si == SI_P4 and tt >= T_PLANE:
        q = E("softInOut", (tt - T_PLANE) / PLANE_D)
        tops = ([pin_top(1, *pts[1])] if 1 in pts else []) + [pin_top(i, *pts[i]) for i in (2, 3, 4)]
        P, Lc = route_path(tops[:-1] + [(tops[-1][0], tops[-1][1] - 40)], lift=55)
        land = clamp((tt - T_PLANE - PLANE_D) / 0.12)
        draw_plane(fr, P, Lc, q, scale=0.95 - 0.15 * land)
    if kind == "freeze" and si == SI_P4:
        z = p4_zoom(local); arr = np.asarray(fr.convert("RGB"))[..., ::-1].astype(np.float32)
        arr = zoom_img(arr, z); fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    return fr

def render(n):
    tt = n / FPS; si, s, p, local = src_pos(n); kind, who = s[0], s[1]
    dur = (s[3] - s[2]) / FPS
    shake = (0.0, 0.0)
    if who == "dk":
        img = dk_frame(int(round(p)))
        fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    elif who == "lam":
        if kind == "freeze" and si == SI_GFRZ:      # GATHER freeze (v5, unchanged)
            img = spotlight(lam_img(p, 0), ML, GLOW_L, PUR, local, punch(local, dur), LC, pulse=0.45 * math.sin(local * 7),
                            bgimg=lam_frame(LG + int(local * 14)).astype(np.float32))
            fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA"); top_shade(fr)
        elif kind == "impact":                       # 3 held B/W frames on the extra step's contact (the itinerary so far stays)
            idx = PL[3]; img = lam_frame(idx).astype(np.float32)
            frm = lam_layers(img, idx, tt, "play", si, local)
            ph = int(round(local * FPS))
            rgb = np.asarray(frm.convert("RGB")).astype(np.float32)
            rgb = impact_bw(rgb, phase=0 if ph == 0 else 1, center=IMPACT_PT, seed=5 + ph)
            if ph > 0: rgb = zoom_img(rgb[..., ::-1], 1.03 + 0.02 * ph, IMPACT_PT)[..., ::-1]
            fr = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
        else:
            if kind == "freeze": idx = PL[4]; img = lam_frame(idx).astype(np.float32)
            else:
                sp = abs(s[4](tt + 0.5 * F) - s[4](tt - 0.5 * F)) * FPS; img = lam_img(p, sp); idx = int(round(p * LF))
            fr = lam_layers(img, idx, tt, kind, si, local)
            if si == SI_STB: shake = shake_xy(tt - T_AFTER, 12, 0.30)
            if kind == "freeze": shake = shake_xy(local - 0.13, 9, 0.24, 44, 35)      # on pin 4's landing
    else:
        if si == SI_END:
            img = ug_mix(min(263.99, p)); z = 1.0 + 0.045 * local / dur
            img = cv2.warpAffine(img, cv2.getRotationMatrix2D((float(BALL[0]), float(BALL[1])), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        else:
            img = ug_img(int(round(p)))
        if kind == "freeze" and si == SI_UFRZ:
            img = spotlight(img, MP, GLOW_P, PUR, local, punch(local, dur), UC, pulse=0.45 * math.sin(local * 7), bgimg=ug_mix(201 + local * 10))
        fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    if who == "dk":
        if si == 0 and tt < T_REL + 13 * F:
            kinetic(fr, n, [(150, [("I", "white"), ("opened", "white"), ("a", "white")]),
                            (285, [("travel", "yellow"), ("agency.", "white")])], 118, t_exit=T_REL, tt=tt)
    elif who == "lam":
        if kind == "freeze" and si == SI_GFRZ:
            a = local / (11 * F)
            paste(fr, pill("GATHER", "", PUR, YEL), 300, 1150, sc=0.95 * (1.45 - 0.45 * E("snapSettle", a)), a=min(1, 0.3 + a * 2.75))
        elif si == SI_STA and local < 13 * F:
            q = E("accelExit", local / (13 * F)); paste(fr, pill("GATHER", "", PUR, YEL), 300 - 420 * q, 1150, sc=0.95)
        if tt >= T_BFAST:      # deadpan: calm white, no slam
            rise(fr, "bfast", [[[["Breakfast included.", "white"]], 100]], W / 2, 108, T_BFAST, tt)
    else:
        fi = int(round(p)); ups = {}
        for k, v in T.items():
            if si == SI_END: continue
            ff = 201 if (si == SI_UFRZ and k.endswith("PICK")) else fi
            if ff not in v: continue
            x, y, w, h = v[ff]; cx, cy = x + w / 2, y + h / 2
            if si == SI_UFRZ:
                z = punch(local, dur); cx, cy = UC[0] + (cx - UC[0]) * z, UC[1] + (cy - UC[1]) * z
            a = (tt - FIRST_T[k]) / (11 * F)
            sc = 1.45 - 0.45 * E("snapSettle", a); al = min(1, 0.3 + max(0, a) * 2.75)
            if k.endswith("DRIB"): paste(fr, pill("DRIBBLE", "", YEL), cx, cy, sc=sc * 0.95, a=al)
            elif k.endswith("PICK"): paste(fr, pill("GATHER", "0 step", PUR, YEL), cx, cy, sc=sc * 0.95, a=al)
            else:
                i = 1 if k.endswith("N1") else 2; ups[i] = (cx, cy + UHEAD[i], tt - FIRST_T[k])
        n1, n2 = T["R2_N1"], T["R2_N2"]; l1 = max(n1)
        if 2 in ups and 1 not in ups and fi > l1 and fi in n2 and l1 in n2:      # pin 1 stays on its floor spot (moves with label 2)
            x1, y1, w1, h1 = n1[l1]; x2a, y2a = n2[l1][0], n2[l1][1]; x2b, y2b = n2[fi][0], n2[fi][1]
            ups[1] = (x1 + w1 / 2 + (x2b - x2a), y1 + h1 / 2 + UHEAD[1] + (y2b - y2a), tt - FIRST_T["R2_N1"])
        if 1 in ups and 2 in ups:          # ONE short hop: the same dotted route, 1 -> 2, and the plane makes it
            t1, t2 = pin_top(1, ups[1][0], ups[1][1], UPIN), pin_top(2, ups[2][0], ups[2][1], UPIN)
            P, Lc = route_path([t1, t2], lift=90)
            draw_route(fr, P, Lc, E("glide", (ups[2][2] - 0.06) / 0.18))
            q = E("softInOut", (ups[2][2] - 0.12) / 0.30)
            if ups[2][2] >= 0.12: draw_plane(fr, P, Lc, q, scale=0.8)
        for i in sorted(ups):
            cx, cy, age = ups[i]
            im = UPIN[i]; sc = 1.0 + 0.5 * (1 - E("snapSettle", age / (11 * F))) if age >= 0 else 0
            if age >= 0:
                pi = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS) if abs(sc - 1) > 0.01 else im
                fr.alpha_composite(pi, (int(cx - pi.width / 2), int(cy - pi.height)))
        if fi <= 237 and si != SI_END:
            paste(fr, cached("route1", lambda: text_img([["Here's the", "white"]], 128)), W / 2, 392)
            paste(fr, cached("route2", lambda: text_img([["shorter", "yellow"], [" route.", "white"]], 128)), W / 2, 520)
        if si == SI_END and tt >= T_TK2:           # callback: Coach's ticket, re-issued, then NONSTOP slams on it
            a = tt - T_TK2; pq = E("softLand", min(1.0, a / (12 * F)))
            sk = clamp((tt - (T_NS - 3 * F)) / (3 * F))
            im = ticket_img(TK_STEP2, stamp2=STAMP_NS, s2_k=sk)
            y = TK2_CY + 700 * (1 - pq); rot = 3.0 - 6.0 * (1 - pq)
            k2 = tt - T_NS
            if 0 <= k2 < 0.22: dd = 1 - k2 / 0.22; y += 12 * dd; rot += 2.5 * math.sin(k2 * 60) * dd
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
            fr.alpha_composite(im, (int(TK2_CX - im.width / 2), int(y - im.height / 2)))
            sh2 = shake_xy(k2, 8, 0.24)
            if sh2 != (0.0, 0.0): shake = sh2
    sh1 = ticket_draw(fr, tt)
    if sh1 != (0, 0): shake = sh1
    rgb = np.asarray(fr.convert("RGB")).astype(np.float32)
    out = rgb[..., ::-1].copy()
    if shake != (0.0, 0.0): out = shift(out, *shake)
    for Tw in (TR, Tc):
        if -WO <= tt - Tw < WI: out = whip_fx(out, tt, Tw)
    return np.clip(out, 0, 255).astype(np.uint8)[..., ::-1]

# ---------------- audio (v5; the music entry moves only if the longer replay needs it)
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
    t_m0 = max(6.60, Tc - MUS0 + 0.05); v0 = MUS0 - (Tc - t_m0); sp, jump, xf = 8.70, 8 * B, int(0.05 * SR)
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


IMPACT_PT = (95.0, 1640.0)        # the band foot's contact on the extra step 3 (F449): speed lines converge here

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{WK}/lm.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--sheet", default=f"{HM}/chk/stills.jpg")
    ap.add_argument("--noaudio", action="store_true"); ap.add_argument("--tw", type=int, default=360)
    A = ap.parse_args()
    TIMES = dict(TR=TR, T_UF=T_UF, T_P1=T_P[1], T_P2=T_P[2], T_P3=T_P[3], T_P4=T_P[4], T_ROUTE=T_ROUTE, T_PLANE=T_PLANE,
                 T_BFAST=T_BFAST, Tc=Tc, FZ=FZ, T_TK2=T_TK2, T_NS=T_NS, TOTAL=TOTAL, T_NW=T_NW, TK_IN=TK_IN, TK_OUT=TK_OUT,
                 **{f"FIRST_{k}": v for k, v in FIRST_T.items()})
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()), flush=True)
    if A.still:
        ims = []; tw = A.tw; th = int(tw * 16 / 9)
        for t in [float(x) for x in A.still.split(",")]:
            im = Image.fromarray(render(int(round(t * FPS)))).resize((tw, th))
            ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (tw * cols, th * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * tw, (i // cols) * th))
        S_.save(A.sheet); sys.exit()
    wav = f"{WK}/lm_audio.wav"
    if not A.noaudio: audio(wav)
    json.dump(TIMES, open(f"{WK}/times.json", "w"), indent=1)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not A.noaudio: cmd += ["-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav]
    cmd += ["-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p"]
    if not A.noaudio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", A.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        pr.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    pr.stdin.close(); pr.wait(); print("done", A.out)
