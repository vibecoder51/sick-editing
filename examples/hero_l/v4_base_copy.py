"""N7 v3 / ship 04 -- "Coach taught LeBron this" (RECEIPT bridge, Coach Accounts Receivable).
Spine: LeBron's SAVAGE fadeaway over Kris Murray (real speed, real call "James, the fadeaway... Yes sir!") -> swish
-> slow-mo replay ramp with SAM 2 yellow isolation glow -> freeze ("Long live the King!") -> COACH ACCOUNTS RECEIVABLE
invoice slides in: DATE NOV 20, 2022 (Coach's REAL post date, highlighter) BILL TO LeBron James, UNPAID stamp on "King!"
-> whip -> Coach's 2022 lesson in his own voice (high elbow / open hand / time your release), the same yellow glow freeze
on HIS release over a defender (rhyme) -> his swish on camera -> "Still unpaid."
Sources: @bleacherreport VIDEO_ID (frames in sonnet/N7/work/br), Coach VIDEO_ID (ug, LaMa ugc2,
TELEA ugc). SAM 2 masks in v3/N7/work/samA|B|C. Card: scripts/vfx/doc_cards.py receipt().
  python3 n7v3_render.py OUT.mp4            full render
  python3 n7v3_render.py --plan             timeline only
  python3 n7v3_render.py --preview 1.0,6.5  stills to v3/N7/test/pv_*.jpg
"""
import sys, os, json, math, subprocess, wave, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/path/to/sick-editing/scripts"
for p in (R, R + "/edits", R + "/vfx"): sys.path.insert(0, p)
import vidkit as vk
from eases import softLand, snapSettle, glide, whip, accelExit, gentleIn, softInOut, popOver, crashIn, cruise
from doc_cards import receipt

SP = "/path/to/work"
SW = f"{SP}/sonnet/N7/work"; V3 = f"{SP}/v3/N7"; WK = f"{V3}/work"; OD = f"{SP}/ship_work/04v4"
OUT = next((a for a in sys.argv[1:] if a.endswith(".mp4")), f"{SP}/deliverables/ship/04_receipt_lebron.mp4")
W, H, FPS = 1080, 1920, 30
YEL, NAVY = (255, 214, 10), (10, 16, 36)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
ZB = 2.06                                 # BR punch-in: window = src y 0..932 (BR's red caption outline starts ~y 955)
BR_YMAX = 944

# ------------------------------------------------------------------ timeline
S0 = 3.50                                 # Coach track starts here (gap after "...follow-through bruh."; "Instead" 3.56)
def ugsrc(s): return s - S0               # Coach-track second -> seconds after U0
SEGS = [("br", 245, 318, 1.0),            # 0 real speed: backdown, spin, fadeaway over Murray (release f318)
        ("br", 318, 404, 1.8),            # 1 camera follows the ball up to the rim: swish (net f386)
        ("brR", 282, 318, 1.0, 0.3),      # 2 replay: ramp 100% -> 30% into the release, glow builds
        ("brF", 318, None),               # 3 freeze + invoice (length set below)
        ("ug", 136, 156, None),           # 4 A  "Instead use your HIGH ELBOW"
        ("cl", 194, 214, None),           # 5 B  "...make sure your hand stays OPEN"
        ("ugR", 310, 320, 1.0, 0.35),     # 6 C  "Most importantly," ramp into his release over the defender
        ("ugF", 320, None),               # 7 C  freeze (same glow as LeBron)  "...time your release."
        ("ug", 150, 180, 0.6),            # 8 D  "And that's how you will" -> ball through the net
        ("ugE", 180, 1.10)]               # 9 E  end hold: ball under the net, Coach glow, "Still unpaid."
FREEZE_BR = 2.93
A_D = ugsrc(5.26); B_D = ugsrc(7.10) - A_D
C_D = ugsrc(9.10) - ugsrc(7.10)
def ramp_d(f0, f1, v0, v1): return (f1 - f0) / (FPS * (v0 + v1) / 2)
CR_D = ramp_d(310, 320, 1.0, 0.35)
SEGS[3] = ("brF", 318, FREEZE_BR)
SEGS[4] = ("ug", 136, 156, 20 / 30 / A_D)
SEGS[5] = ("cl", 194, 214, 20 / 30 / B_D)
SEGS[7] = ("ugF", 320, C_D - CR_D)

def seg_dur(s):
    if s[0] in ("brF", "ugF", "ugE"): return s[2]
    if s[0] in ("brR", "ugR"): return ramp_d(s[1], s[2], s[3], s[4])
    return (s[2] - s[1]) / FPS / s[3]
segT = []; t = 0.0
for s_ in SEGS:
    d = seg_dur(s_); segT.append((t, t + d)); t += d
TOTAL = t
U0 = segT[4][0]                            # cut to Coach (whip)
T_NET = segT[1][0] + (386 - 318) / FPS / 1.8
T_FRZ = segT[3][0]

def frame_at(tt):
    for i, (s, (a, b)) in enumerate(zip(SEGS, segT)):
        if a <= tt < b or i == len(SEGS) - 1:
            u = tt - a
            if s[0] in ("brF", "ugF", "ugE"): return i, float(s[1]), u
            if s[0] in ("brR", "ugR"):
                D = b - a
                return i, s[1] + FPS * (s[3] * u + (s[4] - s[3]) * u * u / (2 * D)), u
            return i, s[1] + u * FPS * s[3], u

# ------------------------------------------------------------------ sources
@functools.lru_cache(maxsize=24)
def load(kind, f):
    if kind == "br": p = f"{SW}/br/{f:04d}.jpg"
    else:
        p = f"{SW}/ugc2/c{f:04d}.jpg"
        if not os.path.exists(p): p = f"{SW}/ugc/c{f:04d}.jpg"
        if not os.path.exists(p): p = f"{SW}/ug/{f:04d}.jpg"
    return cv2.imread(p).astype(np.float32)
def src(kind, fpos):
    f0 = int(math.floor(fpos + 1e-6)); w = fpos - f0
    a = load(kind, f0)
    if w < 0.03: return a
    return a * (1 - w) + load(kind, f0 + 1) * w

def warp(img, cx, cy, Z, border=cv2.BORDER_REFLECT, interp=cv2.INTER_CUBIC):
    M = np.float32([[Z, 0, W / 2 - cx * Z], [0, Z, H / 2 - cy * Z]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=border), M
def clampcam(cx, cy, Z, sw, sh):
    hx, hy = W / 2 / Z, H / 2 / Z
    return min(max(cx, hx), sw - hx), min(max(cy, hy), sh - hy)
def sharpen(img, amt=0.55, sig=1.6):
    return cv2.addWeighted(img, 1 + amt, cv2.GaussianBlur(img, (0, 0), sig), -amt, 0)

CX = [(245, 470), (256, 450), (270, 470), (280, 560), (290, 640), (300, 790), (310, 780), (318, 650), (326, 520),
      (332, 470), (338, 500), (344, 300), (350, 285), (356, 320), (374, 380), (386, 420), (404, 430)]
def br_cx(f): return float(np.interp(f, [p[0] for p in CX], [p[1] for p in CX]))

# ------------------------------------------------------------------ masks (SAM 2)
def sam_mask(d, i, shape):
    p = f"{WK}/{d}/mask_{i:05d}.png"
    m = cv2.imread(p, 0)
    if m is None: return None
    m = cv2.resize(m, (shape[1], shape[0])).astype(np.float32) / 255.0
    m = np.clip((m - 0.22) / 0.36, 0, 1)                       # harden SAM's soft interior (no glow leaking inside)
    b = (m > 0.5).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    inv = (b == 0).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for k in range(1, n):                                       # fill enclosed holes
        x, y, bw, bh, a = st[k]
        if a < 6000 and x > 0 and y > 0 and x + bw < b.shape[1] and y + bh < b.shape[0]: b[lab == k] = 1
    m = np.maximum(m, b.astype(np.float32))
    return cv2.GaussianBlur(m, (0, 0), 1.4)
@functools.lru_cache(maxsize=40)
def mask_br(f):          # LeBron; samA starts at f286
    return sam_mask("samA", int(np.clip(f - 286, 0, 32)), (1350, 1080))
@functools.lru_cache(maxsize=20)
def mask_ugB(f):         # Coach on the shot over the defender; samB starts at F310
    return sam_mask("samB", int(np.clip(f - 310, 0, 16)), (1920, 1080))
@functools.lru_cache(maxsize=4)
def mask_ugC(f):         # Coach at the make; samC starts at F176
    return sam_mask("samC", int(np.clip(f - 176, 0, 6)), (1920, 1080))
yy, xx = np.mgrid[0:1920, 0:1080]
RIM_KEEP = np.clip(1.45 - np.hypot(xx - 770, (yy - 585) * 1.15) / 215, 0, 1).astype(np.float32)
byy, bxx = np.mgrid[0:1350, 0:1080]
BALL_KEEP_BR = np.clip(1.6 - np.hypot(bxx - 650, byy - 105) / 70, 0, 1).astype(np.float32)   # ball at the release f318
BALL_END = (782, 640)
BALL_KEEP_C = np.clip(1.6 - np.hypot(xx - 356, yy - 444) / 80, 0, 1).astype(np.float32)   # his ball at the release F320
RING = {int(k): v for k, v in json.load(open(f"{SW}/ring.json")).items()}
def ring_at(fpos):
    f0 = int(math.floor(fpos)); w = fpos - f0
    if f0 in RING and f0 + 1 in RING: return [RING[f0][i] * (1 - w) + RING[f0 + 1][i] * w for i in range(3)]
    return RING.get(f0) or RING.get(f0 + 1)

def spotlight(img, m, k, glowcol, extra=None, pulse_t=0.0):
    """k 0..1 = strength. Background desaturated, dimmed, blurred; player full colour; soft glow edge."""
    if k <= 0.003 or m is None: return img
    sig = 0.6 + 8.0 * k
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    bg = (img * (1 - 0.72 * k) + gray * 0.72 * k) * (1 - 0.5 * k)
    bg = cv2.GaussianBlur(bg, (0, 0), sig)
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

# ------------------------------------------------------------------ graphics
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
    """dark outline around light type (reads on any footage without a band)"""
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
def paste(fr, im, cx, cy, a=1.0, sc=1.0, rot=0.0, anchor="c"):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if abs(rot) > 0.1: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 0.999: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    x = int(cx - im.width / 2) if anchor == "c" else int(cx)
    fr.alpha_composite(im, (x, int(cy - im.height / 2)))
def rgb_split(fr, im, cx, cy, sc, dx):
    if dx < 0.8: paste(fr, im, cx, cy, sc=sc); return
    r, g, b, a = im.split()
    cyan = Image.merge("RGBA", (Image.new("L", im.size, 0), g, b, a.point(lambda v: int(v * .8))))
    yel = Image.merge("RGBA", (r, g, Image.new("L", im.size, 0), a.point(lambda v: int(v * .8))))
    paste(fr, cyan, cx - dx, cy, sc=sc); paste(fr, yel, cx + dx, cy, sc=sc); paste(fr, im, cx, cy, sc=sc)
def pill_img(spans, size):
    """small solid pill (no blur): navy 88%, white type, thin light rim"""
    def mk():
        t = vk.line_img([list(s) for s in spans], size)
        px, py = int(size * 0.62), int(size * 0.30)
        im = Image.new("RGBA", (t.width + 2 * px, t.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], im.height // 2, fill=NAVY + (226,), outline=(255, 255, 255, 70), width=3)
        im.alpha_composite(t, (px, py)); return shadowed(im, blur=9, op=0.6)
    return cached(("p", tuple(map(tuple, spans)), size), mk)
def date_chip():
    """'NOV 20, 2022' in the invoice's highlighter style: the footage carries the receipt's date (visual rhyme)"""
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

# the invoice: lands left over the dimmed Murray, LeBron stays clear on the right
T_CARD = T_FRZ + 0.22; T_HL = T_CARD + 0.50; T_STAMP = T_NET + 0.03 + (11.08 - 7.10) + 0.02; T_CARD_OUT = U0 - 0.45
CARD = receipt(date="NOV 20, 2022", bill_to="LeBron James", items=(("Shooting lesson", "1x"),),
               total=None, note="@coachhandle · 1.0M views", doc_no="INVOICE No. 0023",
               scale=0.90, x=250, y=900, tilt=-3.0, enter="left", exit="up", t_in=T_CARD, t_out=T_CARD_OUT,
               t_highlight=T_HL, t_stamp=T_STAMP)


# ---- v4: the TIP JAR replaces the invoice at the invoice's exact frames (in T_CARD, joke on "King!" T_STAMP, out T_CARD_OUT)
_J = Image.open(f"{OD}/jar_loved.png").convert("RGBA"); JW = 450
JAR = _J.resize((JW, int(_J.height * JW / _J.width)), Image.LANCZOS)
_B = Image.open(f"{R}/vfx/props_v3/tip_jar/kit_parody.png").convert("RGBA"); BADGE = _B.resize((150, int(_B.height * 150 / _B.width)), Image.LANCZOS)
JAR.alpha_composite(BADGE, (6, JAR.height - BADGE.height - 6))
_KIT = "/path/to/sick-editing/assets/props_ink"
def _mk_moth(f, w=250):
    m = Image.open(f"{_KIT}/{f}").convert("RGBA"); return m.resize((w, int(m.height * w / m.width)), Image.LANCZOS)
MOTH = [_mk_moth("moth_wings_up.png"), _mk_moth("moth_wings_down.png")]
JCX, JCY = 255, 880
T_SHAKE = T_STAMP; T_MOTH = T_STAMP + 0.06; MOTH_DUR = 1.0
JAR_SH = shadowed(JAR, blur=12, op=0.5)
def jar_draw(fr, tt):
    if not (T_CARD <= tt < T_CARD_OUT + 0.45): return
    a = tt - T_CARD; p = float(softLand(min(1.0, a / 0.40)))
    x = -JW * 0.8 + (JCX + JW * 0.8) * p; y = JCY; rot = -3.0 + 9.0 * (1 - p)
    ex = (tt - T_CARD_OUT) / (13 / FPS)
    if ex > 0: y -= float(accelExit(min(1.0, ex))) * 1250
    if a > 0.40:                                        # the hold stays alive: slow bob + drift (no dead frames)
        h = a - 0.40; y += 7 * math.sin(h * 2 * math.pi * 0.9); rot += 1.4 * math.sin(h * 2 * math.pi * 0.6)
        x += 4 * math.sin(h * 2 * math.pi * 0.45)
    sa = tt - T_SHAKE
    if 0 <= sa < 0.5:                                   # the jar SHAKES on "King!" (everyone expects money)
        d = 1 - sa / 0.5; rot += 7.0 * math.sin(sa * 2 * math.pi * 6.5) * d; y -= 26 * abs(math.sin(sa * 2 * math.pi * 3.25)) * d
    paste(fr, JAR_SH, x, y, rot=rot)
def moth_draw(fr, tt):
    u = (tt - T_MOTH) / MOTH_DUR
    if not (0 <= u < 1): return
    e = float(gentleIn(u)) if True else u
    x0, y0 = JCX + 40, JCY - JAR.height / 2 + 40
    x = x0 - 150 * e + 50 * math.sin(u * 11); y = y0 - 700 * e + 30 * math.sin(u * 17)
    sc = 0.55 + 0.45 * min(1.0, u / 0.15)
    paste(fr, MOTH[int(tt * FPS / 2) % 2], x, y, sc=sc, rot=12 * math.sin(u * 9))
JAR_MINI = JAR.resize((150, int(JAR.height * 150 / JAR.width)), Image.LANCZOS)

def lbl(fr, tt, img, t_in, t_out, cx, cy, ease=softLand, dist=80):
    """lands by moving (softLand/snapSettle), leaves accelerating to the left"""
    if not (t_in <= tt < t_out + 0.3): return
    a = tt - t_in; p = float(ease(a / 0.40)); al = min(1.0, 0.3 + a / 0.13)
    off = dist * (1 - p); ex = (tt - t_out) / 0.26
    dx = -float(accelExit(ex)) * 1100 if ex > 0 else 0.0
    paste(fr, img, cx + dx, cy + off, a=al)

# ------------------------------------------------------------------ frame
def render(n):
    tt = n / FPS; si, fpos, local = frame_at(tt); kind = SEGS[si][0]
    M = np.float32([[1, 0, 0], [0, 1, 0]])
    if kind in ("br", "brR", "brF"):
        img = src("br", fpos)
        if kind == "brF":
            D = SEGS[si][2]; p = float(glide(min(1, local / 1.4))) * 0.6 + 0.4 * local / D
            Z = ZB + 0.14 * p; cx = br_cx(318) + (520 - br_cx(318)) * float(glide(min(1, local / 0.9))); cy = 480 - 10 * p
        else:
            Z = ZB; cx = br_cx(fpos); cy = 480
        cx, cy = clampcam(cx, cy, Z, 1080, BR_YMAX)
        out, M = warp(img, cx, cy, Z)
        if kind in ("brR", "brF"):
            k = 1.0 if kind == "brF" else float(softInOut((fpos - 292) / 22))
            if k > 0:
                m = mask_br(min(318, int(round(fpos))))
                ex = BALL_KEEP_BR if fpos > 314 else None
                mw, _ = warp(m, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
                ew = warp(ex, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)[0] if ex is not None else None
                out = spotlight(out, mw, k, YEL, ew, pulse_t=local if kind == "brF" else 0)
        img = sharpen(out)
    elif kind == "cl":
        img = src("ug", fpos); Z = 1.524; cx, cy = clampcam(600, 630, Z, 1080, 1920)
        img, M = warp(img, cx, cy, Z); img = sharpen(img, 0.35)
    elif kind in ("ugR", "ugF"):
        img = src("ug", fpos)
        if kind == "ugF":
            D = SEGS[si][2]; p = float(glide(min(1, local / 0.8))) * 0.35 + 0.65 * local / D   # keeps moving (G2)
        else: p = 0.0
        Z = 1.0 + 0.14 * p; cx, cy = clampcam(540 - 80 * p, 960 - 60 * p, Z, 1080, 1920)
        out, M = warp(img, cx, cy, Z)
        k = 1.0 if kind == "ugF" else float(softInOut((fpos - 313) / 7))
        if k > 0:
            m = mask_ugB(min(320, int(round(fpos))))
            mw, _ = warp(m, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
            ew = warp(BALL_KEEP_C, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)[0] if fpos >= 317 else None
            out = spotlight(out, mw, k, YEL, ew, pulse_t=local if kind == "ugF" else 0)
        img = out
    elif kind == "ugE":
        img = src("ug", fpos); D = SEGS[si][2]; p = 0.55 * float(glide(local / D)) + 0.45 * local / D
        Z = 1.0 + 0.075 * p; cx, cy = clampcam(610, 900, Z, 1080, 1920)
        img, M = warp(img, cx, cy, Z)
        m, _ = warp(mask_ugC(180), cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
        rk, _ = warp(RIM_KEEP, cx, cy, Z, cv2.BORDER_CONSTANT, cv2.INTER_LINEAR)
        img = spotlight(img, m, float(softInOut(local / 0.22)), YEL, extra=rk, pulse_t=local)
    else:   # "ug": A rise, D make (full frame, LaMa-cleaned)
        img = src("ug", fpos)
        if si == 8:   # D: slow push for life
            u = local / (segT[8][1] - segT[8][0]); Z = 1.0 + 0.03 * u
            img, M = warp(img, 600, 900, Z)
    # whip hook -> Coach: depart (accelExit + vertical smear), arrive (whip, smear halving)
    dw = tt - U0
    if -0.2 <= dw < 0:
        p = float(accelExit((dw + 0.2) / 0.2))
        img = cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, 260 * p]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        img = vsmear(img, 3 + 127 * p)
    for c in (segT[1][0], segT[2][0], segT[5][0], segT[6][0], segT[8][0]):     # impact smear on hard cuts
        k = int(round((tt - c) * FPS))
        if 0 <= k < 3 and c > 0: img = vsmear(img, [18, 8, 3][k])
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    # ---- HOOK: "LeBron's SAVAGE fadeaway" -- frame 1, low (over the legs), gone before the release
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
    # ---- the invoice (ONE joke: the real date + UNPAID)
    jar_draw(fr, tt); moth_draw(fr, tt)
    # whip arrival
    if 0 <= dw < 8 / FPS:
        k = int(round(dw * FPS)); arr = np.asarray(fr).astype(np.float32)
        off = int(-200 * (1 - float(whip((k + 1) / 8))))
        arr = cv2.warpAffine(arr, np.float32([[1, 0, 0], [0, 1, off]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        L = int(130 * 0.5 ** k); arr = vsmear(arr, L) if L >= 3 else arr
        fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # ---- Coach: his footage carries the invoice date, then his own words as small pills
    lbl(fr, tt, date_chip(), U0 + 0.12, segT[4][1] - 0.05, 800, 830, snapSettle, 60)
    lbl(fr, tt, pill_img([["HIGH ELBOW", "white"]], 58), U0 + ugsrc(4.16), segT[4][1] - 0.12, W / 2, 1470)
    lbl(fr, tt, pill_img([["OPEN HAND", "white"]], 58), U0 + ugsrc(5.76), segT[5][1] - 0.12, W / 2, 360)
    lbl(fr, tt, pill_img([["TIME YOUR ", "white"], ["RELEASE", "yellow"]], 58), U0 + ugsrc(7.62), segT[8][0] + 0.25, W / 2, 1480)
    if si == 5:   # B: his ring re-animated (yellow) on the open hand
        rg = ring_at(fpos)
        if rg:
            age = tt - segT[5][0]; sc = 1.2 - 0.2 * float(softLand(age / 0.3))
            ring_draw(fr, rg[0] * M[0, 0] + M[0, 2], rg[1] * M[1, 1] + M[1, 2], rg[2] * M[0, 0] * sc, width=13)
    # ---- END: swish ring + the callback after the make (the film's one spring)
    if si == 9:
        a = local
        bx, by = BALL_END[0] * M[0, 0] + M[0, 2], BALL_END[1] * M[1, 1] + M[1, 2]
        if a < 0.6:
            r = float(softLand(a / 0.6)); ring_draw(fr, bx, by, 70 + 210 * r, a=(1 - r) ** 1.3, width=max(3, int(12 - 8 * r)))
        b = a - 0.10
        if b >= 0:
            pp = float(popOver(b / 0.5)); al = min(1.0, 0.3 + b / 0.13)
            paste(fr, txt([["Still", "white"]], 104), 64 - 120 * (1 - pp), 1190, a=al, anchor="l")
        b = a - 0.24
        if b >= 0:
            pp = float(popOver(b / 0.5)); al = min(1.0, 0.3 + b / 0.13)
            ti = txt([["unpaid.", "yellow"]], 104)
            paste(fr, ti, 64 - 120 * (1 - pp), 1318, a=al, anchor="l")
            jx = 64 + JAR_MINI.width / 2 + 10 - 120 * (1 - pp)                  # the jar replaces the receipt emoji (callback)
            jr = 5.0 * math.sin(b * 2 * math.pi * 6) * max(0.0, 1 - b / 0.5)
            paste(fr, JAR_MINI, jx, 1318 + 70 + JAR_MINI.height / 2, a=al, rot=jr)
    return np.asarray(fr.convert("RGB"))

# ------------------------------------------------------------------ audio: real sound only (cuts, ducks, fades)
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
    # bed under the backdown (no words), then the real call "...James, the fadeaway." synced to the release
    place(hook, br, 0.0, 12.30, 13.55, fin=0.0, fout=0.12)
    place(hook, br, 1.25, 1.25 + 3.87, 3.08 + 3.87, fin=0.10, fout=0.04)          # src 5.12-6.95 (gap after "away.")
    # silence before the hit: bed at -13 dB, then "Yes, sir!" lands on the swish
    T_YES = T_NET + 0.03 - 0.15                                                     # src 6.95 here: "Yes" onset (7.00) as the ball drops in
    place(hook, br, 3.08, 12.30, 12.30 + (T_YES + 0.03 - 3.08), fin=0.04, fout=0.03, gain=10 ** (-13 / 20))
    place(hook, br, T_YES, 6.95, 14.20, fin=0.02, fout=0.0)                        # "Yes, sir!" ... "Long live the King!"
    hook = hook * 10 ** (16 / 20)                                                    # +16 dB linear (quiet source)
    ah = np.abs(hook); kn = 0.7                                                      # soft knee only above 0.7 (keeps speech clean)
    hook = np.where(ah > kn, np.sign(hook) * (kn + 0.3 * np.tanh((ah - kn) / 0.3)), hook)
    t_ax = np.arange(need) / SR
    hook *= np.interp(t_ax, [U0 - 0.30, U0 + 0.05], [1.0, 0.0])[:, None]
    # Coach's track from S0 (his voice + his music), to its end, then a music-only tail loop for the end hold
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

def plan():
    names = ["real-speed fadeaway", "ball to the rim: swish", "replay ramp + glow", "freeze + invoice",
             "A high elbow", "B open hand", "C ramp to release", "C freeze glow", "D the make", "E end hold"]
    for nm, s, (a, b) in zip(names, SEGS, segT): print(f"{a:6.2f}-{b:6.2f}  {nm:22s} {s}")
    print(f"TOTAL {TOTAL:.2f}  U0 {U0:.2f}  net {T_NET:.2f}  card {T_CARD:.2f} hl {T_HL:.2f} stamp {T_STAMP:.2f} out {T_CARD_OUT:.2f}")

if __name__ == "__main__":
    plan()
    if "--plan" in sys.argv: sys.exit()
    NF = int(round(TOTAL * FPS))
    if "--preview" in sys.argv:
        for ts in [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]:
            cv2.imwrite(f"{OD}/pv_{ts:05.2f}.jpg", render(int(round(ts * FPS)))[..., ::-1]); print("pv", ts, flush=True)
        sys.exit()
    wav = f"{OD}/out.wav"; audio(wav)
    if "--audio-only" in sys.argv: sys.exit()
    vid = f"{OD}/out_v.mp4"
    if "--remux" in sys.argv: NF = 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for k in range(NF):
        enc.stdin.write(render(k).tobytes())
        if k % 60 == 0: print("frame", k, "/", NF, flush=True)
    enc.stdin.close(); enc.wait()
    if "--remux" in sys.argv: vid = f"{OD}/out_v_keep.mp4"
    # loudness: two-pass loudnorm to -14 LUFS, true peak <= -1.5 dBTP
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", af, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
    print("done", OUT)
