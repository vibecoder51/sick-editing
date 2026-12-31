"""HERO L -- LeBron "pay me" with the Harden-B formula (2026-12-13). Base: ship_work/04v4/n7v4_render.py (copied, never edited
in place; see v4_base_copy.py). SAME story, lines, cuts and audio clock as v4 (Kai: KEEP, "make it PROPERLY"):
  LeBron's fadeaway over Murray, real speed + the real booth call -> ball to the rim -> swish ("Yes, sir!") -> replay ramp +
  yellow glow -> freeze ("Long live the King!") -> whip -> Coach in his own voice: high elbow / open hand / time your release ->
  his release over a defender (same glow) -> his swish -> STILL UNPAID.
ONE UNIVERSE: Professor Coach's unpaid tuition. The loved ink tip jar "LEBRON, PAY ME!" is the actor; every beat is caused by a
real frame or a real word, chained (never stacked):
  rim enters the shot -> the jar rises UNDER LeBron's net | swish f386 -> the jar hops, rattles, an ink dust puff, "+$0"
  (the game's floating reward text, as an ink joke object) | replay release f318 -> MANGA IMPACT (3 held B/W frames) -> ink focus
  lines BEHIND LeBron (his SAM 2 mask) -> glow freeze | jar slides in (v4 frames) -> TUITION tag | "King!" -> the jar shakes,
  begging, dust | Coach's release F320 -> the SAME impact + focus lines behind HIM (rhyme = the receipt) | his swish -> the jar
  under his net hops, "+$0" -> STILL UNPAID stamp.  No moth (killed), no creatures.
  python3 -I lebron_l_render.py --plan | --still t1,t2,... [--sheet out.jpg] | --out OUT.mp4 [--from_t a --to_t b]
"""
import sys, os, json, math, subprocess, wave, functools, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, R, R + "/edits", R + "/vfx"]
import vidkit as vk
from eases import softLand, snapSettle, glide, whip, accelExit, gentleIn, softInOut, popOver, crashIn, cruise
from composite import impact_bw
from ink_kit import inked_text, ink_compose, ink_tag, ticks_layer, YEL as IYEL, CREAM, INK, RED as IRED, BANGERS, ANTON

SP = "/path/to/work"
SW = f"{SP}/sonnet/N7/work"; V3 = f"{SP}/v3/N7"; WK = f"{V3}/work"; HL = f"{SP}/heroL"; OD = f"{HL}/work"
W, H, FPS = 1080, 1920, 30
YEL, NAVY = (255, 214, 10), (10, 16, 36)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
ZB = 2.06                                 # BR punch-in: window = src y 0..932 (BR's red caption outline starts ~y 955)
BR_YMAX = 944
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ------------------------------------------------------------------ timeline (v4 clock; only the swish segment slows, the replay starts 10 f later)
S0 = 3.50                                 # Coach track starts here (gap after "...follow-through bruh."; "Instead" 3.56)
def ugsrc(s): return s - S0
SEGS = [("br", 245, 318, 1.0),            # 0 real speed: backdown, spin, fadeaway over Murray (release f318)
        ("br", 318, 378, 1.8),            # 1 camera follows the ball up to the rim (v4 speed)
        ("brS", 378, 390, 1.8, 0.7),      # 2 NEW: ramp 1.8 -> 0.7 through the swish (net f386), so the jar's reaction reads
        ("br", 390, 410, 0.7),            # 3 net settles (the jar: rattle, dust, "+$0")
        ("brR", 296, 318, 1.0, 0.3),      # 4 replay: ramp 100% -> 30% into the release, glow builds (v4: from f282; same end frame)
        ("brF", 318, 2.85),               # 5 IMPACT (3 held frames) + freeze + jar  (v4: 2.93; U0 stays 8.79)
        ("ug", 136, 156, None),           # 6 A  "Instead use your HIGH ELBOW"
        ("cl", 194, 214, None),           # 7 B  "...make sure your hand stays OPEN"
        ("ugR", 310, 320, 1.0, 0.35),     # 8 C  "Most importantly," ramp into his release over the defender
        ("ugF", 320, None),               # 9 C  IMPACT + freeze (same glow as LeBron)  "...time your release."
        ("ug", 150, 180, 0.6),            # 10 D "And that's how you will" -> ball through the net
        ("ugE", 180, 1.45)]               # 11 E end hold: ball under the net, the jar, STILL UNPAID (v4: 1.10)
A_D = ugsrc(5.26); B_D = ugsrc(7.10) - A_D
C_D = ugsrc(9.10) - ugsrc(7.10)
def ramp_d(f0, f1, v0, v1): return (f1 - f0) / (FPS * (v0 + v1) / 2)
CR_D = ramp_d(310, 320, 1.0, 0.35)
SEGS[6] = ("ug", 136, 156, 20 / 30 / A_D)
SEGS[7] = ("cl", 194, 214, 20 / 30 / B_D)
SEGS[9] = ("ugF", 320, C_D - CR_D)
RAMPS = ("brR", "ugR", "brS"); HOLDS = ("brF", "ugF", "ugE")
def seg_dur(s):
    if s[0] in HOLDS: return s[2]
    if s[0] in RAMPS: return ramp_d(s[1], s[2], s[3], s[4])
    return (s[2] - s[1]) / FPS / s[3]
segT = []; t = 0.0
for s_ in SEGS:
    d = seg_dur(s_); segT.append((t, t + d)); t += d
TOTAL = t
U0 = segT[6][0]                            # cut to Coach (whip)
T_FRZ = segT[5][0]
IMP_N = 3                                  # manga impact: 3 held B/W frames (hit-stop inside the freeze; nothing after it moves)

def frame_at(tt):
    for i, (s, (a, b)) in enumerate(zip(SEGS, segT)):
        if a <= tt < b or i == len(SEGS) - 1:
            u = tt - a
            if s[0] in HOLDS: return i, float(s[1]), u
            if s[0] in RAMPS:
                D = b - a
                return i, s[1] + FPS * (s[3] * u + (s[4] - s[3]) * u * u / (2 * D)), u
            return i, s[1] + u * FPS * s[3], u
def t_of(seg_i, f):
    """timeline second where segment seg_i shows source frame f"""
    a, b = segT[seg_i]; lo, hi = a, b
    for _ in range(50):
        m = (lo + hi) / 2
        _, fp, _ = frame_at(m)
        lo, hi = (m, hi) if fp < f else (lo, m)
    return hi
T_NET = t_of(2, 386)                       # LeBron's swish (net f386)
T_RIMIN = t_of(1, 352)                     # the rim has settled into the shot (track reliable from f350)
T_UNET = t_of(10, 177)                     # Coach's ball through the rim
T_UJAR = t_of(10, 173)                     # after his arm comes down: the jar never covers him

# ------------------------------------------------------------------ sources
@functools.lru_cache(maxsize=24)
def load(kind, f):
    if kind == "br": p = f"{SW}/br/{f:04d}.jpg"
    else:
        p = f"{SW}/ugc2/c{f:04d}.jpg"
        if not os.path.exists(p): p = f"{SW}/ugc/c{f:04d}.jpg"
        if not os.path.exists(p): p = f"{SW}/ug/{f:04d}.jpg"
    return cv2.imread(p).astype(np.float32)
_flow = {}; DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flows(kind, f):
    key = (kind, f)
    if key not in _flow:
        a = cv2.cvtColor(load(kind, f).astype(np.uint8), cv2.COLOR_BGR2GRAY); b = cv2.cvtColor(load(kind, f + 1).astype(np.uint8), cv2.COLOR_BGR2GRAY)
        a2, b2 = cv2.resize(a, None, fx=.5, fy=.5), cv2.resize(b, None, fx=.5, fy=.5)
        f01 = cv2.resize(DIS.calc(a2, b2, None), (a.shape[1], a.shape[0])) * 2
        f10 = cv2.resize(DIS.calc(b2, a2, None), (a.shape[1], a.shape[0])) * 2
        _flow[key] = (f01, f10)
        if len(_flow) > 4: _flow.pop(next(iter(_flow)))
    return _flow[key]
def src(kind, fpos, interp=False):
    """slow-mo frames: optical-flow interpolation (Harden B's), never a double-exposure cross-fade"""
    f0 = int(math.floor(fpos + 1e-6)); x = fpos - f0
    if x < 0.08: return load(kind, f0)
    if x > 0.92: return load(kind, f0 + 1)
    if not interp: return load(kind, f0) if x < 0.5 else load(kind, f0 + 1)
    I0, I1 = load(kind, f0), load(kind, f0 + 1); f01, f10 = flows(kind, f0)
    ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    h, w = I0.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x

def warp(img, cx, cy, Z, border=cv2.BORDER_REFLECT, interp=cv2.INTER_CUBIC):
    M = np.float32([[Z, 0, W / 2 - cx * Z], [0, Z, H / 2 - cy * Z]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=border), M
def clampcam(cx, cy, Z, sw, sh):
    hx, hy = W / 2 / Z, H / 2 / Z
    return min(max(cx, hx), sw - hx), min(max(cy, hy), sh - hy)
def sharpen(img, amt=0.55, sig=1.6):
    return cv2.addWeighted(img, 1 + amt, cv2.GaussianBlur(img, (0, 0), sig), -amt, 0)
def mp(M, x, y): return float(M[0, 0] * x + M[0, 2]), float(M[1, 1] * y + M[1, 2])

CX = [(245, 470), (256, 450), (270, 470), (280, 560), (290, 640), (300, 790), (310, 780), (318, 650), (326, 520),
      (332, 470), (338, 500), (344, 300), (350, 285), (356, 320), (374, 380), (386, 420), (404, 430)]
def br_cx(f): return float(np.interp(f, [p[0] for p in CX], [p[1] for p in CX]))

# ------------------------------------------------------------------ masks (SAM 2, existing)
def sam_mask(d, i, shape):
    p = f"{WK}/{d}/mask_{i:05d}.png"
    m = cv2.imread(p, 0)
    if m is None: return None
    m = cv2.resize(m, (shape[1], shape[0])).astype(np.float32) / 255.0
    m = np.clip((m - 0.22) / 0.36, 0, 1)
    b = (m > 0.5).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    inv = (b == 0).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for k in range(1, n):
        x, y, bw, bh, a = st[k]
        if a < 6000 and x > 0 and y > 0 and x + bw < b.shape[1] and y + bh < b.shape[0]: b[lab == k] = 1
    m = np.maximum(m, b.astype(np.float32))
    return cv2.GaussianBlur(m, (0, 0), 1.4)
@functools.lru_cache(maxsize=40)
def mask_br(f): return sam_mask("samA", int(np.clip(f - 286, 0, 32)), (1350, 1080))
@functools.lru_cache(maxsize=20)
def mask_ugB(f): return sam_mask("samB", int(np.clip(f - 310, 0, 16)), (1920, 1080))
@functools.lru_cache(maxsize=4)
def mask_ugC(f): return sam_mask("samC", int(np.clip(f - 176, 0, 6)), (1920, 1080))
yy, xx = np.mgrid[0:1920, 0:1080]
RIM_KEEP = np.clip(1.45 - np.hypot(xx - 770, (yy - 585) * 1.15) / 215, 0, 1).astype(np.float32)
byy, bxx = np.mgrid[0:1350, 0:1080]
BALL_BR = (657, 140)                                                  # ball at the release f318 (src)
BALL_KEEP_BR = np.clip(1.6 - np.hypot(bxx - 650, byy - 105) / 70, 0, 1).astype(np.float32)
BALL_END = (782, 640)
BALL_C = (356, 444)                                                   # his ball at the release F320 (src)
BALL_KEEP_C = np.clip(1.6 - np.hypot(xx - 356, yy - 444) / 80, 0, 1).astype(np.float32)
RING = {int(k): v for k, v in json.load(open(f"{SW}/ring.json")).items()}
def ring_at(fpos):
    f0 = int(math.floor(fpos)); w = fpos - f0
    if f0 in RING and f0 + 1 in RING: return [RING[f0][i] * (1 - w) + RING[f0 + 1][i] * w for i in range(3)]
    return RING.get(f0) or RING.get(f0 + 1)
RIMS = json.load(open(f"{OD}/rims.json"))
def rim_at(kind, fpos):
    d = RIMS[kind]; ks = sorted(int(k) for k in d)
    if kind == "br": ks = [k for k in ks if k >= 350]
    xs = [d[str(k)][0] for k in ks]; ys = [d[str(k)][1] for k in ks]
    return float(np.interp(fpos, ks, xs)), float(np.interp(fpos, ks, ys))

def spotlight(img, m, k, glowcol, extra=None, pulse_t=0.0, lines=None):
    """k 0..1 = strength. Background desaturated, dimmed, blurred; player full colour; soft glow edge.
    lines: optional (rgb, alpha) layer drawn on the BACKGROUND only (behind the player, his own mask)."""
    if k <= 0.003 or m is None: return img
    sig = 0.6 + 8.0 * k
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    bg = (img * (1 - 0.72 * k) + gray * 0.72 * k) * (1 - 0.5 * k)
    bg = cv2.GaussianBlur(bg, (0, 0), sig)
    if lines is not None:
        lc, la = lines; bg = bg * (1 - la[..., None]) + lc * la[..., None]
    pulse = 1 + 0.16 * math.sin(pulse_t * 2 * math.pi * 1.6)
    glow = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((17, 17), np.uint8)), (0, 0), 14) * 1.7 * k * pulse, 0, 1)
    gc = np.array(glowcol[::-1], np.float32)
    bg = bg * (1 - glow[..., None]) + gc * glow[..., None]
    keep = np.clip(m + (extra if extra is not None else 0), 0, 1)
    return bg * (1 - keep[..., None]) + img * keep[..., None]

def vsmear(img, L):
    L = int(L)
    if L < 3: return img
    return cv2.filter2D(img, -1, np.ones((L, 1), np.float32) / L, borderType=cv2.BORDER_REFLECT)

# ------------------------------------------------------------------ VFX lab: manga impact + focus lines behind the player
def impact(img_bgr, ph, center):
    """3 held frames on the release: inverted -> stark -> stark + punch (Harden B's impact, same code)"""
    rgb = img_bgr[..., ::-1]
    o = impact_bw(rgb, phase=0 if ph == 0 else 1, center=center, seed=3 + ph)
    if ph == 2:
        z = 1.05; M = np.float32([[z, 0, center[0] * (1 - z)], [0, z, center[1] * (1 - z)]])
        o = cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o[..., ::-1].copy()
_FOC = None
def focus_frames():
    """sakuga-vfx fx-focus (ink) captured in work/skcache: black/red manga focus lines. Recoloured: black -> cream so they read
    on the dimmed spotlight background; red stays. -> list of (bgr float, alpha float) full-frame, centred at (540, 960)."""
    global _FOC
    if _FOC is None:
        d = f"{OD}/skcache/fx-focus-ink-1239988569"
        fs = sorted(p for p in os.listdir(d) if p.startswith("f") and p.endswith(".png"))
        _FOC = []
        for p in fs[1:]:                                    # never frame 0
            a = np.asarray(Image.open(f"{d}/{p}").convert("RGBA"), np.float32)
            rgb, al = a[..., :3], a[..., 3] / 255
            red = (rgb[..., 0] > rgb[..., 1] + 60).astype(np.float32)[..., None]
            cream = np.zeros_like(rgb); cream[:] = (246, 238, 214)
            col = cream * (1 - red) + rgb * red
            _FOC.append((col[..., ::-1].copy(), al))
    return _FOC
def focus_at(age, center, scale=1.0, dur=0.42):
    """lines layer for `age` s after the impact ends; centred on `center` (output px). None when done."""
    if age < 0 or age >= dur: return None
    fr = focus_frames(); i = min(len(fr) - 1, int(age * FPS) + 3)
    col, al = fr[i]
    M = np.float32([[scale, 0, center[0] - 540 * scale], [0, scale, center[1] - 960 * scale]])
    c = cv2.warpAffine(col, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    a = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    fade = 1 - clamp((age - (dur - 0.14)) / 0.14)
    return c, a * 0.85 * fade

# ------------------------------------------------------------------ graphics helpers (v4)
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def shadowed(im, blur=7, op=0.75, off=(0, 7)):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].point(lambda v: int(v * op)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); pad = blur * 2 + 8
    o = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    o.alpha_composite(sh, (pad + off[0], pad + off[1])); o.alpha_composite(im, (pad, pad)); return o
def outlined(im, r=5):
    a = np.asarray(im.split()[3])
    d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    o = Image.new("RGBA", im.size, (8, 10, 22, 0)); o.putalpha(Image.fromarray(d))
    o.alpha_composite(im); return o
def txt(spans, size):
    key = ("t", tuple(map(tuple, spans)), size)
    def mk():
        im = vk.line_img([list(s) for s in spans], size)
        pad = 8; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
        return shadowed(outlined(big, max(3, size // 18)))
    return cached(key, mk)
def amul(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * max(0.0, a)))); return im
def paste(fr, im, cx, cy, a=1.0, sc=1.0, rot=0.0, anchor="c", sx=1.0, sy=1.0):
    if sc <= 0.02 or a <= 0.01: return
    kx, ky = sc * sx, sc * sy
    if abs(kx - 1) > 0.005 or abs(ky - 1) > 0.005: im = im.resize((max(1, int(im.width * kx)), max(1, int(im.height * ky))), Image.BICUBIC)
    if abs(rot) > 0.1: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 0.999: im = amul(im, a)
    x = int(cx - im.width / 2) if anchor == "c" else int(cx)
    fr.alpha_composite(im, (x, int(cy - im.height / 2)))
def rgb_split(fr, im, cx, cy, sc, dx):
    if dx < 0.8: paste(fr, im, cx, cy, sc=sc); return
    r, g, b, a = im.split()
    cyan = Image.merge("RGBA", (Image.new("L", im.size, 0), g, b, a.point(lambda v: int(v * .8))))
    yel = Image.merge("RGBA", (r, g, Image.new("L", im.size, 0), a.point(lambda v: int(v * .8))))
    paste(fr, cyan, cx - dx, cy, sc=sc); paste(fr, yel, cx + dx, cy, sc=sc); paste(fr, im, cx, cy, sc=sc)
def pill_img(spans, size):
    def mk():
        t = vk.line_img([list(s) for s in spans], size)
        px, py = int(size * 0.62), int(size * 0.30)
        im = Image.new("RGBA", (t.width + 2 * px, t.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], im.height // 2, fill=NAVY + (226,), outline=(255, 255, 255, 70), width=3)
        im.alpha_composite(t, (px, py)); return shadowed(im, blur=9, op=0.6)
    return cached(("p", tuple(map(tuple, spans)), size), mk)
def date_chip():
    def mk():
        f = ImageFont.truetype(FB, 58); s = "NOV 20, 2022"
        bb = f.getbbox(s); w, h = bb[2] - bb[0] + 56, bb[3] - bb[1] + 40
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], 12, fill=YEL + (240,))
        d.text((28 - bb[0], 20 - bb[1]), s, font=f, fill=(18, 18, 22, 255))
        return shadowed(im, blur=9, op=0.55)
    return cached("chip", mk)
def ring_draw(fr, cx, cy, r, a=1.0, width=11, col=YEL):
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse([cx - r + 3, cy - r + 6, cx + r + 3, cy + r + 6], outline=(0, 0, 0, int(140 * a)), width=width + 2)
    ov = ov.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(ov)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(255 * a),), width=width)
    fr.alpha_composite(ov)
def lbl(fr, tt, img, t_in, t_out, cx, cy, ease=softLand, dist=80):
    if not (t_in <= tt < t_out + 0.3): return
    a = tt - t_in; p = float(ease(a / 0.40)); al = min(1.0, 0.3 + a / 0.13)
    off = dist * (1 - p); ex = (tt - t_out) / 0.26
    dx = -float(accelExit(ex)) * 1100 if ex > 0 else 0.0
    paste(fr, img, cx + dx, cy + off, a=al)

# ------------------------------------------------------------------ THE JAR (the loved ink tip jar, EMPTY) as an actor with states
KIT = "/path/to/sick-editing/assets/props_ink"
_J = Image.open(f"{KIT}/jar_lebron_pay_me_LOVED_hires.png").convert("RGBA")
_B = Image.open(f"{R}/vfx/props_v3/tip_jar/kit_parody.png").convert("RGBA")
def jar_img(w):
    def mk():
        j = _J.resize((w, int(_J.height * w / _J.width)), Image.LANCZOS)
        bw = int(w * 0.333); b = _B.resize((bw, int(_B.height * bw / _B.width)), Image.LANCZOS)
        j.alpha_composite(b, (int(w * 0.013), j.height - b.height - int(w * 0.013)))
        return shadowed(j, blur=max(6, w // 38), op=0.5, off=(0, max(4, w // 64)))
    return cached(("jar", w), mk)
JAR_MOUTH = (0.50, 0.10)                  # mouth position as a fraction of the jar image (x, y from the top)

class Jar:
    """arrive -> idle bob -> hops (hope) / shakes (begging) -> exit. pose(t) -> (dx, dy, rot, sx, sy, alpha) about its rest point."""
    def __init__(s, w, t_in, frm="below", hops=(), shakes=(), t_out=None, out_dir="up", offer=None):
        s.w, s.t_in, s.frm, s.hops, s.shakes, s.t_out, s.out_dir, s.offer = w, t_in, frm, hops, shakes, t_out, out_dir, offer
    def pose(s, t):
        if t < s.t_in: return None
        a = t - s.t_in; dx = dy = rot = 0.0; sx = sy = 1.0
        p = float(softLand(min(1.0, a / 0.36)))
        if s.frm == "below": dy += 700 * (1 - p); rot += -6 * (1 - p)
        else: dx += -(s.w * 1.6) * (1 - p); rot += 9 * (1 - p)
        if 0.30 <= a < 0.50:                                    # landing squash
            v = (a - 0.30) / 0.20; sx *= 1 + 0.10 * math.sin(v * math.pi); sy *= 1 - 0.10 * math.sin(v * math.pi)
        if a > 0.4:                                              # alive while it waits (no dead frames)
            h = a - 0.4; dy += 5 * math.sin(h * 2 * math.pi * 0.9); rot += 1.2 * math.sin(h * 2 * math.pi * 0.6)
        for th, k in s.hops:                                     # HOPE: anticipation squash -> jump -> land (rattle)
            b = t - th
            if 0 <= b < 0.07:
                v = b / 0.07; sx *= 1 + 0.12 * v; sy *= 1 - 0.14 * v
            elif 0.07 <= b < 0.31:
                v = (b - 0.07) / 0.24; dy -= k * 90 * math.sin(v * math.pi); sx *= 1 - 0.06 * math.sin(v * math.pi); sy *= 1 + 0.08 * math.sin(v * math.pi)
                rot += 4 * math.sin(v * math.pi)
            elif 0.31 <= b < 0.80:                               # landed: glass rattles, damped
                v = b - 0.31; d = math.exp(-v * 6.5)
                rot += k * 7 * math.sin(v * 2 * math.pi * 7.5) * d
                if v < 0.10: sx *= 1 + 0.10 * (1 - v / 0.10); sy *= 1 - 0.10 * (1 - v / 0.10)
        if s.offer is not None:                                  # OFFER: scoots toward LeBron, mouth tilted to him (holds)
            t0, t1 = s.offer
            if t >= t0:
                e = float(snapSettle(min(1.0, (t - t0) / 0.30))) * (1 - float(softInOut(clamp((t - t1) / 0.25))))
                hop = 26 * math.sin(clamp((t - t0) / 0.22) * math.pi)
                dx += 50 * e; rot -= 17 * e; dy -= 14 * e + hop
        for th, k in s.shakes:                                   # BEGGING: violent shake, little hops
            b = t - th
            if 0 <= b < 0.70:
                d = 1 - b / 0.70
                rot += k * 11 * math.sin(b * 2 * math.pi * 6.0) * d; dy -= k * 34 * abs(math.sin(b * 2 * math.pi * 3.0)) * d
                dx += k * 10 * math.sin(b * 2 * math.pi * 6.0 + 1.0) * d
        al = 1.0
        if s.t_out is not None and t >= s.t_out:
            v = (t - s.t_out) / (10 / FPS)
            if v >= 1: return None
            e = float(accelExit(min(1.0, v)))
            if s.out_dir == "up": dy -= 1250 * e
            else: dx -= 1200 * e
        return dx, dy, rot, sx, sy, al
    def draw(s, fr, t, x, y):
        p = s.pose(t)
        if p is None: return None
        dx, dy, rot, sx, sy, al = p
        im = jar_img(s.w)
        paste(fr, im, x + dx, y + dy, a=al, rot=rot, sx=sx, sy=sy)
        h = im.height
        return x + dx + (JAR_MOUTH[0] - 0.5) * s.w, y + dy - h / 2 + JAR_MOUTH[1] * h     # mouth (for dust / +$0)

# ---- "+$0": the game's floating reward text, as an ink joke object (Coach's royalties from that bucket)
PLUS0 = None
def plus0_img():
    global PLUS0
    if PLUS0 is None: PLUS0 = inked_text("+$0", 132, IYEL, BANGERS, tilt=-4, seed=41)
    return PLUS0
def plus0(fr, t, t0, x, y, k=1.0, hold=0.80, rise=170):
    a = t - t0
    if a < 0 or a > hold + 0.16: return
    sc = (0.35 + 0.80 * float(popOver(min(1.0, a / 0.22)))) * k if a < 0.22 else k
    dy = -rise * float(softLand(min(1.0, a / 0.55)))
    al = clamp(a / (2 / FPS))
    if a > hold: v = (a - hold) / 0.16; al *= 1 - v; sc *= 1 + 0.25 * v; dy -= 40 * v
    paste(fr, plus0_img(), x, y - 60 + dy, a=al, sc=sc, rot=3 * math.sin(a * 9))

# ---- ink dust puff out of the empty jar (our own drawing: cream puffs, wobbly ink outline, NO faces)
_PUFF = {}
def puff_img(i):
    if i not in _PUFF:
        Wp, Hp = 420, 420; rng = np.random.default_rng(5)
        u = i / 11.0; layers = []
        m = np.zeros((Hp, Wp), np.float32)
        for j in range(5):
            ang = -math.pi / 2 + rng.uniform(-0.9, 0.9); dist = 30 + 150 * (u ** 0.6) * rng.uniform(0.6, 1.0)
            r = (26 + 30 * rng.uniform(0.6, 1.0)) * (0.55 + 0.9 * min(1.0, u * 2.2)) * (1 - 0.65 * max(0.0, u - 0.6) / 0.4)
            cx, cy = Wp / 2 + math.cos(ang) * dist * 0.8, Hp * 0.80 + math.sin(ang) * dist
            cv2.circle(m, (int(cx), int(cy)), max(2, int(r)), 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(m, CREAM)], (Hp, Wp), stroke=6, shadow=None, seed=7 + i, wob=1.4)
        im = Image.fromarray(arr, "RGBA")
        _PUFF[i] = amul(im, 1.0 - max(0.0, (u - 0.7) / 0.3))
    return _PUFF[i]
def puff(fr, t, t0, x, y, sc=1.0, side=0):
    i = int((t - t0) * FPS)
    if 0 <= i < 12:
        im = puff_img(i)
        if side: im = im.rotate(52 * side * -1, resample=Image.BICUBIC, expand=False)
        paste(fr, im, x + side * 110 * sc, y - (150 - 60 * abs(side)) * sc, sc=sc)

# ---- the TUITION tag on the jar's neck (pause bait: Coach only wants a shoutout)
TAG, TAG_HOLE = ink_tag("TUITION: 1 SHOUTOUT", w=430, h=96, size=52, seed=33)
def tag_draw(fr, t, t0, hx, hy, al=1.0):
    a = t - t0
    if a < 0: return
    u = clamp(a / 0.14); dy = -110 * (1 - u * u)
    ang = 0.0 if a < 0.14 else 16 * math.exp(-(a - 0.14) * 4.5) * math.cos((a - 0.14) * 13)
    ang += -14
    im = TAG.rotate(-ang, center=TAG_HOLE, resample=Image.BICUBIC)
    im = amul(im, al * clamp(a / (2 / FPS)))
    fr.alpha_composite(im, (int(hx - TAG_HOLE[0]), int(hy - TAG_HOLE[1] + dy)))

# ---- STILL UNPAID stamp (kit), slammed onto the jar at the end (Harden B's CASE CLOSED motion)
_ST = Image.open(f"{KIT}/stamp_still_unpaid.png").convert("RGBA")
STAMP = _ST.resize((330, int(_ST.height * 330 / _ST.width)), Image.LANCZOS).rotate(-9, expand=True, resample=Image.BICUBIC)
def stamp(fr, t, t0, x, y):
    if t < t0 - 3 / FPS: return (0, 0)
    k = (t - (t0 - 3 / FPS)) / (3 / FPS)
    sc = 1.0 + 0.75 * (1 - float(crashIn(clamp(k)))) if k < 1 else 1.0
    paste(fr, STAMP, x, y, sc=sc, a=clamp(k * 1.5 + 0.2))
    age = t - t0
    if 0 <= age < 0.30: return (9 * math.sin(age * 40) * (1 - age / 0.30), 6 * math.sin(age * 33) * (1 - age / 0.30))
    return (0, 0)

# ------------------------------------------------------------------ beats (all from real frames / words)
T_KING = t_of(5, 318) + 0.0                # placeholder (freeze); the real word time is set from the audio clock below
T_YES = T_NET + 0.03 - 0.15                # booth "Yes" onset placed as the ball drops in (v4 rule)
T_KING = T_YES + (11.08 - 6.95)            # booth "King!" onset (br src 11.08) on the timeline
T_KING_END = T_YES + (11.50 - 6.95)
# LeBron's net jar
JAR_N = Jar(270, T_RIMIN, "below", hops=[(T_NET + 0.03, 0.6)])
T_N_LAND = T_NET + 0.03 + 0.31
JN_OFF = (10, 595)                         # from the rim centre (OUTPUT px): the jar's mouth just under the net
# freeze jar (v4 position and frames: in T_FRZ+0.22, out U0-0.45)
T_JIN = T_FRZ + 0.22; T_JOUT = U0 - 0.36       # exits finish before the whip (never on Coach's shot)
T_TAG = T_JIN + 0.62
T_LIVE = T_YES + (10.26 - 6.95)            # booth "live"
T_CROWN = T_KING + 0.02                    # "King!" -> an ink crown drops onto LeBron's head (lands T_CROWN + 0.14)
T_BEG = T_KING + 0.24                      # ...and the jar begs, harder (the King gets a crown, Coach gets nothing)
JAR_F = Jar(450, T_JIN, "left", shakes=[(T_BEG, 1.0)], t_out=T_JOUT, out_dir="left", offer=(T_LIVE, T_BEG - 0.05))
CROWN_SRC = (662, 252)                     # LeBron's head top at the f318 freeze (src px; output 870,470 at 7.5 s)
def crown_img(w=200, seed=51):
    def mk():
        Wc, Hc = w + 80, int(w * 0.80) + 80; ox, oy = 40, 40
        def poly(pts):
            im = Image.new("L", (Wc * 2, Hc * 2), 0); ImageDraw.Draw(im).polygon([(x * 2, y * 2) for x, y in pts], fill=255)
            return np.asarray(im.resize((Wc, Hc), Image.LANCZOS), np.float32) / 255
        bh = w * 0.80; band_y = oy + bh * 0.62
        pts = [(ox, oy + bh), (ox, band_y - bh * 0.30)]
        tips = [(ox + w * 0.00, oy + bh * 0.18), (ox + w * 0.25, oy + bh * 0.42), (ox + w * 0.50, oy + bh * 0.02),
                (ox + w * 0.75, oy + bh * 0.42), (ox + w * 1.00, oy + bh * 0.18)]
        body = [(ox, oy + bh), (ox + w * 0.03, oy + bh * 0.20), (ox + w * 0.25, oy + bh * 0.48), (ox + w * 0.50, oy + bh * 0.05),
                (ox + w * 0.75, oy + bh * 0.48), (ox + w * 0.97, oy + bh * 0.20), (ox + w, oy + bh)]
        m_body = poly(body)
        m_band = poly([(ox, band_y), (ox + w, band_y), (ox + w, oy + bh), (ox, oy + bh)])
        balls = np.zeros((Hc, Wc), np.float32)
        for (x, y) in (tips[0], tips[2], tips[4]): cv2.circle(balls, (int(x), int(y)), int(w * 0.065), 1.0, -1, cv2.LINE_AA)
        jew = np.zeros((Hc, Wc), np.float32)
        for k, x in enumerate((0.22, 0.50, 0.78)):
            cv2.circle(jew, (int(ox + w * x), int((band_y + oy + bh) / 2)), int(w * (0.075 if k == 1 else 0.055)), 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(np.maximum(m_body, balls), IYEL), (m_band, (255, 190, 20)), (jew, IRED)], (Hc, Wc), stroke=8,
                          shadow=(7, 9, 0.42), seed=seed, wob=1.4)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        d.line([(ox + w * 0.10, band_y - bh * 0.05), (ox + w * 0.30, band_y - bh * 0.20)], fill=(255, 255, 255, 170), width=6)
        return im.crop(im.getbbox())
    return cached(("crown", w), mk)
def crown_draw(fr, t, M, t_out):
    a = t - T_CROWN
    if a < 0: return
    im = crown_img(136)
    k = M[0, 0] / 2.17                                    # scale with the freeze push-in
    bx, by = mp(M, *CROWN_SRC)
    u = clamp(a / 0.14); dy = -380 * (1 - u * u)
    sx = sy = 1.0
    if 0.14 <= a < 0.30: v = (a - 0.14) / 0.16; sx = 1 + 0.16 * math.sin(v * math.pi); sy = 1 - 0.14 * math.sin(v * math.pi)
    rot = -12 + (6 * math.exp(-(a - 0.14) * 7) * math.cos((a - 0.14) * 22) if a >= 0.14 else 0)
    al = clamp(a / (2 / FPS))
    if t >= t_out:                                        # exit: a small hop and it pops away IN PLACE (never crosses the ball)
        v = (t - t_out) / (8 / FPS)
        if v >= 1: return
        e = float(accelExit(v)); sx *= (1 - e) * (1 + 0.18 * math.sin(min(1.0, v * 2) * math.pi)); sy *= (1 - e) * (1 + 0.18 * math.sin(min(1.0, v * 2) * math.pi))
        dy -= 26 * math.sin(min(1.0, v * 1.5) * math.pi)
        if sx < 0.05: return
    w2, h2 = int(im.width * k * sx), int(im.height * k * sy)
    im2 = im.resize((max(1, w2), max(1, h2)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC, expand=True)
    im2 = amul(im2, al)
    fr.alpha_composite(im2, (int(bx - im2.width / 2), int(by - im2.height + 58 * k + dy)))
    if 0.12 <= a < 0.36:                                  # ink ticks burst once on landing
        ph = (a - 0.12) / 0.24
        tk = ticks_layer((int(360 * k), int(360 * k)), n=9, r0=0.55, r1=0.95, width=int(18 * k), seed=8, phase=float(softLand(min(1, ph / 0.4))), gap_dir=math.pi / 2)
        tk = amul(tk, 1 - clamp((ph - 0.5) / 0.5))
        fr.alpha_composite(tk, (int(bx - tk.width / 2), int(by - h2 / 2 - tk.height / 2 + 10)))
JCX, JCY = 255, 880
# Coach's net jar (the callback)
JAR_U = Jar(275, T_UJAR, "left", hops=[(T_UNET + 0.06, 0.8)])
T_TIME = U0 + ugsrc(8.26) - 0.04            # pill lands on his word "time" (after the impact + lines), v4: 12.92
T_U_LAND = T_UNET + 0.06 + 0.31
JU_OFF = (-265, 225)                       # under-left of his net: never under the falling ball
T_STAMP = T_U_LAND + 0.45

def jar_net_xy(fpos, M):
    rx, ry = rim_at("br", fpos); return mp(M, rx + JN_OFF[0] / ZB, ry + JN_OFF[1] / ZB)
def jar_u_xy(fpos, M):
    rx, ry = rim_at("ug", fpos); return mp(M, rx + JU_OFF[0], ry + JU_OFF[1])

# ------------------------------------------------------------------ frame
def render(n):
    tt = n / FPS; si, fpos, local = frame_at(tt); kind = SEGS[si][0]
    M = np.float32([[1, 0, 0], [0, 1, 0]])
    shake = (0, 0)
    slow = kind in ("brS", "brR", "ugR", "cl") or (kind in ("br", "ug") and SEGS[si][3] < 0.95)
    if kind in ("br", "brS", "brR", "brF"):
        img = src("br", fpos, slow)
        if kind == "brF":
            D = SEGS[si][2]; p = float(glide(min(1, local / 1.4))) * 0.6 + 0.4 * local / D
            Z = ZB + 0.14 * p; cx = br_cx(318) + (520 - br_cx(318)) * float(glide(min(1, local / 0.9))); cy = 480 - 10 * p
        else:
            Z = ZB; cx = br_cx(fpos); cy = 480
        cx, cy = clampcam(cx, cy, Z, 1080, BR_YMAX)
        out, M = warp(img, cx, cy, Z)
        ph = int(math.floor(local * FPS + 1e-6)) if kind == "brF" else 99
        if ph < IMP_N:                                    # MANGA IMPACT on the release (the replay's f318)
            img = impact(sharpen(out), ph, mp(M, *BALL_BR))
        else:
            if kind in ("brR", "brF"):
                k = 1.0 if kind == "brF" else float(softInOut((fpos - 292) / 22))
                if k > 0:
                    m = mask_br(min(318, int(round(fpos))))
                    ex = BALL_KEEP_BR if fpos > 314 else None
                    mw, _ = warp(m, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
                    ew = warp(ex, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)[0] if ex is not None else None
                    ln = focus_at(local - IMP_N / FPS, mp(M, 640, 330), 1.25) if kind == "brF" else None
                    out = spotlight(out, mw, k, YEL, ew, pulse_t=local if kind == "brF" else 0, lines=ln)
            img = sharpen(out)
    elif kind == "cl":
        img = src("ug", fpos, slow); Z = 1.524; cx, cy = clampcam(600, 630, Z, 1080, 1920)
        img, M = warp(img, cx, cy, Z); img = sharpen(img, 0.35)
    elif kind in ("ugR", "ugF"):
        img = src("ug", fpos, slow)
        if kind == "ugF":                                 # FIX THE FRAME: closer on Coach than v4 (1.00-1.14 -> 1.30-1.40)
            D = SEGS[si][2]; p = float(glide(min(1, local / 0.8))) * 0.35 + 0.65 * local / D
            Z = 1.30 + 0.10 * p; ccx, ccy = 470 - 30 * p, 900 - 30 * p
        else:
            u = clamp((fpos - 310) / 10); e = float(softInOut(u))
            Z = 1.0 + 0.30 * e; ccx, ccy = 540 - 70 * e, 960 - 60 * e
        cx, cy = clampcam(ccx, ccy, Z, 1080, 1920)
        out, M = warp(img, cx, cy, Z)
        ph = int(math.floor(local * FPS + 1e-6)) if kind == "ugF" else 99
        if ph < IMP_N:                                    # the SAME impact on HIS release (rhyme: same shot)
            img = impact(sharpen(out, 0.4), ph, mp(M, *BALL_C))
        else:
            k = 1.0 if kind == "ugF" else float(softInOut((fpos - 313) / 7))
            if k > 0:
                m = mask_ugB(min(320, int(round(fpos))))
                mw, _ = warp(m, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
                ew = warp(BALL_KEEP_C, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)[0] if fpos >= 317 else None
                ln = focus_at(local - IMP_N / FPS, mp(M, 345, 700), 0.95) if kind == "ugF" else None
                out = spotlight(out, mw, k, YEL, ew, pulse_t=local if kind == "ugF" else 0, lines=ln)
            img = sharpen(out, 0.3)
    elif kind == "ugE":
        img = src("ug", fpos); D = SEGS[si][2]; p = 0.55 * float(glide(local / D)) + 0.45 * local / D
        Z = 1.0 + 0.075 * p; cx, cy = clampcam(610, 900, Z, 1080, 1920)
        img, M = warp(img, cx, cy, Z)
        m, _ = warp(mask_ugC(180), cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
        rk, _ = warp(RIM_KEEP, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
        img = spotlight(img, m, float(softInOut(local / 0.22)), YEL, extra=rk, pulse_t=local)
    else:   # "ug": A rise, D make (full frame, LaMa-cleaned)
        img = src("ug", fpos, slow)
        if si == 10:
            u = local / (segT[10][1] - segT[10][0]); Z = 1.0 + 0.03 * u
            img, M = warp(img, 600, 900, Z)
    dw = tt - U0
    if -0.2 <= dw < 0:
        p = float(accelExit((dw + 0.2) / 0.2))
        img = cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, 260 * p]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        img = vsmear(img, 3 + 127 * p)
    for c in (segT[1][0], segT[4][0], segT[7][0], segT[8][0], segT[10][0]):     # impact smear on hard cuts (v4)
        k = int(round((tt - c) * FPS))
        if 0 <= k < 3 and c > 0: img = vsmear(img, [18, 8, 3][k])
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    # ---- HOOK (v4, unchanged)
    T_OUT = 1.95
    if tt < T_OUT + 0.35:
        ex = (tt - T_OUT) / 0.3; dx = -float(accelExit(ex)) * 1150 if ex > 0 else 0.0
        a1 = tt; p1 = float(softLand(a1 / 0.35))
        paste(fr, txt([["LeBron's", "white"]], 86), W / 2 + dx, 1330 + 40 * (1 - p1), a=min(1, 0.35 + a1 / 0.1))
        a2 = tt - 2 / FPS
        if a2 >= 0:
            sc = 1.0 + 0.55 * (1 - float(crashIn(min(1, a2 / 0.33))))
            rgb_split(fr, txt([["SAVAGE", "yellow"]], 170), W / 2 + dx, 1475, sc, 14 * max(0, 1 - a2 * FPS / 3))
        a3 = tt - 5 / FPS
        if a3 >= 0:
            p3 = float(softLand(a3 / 0.35))
            paste(fr, txt([["fadeaway", "white"]], 86), W / 2 + dx, 1615 + 40 * (1 - p3), a=min(1, 0.35 + a3 / 0.1))

    # ---- (1) the jar under LeBron's net: rises as the rim settles, hops on the swish, rattles, dust, "+$0"
    if si in (1, 2, 3) and tt >= T_RIMIN:
        x, y = jar_net_xy(fpos, M)
        mo = JAR_N.draw(fr, tt, x, y)
        if mo:
            puff(fr, tt, T_N_LAND, mo[0] - 40, mo[1] + 40, 0.55, side=-1)
            plus0(fr, tt, T_N_LAND + 0.04, mo[0] - 215, mo[1] + 120, 0.95, rise=90)
    # ---- (2) the freeze: "Long live the King!" -> crown on LeBron; the jar offers itself on "live", begs after "King!"
    if si == 5: crown_draw(fr, tt, M, T_JOUT)
    if T_JIN <= tt < T_JOUT + 0.5:
        mo = JAR_F.draw(fr, tt, JCX, JCY)
        if mo:
            pz = JAR_F.pose(tt)
            puff(fr, tt, T_BEG + 0.16, mo[0], mo[1], 1.0)
    # ---- whip arrival (v4)
    if 0 <= dw < 8 / FPS:
        k = int(round(dw * FPS)); arr = np.asarray(fr).astype(np.float32)
        off = int(-200 * (1 - float(whip((k + 1) / 8))))
        arr = cv2.warpAffine(arr, np.float32([[1, 0, 0], [0, 1, off]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        L = int(130 * 0.5 ** k); arr = vsmear(arr, L) if L >= 3 else arr
        fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # ---- Coach: the receipt date, then his own words as small pills (v4)
    lbl(fr, tt, date_chip(), U0 + 0.12, segT[6][1] - 0.05, 800, 830, snapSettle, 60)
    lbl(fr, tt, pill_img([["HIGH ELBOW", "white"]], 58), U0 + ugsrc(4.16), segT[6][1] - 0.12, W / 2, 1470)
    lbl(fr, tt, pill_img([["OPEN HAND", "white"]], 58), U0 + ugsrc(5.76), segT[7][1] - 0.12, W / 2, 360)
    lbl(fr, tt, pill_img([["TIME YOUR ", "white"], ["RELEASE", "yellow"]], 58), T_TIME, segT[10][0] + 0.25, W / 2, 1480)
    if si == 7:
        rg = ring_at(fpos)
        if rg:
            age = tt - segT[7][0]; sc = 1.2 - 0.2 * float(softLand(age / 0.3))
            ring_draw(fr, rg[0] * M[0, 0] + M[0, 2], rg[1] * M[1, 1] + M[1, 2], rg[2] * M[0, 0] * sc, width=13)
    # ---- (3) the callback: the jar under HIS net, hops on his swish, "+$0", STILL UNPAID
    if si in (10, 11) and tt >= T_UJAR:
        x, y = jar_u_xy(fpos if si == 10 else 180.0, M)
        mo = JAR_U.draw(fr, tt, x, y)
        if mo:
            puff(fr, tt, T_U_LAND, mo[0] - 30, mo[1] + 40, 0.5, side=-1)
            plus0(fr, tt, T_U_LAND + 0.04, mo[0] - 190, mo[1] + 60, 0.9, hold=0.36, rise=90)
            sh = stamp(fr, tt, T_STAMP, x - 150, y + 260)
            if sh != (0, 0): shake = sh
    if si == 11:                                          # swish ring at the ball (v4's one spring)
        a = local
        bx, by = BALL_END[0] * M[0, 0] + M[0, 2], BALL_END[1] * M[1, 1] + M[1, 2]
        if a < 0.6:
            r = float(softLand(a / 0.6)); ring_draw(fr, bx, by, 64 + 110 * r, a=(1 - r) ** 1.3, width=max(3, int(12 - 8 * r)))
    if shake != (0, 0):
        a = cv2.warpAffine(np.asarray(fr), np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = Image.fromarray(a)
    return np.asarray(fr.convert("RGB"))

# ------------------------------------------------------------------ audio: real sound only (v4 clock; SFX are added later by add_sfx.py)
SR = 44100
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def place(out, clip, t0, s0, s1, fin=0.03, fout=0.03, gain=1.0):
    a = clip[int(s0 * SR):int(s1 * SR)].copy() * gain
    n = len(a); fi, fo = int(fin * SR), int(fout * SR)
    if fi: a[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: a[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i0 = int(round(t0 * SR)); n = min(n, len(out) - i0); out[i0:i0 + n] += a[:n]
def audio(path):
    br, ug = rd(f"{SW}/br.wav"), rd(f"{SW}/ug.wav")
    need = int(round(TOTAL * SR)) + SR // 10
    hook = np.zeros((need, 2), np.float32)
    place(hook, br, 0.0, 12.30, 13.55, fin=0.0, fout=0.12)
    place(hook, br, 1.25, 1.25 + 3.87, 3.08 + 3.87, fin=0.10, fout=0.04)          # "...James, the fadeaway." synced to the release
    place(hook, br, 3.08, 12.30, 12.30 + (T_YES + 0.03 - 3.08), fin=0.04, fout=0.03, gain=10 ** (-13 / 20))
    place(hook, br, T_YES, 6.95, 14.20, fin=0.02, fout=0.0)                        # "Yes, sir!" ... "Long live the King!"
    hook = hook * 10 ** (16 / 20)
    ah = np.abs(hook); kn = 0.7
    hook = np.where(ah > kn, np.sign(hook) * (kn + 0.3 * np.tanh((ah - kn) / 0.3)), hook)
    t_ax = np.arange(need) / SR
    hook *= np.interp(t_ax, [U0 - 0.30, U0 + 0.05], [1.0, 0.0])[:, None]
    out = hook.copy()
    place(out, ug, U0, S0, 11.08, fin=0.03, fout=0.04)
    t_end = U0 + (11.08 - S0)
    tail = ug[int(10.56 * SR):int(11.06 * SR)]
    k = 0
    while t_end + k * 0.44 < TOTAL:
        place(out, tail, t_end - 0.06 + k * 0.44, 0, 0.5, fin=0.06, fout=0.06); k += 1
    out[:need] *= np.interp(t_ax, [TOTAL - 0.45, TOTAL], [1.0, 0.0])[:, None]
    out = out[:int(round(TOTAL * SR))]
    out = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

TIMES = dict(T_RIMIN=T_RIMIN, T_NET=T_NET, T_N_LAND=T_N_LAND, T_REPLAY=segT[4][0], T_FRZ=T_FRZ, T_JIN=T_JIN, T_LIVE=T_LIVE, T_CROWN=T_CROWN,
             T_KING=T_KING, T_KING_END=T_KING_END, T_BEG=T_BEG, T_JOUT=T_JOUT, U0=U0, T_C=segT[8][0], T_CIMP=segT[9][0], T_D=segT[10][0],
             T_UJAR=T_UJAR, T_UNET=T_UNET, T_U_LAND=T_U_LAND, T_STAMP=T_STAMP, T_E=segT[11][0], TOTAL=TOTAL)

def plan():
    names = ["real-speed fadeaway", "ball to the rim", "swish ramp", "net settles", "replay ramp + glow", "IMPACT + freeze + jar",
             "A high elbow", "B open hand", "C ramp to release", "C IMPACT + freeze", "D the make", "E end hold"]
    for nm, s, (a, b) in zip(names, SEGS, segT): print(f"{a:6.2f}-{b:6.2f}  {nm:22s} {s}")
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--plan", action="store_true"); ap.add_argument("--still", default="")
    ap.add_argument("--sheet", default=f"{HL}/chk/stills.jpg"); ap.add_argument("--out", default=f"{OD}/lebron_l_nosfx.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--full", action="store_true", help="--still: save full-size PNGs too")
    A = ap.parse_args()
    plan()
    if A.plan: sys.exit()
    if A.still:
        ims = []
        for ts in [float(x) for x in A.still.split(",")]:
            fr = render(int(round(ts * FPS)))
            if A.full: Image.fromarray(fr).save(f"{HL}/chk/full_{ts:05.2f}.png")
            im = Image.fromarray(fr).resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{ts:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet, quality=88); print("sheet", A.sheet); sys.exit()
    json.dump(TIMES, open(f"{OD}/times.json", "w"), indent=1)
    wav = f"{OD}/l_audio.wav"; audio(wav)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    vid = f"{OD}/l_video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for k in range(n0, n1):
        enc.stdin.write(render(k).tobytes())
        if k % 60 == 0: print("frame", k, "/", n1, flush=True)
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s16le", "-shortest", A.out.replace(".mp4", ".mov")], check=True)
    print("done", A.out.replace(".mp4", ".mov"))
