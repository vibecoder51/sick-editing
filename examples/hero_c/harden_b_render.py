"""HERO B — Harden "ankle crime scene", SCREEN-SPACE VFX LAB direction (2026-12-13).

Base: ship_work/03v5/y5_render.py (v6). Copied, never edited in place. Same story, same audio clock, same lines:
  wide live play (real speed) -> close baseline replay -> MANGA IMPACT on the contact -> slow-mo stumble while the ANKLES
  bone-bar drains on Johnson's real stumble frames and SNAPS -> freeze (bright, close) -> crime scene: tape at 4.50 (Kai's
  clipboard timing), chalk, cone 1, CASE OPEN on "too much sauce" -> Coach "Cross it with three steps" -> Simon hits the
  floor: GROUND SLAM -> freeze -> BADGE UNLOCKED (inked sheriff star, emblem = the snapped bone) -> his lesson (his voice,
  his labels) -> his replay -> "did someone lose a SHOE?" -> CASE CLOSED.
What changed vs v6 (and why): the freeze moved from the dark, far overhead (Johnson half off the right edge) to the bright
close baseline replay (JOHNSON 33 readable, Harden composed with the ball = the suspect); beats are chained one after the
other (impact -> drain -> snap -> tape -> chalk -> cone -> stamp) instead of landing together.
Usage: python3 -I harden_b_render.py [--still t1,t2,...] [--out path] [--from_t a --to_t b] [--half]"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, R, f"{R}/edits", f"{R}/vfx", f"{R}/vfx/sakuga_v2"]
os.environ.setdefault("SAKUGA_DIR", "/path/to/work/sk2/repo")
os.environ.setdefault("SAKUGA_V2_CACHE", "/path/to/work/heroB/work/skcache")
import vidkit as vk
from eases import EASES
from composite import impact_bw, overlay
from fx import Sakuga
from ink_kit import BoneBar, SheriffBadge, Chalk, ticks_layer, ink_tag

S = "/path/to/work"; WD = f"{S}/blind/Y2"; N1 = f"{S}/v2/N1"
HB = f"{S}/heroB"; OUTD = f"{HB}/work"
W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL = (255, 214, 10)
def ease(name, x): return float(EASES[name](min(1.0, max(0.0, x))))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ======================================================================= time maps
class Ramp:
    """src(t): starts at src0 with speed v0, ramps linearly to v1 over [r0, r0+rd] (local s); ends when src hits src1."""
    def __init__(s, src0, src1, v0=1.0, v1=1.0, r0=0.0, rd=0.0):
        s.src0, s.src1, s.v0, s.v1, s.r0, s.rd = src0, src1, v0, v1, r0, rd
        lo, hi = 0.0, 60.0
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src1 else (lo, m)
        s.dur = hi
    def _src(s, t):
        if t <= s.r0: return s.src0 + s.v0 * t
        x = s.src0 + s.v0 * s.r0
        if s.rd > 0:
            u = min(t - s.r0, s.rd); x += s.v0 * u + (s.v1 - s.v0) * u * u / (2 * s.rd)
            if t - s.r0 <= s.rd: return x
        return x + s.v1 * (t - s.r0 - s.rd)
    def __call__(s, t): return min(s.src1, s._src(t))
    def t_of(s, src):
        lo, hi = 0.0, s.dur
        for _ in range(50):
            m = (lo + hi) / 2; lo, hi = (m, hi) if s._src(m) < src else (lo, m)
        return hi

# ---- hook (source = @nba clip, 30 fps)
H1 = Ramp(0.10, 3.20)                                   # wide, real speed: the cross, Johnson goes down
T_H2 = H1.dur                                           # 3.10: cut to the close baseline replay
R0 = 392                                                # replay picture starts here (0.5 s before the contact)
F_HIT = 407                                             # the contact: ball crossed, Johnson's ankle rolls
T_HIT = T_H2 + (F_HIT - R0) / FPS                       # 3.60 (commentator: "Down goes ...")
HIT_N = 3                                               # manga impact: 3 held B/W frames (hit-stop)
T_SLOW = T_HIT + HIT_N / FPS
SLOW_V = 0.25                                           # the stumble at 25 %
F_FRZ = 412                                             # Johnson going down, hand to the floor, fully lit
T_FRZ = T_SLOW + (F_FRZ - F_HIT) / FPS / SLOW_V         # ~4.37
HK_AUD = [(0.10, 3.20), (13.00, 17.62)]                 # wide's own sound, then "Down goes Johnson." ... "Too much sauce."
T_U = round(sum(b - a for a, b in HK_AUD) * FPS) / FPS  # whip to Coach
# ---- Coach (unchanged from v6)
U1 = Ramp(12 / 30, 36 / 30)
U2 = Ramp(36 / 30, 50 / 30, 1.0, 0.5, 0.0, 0.30)
A_P = U1.dur + U2.dur
INS = 0.80                                              # NBA crowd roar on Simon's freeze (v6: 0.50) -> the badge gets ~1 s to read
A_OUT = 2.20
A_REP = 193 / 30
T_RES = T_U + A_P + INS
def a2t(a): return T_U + a if a <= A_P else T_RES + (a - A_P)
A_END = 9.00
def _u5(v1): return Ramp(16 / 30, 53.9 / 30, 0.70, v1, 20 / 30 / 0.70, 0.35)
_lo, _hi = 0.1, 1.0
for _ in range(40):
    _m = (_lo + _hi) / 2; _lo, _hi = (_m, _hi) if _u5(_m).dur > A_END - A_REP else (_lo, _m)
U5 = _u5(_hi)
TOTAL = a2t(A_END)
T_F2 = T_U + A_P                                        # Simon freeze
T_SLAM = T_U + U1.dur + U2.t_of(43.5 / 30)              # Simon's hips hit the floor (take A f43-44)
assert 1.46 <= A_P <= 1.85, A_P

def shot(t):
    """-> (src, frame_float, kind, local)"""
    if t < T_H2: return "hk", H1(t) * 30, "wide", t
    if t < T_HIT: return "hk", R0 + (t - T_H2) * FPS, "replay", t - T_H2
    if t < T_SLOW: return "hk", float(F_HIT), "impact", t - T_HIT
    if t < T_FRZ: return "hk", F_HIT + (t - T_SLOW) * FPS * SLOW_V, "slowhk", t - T_SLOW
    if t < T_U: return "hk", float(F_FRZ), "F1", t - T_FRZ
    a_t = t - T_U
    if a_t < U1.dur: return "ug", U1(a_t) * 30, "play", a_t
    if a_t < A_P: return "ug", U2(a_t - U1.dur) * 30, "slow", a_t - U1.dur
    if t < a2t(A_OUT): return "ug", 50.0, "F2", t - T_F2
    a = A_P + (t - T_RES)
    if a < A_REP: return "ug", max(a * 30, 74.0), "lesson", a          # hold the first OUTDOOR frame under the whip-in (v6 flashed 2-3 indoor frames f66-73 here)
    return "ug", min(U5(a - A_REP) * 30, 53.0), "end", a - A_REP   # never blend f54 (its emoji stickers ghosted in v6)

# ======================================================================= frames
_img = {}
def raw(src, f):
    key = (src, f)
    if key not in _img:
        if src == "hk": p = f"{S}/ship_work/03crime/hk_clean/{f:04d}.jpg"
        elif 12 <= f <= 38: p = f"{N1}/ugc/{f:04d}.jpg"
        elif 80 <= f <= 131: p = f"{N1}/work/cardL/{f:04d}.png"
        else: p = f"{N1}/ug/{f:04d}.jpg"
        im = cv2.imread(p)
        if src == "ug": im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
        _img[key] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
        if len(_img) > 30: _img.pop(next(iter(_img)))
    return _img[key]
_flow = {}; DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flows(src, f):
    key = (src, f)
    if key not in _flow:
        a = cv2.cvtColor(raw(src, f).astype(np.uint8), cv2.COLOR_RGB2GRAY); b = cv2.cvtColor(raw(src, f + 1).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        a2, b2 = cv2.resize(a, None, fx=.5, fy=.5), cv2.resize(b, None, fx=.5, fy=.5)
        f01 = cv2.resize(DIS.calc(a2, b2, None), (a.shape[1], a.shape[0])) * 2
        f10 = cv2.resize(DIS.calc(b2, a2, None), (a.shape[1], a.shape[0])) * 2
        _flow[key] = (f01, f10)
        if len(_flow) > 4: _flow.pop(next(iter(_flow)))
    return _flow[key]
def frame(src, fl, interp):
    f0 = int(math.floor(fl + 1e-6)); x = fl - f0
    if not interp or x < 0.08: return raw(src, f0)
    if x > 0.92: return raw(src, f0 + 1)
    I0, I1 = raw(src, f0), raw(src, f0 + 1); f01, f10 = flows(src, f0)
    ft0 = -x * (1 - x) * f01 + x * x * f10; ft1 = (1 - x) ** 2 * f01 - x * (1 - x) * f10
    h, w = I0.shape[:2]; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    w0 = cv2.remap(I0, gx + ft0[..., 0], gy + ft0[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w1 = cv2.remap(I1, gx + ft1[..., 0], gy + ft1[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return w0 * (1 - x) + w1 * x

def zoom_img(img, z, c):
    if abs(z - 1) < 1e-3: return img
    return cv2.warpAffine(img, cv2.getRotationMatrix2D(c, 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def zpt(p, z, c): return (c[0] + (p[0] - c[0]) * z, c[1] + (p[1] - c[1]) * z)

# ======================================================================= masks
def load_masks(d, key0, scale=1.0):
    tr = json.load(open(f"{d}/track.json")); out = {}
    for i in range(len(tr["times"])):
        m = cv2.imread(f"{d}/mask_{i:05d}.png", 0).astype(np.float32) / 255
        if scale != 1.0: m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        out[key0 + i] = cv2.GaussianBlur(m, (0, 0), 1.5)
    return out
M_SI = load_masks(f"{N1}/work/sam_simon", 43, 1.5)        # Coach frames 43..51 (Simon), SAM 2 (existing)
_jo = cv2.imread(f"{OUTD}/jo412_mask.png", 0).astype(np.float32) / 255     # Johnson @ f412 (mediapipe pose seg., 1 frame)
_jo = (cv2.GaussianBlur(_jo, (0, 0), 3) > 0.5).astype(np.float32)
_jo = cv2.morphologyEx(_jo, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
M_JO412 = cv2.GaussianBlur(_jo, (0, 0), 1.5)

def spotlight(img, m, p, local, glow_k=1.0):
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    bg = (img * (1 - 0.72 * p) + gray * 0.72 * p) * (1 - 0.45 * p)
    bg = cv2.GaussianBlur(bg, (0, 0), 0.7 + 4.0 * p)
    if glow_k > 0:
        pulse = 1.0 + 0.22 * math.sin(local * 2 * math.pi * 1.6)
        glow = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((23, 23), np.uint8)), (0, 0), 17) * 1.5 * p * pulse * glow_k, 0, 1)
        bg = bg * (1 - glow[..., None]) + np.array(YEL, np.float32) * glow[..., None]
    return bg * (1 - m[..., None]) + img * m[..., None]

# ======================================================================= type (v6, unchanged)
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def word(text, size, color="white", stroke=0):
    def run_txt(txt):
        col = vk.COL.get(color, vk.COL["white"]); f = ImageFont.truetype(FB, size); bb = f.getbbox(txt, stroke_width=stroke)
        im = Image.new("RGBA", (bb[2] + 2 * stroke + 4, int(size * 1.25) + 2 * stroke), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((stroke, stroke + int(size * 0.05)), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        return im
    def mk():
        runs, buf = [], ""
        for ch in text:
            if ord(ch) in (0xFE0F, 0x200D): continue
            if vk.is_emoji(ch):
                if buf.strip(): runs.append(run_txt(buf.rstrip()))
                buf = ""; runs += vk.run_imgs(ch, size, (255, 255, 255, 255))
            else: buf += ch
        if buf.strip(): runs.append(run_txt(buf))
        gap = int(size * 0.18); w = sum(r.width for r in runs) + gap * (len(runs) - 1); h = max(r.height for r in runs)
        im = Image.new("RGBA", (w + 48, h + 48), (0, 0, 0, 0)); x = 24
        for r in runs: im.alpha_composite(r, (x, 24 + (h - r.height) // 2)); x += r.width + gap
        sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(im.split()[3].point(lambda v: int(v * 0.65)))
        o = Image.new("RGBA", (im.width + 16, im.height + 16), (0, 0, 0, 0))
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (6, 10)); o.alpha_composite(im, (0, 0)); return o
    return cached(("w", text, size, color, stroke), mk)
def paste(fr, im, cx, cy, a=1.0, sc=1.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def line_words(words, gap=-44, maxw=1000, stroke=0):
    ims = [word(t, s, c, stroke) for t, s, c in words]
    tot = sum(i.width for i in ims) + gap * (len(ims) - 1); k = min(1.0, maxw / tot)
    if k < 0.999: ims = [i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS) for i in ims]; gap *= k
    tot = sum(i.width for i in ims) + gap * (len(ims) - 1); x = -tot / 2; xs = []
    for i in ims: xs.append(x + i.width / 2); x += i.width + gap
    return ims, xs
def phrase(fr, lines, t_in, t_out, tt, y0, cx=W / 2, maxw=1000, stroke=7, hero_k=None, exit_d=0.0):
    if not (t_in <= tt < t_out + exit_d): return
    dy_out = 0.0; a_out = 1.0
    if tt >= t_out:
        q = ease("accelExit", (tt - t_out) / exit_d); dy_out = -140 * q; a_out = 1 - q
    y = y0; k = 0
    for ln in lines:
        ims, xs = cached(("ph", str(ln), stroke, maxw), lambda: line_words(ln, gap=-50, maxw=maxw, stroke=stroke))
        for im, x in zip(ims, xs):
            age = tt - t_in - (k * 3) / FPS
            if age >= 0:
                p = ease("snapSettle" if k == hero_k else "softLand", age / (12 / FPS))
                paste(fr, im, cx + x, y + 40 * (1 - p) + dy_out, a=(0.2 + 0.8 * clamp(age / (5 / FPS))) * a_out)
            k += 1
        y += int(ln[0][1] * 1.13)

# ======================================================================= whips (v6)
def whip_amount(tt, c, out_d=0.2, in_d=0.27):
    if c - out_d <= tt < c:
        p = ease("accelExit", (tt - (c - out_d)) / out_d); return -p * W * 0.18, 3 + p * 135
    if c <= tt < c + in_d:
        q = ease("whip", (tt - c) / in_d); return (1 - q) * W * 0.18, (1 - q) * 140
    return 0.0, 0.0
def apply_whip(img, dx, k):
    if abs(dx) < 0.5 and k < 2: return img
    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    k = int(k) | 1
    return cv2.blur(img, (k, 1)) if k > 2 else img
WHIPS = [T_U, a2t(A_OUT)]

# ======================================================================= VFX layers
KIT = "/path/to/sick-editing/assets/props_ink"
def _shadow(im, off=10, blur=10, a=0.45):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    al = im.split()[3].point(lambda v: int(v * a))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (2 * blur, 2 * blur), al)
    return sh.filter(ImageFilter.GaussianBlur(blur)), 2 * blur - off
def amul(im, a):
    if a >= 0.999: return im
    return Image.fromarray((np.asarray(im).astype(np.float32) * [1, 1, 1, max(0.0, a)]).astype(np.uint8), "RGBA")

# (1) sneaker smoke off Harden's explosive first step in the live wide (push-off foot, src f48 = 1.50 s)
T_SMOKE = 1.60
SMOKE_SRC = (320, 1003)                                 # his lead-foot plant as he explodes past Johnson; smoke trails BEHIND the shoe
SMOKE = Sakuga("fx-puffs", theme="ink", x=0, y=0, scale=0.60, t_in=T_SMOKE, words=False, set={"dir": 1})
SMOKE.anchor = (200 * 3, 400 * 3)
def wide_zoom(tt): return 1.16 + 0.10 * ease("glide", tt / T_H2), (260, 980)

# (2) manga impact on the contact (3 held B/W frames) + the ANKLES bone bar that drains on real stumble frames
IMPACT_C = (700, 1220)                                  # speed lines converge on Johnson's ankles (f407)
T_HIT2 = T_SLOW + (409 - F_HIT) / FPS / SLOW_V          # knee buckles
T_HIT3 = T_SLOW + (411 - F_HIT) / FPS / SLOW_V          # hand goes to the floor
T_SNAP = T_FRZ - 0.02
BAR = BoneBar(hits=[(T_HIT, 0.45), (T_HIT2, 0.85), (T_HIT3, 1.0)], t_in=T_H2 + 0.12, snap_t=T_SNAP, scale=0.86)
_HEAD = [(392, 775, 590), (395, 751, 579), (399, 772, 633), (401, 799, 669), (405, 812, 684), (407, 830, 680),
         (409, 865, 682), (411, 905, 684), (412, 933, 714)]   # Johnson's nose (mediapipe), source px
def head_at(fl):
    fs = [h[0] for h in _HEAD]
    return float(np.interp(fl, fs, [h[1] for h in _HEAD])), float(np.interp(fl, fs, [h[2] for h in _HEAD]))
def bar_pos(fl):
    hx, hy = head_at(fl)
    return min(hx - 10, 850), hy - 228

# (3) crime scene on the freeze (Kai's BANGER): tape 4.50 (clipboard timing), chalk, cone 1, CASE OPEN on "sauce"
T_IN = 4.50; T_OUT = 7.40; OUT_D = 0.26
_tape = Image.open(f"{KIT}/tape_crime_scene.png").convert("RGBA"); _tape = _tape.resize((int(_tape.width * 126 / _tape.height), 126), Image.LANCZOS)
TAPE_TOP = _tape.rotate(6.2, expand=True, resample=Image.BICUBIC)
TAPE_BOT = _tape.rotate(4.8, expand=True, resample=Image.BICUBIC)
_cone = Image.open(f"{KIT}/cone_1.png").convert("RGBA"); CONE = _cone.resize((int(_cone.width * 132 / _cone.height), 132), Image.LANCZOS)
_cone2 = Image.open(f"{KIT}/cone_2.png").convert("RGBA"); CONE2 = _cone2.resize((int(_cone2.width * 120 / _cone2.height), 120), Image.LANCZOS)
_open = Image.open(f"{KIT}/stamp_case_open.png").convert("RGBA"); OPEN = _open.resize((440, int(_open.height * 440 / _open.width)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
_STAMP = Image.open(f"{KIT}/stamp_case_closed.png").convert("RGBA")
_STAMP = _STAMP.resize((460, int(_STAMP.height * 460 / _STAMP.width)), Image.LANCZOS)
T_TAPE1, T_TAPE2, T_CHALK, T_CONE, T_WIT, T_OPEN = T_IN, T_IN + 0.12, 4.90, 5.55, 6.25, 6.82
WIT_TAG, WIT_HOLE = ink_tag("WITNESS")                  # the ref, standing right there (pause bait)
WIT_PIN = (196, 1196)                                   # the ref's left shoulder at f412 (source px)
CHALK = Chalk(M_JO412, t0=T_CHALK, dur=0.50, offset=14, width=12)
CONE_SRC = (975, 1345)                                  # beside his right ankle (f412: ankle at 916,1289)
OPEN_XY = (785, 400)                                    # where the bone bar was: top-right, clear of Harden's head
def f1_zoom(tt): return 1.0 + 0.08 * ease("cruise", (tt - T_FRZ) / (T_U - T_FRZ)), (1040, 980)   # push anchored at Johnson: he never slides further off the right edge
def out_k(tt): return ease("accelExit", clamp((tt - T_OUT) / OUT_D))

def freeze_plate(img, tt):
    """things attached to the frozen picture (zoom with it): chalk + cone 1"""
    lay = CHALK.layer(tt)
    ok = out_k(tt)
    if lay is not None:
        a = lay[..., 3:4].astype(np.float32) / 255 * (1 - ok)
        img = img * (1 - a) + lay[..., :3].astype(np.float32) * a
    if tt >= T_CONE:
        age = tt - T_CONE
        u = clamp(age / 0.16); dy = -150 * (1 - u * u)            # drop, then a small squash
        sq = 1.0 + (0.18 * math.sin(clamp((age - 0.16) / 0.14) * math.pi) if age > 0.16 else 0.0)
        im = CONE.resize((int(CONE.width * sq), int(CONE.height / sq)), Image.LANCZOS)
        im = amul(im, (1 - ok) * clamp(age / (2 / FPS)))
        sh, d = _shadow(im, 6, 6, 0.40)
        pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
        x, y = int(CONE_SRC[0] - im.width / 2), int(CONE_SRC[1] - im.height + dy)
        pil.alpha_composite(sh, (x - d, int(CONE_SRC[1] - im.height) - d + 4)); pil.alpha_composite(im, (x, y))
        img = np.asarray(pil.convert("RGB")).astype(np.float32)
    if tt >= T_WIT:                                      # WITNESS tag drops onto the ref's shoulder and swings (damped)
        age = tt - T_WIT
        u = clamp(age / 0.14); dy = -120 * (1 - u * u)
        ang = 0.0 if age < 0.14 else 14 * math.exp(-(age - 0.14) * 5.5) * math.cos((age - 0.14) * 14)
        ang += -6
        im = WIT_TAG.rotate(-ang, center=WIT_HOLE, resample=Image.BICUBIC)
        im = amul(im, (1 - ok) * clamp(age / (2 / FPS)))
        pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
        pil.alpha_composite(im, (int(WIT_PIN[0] - WIT_HOLE[0]), int(WIT_PIN[1] - WIT_HOLE[1] + dy)))
        img = np.asarray(pil.convert("RGB")).astype(np.float32)
    return img

def scene_props(fr, tt):
    """screen-space crime-scene props on the freeze: tape + CASE OPEN"""
    shake = (0, 0)
    if not (T_IN <= tt < T_OUT + OUT_D): return shake
    ok = out_k(tt)
    for t0, band, y in ((T_TAPE1, TAPE_TOP, 185), (T_TAPE2, TAPE_BOT, 1640)):
        if tt < t0: continue
        q = ease("softLand", clamp((tt - t0) / 0.30))
        x = int((-band.width - 40) * (1 - q) + (W / 2 - band.width / 2) * q + (W + 80) * ok)
        sh, d = _shadow(band, 8, 8, 0.35); yy = int(y - band.height / 2)
        fr.alpha_composite(sh, (x - d, yy - d + 8)); fr.alpha_composite(band, (x, yy))
    if tt >= T_OPEN - 3 / FPS:
        k = (tt - (T_OPEN - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = OPEN.resize((int(OPEN.width * sc), int(OPEN.height * sc)), Image.LANCZOS)
        im = amul(im, 1 - ok)
        fr.alpha_composite(im, (int(OPEN_XY[0] - im.width / 2), int(OPEN_XY[1] - im.height / 2)))
        age = tt - T_OPEN
        if 0 <= age < 0.30: shake = (9 * math.sin(age * 40) * (1 - age / 0.30), 6 * math.sin(age * 33) * (1 - age / 0.30))
    return shake

# (4) Simon hits the floor: ground slam (sakuga ink smoke crater + cubes + rays) at the contact point
SLAM_SRC = (455, 1735)                                  # the floor under his hips (take A f43-44)
SLAM = Sakuga("fx-slam", theme="ink", x=0, y=0, scale=0.80, t_in=T_SLAM, words=False, set={"k": 0.62})
SLAM.anchor = (180 * 3, 400 * 3)
# (5) the badge Coach earns (lands on the freeze, on the inserted NBA crowd roar, between his words)
T_BADGE = T_F2 + 0.06
BADGE = SheriffBadge("ANKLE ASSASSIN", t_in=T_BADGE, t_out=a2t(A_OUT) - 0.36, scale=0.74)
BADGE_XY = (540, 395)

# (6) the end: CASE CLOSED on "shoe" (v6 frame)
T_STAMP = a2t(8.18)                                     # lands as "shoe?" ends (16.70 in the mix), not inside the word
T_SIMON2 = a2t(A_REP) + U5.t_of(42.5 / 30)              # Simon hits the floor again in the slow re-show
T_TAPE_END = T_SIMON2                                   # callback: the crime tape returns (top band only, feet stay clear)
def end_props(fr, tt):
    shake = (0, 0)
    if tt >= T_TAPE_END:
        q = ease("softLand", clamp((tt - T_TAPE_END) / 0.30))
        band = TAPE_TOP; x = int((-band.width - 40) * (1 - q) + (W / 2 - band.width / 2) * q)
        sh, d = _shadow(band, 8, 8, 0.35); yy = int(185 - band.height / 2)
        fr.alpha_composite(sh, (x - d, yy - d + 8)); fr.alpha_composite(band, (x, yy))
    if tt >= T_STAMP - 3 / FPS:
        k = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = _STAMP.resize((int(_STAMP.width * sc), int(_STAMP.height * sc)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
        cx, cy = 820, 440
        fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        age = tt - T_STAMP
        if 0 <= age < 0.30: shake = (9 * math.sin(age * 40) * (1 - age / 0.30), 6 * math.sin(age * 33) * (1 - age / 0.30))
    return shake

# ======================================================================= render one frame
def render(n):
    tt = n / FPS
    src, fl, kind, local = shot(tt)
    interp = kind in ("slow", "end", "slowhk")
    img = frame(src, fl, interp) if kind not in ("F1", "F2", "impact") else raw(src, int(round(fl)))
    z, zc = 1.0, (W / 2, H / 2)
    shake = (0, 0)
    if kind == "wide":
        z, zc = wide_zoom(tt)
    if kind == "impact":                                   # 3 held frames: inverted -> stark -> stark + punch
        ph = int(round(local * FPS))
        img = impact_bw(img, phase=0 if ph == 0 else 1, center=IMPACT_C, seed=3 + ph)
        z, zc = (1.0, (W / 2, H / 2)) if ph == 0 else (1.03 + 0.02 * ph, IMPACT_C)
    if kind == "slowhk":
        z, zc = 1.0 + 0.03 * ease("softInOut", local / (T_FRZ - T_SLOW)), (860, 960)
        if local < 0.30: shake = (10 * math.sin(local * 38) * (1 - local / 0.30), 7 * math.sin(local * 31) * (1 - local / 0.30))
    if kind == "F1":
        p = clamp(local / 0.35)
        img = spotlight(img, M_JO412, p * (1 - out_k(tt)), local, glow_k=0.0)
        img = freeze_plate(img, tt)
        z, zc = f1_zoom(tt); z *= 1.03
    if kind == "slow" and src == "ug":
        z = 1.0 + 0.04 * ease("softInOut", local / U2.dur); zc = (420, 1400)
    if kind == "F2":
        z = 1.04 + 0.09 * clamp(local / (a2t(A_OUT) - T_F2)); zc = (330, 1640)
        img = spotlight(img, M_SI[50], clamp(local / 0.30), local)
    if kind == "end":
        z = 1.0 + 0.05 * ease("glide", local / (A_END - A_REP)); zc = (600, 1350)
    img = zoom_img(img, z, zc)
    for c in WHIPS:
        dx, k = whip_amount(tt, c)
        if dx or k > 2: img = apply_whip(img, dx, k)
    # ---- VFX attached to positions in the picture (after zoom, positions mapped through it)
    if kind == "wide" and SMOKE.index(tt) is not None:
        sx, sy = zpt(SMOKE_SRC, z, zc); SMOKE.x, SMOKE.y = sx, sy; SMOKE.scale = 0.60 * z / 1.2
        img = SMOKE.over(img, tt)
    if src == "ug" and kind in ("play", "slow", "F2") and SLAM.index(tt) is not None:
        sx, sy = zpt(SLAM_SRC, z, zc); SLAM.x, SLAM.y = sx, sy
        SLAM.opacity = 1 - clamp((tt - (T_F2 - 0.10)) / 0.22)      # the smoke clears before the badge lands
        base = img.copy(); img = SLAM.over(img, tt)
        k = int(round(min(max(fl, 43), 51)))                       # Simon's own SAM 2 mask: the smoke bursts from BEHIND him
        mz = zoom_img(M_SI[k], z, zc)[..., None]
        img = img * (1 - mz) + base * mz
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    # ---- the ANKLES bone bar rides above Johnson's head from the replay cut to the snap
    if T_H2 <= tt < T_U:
        bfl = fl if kind != "F1" else float(F_FRZ)
        bx, by = bar_pos(bfl)
        if kind in ("F1", "slowhk", "impact"): bx, by = zpt((bx, by), z, zc)
        im, xy = BAR.layer(tt, bx, by)
        if im is not None: fr.alpha_composite(im, xy)
    sh1 = scene_props(fr, tt)
    if sh1 != (0, 0): shake = sh1
    # ---- badge
    im, xy = BADGE.layer(tt, *BADGE_XY)
    if im is not None: fr.alpha_composite(im, xy)
    sh2 = end_props(fr, tt)
    if sh2 != (0, 0): shake = sh2
    if shake != (0, 0):                                  # smooth damped shake (~6 Hz, never a 1-frame jolt), edges reflected
        a = cv2.warpAffine(np.asarray(fr), np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = Image.fromarray(a)
    # ---- words (v6 lines, unchanged; THREE STEPS. now leaves before the badge lands)
    phrase(fr, [[("His ankles filed", 104, "white")], [("a ", 104, "white"), ("police report.", 104, "yellow")]],
           2 / FPS, 1.95, tt, 330, hero_k=2)
    phrase(fr, [[("Cross it with", 112, "white")]], a2t(0.02), a2t(0.62), tt, 400)
    phrase(fr, [[("THREE STEPS.", 132, "yellow")]], a2t(0.62), T_F2 - 0.12, tt, 400, hero_k=0, exit_d=0.12)
    phrase(fr, [[("did someone", 84, "white")], [("lose a ", 84, "white"), ("SHOE?", 84, "yellow")]],
           a2t(7.10), TOTAL + 1, tt, 345, cx=300, maxw=520)
    return np.asarray(fr.convert("RGB"))

# ======================================================================= audio (v6, unchanged)
def build_audio(path):
    import soundfile as sf
    hk, sr = sf.read(f"{WD}/hk48.wav", dtype="float32"); ug, sr2 = sf.read(f"{WD}/ug48.wav", dtype="float32")
    assert sr == sr2 == 48000
    n = int(round(TOTAL * sr)); out = np.zeros((n, 2), np.float32)
    def put(buf, s0, s1, t0, gain=1.0, fade=0.03):
        seg = buf[int(s0 * sr):int(s1 * sr)].copy() * gain
        f = int(fade * sr); r = np.linspace(0, 1, f)[:, None]
        seg[:f] *= r; seg[-f:] *= r[::-1]
        i0 = int(round(t0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    def rms(x): return float(np.sqrt((x ** 2).mean()))
    g_hk = rms(ug[:int(8.6 * sr)]) / rms(hk[int(3 * sr):int(15 * sr)]) * 0.9
    t = 0.0
    for a, b in HK_AUD: put(hk, a, b, t, g_hk); t += b - a
    seg = ug[:int(A_P * sr)].copy(); d0 = int((A_P - 0.26) * sr)
    if A_P - 0.26 < 1.44: d0 = int(1.46 * sr)
    env = np.ones(len(seg), np.float32); k = len(seg) - d0
    if k > 0: env[d0:] = np.interp(np.arange(k), [0, int(0.05 * sr), k], [1, 0.32, 0.32])
    seg *= env[:, None]
    f = int(0.01 * sr); seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i0 = int(round(T_U * sr)); out[i0:i0 + len(seg)] += seg
    put(hk, 14.50, 14.50 + INS + 0.06, T_U + A_P, g_hk * 1.3, fade=0.02)
    seg = ug[int(A_P * sr):].copy(); f = int(0.04 * sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
    i0 = int(round(T_RES * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    c0 = a2t(8.20); seg = hk[int(14.50 * sr):int((14.50 + TOTAL - c0) * sr)].copy() * g_hk
    env = np.interp(np.arange(len(seg)) / sr, [0, T_STAMP - c0, TOTAL - c0], [0.0, 1.0, 0.8]).astype(np.float32)
    i0 = int(round(c0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += (seg * env[:, None])[:i1 - i0]
    f = int(0.12 * sr); out[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(path, out, sr)

TIMES = dict(T_H2=T_H2, T_HIT=T_HIT, T_SLOW=T_SLOW, T_HIT2=T_HIT2, T_HIT3=T_HIT3, T_FRZ=T_FRZ, T_SNAP=T_SNAP, T_TAPE1=T_TAPE1,
             T_CHALK=T_CHALK, T_CONE=T_CONE, T_WIT=T_WIT, T_OPEN=T_OPEN, T_U=T_U, T_SLAM=T_SLAM, T_F2=T_F2, T_BADGE=T_BADGE,
             T_OUT2=a2t(A_OUT), T_SIMON2=T_SIMON2, T_STAMP=T_STAMP, TOTAL=TOTAL, T_SMOKE=T_SMOKE)

# ======================================================================= main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{OUTD}/hb.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--sheet", default=f"{HB}/chk/stills.jpg")
    ap.add_argument("--noaudio", action="store_true")
    A = ap.parse_args()
    print(" ".join(f"{k} {v:.2f}" for k, v in TIMES.items()), flush=True)
    if A.still:
        ims = []
        for t in [float(x) for x in A.still.split(",")]:
            im = Image.fromarray(render(int(round(t * FPS)))).resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(A.sheet); sys.exit()
    wav = f"{OUTD}/hb_audio.wav"; build_audio(wav)
    json.dump(TIMES, open(f"{OUTD}/times.json", "w"), indent=1)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if not A.noaudio: cmd += ["-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav]
    cmd += ["-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    if not A.noaudio: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
