"""HERO E: "Coach Express Returns" (block -> pump fake) with the hero-B formula.

Base: v2/N8_opus/scripts/n8ship_render.py (Kai's KEEP 02), copied, never edited in place. Same story, same lines, same
audio clock. One universe: COACH EXPRESS, a courier. The NBA part is the failed delivery, Coach's part is the delivery, and the
stamp pair closes it (RETURNED x on the block -> DELIVERED v on Coach's make).
  hook "Out for delivery" -> MANGA IMPACT on the block contact (3 held frames, hit-stop) -> he lands on the floor (box thump +
  jolt) -> an inked RETURN TO SENDER sticker slaps onto him -> "Wrong address." -> replay freeze on the blocker, "Reason: no
  pump fake." -> replay contact (ink ticks) -> RETURNED stamp on the beat -> whip -> "Send him upstairs." -> the pump fake:
  THE DEFENDER ELEVATOR (an inked floor indicator above #9 whose number follows his MEASURED height, camera-compensated,
  SAM 2 mask) + GHOST FREEZES of him left at the floors he passes (3, 6) -> DING at his real apex (freeze moved f82 -> f86) ->
  Coach's own panel reads G -> "Stay downstairs." -> his own "Reverse Step Through" label, clean -> the make: DELIVERED stamp.
Usage: python3 -I express_e_render.py [--plan] [--still t1,t2,..] [--sheet out.jpg] [--out path] [--from_t a --to_t b] [--half]
"""
import sys, os, json, math, subprocess, wave, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
R = "/path/to/sick-editing/scripts"
sys.path[:0] = [HERE, R, f"{R}/edits", f"{R}/vfx"]
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import vidkit as vk
from composite import impact_bw
from eases import crashIn, snapSettle, softLand, glide, cruise, accelExit, whip, softInOut
from ink_kit import ticks_layer, alpha_mul, ease_out, back_out, INK, YEL as IYEL, CREAM
from express_kit import ElevatorPanel, ReturnLabel

S = "/path/to/work"
N8 = f"{S}/v2/N8_opus"; WK = f"{N8}/work"
SHIPW = f"{S}/ship_work/n8"; WWFILL = f"{SHIPW}/ww_med"
HE = f"{S}/heroE"; EW = f"{HE}/work"
KIT = "/path/to/sick-editing/assets/props_ink"
W, H, FPS = 1080, 1920, 30
YEL, RED, NAVY = (255, 214, 10), (255, 59, 48), (8, 14, 32)
GI = 59.94 / 30.0
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ---------------------------------------------------------------- timeline (KEEP + 2 changes, see HERO_E.md)
SEGS = [
    ("play", "gi", 0, 68.5, GI, GI, "H1a"),       # drive -> takeoff -> contact (n=34 shows gi 68), REAL speed, real call
    ("freeze", "gi", 68, 2, "HIT"),               # NEW: hit-stop, 3 held frames of manga impact on the contact
    ("play", "gi", 68 + GI, 118, GI, GI, "H1b"),  # flip -> landing
    ("play", "gi", 118, 127, GI, 0.70, "H2"),
    ("play", "gi", 127, 152, 0.70, 0.70, "H2b"),  # reaction: he's on the floor (RETURN TO SENDER sticker)
    ("rew", "gi", 152, 38, 8, "H3r"),
    ("play", "gi", 38, 58, 1.00, 0.55, "H3"),
    ("freeze", "gi", 58, 40, "H4"),               # "Reason: no pump fake."
    ("play", "gi", 58, 74, 0.62, 0.62, "H5"),     # replay contact (gi 68) at 31 %
    ("play", "gi", 74, 108, 0.62, 1.90, "H5b"),   # RETURNED on the beat, whip out on motion
    ("play", "ug", 42, 70, 1.0, 1.0, "U1"),
    ("play", "ug", 70, 75, 1.0, 0.334, "U2"),     # ramp into the pump fake
    ("play", "ug", 75, 86, 0.3334, 0.3334, "U2b"),  # NEW: the rise plays to his REAL apex (f86) at 33 % (elevator climbs)
    ("freeze", "ug", 86, 36, "U3"),               # NEW: freeze on the apex (was f82, ~80 % up): DING
    ("play", "ug", 86, 104, 0.5295, 0.5295, "U4"),  # step-through under him (same end time as the KEEP)
    ("play", "ug", 104, 120, 1.0, 1.0, "U5"),
    ("play", "ug", 120, 140, 0.75, 0.75, "U6"),
    ("freeze", "ug", 140, 41, "U7"),
]
FR, SEGF = [], []
for si, s in enumerate(SEGS):
    a0 = len(FR)
    if s[0] == "play":
        _, clip, a, b, v0, v1, _ = s; pos = float(a)
        while pos < b - 1e-6:
            FR.append((si, clip, pos)); pos += v0 + (v1 - v0) * (pos - a) / (b - a)
    elif s[0] == "freeze":
        _, clip, f, n, _ = s
        for k in range(n): FR.append((si, clip, float(f)))
    else:
        _, clip, a, b, n, _ = s
        for k in range(n): FR.append((si, clip, a + (b - a) * float(softInOut((k + 1) / n))))
    SEGF.append((a0, len(FR)))
NF = len(FR); TOTAL = NF / FPS
TAG = {s[-1]: i for i, s in enumerate(SEGS)}
def T(tag, end=False): return SEGF[TAG[tag]][1 if end else 0] / FPS
def N_of(clip, f, start_tag):
    return next(n for n in range(SEGF[TAG[start_tag]][0], NF) if FR[n][1] == clip and FR[n][2] >= f - 1e-6)
CUT = SEGF[TAG["U1"]][0]
T_IMP = T("H5")
N_HIT = SEGF[TAG["HIT"]][0] - 1                       # the contact frame (gi 68) = first of the 3 impact frames
N_LAND = N_of("gi", 108, "H1b")                       # his hips hit the floor (gi 107-109)
N_RCON = N_of("gi", 68, "H5")                         # replay contact
N_TAKE = N_of("ug", 76.5, "U2")                       # #9's feet leave the floor (f76-77)
N_APEX = SEGF[TAG["U3"]][0]                           # freeze on the apex
N_MAKE = N_of("ug", 139, "U6")                        # ball in the net

# ---------------------------------------------------------------- sources (+ optical-flow slow motion), KEEP
_img = {}
def raw(clip, f):
    if clip == "gi":
        f = int(max(0, min(301, f)))
        p = f"{WK}/gi_clean/{f:04d}.jpg"
        if not os.path.exists(p): p = f"{WK}/gi/{f:04d}.jpg"
    else:
        f = int(max(0, min(294, f)))
        p = f"{WWFILL}/{f:04d}.jpg" if 42 <= f <= 77 else f"{SHIPW}/rst_fill/0140.jpg" if f == 140 else ""
        if not os.path.exists(p): p = f"{WK}/ug/{f:04d}.jpg"
    if (clip, f) not in _img:
        if len(_img) > 40: _img.clear()
        _img[(clip, f)] = cv2.imread(p)
    return _img[(clip, f)]
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _flow = {}
def flow(clip, a, b):
    k = (clip, a, b)
    if k not in _flow:
        if len(_flow) > 8: _flow.clear()
        ga = cv2.resize(cv2.cvtColor(raw(clip, a), cv2.COLOR_BGR2GRAY), (540, 960))
        gb = cv2.resize(cv2.cvtColor(raw(clip, b), cv2.COLOR_BGR2GRAY), (540, 960))
        _flow[k] = cv2.resize(_dis.calc(ga, gb, None), (W, H)) * 2.0
    return _flow[k]
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def frame(clip, fpos, interp=True):
    i = int(math.floor(fpos)); p = fpos - i
    if p < 0.1 or not interp: return raw(clip, i + (1 if p > 0.5 else 0)).astype(np.float32)
    if p > 0.9: return raw(clip, i + 1).astype(np.float32)
    Ff, Fb = flow(clip, i, i + 1), flow(clip, i + 1, i)
    A = cv2.remap(raw(clip, i), GX - p * Ff[..., 0], GY - p * Ff[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    B = cv2.remap(raw(clip, i + 1), GX - (1 - p) * Fb[..., 0], GY - (1 - p) * Fb[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return A.astype(np.float32) * (1 - p) + B.astype(np.float32) * p

# ---------------------------------------------------------------- masks
def soft(m):
    m = cv2.morphologyEx((m > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)
def load_npy(tag, idx):
    m = np.zeros((H, W), np.float32)
    for i in idx: m = np.maximum(m, np.load(f"{WK}/masks/{tag}_{i}.npy").astype(np.float32))
    return soft(m)
def load_png(p): return soft(cv2.imread(p, 0).astype(np.float32) / 255)
def clean_big(m):
    b = (m > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n <= 2: return m
    k = 1 + int(np.argmax(st[1:, 4])); return m * cv2.dilate((lab == k).astype(np.uint8), np.ones((9, 9), np.uint8))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def radial(cx, cy, r): return np.clip(1.6 - np.hypot(XX - cx, YY - cy) / r, 0, 1)
M_GIA = load_png(f"{WK}/sam_gi58/mask_00000.png"); M_DUNK = load_png(f"{WK}/sam_dk58/mask_00000.png")
K_GIA = np.clip(M_GIA + M_DUNK + radial(400, 345, 120), 0, 1)
def d9_mask(f):  # SAM 2 (heroE, f72-104), #9 only
    return clean_big(cv2.imread(f"{EW}/sam_d9/m_{int(f):04d}.png", 0).astype(np.float32) / 255)
M_D9 = soft(d9_mask(86))
M_UG86 = soft(clean_big(cv2.imread(f"{EW}/sam_ug86/m_0086.png", 0).astype(np.float32) / 255))
K_BIT = np.clip(M_D9 + M_UG86, 0, 1)
K_BIT = cv2.GaussianBlur(cv2.erode(K_BIT, np.ones((5, 5), np.uint8)), (0, 0), 3.0)   # softer cut-out edge: fence fringes melt into the blur
M_UG140 = load_npy("ug140", [0]); K_END = np.clip(M_UG140 + radial(598, 640, 190), 0, 1)
def glow_of(m): return cv2.GaussianBlur(cv2.dilate(m, np.ones((25, 25), np.uint8)), (0, 0), 16)
G_GIA, G_BIT, G_END = glow_of(M_GIA), glow_of(M_D9), glow_of(M_UG140)

def spotlight(img, keep, glow, col, age, ramp=0.6):
    d = float(softInOut(min(1.0, age / ramp)))
    gray = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    bg = img * (1 - 0.72 * d) + gray * 0.72 * d; bg *= (1 - 0.52 * d)
    bg = cv2.GaussianBlur(bg, (0, 0), 0.7 + 9.3 * d)
    pulse = 1.0 + 0.40 * math.sin(age * 2 * math.pi * 1.6)
    g = np.clip(glow * 1.7 * d * pulse, 0, 1)[..., None]
    bg = bg * (1 - g) + np.array(col[::-1], np.float32) * g
    k = keep[..., None]
    return bg * (1 - k) + img * k
def unspot(img, keep, glow, col, age, dur=0.25):
    r = 1 - float(accelExit(min(1.0, age / dur)))
    if r <= 0.01: return img
    return img * (1 - r) + spotlight(img, keep, glow, col, 9.0) * r
def cam(img, z, cx, cy):
    if abs(z - 1) < 1e-4: return img
    M = np.float32([[z, 0, (1 - z) * cx], [0, z, (1 - z) * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def cam_pt(x, y, z, cx, cy): return (cx + (x - cx) * z, cy + (y - cy) * z)

# ---------------------------------------------------------------- type (KEEP)
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def text_img(spans, size):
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
def paste(fr, im, cx, cy, a=1.0, sc=1.0, blur=0.0, rot=0.0):
    if sc <= 0.02 or a <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    if abs(rot) > 0.05: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if blur > 0.4: im = im.filter(ImageFilter.GaussianBlur(blur))
    if a < 1: im = alpha_mul(im, a)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def rgb_split(im, amp):
    if amp < 0.5: return im
    a = im.split()[3]; o = Image.new("RGBA", (im.width + 40, im.height), (0, 0, 0, 0))
    cy_ = Image.new("RGBA", im.size, (0, 230, 255, 0)); cy_.putalpha(a.point(lambda v: int(v * 0.75)))
    ye = Image.new("RGBA", im.size, (255, 214, 10, 0)); ye.putalpha(a.point(lambda v: int(v * 0.75)))
    o.alpha_composite(cy_, (int(20 - amp), 0)); o.alpha_composite(ye, (int(20 + amp), 0)); o.alpha_composite(im, (20, 0))
    return o
def pill_box(text):
    return cached(("pill", text), lambda: vk.card_img({"lines": [[[[text, "black"]], 84]], "style": "pill", "bg": "yellow"}, 1.0))
def pill(fr, text, tx, ty, age, out_age=None, up=False):
    box = pill_box(text); bw, bh = box.width, box.height
    if out_age is None:
        p = float(snapSettle(age / 0.37)); sc = 1.5 - 0.5 * p; al = min(1.0, 0.25 + 0.75 * age / (4 / FPS)); dy = 0
    else:
        q = float(accelExit(out_age / 0.25)); sc = 1.0; al = 1 - q; dy = -80 * q
    ph = 40 * sc
    cy = (ty + ph + bh * sc / 2 - 12) if up else (ty - ph - bh * sc / 2 + 12)
    cx = min(max(tx, bw * sc / 2 + 16), W - bw * sc / 2 - 16)
    layer = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    paste(layer, box, cx, cy + dy, a=1.0, sc=sc)
    d = ImageDraw.Draw(layer); px = min(max(tx, cx - bw * sc / 2 + 50), cx + bw * sc / 2 - 50)
    yb = cy + dy + (-bh * sc / 2 + 14 if up else bh * sc / 2 - 22)
    tip = yb - ph if up else yb + ph
    d.polygon([(px - 26 * sc, yb), (px + 26 * sc, yb), (px, tip)], fill=vk.COL["yellow"])
    if al < 1: layer.putalpha(layer.split()[3].point(lambda v: int(v * al)))
    fr.alpha_composite(layer)
def word(fr, key, spans, size, cx, cy, t, t0, t_out=None, dy=46, hero=False, sc0=2.3, exit_dur=0.2, exit_dy=-70):
    a = t - t0
    if a < 0: return
    if t_out is not None and t >= t_out + exit_dur: return
    im = cached(key, lambda: text_img(spans, size))
    if hero:
        p = float(snapSettle(a / 0.37)); sc = sc0 + (1 - sc0) * p; y = cy
        fi = int(round(a * FPS)); amp = 0 if fi > 8 else [6, 10, 10, 10, 10, 8, 5, 3, 1][fi]
        im = rgb_split(im, amp)
    else:
        p = float(softLand(a / 0.40)); sc = 1.0; y = cy + dy * (1 - p)
    al = min(1.0, 0.25 + 0.75 * a / (4 / FPS)); bl = 10 * 0.5 ** (a * FPS) if a * FPS < 4 else 0
    if t_out is not None and t >= t_out:
        q = float(accelExit((t - t_out) / exit_dur)); y += exit_dy * q; al *= (1 - q)
    paste(fr, im, cx, y, a=al, sc=sc, blur=bl)

# ================================================================ VFX + ink props
def damped(age, dur, ax=10, ay=7):
    if not (0 <= age < dur): return (0.0, 0.0)
    k = 1 - age / dur; return (ax * math.sin(age * 38) * k, ay * math.sin(age * 31) * k)

# (1) manga impact on the block contact: 3 held frames (inverted -> stark -> stark + punch), lines converge on the ball
IMPACT_C = (440, 300)
# (2) the floor contact: real camera jolt (screen shake), the package hits the floor (box thump)
# (3) RETURN TO SENDER sticker slapped onto the dunker (tracked on his hip, LK + smoothing)
LABEL = ReturnLabel().img
LABEL = LABEL.resize((int(LABEL.width * 0.70), int(LABEL.height * 0.70)), Image.LANCZOS)
def _dunk_anchor():
    """the sticker sits on his lap: centroid of the dunker's SAM 2 mask in the rows 50-80 % down his bbox, smoothed."""
    fs, xs_, ys_ = [], [], []
    for f in range(122, 153):
        m = clean_big(cv2.imread(f"{EW}/sam_dunk/m_{f:04d}.png", 0).astype(np.float32) / 255) > 0.5
        ys, xs = np.nonzero(m)
        if len(ys) < 2000: continue
        y0, y1 = ys.min(), ys.max(); b = (ys > y0 + 0.50 * (y1 - y0)) & (ys < y0 + 0.80 * (y1 - y0))
        fs.append(f); xs_.append(xs[b].mean()); ys_.append(ys[b].mean())
    k = np.ones(5) / 5
    sx = np.convolve(np.pad(xs_, 2, mode="edge"), k, "valid"); sy = np.convolve(np.pad(ys_, 2, mode="edge"), k, "valid")
    return fs, sx, sy
try: _fs, _dxs, _dys = _dunk_anchor()
except Exception: _fs, _dxs, _dys = [122, 152], np.array([500.0, 900.0]), np.array([1450.0, 1450.0])   # (masks not ready)
def dunk_pt(fl): return float(np.interp(fl, _fs, _dxs)), float(np.interp(fl, _fs, _dys))
_blk = {}
def blk_mask(f):
    f = int(round(min(max(f, 122), 152)))
    if f not in _blk:
        if len(_blk) > 6: _blk.clear()
        _blk[f] = soft(clean_big(cv2.imread(f"{EW}/sam_blk/m_{f:04d}.png", 0).astype(np.float32) / 255))
    return _blk[f]
T_LABEL = T("H2b") + 0.07
LABEL_OFF = (0, -10)
T_LABEL_OUT = T("H3r") - 0.14
# (4) "Wrong address." (KEEP)  (5) replay freeze + pill (KEEP)
# (6) replay contact: inked ticks burst around the hands/ball (not on it) + jolt
T_RCON = (N_RCON - 1) / FPS                            # first visible tick lands on the contact frame
# (7) RETURNED x on the beat (KEEP's stamp time = track beat 1.08 s)
T_RET = T_IMP + (1.08 - 0.14) - 1.0 / FPS
_sr = Image.open(f"{KIT}/stamp_returned.png").convert("RGBA"); STAMP_R = _sr.resize((470, int(470 * _sr.height / _sr.width)), Image.LANCZOS)
RET_XY, RET_ROT = (300, 1290), 8
# (8) the defender elevator: measured height -> floor; panel above his head; ghosts at floors 3 and 6; DING at the apex
HT = {int(k): v for k, v in json.load(open(f"{EW}/height.json")).items()}
CAMM = {int(k): np.array(v) for k, v in json.load(open(f"{EW}/cam_ug.json")).items()}
_hf = sorted(f for f in HT if f <= 91)
RISE0, RISE_TOP, TOP_FLOOR = 70.0, max(HT[f]["rise_c"] for f in _hf), 9
def rise_at(fl): return float(np.interp(fl, _hf, [HT[f]["rise_c"] for f in _hf]))
def floor_at(fl):
    r = rise_at(fl)
    if r < RISE0 or fl < 76.5: return 0
    return int(clamp(math.floor((r - RISE0) / (RISE_TOP - RISE0) * TOP_FLOOR + 1e-6), 1, TOP_FLOOR))
def fl_label(k): return "G" if k == 0 else str(k)
def head_at(fl):
    xs = [HT[f]["head"][0] for f in _hf]; ys = [HT[f]["head"][1] for f in _hf]
    return float(np.interp(fl, _hf, xs)), float(np.interp(fl, _hf, ys))
EL = ElevatorPanel()
EL_SC = 0.66
EL_DY = -205                                           # panel centre above the head (source px)
N_EL_IN = N_of("ug", 75, "U2")                         # the pump fake (ball up): the elevator is called
GHOST_FLOORS = [1, 5]
def first_frame_of_floor(k):
    for n in range(SEGF[TAG["U2"]][0], N_APEX):
        if floor_at(FR[n][2]) >= k: return n
    return None
GHOSTS = [(k, first_frame_of_floor(k)) for k in GHOST_FLOORS]
UG_G_XY = (650, 700)                                   # Coach's own panel (source px of f86): right above his head, under #9's arm
T_UGG = N_APEX / FPS + 0.33
def cam_between(fsrc, fdst):
    """similarity mapping a point in source frame fsrc to frame fdst (handheld camera, from cam_ug.json)."""
    a = CAMM[int(round(fsrc))]; b = CAMM[int(round(fdst))]
    return (b @ np.linalg.inv(a))[:2]
_ghc = {}
def ghost_src(f):
    if f not in _ghc:
        _ghc[f] = (raw("ug", int(f)).astype(np.float32), d9_mask(int(f)))
    return _ghc[f]
def ghost_look(rgb):
    g = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None].repeat(3, 2)
    return g * 0.55 + np.float32([255, 236, 225]) * 0.45          # BGR: pale cool afterimage (A's look)
# (9) "Stay downstairs." (KEEP)  (10) Coach's own label (untouched)  (11) DELIVERED v on the make
_sd = Image.open(f"{KIT}/stamp_delivered.png").convert("RGBA"); STAMP_D = _sd.resize((560, int(560 * _sd.height / _sd.width)), Image.LANCZOS)
T_DEL = (SEGF[TAG["U7"]][0] + 3) / FPS             # the slam starts on the first frame after the make (f140, his label already gone)

def ticks_arc(size, a0, a1, n=7, r0=0.45, r1=0.95, width=20, phase=1.0, col=(255, 255, 255), seed=8):
    """inked impact ticks on an arc only (degrees, y down), so they radiate AWAY from the rim; light ticks + ink edge on dark."""
    Wt, Ht = size; cx_, cy_ = Wt / 2, Ht / 2; Rr = min(Wt, Ht) / 2
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i + 0.5) / n + rng.uniform(-6, 6))
        p0r = Rr * (r0 + rng.uniform(-0.04, 0.04)); p1r = p0r + (Rr * (r1 + rng.uniform(-0.08, 0.0)) - p0r) * clamp(phase)
        wd = width * rng.uniform(0.75, 1.1); ca, sa = math.cos(ang), math.sin(ang); px_, py_ = -sa, ca
        P0 = (cx_ + ca * p0r, cy_ + sa * p0r); P1 = (cx_ + ca * p1r, cy_ + sa * p1r)
        poly = [(P0[0] + px_ * 2, P0[1] + py_ * 2), (P1[0] + px_ * wd / 2, P1[1] + py_ * wd / 2), (P1[0] + ca * wd * 0.4, P1[1] + sa * wd * 0.4),
                (P1[0] - px_ * wd / 2, P1[1] - py_ * wd / 2), (P0[0] - px_ * 2, P0[1] - py_ * 2)]
        d.polygon(poly, fill=INK + (255,)); 
    edge = im.getchannel("A").filter(ImageFilter.MaxFilter(7))
    out = Image.new("RGBA", size, INK + (0,)); out.putalpha(edge)
    fill = Image.new("RGBA", size, col + (255,)); fill.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(3)))
    out.alpha_composite(fill); return out

# button tag for a ghost: small inked round elevator button, lit, with the floor number
def floor_button(k):
    """inked round elevator button, lit, with the floor number (bold black on yellow, readable at phone size)."""
    def mk():
        from ink_kit import ink_compose, ANTON
        S_ = 170; c = S_ // 2
        ring = np.zeros((S_, S_), np.float32); inner = np.zeros((S_, S_), np.float32); disc = np.zeros((S_, S_), np.float32)
        cv2.circle(ring, (c, c), 64, 1.0, -1, cv2.LINE_AA); cv2.circle(inner, (c, c), 53, 1.0, -1, cv2.LINE_AA)
        cv2.circle(disc, (c, c), 46, 1.0, -1, cv2.LINE_AA)
        arr = ink_compose([(ring, (196, 203, 214)), (inner, INK), (disc, (255, 210, 31))], (S_, S_), stroke=7, shadow=(6, 8, 0.45), seed=60 + k, wob=0.9)
        im = Image.fromarray(arr, "RGBA"); d = ImageDraw.Draw(im)
        d.text((c, c + 2), str(k), font=ImageFont.truetype(ANTON, 74), fill=INK + (255,), anchor="mm")
        d.arc((c - 38, c - 38, c + 38, c + 38), 200, 260, fill=(255, 255, 255, 200), width=5)
        return im
    return cached(("btn", k), mk)

def el_state(n):
    """-> (label, arrow, prev_label, slide, flash) for the panel on output frame n, or None"""
    si, clip, fl = FR[n]; tag = SEGS[si][-1]
    if clip != "ug" or n < N_EL_IN: return None
    if tag in ("U2", "U2b"):
        k = floor_at(fl); lab = fl_label(k)
        # find when this floor started, for the slide
        m = n
        while m > N_EL_IN and floor_at(FR[m - 1][2]) == k: m -= 1
        prev = fl_label(floor_at(FR[m - 1][2])) if m > N_EL_IN else None
        slide = clamp((n - m + 1) / 3.0)
        return lab, (1 if k > 0 else 0), prev, slide, 0.0
    if tag == "U3":
        age = n - N_APEX
        return fl_label(TOP_FLOOR), 0, None, 1.0, (1.0 if age in (0, 1, 4, 5) else 0.0)
    if tag == "U4" and n - SEGF[TAG["U4"]][0] < 4:
        return fl_label(TOP_FLOOR), 0, None, 1.0, 0.0
    return None

def elevator_layer(fr, n, z, cx, cy):
    """panel (rides above #9's head, number = his measured height), DING burst at the apex, Coach's G panel."""
    st = el_state(n)
    si, clip, fl = FR[n]; tag = SEGS[si][-1]
    N_U4 = SEGF[TAG["U4"]][0]
    if st is not None: _main_panel(fr, n, z, cx, cy, st, tag, fl, N_U4)
    _coach_panel(fr, n, z, cx, cy, tag, N_U4)

def _main_panel(fr, n, z, cx, cy, st, tag, fl, N_U4):
    lab, arrow, prev, slide, flash = st
    hx, hy = head_at(min(fl, 86.0))
    px, py = cam_pt(hx, hy + EL_DY, z, cx, cy)
    py = max(py, 250)                                  # keep it below the app's top bar
    age_in = (n - N_EL_IN) / FPS
    sc = EL_SC * (0.25 + 0.75 * float(back_out(clamp(age_in / 0.22), 1.8))) if age_in < 0.22 else EL_SC
    al = clamp(age_in / (3 / FPS))
    dyo = 0.0
    if tag == "U3":
        age = (n - N_APEX) / FPS
        if age < 0.16: sc *= 1 + 0.16 * math.sin(age / 0.16 * math.pi)       # the DING kick
    if n >= N_U4 - 4:                                  # leaves (accelerating up) just before the unfreeze
        q = float(accelExit((n - (N_U4 - 4)) / 7.0)); dyo = -300 * q; al *= 1 - q
    im = EL.render(lab, arrow, prev, slide, flash)
    paste(fr, im, px, py + dyo, a=al, sc=sc)
    if tag == "U3":
        age = (n - N_APEX) / FPS
        if age < 0.24:                                 # inked action ticks burst from the panel
            tk = ticks_layer((520, 520), n=12, r0=0.50, r1=0.95, width=20, seed=44, phase=ease_out(age / 0.08))
            tk = alpha_mul(tk, 1 - clamp((age - 0.14) / 0.10))
            fr.alpha_composite(tk, (int(px - 260), int(py - 260)))
        if age < 0.95:                                 # DING! burst pops at the panel's upper right, then leaves
            b = EL.ding_burst()
            u = clamp(age / 0.16); s2 = 0.3 + 0.7 * float(back_out(u, 2.4))
            a2 = 1.0 if age < 0.75 else 1 - (age - 0.75) / 0.2
            paste(fr, b, px + 175, py - 95, a=a2, sc=s2 * 0.82, rot=-10)
def _coach_panel(fr, n, z, cx, cy, tag, N_U4):
    """Coach's own panel: G (he stays on the ground floor); leaves with the unfreeze."""
    if tag in ("U3", "U4") and n / FPS >= T_UGG and n < N_U4 + 5:
        age = n / FPS - T_UGG
        gx, gy = cam_pt(*UG_G_XY, z, cx, cy)
        u = clamp(age / 0.20); s3 = EL_SC * 0.92 * (0.3 + 0.7 * float(back_out(u, 1.8)))
        a3 = clamp(age / (3 / FPS)); dy3 = -90 * (1 - ease_out(u))
        if n >= N_U4 - 2:
            q = float(accelExit((n - (N_U4 - 2)) / 7.0)); a3 *= 1 - q; dy3 -= 160 * q
        paste(fr, EL.render("G"), gx, gy + dy3, a=a3, sc=s3)

def ghosts_layer(img, n, z, cx, cy):
    """ghost freezes of #9 at the floors he passes (masked copies from those frames, camera-compensated into this view)."""
    si, clip, fl = FR[n]; tag = SEGS[si][-1]
    if clip != "ug" or tag not in ("U2", "U2b", "U3", "U4"): return img, []
    tags = []
    fcur = min(fl, 104.0)
    for k, ng in GHOSTS:
        if ng is None or n < ng: continue
        fg = FR[ng][2]; fgi = int(round(fg))
        age = (n - ng) / FPS
        out_a = 1.0
        if tag == "U4":
            out_a = 1 - float(accelExit((n - SEGF[TAG["U4"]][0]) / 7.0))
            if out_a <= 0.01: continue
        rgb, m = ghost_src(fgi)
        M = cam_between(fgi, fcur)
        M = np.float32(M)
        Z = np.float32([[z, 0, (1 - z) * cx], [0, z, (1 - z) * cy], [0, 0, 1]])
        Mz = (Z @ np.vstack([M, [0, 0, 1]]))[:2]
        rw = cv2.warpAffine(rgb, Mz, (W, H), flags=cv2.INTER_LINEAR)
        mw = cv2.warpAffine(m, Mz, (W, H), flags=cv2.INTER_LINEAR)
        flash = clamp(1 - age / (3 / FPS))
        look = ghost_look(rw); look = look * (1 - flash) + 255 * flash
        alpha = 0.60
        a = np.clip(mw, 0, 1)[..., None] * (alpha + (1 - alpha) * flash) * out_a
        img = look * a + img * (1 - a)
        e = cv2.morphologyEx((mw > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
        e = cv2.GaussianBlur(e, (0, 0), 1.0)[..., None] * 0.75 * out_a
        img = np.float32([30, 22, 24]) * e + img * (1 - e)
        hx, hy = HT[fgi]["feet"] if HT[fgi]["feet"][0] > 150 else (HT[fgi]["head"][0] - 40, HT[fgi]["feet"][1])
        p = Mz @ np.array([hx, hy, 1.0])
        tags.append((k, float(p[0]), float(p[1]), age, out_a))
    return img, tags

# ---------------------------------------------------------------- text plan
TXT = {}
TXT["out"] = (0.0, 1.42)
TXT["addr"] = (2.47 + 2 / FPS, 3.62 + 2 / FPS)
TXT["reason"] = (T("H4"), T_IMP + 0.25)
TXT["up"] = (CUT / FPS + 0.15, N_of("ug", 75, "U2") / FPS)        # leaves up as the elevator is called (pump fake)
TXT["step"] = (T("U4") + 0.10, T("U5"))
STEP_G0, STEP_G1 = T("U5") - 0.20, T("U5")

# ---------------------------------------------------------------- frame render
def render(n):
    t = n / FPS; si, clip, fpos = FR[n]; tag = SEGS[si][-1]; a0, a1 = SEGF[si]; age = (n - a0) / FPS
    img = frame(clip, fpos, interp=(SEGS[si][0] == "play"))
    z, cx, cy = 1.0, W / 2, H / 2
    shake = (0.0, 0.0)
    if tag == "H4":
        img = spotlight(img, K_GIA, G_GIA, RED, age)
        z = 1.22 - 0.10 * float(softLand(age / 0.47)) + 0.05 * age; cx, cy = 690, 560
    elif tag == "H5" and age < 0.3:
        img = unspot(img, K_GIA, G_GIA, RED, age)
        z0 = 1.12 + 0.05 * (36 / FPS); z = z0 + (1.0 - z0) * float(accelExit(age / 0.3)); cx, cy = 690, 560
    elif tag == "H3":
        z = 1.0 + 0.04 * float(cruise(age / (SEGF[si][1] - a0) * FPS)); cx, cy = 690, 560
    elif tag == "U2b":   # the rise: slow push that keeps the panel in frame
        z = 1.0 + 0.06 * float(softInOut(age / ((a1 - a0) / FPS))); cx, cy = 470, 760
    elif tag == "U3":
        img = spotlight(img, K_BIT, G_BIT, RED, age)
        z = 1.06 + 0.06 * float(softLand(age / 0.47)) + 0.04 * age; cx, cy = 470, 760
    elif tag == "U4" and age < 0.3:
        m9 = soft(d9_mask(min(int(round(fpos)), 104)))
        img = unspot(img, np.clip(m9 + M_UG86, 0, 1), glow_of(m9), RED, age, dur=0.2)
        z0 = 1.12 + 0.04 * (36 / FPS); z = z0 + (1.0 - z0) * float(accelExit(age / 0.3)); cx, cy = 470, 760
    elif tag in ("U5", "U6"):
        tt = (n - SEGF[TAG["U5"]][0]) / (SEGF[TAG["U6"]][1] - SEGF[TAG["U5"]][0])
        z = 1.0 + 0.15 * float(cruise(tt)); cx, cy = 590, 820
    elif tag == "U7":
        img = spotlight(img, K_END, G_END, YEL, age, ramp=0.5)
        z = 1.15 + 0.06 * float(glide(age / 0.5)) + 0.04 * age; cx, cy = 590, 820
    elif tag == "H2b":
        z = 1.0 + 0.06 * float(cruise(age / ((a1 - a0) / FPS))); cx, cy = 600, 900
    # ghosts are laid into the picture BEFORE the zoom-free composite of the live player (live #9 stays on top)
    gtags = []
    if clip == "ug" and tag in ("U2", "U2b", "U3", "U4"):
        base = img.copy()
        img, gtags = ghosts_layer(img, n, 1.0, W / 2, H / 2)
        if gtags:
            mlive = d9_mask(min(int(round(fpos)), 104))
            if tag == "U3": mlive = np.maximum(mlive, M_UG86)
            img = img * (1 - mlive[..., None]) + base * mlive[..., None]
    img = cam(img, z, cx, cy)
    if tag in ("H1a", "HIT") and N_HIT <= n <= N_HIT + 2:        # manga impact: inverted -> stark -> stark + punch
        ph = n - N_HIT
        img = impact_bw(img[..., ::-1], phase=0 if ph == 0 else 1, center=IMPACT_C, seed=3 + ph)[..., ::-1].astype(np.float32)
        if ph > 0: img = cam(img, 1.03 + 0.02 * ph, *IMPACT_C)
    if n > N_HIT + 2 and n < N_HIT + 2 + 8: shake = damped((n - N_HIT - 3) / FPS, 0.25, 8, 6)
    if N_LAND <= n < N_LAND + 9: shake = damped((n - N_LAND) / FPS, 0.28, 11, 9)
    if N_RCON <= n < N_RCON + 8: shake = damped((n - N_RCON) / FPS, 0.24, 8, 6)
    if tag == "H3r":
        k = n - a0; L = int(30 + 60 * math.sin(math.pi * (k + 0.5) / (a1 - a0)))
        img = cv2.blur(img, (1, L | 1)); g = img.mean(2, keepdims=True); img = img * 0.6 + g * 0.4
    fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")

    # ---- props attached to the picture (they whip / shake with it)
    if T_LABEL <= t < T_LABEL_OUT + 0.14 and tag in ("H2", "H2b"):      # RETURN TO SENDER sticker slaps onto him
        ag = t - T_LABEL
        x, y = dunk_pt(fpos); x, y = cam_pt(x + LABEL_OFF[0], y + LABEL_OFF[1], z, cx, cy)
        sc = 1.0 + 0.55 * (1 - float(crashIn(clamp(ag / 0.12)))) if ag < 0.12 else 1.0
        al = clamp(ag / (2 / FPS))
        if t >= T_LABEL_OUT: q = float(accelExit((t - T_LABEL_OUT) / 0.14)); al *= 1 - q; sc *= 1 + 0.3 * q
        base = np.asarray(fr).astype(np.float32)
        paste(fr, LABEL, x, y, a=al, sc=sc, rot=0)
        if fpos >= 128 and os.path.exists(f"{EW}/sam_blk/track.json"):   # the blocker walks IN FRONT of the sticker
            mb = cam(blk_mask(fpos), z, cx, cy)[..., None]
            fr = Image.fromarray((np.asarray(fr).astype(np.float32) * (1 - mb) + base * mb).astype(np.uint8), "RGBA")
    if tag == "H5" and 0 <= t - T_RCON < 0.26:                          # ink ticks at the replay contact (around the ball)
        ag = t - T_RCON
        bx, by = cam_pt(470, 300, z, cx, cy)
        tk = ticks_arc((660, 660), 105, 245, n=7, r0=0.40, r1=0.98, width=24, phase=ease_out(ag / 0.07))
        fr.alpha_composite(alpha_mul(tk, 1 - clamp((ag - 0.14) / 0.12)), (int(bx - 330), int(by - 330)))
    if t >= T_RET - 3 / FPS and tag in ("H5", "H5b"):                   # RETURNED x stamp slams on the beat
        k = (t - (T_RET - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - float(crashIn(clamp(k)))) if k < 1 else 1.0
        paste(fr, STAMP_R, *RET_XY, a=clamp(0.35 + 0.65 * k), sc=sc, rot=RET_ROT)
        if 0 <= t - T_RET < 0.30: shake = damped(t - T_RET, 0.30, 9, 6)
    if clip == "ug":
        for k_, gx, gy, gage, oa in gtags:                               # floor buttons beside each ghost
            gx2, gy2 = cam_pt(gx, gy, z, cx, cy)
            u = clamp(gage / 0.14); s4 = 0.3 + 0.7 * float(back_out(u, 2.0))
            paste(fr, floor_button(k_), gx2 - 165, gy2 - 60, a=clamp(gage / (2 / FPS)) * oa, sc=s4)
        elevator_layer(fr, n, z, cx, cy)
    if shake != (0.0, 0.0):
        a = cv2.warpAffine(np.asarray(fr), np.float32([[1, 0, shake[0]], [0, 1, shake[1]]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fr = Image.fromarray(a)
    # ---- whip to Coach (KEEP): the picture AND the stamp leave together
    dx = 0.0; L = 0
    if CUT - 7 <= n < CUT:
        p = (n - (CUT - 7) + 1) / 7; dx = 320 * float(accelExit(p)); L = int(3 + 117 * float(accelExit(p)))
    elif CUT <= n < CUT + 8:
        p = (n - CUT) / 8; r = 1 - float(whip(p)); dx = -320 * r; L = int(120 * r)
    if abs(dx) > 0.5 or L > 2:
        a = np.asarray(fr.convert("RGB")).astype(np.float32)
        if abs(dx) > 0.5: a = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        if L > 2: a = cv2.blur(a, (L | 1, 1))
        fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

    # ---- words (KEEP lines)
    s, e = TXT["out"]
    word(fr, "out", [["Out for ", "white"], ["delivery", "yellow"], [" 📦", "white"]], 118, W / 2, 1400, t, s, e, hero=True, sc0=1.9)
    s, e = TXT["addr"]
    word(fr, "addr", [["Wrong address.", "white"]], 124, W / 2, 400, t, s, e, dy=-46, exit_dy=-70)
    if tag == "H4":
        hx, hy = cam_pt(900, 1060, z, cx, cy); pill(fr, "Reason: no pump fake.", hx, hy, age, up=True)
    elif tag == "H5" and age < 0.25:
        hx, hy = cam_pt(900, 1060, 1.0, cx, cy); pill(fr, "Reason: no pump fake.", hx, hy, 1.0, out_age=age, up=True)
    s, e = TXT["up"]
    word(fr, "up", [["Send him ", "white"], ["upstairs.", "yellow"]], 132, W / 2, 330, t, s, e, dy=40, exit_dy=-420, exit_dur=0.267)
    s, e = TXT["step"]
    SD = [["Stay ", "white"], ["downstairs.", "yellow"]]
    if t < STEP_G0:
        word(fr, "stay", SD, 132, W / 2, 330, t, s, None, dy=40)
    elif t < STEP_G1:
        q = float(accelExit(min(1.0, (t - STEP_G0) / (STEP_G1 - STEP_G0))))
        paste(fr, cached("stay", lambda: text_img(SD, 132)), W / 2, 330 - 480 * q)
    if t >= T_DEL - 3 / FPS and clip == "ug":                            # DELIVERED v: the same slam as RETURNED
        k = (t - (T_DEL - 3 / FPS)) / (3 / FPS)
        sc = 1.0 + 0.7 * (1 - float(crashIn(clamp(k)))) if k < 1 else 1.0
        tx, ty = cam_pt(541, 930, z, cx, cy)
        paste(fr, STAMP_D, tx, ty, a=clamp(0.35 + 0.65 * k), sc=sc, rot=8)
    return np.asarray(fr.convert("RGB"))

# ---------------------------------------------------------------- audio (KEEP, T_IMP-relative)
SR = 44100
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)
def db(x): return 10 ** (x / 20)
TRACK_DOWNBEAT = 0.14
def env(times, vals, n):
    tt = np.arange(n) / SR; return np.interp(tt, times, vals).astype(np.float32)
def audio(path):
    hk, ug = rd(f"{WK}/gi_audio.wav"), rd(f"{WK}/ug_audio.wav")
    need = int(TOTAL * SR) + int(0.25 * SR)
    out = np.zeros((need, 2), np.float32)
    tail = hk[int(4.82 * SR):]; pp = np.concatenate([tail, tail[::-1]])
    # the hit-stop holds the picture 2 frames (67 ms); the broadcast runs on (inaudible lag, no splice click)
    h = hk.copy()
    while len(h) < int((T_IMP + 0.05) * SR):
        xf2 = int(0.03 * SR); sg = pp.copy()
        h = np.concatenate([h[:-xf2], h[-xf2:] * np.linspace(1, 0, xf2)[:, None] + sg[:xf2] * np.linspace(0, 1, xf2)[:, None], sg[xf2:]])
    h = h[:int((T_IMP + 0.05) * SR)].copy()
    gain = rms(ug[int(2.0 * SR):int(8.0 * SR)]) / rms(hk) * 0.80
    h *= gain
    he = env([0, 0.03, T("H4") + 0.35, T_IMP - 0.32, T_IMP - 0.30, 10], [0, 1, 1, db(-6), db(-12), db(-12)], len(h))
    he[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
    out[:len(h)] += h * he[:, None]
    t_start = T_IMP - 0.10
    off = TRACK_DOWNBEAT - (T_IMP - t_start)
    u = ug[int(off * SR):]
    ln = need - int(t_start * SR)
    if len(u) < ln:
        lp0, lp1 = int(5.74 * SR), int((5.74 + 8 * 0.46) * SR); loop = ug[lp0:lp1]; xf = int(0.05 * SR)
        while len(u) < ln:
            tl_ = u[-xf:] * np.linspace(1, 0, xf)[:, None] + loop[:xf] * np.linspace(0, 1, xf)[:, None]
            u = np.concatenate([u[:-xf], tl_, loop[xf:]])
    u = u[:ln].copy()
    out[int(t_start * SR):int(t_start * SR) + ln] += u
    e0 = int(TOTAL * SR); out[e0 - int(0.03 * SR):e0] *= np.linspace(1, 0, int(0.03 * SR))[:, None]; out[e0:] = 0
    out = np.tanh(out * 1.05) / np.tanh(1.05)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())

def plan():
    print("total %.3f s, %d frames; cut %d (%.2f s)" % (TOTAL, NF, CUT, CUT / FPS))
    for i, s in enumerate(SEGS):
        a, b = SEGF[i]; print("  %-4s %5.2f-%5.2f  (%d f)  %s" % (s[-1], a / FPS, b / FPS, b - a, s[:-1]))
    tb = TRACK_DOWNBEAT - T_IMP
    print("track time at: apex freeze %.2f, U4 %.2f, make %.2f, end %.2f" % (N_APEX / FPS + tb, T("U4") + tb, N_MAKE / FPS + tb, TOTAL + tb))
    ev = dict(N_HIT=N_HIT, N_LAND=N_LAND, N_RCON=N_RCON, N_TAKE=N_TAKE, N_EL_IN=N_EL_IN, N_APEX=N_APEX, N_MAKE=N_MAKE)
    for k, v in ev.items(): print("  %-8s frame %3d  %.2f s" % (k, v, v / FPS))
    print("  label %.2f-%.2f  RETURNED %.2f  ghosts %s  UG-G %.2f  DELIVERED %.2f" % (T_LABEL, T_LABEL_OUT, T_RET,
          [(k, ng, round(ng / FPS, 2) if ng else None) for k, ng in GHOSTS], T_UGG, T_DEL))
    print("  floors by frame:", " ".join(f"{FR[n][2]:.1f}:{fl_label(floor_at(FR[n][2]))}" for n in range(N_EL_IN, N_APEX)))
    for k, (s, e) in TXT.items(): print("  text %-8s %5.2f -> %5.2f (%.2f s)" % (k, s, e, e - s))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--plan", action="store_true"); ap.add_argument("--still", default="")
    ap.add_argument("--sheet", default=f"{HE}/chk/stills.jpg"); ap.add_argument("--out", default=f"{EW}/e_nosfx.mp4")
    ap.add_argument("--from_t", type=float, default=0.0); ap.add_argument("--to_t", type=float, default=None)
    ap.add_argument("--half", action="store_true"); ap.add_argument("--big", action="store_true")
    A = ap.parse_args()
    plan()
    if A.plan: sys.exit()
    if A.still:
        ims = []; sw, sh = (540, 960) if A.big else (360, 640)
        for ts in [float(x) for x in A.still.split(",")]:
            n = min(NF - 1, int(round(ts * FPS)))
            im = Image.fromarray(render(n)).resize((sw, sh)); ImageDraw.Draw(im).text((6, 6), f"{ts:.2f} n{n}", fill=(255, 255, 0)); ims.append(im)
        cols = min(6 if not A.big else 4, len(ims)); rows = (len(ims) + cols - 1) // cols
        S_ = Image.new("RGB", (sw * cols, sh * rows))
        for i, im in enumerate(ims): S_.paste(im, ((i % cols) * sw, (i // cols) * sh))
        S_.save(A.sheet, quality=85); print("sheet", A.sheet); sys.exit()
    wav = f"{EW}/e_audio.wav"; audio(wav)
    n0 = int(round(A.from_t * FPS)); n1 = int(round((A.to_t or TOTAL) * FPS)); n1 = min(n1, NF)
    ow, oh = (540, 960) if A.half else (W, H)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{n0 / FPS:.4f}", "-t", f"{(n1 - n0) / FPS:.4f}", "-i", wav,
           "-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{(n1 - n0) / FPS:.4f}", "-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(render(n).tobytes())
        if n % 30 == 0: print("frame", n, flush=True)
    p.stdin.close(); p.wait(); print("done", A.out)
