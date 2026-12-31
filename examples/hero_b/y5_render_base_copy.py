"""Y2 — "Harden drops Wesley Johnson" -> Coach Ankle Insurance.
Hook lands (real-speed wide -> commentator "Down goes Johnson." on the baseline replay -> overhead replay ramp to 35% ->
freeze + SAM spotlight + yellow feet ellipse + claim form) -> whip -> Coach's 3-step cross on Simon -> SAME freeze/ellipse
-> his outdoor lesson (his own 1-2-3 / Pap labels, his voice) -> his replay -> Simon falls in slow-mo, the claim form
returns and gets CLAIM DENIED. Coach's track runs in order, never cut inside speech (one join in a music-only pause).
Usage: python3 y2_render.py [--still t1,t2,...] [--scale 0.5] [--out path]"""
import sys, os, math, json, argparse, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
sys.path[:0] = [R, f"{R}/edits", f"{R}/vfx"]
import vidkit as vk
from eases import EASES
from doc_cards import claim_form
sys.path.insert(0, "/path/to/sick-editing/scripts/vfx/props_v2")
from prop_layer import PropSeq, stack

S = "/path/to/work"; WD = f"{S}/blind/Y2"; OD5 = f"{S}/ship_work/03v5"; N1 = f"{S}/v2/N1"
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

# ---- hook (source = @nba clip, 30 fps, seconds)
H1 = Ramp(0.10, 3.20)                                   # wide, real speed: the cross, Johnson goes down
H2 = Ramp(13.00, 13.95)                                 # baseline replay, real speed: "Down goes Johnson."
F1_SRC = 373 / 30                                       # overhead freeze frame (Johnson falling back)
H3 = Ramp(11.55, F1_SRC, 1.0, 0.35, 0.40, 0.30)         # overhead replay: 100% -> 35%
T_H2 = H1.dur; T_H3 = T_H2 + H2.dur; T_F1 = T_H3 + H3.dur
# the hook's audio: the wide's own sound [0.10-3.20] (cut before "Rockets on the other side." at 3.30), then the replays'
# real commentary, continuous: "Down goes Johnson." ... "Too much sauce." [13.00-17.62]  -> T_U = where it ends
HK_AUD = [(0.10, 3.20), (13.00, 17.62)]
T_U = round(sum(b - a for a, b in HK_AUD) * FPS) / FPS  # whip to Coach
# ---- Coach (source = his post, 30 fps; a = his audio clock, 0 at T_U)
U1 = Ramp(12 / 30, 36 / 30)                             # take A: the cross ("Cross it with three steps.")
U2 = Ramp(36 / 30, 50 / 30, 1.0, 0.5, 0.0, 0.30)        # ramp into Simon going down
A_P = U1.dur + U2.dur                                   # his music-only pause (speech: "steps" ends <=1.44, "So" >=1.92)
INS = 0.50                                              # crowd roar inserted at the Simon freeze (audio rhyme)
A_OUT = 2.20                                            # whip to the outdoor lesson, picture src = a (his own sync)
A_REP = 193 / 30                                        # his replay (f177-193, clean) -> cut to take A
T_RES = T_U + A_P + INS                                 # his track resumes
def a2t(a): return T_U + a if a <= A_P else T_RES + (a - A_P)
A_END = 9.00
def _u5(v1): return Ramp(16 / 30, 53.9 / 30, 0.70, v1, 20 / 30 / 0.70, 0.35)
_lo, _hi = 0.1, 1.0                                     # take A again: the cross at 70%, then slow to the end frame
for _ in range(40):
    _m = (_lo + _hi) / 2; _lo, _hi = (_m, _hi) if _u5(_m).dur > A_END - A_REP else (_lo, _m)
U5 = _u5(_hi)
TOTAL = a2t(A_END)
T_SIMON2 = a2t(A_REP) + U5.t_of(42.5 / 30)              # Simon hits the floor in the slow re-show
assert 1.46 <= A_P <= 1.85, A_P

def shot(t):
    """-> (src, frame_float, geo, kind, local)"""
    if t < T_H2: return "hk", H1(t) * 30, "hk", "play", t
    if t < T_H3: return "hk", H2(t - T_H2) * 30, "hk", "play", t - T_H2
    if t < T_F1: return "hk", H3(t - T_H3) * 30, "hk", "slow", t - T_H3
    if t < T_U: return "hk", F1_SRC * 30, "hk", "F1", t - T_F1
    a_t = t - T_U
    if a_t < U1.dur: return "ug", U1(a_t) * 30, "ug", "play", a_t
    if a_t < A_P: return "ug", U2(a_t - U1.dur) * 30, "ug", "slow", a_t - U1.dur
    if t < a2t(A_OUT): return "ug", 50.0, "ug", "F2", t - (T_U + A_P)
    a = A_P + (t - T_RES)
    if a < A_REP: return "ug", a * 30, "ug", "lesson", a
    return "ug", U5(a - A_REP) * 30, "ug", "end", a - A_REP

# ======================================================================= frames
_img = {}
def raw(src, f):
    key = (src, f)
    if key not in _img:
        if src == "hk": p = f"{S}/ship_work/03crime/hk_clean/{f:04d}.jpg"   # "James Harden • 2018" LaMa-erased (v4)
        elif 12 <= f <= 38: p = f"{N1}/ugc/{f:04d}.jpg"            # "3 step Crossover" title patched out (v2 N1)
        elif 80 <= f <= 131: p = f"{N1}/work/cardL/{f:04d}.png"     # profile card LaMa-erased, his digits kept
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

# ======================================================================= SAM 2 masks
def load_masks(d, key0, scale=1.0):
    tr = json.load(open(f"{d}/track.json")); out = {}
    for i in range(len(tr["times"])):
        m = cv2.imread(f"{d}/mask_{i:05d}.png", 0).astype(np.float32) / 255
        if scale != 1.0: m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        out[key0 + i] = cv2.GaussianBlur(m, (0, 0), 1.5)
    return out
M_JO = load_masks(f"{WD}/sam_jo", 366)                    # @nba frames 366..374 (Johnson)
M_SI = load_masks(f"{N1}/work/sam_simon", 43, 1.5)        # Coach frames 43..51 (Simon)
def spotlight(img, m, p, local):
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    bg = (img * (1 - 0.72 * p) + gray * 0.72 * p) * (1 - 0.5 * p)
    bg = cv2.GaussianBlur(bg, (0, 0), 0.7 + 5.3 * p)
    pulse = 1.0 + 0.22 * math.sin(local * 2 * math.pi * 1.6)
    glow = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((23, 23), np.uint8)), (0, 0), 17) * 1.5 * p * pulse, 0, 1)
    bg = bg * (1 - glow[..., None]) + np.array(YEL, np.float32) * glow[..., None]
    return bg * (1 - m[..., None]) + img * m[..., None]
# feet ellipses (output px, before zoom): (cx, cy, rx, ry, angle)
FEET_JO = (835, 1385, 150, 105, -32)     # Johnson's feet as he falls back (overhead f373)
FEET_SI = (307, 1725, 183, 210, -10)     # Simon's shoes in the air (take A f50)

# ======================================================================= type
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
def rise_word(fr, im, cx, cy, age, hero=False, dy=46):
    if age < 0: return
    p = ease("snapSettle" if hero else "softLand", age / (12 / FPS))
    paste(fr, im, cx, cy + dy * (1 - p), a=0.2 + 0.8 * clamp(age / (5 / FPS)))
def phrase(fr, lines, t_in, t_out, tt, y0, cx=W / 2, maxw=1000, stroke=7, hero_k=None, exit_d=0.0):
    """lines: [[(text,size,color),...], ...]; words rise in 2-3 f apart; leave upward (accelExit) over exit_d, else hard-swap."""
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
def ellipse_draw(fr, cx, cy, rx, ry, ang, age, local, z=1.0):
    if age < 0: return
    p = ease("softLand", age / (12 / FPS)); sc = (1 + 0.035 * math.sin(local * 2 * math.pi * 1.6)) * z
    rx, ry = rx * sc, ry * sc
    ov = Image.new("RGBA", fr.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [(cx + rx * math.cos(math.radians(th)) * ca - ry * math.sin(math.radians(th)) * sa,
            cy + rx * math.cos(math.radians(th)) * sa + ry * math.sin(math.radians(th)) * ca)
           for th in np.linspace(-200, -200 + 360 * p, max(3, int(90 * p)))]
    od.line(pts, fill=YEL + (255,), width=12, joint="curve")
    glow = ov.filter(ImageFilter.GaussianBlur(10))
    fr.alpha_composite(glow); fr.alpha_composite(glow); fr.alpha_composite(ov)

# ======================================================================= whips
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

# ======================================================================= cards (one claim, filed twice)
T_STAMP = a2t(8.10)                                     # on "shoe" (same frame as Y2's CLAIM DENIED)
T_C2 = a2t(A_REP) + U5.t_of(38.5 / 30)                   # same moment Y2's card came back
CHALK = PropSeq(f"{S}/ship_work/03v4/seq_p1", 117)       # used ONLY for its tracked chalk line (white pixels), never frame 0
KIT = "/path/to/sick-editing/assets/props_ink"
_TAPE = Image.open(f"{KIT}/tape_crime_scene.png").convert("RGBA")
_TAPE = _TAPE.resize((int(_TAPE.width * 112 / _TAPE.height), 112), Image.LANCZOS)
_STAMP = Image.open(f"{KIT}/stamp_case_closed.png").convert("RGBA")
_STAMP = _STAMP.resize((460, int(_STAMP.height * 460 / _STAMP.width)), Image.LANCZOS)
def _shadow(im, off=10, blur=10, a=0.45):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    al = im.split()[3].point(lambda v: int(v * a))
    sh.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (2 * blur, 2 * blur), al)
    return sh.filter(ImageFilter.GaussianBlur(blur)), 2 * blur - off

# ---- Johnson crime scene on the CLIPBOARD'S timing (Kai: the old card timing was perfect): in 4.50, out 7.40-7.66
T_IN = T_H3 + 0.45; T_OUT = 7.40; OUT_D = 0.26
_tape = Image.open(f"{KIT}/tape_crime_scene.png").convert("RGBA"); _tape = _tape.resize((int(_tape.width * 126 / _tape.height), 126), Image.LANCZOS)
TAPE_TOP = _tape.rotate(6.2, expand=True, resample=Image.BICUBIC)          # ONE tape, no tiling seam
TAPE_BOT = _tape.rotate(4.8, expand=True, resample=Image.BICUBIC)
_cone = Image.open(f"{KIT}/cone_1.png").convert("RGBA"); CONE = _cone.resize((int(_cone.width * 120 / _cone.height), 120), Image.LANCZOS)
_open = Image.open(f"{KIT}/stamp_case_open.png").convert("RGBA"); OPEN = _open.resize((430, int(_open.height * 430 / _open.width)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
T_TAPE1, T_TAPE2, T_CONE, T_OPEN = T_IN, T_IN + 0.12, 6.55, 6.82
def f1_zoom(tt): return 1.04 + 0.13 * clamp((tt - T_F1) / (T_U - T_F1)), (880, 1250)
_zc = f1_zoom(T_CONE); CONE_PLATE = (_zc[1][0] + (560 - _zc[1][0]) / _zc[0], _zc[1][1] + (1385 - _zc[1][1]) / _zc[0])
def out_k(tt): return ease("accelExit", clamp((tt - T_OUT) / OUT_D))
def scene_props(fr, tt, n):
    shake = (0, 0)
    if not (T_IN <= tt < T_OUT + OUT_D): return shake
    ok = out_k(tt)
    for t0, band, y in ((T_TAPE1, TAPE_TOP, 185), (T_TAPE2, TAPE_BOT, 1640)):
        if tt < t0: continue
        q = ease("softLand", clamp((tt - t0) / 0.30))
        x = int((-band.width - 40) * (1 - q) + (W / 2 - band.width / 2) * q + (W + 80) * ok)
        sh, d = _shadow(band, 8, 8, 0.35); yy = int(y - band.height / 2)
        fr.alpha_composite(sh, (x - d, yy - d + 8)); fr.alpha_composite(band, (x, yy))
    if CHALK.active(n) and n > CHALK.n0:                 # tracked chalk only (white strokes in Johnson's area)
        fg = CHALK.rgba(n); rgb = fg[..., :3]; m = (rgb.min(axis=2) > 205) & (fg[..., 3] > 10)
        m[:840] = False; m[1590:] = False; m[:, :590] = False
        if m.any():
            a = (fg[..., 3] * m * (1 - ok)).astype(np.uint8)
            lay = np.dstack([rgb.astype(np.uint8), a]); fr.alpha_composite(Image.fromarray(lay, "RGBA"))
    a_exit = 1 - ok
    if tt >= T_CONE and T_F1 <= tt:
        k = clamp((tt - T_CONE) / (5 / FPS)); dy = int(-60 * (1 - ease("softLand", k)))
        z, zc = f1_zoom(min(tt, T_U)); px, py = zpt(CONE_PLATE, z, zc)
        im = CONE if a_exit >= 1 else Image.fromarray((np.asarray(CONE) * [1, 1, 1, a_exit]).astype(np.uint8), "RGBA")
        fr.alpha_composite(im, (int(px - im.width / 2), int(py - im.height + dy)))
    if tt >= T_OPEN - 3 / FPS:
        k = (tt - (T_OPEN - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = OPEN.resize((int(OPEN.width * sc), int(OPEN.height * sc)), Image.LANCZOS)
        if a_exit < 1: im = Image.fromarray((np.asarray(im) * [1, 1, 1, a_exit]).astype(np.uint8), "RGBA")
        fr.alpha_composite(im, (int(300 - im.width / 2), int(820 - im.height / 2)))
        age = tt - T_OPEN
        if 0 <= age < 0.22: shake = (int(8 * math.sin(age * 90) * (1 - age / 0.22)), int(5 * math.cos(age * 77) * (1 - age / 0.22)))
    return shake

def end_props(fr, tt):
    shake = (0, 0)
    if tt >= T_STAMP - 3 / FPS:                          # CASE CLOSED slams (same frame as Y2's stamp)
        k = (tt - (T_STAMP - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - ease("crashIn", clamp(k))) if k < 1 else 1.0
        im = _STAMP.resize((int(_STAMP.width * sc), int(_STAMP.height * sc)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
        cx, cy = 820, 440
        fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        age = tt - T_STAMP
        if 0 <= age < 0.25: shake = (int(9 * math.sin(age * 90) * (1 - age / 0.25)), int(6 * math.cos(age * 77) * (1 - age / 0.25)))
    return shake

# ======================================================================= render one frame
def render(n):
    tt = n / FPS
    src, fl, geo, kind, local = shot(tt)
    interp = kind in ("slow", "end") and not (src == "ug" and kind == "end" and fl < 0)
    img = frame(src, fl, interp) if kind not in ("F1", "F2") else raw(src, int(round(fl)))
    z, zc = 1.0, (W / 2, H / 2)
    spot = None
    if src == "hk" and kind == "play" and tt < T_H2:                       # slow push toward the cross
        z = 1.0 + 0.10 * ease("glide", tt / T_H2); zc = (520, 800)
    if kind == "slow" and src == "hk":
        z = 1.0 + 0.05 * ease("softInOut", local / H3.dur); zc = (835, 1150)
    if kind == "F1":
        z = 1.04 + 0.13 * clamp(local / (T_U - T_F1)); zc = (880, 1250)
        spot = (M_JO[373], clamp(local / 0.35), local, FEET_JO)
    if kind == "slow" and src == "ug":
        z = 1.0 + 0.04 * ease("softInOut", local / U2.dur); zc = (420, 1400)
    if kind == "F2":
        z = 1.04 + 0.09 * clamp(local / (a2t(A_OUT) - (T_U + A_P))); zc = (330, 1640)
        spot = (M_SI[50], clamp(local / 0.30), local, FEET_SI)
    if kind == "end":
        z = 1.0 + 0.05 * ease("glide", local / (A_END - A_REP)); zc = (600, 1350)
    if spot is not None:
        img = spotlight(img, spot[0], spot[1], spot[2])
    img = zoom_img(img, z, zc)
    for c in WHIPS:
        dx, k = whip_amount(tt, c)
        if dx or k > 2: img = apply_whip(img, dx, k)
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    if spot is not None:
        cx, cy, rx, ry, ang = spot[3]; px, py = zpt((cx, cy), z, zc)
        ellipse_draw(fr, px, py, rx, ry, ang, spot[2] - 0.05, spot[2], z)
    shake = scene_props(fr, tt, n)
    sh2 = end_props(fr, tt)
    if sh2 != (0, 0): shake = sh2
    if shake != (0, 0):
        fr = Image.fromarray(np.roll(np.asarray(fr), shake, axis=(1, 0)))
    # ---- words
    phrase(fr, [[("His ankles filed", 104, "white")], [("a ", 104, "white"), ("police report.", 104, "yellow")]],
           2 / FPS, 1.95, tt, 330, hero_k=2)
    phrase(fr, [[("Cross it with", 112, "white")]], a2t(0.02), a2t(0.62), tt, 400)
    phrase(fr, [[("THREE STEPS.", 132, "yellow")]], a2t(0.62), a2t(A_OUT) - 0.12, tt, 400, hero_k=0, exit_d=0.12)
    phrase(fr, [[("did someone", 84, "white")], [("lose a ", 84, "white"), ("SHOE?", 84, "yellow")]],
           a2t(7.10), TOTAL + 1, tt, 345, cx=300, maxw=520)
    return np.asarray(fr.convert("RGB"))

# ======================================================================= audio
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
    # loudness match: the @nba mix sits ~6 dB under Coach's track
    def rms(x): return float(np.sqrt((x ** 2).mean()))
    g_hk = rms(ug[:int(8.6 * sr)]) / rms(hk[int(3 * sr):int(15 * sr)]) * 0.9
    t = 0.0
    for a, b in HK_AUD: put(hk, a, b, t, g_hk); t += b - a
    # Coach: [0, A_P] with a -10 dB duck over his music-only pause before the freeze (silence before the hit)
    seg = ug[:int(A_P * sr)].copy(); d0 = int((A_P - 0.26) * sr)
    if A_P - 0.26 < 1.44: d0 = int(1.46 * sr)
    env = np.ones(len(seg), np.float32); k = len(seg) - d0
    if k > 0: env[d0:] = np.interp(np.arange(k), [0, int(0.05 * sr), k], [1, 0.32, 0.32])
    seg *= env[:, None]
    f = int(0.01 * sr); seg[-f:] *= np.linspace(1, 0, f)[:, None]
    i0 = int(round(T_U * sr)); out[i0:i0 + len(seg)] += seg
    put(hk, 14.50, 14.50 + INS + 0.06, T_U + A_P, g_hk * 1.3, fade=0.02)       # the @nba crowd on Simon's freeze
    seg = ug[int(A_P * sr):].copy(); f = int(0.04 * sr); seg[:f] *= np.linspace(0, 1, f)[:, None]
    i0 = int(round(T_RES * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += seg[:i1 - i0]
    # the @nba crowd swells back in under the end and peaks on the stamp (audio rhyme with Johnson's freeze)
    c0 = a2t(8.20); seg = hk[int(14.50 * sr):int((14.50 + TOTAL - c0) * sr)].copy() * g_hk
    env = np.interp(np.arange(len(seg)) / sr, [0, T_STAMP - c0, TOTAL - c0], [0.0, 1.0, 0.8]).astype(np.float32)
    i0 = int(round(c0 * sr)); i1 = min(n, i0 + len(seg)); out[i0:i1] += (seg * env[:, None])[:i1 - i0]
    f = int(0.12 * sr); out[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(path, out, sr)

# ======================================================================= main
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--still", default=""); ap.add_argument("--out", default=f"{WD}/y2.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true")
    A = ap.parse_args()
    print(f"T_H2 {T_H2:.2f} T_H3 {T_H3:.2f} T_F1 {T_F1:.2f} T_U {T_U:.2f} A_P {A_P:.3f} T_RES {T_RES:.2f} "
          f"out {a2t(A_OUT):.2f} rep {a2t(A_REP):.2f} SIMON2 {T_SIMON2:.2f} TOTAL {TOTAL:.2f}", flush=True)
    if A.still:
        ims = []
        for t in [float(x) for x in A.still.split(",")]:
            im = Image.fromarray(render(int(round(t * FPS)))).resize((360, 640)); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (360 * cols, 640 * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * 360, (i // cols) * 640))
        S_.save(f"{OD5}/stills.jpg"); sys.exit()
    wav = f"{OD5}/y5_audio.wav"; build_audio(wav)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS))
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav, "-vf", f"scale={ow}:{oh}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
